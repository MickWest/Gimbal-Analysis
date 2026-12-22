"""Reconstruct the registered paths from exported tables alone."""

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from clouds import rigid
from registration import ANGLE_SCALE, curve, fit_poses, rotation

ROOT = Path(__file__).resolve().parents[1]


def read_pairs(path):
    groups = defaultdict(list)
    with path.open() as stream:
        for row in csv.DictReader(stream):
            key = int(row["f0"]), int(row["f1"])
            groups[key].append([float(row[k]) for k in ("x0", "y0", "x1", "y1")])
    edges = []
    for (a, b), points in groups.items():
        p = np.array(points)
        edges.append(
            {"f0": a, "f1": b, "matches": p, "transform": rigid(p[:, :2], p[:, 2:])}
        )
    return edges


def solve(edges, angles=None, select=None):
    z, stats, _ = fit_poses(edges, selected=select, fixed_angles=angles)
    c = curve(z)
    centers = z[:, 1:]
    theta = z[:, 0] / ANGLE_SCALE
    if angles is not None:
        centers = centers @ rotation(angles[0]).T
        theta = theta + angles[0]
    aligned = np.array(c["aligned_center_px"])
    data = np.column_stack((np.arange(0, 1031, 5), centers, np.degrees(theta), aligned))
    result = {
        "points": stats["points"],
        "rms_px": stats["rms_px"],
        "chord_px": c["chord_length_px"],
        "bow_px": c["signed_max_sag_px"],
        "peak_frame": c["max_sag_frame"],
        "dx_px": float(centers[-1, 0]),
        "dy_px": float(centers[-1, 1]),
        "iterations": stats["iterations"],
    }
    return result, data


def analyze(source, out):
    edges = read_pairs(source / "matches.csv")
    hud = np.genfromtxt(source / "display.csv", names=True, delimiter=",")
    if not np.array_equal(hud["frame"], np.arange(1031)):
        raise ValueError("Missing or reordered display frame")
    bank = np.deg2rad(hud["bank_deg"][::5])
    az = np.deg2rad(hud["azimuth_deg"][::5])
    runs = {"images": {}, "bank": {"angles": bank}}
    for pitch in (3.1, 3.6, 4.1):
        correction = np.arctan(np.tan(np.deg2rad(pitch) / np.cos(bank)) * np.sin(az))
        runs[f"pitch{pitch}"] = {"angles": bank + correction}
    runs.update(
        {
            "short": {"select": lambda e, m: e["f1"] - e["f0"] == 5},
            "long": {"select": lambda e, m: e["f1"] - e["f0"] >= 10},
            "upper": {"select": lambda e, m: m[1] < 337},
            "lower": {"select": lambda e, m: m[1] >= 337},
        }
    )
    summary = {"pairs": len(edges), "fits": {}}
    with (out / "paths.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["method", "frame", "x_px", "y_px", "rotation_deg", "along_px", "bow_px"]
        )
        for name, settings in list(runs.items()) + [("padded", {})]:
            used = (
                read_pairs(source / "padded_matches.csv") if name == "padded" else edges
            )
            result, data = solve(used, **settings)
            if name.startswith("pitch") or name == "bank":
                result["conditional_down_deg"] = result["dy_px"] * 0.35 / 428
            for frame, *values in data:
                writer.writerow([name, int(frame), *values])
            summary["fits"][name] = result
            print(
                f"{name:10} {result['points']:5} matches   bow {result['bow_px']:+7.2f} px   RMS {result['rms_px']:.3f} px   dy {result['dy_px']:+8.2f} px"
            )
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    return summary


if __name__ == "__main__":
    from check import compare

    out = ROOT / "out" / "refit"
    out.mkdir(parents=True, exist_ok=True)
    compare(analyze(ROOT / "results", out))
    print("NOT RUN: video decoding and measurement. Used the published CSV files.")
