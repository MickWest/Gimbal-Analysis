"""Compare two existing sets of cloud tracks with the single-frame streaks.

Positive angles are clockwise from image right. Each pair has equal weight.
Pairs overlap in time and both trackers use the same images. The measured
motion need not be horizontal and its fitted turn can include cloud shear.
"""

import argparse
import csv
import json
from itertools import zip_longest

import numpy as np
from analyze import ROOT, read_pairs
from registration import CENTER
from sensitivity_checks import SAME_FLOW, agreement, compare_json, same

REFERENCE = ROOT / "results"
# Geometric center of the streak crop [282:390, 125:446], then registration center.
ORIGINS = {"cloud": np.array([285, 335.5]), "image": CENTER}
LAGS = (5, 10, 15)
AXES = ("additive", "projected", "streak")


def direction(d):
    if not np.linalg.norm(d):
        raise ValueError("No direction for a stationary point")
    return np.degrees(np.arctan2(d[1], d[0]))


def measure(points):
    """Fit displacement at the midpoint of each track in raw pixels."""
    p, q = points[:, :2], points[:, 2:]
    m, d = (p + q) / 2, q - p
    u, v = m - m.mean(0), d - d.mean(0)
    affine, _, rank, _ = np.linalg.lstsq(u, v, rcond=None)
    if rank != 2:
        raise ValueError("Insufficient spatial coverage for an affine fit")
    # In row-vector notation u @ J = (-y, x). For a rigid turn theta,
    # v = k u J with k = 2 tan(theta/2). Centering removes translation.
    quarter = np.array([[0, 1], [-1, 0]])
    k = np.sum((u @ quarter) * v) / np.sum(u**2)
    row = {"tracks": len(points), "turn_deg": np.degrees(2 * np.arctan(k / 2))}
    for name, origin in ORIGINS.items():
        offset = origin - m.mean(0)
        shift = d.mean(0) + k * (offset @ quarter)
        row[name + "_dx_px"], row[name + "_dy_px"] = shift
        row[name + "_deg"] = direction(shift)
        row[name + "_affine_deg"] = direction(d.mean(0) + offset @ affine)
    return row


def axial(angle):
    return (angle + 90) % 180 - 90


def rms(x):
    return np.sqrt(np.mean(x**2))


def summarize(rows):
    x = {key: np.array([r[key] for r in rows]) for key in rows[0]}
    result = {
        "pairs": len(rows),
        "tracks": int(sum(x["tracks"])),
        "turn_median_deg": np.median(x["turn_deg"]),
        "turn_rms_deg": rms(x["turn_deg"]),
        "turn_minus_projected_change_mean_deg": np.mean(
            x["turn_deg"] - x["projected_change_deg"]
        ),
    }
    for name in ORIGINS:
        dx, dy = x[name + "_dx_px"], x[name + "_dy_px"]
        angle = x[name + "_deg"]
        stats = {
            "negative_dx_pairs": int(np.count_nonzero(dx < 0)),
            "rigid_affine_rms_deg": rms(axial(angle - x[name + "_affine_deg"])),
        }
        for axis in AXES:
            ref = x[axis + "_deg"]
            a = np.deg2rad(ref)
            stats[axis] = {
                "median_abs_axial_deg": np.median(abs(axial(angle - ref))),
                "rms_axial_deg": rms(axial(angle - ref)),
                "cross_axis_rms_px": rms(dy * np.cos(a) - dx * np.sin(a)),
            }
        result[name] = stats
    return result


def run(source, out):
    data = np.genfromtxt(source / "orientation.csv", names=True, delimiter=",")
    np.testing.assert_array_equal(data["frame"], np.arange(0, 1031, 5))
    # An image's raw slope has the opposite sign to its leveling correction.
    axes = (-data["additive_deg"], -data["projected_deg"], data["texture_base"])
    rows, results = [], {}
    for tracker in ("matches", "lk_41"):
        results[tracker] = {}
        for pair in read_pairs(source / (tracker + ".csv")):
            i, j = pair["f0"], pair["f1"]
            if i % 5 or j - i not in LAGS or i < 0 or j > 1030:
                raise ValueError(f"Unexpected frame pair {i}, {j}")
            mid = (i + j) / 2
            row = {"tracker": tracker, "f0": i, "f1": j, "lag": j - i, "midpoint": mid}
            row.update(measure(pair["matches"]))
            # Exact midpoint sample for lag 10. For 5 and 15 the angles
            # stay on one branch, so interpolate the two adjacent samples.
            for key, angles in zip(AXES, axes):
                row[key + "_deg"] = np.interp(mid, data["frame"], angles)
            row["projected_change_deg"] = axes[1][j // 5] - axes[1][i // 5]
            rows.append(row)
        for lag in LAGS:
            group = [r for r in rows if r["tracker"] == tracker and r["lag"] == lag]
            results[tracker][str(lag)] = {
                "all": summarize(group),
                **{
                    key: summarize([r for r in group if lo <= r["midpoint"] < hi])
                    for key, lo, hi in (
                        ("before_500", 0, 500),
                        ("from_500", 500, 1031),
                        ("before_900", 0, 900),
                        ("from_900", 900, 1031),
                    )
                },
            }
    out.mkdir(exist_ok=True, parents=True)
    with (out / "motion_check.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(rows[0])
        for row in rows:
            values = (row[k] for k in rows[0])
            writer.writerow(round(x, 7) if isinstance(x, float) else x for x in values)
    (out / "motion_check.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    return results


def compare(out):
    name = "motion_check.csv"
    with (REFERENCE / name).open() as a, (out / name).open() as b:
        lines = zip_longest(csv.reader(a), csv.reader(b))
        for line, (expected, actual) in enumerate(lines if SAME_FLOW else (), 1):
            if (
                not expected
                or not actual
                or not all(same(x, y) for x, y in zip_longest(expected, actual))
            ):
                raise ValueError(f"Check {name} line {line}")
    name = "motion_check.json"
    compare_json(
        json.loads((REFERENCE / name).read_text()),
        json.loads((out / name).read_text()),
        name,
        SAME_FLOW,
    )
    print("PASS: motion_check.csv and motion_check.json agree", agreement(SAME_FLOW))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Use out/ inputs after scripts/reproduce.py",
    )
    out = ROOT / "out"
    result = run(out if parser.parse_args().fresh else REFERENCE, out)
    for tracker, lags in result.items():
        cloud = lags["10"]["all"]["cloud"]
        angles = {k: round(float(cloud[k]["median_abs_axial_deg"]), 3) for k in AXES}
        print(tracker, "lag 10 median absolute axis difference (deg)", angles)
    compare(out)
