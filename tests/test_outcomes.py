"""Repeat the comparisons on Claims/Outcomes.md from the saved measurements."""
import csv
from pathlib import Path
import re
from statistics import median
import unittest


CLAIMS = Path(__file__).resolve().parents[1] / "Claims"


def rows(name):
    with (CLAIMS / "data" / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class Outcomes(unittest.TestCase):
    def test_claim_links(self):
        page = (CLAIMS / "Outcomes.md").read_text()
        with (CLAIMS / "source/claims.psv").open(encoding="utf-8-sig", newline="") as f:
            known = {r["id"] for r in csv.DictReader(f, delimiter="|")}
        linked = {i.upper() for i in re.findall(r"\(Claims\.md#(c\d+)\)", page)}
        self.assertEqual(linked, {"C04", "C18", "C19", "C27", "C29", "C38", "C39", "C40",
                                  "C42", "C43", "C49", "C50", "C60"})
        self.assertLessEqual(linked, known)

    def test_red_line_medians(self):
        data = rows("red-edit")
        page = (CLAIMS / "RedLine.md").read_text()
        article = re.findall(r"^\| (\d+\.\d+) s \| [^|]+ \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$", page, re.M)
        self.assertEqual(len(article), 5)
        for (time, *reported), center in zip(article, (150, 160, 185, 217, 237)):
            self.assertEqual(time, f"{center / 30:.2f}")
            window = [r for r in data if abs(int(r["edit_zero"]) - center) <= 3]
            self.assertEqual(len(window), 7)
            for row in window:
                self.assertAlmostEqual(float(row["patch_y"]) - float(row["arms_luma"]),
                                       float(row["gap"]), delta=0.00002)
            estimates = [median(float(r[field]) for r in window)
                         for field in ("arms_luma", "patch_y", "gap")]
            self.assertEqual(reported, [f"{value:.1f}" for value in estimates])

    def test_velocity_and_rotation(self):
        speeds = [r for r in rows("model") if r["air_kt"]]
        reversals = []
        for component in ("ground_along_kt", "air_along_kt"):
            signs = [int(b["start"]) for a, b in zip(speeds, speeds[1:])
                     if float(a[component]) * float(b[component]) < 0]
            self.assertEqual(len(signs), 1)
            reversals.extend(signs)
        self.assertEqual(reversals, [771, 941])
        axis = rows("axis")
        columns = ["angle_deg"] + [f"angle_deg_run{i}" for i in range(2, 10)]
        for offset, expected in [(1, (868, 925, 50, 97)), (3, (870, 926, 46, 98))]:
            for column in columns:
                angles = {int(r["frame_zero"]) + offset: float(r[column]) for r in axis if r[column]}

                def level(first, last):
                    return median(angles[i] for i in range(first, last + 1))

                before, after = level(835, 855), level(950, 970)
                turn = {i: (level(i - 2, i + 2) - before) / (after - before)
                        for i in range(855, 951)}
                start, end = [next(i for i, value in turn.items() if value >= threshold)
                              for threshold in (0.1, 0.9)]
                self.assertLess(reversals[0], start)
                self.assertLess(end, reversals[1])
                if column == "angle_deg":
                    self.assertEqual((start, end, round(100 * turn[891]), round(100 * turn[931])), expected)

    def test_pan_and_range(self):
        paths = rows("orientation_paths")
        for rule, expected in [("additive", (0.366, 0.361)), ("projected", (0.042, 0.035))]:
            y = [float(r["y_px"]) for r in paths if r["method"] == rule]
            self.assertEqual(len(y), 207)
            self.assertEqual(tuple(round((p - y[0]) * 0.35 / 428, 3) for p in (max(y), y[-1])), expected)
        pairs = rows("pairs")
        self.assertEqual(len(pairs), 45)
        for metric in ("all_local_rms_px", "geometry_path_rms_px"):
            self.assertTrue(all(float(r["turn_" + metric]) < float(r["reversal_" + metric]) for r in pairs))
        self.assertEqual(sum(r["both_success"] == "True" for r in pairs), 32)
        samples = rows("figure9")
        self.assertEqual(len(samples), 25)
        for key in ("up", "x"):
            self.assertLess(max(abs(float(r["fixed_near_" + key]) - float(r["fixed_far_" + key]))
                                for r in samples), 1e-6)

    def test_image_rotation_and_shape(self):
        axis = rows("axis")
        changes = {}
        for key in axis[0]:
            if key.startswith("angle_deg"):
                start, end = [median(float(r[key]) for r in axis[i:i + 30]) for i in (0, 570)]
                changes[key] = round(end - start, 2)
        self.assertEqual((len(changes), min(changes.values()), changes["angle_deg"], max(changes.values())),
                         (9, 2.32, 3.46, 4.98))
        blobs = rows("gimbal_blob")
        for first, last, ratio in [(385, 715, 2.22), (890, 980, 1.83)]:
            group = [r for r in blobs if first <= int(r["frame"]) <= last]
            self.assertEqual(len(group), last - first + 1)
            self.assertEqual({r["polarity"] for r in group}, {"black-hot"})
            self.assertEqual(median(float(r["L50_area_px"]) for r in group), 214)
            self.assertEqual(round(median(float(r["L50_major_px"]) / float(r["L50_minor_px"])
                                          for r in group), 2), ratio)
