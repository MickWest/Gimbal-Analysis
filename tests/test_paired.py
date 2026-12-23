"""Recount the paired events directly from the saved tables without the model packages."""

import csv
import json
from math import sqrt
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Studies/Reconstruction/timing/results/paired"


def rows(name):
    with (DATA / f"{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def switches(series, column):
    t = [float(row["midpoint"]) for row in series]
    v = [float(row[column]) for row in series]
    return [
        (x * abs(b) + y * abs(a)) / (abs(a) + abs(b))
        for x, y, a, b in zip(t, t[1:], v, v[1:])
        if a * b < 0
    ]


class TwoStops(unittest.TestCase):
    def test_one_path_for_both_turns(self):
        results = json.loads((DATA / "summary.json").read_text())
        grid = rows("grid")
        self.assertEqual(len({(r["start_nm"], r["wind_deg"]) for r in grid}), 5781)
        valid = [r for r in grid if r["status"] == "ok"]
        self.assertEqual(len(valid), 4478)
        self.assertTrue(all(float(r["max_nm"]) <= 10 for r in valid))
        near = [r for r in valid if 10 <= float(r["close_pct"]) <= 20]
        self.assertEqual(len(near), 454)

        def in_window(field, lo, hi):
            return {
                i
                for i, row in enumerate(near)
                if any(lo <= float(t) <= hi for t in row[field].split()[::2])
            }

        ground = in_window("ground", 718, 724)
        air = in_window("air", 868, 925)
        both = ground & air
        single = {
            i for i in both if len(near[i]["ground"].split()) == len(near[i]["air"].split()) == 1
        }
        counts = dict(
            paths=len(near), ground=len(ground), air=len(air), both=len(both), single=len(single)
        )
        self.assertEqual(counts, dict(paths=454, ground=27, air=114, both=19, single=5))
        self.assertEqual(counts, results["tests"]["crossing"])
        self.assertEqual(len(air & in_window("ground", 717, 719)), 7)
        means = in_window("ground_mean", 718, 724) & in_window("air_mean", 868, 925)
        self.assertEqual(len(means), 90)
        self.assertFalse(means & both)
        self.assertEqual(len(in_window("ground", 698, 704) & in_window("air", 848, 905)), 48)
        after = [float(near[i]["air"].split()[0]) for i in ground]
        self.assertEqual([len(after), min(after), max(after)], results["air_after_first"])

    def test_interval_velocities(self):
        example = [r for r in rows("examples") if r["example"] == "paired"]
        self.assertEqual(len(example), 102)
        for r in example:
            self.assertAlmostEqual(float(r["air_along_kt"]) - float(r["ground_along_kt"]), 120, 5)
        for field, expected in [("ground_along_kt", 720.831458), ("air_along_kt", 874.464760)]:
            (crossing,) = switches(example, field)
            self.assertAlmostEqual(crossing, expected, 5)
            adjacent = [r for r in example if abs(float(r["midpoint"]) - crossing) < 10]
            self.assertEqual(len(adjacent), 2)
            self.assertTrue(all(float(r["vertical_kt"]) > 9 for r in adjacent))

    def test_turning_observer(self):
        table = rows("control")
        turn = [r for r in table if r["observer"] == "turn"]
        chord = [r for r in table if r["observer"] == "chord"]
        self.assertEqual(len(turn), 103)
        self.assertEqual(len(turn), len(chord))
        for frame, expected in [("ground", 722.149834), ("air", 887.295791)]:
            true = "true_" + frame + "_kt"
            self.assertEqual([r[true] for r in turn], [r[true] for r in chord])
            self.assertGreater(min(float(r[true]) for r in turn), 100)
            field = "apparent_" + frame + "_along_kt"
            (crossing,) = switches(turn, field)
            self.assertAlmostEqual(crossing, expected, 5)
            self.assertEqual(switches(chord, field), [])

    def test_cloud_fits_and_apparent_stops(self):
        data = ROOT / "Claims/data"
        report = json.loads((data / "cloud-stops.json").read_text())
        with (data / "cloud-stop-paths.csv").open() as stream:
            paths = list(csv.DictReader(stream))
        with (data / "cloud-stops.csv").open() as stream:
            table = list(csv.DictReader(stream))
        self.assertEqual(len(paths), 1031)
        for case, stats in report["cases"].items():
            series = [r for r in table if r["case"] == case]
            self.assertEqual(len(series), 103)
            for field, (lo, hi) in zip(["ground", "air"], [(718, 724), (868, 925)]):
                (t,) = switches(series, field + "_kt")
                self.assertTrue(lo <= round(t) <= hi)
                self.assertAlmostEqual(t, stats["ten_frame"][field][0], 5)
                self.assertTrue(all(float(r["chord_" + field + "_kt"]) > 0 for r in series))
            prefix = case if case in ("original", "omitted") else "drift"
            if case != "tuned":
                for i, key in enumerate(["left", "up"]):
                    delta = [float(r[prefix + "_" + key]) - float(r[key]) for r in paths]
                    rms = sqrt(sum(d * d for d in delta) / len(delta))
                    self.assertLess(rms, 1)
                    self.assertAlmostEqual(rms, stats["rms_px"][i], 5)
        fixed = [float(r["no_roll_adjustment_up"]) for r in paths]
        error = [y - float(r["up"]) for y, r in zip(fixed, paths)]
        self.assertAlmostEqual(sqrt(sum(d * d for d in error) / len(paths)), 50.32, 2)
        self.assertAlmostEqual(fixed[924] - fixed[867], -0.80511, 5)
        self.assertEqual(report["grid_0_half_1_frame"], [19, 23, 30])
