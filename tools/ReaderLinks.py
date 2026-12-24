"""Check reader links against an in-memory export. No checkout or network access.

Recognizes the Markdown and HTML used by the release projects. Keep uncaught
Markdown syntax out of releases by rejecting ambiguous link destinations.
The caller checks public revisions and the availability of returned URLs.
"""
from html import escape, unescape
from html.parser import HTMLParser
import posixpath
import re
from typing import NamedTuple
from urllib.parse import quote, unquote, urlsplit


MARKDOWN = (".md", ".markdown", ".mdown", ".mkd", ".mkdn")
HTML = (".html", ".htm", ".xhtml", ".svg")
SITE_URL = "https://mickwest.github.io/Gimbal-Analysis/"


def page(name):
    # The Pages uploader always excludes .github, even with hidden files enabled.
    # Preserve the public workflow and issue templates linked by the articles.
    if name.startswith(".github/"):
        name = "repository/" + name.removeprefix(".github/")
    if name.endswith(".md"):
        if posixpath.basename(name) == "README.md":
            return name.removesuffix("README.md") + "index.html"
        return name + ".html"  # report.md and report.html are different documents
    return name


def web_link(source):
    """First visible line of a Markdown page, including nested indexes."""
    path = quote(page(source).removesuffix("index.html"))
    return f"**[View as web page with embedded videos]({SITE_URL}{path})**"


def split_header(text):
    """Leave GitHub issue template metadata at byte zero."""
    if text.startswith("---\n"):
        before, separator, after = text[4:].partition("\n---\n")
        if separator:
            return "---\n" + before + separator + "\n", after.lstrip("\n")
    return "", text


def article(source, text):
    """Strip only this page's exact navigation line, never evidence links."""
    header, body = split_header(text)
    return header + body.removeprefix(web_link(source) + "\n\n")


class _Link(NamedTuple):
    start: int
    end: int
    url: str
    html: bool = False


_ATTRIBUTE = re.compile(r'''\s+([^\s=>/]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s>]*))?''')


class _HTML(HTMLParser):
    """Use the parser to recognize live attributes and keep source offsets for edits."""
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.anchors = set()
        self.tags = []
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag.endswith(":"):
            return  # Markdown autolinks inside angle brackets
        addresses = []
        for key, value in attrs:
            if key in {"href", "src", "xlink:href"}:
                addresses.append(value)
            if key == "id" or (tag == "a" and key == "name"):
                self.anchors.add(value)
        if not addresses and not any(k in {"alt", "title"} for k, _ in attrs):
            return
        row, col = self.getpos()
        offset = self.starts[row-1] + col
        self.tags.append((offset, offset + len(self.get_starttag_text())))
        found = []
        for m in _ATTRIBUTE.finditer(self.get_starttag_text()):
            if m[1].lower() in {"href", "src", "xlink:href"} and m[2]:
                quoted = m[2][0] in "\"'"
                start, end = m.span(2)
                value = m[2][1:-1] if quoted else m[2]
                found.append(_Link(offset + start + quoted, offset + end - quoted, unescape(value), True))
        if addresses != [item.url for item in found]:
            raise ValueError(f"Ambiguous HTML attributes on line {row}")
        self.links.extend(found)


def _mask(match):
    """Hide examples and parsed links while retaining source offsets."""
    return re.sub(r"[^\n]", " ", match[0])


def _unfenced(text):
    close = None
    lines = []
    for line in text.splitlines(keepends=True):
        stripped = re.sub(r"^(?:[ \t]*>[ \t]?)*[ \t]*", "", line)
        if close:
            if close.fullmatch(stripped.rstrip()):
                close = None
        elif match := re.match(r"`{3,}(?=[^`]*$)|~{3,}", stripped):
            fence = match.group()
            close = re.compile(fence + fence[0] + r"*[ \t]*")
        else:
            lines.append(line)
            continue
        lines.append(re.sub(r"[^\n]", " ", line))
    return "".join(lines)


