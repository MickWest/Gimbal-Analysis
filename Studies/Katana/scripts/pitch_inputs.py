"""Test pitch, bank, azimuth and roll conventions using the Katana cloud matches."""

import argparse
import json

import numpy as np
from analyze import ROOT, read_pairs
from numpy import cos, sin
from orientation import SCALE, fit, projection
from sensitivity_checks import agreement, compare_json

REFERENCE = ROOT / "results"
BASE = np.deg2rad(3.6)
ELEVATION = np.deg2rad(-2.0)
Z = np.array([0.0, 0.0, 1.0])


def dot(a, b):
    return (a * b).sum(axis=-1)


def heading(v):
    return np.arctan2(v[:, 0], v[:, 1])


def nose_axes(bank, pitch):
    """x right, y horizontal nose heading, z up. Roll about the pitched nose."""
    n = np.column_stack((np.zeros_like(bank), cos(pitch), sin(pitch)))
    u = np.column_stack((sin(bank), -cos(bank) * sin(pitch), cos(bank) * cos(pitch)))
    return n, u


def flight_axes(bank, alpha):
    """y along level air velocity. Bank first, then pitch about the banked wing."""
    tilted = np.column_stack((sin(bank), np.zeros_like(bank), cos(bank)))
    velocity = np.array([0.0, 1.0, 0.0])
    c, s = cos(alpha)[:, None], sin(alpha)[:, None]
    return c * velocity + s * tilted, c * tilted - s * velocity


def bearing_ray(azimuth):
    e = ELEVATION
    return np.column_stack(
        (sin(azimuth) * cos(e), cos(azimuth) * cos(e), np.full_like(azimuth, sin(e)))
    )


def body_ray(n, u, azimuth):
    """Solve for the body elevation that preserves the assumed Earth elevation."""
    right = np.cross(n, u)
    d = cos(azimuth)[:, None] * n + sin(azimuth)[:, None] * right
    dz, uz = d[:, 2], u[:, 2]
    t = np.arcsin(sin(ELEVATION) / np.hypot(dz, uz)) - np.arctan2(dz, uz)
    sight = cos(t)[:, None] * d + sin(t)[:, None] * u
    recovered = np.arctan2(dot(sight, right), dot(sight, n))
    np.testing.assert_allclose(recovered, azimuth, atol=1e-12, rtol=0)
    return sight


def conventions(bank, azimuth):
    alpha = BASE / cos(bank)
    for name, pitch in (("published", alpha), ("constant", np.full_like(bank, BASE))):
        n, u = nose_axes(bank, pitch)
        yield name, n, u, bearing_ray(azimuth)

    # For the second interpretation impose zero vertical speed, keeping
    # Euler roll equal to the input bank. The first keeps flight-axis bank.
    pitch = np.arctan(cos(bank) * np.tan(alpha))
    for key, (n, u) in (
        ("flight_bank", flight_axes(bank, alpha)),
        ("nose_bank", nose_axes(bank, pitch)),
    ):
        v = cos(alpha)[:, None] * n - sin(alpha)[:, None] * u
        np.testing.assert_allclose(v[:, 2], 0, atol=1e-12)
        right = np.cross(n, u)
        reference = v if key == "flight_bank" else n
        np.testing.assert_allclose(
            np.arctan2(-right[:, 2], np.cross(right, reference)[:, 2]),
            bank,
            atol=1e-12,
            rtol=0,
        )
        yield key + "_flight", n, u, bearing_ray(heading(v) + azimuth)
        yield key + "_nose", n, u, bearing_ray(heading(n) + azimuth)
        yield key + "_body", n, u, body_ray(n, u, azimuth)


