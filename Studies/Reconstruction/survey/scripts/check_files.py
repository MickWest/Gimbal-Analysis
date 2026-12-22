"""Verify the survey files in Git and any separately distributed files present."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]


def separate_files(files):
    """Only cataloged videos and fit archives can be absent from a checkout."""
    prefix = ROOT.relative_to(REPO).as_posix() + "/"
    catalog = json.loads((REPO / "Media/manifest.json").read_bytes())
    separate = set()
    for asset in catalog["assets"]:
        for path in asset["paths"]:
            if not path.startswith(prefix):
                continue
            name = path.removeprefix(prefix)
            video = name.startswith("media/") and name.endswith(".mp4")
            archive = name.startswith("results/survey/records-") and name.endswith(".zip")
            expected = {"bytes": asset["bytes"], "sha256": asset["sha256"]}
            if not (video or archive) or name in separate or files.get(name) != expected:
                raise ValueError(f"Survey inventory and media catalog disagree at {name}")
            separate.add(name)
    if separate != {name for name in files if name.endswith((".mp4", ".zip"))}:
        raise ValueError("Survey inventory and media catalog list different assets")
    return separate


def verify(full=False):
    files = json.loads((ROOT / "PublicationManifest.json").read_bytes())["files"]
    separate = separate_files(files)
    bundled = len(files) - len(separate)
    if not bundled:
        raise ValueError("No survey files in inventory")
    missing = []
    for name, info in files.items():
        path = ROOT / name
        if not path.is_relative_to(ROOT) or path.resolve() != path or path.is_symlink():
            raise ValueError(f"Invalid survey path {name}")
        if name in separate and not path.exists():
            missing.append(name)
            continue
        if not path.is_file():
            raise ValueError(f"Missing survey file {name}")
        with path.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        if path.stat().st_size != info["bytes"] or digest != info["sha256"]:
            raise ValueError(f"Changed survey file {name}")
    print(f"Checked {bundled} bundled survey files and "
          f"{len(separate) - len(missing)} of {len(separate)} separate files.")
    if full and missing:
        raise ValueError("Missing survey assets for --full: " + ", ".join(missing))
    return bundled


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Require every survey video and fit archive")
    verify(parser.parse_args().full)
