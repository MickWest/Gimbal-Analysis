"""Compare the headline numbers in the study pages with the tables they come from."""
import csv
import json
from pathlib import Path
from statistics import median
import unittest

ROOT = Path(__file__).resolve().parents[1]
KATANA = ROOT / "Studies/Katana"
RECONSTRUCTION = ROOT / "Studies/Reconstruction"
SURVEY = RECONSTRUCTION / "survey/results/survey/Results.csv"
SCORES = "all_local_rms_px", "geometry_path_rms_px"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def text(name):
    return (ROOT / name).read_text(encoding="utf-8").replace("−", "-").replace("**", "")


class Headlines(unittest.TestCase):
    def test_leveled_drops(self):
        last = {r["method"]: float(r["y_px"]) * .35 / 428
                for r in rows(KATANA / "results/orientation_paths.csv") if r["frame"] == "1030"}
        fits = json.loads((KATANA / "results/orientation.json").read_bytes())["fits"]
        streaks = json.loads((KATANA / "results/streaks.json").read_bytes())
        for name in last.keys() & fits.keys():
            self.assertAlmostEqual(fits[name]["down_deg"], last[name], delta=1e-6)
        for name in ("additive", "projected"):
            self.assertIn(name, fits)
            self.assertAlmostEqual(streaks[name]["drop_deg"], last[name], delta=1e-6)
        streak = streaks["streak"]
        self.assertAlmostEqual(streak["drop_deg"], streak["end_px"] * .35 / 428, delta=1e-9)
        shown = [f"{last['additive']:.3f}°", f"{last['projected']:.3f}°"]
        study = shown + [f"{streak['drop_deg']:.3f}°"]
        for name, values in (("README.md", shown), ("Studies/Katana/README.md", study)):
            for value in values:
                self.assertIn(value, text(name), name)

    def test_path_table(self):
        fits = rows(SURVEY)
        page = text("Studies/Reconstruction/README.md")
        table = ((4, "stop_climb", "reversal"), (6, "stop_climb", "reversal"),
                 (8, "stop_climb", "reversal"), (8, "turn", "turn"), (20, "turn", "turn"), (32, "turn", "turn"))
        for distance, family, label in table:
            group = [r for r in fits if float(r["range_initial_nm"]) == distance and r["family"] == family]
            self.assertEqual(len(group), 15)
            cells = " | ".join(f"{median(float(r[key]) for r in group):.2f}" for key in SCORES)
            self.assertIn(f"| {distance} NM {label} | {cells} |", page)
        pairs = rows(RECONSTRUCTION / "results/pairs.csv")
        self.assertTrue(all(r["turn_lower_both"] == "True" for r in pairs))
        success = sum(r["both_success"] == "True" for r in pairs)
        self.assertIn(f"all {len(pairs)} comparisons, including the {success} in which", page)

    def test_relaxed_reversals(self):
        fits = {r["cell"]: r for r in rows(SURVEY)}
        refits = rows(RECONSTRUCTION / "results/relaxed_reversals.csv")
        self.assertEqual({(r["reversal"], r["turn"]) for r in refits},
                         {(r["reversal"], r["turn"]) for r in rows(RECONSTRUCTION / "results/pairs.csv")})
        self.assertEqual(len(refits), 45)
        wins = {}
        failed = failed_exceptions = both = both_wins = 0
        for r in refits:
            for key, name in zip(SCORES, ("local", "path")):
                self.assertEqual(float(r[f"published_reversal_{name}_px"]), float(fits[r["reversal"]][key]))
                self.assertEqual(float(r[f"turn_{name}_px"]), float(fits[r["turn"]][key]))
            local, path = (float(r[f"turn_{n}_px"]) < float(r[f"refit_reversal_{n}_px"]) for n in ("local", "path"))
            self.assertEqual(r["turn_lower_both"], str(local and path))
            self.assertTrue(path)
            if not local:
                self.assertTrue(r["reversal"].endswith("bankpitch"))
            self.assertIn(r["refit_solver_success"], ("True", "False"))
            if r["refit_solver_success"] == "False":
                self.assertEqual(int(r["refit_nfev"]), 60)
                failed += 1
                failed_exceptions += not (local and path)
            elif fits[r["turn"]]["solver_success"] == "True":
                both += 1
                both_wins += local and path
            distance = int(float(fits[r["reversal"]]["range_initial_nm"]))
            wins[distance] = wins.get(distance, 0) + (local and path)
        self.assertEqual(wins, {4: 15, 6: 14, 8: 11})
        self.assertEqual((sum(wins.values()), failed, failed_exceptions), (40, 22, 4))
        self.assertEqual((both_wins, both), (18, 19))
        page = text("Studies/Reconstruction/README.md")
        self.assertIn(f"changes the count from {len(refits)} to {sum(wins.values())}.", page)
        self.assertIn(f"in {wins[4]} of 15 settings at 4 NM, {wins[6]} at 6 NM and {wins[8]} at 8 NM", page)
        self.assertIn(f"In {failed} refits the solver reached 60 evaluations without reporting success", page)
        self.assertIn(f"Among the {both} pairs where both solvers reported success, the turn had lower "
                      f"errors on both measures in {both_wins}.", page)
        summary = (f"Allowing a negative cubic term leaves {sum(wins.values())} of {len(refits)}, "
                   f"with {failed} refits reporting no convergence.")
        self.assertIn(summary, text("README.md"))
        studies = json.loads((ROOT / "studies.json").read_text())
        self.assertIn(summary, studies["Gimbal-Reconstruction"]["result"])

    def test_rotation(self):
        angles = {int(r["paper_label"]): float(r["angle_deg"])
                  for r in rows(ROOT / "Studies/Rotation/results/axis.csv") if r["angle_deg"]}
        before, after = (median(angles[n] for n in span) for span in (range(835, 856), range(950, 971)))
        page = text("Studies/Rotation/README.md")
        self.assertIn(f"≈ {after - before:.1f}°", page)
        self.assertIn(f"| Third | {before:.2f}° | {after:.2f}° | 891 |", page)


if __name__ == "__main__":
    unittest.main()
