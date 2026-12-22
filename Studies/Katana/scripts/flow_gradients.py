"""Compare forward motion of cloud patches under two proposed leveling rules.

Run after generating out/orientation_paths.csv. Positive turns are clockwise.
All summaries give each frame pair equal weight. Overlapping pairs share data.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FRAMES = range(0, 1031, 5)


def rotations(path, method):
    with path.open() as stream:
        entries = [
            (int(r["frame"]), float(r["rotation_deg"]))
            for r in csv.DictReader(stream)
            if r["method"] == method
        ]
    if sorted(f for f, _ in entries) != list(FRAMES):
        raise ValueError(f"Incomplete or duplicate frame in {method}")
    result = {}
    for f, angle in entries:
        if not np.isfinite(angle):
            raise ValueError(f"Invalid rotation at frame {f}")
        c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
        result[f] = np.array([[c, -s], [s, c]])
    return result


def turn(matrix):
    """Angle of the closest rotation to a 2D matrix in Frobenius norm."""
    return float(np.degrees(np.arctan2(matrix[1, 0] - matrix[0, 1], matrix.trace())))


def measure(start, end):
    # Centering removes translations, including the choice of image center.
    x = start - start.mean(axis=0)
    y = end - end.mean(axis=0)
    fit, _, rank, singular = np.linalg.lstsq(x, y, rcond=None)
    m = fit.T  # forward map for column vectors
    if rank != 2 or np.linalg.det(m) <= 0:
        raise ValueError("Rank-deficient patch layout or invalid affine map")
    a, b, c, d = m.ravel()
    # The rigid fit weights each sampled point equally. The polar angle gives
    # equal weight to two perpendicular unit vectors under the fitted map.
    cross = y.T @ x
    return {
        "matches": len(x),
        "layout_condition": singular[0] / singular[1],
        "horizontal_turn_deg": np.degrees(np.arctan2(c, a)),
        "vertical_turn_deg": np.degrees(np.arctan2(-b, d)),
        "rigid_turn_deg": turn(cross),
        "polar_turn_deg": turn(m),
        "similarity_scale": np.hypot(cross.trace(), cross[1, 0] - cross[0, 1])
        / np.sum(x * x),
        "dx_per_100_right": 100 * (a - 1),
        "dx_per_100_down": 100 * b,
        "dy_per_100_right": 100 * c,
        "dy_per_100_down": 100 * (d - 1),
        "cross_sum_per_100": 100 * (b + c),
    }


def summarize(rows):
    summary = {}
    for lag in (5, 10, 15):
        group = [r for r in rows if r["f1"] - r["f0"] == lag]
        if not group:
            raise ValueError(f"Missing {lag}-frame pairs")
        if lag == 5:
            if [r["f0"] for r in group] != list(FRAMES)[:-1]:
                raise ValueError("Five-frame chain is incomplete")
            # Registration applies the inverse of forward patch motion.
            summary["extra_alignment_deg"] = -sum(r["rigid_turn_deg"] for r in group)
        summary[str(lag)] = {
            "pairs": len(group),
            "matches": sum(r["matches"] for r in group),
            "negative_cross_sum": sum(int(r["cross_sum_per_100"] < 0) for r in group),
            "max_layout_condition": max(r["layout_condition"] for r in group),
            "mean": {
                k: float(np.mean([r[k] for r in group]))
                for k in group[0]
                if k not in ("method", "f0", "f1", "matches", "layout_condition")
            },
        }
    return summary


def run(source, out):
    source, out = Path(source), Path(out)
    pairs = defaultdict(list)
    with (source / "matches.csv").open() as stream:
        for r in csv.DictReader(stream):
            i, j = int(r["f0"]), int(r["f1"])
            if i not in FRAMES or j not in FRAMES or j - i not in (5, 10, 15):
                raise ValueError(f"Unexpected frame pair {i}, {j}")
            pairs[i, j].append([float(r[k]) for k in ("x0", "y0", "x1", "y1")])

    rows, summary = [], {}
    for method, path in (
        ("pitch3.6", source / "paths.csv"),
        ("projected", out / "orientation_paths.csv"),
    ):
        rot = rotations(path, method)
        current = []
        for (i, j), points in sorted(pairs.items()):
            p = np.asarray(points)
            if not np.isfinite(p).all():
                raise ValueError(f"Nonfinite coordinates in {i}, {j}")
            stats = measure(p[:, :2] @ rot[i].T, p[:, 2:] @ rot[j].T)
            current.append({"method": method, "f0": i, "f1": j, **stats})
        summary[method] = summarize(current)
        rows.extend(current)

    with (out / "flow_gradients.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (out / "flow_gradients.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    return summary


if __name__ == "__main__":
    run(ROOT / "results", ROOT / "out")
