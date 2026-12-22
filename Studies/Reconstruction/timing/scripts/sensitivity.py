"""Re-solve nearby Figure 7 scenarios on the paper's range grid and by intersection."""
import argparse
from itertools import product
import json
from pathlib import Path

import numpy as np

from model import BAND, COMMIT, rounded, run_original


RANGES_NM = (7, 8, 9)
WIND_FROM_DEG = (-40, -35, -30, -25)
OFFSETS_DEG = (5, 10, 15, 20)
RAD = 3.14159 / 180  # Match the constant in the source.


def unit(deg):
    return np.stack([np.sin(deg * RAD), np.cos(deg * RAD)], axis=-1)


def solve(state, initial, wind_from, offset):
    """Apply the source's ground-track constraint and re-evaluate the wind drift."""
    labels = state["frame"].astype(int)
    step_hours = 10 * state["dt"] / 3600
    wind = state["Wind_speed"] * unit(wind_from)
    heading = wind_from + offset
    along = unit(heading)
    # Heading, cloud-corrected azimuth and elevation are wind-independent here.
    drift = (labels-labels[0])[:, None] * state["dt"] / 3600 * wind
    aircraft = np.column_stack((state["x2"], state["y2"])) - drift
    az = np.array(state["heading_angle"]) + state["Az_smth"] + state["LoS_smth"]
    el = state["El"][:len(labels)] * RAD
    rays = np.cos(el[:, None]) * unit(az)
    ranges = [initial]
    track = [aircraft[0] + initial * rays[0]]
    for origin, ray in zip(aircraft[1:], rays[1:]):
        choices = np.arange(ranges[-1] - 0.05, ranges[-1] + 0.05, 0.0001)
        candidates = origin + choices[:, None] * ray
        dx, dy = (candidates-track[-1]).T
        # This angle selects a line. A velocity on it can have either sign.
        i = int(np.argmin(np.abs(np.arctan(dx/dy)/RAD - heading)))
        if i in (0, len(choices)-1) or choices[i] <= 0:
            raise ValueError("Range search ended at a limit or produced a nonpositive range")
        ranges.append(choices[i])
        track.append(candidates[i])
    if (initial, wind_from, offset) == (8, -35, 15):
        np.testing.assert_allclose(ranges[1:], state["distG2"][1:], atol=1e-9, rtol=0)
        np.testing.assert_allclose(track[1:], np.column_stack((state["Gx"], state["Gy"]))[1:],
                                   atol=1e-9, rtol=0)

    def events(points):
        # First interval with two stored positions in the upstream code is 11–21.
        ground = np.diff(points[1:], axis=0) / step_hours
        air = ground + wind

        def changes(series):
            return labels[2:-1][np.diff(np.signbit(series))].tolist()

        speed = np.linalg.norm(air, axis=1)
        return {
            "ground_axis": changes(ground @ along),
            "air_axis": changes(air @ along),
            "air_upwind": changes(air @ unit(wind_from)),
            "air_min_midpoint": int(labels[2:][speed.argmin()]-5),
            "air_min_kt": float(speed.min()),
        }

    # Analytic check. Every point on the prescribed horizontal line has
    # the same dot product with a normal to it, including the initial point.
    normal = np.array([along[1], -along[0]])
    exact_range = ((track[0]-aircraft) @ normal) / (rays @ normal)
    if not np.all(np.isfinite(exact_range) & (exact_range > 0)):
        raise ValueError("Exact intersection failed")
    exact = aircraft + exact_range[:, None]*rays
    altitude = np.asarray(ranges)*np.sin(el)*6076.12 + 25000
    return {
        "start_nm": initial, "wind_from_deg": wind_from, "offset_deg": offset,
        "finish_nm": float(ranges[-1]),
        "range_reduction_pct": float(100*(1-ranges[-1]/initial)),
        "climb_ft_11_to_1031": float(altitude[-1]-altitude[1]),
        "grid": events(track),
        "intersection": events(exact),
        "max_range_difference_nm": float(np.abs(exact_range-ranges).max()),
    }


def summarize(rows):
    # The 10–20% band is the paper's chosen range-change comparison in Figure 5.
    subset = [r["grid"] for r in rows if 10 <= r["range_reduction_pct"] <= 20]
    counts = {"cases": len(rows), "in_range_reduction_band": len(subset)}
    for name in ("ground_axis", "air_axis", "air_upwind"):
        overlapping = [r for r in subset if any(BAND[0] <= f <= BAND[1] for f in r[name])]
        counts[name] = {
            "exactly_one_in_subset": sum(len(r[name]) == 1 for r in subset),
            "any_change_in_rotation_band_in_subset": len(overlapping),
            "sole_change_in_rotation_band_in_subset": sum(len(r[name]) == 1 for r in overlapping),
            "grid_and_intersection_agree_all_cases_count": sum(
                r["grid"][name] == r["intersection"][name] for r in rows),
        }
    counts["air_min_midpoint_in_rotation_band_in_subset"] = sum(
        BAND[0] <= r["air_min_midpoint"] <= BAND[1] for r in subset)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    state = run_original(args.inputs)
    rows = [solve(state, *setting) for setting in product(RANGES_NM, WIND_FROM_DEG, OFFSETS_DEG)]
    report = {"source_commit": COMMIT, "wind_kt": state["Wind_speed"],
              "rotation_band": list(BAND), "counts": summarize(rows), "cases": rows}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "sensitivity.json").write_text(
        json.dumps(rounded(report), indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
