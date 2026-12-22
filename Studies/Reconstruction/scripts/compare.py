"""Compare the Figure 7 clock to the image and score matched survey pairs. Standard library."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from runpy import run_path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]


def pairs(out):
    with (ROOT / "survey/results/survey/Results.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    index = {r["cell"]:r for r in rows}
    if len(index) != len(rows) or len(rows) != 450:
        raise ValueError("Expected 450 unique fits")
    settings = sorted({(r["cell"].split("_r")[0], r["camera"]) for r in rows})
    if len(settings) != 15:
        raise ValueError("Expected 5 settings and 3 cameras")
    records, estimates = [], {}
    metrics = ("all_local_rms_px", "geometry_path_rms_px")
    for env, camera in settings:
        for family, distance in [("stop_climb",4), ("stop_climb",6), ("stop_climb",8),
                                 ("turn",8), ("turn",20), ("turn",32)]:
            a = index[f"{env}_r{distance}_{family}_{camera}"]
            if a["admissible"] != "True":
                raise ValueError(a["cell"])
            estimates.setdefault(f"{family}_{distance}", []).append(a)
            if family == "turn":
                continue
            b = index[f"{env}_r32_turn_{camera}"]
            pair = {"reversal":a["cell"], "turn":b["cell"],
                    "both_success":a["solver_success"] == b["solver_success"] == "True"}
            for key in metrics:
                pair["reversal_"+key] = float(a[key])
                pair["turn_"+key] = float(b[key])
            pair["turn_lower_both"] = all(float(b[k]) < float(a[k]) for k in metrics)
            records.append(pair)
    with (out / "pairs.csv").open("w", newline="") as file:
        w = csv.DictWriter(file, fieldnames=records[0], lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    stops = [s for d in (4,6,8) for s in estimates[f"stop_climb_{d}"]]
    def diagnostics(group):
        return {"distinct_fits":len(group),
                "success":sum(row["solver_success"] == "True" for row in group),
                "touching_a_bound":sum(bool(row["bound_contacts"]) for row in group),
                "stop_time_at_bound":sum("ground_stop_time_s" in row["bound_contacts"] for row in group)}
    same_range_wins = sum(all(float(t[k]) < float(r[k]) for k in metrics)
                          for t,r in zip(estimates["turn_8"], estimates["stop_climb_8"], strict=True))
    return {"reversals":diagnostics(stops), "turn_32":diagnostics(estimates["turn_32"]),
            "turn_8_lower_both_than_stop_8":same_range_wins, "pairs":len(records), "turn_lower_both":sum(r["turn_lower_both"] for r in records),
            "both_success":sum(r["both_success"] for r in records),
            "both_success_and_lower":sum(r["both_success"] and r["turn_lower_both"] for r in records),
            "median_over_15":{k:{m: median(float(r[m]) for r in group) for m in metrics}
                              for k,group in estimates.items()}}


def image_comparison(model, *, label_offset=1):
    """Use paper label = zero-based WMV index + offset, including the two reference windows."""
    path = ROOT / "data/axis.csv"
    with path.open() as f:
        rows = list(csv.DictReader(f))
    if [(int(r["frame_zero"]), int(r["paper_label"])) for r in rows] != [(i, i+1) for i in range(1031)]:
        raise ValueError("Frame mapping")
    event = model["air_minimum"]
    before, after = [835,855], [950,970]
    runs = []
    for k in ["angle_deg"]+[f"angle_deg_run{i}" for i in range(2,10)]:
        values = {int(r["frame_zero"]) + label_offset:float(r[k]) for r in rows if r[k]}
        def level(a, b):
            return median(values[f] for f in range(a, b+1))
        a, b = level(*before), level(*after)
        filtered = {f:level(f-2,f+2) for f in range(before[1], after[0]+1)}
        progress = {f:(v-a)/(b-a) for f,v in filtered.items()}
        crossings = {str(p):next(f for f,v in progress.items() if v>=p/100) for p in [10,50,90]}
        l, c = event["plotted_label"], int(event["mean_center"])
        runs.append({"column": k, "before_deg":a, "after_deg":b, "crossings": crossings,
                     "fraction_at_label":progress[l], "fraction_at_center":progress[c],
                     "center_after_half_frames":c-crossings["50"]})
    return {"axis_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "before":before, "after":after, "runs":runs}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, default=ROOT/"timing/results/model.json")
    p.add_argument("--out", type=Path, default=ROOT/"out")
    p.add_argument("--full", action="store_true", help="Require every survey video and fit archive")
    args = p.parse_args()
    checker = run_path(str(ROOT / "survey/scripts/check_files.py"))
    bundled = checker["verify"](args.full)
    args.out.mkdir(exist_ok=True, parents=True)
    report = {"bundled_survey_files_checked":bundled, "survey":pairs(args.out),
              "image":image_comparison(json.loads(args.model.read_text()))}
    (args.out/"comparison.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    main()
