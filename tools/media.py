"""Verify or restore Gimbal videos and survey archives. Python 3.11+, no dependencies.

The default check needs no network. Use check --viewing for signed-out GitHub
attachments and YouTube metadata. Use restore --github ID for an exact attachment.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[1]
PROJECT = "MickWest/Gimbal-Analysis"
TAG = "media-v1"
BLOCK = 1024 * 1024
GH = re.compile(r"https://github\.com/user-attachments/assets/[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}")
YT = re.compile(r"https://www\.youtube\.com/watch\?v=[A-Za-z0-9_-]{11}")


def require(condition, error):
    if not condition:
        raise ValueError(error)


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def match(path, entry, prefix=""):
    require(path.is_file() and path.stat().st_size == entry[prefix + "bytes"] and
            checksum(path) == entry[prefix + "sha256"], f"Missing or changed file {path}")


def target(root, name):
    # Allow only ordinary paths inside the checkout. No symlinks, including parents.
    require(all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", part)
                for part in name.split("/")), f"Invalid media path {name}")
    path = root / name
    require(path.resolve() == path and not path.is_symlink(), f"Indirect path {path}")
    return path


def release(name):
    return f"https://github.com/{PROJECT}/releases/download/{TAG}/{name}"


def validate(entry, root):
    key = entry["id"]
    require(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", key), f"Invalid ID {key}")
    name = entry["asset"]
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.(?:mp4|zip)", name), f"Invalid name {name}")
    require(entry["download"] in (None, release(name)), f"Invalid download for {key}")
    require(isinstance(entry["paths"], list) and entry["paths"], f"Missing destinations for {key}")
    for path in entry["paths"]:
        require(target(root, path).suffix.lower() == Path(name).suffix, f"Wrong extension {path}")
    for prefix in ("", "poster_", "github_"):
        if prefix and not entry[prefix[:-1]]:
            continue
        size = entry[prefix + "bytes"]
        require(type(size) is int and 0 < size < 2**31 and
                re.fullmatch(r"[0-9a-f]{64}", entry[prefix + "sha256"]), f"Invalid size or hash for {key}")
    if name.endswith(".mp4"):
        require(entry["poster"] in {f"Media/posters/{key}.jpg", f"Media/posters/{key}.png"},
                f"Wrong poster for {key}")
        match(target(root, entry["poster"]), entry, "poster_")
        if entry["github"] is not None:
            require(GH.fullmatch(entry["github"]), f"Invalid GitHub video for {key}")
        if entry["youtube"] is not None:
            require(YT.fullmatch(entry["youtube"]), f"Invalid YouTube video for {key}")
    else:
        require(all(entry[k] is None for k in ("poster", "github", "youtube")), f"Video fields on {name}")


def load(root=ROOT):
    root = root.resolve()
    manifest = json.loads(target(root, "Media/manifest.json").read_bytes())
    require(manifest["repository"] == PROJECT and manifest["tag"] == TAG, "Unexpected repository or tag")
    entries = manifest["assets"]
    require(isinstance(entries, list) and entries, "No media listed")
    seen = set()
    for entry in entries:
        validate(entry, root)
        for field in ("id", "asset", "github", "youtube", "paths"):
            values = entry[field] if field == "paths" else [entry[field]]
            for value in values:
                if value is not None:
                    key = (field, value.casefold() if field != "youtube" else value)
                    require(key not in seen, f"Duplicate {field} {value}")
                    seen.add(key)
    return entries


class AssetRedirect(HTTPRedirectHandler):
    """GitHub redirects public attachments and release files to signed media URLs."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urlsplit(newurl)
        require(u.scheme == "https" and (
            u.netloc in {"github.com", "release-assets.githubusercontent.com",
                         "objects.githubusercontent.com", "private-user-images.githubusercontent.com",
                         "user-images.githubusercontent.com", "secured-user-images.githubusercontent.com",
                         "www.youtube.com"} or
            re.fullmatch(r"github-production-(?:release-asset|user-asset)-[\da-f]+\.s3\.amazonaws\.com", u.netloc)),
            "Unexpected download redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def get(url, out, limit):
    opener = build_opener(AssetRedirect())
    with opener.open(Request(url, headers={"User-Agent": "Gimbal-media-check/1"}), timeout=60) as response:
        require(response.status == 200, f"Unsuccessful response from {url}")
        total = 0
        while block := response.read(BLOCK):
            total += len(block)
            require(total <= limit, f"Oversized response from {url}")
            out.write(block)
        return total


def fetch(entry, dest, kind="download"):
    url = entry[kind]
    require(url, f"No public URL for {entry['id']}. Use --cache to restore a local copy.")
    if kind == "youtube":
        # YouTube transcodes. Check public metadata and keep the source hash separate.
        url = "https://www.youtube.com/oembed?" + urlencode({"url": url, "format": "json"})
        with dest.open("xb") as f:
            get(url, f, BLOCK)
        metadata = json.loads(dest.read_bytes())
        require(metadata["type"] == "video" and metadata["provider_name"] == "YouTube",
                f"Expected YouTube metadata for {entry['id']}")
        return metadata
    else:
        prefix = "github_" if kind == "github" else ""
        with dest.open("xb") as f:
            get(url, f, entry[prefix + "bytes"])
        match(dest, entry, prefix)


def youtube_title(entry, metadata):
    """Check the oEmbed player ID. A catalog heading can differ from the upload title."""
    video_id = entry["youtube"].rsplit("=", 1)[1]
    player = re.search(r"""<iframe\b[^>]*\ssrc=["']https://www\.youtube\.com/embed/([\w-]+)[?"']""",
                       metadata.get("html", ""))
    require(player and player[1] == video_id, f"Wrong YouTube video for {entry['id']}")
    title = metadata.get("title")
    require(isinstance(title, str) and title.strip(), f"Missing YouTube title for {entry['id']}")
    if "youtube_title" in entry:
        require(title == entry["youtube_title"], f"Changed YouTube title for {entry['id']}")
    return title


def online(entry, *, viewing=False):
    kinds = ("github", "youtube") if viewing else ("download", "github", "youtube")
    with TemporaryDirectory() as temp:
        for kind in kinds:
            if entry[kind]:
                metadata = fetch(entry, Path(temp) / kind, kind)
                if viewing:
                    detail = youtube_title(entry, metadata) if kind == "youtube" else "GitHub size and SHA-256 match"
                    print(f"{entry['id']} — {detail}")


def install(source, path, entry):
    """Never overwrite an existing analysis file, even on an interrupted restore."""
    if path.exists():
        match(path, entry)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent) as temp:
        with source.open("rb") as f:
            shutil.copyfileobj(f, temp, BLOCK)
        temp.flush()
        match(Path(temp.name), entry)
        os.link(temp.name, path)


