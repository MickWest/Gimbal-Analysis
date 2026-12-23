"""Check reported comparisons directly from their rows, using the standard library."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean, median
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT/name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class Measurements(unittest.TestCase):
    def test_intro_figures_match_saved_results(self):
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/intro_figures.py")], check=True)

    def test_gofast_windows(self):
        table = json.loads((ROOT/"Claims/data/controller/gofast_windows.json").read_bytes())
        self.assertEqual(table["direction_tolerance_deg"], 30)
        distances = []
        for event in table["events"]:
            lo, hi = event["frame_window"]
            differences = []
            for shift in event["detections_in_window"]:
                self.assertTrue(lo <= shift["onset_frame"] <= hi)
                diff = shift["direction_deg"] - event["predicted_direction_deg"]
                differences.append(abs((diff + 180) % 360 - 180))
            distances.append(differences)
        self.assertEqual([len(values) for values in distances], [0, 2, 2])
        self.assertGreater(min(distances[1]), 160)
        self.assertEqual([any(d <= table["direction_tolerance_deg"] for d in values)
                          for values in distances], [False, False, True])

    def test_speed_window_and_rotation(self):
        # Look for the lowest average across all complete ten-interval windows.
        # Use actual interval ends. Neither the reported minimum nor the plotted
        # centers enter the search. This assumes equal interval lengths.
        speeds = rows("Studies/Reconstruction/timing/results/model.csv")
        samples = [r for r in speeds if r["air_kt"]]
        self.assertEqual([int(r["start"]) for r in samples], list(range(11, 1031, 10)))
        self.assertTrue(all(int(r["end"])-int(r["start"])==10 for r in samples))
        windows = [samples[i:i+10] for i in range(len(samples)-9)]
        def mean_speed(w):
            return fmean(float(r["air_kt"]) for r in w)
        best = min(windows, key=mean_speed)
        start, end = int(best[0]["start"]), int(best[-1]["end"])
        label = int(min(speeds, key=lambda r: float(r["mean_air_kt"]))["label"])
        center = (start+end)//2
        self.assertEqual((label,start,end,center), (891,881,981,931))
        self.assertAlmostEqual(mean_speed(best),33.99,places=2)
        # Two possible offsets between the model labels and the video.
        angles = [float(r["angle_deg"]) if r["angle_deg"] else None
                  for r in rows("Studies/Rotation/results/axis.csv")]
        for offset,expected in [(1,[50.08,96.97]), (3,[45.71,97.77])]:
            def angle(frame, radius):
                i = frame-offset
                return median(angles[i-radius:i+radius+1])
            low,high = angle(845,10), angle(960,10)
            self.assertEqual([round(100*(angle(t,2)-low)/(high-low),2)
                              for t in (label,center)],expected)

    def test_illustration_frame(self):
        scores = rows("Claims/data/graves-frame.csv")
        self.assertEqual([int(r["wmv_zero"]) for r in scores],list(range(1031)))
        for scale in (835,845,855):
            for region in ("clouds","wide"):
                key = f"{region}_{scale}"
                values = [float(r[key]) for r in scores]
                self.assertGreater(values[514], max(values[:514]+values[515:]))
        self.assertAlmostEqual(float(scores[514]["wmv_seconds"]), 514*1001/30000,places=5)
        # A nearby frame is a close competitor. A score is not a probability.
        self.assertEqual(round(float(scores[515]["clouds_845"]),3),0.892)

    def test_rise_table(self):
        # Keep WMV indices, one-based WMV counts and paper labels separate.
        def values(name):
            return rows("Claims/data/"+name+".csv")

        direct, = [float(r["relative_up"]) for r in values("jet-video")
                   if (r["start"],r["frame"],r["w"],r["h"])==("867","924","150","75")]
        pivot = {r["method"]:float(r["object_up"]) for r in values("pivot-intervals")
                 if (r["first"],r["last"])==("868","925")}
        interpolated = {(r["method"],int(r["wmv_zero"])):float(r["patch_up"])
                        for r in values("red-native")}
        measured = {int(r["frame"]):float(r["up"]) for r in values("straight-paths")}
        panels = {int(r["label"]):(int(r["wmv_panel_grid"]),float(r["observed_up"]))
                  for r in rows("Studies/Reconstruction/cloud-test/results/figure9.csv")}
        self.assertEqual([panels[n][0] for n in (821,881,941)],[818,878,938])
        rises = [direct, pivot["projected"],
                 interpolated["projected",924]-interpolated["projected",867],
                 measured[924]-measured[867], pivot["additive"],
                 interpolated["additive",924]-interpolated["additive",867],
                 pivot["bank"], pivot["streak"], panels[941][1]-panels[821][1]]
        table = (ROOT/"Claims/RiseMeasurements.md").read_text().splitlines()
        reported = [line.split("|")[-2].strip() for line in table
                    if line.startswith(("| 867–924 |","| 818–938 |"))]
        self.assertEqual([f"{v:.2f}" for v in rises],reported)

    def test_survey_summary(self):
        stats=json.loads((ROOT/"Studies/Reconstruction/results/comparison.json").read_bytes())["survey"]
        self.assertEqual((stats["pairs"],stats["turn_lower_both"],stats["both_success_and_lower"]),
                         (45,45,32))
        self.assertEqual(stats["reversals"]["touching_a_bound"],45)
        self.assertEqual(stats["turn_8_lower_both_than_stop_8"],12)

    def test_figure9_manifest(self):
        folder=ROOT/"Studies/Reconstruction/cloud-test"
        entries=(folder/"MANIFEST.sha256").read_text().splitlines()
        self.assertTrue(entries)
        for entry in entries:
            digest, name=entry.split("  ",1)
            source=(folder/name).resolve()
            self.assertTrue(source.is_relative_to(folder))
            self.assertEqual(sha256(source.read_bytes()).hexdigest(), digest, name)

    def test_clear_air_reference_paths(self):
        data = json.loads((ROOT/"data/IB6830/results/paths.json").read_bytes())["paths"]
        far = [p for p in data if p["group"] == "G_time" and p["hypothesis"] == "far"]
        self.assertEqual(len(far), 84)
        heights = [p["a_h_m"] for p in far]
        self.assertEqual((round(min(heights)), round(max(heights))), (7779, 7917))
        self.assertAlmostEqual(min(p["h_min_m"] for p in far), 5975.37, places=2)
        expected = {"IB6830":(12,56.5,96.2,0.153,0.234),
                    "E20":(28,4.0,37.1,0.386,0.501),
                    "E21":(28,8.5,13.9,0.448,0.472),
                    "P24":(28,3.3,26.4,0.411,0.509)}
        bins = {k:[] for k in expected}
        for p in data:
            if p["group"]=="IB6830_ref":
                key="IB6830"
            elif p["group"]=="G_time" and p["hypothesis"]=="far":
                self.assertAlmostEqual(p["range_km"],32*1.852)
                key=p["evening"]
            else:
                continue
            bins[key].append((p["water_mm"], p["bands"]["MX15_3-5um_750K"]["total"]))
        for key,values in bins.items():
            water,signal=zip(*values)
            self.assertEqual((len(values),round(min(water),1),round(max(water),1),
                              round(min(signal),3),round(max(signal),3)),expected[key])
            if key!="IB6830":
                self.assertGreater(min(signal),max(s for _,s in bins["IB6830"]))


if __name__=="__main__":
    unittest.main()
