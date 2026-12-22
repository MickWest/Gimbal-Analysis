"""Plant known rolls and a small affine deformation before rigid registration.

This tests a failure mode of the estimator. It reuses measured translations and
the selected patch locations, with no prediction of a flight path or cloud range.
"""

import csv
import json
from pathlib import Path

import numpy as np
from analyze import read_pairs, solve
from clouds import rigid
from registration import CENTER

ROOT = Path(__file__).resolve().parents[1]


def shear(u, v, start, gap, counts):
    """Fit v-u = pair offset + G @ (midpoint * elapsed time), in leveled pixels."""
    # Center within frame pairs to remove the offset for each pair.
    offsets = np.r_[0, np.cumsum(counts)[:-1]]

    def center(x):
        means = np.add.reduceat(x, offsets) / counts
        return x - np.repeat(means, counts)

    flow = center(v - u)
    xy = center((u + v) / 2) * gap * (1001 / 30000)
    rows = {}
    for name, take in (("early", start < 515), ("late", start >= 515)):
        rows[name] = {}
        for lag in (5, 10, 15, None):
            keep = take if lag is None else take & (gap == lag)
            design = np.column_stack((xy.real[keep], xy.imag[keep]))
            coeff, _, rank, _ = np.linalg.lstsq(design, flow[keep], rcond=None)
            if rank < 2:
                raise ValueError("Insufficient coverage for an affine fit")
            # Complex coordinates encode x + i*y. A rigid turn contributes
            # equal and opposite off-diagonal slopes, so their sum vanishes.
            gx, gy = coeff
            rows[name][str(lag) if lag else "pooled"] = {
                "points": int(keep.sum()),
                "Gxy_per_s": float(gy.real),
                "Gyx_per_s": float(gx.imag),
                "sum_per_s": float(gy.real + gx.imag),
            }
    return rows


def run(source, out):
    edges = read_pairs(source / "matches.csv")
    with (out / "orientation_paths.csv").open() as stream:
        path = np.array(
            [
                [
                    float(row[k])
                    for k in ("frame", "x_px", "y_px", "rotation_deg", "bow_px")
                ]
                for row in csv.DictReader(stream)
                if row["method"] == "projected"
            ]
        )
    hud = np.genfromtxt(source / "display.csv", delimiter=",", names=True)
    if not np.array_equal(path[:, 0], hud["frame"][::5]):
        raise ValueError("Projected path and display frames differ")
    az = np.radians(hud["azimuth_deg"][::5])
    turn = np.exp(1j * np.radians(path[:, 3]))
    loc = path[:, 1] + 1j * path[:, 2]
    counts = np.array([len(e["matches"]) for e in edges])
    i, j = [np.repeat([e[k] // 5 for e in edges], counts) for k in ("f0", "f1")]
    gap = (j - i) * 5
    points = np.vstack([e["matches"] for e in edges])
    c = complex(*CENTER)
    u = (points[:, 0] + 1j * points[:, 1] - c) * turn[i]
    v = (points[:, 2] + 1j * points[:, 3] - c) * turn[j]
    v0 = u + loc[i] - loc[j]  # exact same panorama point, no deformation
    mid = (u + v0) / 2
    a = (az[i] + az[j]) / 2
    e = np.radians(-2)
    dt = gap * (1001 / 30000)
    # First-order local terms for horizontal motion toward a flat layer
    # below the observer. x is right, y down, azimuth right, elevation up.
    skew = dt * np.cos(e) * np.sin(a) * mid.imag
    expand = -dt * np.sin(e) * np.cos(e) * np.cos(a) * (mid.real + 2j * mid.imag)
    planted = float(path[-1, 3] - path[0, 3])
    bow = float(path[np.argmax(abs(path[:, 4])), 4])
    result = {
        "planted_turn_deg": planted,
        "planted_bow_px": bow,
        "measured_shear": shear(u, v, i * 5, gap, counts),
        "controls": [],
    }
    for ratio in (0.0, 0.025, 0.05, 0.1):
        for expansion in (False, True):
            test = v0 + ratio * (skew + (expand if expansion else 0))
            q = c + test / turn[j]
            synthetic = []
            for edge, endpoint in zip(edges, np.split(q, counts.cumsum()[:-1])):
                pts = edge["matches"].copy()
                pts[:, 2:4] = np.column_stack((endpoint.real, endpoint.imag))
                synthetic.append(
                    dict(edge, matches=pts, transform=rigid(pts[:, :2], pts[:, 2:4]))
                )
            stats, poses = solve(synthetic)
            if stats["iterations"] >= 40:
                raise ValueError("Inspect shear control convergence")
            if ratio == 0 and not np.allclose(
                poses[:, 3], path[:, 3] - path[0, 3], atol=1e-6, rtol=0
            ):
                raise ValueError("Rigid control failed to recover planted rotations")
            result["controls"].append(
                {
                    "speed_over_height_per_s": ratio,
                    "expansion": expansion,
                    "recovered_turn_deg": float(poses[-1, 3]),
                    "recovered_bow_px": stats["bow_px"],
                    "rms_px": stats["rms_px"],
                    "synthetic_shear": shear(u, test, i * 5, gap, counts),
                }
            )
    (out / "shear_control.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    return result


if __name__ == "__main__":
    run(ROOT / "results", ROOT / "out")
