"""Check headline values independently of the wording and verify the matched area calculation."""
import csv
import json
import math
from pathlib import Path
import re
from statistics import median, fmean
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLAIMS = ROOT / "Claims"


def rows(name):
    with (CLAIMS / "data" / f"{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def change(data, key, first, last):
    return median(float(r[key]) for r in data[last]) - median(float(r[key]) for r in data[first])


class PublicResults(unittest.TestCase):
    def test_third_turn(self):
        data = rows("axis")
        self.assertEqual([int(r["paper_label"]) for r in data], list(range(1, 1032)))
        # One-based labels 835–855 and 950–970, inclusive.
        angles = [-change(data, key, slice(834, 855), slice(949, 970))
                  for key in data[0] if key.startswith("angle_deg")]
        self.assertEqual(len(angles), 9)
        self.assertEqual((round(min(angles), 1), round(max(angles), 1)), (64.4, 66.5))
        spread = f"{min(angles):.1f}° to {max(angles):.1f}°"
        self.assertIn(spread, (ROOT / "README.md").read_text())
        self.assertIn(spread, json.loads((ROOT / "studies.json").read_text())["Gimbal-Rotation"]["result"])

    def test_early_rotation_and_streaks(self):
        # Both medians refer to WMV 0–29 and 570–599. Streaks are sampled by fives.
        streaks = rows("streaks")
        self.assertEqual([int(r["frame"]) for r in streaks], list(range(0, 1031, 5)))
        cloud = change(streaks, "streak", slice(0, 6), slice(114, 120))
        patch = change(rows("axis"), "angle_deg", slice(0, 30), slice(570, 600))
        values = [round(x, 2) for x in (cloud, patch, cloud - patch)]
        self.assertEqual(values, [18.62, 3.46, 15.16])
        for value in values:
            self.assertIn(f"{value:.2f}°", (CLAIMS / "Outcomes.md").read_text())
        closer = [abs(float(r["projected_residual"])) < abs(float(r["additive_residual"]))
                  for r in streaks]
        self.assertEqual((sum(closer[:100]), sum(closer[100:])), (89, 35))

    def test_rise_and_selected_jet(self):
        # Two distinct quantities round to 2.55 px. Compare the unrounded numbers.
        direct, = [float(r["relative_up"]) for r in rows("jet-video")
                   if (r["start"], r["frame"], r["w"], r["h"]) == ("867", "924", "150", "75")]
        heights = {int(r["wmv_zero"]): float(r["patch_up"]) for r in rows("red-native")
                   if r["method"] == "projected"}
        panorama = heights[924] - heights[867]
        example, = [r for r in rows("jet-timeline") if r["frame"] == "924"]
        self.assertEqual((round(direct, 6), round(panorama, 6), float(example["level_up"])),
                         (2.547830, 2.639070, 2.547435))
        self.assertAlmostEqual(float(example["direct_up"]), direct, places=6)
        self.assertAlmostEqual(float(example["observed_up"]), panorama, places=6)
        self.assertEqual(float(example["level_right"]), float(example["observed_right"]))
        for path in ("README.md", "Claims/README.md", "Claims/Findings.md", "Claims/RiseMeasurements.md"):
            self.assertIn(f"about {panorama:.1f} pixels", (ROOT / path).read_text().lower())
        jet = (CLAIMS / "JetTest.md").read_text()
        self.assertIn(f"+{panorama:.2f} pixels", jet)
        self.assertIn(f"+{float(example['level_up']):.2f} pixels", jet)
        changes = {r["case"]: float(r["up_px"]) for r in rows("jet-sensitivity")}
        self.assertEqual([round(changes[f"cloud_ft_{h}"], 2) for h in (14000, 17000)], [1.70, 4.75])

    def test_different_cloud_error_references(self):
        positions, centers = rows("straight-paths"), rows("tilt-jet")
        self.assertEqual((len(positions), len(centers)), (1031, 207))
        for model, expected in (("nominal", 18.16), ("fixed_level", 15.87), ("smooth", 0.59)):
            rms = math.sqrt(fmean((float(r[model+"_up"]) - float(r["up"]))**2 for r in positions))
            self.assertEqual(round(rms, 2), expected)
        self.assertEqual(round(math.sqrt(fmean(float(r["smooth_dy_px"])**2 for r in centers)), 2), 0.93)
        self.assertEqual(round(min(float(r["rms_m"]) for r in rows("coryat-exact")), 1), 117.2)

    def test_growth_windows_and_models(self):
        # Run the small standard-library calculation with all four original scene hashes.
        output = subprocess.check_output([sys.executable, "-B", str(CLAIMS / "scripts/growth.py"), "--check"])
        self.assertEqual(output.decode().splitlines(), (CLAIMS / "data/growth.csv").read_text().splitlines())
        table = rows("growth")
        self.assertEqual(len(table), 10)
        fits = sorted(rows("survey"), key=lambda r: float(r["all_local_rms_px"]))
        self.assertEqual([r["cell"] for r in fits[:4]],
                         [f"{name}_r32_turn_smooth6" for name in ("zerowind", "matchedlhs01", "matchedlhs02", "nominal")])
        self.assertEqual(sum(r["stage"] == "nominal_full_factorial" for r in fits), 90)
        self.assertTrue(all(float(r["geometry_path_rms_px"]) < float(fits[3]["geometry_path_rms_px"])
                            for r in fits[:3]))
        expected = {
            "measured": (8.85246, 4.01891),
            "nominal_r32_turn_smooth6": (-1.07242, 1.14904),
            "zerowind_r32_turn_smooth6": (0.34190, 3.41330),
            "matchedlhs01_r32_turn_smooth6": (2.02810, 5.25640),
            "matchedlhs02_r32_turn_smooth6": (0.02038, 1.98287),
        }
        for i, (mode, start, end) in enumerate([("white-hot", 2, 370), ("black-hot", 375, 1030)]):
            values = [r for r in table if r["polarity"] == mode]
            self.assertEqual({(r["first_wmv"], r["last_wmv"]) for r in values},
                             {(f"{start}-{start+29}", f"{end-29}-{end}")})
            self.assertEqual({r["source"]: float(r["change_pct"]) for r in values},
                             {name: pair[i] for name, pair in expected.items()})
            blob = {int(r["frame"]): float(r["L50_area_px"]) for r in rows("gimbal_blob")
                    if r["polarity"] == mode and r["failed"] == "False"}
            first = median(blob[j] for j in range(start, start+30))
            last = median(blob[j] for j in range(end-29, end+1))
            self.assertAlmostEqual(100*(last/first-1), expected["measured"][i], places=5)
        page = (CLAIMS / "Range.md").read_text()
        for name, (white, black) in expected.items():
            text = f"| {white:+.2f}% | {black:+.2f}% |".replace("-", "−")
            marker = "| Measured patch |" if name == "measured" else f"cells/{name}/"
            line, = [line for line in page.splitlines() if marker in line]
            self.assertIn(text, line)
        home = (ROOT / "README.md").read_text()
        for phrase in ("patch grows 8.85% in white-hot", "predict −1.07% to +2.03%",
                       "measured 4.02%", "1.15% to 5.26%"):
            self.assertIn(phrase, home)
        self.assertIn("patch grows +8.85% and +4.02%", (CLAIMS / "Outcomes.md").read_text())

    def test_outcome_coverage(self):
        linked = set(re.findall(r"Claims\.md#(c\d+)", (CLAIMS / "Outcomes.md").read_text()))
        parts = re.split(r"^### ([A-Z]\d+[a-z]?)$", (CLAIMS / "Claims.md").read_text(), flags=re.M)
        self.assertEqual(len(parts[1::2]), 94)
        self.assertEqual({key.lower() for key, body in zip(parts[1::2], parts[2::2])
                          if "[Discussed in Outcomes]" in body}, linked)
        self.assertEqual(len(linked), 13)
