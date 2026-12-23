"""Recount events, cloud comparisons and solver checks from the saved rows."""
import csv
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "Studies/Reconstruction"
SURVEY = STUDY / "survey/results"
METRICS = ("all_local_rms_px", "geometry_path_rms_px")


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def wins(turn, other):
    return all(float(turn[k]) < float(other[k]) for k in METRICS)


class ReconstructionCounts(unittest.TestCase):
    def test_events_in_rotation_band(self):
        data = json.loads((STUDY / "timing/results/sensitivity.json").read_text())
        cases = [c for c in data["cases"] if 10 <= c["range_reduction_pct"] <= 20]
        self.assertEqual((len(data["cases"]), len(cases)), (48, 32))
        self.assertEqual(data["rotation_band"], [861, 920])
        summary = data["counts"]
        expected = {"ground_axis": (0, 0), "air_axis": (15, 6), "air_upwind": (12, 6)}
        alternatives = [("grid", 861, 920, 13), ("grid", 868, 925, 13),
                        ("grid", 870, 926, 15), ("intersection", 861, 920, 12)]
        for method, lo, hi, slow_count in alternatives:
            subset = [case[method] for case in cases]
            self.assertEqual(sum(len(r["ground_axis"]) == 1 for r in subset), 21)
            for key, counts in expected.items():
                # A setting with multiple changes still contributes only once.
                hits = [r[key] for r in subset if any(lo <= n <= hi for n in r[key])]
                sole = sum(len(events) == 1 for events in hits)
                self.assertEqual((len(hits), sole), counts, (lo, hi, key))
                self.assertEqual(summary[key]["any_change_in_rotation_band_in_subset"], len(hits))
                self.assertEqual(summary[key]["sole_change_in_rotation_band_in_subset"], sole)
            slow = sum(lo <= r["air_min_midpoint"] <= hi for r in subset)
            self.assertEqual(slow, slow_count, (method, lo, hi))
        self.assertEqual(summary["air_min_midpoint_in_rotation_band_in_subset"], 13)
        page = (STUDY / "timing/docs/Sensitivity.md").read_text()
        for row in ("Ground velocity changes sign along the prescribed track | 0 | 0",
                    "Air-relative velocity changes sign along the prescribed track | 15 | 6",
                    "Air-relative velocity changes sign along the upwind axis | 12 | 6",
                    "Midpoint of the slowest ten-frame horizontal airspeed interval | 13 | —"):
            self.assertIn(f"| {row} |", page)
        overview = (STUDY / "README.md").read_text()
        self.assertIn("along the prescribed track in **15 of 32** settings", overview)
        self.assertIn("Ground velocity along that line changes sign in **none**", overview)

    def test_matched_turns(self):
        by_name = {r["cell"]: r for r in read(SURVEY / "survey/Results.csv")}
        self.assertEqual(len(by_name), 450)
        pairs = [(r, by_name[key.replace("_r32_", "_r8_")])
                 for key, r in by_name.items() if "_r32_turn_" in key]
        solved = [(a, b) for a, b in pairs if a["solver_success"] == b["solver_success"] == "True"]
        free = [(a, b) for a, b in solved if not (a["bound_contacts"] or b["bound_contacts"])]
        for group, expected in ((pairs, (14, 15)), (solved, (9, 10)), (free, (1, 2))):
            self.assertEqual((sum(wins(a, b) for a, b in group), len(group)), expected)
        # These pairs instead keep the range fixed and change motion family.
        for index, expected in ((0, 13), (1, 12)):
            turns = [pair[index] for pair in pairs]
            self.assertEqual(sum(wins(t, by_name[t["cell"].replace("_turn_", "_stop_climb_")])
                                 for t in turns), expected)
        report = (STUDY / "survey/report.md").read_text()
        for row in ("8 NM level turn versus 8 NM reversal | 12 of 15",
                    "32 NM level turn versus 32 NM reversal | 13 of 15",
                    "32 NM level turn versus 8 NM level turn | 14 of 15"):
            self.assertIn(f"| {row} |", report)

    def test_refit_objectives(self):
        original = {r["cell"]: r for r in read(SURVEY / "survey/Results.csv")}
        refits = read(STUDY / "results/relaxed_reversals.csv")
        cubic = [float(r["refit_cubic_mps4"]) for r in refits]
        self.assertAlmostEqual(min(cubic), -0.005304, delta=0.0000005)
        self.assertTrue(all(-0.025 < b <= 0.025 for b in cubic))
        changes = []
        retained = 0
        self.assertEqual(sum(r["refit_nfev"] == "60" and r["refit_solver_success"] == "True"
                             for r in refits), 1)
        for r in refits:
            before, turn = original[r["reversal"]], original[r["turn"]]
            factor = float(r["refit_objective"]) / float(before["objective"])
            self.assertGreater(factor, 0)
            if factor > 1:
                changes.append(factor - 1)
                retained += wins(turn, before)
            else:
                retained += wins(turn, {METRICS[0]: r["refit_reversal_local_px"],
                                        METRICS[1]: r["refit_reversal_path_px"]})
        self.assertEqual(sorted(round(100 * c, 2) for c in changes if c >= 1e-6),
                         [10.55, 10.80, 48.94])
        self.assertEqual(sum(c < 1e-6 for c in changes), 2)
        self.assertEqual(retained, 40)

    def test_joint_turn_conditions(self):
        turns = {int(float(r["range_initial_nm"])): r
                 for r in read(SURVEY / "joint/Results.csv") if r["family"] == "turn"}
        expected_errors = {12: (1.79, 4.0), 20: (1.70, 3.0), 32: (1.68, 4.5)}
        for nm, scores in expected_errors.items():
            r = turns[nm]
            self.assertEqual((round(float(r[METRICS[0]]), 2), round(float(r[METRICS[1]]), 1)), scores)
            self.assertEqual(r["camera"], "smooth6")
            self.assertAlmostEqual(float(r["fov_deg"]), 0.387 if nm == 12 else 0.350, delta=0.0005)
            scene = json.loads((SURVEY / "joint/cells" / r["cell"] / "Scene.json").read_text())
            self.assertEqual(len(scene["roll_correction_knots_deg"]), 6)
            self.assertEqual(all(w["knots"] == 0 for w in scene["winds"].values()), nm != 12)
            if nm in (20, 32):
                self.assertEqual((r["selected_solver_success"], int(r["selected_nfev"])), ("False", 100))


if __name__ == "__main__":
    unittest.main()
