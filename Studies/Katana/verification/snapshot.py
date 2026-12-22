"""Record or check named files from the Katana study folder. Python 3.11, standard library."""

import argparse
import hashlib
import re
from pathlib import Path

ROOT = Path.cwd()


def local(name):
    path = Path(name)
    if (
        path.is_absolute()
        or ".." in path.parts
        or not path.parts
        or any(c in name for c in "\r\n\\")
        or ".git" in path.parts
    ):
        raise ValueError(f"Use a relative project path with forward slashes: {name!r}")
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError(f"Symlinks not supported: {name}")
    return ROOT / path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("save", "check"))
    parser.add_argument("manifest")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()
    manifest = local(args.manifest)
    if args.mode == "save":
        if not args.files:
            parser.error("List each input or script to record.")
        names = sorted({local(p).relative_to(ROOT).as_posix() for p in args.files})
        lines = [f"{digest(local(p))}  {p}\n" for p in names]
        with manifest.open("x", encoding="utf-8", newline="\n") as stream:
            stream.writelines(lines)
        print(f"Recorded {len(names)} files in {args.manifest}")
        return
    if args.files:
        parser.error("Check takes the manifest only.")
    lines = manifest.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("Empty file list")
    failures = 0
    for line in lines:
        expected, sep, name = line.partition("  ")
        if not sep or not re.fullmatch("[0-9a-f]{64}", expected):
            raise ValueError("Invalid manifest row")
        path = local(name)
        if not path.is_file() or digest(path) != expected:
            print("CHANGED" if path.is_file() else "MISSING", name)
            failures += 1
    if failures:
        raise ValueError(f"Review {failures} differences before reusing a result")
    print(f"MATCH: {len(lines)} listed files. No analysis was run.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from exc