def projected_turn(n, u, sight):
    """Signed angle from projected local up to projected aircraft up."""
    np.testing.assert_allclose(dot(n, u), 0, atol=1e-12)
    for unit in (n, u, sight):
        np.testing.assert_allclose(dot(unit, unit), 1, atol=1e-12, rtol=0)
    np.testing.assert_allclose(sight[:, 2], sin(ELEVATION), atol=1e-12, rtol=0)
    vertical = Z - dot(sight, Z)[:, None] * sight
    image_up = u - dot(sight, u)[:, None] * sight
    theta = np.arctan2(
        dot(sight, np.cross(vertical, image_up)), dot(vertical, image_up)
    )

    # Recover Euler angles and cross-check against the original component formula.
    b = np.arctan2(-np.cross(n, u)[:, 2], u[:, 2])
    p = np.arcsin(n[:, 2])
    a = heading(sight) - heading(n)
    np.testing.assert_allclose(
        theta, projection(b, a, p, ELEVATION), atol=1e-12, rtol=0
    )
    return theta, b, p, a


def roll_test(edges, theta, original, path):
    """Compare an explicit clockwise rotation with a complete translation refit."""
    x, y = path[-1, 1:3]
    delta = np.arctan2(y, -x)
    results = {}
    for key, angle in (("clockwise", delta), ("counterclockwise", -delta)):
        fitted, rotated = fit(edges, theta + angle)
        expected = path[:, 1] * sin(angle) + path[:, 2] * cos(angle)
        np.testing.assert_allclose(rotated[:, 2], expected, atol=1e-6, rtol=0)
        np.testing.assert_allclose(
            fitted["rms_px"], original["rms_px"], atol=1e-9, rtol=0
        )
        results[key] = {
            "added_turn_deg": np.degrees(angle),
            "drop_deg": fitted["down_deg"],
            "rotated_drop_deg": expected[-1] * SCALE,
            "max_abs_down_deg": abs(expected).max() * SCALE,
            "rms_px": fitted["rms_px"],
        }
    np.testing.assert_allclose(results["clockwise"]["drop_deg"], 0, atol=1e-9)
    if results["counterclockwise"]["drop_deg"] <= original["down_deg"]:
        raise ValueError("Check rotation sign")
    return results


def run(source, out):
    display = np.genfromtxt(source / "display.csv", names=True, delimiter=",")[::5]
    np.testing.assert_array_equal(display["frame"], np.arange(0, 1031, 5))
    bank, azimuth = np.deg2rad([display["bank_deg"], display["azimuth_deg"]])
    edges = read_pairs(source / "matches.csv")
    results = {
        "frames": len(display),
        "matches": sum(len(edge["matches"]) for edge in edges),
        "base_deg": np.degrees(BASE),
        "elevation_deg": np.degrees(ELEVATION),
        "deg_per_px": SCALE,
        "fits": {},
    }
    for name, n, u, sight in conventions(bank, azimuth):
        theta, b, p, a = projected_turn(n, u, sight)
        stats, path = fit(edges, theta)
        results["fits"][name] = {
            "first_nose_roll_deg": np.degrees(b[0]),
            "first_pitch_deg": np.degrees(p[0]),
            "first_bearing_from_nose_deg": np.degrees(a[0]),
            "first_turn_deg": stats["first_angle_deg"],
            "last_turn_deg": stats["last_angle_deg"],
            "dx_px": stats["dx_px"],
            "dy_px": stats["dy_px"],
            "drop_deg": stats["down_deg"],
            "rms_px": stats["rms_px"],
        }
        if name == "published":
            results["constant_turn"] = roll_test(edges, theta, stats, path)
    out.mkdir(exist_ok=True, parents=True)
    (out / "pitch_inputs.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    return results


def compare(out):
    compare_json(
        json.loads((REFERENCE / "pitch_inputs.json").read_text()),
        json.loads((out / "pitch_inputs.json").read_text()),
        "pitch_inputs",
    )
    print("PASS: pitch_inputs.json values agree", agreement())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Use display.csv and matches.csv in out/ after scripts/reproduce.py",
    )
    args = parser.parse_args()
    out = ROOT / "out"
    result = run(out if args.fresh else REFERENCE, out)
    for group in ("fits", "constant_turn"):
        for method, values in result[group].items():
            print(f"{method:20} {values['drop_deg']:+.6f} degrees down")
    compare(out)