def process(root, entries, *, restore=False, cache=None, remote=False, github=False):
    """All local input checks precede any writes."""
    if github:
        require(restore and not remote and not cache, "Choose one restore source")
    missing = {}
    for row in entries:
        for name in row["paths"]:
            dest = target(root, name)
            if dest.exists():
                match(dest, row)
            else:
                missing.setdefault(row["id"], []).append(dest)
        if cache:
            match(target(cache, row["asset"]), row)
        if github:
            require(row["github"] and row["github_bytes"] == row["bytes"]
                    and row["github_sha256"] == row["sha256"],
                    f"No exact GitHub attachment for {row['id']}")
        if remote:
            require(row["download"], f"Awaiting release of {row['asset']}")
    for row in entries:
        if not restore:
            if remote:
                online(row)
            continue
        if row["id"] not in missing:
            continue
        with TemporaryDirectory() as tmp:
            if cache:
                source = target(cache, row["asset"])
            else:
                require(remote or github, "Supply a cache or request a download")
                source = Path(tmp)/row["asset"]
                fetch(row, source, "github" if github else "download")
            for dest in missing[row["id"]]:
                install(source, dest, row)
    return sum(map(len, missing.values()))


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(required=True, dest="action")
    check = actions.add_parser("check", help="Check manifest, posters and any restored files")
    check.add_argument("--cache", type=Path, help="Also require the named originals in this folder")
    network = check.add_mutually_exclusive_group()
    network.add_argument("--online", action="store_true", help="Check released originals and viewing links")
    network.add_argument("--viewing", action="store_true",
                         help="Check GitHub video bytes and YouTube metadata without fetching releases")
    restore = actions.add_parser("restore", help="Put verified copies in the original study folders")
    source = restore.add_mutually_exclusive_group(required=True)
    source.add_argument("--cache", type=Path, help="Folder with the original release files")
    source.add_argument("--download", action="store_true", help="Fetch from this project's GitHub release")
    source.add_argument("--github", action="store_true", help="Restore exact GitHub attachments only")
    for cmd in (check, restore):
        cmd.add_argument("ids", nargs="*", help="Asset IDs. Defaults to all.")
    args = cli.parse_args(argv)
    entries = load()
    unknown = set(args.ids) - {entry["id"] for entry in entries}
    require(not unknown, f"Unknown IDs {sorted(unknown)}")
    selected = [row for row in entries if not args.ids or row["id"] in args.ids]
    restoring = args.action == "restore"
    remote = args.download if restoring else args.online
    github = restoring and args.github
    if github and not args.ids:
        selected = [row for row in selected if row["github"]]
        require(selected, "No GitHub attachments listed")
    count = process(ROOT, selected, restore=restoring, github=github,
                    cache=args.cache.resolve() if args.cache else None, remote=remote)
    print(f"Checked {len(selected)} media entries.")
    if not restoring and args.viewing:
        videos = [row for row in selected if row["asset"].endswith(".mp4")]
        require(videos, "No videos selected")
        for row in videos:
            require(row["github"] or row["youtube"], f"No viewing link for {row['id']}")
        for row in videos:
            online(row, viewing=True)
        print(f"Checked viewing links for {len(videos)} videos.")
    if restoring:
        print(f"Restored {count} files.")
    elif count:
        print(f"{count} original files are external. Use restore for a local copy.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Media check stopped. {error}")
