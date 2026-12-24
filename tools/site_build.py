"""Build the Gimbal reading site locally with Python 3.11+. No network or deployment.

Install tools/requirements-site.txt. Run python3 tools/site_build.py, or include
--media-dir DIR to bundle checked local MP4s for offline playback. A build without
that flag uses configured YouTube players, GitHub attachments or the saved stills.
"""
from __future__ import annotations

import argparse
import json
from hashlib import file_digest
from html import escape
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import subprocess
import tempfile
from urllib.parse import parse_qs, quote, unquote, urlsplit

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

if __package__:
    from . import media as catalogue
    from .ReaderLinks import SITE_URL
else:
    import media as catalogue
    from ReaderLinks import SITE_URL


ROOT = Path(__file__).resolve().parents[1]
MARKER = ".built-by-gimbal"
NAV = [
    ("Overview", "README.md"), ("Claims", "Claims/README.md"),
    ("Katana", "Studies/Katana/README.md"), ("Reconstruction", "Studies/Reconstruction/README.md"),
    ("Rotation", "Studies/Rotation/README.md"), ("Evidence", "Evidence.md"),
    ("Media", "Media/README.md"), ("Verify", "Verification.md"),
]
SKIP = {"site", "local", "out", "__pycache__", "node_modules", "venv", "private"}
ALLOW = {".md", ".html", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf",
         ".js", ".css", ".py", ".sh", ".cjs", ".mjs", ".txt", ".srt", ".vtt", ".yml",
         ".yaml", ".sha256", ".json", ".csv", ".psv", ".npz", ".ascii", ".diff", ".wmv"}
ARCHIVE = "https://www.metabunk.org/attachments/2-gimbal-wmv.40582/"
RECORDING = "78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd"


def fingerprint(path):
    with path.open("rb") as src:
        return file_digest(src, "sha256").hexdigest()


