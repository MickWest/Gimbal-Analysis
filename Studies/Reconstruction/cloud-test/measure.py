"""Optional extraction from the archived WMV. Never overwrites the video."""

import argparse
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "katana"))
import extract


def measure(images, out):
    rows = []
    for f in sorted(set(range(0, 1031, 5)) | set(range(3, 1031, 5))):
        roi = images[f][202:278, 272:368]
        early = f < 371
        row = [f]
        for bright, dark in ((135, 10), (110, 15), (110, 20), (85, 30)):
            mask = roi > bright if early else roi < dark
            n, _, stats, centers = cv2.connectedComponentsWithStats(
                mask.astype(np.uint8), connectivity=8
            )
            assert n > 1
            k = 1 + np.argmax(stats[1:, 4])
            x, y, w, h, count = stats[k]
            assert min(x, y, 96 - x - w, 76 - y - h) > 0 and count >= 20, (
                f,
                bright,
                dark,
                stats[k],
            )
            row.extend([*(centers[k] + [272, 202]), count])
        rows.append(row)
    with (out / "target.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            ["frame"]
            + [f"{q}_{c}" for c in (10, 15, 20, 30) for q in ["x", "y", "count"]]
        )
        writer.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "regenerated")
    p.add_argument("--target-only", action="store_true")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    extract.VIDEO = args.video
    extract.SOURCE = ROOT / "input"
    imgs = extract.decode() if args.target_only else extract.extract(args.out)[0]
    measure(imgs, args.out)
    if not args.target_only:
        extract.match_clouds([imgs[0]] * 2 + imgs[:-2], args.out, "padded_")
