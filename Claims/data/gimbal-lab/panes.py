"""Measure the two panes of WorldThermal.mp4. Run alongside the movie.
Python 3, numpy and opencv-python-headless. No downloads or model fitting.
"""

import csv
from pathlib import Path
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
CENTERS = np.genfromtxt(HERE.parent / "straight-centroids.csv", delimiter=",", names=True)
xy = np.column_stack((CENTERS["x"], CENTERS["y"])) - [317.5, 241.5]
assert np.array_equal(CENTERS["wmv"], np.arange(1031))
# Image coordinates of the measured center and the mark in Track + bumps.
targets = 213.5 + np.stack((xy, xy - np.median(xy, axis=0)))


def gaps(a, center, distance):
    """Two strips beside the tracking gates. Linearly span the target column."""
    sky = np.median(a[62:105, 167:260])
    contrast = a[262:362, 31:351].mean() - sky
    if abs(contrast) < 10:
        return np.full(3, np.nan)
    x, y = center
    sides = []
    for col in (round(x - distance), round(x + distance)):
        v = a[:, col - 5 : col + 6].mean(1)
        v = cv2.GaussianBlur(v.reshape(-1, 1), (1, 21), 3).ravel()
        norm = (v - sky) / contrast
        start = 160 if col < x else 205
        for_threshold = []
        for threshold in (0.7, 0.8, 0.9):
            crossing = np.flatnonzero(norm[start:330] >= threshold)
            if not len(crossing) or crossing[0] == 0:
                for_threshold.append(np.nan)
                continue
            j = start + crossing[0]
            for_threshold.append(j - 1 + (threshold - norm[j - 1]) / (norm[j] - norm[j - 1]) - y)
        sides.append(for_threshold)
    return np.mean(sides, axis=0)


def movement(a, b, x, y):
    """Ten-frame translation of a textured patch, in crop pixels."""
    templ = a[y - 17 : y + 18, x - 25 : x + 26]
    scores = cv2.matchTemplate(b[249:373, 24:375], templ, cv2.TM_CCOEFF_NORMED)
    _, r, _, (u, v) = cv2.minMaxLoc(scores)
    if r < 0.8 or 0 in (u, v) or u + 1 == scores.shape[1] or v + 1 == scores.shape[0]:
        return None

    def peak(l, r):
        return 0.5 * (l - r) / (l + r - 2 * scores[v, u] + 1e-12)

    dx = u + 49 - x + peak(scores[v, u - 1], scores[v, u + 1])
    dy = v + 266 - y + peak(scores[v - 1, u], scores[v + 1, u])
    return dx, dy, r


def measure():
    from imageio_ffmpeg import read_frames

    reader = read_frames(str(HERE / "WorldThermal.mp4"), pix_fmt="yuv420p", bits_per_pixel=12)
    meta = next(reader)
    assert meta["size"] == (1560, 1080)
    gap, shifts, prev = [], [], {}
    for i, raw in enumerate(reader):
        # Use native luma, skipping chroma and RGB conversion.
        frame = np.frombuffer(raw, np.uint8, 1560 * 1080).reshape(1080, 1560)
        if i % 5:
            continue
        img = [
            cv2.resize(
                frame[top : top + 452, 1024:1476], (428, 428), interpolation=cv2.INTER_LINEAR_EXACT
            )
            for top in (70, 563)
        ]
        for sep in (36, 48):
            gap.append(
                [i, sep, *gaps(img[0], targets[0, i], sep), *gaps(img[1], targets[1, i], sep)]
            )
        if i >= 10:
            earlier = prev.pop(i - 10)
            if not (i - 10 < 375 <= i):
                for y in (285, 320):
                    for x in (95, 150, 205, 260):
                        pair = [movement(a, b, x, y) for a, b in zip(earlier, img)]
                        if all(z is not None for z in pair):
                            shifts.append([i - 10, x, y, *pair[0], *pair[1]])
        prev[i] = img
    assert i == 1030
    return np.array(gap), np.array(shifts)


def report(gap, shifts):
    for sep in (36, 48):
        for j in range(2, 5):
            d = gap[gap[:, 1] == sep][:, [0, j, j + 3]]
            valid = d[np.isfinite(d).all(1)]
            delta = valid[:, 2] - valid[:, 1]
            print(
                "offset, threshold, pairs, medians (video, model), median difference, median absolute difference, 90th percentile absolute difference",
                sep,
                [0.7, 0.8, 0.9][j - 2],
                len(valid),
                np.median(valid[:, 1:], axis=0).round(2),
                round(float(np.median(delta)), 2),
                np.percentile(abs(delta), [50, 90]).round(2),
            )
    for r in (0.80, 0.90, 0.95):
        a = shifts[(shifts[:, 5] >= r) & (shifts[:, 8] >= r)]
        e = np.linalg.norm(a[:, 6:8] - a[:, 3:5], axis=1)
        print(
            "minimum correlation, pairs, median shifts (video and model), median and RMS difference",
            r,
            len(a),
            np.median(a[:, [3, 4, 6, 7]], axis=0).round(2),
            np.round([np.median(e), np.mean(e**2) ** 0.5], 2),
        )


if __name__ == "__main__":
    gap, shifts = measure()
    report(gap, shifts)
    for name, labels, data in [
        ("gaps", "frame,offset,navy70,navy80,navy90,model70,model80,model90", gap),
        ("shifts", "start,x,y,navy_dx,navy_dy,navy_r,model_dx,model_dy,model_r", shifts),
    ]:
        with (HERE / (name + ".csv")).open("w") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(labels.split(","))
            writer.writerows(
                [int(x) if i < 2 else round(float(x), 5) for i, x in enumerate(row)] for row in data
            )
