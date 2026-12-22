"""Check published geometry without NumPy, SciPy, OpenCV or FFmpeg."""

import cmath
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def measure(points):
    start, end = points[0], points[-1]
    axis = end - start
    if not abs(axis):
        raise ValueError("Coincident endpoints")
    relative = [(p - start) * axis.conjugate() / abs(axis) for p in points]
    peak = max(range(len(points)), key=lambda i: abs(relative[i].imag))
    return relative, peak


def residual(path, matches, name):
    poses = {}
    for row in path:
        center = complex(float(row["x_px"]), float(row["y_px"]))
        angle = math.radians(float(row["rotation_deg"]))
        poses[int(row["frame"])] = center, cmath.rect(1, angle)

    def place(f, x, y):
        center, rotation = poses[f]
        return center + rotation * complex(x - 317.5, y - 241.5)

    errors = []
    for a, b, x, y, u, v in matches:
        if (name == "short" and b - a != 5) or (name == "long" and b - a < 10):
            continue
        if (name == "upper" and y >= 337) or (name == "lower" and y < 337):
            continue
        errors.append(abs(place(a, x, y) - place(b, u, v)) ** 2)
    return len(errors), math.sqrt(math.fsum(errors) / len(errors))


def read_matches(path):
    with path.open() as stream:
        table = csv.reader(stream)
        next(table)
        return [tuple(map(float, row[:6])) for row in table]


def audit(folder):
    matches = read_matches(folder / "matches.csv")
    padded = read_matches(folder / "padded_matches.csv")
    with (folder / "paths.csv").open() as f:
        rows = list(csv.DictReader(f))
    summary = json.loads((folder / "summary.json").read_text())
    fits = summary["fits"]
    methods = {
        "images",
        "bank",
        "pitch3.1",
        "pitch3.6",
        "pitch4.1",
        "upper",
        "lower",
        "long",
        "short",
        "padded",
    }
    if {row["method"] for row in rows} != methods or set(fits) != methods:
        raise ValueError("Missing paths")
    if len({m[:2] for m in matches}) != summary["pairs"]:
        raise ValueError("Inconsistent pair count")
    for name, stats in fits.items():
        path = [row for row in rows if row["method"] == name]
        if [int(r["frame"]) for r in path] != list(range(0, 1031, 5)):
            raise ValueError("Missing or reordered path rows")
        centers = [complex(float(r["x_px"]), float(r["y_px"])) for r in path]
        relative, peak = measure(centers)
        moved, _ = measure([p * complex(0.6, 0.8) + complex(77, -93) for p in centers])
        values = [(a, b) for a, b in zip(moved, relative)]
        n, rms = residual(path, padded if name == "padded" else matches, name)
        values.extend([(n, stats["points"]), (rms, stats["rms_px"])])
        values.extend(
            (z, complex(float(r["along_px"]), float(r["bow_px"])))
            for z, r in zip(relative, path)
        )
        travel = centers[-1] - centers[0]
        values.extend(
            [
                (relative[peak].imag, stats["bow_px"]),
                (peak * 5, stats["peak_frame"]),
                (abs(travel), stats["chord_px"]),
                (travel.real, stats["dx_px"]),
                (travel.imag, stats["dy_px"]),
            ]
        )
        if name == "bank" or name.startswith("pitch"):
            values.append((travel.imag * 0.35 / 428, stats["conditional_down_deg"]))
        if name == "pitch3.6":
            for d in (-0.5, 0, 0.5):
                shifted = travel * cmath.rect(1, math.radians(d))
                print(
                    f"Axis test {d:+.1f} deg: {shifted.imag * 0.35 / 428:.5f} deg apparent down"
                )
        if not all(abs(a - b) < 1e-7 for a, b in values):
            raise ValueError(f"Inconsistent geometry for {name}")
    print(
        f"PASS: {len(fits)} paths, patch residuals, chord distances, rigid rotation and conditional conversions"
    )
    return summary


def compare(result):
    saved = json.loads((ROOT / "results" / "summary.json").read_text())
    limits = {
        "points": 100,
        "bow_px": 10,
        "chord_px": 15,
        "rms_px": 0.05,
        "dx_px": 20,
        "dy_px": 40,
        "conditional_down_deg": 0.01,
    }
    discrepancies = []
    if abs(result["pairs"] - saved["pairs"]) > 5 or set(result["fits"]) != set(
        saved["fits"]
    ):
        discrepancies.append("pair count or method list")
    for name, target in saved["fits"].items():
        for key, tol in limits.items():
            if key not in target:
                continue
            actual = result["fits"][name][key]
            if not abs(actual - target[key]) <= tol:
                discrepancies.append(
                    f"{name} {key}: got {actual}, expected {target[key]} +/- {tol}"
                )
    if discrepancies:
        raise ValueError("\n".join(discrepancies))
    print("PASS: fit summaries within the comparison limits")


if __name__ == "__main__":
    try:
        audit(ROOT / "results")
        print("NOT RUN: video decoding, cloud matching, display reading and refitting")
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"FAIL: {error}")
