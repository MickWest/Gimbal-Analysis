"""Audit the exported tracks without rerunning detection or the original fit.

Angles are clockwise in image coordinates. Left/right use x < 285 vs x >= 285.
The gap test uses x < 263 vs x > 307. Patches, filters and times still overlap.
Counts describe available data, not statistically independent observations.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from sensitivity_checks import SAME_FLOW, compare_json
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "results"
CLOUD = np.array([285, 335.5])
MODELS = ("mean", "rigid", "affine")


def angle(v):
    return np.degrees(np.arctan2(v[..., 1], v[..., 0]))


def estimate(p, endpoints, where):
    """Independent orthogonal Procrustes fits to both ends, using row vectors."""
    x = p - p.mean(0)
    y = endpoints - endpoints.mean(1, keepdims=True)
    u, _, vt = np.linalg.svd(x.T @ y)
    u[:, :, -1] *= np.linalg.det(u @ vt)[:, None]  # Exclude reflections.
    rigid = u @ vt
    affine = np.linalg.pinv(x) @ y
    offset = where - p.mean(0)
    d = (endpoints[1] - endpoints[0]).mean(0)
    predictions = [np.broadcast_to(d, where.shape)]
    for m in (rigid, affine):
        predictions.append(d + offset @ (m[1] - m[0]))
    # Horizontal and vertical basis vectors would turn equally for rigid motion.
    turns = angle(affine[1]) - angle(affine[0])
    return np.stack(predictions), np.diff(angle(rigid[:, 0]))[0], turns


def holdout(p, endpoints, masks):
    """Pool squared errors for the two directions of each split in one window."""
    errors = []
    for train, test in (masks, masks[::-1]):
        pred, _, _ = estimate(p[train], endpoints[:, train], p[test])
        observed = endpoints[1, test] - endpoints[0, test]
        errors.append(np.sum((pred - observed) ** 2, axis=-1))
    return np.hstack(errors).mean(1)


def score(rows):
    # Each window has equal weight even if the number of test points differs.
    data = np.array(rows)
    count, previous = 0, -1
    for start, end in data[:, :2]:
        if start > previous:
            count += 1
            previous = end
    mse = data[:, 3:]
    return {
        "windows": len(rows),
        "disjoint_source_windows": count,
        "test_tracks": int(data[:, 2].sum()),
        "rms_px": dict(zip(MODELS, np.sqrt(mse.mean(0)))),
        "mean_window_rms_px": dict(zip(MODELS, np.sqrt(mse).mean(0))),
        "rigid_beats_mean": int(sum(mse[:, 1] < mse[:, 0])),
        "affine_beats_rigid": int(sum(mse[:, 2] < mse[:, 1])),
    }


def audit(source):
    def read(name):
        return np.genfromtxt(source / name, delimiter=",", names=True)

    motion, tracks = read("local_motion.csv"), read("local_tracks.csv")
    np.testing.assert_array_equal(motion["frame"], np.arange(1031))
    windows = np.split(tracks, np.flatnonzero(np.diff(tracks["frame"])) + 1)
    scores = {}
    early = {"left": [], "right": []}
    directions, turns, disagreement, stationary, reverse = [], [], [], [], []
    inside = 0
    for row, window in zip(motion, windows, strict=True):
        k = window[window["kept"] == 1]
        if len(k) != row["n"] or len(window) != row["candidates"]:
            raise ValueError("Track counts disagree")
        for field in ("frame", "start", "end"):
            if not np.all(window[field] == row[field]):
                raise ValueError(f"Mismatched {field}")
        p = np.c_[k["x"], k["y"]]
        endpoints = np.array(
            [np.c_[k["x_start"], k["y_start"]], np.c_[k["x_end"], k["y_end"]]]
        )
        planes = ConvexHull(p).equations
        inside += int(np.all(planes[:, :2] @ CLOUD + planes[:, 2] <= 1e-6))
        pred, turn, axes = estimate(p, endpoints, CLOUD[None])
        turns.append(turn)
        directions.append(angle(pred[1, 0]))
        disagreement.append(abs(axes[0] - axes[1]))
        d = endpoints[1] - endpoints[0]
        stationary.append(int(sum(np.linalg.norm(d, axis=1) < 1)))
        if pred[1, 0, 0] < 0:
            reverse.append([int(row["frame"]), int(sum(d[:, 0] < 0)), len(k)])
        x, y = p.T
        even = np.arange(len(p)) % 2 == 0
        splits = {
            "alternate": (even, ~even),
            "top_bottom": (y < 335.5, y >= 335.5),
            "left_right": (x < 285, x >= 285),
            "left_right_gap": (x < 263, x > 307),
        }
        if row["frame"] < 500:
            for side, mask in zip(early, splits["left_right"]):
                if mask.sum() >= 8:
                    sub = estimate(p[mask], endpoints[:, mask], CLOUD[None])[0]
                    early[side].append(
                        angle(sub[1, 0])
                        - np.array([row["projected_deg"], row["additive_deg"]])
                    )
        for label, masks in splits.items():
            counts = [int(mask.sum()) for mask in masks]
            if label != "alternate" and min(counts) < 8:
                continue
            mse = holdout(p, endpoints, masks)
            scores.setdefault(label, []).append(
                (row["start"], row["end"], sum(counts), *mse)
            )

    np.testing.assert_allclose(turns, motion["turn_deg"], atol=1e-4, rtol=0)
    np.testing.assert_allclose(directions, motion["cloud_deg"], atol=1e-3, rtol=0)
    actual = np.sqrt(np.array(scores["alternate"])[:, 3:])
    expected = np.array([motion[m + "_test_px"] for m in MODELS]).T
    np.testing.assert_allclose(actual, expected, atol=1e-4, rtol=0)
    for side, errors in early.items():
        axial = (np.array(errors) + 90) % 180 - 90
        projected, additive = np.sqrt(np.mean(axial**2, 0))
        early[side] = {
            "windows": len(errors),
            "projected_rms_deg": projected,
            "additive_rms_deg": additive,
        }
    return {
        "windows": len(windows),
        "candidates": len(tracks),
        "retained": int(tracks["kept"].sum()),
        "cloud_in_convex_hull": inside,
        "median_abs_affine_axis_disagreement_deg": np.median(disagreement),
        "early_median_abs_affine_axis_disagreement_deg": np.median(disagreement[:500]),
        "subpixel_chords": sum(stationary),
        "subpixel_chords_before_900": sum(stationary[:900]),
        "negative_x_frame_left_total": reverse,
        "negative_x_tracks": sum(r[1] for r in reverse),
        "tracks_in_negative_x_windows": sum(r[2] for r in reverse),
        "early_side_fits": early,
        "holdout": {name: score(rows) for name, rows in scores.items()},
    }


def run(source, out):
    out.mkdir(exist_ok=True)
    data = audit(source)
    name = "spatial_check.json"
    (out / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    compare_json(json.loads((REFERENCE / name).read_text()), data, "spatial_check", SAME_FLOW)
    print("PASS: SVD turns, directions, held-out errors and spatial checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", action="store_true", help="Read both CSVs from out/")
    args = parser.parse_args()
    out = ROOT / "out"
    run(out if args.fresh else REFERENCE, out)
