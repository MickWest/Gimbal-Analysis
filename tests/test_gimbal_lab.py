"""Offline checks for the numbers printed in Gimbal3D and GimbalInputs."""

import csv
import json
import math
from pathlib import Path
from statistics import median, linear_regression
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "Claims/data/gimbal-lab"


def rows(name):
    with (LAB / name).open() as f:
        return list(csv.DictReader(f))


def saved(name):
    return json.loads((LAB / name).read_text())


class GimbalLab(unittest.TestCase):
    def test_display_and_bars(self):
        movie, sweep, _ = saved("display.json")
        self.assertEqual((movie["path"], movie["aim"]), ("Turn50", "bumps"))
        self.assertEqual([len(d["azMismatches"]) for d in (movie, sweep)], [14, 13])
        self.assertEqual(movie["allFiveAtSamples"], 139)
        self.assertEqual(
            [movie["digitChecks"][k]["equal"] for k in ("airspeed", "mach", "altitude")],
            [1031, 995, 947],
        )
        self.assertEqual([r["roundsToTwo"] for r in movie["byOptics"]], [1031, 1031, 1031, 0])
        bars = {
            int(r["wmv_zero"]): float(r["raw_offset"])
            for r in rows("../arms-video.csv")
            if r["video"] == "GIMBAL" and r["accepted"] == "1"
        }
        self.assertEqual(len(bars), 1030)
        self.assertAlmostEqual(bars[867] - bars[924], 2.20, places=3)

    def test_tolerance(self):
        data = saved("sensitivity.json")
        trial = {r["label"]: r for r in data["changes"]}
        self.assertEqual(trial["baseline"]["counts"], [32, 159, 172, 172])
        self.assertEqual(trial["noExtraForce"]["counts"][1], 79)
        self.assertEqual(trial["spline"]["counts"][1], 172)
        self.assertIsNone(data["limits"][0]["ramp"])
        self.assertLess(trial["smallestPeak0.6"]["targetRmsPx"], trial["baseline"]["targetRmsPx"])
        self.assertGreater(trial["jacksonville"]["targetRmsPx"], 23)
        self.assertLess(trial["jaxShifted"]["targetRmsPx"], 5)
        self.assertEqual(trial["jaxShifted"]["rayCount"], 8179)

    def test_travel_and_drop(self):
        travel, drop = rows("travel.csv"), rows("drops.csv")
        for table in [travel, drop]:
            self.assertEqual([int(r["frame"]) for r in table], list(range(0, 1031, 5)))
        dx = [float(r["Turn50-bumps_px"]) - float(r["navy_px"]) for r in travel]
        self.assertAlmostEqual(dx[-1], 0.14, places=2)
        self.assertEqual(max(range(len(dx)), key=lambda i: abs(dx[i])) * 5, 515)
        self.assertAlmostEqual(max(map(abs, dx)), 34.03, places=2)
        for key, expected in [
            ("navy", -4.80),
            ("Turn50-follow", 9.27),
            ("Turn50-bumps", -6.34),
            ("Level50-follow", 9.74),
            ("Level50-bumps", -6.00),
        ]:
            change = float(travel[201][key + "_px"]) - float(travel[199][key + "_px"])
            self.assertAlmostEqual(change, expected, places=2)
        for key, expected in zip(list(drop[0])[2:], [3.38, 5.62, 6.34, 2.91, 2.65]):
            err = [float(r[key]) - float(r["navy_px"]) for r in drop]
            self.assertAlmostEqual(
                math.sqrt(sum(v * v for v in err) / len(err)), expected, places=2
            )

    def test_visible_boundary(self):
        for offset in (36, 48):
            data = [r for r in rows("gaps.csv") if int(r["offset"]) == offset]
            self.assertEqual(len(data), 207)
            for contrast in ("70", "80", "90"):
                gaps = [[float(r[k + contrast]) for r in data] for k in ("navy", "model")]
                trend = [linear_regression(range(870, 921, 5), g[174:185]).slope * 50 for g in gaps]
                self.assertLess(trend[0], 0)
                self.assertGreater(trend[1], 0)
                counts = [sum(x <= 0 for x in g) for g in gaps]
                if (offset, contrast) == (36, "80"):
                    self.assertEqual(counts, [0, 0])
                    self.assertEqual([round(x, 1) for x in trend], [-9.3, 1.9])
                    self.assertAlmostEqual(
                        median(abs(x - y) for x, y in zip(*gaps)), 2.35, places=2
                    )
                if (offset, contrast) == (48, "70"):
                    self.assertEqual(counts, [25, 2])

    def test_cloud_motion(self):
        arcs = rows("opening-groups.csv")
        for key, before, after in [("angle", 1.09, 0.38), ("bow", 0.29, 0.20)]:
            for mode, expected in [("old", before), ("new", after)]:
                delta = [float(r[key + "_" + mode]) - float(r[key + "_wmv"]) for r in arcs]
                self.assertAlmostEqual(median(map(abs, delta)), expected, places=2)
        movie = rows("pane-arcs.csv")
        shared = [
            r for r in movie if all(math.isfinite(float(r[k + "_end"])) for k in ("navy", "model"))
        ]
        self.assertEqual((len(movie), len(shared)), (76, 49))
        matches = [
            r
            for r in rows("shifts.csv")
            if min(float(r[k + "_r"]) for k in ("navy", "model")) >= 0.95
        ]
        self.assertEqual((len(matches), len({r["start"] for r in matches})), (294, 156))
        delta = [
            math.hypot(*(float(r["navy_" + k]) - float(r["model_" + k]) for k in ("dx", "dy")))
            for r in matches
        ]
        self.assertAlmostEqual(median(delta), 1.53, places=2)