def _headings(text):
    ids = set()
    for line in re.findall(r"^ {0,3}#{1,6}[ \t]+(.+)$", text, re.M):
        title = re.sub(r"\s+#+\s*$", "", line).strip()
        title = re.sub(r"\[([^\]]+)\]\([^)]+\)|<[^>]+>", r"\1", title)
        # A middle dot disappears but each adjacent space still makes a dash.
        base = re.sub(r"[^\w -]", "", unescape(title).lower()).replace(" ", "-")
        slug, index = base, 0
        while slug in ids:
            index += 1
            slug = f"{base}-{index}"
        ids.add(slug)
    return ids


# Match a nested caption, leaving linked images for the inner pass first.
_LABEL = r"(?<!\\)\[((?:\\.|[^\[\]\\]|\[[^\[\]]*\](?!\())*)\]"
_DEST = r"(<[^<>\n]*>|(?:\\.|[^\s()<>\\]|\([^()\n]*\))+)"
_TITLE = r'''(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?'''
_INLINE = re.compile(_LABEL + r"\(\s*" + _DEST + _TITLE + r"\s*\)")
_DEF = re.compile(r"^ {0,3}" + _LABEL + r":\s*" + _DEST + _TITLE + r"[ \t]*\r?$", re.M)
_BARE = re.compile(
    r"""(?i)(?<![\w/])(?:[a-z][a-z0-9+.-]*://|file:/{1,3}|[a-z]:[\\/]"""
    r"""|/(?:Users|Volumes|home|tmp|private)/|(?://)?(?:www\.)?(?:github\.com|raw\.githubusercontent\.com)/)"""
    r"""[^\s<>"'`|“”‘’]+"""
)


def _markdown(text):
    """Collect actual destinations once, including the image in a linked image."""
    links, definitions = [], set()

    def label(raw):
        return " ".join(raw.casefold().split())

    def record(match):
        start, end = match.span(2)
        if match[2].startswith("<"):
            start += 1
            end -= 1
        url = unescape(re.sub(r"\\([()<>])", r"\1", text[start:end]))
        links.append(_Link(start, end, url))
        if match.re is _DEF:
            key = label(match[1])
            if key in definitions:
                raise ValueError(f"Duplicate reference [{key}]")
            definitions.add(key)
        return _mask(match)

    text = _DEF.sub(record, text)
    while True:
        text, count = _INLINE.subn(record, text)
        if not count:
            break
    for match in _BARE.finditer(text):
        url = match[0].rstrip(".,:;!?*~")
        for left, right in ("()", "[]"):
            while url.endswith(right) and url.count(right) > url.count(left):
                url = url[:-1]
        links.append(_Link(match.start(), match.start() + len(url), unescape(url)))
    text = _BARE.sub(_mask, text)
    for caption, key in re.findall(_LABEL + r"\[([^\[\]]*)\]", text):
        if label(key or caption) not in definitions:
            raise ValueError(f"Undefined reference [{key or caption}]")
    if match := re.search(_LABEL + r"\(|^ {0,3}" + _LABEL + ":", text, re.M):
        raise ValueError(f"Ambiguous Markdown link {match[0]}")
    return links


def _parse(text, markdown):
    if markdown:
        text = _unfenced(text)
        text = re.sub(r"<!--.*?-->", _mask, text, flags=re.S)
        headings = _headings(text)
        text = re.sub(r"(?<![\\`])(`+)(?!`).*?(?<!`)\1(?!`)", _mask, text, flags=re.S)
    doc = _HTML(text)
    if markdown:
        doc.anchors.update(headings)
        if doc.tags:
            # Avoid counting attributes twice or editing Markdown in alt text.
            chars = list(text)
            for start, end in doc.tags:
                chars[start:end] = re.sub(r"[^\n]", " ", text[start:end])
            text = "".join(chars)
        doc.links.extend(_markdown(text))
        doc.links.sort()
    return doc