def inventory(root):
    """Respect the release list. A draft without it uses the checkout's ignore rules."""
    index = root / "Files.sha256"
    if index.is_symlink():
        raise ValueError("Files.sha256 must be an ordinary file")
    if index.is_file():
        files = {index.name}
        for line in index.read_text(encoding="utf-8").splitlines():
            digest, name = line.split("  ", 1)
            path = root / name
            if (name in files or Path(name).is_absolute() or not path.is_relative_to(root) or path.resolve() != path
                    or not path.is_file() or fingerprint(path) != digest):
                raise ValueError(f"Check Files.sha256 entry for {name}")
            files.add(name)
    elif (root / ".git").exists():
        files = subprocess.check_output(["git", "-C", root, "ls-files", "-z", "--cached",
                                         "--others", "--exclude-standard"]).decode().split("\0")
    else:
        files = (p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    result = set()
    for name in filter(None, files):
        path = PurePosixPath(name)
        if any(p.lower() in SKIP or p.startswith(".") and p != ".github" for p in path.parts):
            continue
        if name == "Claims/scripts/viewer.html":  # an unexpanded reader template
            continue
        # Include bundled MP4s only when pinned by the release inventory.
        # Restored originals still go through load_media and its hash checks.
        bundled_clip = index.is_file() and path.suffix.lower() == ".mp4"
        if path.suffix.lower() not in ALLOW and path.name != "LICENSE" and not bundled_clip:
            continue
        local = root / name
        if local.resolve() != local or not local.is_file():
            raise ValueError(f"Invalid site input {name}")
        result.add(name)
    if "README.md" not in result:
        raise ValueError("Missing README.md")
    return result


def page(name):
    # The Pages uploader always excludes .github, even with hidden files enabled.
    # Preserve the public workflow and issue templates linked by the articles.
    if name.startswith(".github/"):
        name = "repository/" + name.removeprefix(".github/")
    if name.endswith(".md"):
        if PurePosixPath(name).name == "README.md":
            return name.removesuffix("README.md") + "index.html"
        return name + ".html"  # report.md and report.html are different documents
    return name


def relative(source, target):
    return quote(posixpath.relpath(target, posixpath.dirname(source) or "."))


def resolve(source, href):
    url = urlsplit(href)
    if url.scheme or url.netloc:
        return None
    path = unquote(url.path)
    name = posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
    if name.startswith(("../", "/")) or name == ".." or "\\" in path:
        raise ValueError(f"Unsafe link in {source}: {href}")
    return name


def headings(doc):
    used = set()
    for heading in doc.find_all(re.compile("^h[1-6]$")):
        slug = re.sub(r"[^\w -]", "", heading.get_text().lower()).replace(" ", "-")
        ident = heading.get("id", slug or "section")
        i = 1
        while ident in used:
            ident = f"{slug}-{i}"
            i += 1
        heading["id"] = ident
        used.add(ident)


def youtube_embed(href):
    """Recognize video citations, including second and h/m/s timestamps."""
    url = urlsplit(href)
    if url.scheme != "https":
        return None
    query = parse_qs(url.query)
    if url.netloc in {"www.youtube.com", "youtube.com"} and url.path == "/watch":
        vid = query.get("v", [""])[0]
    elif url.netloc == "youtu.be":
        vid = url.path[1:]
    else:
        return None
    when = query.get("t", query.get("start", ["0"]))[0]
    match = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?", when)
    if not match or not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
        return None
    h, m, s = map(int, match.groups("0"))
    start = h * 3600 + m * 60 + s
    return f"https://www.youtube-nocookie.com/embed/{vid}" + (f"?start={start}" if start else "")


class Site:
    def __init__(self, root, out, media):
        self.root, self.out, self.media = root, out, media
        self.files = inventory(root)
        self.has_challenges = "## Challenges and answers" in (root / "README.md").read_text(encoding="utf-8")
        self.markdown = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])
        self.assets, self.lookup, self.local, self.hosted = {}, {}, {}, {}
        self.folders = {str(p) for f in self.files for p in PurePosixPath(f).parents}
        self.listings = set()

    def load_media(self):
        catalog = "Media/manifest.json"
        if catalog not in self.files:
            return
        for row in catalogue.load(self.root):
            ident = row["id"]
            self.assets[ident] = row
            for url in (row.get("youtube"), row.get("github")):
                if url:
                    self.hosted[url] = ident
            for name in row["paths"]:
                self.lookup[name] = ident
            if not self.media or not row["asset"].endswith(".mp4"):
                continue
            source = catalogue.target(self.media, row["asset"])
            catalogue.match(source, row)
            for name in row["paths"]:
                if not name.lower().endswith(".mp4"):
                    raise ValueError(f"Unexpected clip path {name}")
                target = self.out / name
                target.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(source, target)
            self.local[ident] = row["paths"][0]

    def link(self, source, url):
        name = resolve(source, url)
        if name is None:
            return url
        parts = urlsplit(url)
        if name in self.lookup:
            return relative(source, "Media/index.html") + "#" + self.lookup[name]
        if name in self.folders:
            dest = posixpath.normpath(posixpath.join(name, "README.md"))
            if dest not in self.files:
                self.listings.add(name)
            name = dest
        if name.lower().endswith(".wmv") and name in self.files:
            if fingerprint(self.root / name) != RECORDING:
                raise ValueError(f"Unknown version of {name}")
            return ARCHIVE
        href = relative(source, page(name)) if parts.path else ""
        return parts._replace(path=href).geturl() + ("#" if url.endswith("#") else "")

    def player(self, source, row):
        title = escape(row["title"])
        video, ident = row.get("youtube"), row["id"]
        poster = relative(source, row["poster"]) if row.get("poster") else None
        if ident in self.local or row.get("github"):
            attr = f' poster="{poster}"' if poster else ""
            clip = relative(source, self.local[ident]) if ident in self.local else escape(row["github"])
            content = (f'<video controls playsinline preload="none"{attr} aria-label="{title}" '
                       f'src="{clip}"><a href="{clip}">Play {title}</a></video>')
        elif video:
            embed = youtube_embed(video)
            if not embed:
                raise ValueError(f"Unexpected YouTube link for {ident}")
            content = (f'<iframe src="{embed}" allow="autoplay; fullscreen; picture-in-picture" '
                       f'title="{title}" loading="lazy" allowfullscreen '
                       'referrerpolicy="strict-origin-when-cross-origin"></iframe>')
        elif poster:
            content = f'<img src="{poster}" alt="Still from {title}" loading="lazy">'
        else:
            return None
        links = []
        for key, label in [("youtube", "Watch on YouTube"), ("github", "Watch on GitHub"),
                           ("download", "Download original")]:
            if row.get(key) and (source != "Media/README.md" or key == "github"):
                links.append(f'<a href="{escape(row[key])}">{label}</a>')
        if source != "Media/README.md":
            links.append(f'<a href="{relative(source, "Media/index.html")}#{ident}">Media record</a>')
        caption = " · ".join([title, *links])
        return BeautifulSoup(f'<figure class="player" id="play-{ident}">{content}<figcaption>{caption}</figcaption></figure>',
                             "html.parser").figure

    def prepare(self, source, doc):
        """Turn Markdown links into site links, with one player per clip per page."""
        if source == "README.md":
            # The repository points to the reader. Offer the reverse link here.
            home = doc.find("a", href=SITE_URL)
            if home:
                home["href"] = "https://github.com/MickWest/Gimbal-Analysis"
                home.string = "View on GitHub"
        index = source == "Media/README.md"
        article = not index and (source.endswith(".md") or not doc.find("video"))
        for tag in doc.select("video[data-src]"):
            ident = self.lookup.get(resolve(source, tag["data-src"]))
            if ident in self.local:
                tag["src"] = relative(source, self.local[ident])
            elif self.assets.get(ident, {}).get("github"):
                tag["src"] = self.assets[ident]["github"]
            else:
                tag.attrs.pop("controls", None)
            tag.attrs.pop("data-src")
        embeds, links = {}, {}
        if index:
            for heading in doc.find_all("h2"):
                if heading.get("id") in self.assets:
                    embeds[heading["id"]] = heading
        for tag in doc.find_all(["a", "img", "source", "video", "script", "link", "track"]):
            for attr in ("href", "src", "poster"):
                href = tag.get(attr)
                if not href:
                    continue
                name = resolve(source, href)
                asset_id = urlsplit(href).fragment if name == "Media/README.md" else self.lookup.get(name)
                if article and tag.name == "a" and not name:
                    asset_id = self.hosted.get(href)
                    if not asset_id and (embed := youtube_embed(href)):
                        tag["data-youtube"] = embed
                if asset_id in self.assets:
                    if tag.name in {"video", "source"}:
                        if asset_id in self.local:
                            tag[attr] = relative(source, self.local[asset_id])
                        else:
                            tag.attrs.pop(attr)
                        continue
                    if article and tag.name == "a":
                        embeds.setdefault(asset_id, tag.find_parent("table") or tag.find_parent(["p", "li"]) or tag)
                        links.setdefault(asset_id, []).append(tag)
                tag[attr] = self.link(source, href)
        for tag in doc.find_all("img"):
            if not tag.has_attr("loading") and source != "README.md":
                tag["loading"] = "lazy"
        # Avoid a second bare attachment URL when the Markdown already has an inline video.
        github = {row["github"]: key for key, row in self.assets.items() if row["github"]}
        for paragraph in doc.find_all("p") if article or index else ():
            ident = github.get(paragraph.get_text(strip=True))
            if ident:
                if ident in embeds and paragraph is not embeds[ident]:
                    paragraph.decompose()
                else:
                    embeds[ident] = paragraph
                    paragraph.clear()
        if index:
            for img in doc.find_all("img"):
                if img.get("src", "").startswith("posters/") and img.find_parent("p"):
                    img.find_parent("p").decompose()
        for ident, tag in reversed(list(embeds.items())):
            figure = self.player(source, self.assets[ident])
            if figure:
                tag.insert_after(figure)
                if not (figure.video or figure.iframe):
                    continue
                for link in links.get(ident, []):
                    if link.parent and link.get_text(strip=True) not in {"YouTube", "GitHub"}:
                        link["href"] = "#" + figure["id"]
                        link["data-play"] = figure["id"]
                # Keep a linked still as the playable poster, with an option to
                # inspect it at full resolution instead of duplicating the image.
                if tag.name == "p" and len(tag.contents) == 1 and tag.select_one("a[data-play] > img"):
                    still = tag.img["src"]
                    if figure.video:
                        figure.video["poster"] = still
                    figure.figcaption.append(" · ")
                    full = doc.new_tag("a", href=still)
                    full.string = "Full-size still"
                    if tag.img.get("alt"):
                        full["aria-label"] = "Full-size still. " + tag.img["alt"]
                    figure.figcaption.append(full)
                    tag.decompose()
        if doc.select_one("[data-play], [data-youtube]"):
            if not source.endswith(".md"):
                # Standalone reports have their own typography and no reader.css.
                style = doc.new_tag("style")
                style.string = (".player video, .player iframe { width:100%; height:auto; border:0 }"
                                ".player iframe { aspect-ratio:16/9; min-height:200px }")
                (doc.head or doc.html or doc).append(style)
            script = doc.new_tag("script", src=relative(source, "playback.js"), defer="")
            (doc.body or doc.html or doc).append(script)

    def render(self, source, text):
        if re.search(r"\]\(<?file:", text, re.I):
            raise ValueError(f"Local machine link in {source}")
        doc = BeautifulSoup(self.markdown.render(text), "html.parser")
        headings(doc)
        self.prepare(source, doc)
        # A stand-alone illustration can be opened at native resolution. Leave
        # linked posters, inline icons and comparison tables in their own layout.
        for img in doc.select("p > img:only-child[src]"):
            paragraph = img.parent
            if len(paragraph.contents) != 1 or urlsplit(img["src"]).scheme:
                continue
            paragraph.name = "figure"
            img.wrap(doc.new_tag("a", href=img["src"]))
            caption = paragraph.find_next_sibling()
            if (caption and caption.name == "p" and len(caption.contents) == 1
                    and caption.em and caption.em.parent is caption):
                caption.name = "figcaption"
                caption.em.unwrap()
                paragraph.append(caption.extract())
        for table in doc.find_all("table"):
            wrapper = doc.new_tag("div", attrs={"class": "table", "tabindex": 0, "role": "region",
                                                 "aria-label": "Scrollable table"})
            table.wrap(wrapper)
            if table.find("img"):
                wrapper["class"] = "table frames"
        home = source == "README.md"
        title = doc.h1.get_text(" ", strip=True) if doc.h1 else PurePosixPath(source).stem
        if doc.h1:
            heading = str(doc.h1.extract())
        else:
            heading = f"<h1>{escape(title)}</h1>"
        active = "Overview"
        tabs = []
        for label, path in NAV:
            if path not in self.files:
                continue
            prefix = path.removesuffix("README.md")
            selected = path == source or (prefix.endswith("/") and source.startswith(prefix))
            if selected:
                active = label
            current = ' aria-current="page"' if path == source else (' class="current"' if selected else "")
            tabs.append(f'<a href="{relative(source, page(path))}"{current}>{label}</a>')
        if self.has_challenges:
            tabs.append(f'<a href="{relative(source, "index.html")}#challenges-and-answers">Challenges</a>')
        toc = "".join(f'<a href="#{quote(h["id"])}">{escape(h.get_text(" ", strip=True))}</a>'
                      for h in doc.find_all("h2"))
        if toc:
            toc = f'<aside><nav aria-label="Article sections"><b>On this page</b>{toc}</nav></aside>'
        eyebrow = "January 2015 · U.S. Navy · 34 seconds" if home else active
        return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}{' · Gimbal' if not home else ''}</title>
