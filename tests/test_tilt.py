"""Check the depression curves from the published coordinates without the model packages."""

import csv
from math import atan2, cos, degrees, hypot, radians, sin, tan
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Claims/data"
GRID = ROOT / "Studies/Reconstruction/timing/results/paired/grid.csv"
D = 3.14159 / 180  # original program


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


class Tilt(unittest.TestCase):
    def test_distant_stitches(self):
        curves = read(DATA / "tilt-jet.csv")
        angles = read(DATA / "straight-diagnostics.csv")
        frames = {int(r["wmv_zero"]): r for r in curves}
        self.assertEqual(list(frames), list(range(0, 1031, 5)))
        measured = {(r["method"], int(r["frame"])): float(r["y_px"]) * .35 / 428
                    for r in read(DATA / "orientation_paths.csv")}
        for r, point in zip(curves, angles):
            frame = int(r["wmv_zero"])
            self.assertEqual(frame, int(point["frame"]))
            self.assertAlmostEqual(float(r["observed"]), measured["additive", frame], delta=1e-7)
            self.assertAlmostEqual(float(r["observed_projected"]), measured["projected", frame], delta=1e-7)
            self.assertAlmostEqual(float(r["smooth_sightline"]), -2-float(point["el_deg"]), delta=6e-6)
            self.assertEqual(r["smooth_sightline"], r["removed_sightline"])
            for name in ("nominal", "simple", "smooth", "removed"):
                drop = float(r["observed"]) + float(r[name+"_dy_px"]) * .35 / 428
                self.assertAlmostEqual(drop, float(r[name+"_bank"]), delta=1.1e-7)
        for name, rms in [("nominal", 18.34), ("simple", 3.91), ("smooth", .93), ("removed", 48.80)]:
            actual = (sum(float(r[name+"_dy_px"])**2 for r in curves) / len(curves))**.5
            self.assertAlmostEqual(actual, rms, places=2)
        self.assertAlmostEqual(float(frames[600]["simple_bank"]), .348985, places=6)
        self.assertAlmostEqual(float(frames[1030]["simple_bank"]), .365784, places=6)
        self.assertAlmostEqual(float(frames[1030]["simple_sightline"]), -.000664, places=6)

    def test_sequence(self):
        positions = read(DATA / "figure6-tracks.csv")
        curves = read(DATA / "tilt.csv")
        self.assertEqual(len(positions), 104)
        self.assertEqual(len(curves), len(positions))
        shifts = {(r["method"], int(r["frame"])): float(r["y_px"])
                  for r in read(DATA / "orientation_paths.csv")}
        for i, (p, c) in enumerate(zip(positions, curves)):
            self.assertEqual(int(c["wmv_zero"]), 10*i)
            self.assertEqual(int(c["model_label"]), int(p["frame"]))
            self.assertEqual(int(p["frame"]), 1 + 10*i)
            if i:
                d = hypot(*(float(p["object_"+k]) - float(p["jet_"+k]) for k in ("x_nm", "y_nm")))
                self.assertAlmostEqual(d, float(c["horizontal_nm"]), delta=1e-7)
                gap = -float(p["object_z_nm"])
                self.assertAlmostEqual(hypot(d, gap), float(c["slant_nm"]), delta=1e-7)
                for height, name in [(gap, "paper_down"), (8*sin(2*D), "fixed_down")]:
                    self.assertAlmostEqual(degrees(atan2(height, d) - 2*D), float(c[name]), delta=1e-7)
            for rule, name in [("additive", "bank_down"), ("projected", "projected_down")]:
                self.assertAlmostEqual(shifts[rule, 10*i] * .35/428, float(c[name]), delta=1e-7)
        self.assertAlmostEqual(float(curves[60]["fixed_down"]), -.012546, places=6)
        self.assertAlmostEqual(float(curves[60]["bank_down"]), .353406, places=6)
        self.assertAlmostEqual(float(curves[-1]["fixed_down"]), .307457, places=6)
        self.assertAlmostEqual(float(curves[-1]["bank_down"]), .361205, places=6)
        self.assertAlmostEqual(degrees(atan2(8*tan(radians(2)), 6.8))-2, .352574, places=6)

    def test_range_envelopes(self):
        # Recover the observer before wind drift and target bearings from the
        # original coordinates. Drift along a parallel ground line drops out.
        rays = []
        for i, row in enumerate(read(DATA / "figure6-tracks.csv")):
            x, y = float(row["jet_x_nm"]), float(row["jet_y_nm"])
            bearing = atan2(float(row["object_x_nm"])-x, float(row["object_y_nm"])-y) if i else -53.6*D
            drift = 120 * (10*i/30) / 3600
            rays.append((x+drift*sin(-35*D), y+drift*cos(-35*D), bearing))
        paths = []
        for row in read(GRID):
            start = float(row["start_nm"])
            if row["status"] != "ok" or start > 8 or start < 6 or not 10 <= float(row["close_pct"]) <= 20:
                continue
            w = float(row["wind_deg"])*D
            horizontal = start*cos(2*D)
            offset = horizontal*sin(rays[0][2]-w)
            gap = horizontal*tan(radians(2))
            paths.append([degrees(atan2(gap, (offset-x*cos(w)+y*sin(w))/sin(b-w)))-2
                          for x, y, b in rays])
        same = [path for path in paths if .35 <= path[-1] < .45]
        self.assertEqual((len(paths), len(same)), (190, 74))
        for i, c in enumerate(read(DATA / "tilt.csv")):
            for sample, name in [(paths, "all"), (same, "match")]:
                values = [p[i] for p in sample]
                self.assertAlmostEqual(min(values), float(c[name+"_min"]), delta=1e-7)
                self.assertAlmostEqual(max(values), float(c[name+"_max"]), delta=1e-7)
