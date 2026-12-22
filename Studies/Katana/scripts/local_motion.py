"""Measure local cloud motion on every decoded frame, independently of leveling.

All coordinate pairs use native image pixels (x right, y down). Angles are
degrees clockwise from right, velocities are pixels per decoded frame.
Run after reproduce.py with --fresh or use the supplied display.csv by default.
"""

import argparse
import csv
import json

import cv2
import numpy as np
from extract import ROOT, decode
from orientation import angles, texture
from sensitivity_checks import SAME_FLOW, agreement, compare_json
from streaks import sin_cos_slope
from track_check import ORIGIN, prepare, shift

CLOUD = np.array([285, 335.5])
CENTER = np.array([317.5, 241.5])
REFERENCE = ROOT / "results"
HALF_WINDOWS = (5, 3, 7)
MARGIN = 23


def follow(a, b, p):
    if a is b:
        return p, np.ones(len(p), bool), np.zeros(2)
    seed = shift(a, b)
    options = {
        "winSize": (41, 41),
        "maxLevel": 1,
        "flags": cv2.OPTFLOW_USE_INITIAL_FLOW,
        "minEigThreshold": 1e-5,
    }
    q, ok, error = cv2.calcOpticalFlowPyrLK(a, b, p, p + seed, **options)
    back, rev, _ = cv2.calcOpticalFlowPyrLK(b, a, q, q - seed, **options)
    valid = (ok & rev).ravel().astype(bool)
    valid &= (q >= MARGIN).all(1) & (q < np.array(a.shape[::-1]) - MARGIN).all(1)
    valid &= np.linalg.norm(back - p, axis=1) <= 1
    valid &= error.ravel() <= 22
    valid &= np.linalg.norm(q - p - seed, axis=1) <= 10
    return q, valid, seed


def rotation(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s], [s, c]])


def rigid(p, q):
    """Best 2-D rigid map from the central frame to one endpoint."""
    x, y = p - p.mean(0), q - q.mean(0)
    angle = np.arctan2(x[:, 0] @ y[:, 1] - x[:, 1] @ y[:, 0], (x * y).sum())
    return angle, rotation(angle)


def fit(p, a, b, where):
    """Predict the endpoint chord at any points in the central image."""
    left, r0 = rigid(p, a)
    right, r1 = rigid(p, b)
    turn = np.degrees(right - left)
    d = b - a
    offset = where - p.mean(0)
    translation = np.broadcast_to(d.mean(0), where.shape)
    velocity_gradient = np.linalg.lstsq(p - p.mean(0), d - d.mean(0), rcond=None)[0]
    return turn, {
        "mean": translation,
        "rigid": translation + offset @ (r1 - r0).T,
        "affine": translation + offset @ velocity_gradient,
    }


def heading(v):
    return np.degrees(np.arctan2(v[..., 1], v[..., 0]))


def axial(x):
    return (x + 90) % 180 - 90


def rms(x):
    return float(np.sqrt(np.mean(x**2)))


def controls():
    # Recover the same translation around CLOUD regardless of where points lie.
    p = np.array([[170, 320], [185, 335], [353, 370], [390, 322]], float)
    v = np.array([-7.0, 2.0])
    a = CLOUD - v / 2 + (p - CLOUD) @ rotation(np.deg2rad(-1)).T
    b = CLOUD + v / 2 + (p - CLOUD) @ rotation(np.deg2rad(1)).T
    turn, d = fit(p, a, b, CLOUD[None])
    np.testing.assert_allclose(turn, 2, atol=1e-10)
    np.testing.assert_allclose(d["rigid"][0], v, atol=1e-10)
    np.testing.assert_allclose(heading(v), 164.0546041)
    np.testing.assert_allclose(axial(heading(v)), -15.9453959)
    # A vertical shear alone can also produce a fitted turn.
    q = p.copy()
    q[:, 1] += 0.01 * (p[:, 0] - CLOUD[0])
    turn, d = fit(p, p, q, p)
    if turn < 0.3 or rms(d["affine"] - (q - p)) > 1e-10:
        raise ValueError("Unexpected shear control")


