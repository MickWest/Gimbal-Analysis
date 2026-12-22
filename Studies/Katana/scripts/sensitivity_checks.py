"""Run the sensitivity tests and compare the exported values."""

import csv
import json
import math
from itertools import zip_longest
from pathlib import Path

import conditioning
import diagnostics
import geometry

REFERENCE = Path(__file__).resolve().parents[1] / "results"
TABLES = (
    "columns",
    "residuals",
    "diagnostics",
    "centroids",
    "five_frame_shifts",
    "conditioning",
)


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


def compare_json(a, b, key="geometry"):
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for k in a:
            compare_json(a[k], b[k], f"{key}.{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for k in range(len(a)):
            compare_json(a[k], b[k], f"{key}[{k}]")
    elif (
        not isinstance(a, (int, float))
        or not isinstance(b, (int, float))
        or not same(a, b)
    ):
        raise ValueError(f"{key}: expected {a}, got {b}")


def compare(out):
    for name in TABLES:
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
    print("PASS: six sensitivity tables and geometry.json agree within 1e-5 absolute")


def run(source, out, frames):
    geometry.run(source, out, frames)
    diagnostics.run(source, out)
    conditioning.run(source, out)
    compare(out)


if __name__ == "__main__":
    from extract import ROOT, decode

    run(REFERENCE, ROOT / "out", decode())
    print("Used the published matches and poses. No new cloud extraction.")
