"""Local shifts, target centroids and geometric illustrations for the Katana calculations."""

import csv
import json
import math
from collections import defaultdict
from statistics import median

import cv2
import numpy as np
from extract import ROOT, decode

SCALE = 0.35 / 428


def read(filename):
    with filename.open() as stream:
        return list(csv.DictReader(stream))


def offset_y(row, x, y):
    a = math.radians(float(row["rotation_deg"]))
    return (float(x) - 317.5) * math.sin(a) + (float(y) - 241.5) * math.cos(a)


def shifts(source, out, paths):
    """Do not use the fitted translations. Compare the paired, rotated offsets."""
    pairs = defaultdict(list)
    for m in read(source / "matches.csv"):
        i, j = int(m["f0"]), int(m["f1"])
        if j - i == 5:
            pairs[i].append(m)
    results = {}
    with (out / "five_frame_shifts.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["method", "f0", "f1", "pairs", "median_rise_px", "cumulative_deg"]
        )
        for method in ("bank", "pitch3.6"):
            path, rises = paths[method], []
            for i in range(0, 1030, 5):
                rise = median(
                    offset_y(path[i], m["x0"], m["y0"])
                    - offset_y(path[i + 5], m["x1"], m["y1"])
                    for m in pairs[i]
                )
                rises.append(rise)
                writer.writerow(
                    [method, i, i + 5, len(pairs[i]), rise, sum(rises) * SCALE]
                )
            results[method] = {
                "positive_first_103": sum(r > 0 for r in rises[:103]),
                "first_103_deg": sum(rises[:103]) * SCALE,
                "positive_last_103": sum(r > 0 for r in rises[103:]),
                "last_103_deg": sum(rises[103:]) * SCALE,
                "all_deg": sum(rises) * SCALE,
            }
    return results


def centroids(frames, out, path):
    results = {}
    with (out / "centroids.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["threshold", "frame", "area_px", "x_px", "y_px", "registered_y_px"]
        )
        for cutoff in (10, 20, 30):
            yy = []
            for i in range(975, 996, 5):
                mask = (frames[i][210:264, 280:360] < cutoff).astype(np.uint8)
                n, _, stats, centers = cv2.connectedComponentsWithStats(
                    mask, connectivity=8
                )
                if n < 2:
                    raise ValueError("No dark patch")
                k = int(np.argmax(stats[1:, cv2.CC_STAT_AREA])) + 1
                x, y = centers[k] + [280, 210]
                yy.append(float(path[i]["y_px"]) + offset_y(path[i], x, y))
                writer.writerow([cutoff, i, stats[k, cv2.CC_STAT_AREA], x, y, yy[-1]])
            results[str(cutoff)] = yy[-1] - yy[0]
    results["center"] = float(path[995]["y_px"]) - float(path[975]["y_px"])
    return results


def run(source, out, frames):
    out.mkdir(exist_ok=True, parents=True)
    paths = defaultdict(dict)
    for row in read(source / "paths.csv"):
        paths[row["method"]][int(row["frame"])] = row
    path = paths["pitch3.6"]
    x, y = float(path[1030]["x_px"]), float(path[1030]["y_px"])
    delta = math.atan2(y, -x)

    def rotated_y(i):
        return float(path[i]["x_px"]) * math.sin(delta) + float(
            path[i]["y_px"]
        ) * math.cos(delta)

    # Flat, fixed height difference. Angles of depression are positive here.
    duration = 1030 * 1001 / 30000
    closure = 1 - math.tan(math.radians(2)) / math.tan(math.radians(2 + y * SCALE))
    az = [int(r["azimuth_deg"]) for r in read(source / "display.csv")]
    values = {
        "azimuth_min_cos": min(math.cos(math.radians(a)) for a in az),
        "azimuth_range_deg": [min(az), max(az)],
        "five_frame_shifts": shifts(source, out, paths),
        "drops_975_to_995_px": centroids(frames, out, path),
        "clockwise_deg": math.degrees(delta),
        "rotated_end_px": rotated_y(1030),
        "rotated_435_px": rotated_y(435),
        "rotated_435_deg": SCALE * rotated_y(435),
        "illustration": {
            "elapsed_s_nominal": duration,
            "closure_fraction": closure,
            "30_nm_knots": 30 * closure * 3600 / duration,
            "10_nm_knots": 10 * closure * 3600 / duration,
            "50_km_end_km": 50 * (1 - closure),
            "50_km_m_per_s": 50000 * closure / duration,
        },
    }
    text = json.dumps(values, indent=2, allow_nan=False)
    (out / "geometry.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    run(ROOT / "results", ROOT / "out", decode())
