"""Show Gimbal's moving features and four image axes. See docs/CloudStreaks.md.

The numerical fit uses all retained tracks at each frame. For legibility only,
carry a sparse set of points through consecutive images and remeasure each
arrow over the same time window as the full fit. No smoothing of angles.
"""

import argparse
import csv
import subprocess
from functools import lru_cache
from math import atan2, cos, degrees, hypot, radians, sin

import cv2
import numpy as np
from cloud_pixels import FONTS
from extract import ROOT, decode
from local_motion import follow, heading
from PIL import Image, ImageDraw, ImageFont
from track_check import ORIGIN, prepare

OUT = ROOT / "out"
W, H = 1920, 1080
# Undistorted crop of the native 640 by 480 frame. Pixel centers map to centers.
X, Y, SCALE = 110, 190, 3.5
LEFT, TOP, W0, H0 = 40, 114, 1260, 735
BG, PANEL, RULE = (10, 19, 31), (17, 32, 48), (51, 72, 94)
WHITE, LIGHT = (245, 248, 253), (181, 202, 221)
FLOW, STRIPE = (85, 250, 232), (255, 224, 93)
ADD, PROJ, APPROX = (255, 132, 87), (185, 157, 255), (251, 162, 218)
SHADOW = (8, 13, 23)


def load(source):
    m, tracks = (
        np.genfromtxt(source / name, delimiter=",", names=True)
        for name in ("local_motion.csv", "local_tracks.csv")
    )
    np.testing.assert_array_equal(m["frame"], np.arange(1031))
    groups = np.split(tracks, np.flatnonzero(np.diff(tracks["frame"])) + 1)
    for f, (row, g) in enumerate(zip(m, groups, strict=True)):
        if row["n"] != g["kept"].sum() or not (g["frame"] == f).all():
            raise ValueError(f"Check frame {f}")
        np.testing.assert_allclose(
            row["cloud_deg"],
            degrees(atan2(row["cloud_vy"], row["cloud_vx"])),
            atol=1e-4,
        )
    return m, groups


def points(g, suffix=""):
    return np.column_stack([g["x" + suffix], g["y" + suffix]])


def trajectories(images, groups):
    """Chain direct five-frame links to avoid drift from many one-frame steps."""
    paths = []
    active = []
    for f, g in enumerate(groups):
        # A new segment starts with a retained measured point and its
        # original measured future endpoint. Subsequent links must pass
        # a forward/backward check and the same median gate as the tracks.
        if f > 0:
            extend = [j for j in active if paths[j][2] == f]
            active = [j for j in active if paths[j][2] > f]
            if extend and f < len(images) - 1:
                p = np.float32([paths[j][1][-1][1] - ORIGIN for j in extend])
                k = min(f + 5, len(images) - 1)
                q, good, _ = follow(images[f], images[k], p)
                median = np.median(points(g, "_end") - points(g), axis=0)
                good &= np.linalg.norm(q - p - median, axis=1) <= 4
                for idx in np.flatnonzero(good):
                    j = extend[idx]
                    paths[j][1].append((k, q[idx] + ORIGIN))
                    paths[j][2] = k
                    active.append(j)
        if f + 5 >= len(images) or f % 2:
            continue
        # Seed a sample every two frames. Overlap is thinned at display time.
        k = g[g["kept"] == 1]
        for a, p, b in zip(
            points(k, "_start"), points(k), points(k, "_end"), strict=True
        ):
            j = len(paths)
            samples = [] if f == 0 else [(max(0, f - 5), a)]
            paths.append([max(0, f - 5), samples + [(f, p), (f + 5, b)], f + 5])
            active.append(j)
    return paths