def measure(images, i, p, half, tracks):
    start, end = max(0, i - half), min(len(images) - 1, i + half)
    span = end - start
    a, good_a, seed_a = follow(images[i], images[start], p)
    b, good_b, seed_b = follow(images[i], images[end], p)
    good = good_a & good_b
    if good.sum() < 8:
        if tracks is None:
            return None
        raise ValueError(f"Too few tracks at frame {i}, half-width {half}")
    p, a, b = (points[good] + ORIGIN for points in (p, a, b))

    # Some background patches barely move even when neighboring texture
    # moves tens of pixels. Keep both fits and all candidate tracks.
    def deviation(d):
        return np.linalg.norm(d - np.median(d, axis=0), axis=1)

    distance = np.maximum(deviation(a - p), deviation(b - p))
    keep = distance <= 4
    if keep.sum() < 8:
        if tracks is None:
            return None
        raise ValueError(f"Too few consistent tracks at frame {i}, half-width {half}")
    if tracks is not None:
        uncut_turn, uncut = fit(p, a, b, CLOUD[None])
        d = b - a
        for j, xy in enumerate(p):
            tracks.writerow(
                [
                    i,
                    start,
                    end,
                    int(keep[j]),
                    *(
                        f"{x:.5f}"
                        for x in (
                            *xy,
                            *a[j],
                            *b[j],
                            *d[j] / span,
                            heading(d[j]),
                            distance[j],
                        )
                    ),
                ]
            )
    candidates = len(p)
    p, a, b = p[keep], a[keep], b[keep]
    turn, fields = fit(p, a, b, np.vstack([CLOUD, CENTER, p]))
    row = {
        "frame": i,
        "start": start,
        "end": end,
        "n": len(p),
        "x_span": np.ptp(p[:, 0]),
        "y_span": np.ptp(p[:, 1]),
        "turn_deg": turn,
        "turn_deg_per_frame": turn / span,
    }
    for label, model, k in (
        ("raw", "mean", 0),
        ("cloud", "rigid", 0),
        ("center", "rigid", 1),
        ("cloud_affine", "affine", 0),
        ("center_affine", "affine", 1),
    ):
        v = fields[model][k] / span
        row.update(
            {label + "_vx": v[0], label + "_vy": v[1], label + "_deg": heading(v)}
        )
    row["cloud_px"] = np.linalg.norm(fields["rigid"][0])
    if tracks is not None:
        d = b - a
        row["candidates"] = candidates
        row["seed_start_x"], row["seed_start_y"] = seed_a
        row["seed_end_x"], row["seed_end_y"] = seed_b
        row["uncut_turn_deg"] = uncut_turn
        row["uncut_cloud_deg"] = heading(uncut["rigid"][0])
        # Alternate detector rank after matching. Predict tracks excluded from
        # each fit. Overlapping spatial patches are still correlated.
        errors = {name: [] for name in fields}
        for parity in (0, 1):
            test = np.arange(len(p)) % 2 == parity
            _, predictions = fit(p[~test], a[~test], b[~test], p[test])
            for name, value in predictions.items():
                errors[name].extend(np.linalg.norm(value - d[test], axis=1))
        for name, err in errors.items():
            row[name + "_test_px"] = rms(np.array(err))
    return row


def summary(table):
    def describe(selected):
        t = {name: column[selected] for name, column in table.items()}
        direction = t["cloud_deg"]
        data = {
            "n": len(direction),
            "tracks": int(t["n"].sum()),
            "candidates": int(t["candidates"].sum()),
            "median_uncut_turn_change_deg": float(
                np.median(abs(t["uncut_turn_deg"] - t["turn_deg"]))
            ),
            "median_center_affine_vs_center_deg": float(
                np.median(abs(axial(t["center_affine_deg"] - t["center_deg"])))
            ),
            "min_tracks": int(t["n"].min()),
            "median_tracks": float(np.median(t["n"])),
            "min_x_span": float(t["x_span"].min()),
            "median_displacement_px": float(np.median(t["cloud_px"])),
            "median_turn_deg": float(np.median(t["turn_deg"])),
            "median_abs_turn_deg": float(np.median(abs(t["turn_deg"]))),
            "turn_p05_p95_deg": np.percentile(t["turn_deg"], [5, 95]).tolist(),
            "rotation_beats_mean": int((t["rigid_test_px"] < t["mean_test_px"]).sum()),
            "left_frames": t["frame"][t["cloud_vx"] < 0].astype(int).tolist(),
        }
        for model in ("mean", "rigid", "affine"):
            data[model + "_test_px"] = rms(t[model + "_test_px"])
        for field in ("uncut_cloud", "raw", "cloud_affine", "center", "short", "long"):
            delta = axial(t[field + "_deg"] - direction)
            delta = delta[np.isfinite(delta)]
            data[field + "_count"] = len(delta)
            data[field + "_vs_cloud_rms"] = rms(delta)
            data[field + "_vs_cloud_median_abs"] = float(np.median(abs(delta)))
        data["center_affine_vs_center_rms"] = rms(
            axial(t["center_affine_deg"] - t["center_deg"])
        )
        for name in ("additive", "projected", "streak", "sin_cos"):
            diff = axial(direction - t[name + "_deg"])
            # Component perpendicular to the comparison axis. Retain reversals.
            displacement = t["cloud_px"] * np.sin(np.deg2rad(diff))
            data[name] = {
                "median_abs_deg": float(np.median(abs(diff))),
                "rms_deg": rms(diff),
                "cross_rms_px": rms(displacement),
            }
        return data

    f = table["frame"]
    return {
        key: describe(mask)
        for key, mask in {
            "all": f >= 0,
            "early": f < 500,
            "late": f >= 500,
            "last": f >= 900,
            "full_windows": (f >= 5) & (f <= 1025),
            "at_least_4px": table["cloud_px"] >= 4,
        }.items()
    }