<link rel="stylesheet" href="{relative(source, 'reader.css')}"></head>
<body class="{'home' if home else 'inside'}">
<a class="skip" href="#article">Skip to article</a>
<header><div class="wrap">
<a class="brand" href="{relative(source, 'index.html')}"><span aria-hidden="true"></span>Gimbal Analysis</a>
<nav aria-label="Gimbal investigation">{''.join(tabs)}</nav></div></header>
<main id="article" class="wrap">
<div class="title"><div class="label">{escape(eyebrow)}</div>{heading}</div>
<div class="layout">{toc}<article>{doc}</article></div>
</main><footer class="wrap"><a href="#article">Back to top ↑</a>
<span>Gimbal &nbsp; / &nbsp; {escape(source)}</span></footer></body></html>
"""

    def directory(self, folder):
        # Linked source/result folders need an index even with directory listing disabled.
        path = posixpath.join(folder, "README.md")
        rows = [f"# Files in {folder}", ""]
        for f in sorted(self.files):
            if posixpath.dirname(f) == folder:
                rows.append(f"- [`{posixpath.basename(f)}`]({relative(path, f)})")
        dest = self.out / page(path)
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text(self.render(path, "\n".join(rows)), encoding="utf-8")

    def build(self):
        self.load_media()
        (self.out / ".nojekyll").touch()
        (self.out / MARKER).write_text("Generated by tools/site_build.py\n")
        shutil.copyfile(Path(__file__).with_name("reader.css"), self.out / "reader.css")
        shutil.copyfile(Path(__file__).with_name("playback.js"), self.out / "playback.js")
        outputs = set()
        for name in sorted(self.files):
            if name.lower().endswith(".wmv"):
                continue
            origin = self.root / name
            dest = self.out / page(name)
            if dest in outputs or dest.exists():
                raise ValueError(f"Two site files map to {page(name)}")
            outputs.add(dest)
            dest.parent.mkdir(exist_ok=True, parents=True)
            if name.endswith(".md"):
                dest.write_text(self.render(name, origin.read_text(encoding="utf-8")), encoding="utf-8")
            elif name.endswith(".html"):
                doc = BeautifulSoup(origin.read_text(encoding="utf-8"), "html.parser")
                self.prepare(name, doc)
                dest.write_text(str(doc), encoding="utf-8")
            else:
                shutil.copyfile(origin, dest)
        for folder in sorted(self.listings):
            self.directory(folder)
        return check(self.out)


def check(out):
    """Check rendered local links against exact path spelling and HTML anchors."""
    paths = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    ids, refs = {}, []
    for name in sorted(paths):
        if not name.endswith(".html"):
            continue
        doc = BeautifulSoup((out / name).read_bytes().decode(), "html.parser")
        ids[name] = {t["id"] for t in doc.find_all(id=True)} | {a["name"] for a in doc.find_all("a", attrs={"name": True})}
        if name == "Claims/Reader.html":
            code = next((s.get_text() for s in doc.select("script") if "const rows=" in s.get_text()), "")
            if code:
                rows, _ = json.JSONDecoder().raw_decode(code.split("const rows=", 1)[1])
                ids[name].update(r["id"] for r in rows)
                dynamic = set()
                dynamic.update(f'Methods.md.html#{r["test"].lower()}' for r in rows)
                dynamic.update(f'Claims.md.html#{r["id"].lower()}' for r in rows)
                dynamic.update(f'Passages.md.html#q{part["first"]}' for r in rows for part in r["parts"])
                for url in dynamic:
                    refs.append((name, url, resolve(name, url), urlsplit(url).fragment))
        for tag in doc.find_all(True):
            for attr in ("href", "src", "poster"):
                if tag.get(attr):
                    url = tag[attr]
                    if urlsplit(url).scheme.lower() == "file":
                        raise ValueError(f"Local machine path in {name}")
                    target = resolve(name, url)
                    if target is not None:
                        refs.append((name, url, target, unquote(urlsplit(url).fragment)))
    errors = []
    for name, url, target, frag in refs:
        if target not in paths or (frag and target in ids and frag not in ids[target]):
            errors.append(f"{name} → {url}")
    if errors:
        raise ValueError("Broken site links\n" + "\n".join(errors[:25]))
    return len(ids), len(refs)


def build(root, media_dir=None):
    """Replace only our own generated site after the whole new build passes."""
    root = root.resolve()
    target = root / "site"
    if target.is_symlink() or target.exists() and not (target / MARKER).is_file():
        raise ValueError("site/ already exists and does not belong to this builder")
    with tempfile.TemporaryDirectory(prefix=".site-", dir=root) as tmp:
        new = Path(tmp) / "new"
        new.mkdir()
        stats = Site(root, new, media_dir.resolve() if media_dir else None).build()
        previous = Path(tmp) / "previous"
        if target.exists():
            target.rename(previous)
        try:
            new.rename(target)
        except OSError:
            if previous.exists():
                previous.rename(target)
            raise
    return stats


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--media-dir", type=Path, help="Folder of original MP4s to include after hash checks")
    cli.add_argument("--check", action="store_true", help="Check the existing site without building")
    args = cli.parse_args()
    try:
        if args.check and not (ROOT / "site/index.html").is_file():
            raise ValueError("Build the site before checking it")
        pages, links = check(ROOT / "site") if args.check else build(ROOT, args.media_dir)
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as exc:
        cli.exit(1, f"Site check stopped. {exc}\n")
    print(f"Checked {pages} pages and {links} local references in site/index.html and its companion pages.")


if __name__ == "__main__":
    main()
