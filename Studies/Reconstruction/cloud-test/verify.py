"""Numerical regression checks on the data and the projection, including a sign check."""

import argparse
import json
from pathlib import Path

import numpy as np

import compare as c


def verify(path):
    t = c.load("tracks")
    timing = c.load("speeds")
    np.testing.assert_allclose(
        timing["mean_air_kt"], t["near_smooth_kt"], atol=1e-6, rtol=0
    )
    np.testing.assert_allclose(
        timing["air_kt"][2:], t["horiz_air_kt"][2:], atol=1e-6, rtol=0
    )
    np.testing.assert_allclose(
        timing["vertical_kt"][2:], t["climb_kt"][2:], atol=1e-6, rtol=0
    )
    w = np.genfromtxt(path / "figure9.csv", delimiter=",", names=True)
    s = json.loads((path / "checks.json").read_text())
    assert s["max_diff_both_axes_px"] < 1.0e-6 and s["max_cross_product"] < 1.0e-13
    assert s["timing"]["center"] == 931 and s["timing"]["lowest_interval"] == [941, 951]
    assert s["timing"]["ground_along_kt"] == [771] and s["timing"]["air_upwind_kt"] == [
        961
    ]
    assert s["timing"]["air_along_kt"] == [941]
    np.testing.assert_allclose(w["wmv_panel_grid"][::12], [818, 878, 938])
    np.testing.assert_allclose(w["observed_up"][::12], [0, 2.852, 4.556], atol=0.001)
    assert abs(w["fixed_near_up"][-1] - s["fixed_simple_px"]) < 0.002
    assert abs(s["far"]["gain_ft"]) < 0.25
    np.testing.assert_allclose(
        [
            w["flat_15000_17_near_up"][-1],
            w["sphere_15000_17_far_up"][-1],
            w["flat_15000_17_jet340_up"][-1],
        ],
        [23.794, 13.559, 14.696],
        atol=0.002,
    )
    # With ambient wind and observer translation off, a fixed ray must stay fixed on the sensor.
    base = c.inputs("panels", "projected")
    z = np.zeros((207, 3))
    ds = c.ray(np.zeros(207), np.deg2rad(-2.0) * np.ones(207))
    base["offset"] *= 0
    for surface in ("fixed", "flat", "sphere"):
        track, q, _ = c.project(z, ds, base, surface, 15000, 0, 0)
        assert abs(track).max() < 1.0e-6 and abs(q - base["p"]).max() < 1.0e-6
    # For a fixed look angle, translating toward a lower patch should make it fall on screen.
    z[:, 1] = np.arange(207) * 5.0
    track, q, _ = c.project(z, ds, base, "flat", 15000, 0, 0)
    assert np.all(q[:, 1] > base["p"][:, 1]) and c.change(track[:, 1]) > 0
    # Check range grid used for the far target.
    assert abs(t["far_z"][1:] * 6076.12 + 6300).max() < 0.11
    print(
        "PASS   Ray equality, timing, registration, reference values, parallax sign and zero-motion controls."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "--data", type=Path, default=Path(__file__).resolve().parent / "results"
    )
    verify(p.parse_args().data)
