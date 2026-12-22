"""Measure orientation of the displayed Gimbal patch. Python 3.11 and FFmpeg."""
import argparse
import csv
import hashlib
import json
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SHA = "78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd"
# Gray thresholds for the bright early target and dark late target.
CUTS = [(110, 15), (85, 30), (135, 5)]
BANDS = {"early": (1, 30), "before_switch": (341, 370), "after_switch": (381, 410),
         "twenty_seconds": (571, 600), "before_first": (690, 710), "after_first": (731, 751),
         "before_second": (785, 805), "before_third": (835, 855),
         "after_third": (950, 970), "end": (1001, 1021)}
EVENTS = [("first", "before_first", "after_first"), ("second", "before_second", "before_third"),
          ("third", "before_third", "after_third"), ("fourth", "after_third", "end")]


def decode(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected WMV. Compare the SHA-256 in docs/Method.md.")
    # FFmpeg's fast code rounds differently on ARM and x86. The plain code is the same on both.
    cmd = ["ffmpeg", "-cpuflags", "0", "-nostdin", "-v", "error", "-i", str(path), "-map", "0:v:0",
           "-fps_mode", "passthrough", "-vf", "crop=96:76:272:202",
           "-pix_fmt", "gray", "-f", "rawvideo", "pipe:1"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, np.uint8).reshape((1031, 76, 96))


def component(mask, step):
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype("uint8"), 8)
    if n < 2:
        raise ValueError("Missing patch")
    k = 1 + np.argmax(stats[1:, 4])
    left, top, w, h, size = stats[k]
    if min(left, top, mask.shape[0]-top-h, mask.shape[1]-left-w) < 1 or size < 20:
        raise ValueError("Clipped or tiny patch")
    y, x = np.where(labels == k)
    # Keep field pixels at their actual row spacing. The axis has no arrowhead.
    xx, xy, _, yy = np.cov(x, y*step).ravel()
    disc = math.hypot(xx-yy, 2*xy)
    angle = math.degrees(math.atan2(2*xy, xx-yy))/2
    ratio = math.sqrt((xx+yy+disc)/(xx+yy-disc))
    return angle, ratio, int(size)


def window(a, pair):
    lo, hi = pair
    return a[lo-1:hi]


def analyze(frames, white_cut, black_cut, field):
    angles = np.full(len(frames), np.nan)
    ratios = angles.copy()
    sizes = angles.copy()
    for i, crop in enumerate(frames):
        if i == 371:  # polarity transition in the woven image
            continue
        piece = crop if field is None else crop[field::2]
        mask = piece > white_cut if i < 371 else piece < black_cut
        angles[i], ratios[i], sizes[i] = component(mask, 1 if field is None else 2)
    def levels(a):
        return {k: float(np.median(window(a, b))) for k, b in BANDS.items()}
    med = levels(angles)
    smooth = np.full_like(angles, np.nan)
    smooth[2:-2] = np.median(np.lib.stride_tricks.sliding_window_view(angles, 5), axis=1)
    summary = {"white_above": white_cut, "black_below": black_cut, "field": field,
               "angle_deg": med, "axis_ratio": levels(ratios),
               "early_change_deg": med["twenty_seconds"]-med["early"],
               "white_change_deg": med["before_switch"]-med["early"],
               "black_change_deg": med["twenty_seconds"]-med["after_switch"]}
    for name, a, b in EVENTS:
        lo, hi = BANDS[a][1], BANDS[b][0]
        delta = med[b]-med[a]
        progress = (smooth-med[a])/delta
        event = {"change_deg": delta}
        for pct in (10, 50, 90):
            hit = np.flatnonzero(window(progress, (lo, hi)) >= pct/100)
            if not len(hit):
                raise ValueError(f"No {pct}% crossing for {name}")
            event[f"f{pct}"] = lo + int(hit[0])
        if name == "third":
            event["fraction"] = {str(f): float(progress[f-1]) for f in [861,891,920,931,941,946]}
        summary[name] = event
    return summary, (angles, smooth, ratios, sizes)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--video", type=Path, default=ROOT/"source/GIMBAL.wmv")
    p.add_argument("--out", type=Path, default=ROOT/"out")
    args = p.parse_args()
    frames = decode(args.video)
    rows, measures = [], []
    for w, b in CUTS:
        for field in [None, 0, 1]:
            s, cols = analyze(frames, w, b, field)
            rows.append(s)
            measures.append(cols)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    with (out/"axis.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["frame_zero", "paper_label", "angle_deg", "median5_deg",
                         "axis_ratio", "area_px"]+[f"angle_deg_run{i}" for i in range(2,10)])
        for i in range(len(frames)):
            data = [col[i] for col in measures[0]]+[v[0][i] for v in measures[1:]]
            writer.writerow([i, i+1]+[f"{v:.6f}" if np.isfinite(v) else "" for v in data])
    summary = {"sha256": SHA, "gray_crop_sha256": hashlib.sha256(frames.tobytes()).hexdigest(),
               "windows_one_based_inclusive": BANDS, "runs": rows}
    (out/"summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    print("NumPy", np.__version__, "OpenCV", cv2.__version__,
          subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0])
    print("Early change (degrees) and third rotation frame labels (10, 50, 90 percent)")
    for i, r in enumerate(rows, 1):
        print(i, round(r["early_change_deg"], 3), *[r["third"][k] for k in ("f10","f50","f90")])


if __name__ == "__main__":
    main()