def arrows(frames, m, groups):
    # Use chained positions to place the point that we will remeasure.
    # Both endpoints of its displayed arrow are matched directly from
    # the current image. No interpolated displacements enter the angles.
    images = [prepare(im) for im in frames]
    medians = []
    for g in groups:
        medians.append(
            [
                np.median(points(g, suffix) - points(g), axis=0)
                for suffix in ("_start", "_end")
            ]
        )
    rows = [[] for _ in frames]
    for j, (lo, samples, hi) in enumerate(trajectories(images, groups)):
        fp, xy = zip(*samples)
        times = np.arange(lo, hi + 1)
        path = np.column_stack([np.interp(times, fp, z) for z in np.array(xy).T])
        for f in range(lo, hi + 1):
            i, k = int(m[f]["start"]), int(m[f]["end"])
            if i < lo or k > hi:
                continue
            rows[f].append((j, path[f - lo]))
    # Confirm each display point in both endpoint images. Overlapping
    # seed batches give many choices, so we can prefer continuous runs.
    for f, items in enumerate(rows):
        p = np.float32([v[1] - ORIGIN for v in items])
        a, ok, _ = follow(images[f], images[int(m[f]["start"])], p)
        b, good, _ = follow(images[f], images[int(m[f]["end"])], p)
        good &= ok
        good &= np.linalg.norm(b - a, axis=1) >= 1
        good &= np.linalg.norm(a - p - medians[f][0], axis=1) <= 4
        good &= np.linalg.norm(b - p - medians[f][1], axis=1) <= 4
        rows[f] = [
            (items[k][0], p[k] + ORIGIN, a[k] + ORIGIN, b[k] + ORIGIN)
            for k in np.flatnonzero(good)
        ]
    life = [{} for _ in rows]
    for i in reversed(range(len(rows))):
        for j, *_ in rows[i]:
            life[i][j] = 1 + (life[i + 1].get(j, 0) if i < len(rows) - 1 else 0)
    data = []
    with (OUT / "feature-arrows.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "frame",
                "id",
                "start",
                "end",
                "x",
                "y",
                "x_start",
                "y_start",
                "x_end",
                "y_end",
                "direction_deg",
                "opacity",
            ]
        )
        last = set()
        selected = []
        for i, items in enumerate(rows):
            take = []

            def rank(item, previous=last, remaining=life[i]):
                j = item[0]
                return j in previous, remaining[j]

            for item in sorted(items, key=rank, reverse=True):
                j, p, a, b = item
                if len(take) >= 18:
                    break
                if all(np.linalg.norm(p - t[1]) >= 24 for t in take):
                    take.append(item)
            # Where few long tracks span both endpoints, use actual current
            # matches as a fallback. A negative id denotes one such point.
            if len(take) < 6:
                g = groups[i]
                k = g[g["kept"] == 1]
                for idx, (p, a, b) in enumerate(
                    zip(points(k), points(k, "_start"), points(k, "_end"), strict=True)
                ):
                    if len(take) >= 6:
                        break
                    if np.linalg.norm(b - a) >= 1 and all(
                        np.linalg.norm(p - t[1]) >= 24 for t in take
                    ):
                        take.append((-1 - i * 200 - idx, p, a, b))
            last = {v[0] for v in take}
            selected.append(take)
        ids = [{v[0] for v in batch} for batch in selected]
        for i, items in enumerate(selected):
            visible = []
            for j, p, a, b in items:
                before = i == 0 or j in ids[i - 1]
                after = i == len(m) - 1 or j in ids[i + 1]
                alpha = 1.0 if before and after else 0.68 if before or after else 0.38
                direction = float(heading(b - a))
                writer.writerow(
                    [
                        i,
                        j,
                        int(m[i]["start"]),
                        int(m[i]["end"]),
                        *(f"{x:.6f}" for x in (*p, *a, *b, direction, alpha)),
                    ]
                )
                visible.append((p, direction, alpha))
            data.append(visible)
    return data


