"""Rebuild everything in out/ without changing the reference files."""

import sys

from analyze import analyze
from check import audit, compare
from extract import ROOT, extract, match_clouds
from sensitivity_checks import run as sensitivity
from rotation_study import run as orientation_tests

from figures import draw


def run():
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    frames, _, _, _ = extract(out)
    match_clouds([frames[0]] * 2 + frames[:-2], out, "padded_")
    analyze(out, out)
    draw(frames, out)
    result = audit(out)
    compare(result)
    sensitivity(out, out, frames)
    orientation_tests(out, out, frames)
    print("See out/summary.json and out/katana.png")


if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"FAIL: {error}")