def transform(text, convert, *, markdown=True):
    """Apply convert(url) to destinations only. Use markdown=False for HTML and SVG."""
    result, last = [], 0
    for link in _parse(text, markdown).links:
        if link.start < last:
            raise ValueError("Overlapping link destinations")
        updated = convert(link.url)
        if updated != link.url:
            result.extend((text[last:link.start], escape(updated) if link.html else updated))
            last = link.end
    return "".join(result) + text[last:]


def _project(url, parts, path, projects):
    """Reject alternate spellings that could bypass revision checks."""
    pieces = path.strip("/").casefold().split("/")
    # An unrelated article can have the same slug (e.g. /gimbal-rotation).
    if "github" not in parts.netloc.casefold() and "mickwest" not in pieces:
        return False
    project = next((projects[p.removesuffix(".git")] for p in pieces
                    if p.removesuffix(".git") in projects), None)
    if not project:
        if (pieces[0] == "mickwest" and len(pieces) > 1
                and pieces[1].startswith(("gimbal-", "open-source-analysis"))):
            raise ValueError("Unknown study repository")
        return False
    # The homepage is also linked from the reading instructions. Article
    # navigation is removed before parsing. Evidence still requires revision checks.
    if url == SITE_URL:
        return True
    base = f"/MickWest/{project}"
    if (parts.netloc not in {"github.com", "raw.githubusercontent.com"}
            or parts.scheme != "https" or not url.startswith("https://")
            or not (parts.path == base or parts.path.startswith(base + "/"))
            or ".." in pieces or "." in pieces or "" in pieces):
        raise ValueError("Expected the public GitHub project URL")
    return True


def check(name: str, files: dict[str, bytes], names: set[str]) -> list[str]:
    """Return project URL occurrences. Raise ValueError on a broken reader link."""
    projects = {n.casefold(): n for n in names}
    folders = {"."}
    links, anchors = {}, {}
    for source, body in files.items():
        folder = posixpath.dirname(source)
        while folder and folder not in folders:
            folders.add(folder)
            folder = posixpath.dirname(folder)
        if not source.lower().endswith(MARKDOWN + HTML):
            continue
        try:
            text = body.decode("utf-8-sig")
            if name == "Gimbal-Analysis" and source.endswith(".md"):
                text = article(source, text)
            doc = _parse(text, source.lower().endswith(MARKDOWN))
        except ValueError as error:
            raise ValueError(f"{name}/{source} {error}") from error
        anchors[source] = doc.anchors
        links[source] = [link.url for link in doc.links]

    public = []
    for source, destinations in links.items():
        for url in destinations:
            try:
                parts = urlsplit(url)
                path = unquote(parts.path, errors="strict")
                if (not url or parts.scheme == "file" or len(parts.scheme) == 1
                        or "\\" in path or re.search(r"[\x00-\x1f]", url + path)):
                    raise ValueError("Empty or nonportable address")
                if parts.netloc or parts.scheme:
                    if _project(url, parts, path, projects):
                        public.append(url)
                    continue
                target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
                if (target.startswith(("/", "../")) or target == ".."
                        or any(p.casefold() in projects for p in path.split("/"))):
                    raise ValueError("Link leaves the repository or names a local checkout")
                if target in folders:
                    target = posixpath.normpath(posixpath.join(target, "README.md"))
                elif target not in files or path.endswith("/"):
                    raise ValueError("Missing file or folder")
                fragment = unquote(parts.fragment, errors="strict")
                if fragment and fragment not in anchors.get(target, ()):
                    lines = re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment)
                    if not (lines and target in files and
                            1 <= int(lines[1]) <= int(lines[2] or lines[1]) <= len(files[target].splitlines())):
                        raise ValueError("Unknown section or line range")
            except ValueError as error:
                raise ValueError(f"{name}/{source} {error} in {url!r}") from error
    return public
