"""Check the Figure 7 timing comparison under two possible video alignments."""
import csv
import json
from collections import defaultdict

from compare import ROOT, image_comparison


def panel_offset():
    """Find each Figure 9 panel's best WMV frame independently for sky and cloud texture."""
    panels = defaultdict(list)
    with (ROOT / "cloud-test/input/panels.csv").open() as stream:
        for row in csv.DictReader(stream):
            panels[int(row["label"])].append(row)
    if sorted(panels) != [821, 881, 941]:
        raise ValueError("Expected all three Figure 9 panels")
    offsets = set()
    for label, rows in panels.items():
        if len(rows) != 31 or len({r["source"] for r in rows}) != 31:
            raise ValueError(f"Expected 31 distinct frames at {label}")
        for metric in ("sky_corr", "cloud_corr"):
            best = max(float(r[metric]) for r in rows)
            offsets.update(label - int(r["source"]) for r in rows if float(r[metric]) == best)
    if len(offsets) != 1:
        raise ValueError("The panels or the two measures disagree on the offset")
    return offsets.pop()


def main():
    model = json.loads((ROOT / "timing/results/model.json").read_text())
    minimum = model["air_minimum"]
    label, center = minimum["plotted_label"], int(minimum["mean_center"])
    if (label, center) != (891, 931):
        raise ValueError("The model times differ from those in the timing comparison")
    offset = panel_offset()
    if offset != 3:
        raise ValueError(f"Unexpected Figure 9 offset {offset}")
    for shift, expected in [(1, (50.08, 96.97, 891, 895)), (offset, (45.71, 97.77, 893, 897))]:
        runs = image_comparison(model, label_offset=shift)["runs"]
        halfway = [r["crossings"]["50"] for r in runs]
        first = runs[0]
        at_label = round(100 * first["fraction_at_label"], 2)
        at_center = round(100 * first["fraction_at_center"], 2)
        result = (at_label, at_center, min(halfway), max(halfway))
        if len(runs) != 9 or result != expected:
            raise ValueError(f"Unexpected comparison at offset {shift}: {result}")
        print(f"WMV index = label - {shift}   {label}: {at_label:.2f}%   "
              f"{center}: {at_center:.2f}%   halfway: {min(halfway)}–{max(halfway)}")


if __name__ == "__main__":
    main()