def run(frames, source, out):
    out.mkdir(exist_ok=True)
    images = [prepare(frame) for frame in frames]
    mask = np.zeros_like(images[0])
    mask[MARGIN:-MARGIN, MARGIN:-MARGIN] = 255
    rows = []
    with (out / "local_tracks.csv").open("w", newline="") as file:
        tracks = csv.writer(file, lineterminator="\n")
        tracks.writerow(
            [
                "frame",
                "start",
                "end",
                "kept",
                "x",
                "y",
                "x_start",
                "y_start",
                "x_end",
                "y_end",
                "vx",
                "vy",
                "direction_deg",
                "deviation_px",
            ]
        )
        for i, image in enumerate(images):
            p = cv2.goodFeaturesToTrack(image, 160, 0.01, 10, mask=mask, blockSize=9)
            main, short, long = [
                measure(
                    images, i, p.reshape(-1, 2), half, tracks if half == 5 else None
                )
                for half in HALF_WINDOWS
            ]
            for label, result in (("short", short), ("long", long)):
                main[label + "_n"] = result["n"] if result else 0
                main[label + "_deg"] = result["cloud_deg"] if result else np.nan
            rows.append(main)
    table = {key: np.array([row[key] for row in rows]) for key in rows[0]}
    # Only after tracking and fitting do we bring in the three candidate axes.
    display = np.genfromtxt(source / "display.csv", delimiter=",", names=True)
    np.testing.assert_array_equal(display["frame"], table["frame"])
    table["additive_deg"], table["projected_deg"] = -np.degrees(
        angles(display["bank_deg"], display["azimuth_deg"])
    )
    table["sin_cos_deg"] = sin_cos_slope(display["bank_deg"], display["azimuth_deg"])
    table["streak_deg"] = np.degrees([texture(frame)[0] for frame in frames])
    with (out / "local_motion.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(table)
        for row in zip(*table.values(), strict=True):
            writer.writerow(
                [*row[:4], *(f"{v:.7f}" if np.isfinite(v) else "" for v in row[4:])]
            )
    stats = summary(table)
    (out / "local_motion.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )
    return stats


def compare(out):
    for name in ("local_motion.csv", "local_tracks.csv") if SAME_FLOW else ():
        expected, actual = (
            np.genfromtxt(folder / name, names=True, delimiter=",")
            for folder in (REFERENCE, out)
        )
        if actual.dtype.names != expected.dtype.names:
            raise ValueError(f"Check {name} header")
        for col in expected.dtype.names:
            np.testing.assert_allclose(
                actual[col],
                expected[col],
                atol=1e-4,
                rtol=0,
                equal_nan=col in ("short_deg", "long_deg"),
                err_msg=f"{name} {col}",
            )
    compare_json(
        json.loads((REFERENCE / "local_motion.json").read_text()),
        json.loads((out / "local_motion.json").read_text()),
        "local_motion",
        SAME_FLOW,
    )
    if SAME_FLOW:
        print("PASS: local tracks and per-frame directions")
    print("PASS: window summaries agree", agreement(SAME_FLOW))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", action="store_true", help="Use out/display.csv")
    args = parser.parse_args()
    cv2.setNumThreads(1)
    controls()
    out = ROOT / "out"
    stats = run(decode(), out if args.fresh else REFERENCE, out)
    for window, data in stats.items():
        print(
            window, data["n"], "frames, median turn", round(data["median_turn_deg"], 3)
        )
    compare(out)