@lru_cache(None)
def face(size, bold):
    return ImageFont.truetype(
        str(FONTS / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size
    )


def text(d, x, y, s, size, color=WHITE, anchor="lm", bold=False, limit=None):
    font = face(size, bold)
    if limit and font.getlength(s) > limit:
        raise ValueError(f"Text too wide: {s} ({font.getlength(s):.1f} > {limit})")
    d.text((x, y), s, fill=color, font=font, anchor=anchor)


def coords(p):
    return tuple(np.rint(16 * np.asarray(p)).astype(np.int32))


def stroke(rgb, p, q, color, width):
    cv2.line(rgb, coords(p), coords(q), color, width, cv2.LINE_AA, 4)


def disk(rgb, p, r, color):
    cv2.circle(rgb, coords(p), round(r * 16), color, -1, cv2.LINE_AA, 4)


def unit(angle):
    return np.array([cos(radians(angle)), sin(radians(angle))])


def vector(rgb, point, direction, length, opacity=1):
    v = unit(direction)
    side = np.array([-v[1], v[0]])
    end = point + length * v
    base = end - 14 * v
    head = np.rint(16 * np.array([end, base + side * 7, base - side * 7])).astype(
        np.int32
    )
    if opacity < 1:
        x, y = np.floor(np.minimum(point, end) - 12).astype(int)
        roi = rgb[y : y + int(length) + 26, x : x + int(length) + 26]
        old = roi.copy()
    stroke(rgb, point, base, SHADOW, 8)
    cv2.polylines(rgb, [head], True, SHADOW, 5, cv2.LINE_AA, 4)
    cv2.fillConvexPoly(rgb, head, FLOW, cv2.LINE_AA, 4)
    stroke(rgb, point, base, FLOW, 4)
    disk(rgb, point, 6, SHADOW)
    disk(rgb, point, 3.5, FLOW)
    if opacity < 1:
        cv2.addWeighted(roi, opacity, old, 1 - opacity, 0, dst=roi)


def guide(rgb, p, angle, extent, kind):
    v = unit(angle)
    # Different dash phases keep the symbols distinct even at equal angles.
    if kind == "additive":
        stroke(rgb, p - extent * v, p + extent * v, SHADOW, 9)
        stroke(rgb, p - extent * v, p + extent * v, ADD, 5)
    elif kind == "projected":
        for i in range(-extent, extent, 80):
            a, b = p + i * v, p + min(i + 29, extent) * v
            stroke(rgb, a, b, SHADOW, 10)
            stroke(rgb, a, b, PROJ, 6)
    elif kind == "sin_cos":
        for i in range(-extent + 50, extent, 80):
            x = p + i * v
            poly = x + np.array([[0, -6], [6, 0], [0, 6], [-6, 0]])
            pts = np.rint(poly * 16).astype(np.int32)
            cv2.polylines(rgb, [pts], True, SHADOW, 4, cv2.LINE_AA, 4)
            cv2.fillConvexPoly(rgb, pts, APPROX, cv2.LINE_AA, 4)
    else:
        for i in range(-extent + 10, extent, 20):
            if (i + extent) % 80 == 50:
                continue
            x = p + i * v
            disk(rgb, x, 6, SHADOW)
            disk(rgb, x, 4, STRIPE)


def zoom(frame, row, display):
    # Linear contrast for all source frames, maintaining the original polarity.
    crop = frame[Y : Y + 210, X : X + 360]
    im = cv2.resize(
        cv2.convertScaleAbs(crop, alpha=2.5), (W0, H0), interpolation=cv2.INTER_LINEAR
    )
    rgb = cv2.cvtColor(im, cv2.COLOR_GRAY2RGB)
    p = (np.array([296, 287]) - np.array([X, Y]) + 0.5) * SCALE - 0.5
    for name in ("additive", "projected", "sin_cos", "streak"):
        guide(rgb, p, row[name + "_deg"], 440, name)
    disk(rgb, p, 9, SHADOW)
    disk(rgb, p, 5, WHITE)
    for xy, direction, alpha in display:
        q = (xy - np.array([X, Y]) + 0.5) * SCALE - 0.5
        vector(rgb, q, direction, 48, alpha)
    return Image.fromarray(rgb)


def sidebar(row):
    rgb = np.full((H0, 554, 3), PANEL, np.uint8)
    for y in (245, 510):
        cv2.line(rgb, (26, y), (528, y), RULE, 1)
    for name, y in [
        ("additive", 99),
        ("projected", 156),
        ("sin_cos", 213),
        ("streak", 405),
    ]:
        p = np.array([71, y])
        v = unit(row[name + "_deg"])
        if name == "additive":
            stroke(rgb, p - 39 * v, p + 39 * v, ADD, 5)
        elif name == "projected":
            for offset in (-39, 10):
                stroke(rgb, p + offset * v, p + (offset + 29) * v, PROJ, 6)
        elif name == "sin_cos":
            for offset in (-34, 0, 34):
                guide(rgb, p + (offset - 10) * v, row[name + "_deg"], 40, name)
        else:
            for offset in (-36, -18, 0, 18, 36):
                disk(rgb, p + offset * v, 4, STRIPE)
    vector(rgb, np.array([71, 341]) - 29 * unit(row["cloud_deg"]), row["cloud_deg"], 58)
    area = Image.fromarray(rgb)
    d = ImageDraw.Draw(area)

    def label(y, title):
        text(d, 28, y, title, 23, LIGHT, bold=True)

    def value(y, label, angle, color):
        text(d, 138, y, label, 28, color, bold=True, limit=280)
        text(d, 527, y, f"{angle:.1f}°", 32, color, "rm", True)

    label(41, "PREDICTED HORIZONS")
    value(99, "Bank + pitch", row["additive_deg"], ADD)
    value(156, "Projected up", row["projected_deg"], PROJ)
    value(213, "Sin Cos", row["sin_cos_deg"], APPROX)
    label(288, "MEASURED IN THE IMAGE")
    value(341, "Cloud motion", row["cloud_deg"], FLOW)
    value(405, "Cloud streaks", row["streak_deg"], STRIPE)
    text(d, 28, 464, "Angles clockwise from image right", 25, LIGHT)
    a, b = int(row["start"]), int(row["end"])
    label(555, f"MOTION FIT    /    FRAMES {a}–{b}")
    for y, name, v in [
        (605, "Patches in full fit", f"{int(row['n'])}"),
        (
            652,
            "Fitted speed",
            f"{hypot(row['cloud_vx'], row['cloud_vy']):.2f} px/frame",
        ),
        (699, "Fitted turn", f"{row['turn_deg']:+.2f}°"),
    ]:
        if v == "-0.00°":
            v = "0.00°"
        text(d, 28, y, name, 25, LIGHT)
        text(d, 527, y, v.replace("-", "−"), 27, WHITE, "rm", True)
    return area


def caption(i):
    if i < 51:
        return "Watch the turquoise arrows follow the cloud patches."
    if i < 215:
        return (
            "Early on, the orange horizon slopes more steeply than the moving clouds."
        )
    if i < 370:
        return (
            "The yellow dots follow the angle of the bands in each individual picture."
        )
    if i < 490:
        return (
            "The display reverses contrast. The cloud patches keep moving to the right."
        )
    if i < 650:
        return "Projected up and Sin Cos stay so close that their marks nearly overlap."
    if i < 805:
        return "As the view swings forward, the predicted horizons draw together."
    if i < 900:
        return (
            "The fitted turn can reflect differences in cloud speed across the picture."
        )
    if i < 958:
        return "Compare the directions of the arrows on the left and right."
    if i < 995:
        return "The motion changes speed and direction. The bands barely turn."
    if i < 1007:
        return "The average points left for windows centered on frames 998–1005."
    return "The cloud motion and streaks give similar angles early on. True level is still uncertain."


def hold(i):
    return {50: 82, 920: 58, 1000: 75, 1030: 68}.get(i, 0)


def speed(i):
    return 5 if 963 <= i <= 1016 else 2 if i < 100 or 904 <= i <= 940 else 1


def sheet(i, frame, row, display, frozen=False):
    result = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(result)
    text(d, 40, 57, "GIMBAL", 40, WHITE, bold=True)
    text(d, 247, 57, "/", 36, LIGHT)
    text(d, 296, 57, "Tracking the clouds", 39, WHITE, bold=True)
    text(d, 1310, 58, f"Frame {i:04d}", 29, WHITE, "rm", True)
    text(d, 1525, 58, f"{i * 1001 / 30000:05.2f} s", 29, LIGHT, "rm", True)
    rate = (
        "Frame held"
        if frozen
        else {1: "Real time", 2: "½ speed", 5: "⅕ speed"}[speed(i)]
    )
    text(d, 1879, 58, rate, 29, FLOW, "rm", True)
    result.paste(zoom(frame, row, display), (LEFT, TOP))
    result.paste(sidebar(row), (1326, TOP))
    message = caption(i)
    if frozen and i == 50:
        message = "The motion is at 18.2°, the streaks at 17.0°, and bank plus pitch at 28.9°."
    if frozen and i == 920:
        message = "The arrows on the left slope more steeply. The fit turns 1.8° counterclockwise."
    if frozen and i == 1000:
        message = (
            "All 69 patches in the full fit move left overall from frame 995 to 1005."
        )
    text(d, 40, 906, message, 34, WHITE, bold=True, limit=1840)
    note = "Arrows show local directions. The sidebar uses a separate fit to all retained patches."
    if i < 215:
        note = "Equal-length arrows show average direction over the frames listed. The lines compare angles only."
    elif 490 <= i < 805:
        note = "The guide lines share a reference point. Their height in the picture is arbitrary."
    elif 963 <= i <= 1016:
        note = "The 10-frame average can point a different way from the next step."
    text(d, 40, 974, note, 29, LIGHT, limit=1840)
    d.line((40, 1030, 1880, 1030), fill=RULE, width=4)
    x = 40 + round(i / 1030 * 1840)
    d.line((40, 1030, x, 1030), fill=FLOW, width=4)
    d.ellipse((x - 7, 1023, x + 7, 1037), fill=FLOW)
    return result


def validate(m, groups, display):
    """Check directions, the time windows and the numerical captions."""
    at_1000 = groups[1000]
    k = at_1000[at_1000["kept"] == 1]
    if len(k) != 69 or not (k["x_end"] < k["x_start"]).all():
        raise ValueError("Check the leftward movement caption")
    np.testing.assert_array_equal(
        np.flatnonzero(m["cloud_vx"] < 0), np.arange(998, 1006)
    )
    np.testing.assert_array_equal(
        np.round(
            [
                m["cloud_deg"][50],
                m["streak_deg"][50],
                m["additive_deg"][50],
                m["turn_deg"][920],
            ],
            1,
        ),
        [18.2, 17, 28.9, -1.8],
    )
    if not all(1 <= len(batch) <= 18 for batch in display):
        raise ValueError("Check arrow coverage")
    # The display coordinates are approximate positions sampled along
    # five-frame links. Angles come from fresh measurements at those points.
    data = np.genfromtxt(OUT / "feature-arrows.csv", delimiter=",", names=True)
    i = data["frame"].astype(int)
    np.testing.assert_array_equal(data["start"], m["start"][i])
    np.testing.assert_array_equal(data["end"], m["end"][i])
    a = points(data, "_start")
    b = points(data, "_end")
    np.testing.assert_allclose(
        heading(b - a), data["direction_deg"], atol=0.0001, rtol=0
    )
    if not (data["x_end"][i == 1000] < data["x_start"][i == 1000]).all():
        raise ValueError("Inspect the reversal arrows")
    print(f"Checked {len(data)} arrows on {len(m)} frames")


def encode(frames, m, display):
    output = OUT / "cloud-tracking.mp4"
    command = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{W}x{H}",
        "-framerate",
        "30000/1001",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "fast",
        "-crf",
        "20",
        "-maxrate",
        "5200k",
        "-bufsize",
        "9000k",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(output),
    ]
    n = 0
    with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
        for i, (frame, row, visible) in enumerate(zip(frames, m, display, strict=True)):
            for frozen, repeats in ((False, speed(i)), (True, hold(i))):
                if repeats == 0:
                    continue
                im = sheet(i, frame, row, visible, frozen)
                if frozen:
                    print(f"Holding frame {i} at {n * 1001 / 30000:.2f} s", flush=True)
                    if i == 50:
                        im.save(OUT / "cloud-tracking.png")
                pixels = im.tobytes()
                for _ in range(repeats):
                    proc.stdin.write(pixels)
                n += repeats
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Video encoding failed")
    print(
        f"Wrote {n} frames, {n * 1001 / 30000:.2f} s, {output.stat().st_size / 1e6:.1f} MB"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Use measurements in out/ after local_motion.py",
    )
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    cv2.setNumThreads(1)
    m, groups = load(OUT if args.fresh else ROOT / "results")
    frames = decode()
    display = arrows(frames, m, groups)
    validate(m, groups, display)
    encode(frames, m, display)
