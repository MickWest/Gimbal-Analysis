"""Apply the opening crossing test to BOTH panes of the released thermal flyout."""

import csv
from pathlib import Path
import numpy as np
import cv2 as cv
from imageio_ffmpeg import read_frames

here = Path(__file__).resolve().parent


def subpixel(m, a, b):
    def offset(l, c, r):
        return 0.5 * (l - r) / (l - 2 * c + r) if l - 2 * c + r < -1e-6 else 0.0

    return np.array([a + offset(*m[b, a - 1 : a + 2]), b + offset(*m[b - 1 : b + 2, a])])


def trace(data, start, level, span, r):
    images, angles = data
    first = np.array([150 - span // 2, level])
    x, y = first
    ref = images[start, y - r : y + r + 1, x - r : x + r + 1]
    if np.std(ref) < 1.5:
        return None
    rows = []
    pad = 15
    for i in range(start, len(images)):
        # Always match the original patch. Predict only the search center.
        hint = first if not rows else np.rint(np.array(rows[-1][1:3]) + [155, -1]).astype(int)
        u, v = hint - r - pad
        side = 2 * (r + pad) + 1
        if min(u, v) < 0 or u + side > 300 or v + side > 222:
            return None
        search = images[i, v : v + side, u : u + side]
        match = cv.matchTemplate(search, ref, cv.TM_CCOEFF_NORMED)
        _, q, _, (a, b) = cv.minMaxLoc(match)
        if min(a, b, 2 * pad - a, 2 * pad - b) < 1 or q < 0.55:
            return None
        p = hint - pad + subpixel(match, a, b) - [150, 0]
        if len(rows) and np.linalg.norm(p - rows[-1][1:3]) > 20:
            return None
        c, s = np.cos(angles[i]), np.sin(angles[i])
        raw = np.array([[c, -s], [s, c]]) @ p
        rows.append([i, *p, *raw, q])
        if p[0] >= span / 2:
            return np.array(rows)
    return None


def score(points):
    # Coordinate along the line joining endpoints, and perpendicular to it.
    p = points - points[0]
    dx, dy = p[-1]
    length2 = dx * dx + dy * dy
    t = p @ np.array([dx, dy]) / length2
    bow = p @ np.array([dy, -dx]) / length2 * 100  # upward positive
    # Fit an endpoint-constrained parabola for its midpoint displacement.
    z = 4 * t * (1 - t)
    return [
        np.sqrt(length2),
        np.degrees(np.arctan2(dy, dx)),
        bow @ z / (z @ z),
        np.median(bow[abs(t - 0.5) < 0.10]),
    ]


def run():
    records = np.genfromtxt(
        here / "../../../Studies/Katana/results/display.csv", delimiter=",", names=True
    )
    angles = -np.deg2rad(records["bank_deg"][:241])
    reader = read_frames(str(here / "WorldThermal.mp4"), pix_fmt="yuv420p", bits_per_pixel=12)
    meta = next(reader)
    assert meta["size"] == (1560, 1080)
    crops = [[], []]
    for a, raw in zip(angles, reader):
        im = np.frombuffer(raw, np.uint8, 1560 * 1080).reshape(1080, 1560)
        c, s = np.cos(a), np.sin(a)
        basis = np.array([[c, -s], [s, c]]) * 452 / 360
        # Map the same registered WMV coordinates into each 452-pixel pane.
        origin = (np.array([317.27 - 104, 182.12 - 28]) + 0.5) * 452 / 428 - 0.5 - basis[:, 0] * 150
        for k, top in enumerate((70, 563)):
            crops[k].append(
                cv.warpAffine(
                    im[top : top + 452, 1024:1476],
                    np.c_[basis, origin],
                    (300, 222),
                    flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP,
                )
            )
    reader.close()
    crops = np.asarray(crops)
    rows = []
    for start in range(0, 181, 10):
        for y in (98, 110, 122, 134):
            row = [start, -int(records["azimuth_deg"][start]), y]
            for images in crops:
                q = trace((images, angles), start, y, 144, 15)
                row.extend([np.nan] * 3 if q is None else [q[-1, 0], *score(q[:, 3:5])[1:3]])
            rows.append(row)
    with (here / "pane-arcs.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "start,az_left,y,navy_end,navy_angle,navy_bow,model_end,model_angle,model_bow".split(
                ","
            )
        )
        w.writerows(rows)
    a = np.array(rows)
    both = a[np.isfinite(a).all(axis=1)]
    print(
        "Start counts, Navy, model, common",
        np.isfinite(a[:, 3]).sum(),
        np.isfinite(a[:, 6]).sum(),
        len(both),
    )
    for angle in range(54, 45, -1):
        z = both[both[:, 1] == angle]
        if len(z):
            print(angle, len(z), np.median(z[:, [4, 7, 5, 8]], axis=0).round(3))


if __name__ == "__main__":
    run()
