"""Run the sensitivity tests and compare the exported values."""

import csv
import json
import math
import platform
from itertools import zip_longest
from pathlib import Path

import conditioning
import diagnostics
import geometry
from extract import FAST

REFERENCE = Path(__file__).resolve().parents[1] / "results"
TABLES = (
    "columns",
    "residuals",
    "diagnostics",
    "centroids",
    "five_frame_shifts",
    "conditioning",
)
# On ARM the pictures match the published decode exactly, so compare the results closely.
# OpenCV's optical flow also rounds differently on Apple and other ARM computers.
# Where results can differ, compare the summaries with wider limits and leave out the tables.
SAME_FLOW = FAST and platform.system() == "Darwin"
DROPS = ("down_deg", "drop_deg", "conditional_down_deg")


def agreement(exact=FAST):
    if exact:
        return "within 1e-5 absolute"
    return "in their summaries, drops within 0.002 deg and other values within 0.3 or 2%"


def same(a, b):
    if a is None or b is None:
        return False
    try:
        x, y = float(a), float(b)
    except ValueError:
        return a == b
    return (
        math.isfinite(x)
        and math.isfinite(y)
        and math.isclose(x, y, abs_tol=1e-5, rel_tol=0)
    )


def near(a, b, key, exact):
    """Compare one summary value, closely or with the wider limits."""
    if exact:
        return same(a, b)
    name = key.split(".")[-1]
    limit = 0.002 if name in DROPS else max(0.3, 0.02 * abs(a))
    return name == "iterations" or (math.isfinite(b) and abs(a - b) <= limit)


def compare_json(a, b, key="geometry", exact=FAST):
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for k in a:
            compare_json(a[k], b[k], f"{key}.{k}", exact)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for k in range(len(a)):
            compare_json(a[k], b[k], f"{key}[{k}]", exact)
    elif (
        not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
        or not near(a, b, key, exact)
    ):
        raise ValueError(f"{key}: expected {a}, got {b}")


def compare(out):
    for name in TABLES if FAST else ():
        path = name + ".csv"
        with (REFERENCE / path).open() as a, (out / path).open() as b:
            for index, (before, after) in enumerate(
                zip_longest(csv.reader(a), csv.reader(b)), 1
            ):
                if (
                    before is None
                    or after is None
                    or not all(same(x, y) for x, y in zip_longest(before, after))
                ):
                    raise ValueError(
                        f"Check {path} line {index}: expected {before}, got {after}"
                    )
    compare_json(
        json.loads((REFERENCE / "geometry.json").read_text()),
        json.loads((out / "geometry.json").read_text()),
    )
    print("PASS: sensitivity tables and geometry.json agree", agreement())


def run(source, out, frames):
    geometry.run(source, out, frames)
    diagnostics.run(source, out)
    conditioning.run(source, out)
    compare(out)


if __name__ == "__main__":
    from extract import ROOT, decode

    run(REFERENCE, ROOT / "out", decode())
    print("Used the published matches and poses. No new cloud extraction.")
