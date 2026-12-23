"""Check bank, bank plus pitch, Jet Up and the Sin Cos approximation on the same tracks."""
import cmath
import csv
import itertools
import math
from pathlib import Path
import statistics
import unittest


STUDY = Path(__file__).resolve().parents[1] / "Studies/Katana"
PIVOT = complex(317.5, 241.5)
CLOUD = complex(285, 335.5)


def rows(name):
    with (STUDY / "results" / name).open(newline="") as stream:
        yield from csv.DictReader(stream)


def positions(group, suffix):
    return [complex(float(r["x"+suffix]), float(r["y"+suffix])) for r in group]


def endpoint(center, other):
    """Map the cloud-window center to one endpoint by a rigid least-squares fit."""
    p, q = sum(center) / len(center), sum(other) / len(other)
    z = sum((a-p).conjugate() * (b-q) for a, b in zip(center, other, strict=True))
    return q + (CLOUD-p) * z / abs(z)


def axial(deg):
    return (deg+90) % 180 - 90


def measure():
    motion = list(rows("local_motion.csv"))
    # Image y increases downwards. Positive angles rotate clockwise.
    angles = {"bank": [float(r["bank_deg"]) for r in rows("display.csv")]}
    for key in ("additive", "projected", "sin_cos"):
        angles[key] = [-float(r[key+"_deg"]) for r in motion]
    result = {key: [] for key in angles}
    groups = itertools.groupby(rows("local_tracks.csv"), key=lambda r: int(r["frame"]))
    for (i, tracks), m in zip(groups, motion, strict=True):
        kept = [r for r in tracks if r["kept"] == "1"]
        start, end = int(m["start"]), int(m["end"])
        if (i != int(m["frame"]) or len(kept) != int(m["n"])
                or any((int(r["start"]), int(r["end"])) != (start, end) for r in kept)):
            raise ValueError(f"Inconsistent tracks for frame {i}")
        center = positions(kept, "")
        a = endpoint(center, positions(kept, "_start")) - PIVOT
        b = endpoint(center, positions(kept, "_end")) - PIVOT
        for key, turns in angles.items():
            # Rigid fits commute with changing the axes in each picture.
            # Turn the two positions separately, then measure their difference.
            delta = (b * cmath.rect(1, math.radians(turns[end]))
                     - a * cmath.rect(1, math.radians(turns[start])))
            streak = axial(float(m["streak_deg"]) + turns[i])
            direction = axial(math.degrees(cmath.phase(delta)))
            result[key].append((delta, streak, direction))
    return result


def rms(values):
    return math.sqrt(sum(v*v for v in values) / len(values))


def scores(samples):
    return (rms([s for _, s, _ in samples]), rms([a for _, _, a in samples]))


class Stitching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.traces = measure()
        cls.article = (STUDY / "README.md").read_text(encoding="utf-8").replace("**", "")

    def test_early_direction_table(self):
        for key, title in (("bank", "Artificial horizon alone"), ("additive", "Bank plus pitch"),
                           ("projected", "Projected aircraft up"), ("sin_cos", "Sin Cos")):
            trace = self.traces[key]
            self.assertEqual(len(trace), 1031)
            streak, motion = scores(trace[:500])
            if key == "sin_cos":
                self.assertIn(f"{streak:.2f}° for streaks and {motion:.2f}° for motion", self.article)
            else:
                self.assertIn(f"| {title} | {streak:.2f}° | {motion:.2f}° |", self.article)

    def test_apparent_drops(self):
        paths = {(r["method"], int(r["frame"])): float(r["y_px"]) for r in rows("paths.csv")}
        streaks = list(rows("streaks.csv"))
        section = self.article.split("## Four ways to choose level\n")[1].split("\n## ")[0]
        table = [line for line in section.splitlines() if line.startswith("| ")][1:]
        self.assertEqual(len(table), 4)
        for line, title, method in zip(table, ("Artificial horizon alone", "Bank plus pitch",
                                              "Projected aircraft up", "Cloud streaks"),
                                       ("bank", "pitch3.6", "projected", "streak"), strict=True):
            if method in ("bank", "pitch3.6"):
                drop = (paths[method, 1030] - paths[method, 0]) * .35 / 428
            else:
                drop = float(streaks[-1][method + "_drop"])
            self.assertIn(title, line)
            self.assertTrue(line.endswith(f"| {drop:.3f}° |"), line)
        for key in ("additive", "projected"):
            step = float(streaks[1][key+"_drop"]) * 428 / .35
            self.assertIn(f"{step:.2f} pixels down", self.article)

    def test_changing_cloud_slope(self):
        # Give each rule the same two free parameters, offset and slope vs azimuth.
        samples = list(rows("streaks.csv"))
        x = [float(r["az"]) for r in samples]
        self.assertEqual((len(x), min(x), max(x)), (207, -54, 7))
        for key, label, digits, expected_rms in (("additive", "bank plus pitch", 0, 2.38),
                                                ("projected", "Jet Up", 1, 2.17)):
            y = [axial(float(r["streak"]) - float(r[key])) for r in samples]
            slope, offset = statistics.linear_regression(x, y)
            change = abs(slope) * (max(x) - min(x))
            self.assertIn(f"{change:.{digits}f}° with {label}", self.article)
            residual = [b - slope*a - offset for a, b in zip(x, y, strict=True)]
            self.assertAlmostEqual(rms(residual), expected_rms, places=2)

    def test_motion_overlay(self):
        # Check the caption from the feature coordinates, independently of
        # the movie CSV and plotter. The first section covers frames 0 to 70.
        for key, name in (("additive", "bank plus pitch"), ("projected", "Jet Up")):
            samples = self.traces[key][::5]
            gaps = [abs(axial(direction - streak)) for _, streak, direction in samples]
            self.assertIn(f"{statistics.median(gaps):.1f}° with {name}", self.article)
            self.assertEqual([5*i for i, (d, _, _) in enumerate(samples) if d.real < 0],
                             [1000, 1005])
            first = samples[:15]
            # The first track spans five frames. The rest here span ten.
            mean_v = sum(d / (10 if i else 5) for i, (d, _, _) in enumerate(first)) / len(first)
            motion = -math.degrees(cmath.phase(mean_v))
            bands = -statistics.mean(angle for _, angle, _ in first)
            opening = self.article.split("### Do the clouds move along the streaks?")[1].split("\n\n")[1]
            for angle in (motion, bands):
                self.assertIn(f"{angle:.1f}°", opening)

    def test_against_leveled_movie(self):
        # The movie fits already rotated coordinates. Check both components,
        # including the slow frames in which the direction reverses.
        counts = {"additive": 0, "projected": 0}
        for row in rows("leveled-motion.csv"):
            key, i = row["method"], int(row["frame"])
            self.assertEqual(counts[key], i)
            counts[key] += 1
            delta, streak, angle = self.traces[key][i]
            for got, want in ((delta.real, float(row["dx_px"])), (delta.imag, float(row["dy_px"])),
                              (streak, float(row["streak_deg"])), (angle, axial(float(row["motion_deg"])))):
                self.assertAlmostEqual(got, want, delta=1e-5)
        self.assertEqual(list(counts.values()), [1031, 1031])


if __name__ == "__main__":
    unittest.main()
