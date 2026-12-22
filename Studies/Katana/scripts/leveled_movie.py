"""Render the same tracked cloud patches in two leveled Gimbal views.

Both views pivot around the registration center. Apply each endpoint's
own rotation before taking displacements. Keep a separate comparison with
simply rotating the raw vector in the central picture.
"""

import argparse
import csv
import subprocess

import cv2
import numpy as np
from extract import ROOT, decode
from feature_movie import (
    ADD,
    BG,
    FLOW,
    LIGHT,
    OUT,
    PANEL,
    PROJ,
    RULE,
    SHADOW,
    STRIPE,
    WHITE,
    H,
    W,
    disk,
    hold,
    load,
    points,
    speed,
    stroke,
    text,
    unit,
    vector,
)
from local_motion import CENTER, CLOUD, axial, fit, heading
from PIL import Image, ImageDraw

PANELS = (
    ("additive", "Zaine M.   /   Bank + pitch", ADD),
    ("projected", "Logicbear   /   Projected up", PROJ),
)
WIDTH, HEIGHT = 912, 640
SCALE = 2.54
PIVOT = np.array([423.0, 85.0])
GUIDE = np.array([WIDTH / 2, 218.0])
LENGTH = 46


def transforms(angles):
    """OpenCV's positive angle turns the image counterclockwise."""
    matrices = []
    for angle in angles:
        M = cv2.getRotationMatrix2D(tuple(CENTER), float(angle), SCALE)
        M[:, 2] += PIVOT - CENTER
        np.testing.assert_allclose(M[:, :2] @ CENTER + M[:, 2], PIVOT, atol=1e-9)
        np.testing.assert_allclose(M[:, :2] @ unit(angle), [SCALE, 0.0], atol=1e-9)
        matrices.append(M)
    return np.array(matrices)


def project(matrix, p):
    return p @ matrix[:, :2].T + matrix[:, 2]


def positions(group, turns):
    return [
        project(matrix, points(group, suffix))
        for matrix, suffix in zip(turns, ("", "_start", "_end"), strict=True)
    ]


def prepare(source):
    m, groups = load(source)
    tracks = np.genfromtxt(source / "feature-arrows.csv", names=True, delimiter=",")
    drawn = np.split(tracks, np.flatnonzero(np.diff(tracks["frame"])) + 1)
    transforms_by_name = {k: transforms(m[k + "_deg"]) for k, *_ in PANELS}
    data = []
    with (OUT / "leveled-motion.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "frame",
                "start",
                "end",
                "method",
                "tracks",
                "turn_ccw_deg",
                "streak_deg",
                "motion_deg",
                "dx_px",
                "dy_px",
                "raw_vector_turned_deg",
                "displayed_arrows",
            ]
        )
        for i, (row, g, d) in enumerate(zip(m, groups, drawn, strict=True)):
            start, end = int(row["start"]), int(row["end"])
            for label in ("frame", "start", "end"):
                if not (d[label] == row[label]).all():
                    raise ValueError(f"Check display tracks at {i}")
            kept = g[g["kept"] == 1]
            panels = []
            for name, title, color in PANELS:
                theta = row[name + "_deg"]
                M, A, B = transforms_by_name[name][[i, start, end]]
                p, a, b = positions(kept, (M, A, B))
                _, prediction = fit(p, a, b, project(M, CLOUD)[None])
                delta = prediction["rigid"][0] / SCALE
                motion = heading(delta)
                streak = axial(row["streak_deg"] - theta)
                # Cross-check the analytic streak angle with image coordinates.
                np.testing.assert_allclose(
                    heading(M[:, :2] @ unit(row["streak_deg"])), streak, atol=1e-7
                )
                q, left, right = positions(d, (M, A, B))
                diff = right - left
                panels.append((M, theta, streak, motion, q, diff, d["opacity"], delta))
            # Keep identical points in the two views. Don't draw a head on
            # a displacement shorter than one native pixel in either view.
            visible = np.logical_and.reduce(
                [np.linalg.norm(v[5], axis=1) >= SCALE for v in panels]
            )
            shown = []
            for (name, *_), panel in zip(PANELS, panels, strict=True):
                M, theta, streak, motion, q, diff, opacity, delta = panel
                ori = heading(diff[visible])
                xy = q[visible]
                tips = (
                    xy
                    + LENGTH
                    * diff[visible]
                    / np.linalg.norm(diff[visible], axis=1)[:, None]
                )
                bounds = np.vstack([xy, tips])
                if (
                    not len(xy)
                    or np.any(bounds < 12)
                    or np.any(bounds > [WIDTH - 13, HEIGHT - 13])
                ):
                    raise ValueError(f"Check arrows at {i}")
                if i == 1000 and not (diff[visible, 0] < 0).all():
                    raise ValueError("Check the leftward motion")
                shown.append(
                    (
                        M,
                        theta,
                        streak,
                        motion,
                        list(zip(xy, ori, opacity[visible], strict=True)),
                    )
                )
                writer.writerow(
                    [
                        i,
                        start,
                        end,
                        name,
                        len(kept),
                        f"{theta:.7f}",
                        f"{streak:.7f}",
                        f"{motion:.7f}",
                        *(f"{v:.7f}" for v in delta),
                        f"{row['cloud_deg'] - theta:.7f}",
                        len(xy),
                    ]
                )
            data.append(shown)
    return m, data


def view(gray, record):
    M, _, streak, _, arrows = record
    frame = cv2.warpAffine(gray, M, (WIDTH, HEIGHT), flags=cv2.INTER_LINEAR)
    rgb = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
    # Angle guides have an arbitrary common origin. Neither estimates
    # the physical height of the horizon in this field of view.
    for x in range(12, WIDTH - 18, 34):
        p = np.array([x, GUIDE[1]])
        for color, weight in ((SHADOW, 6), (WHITE, 2)):
            stroke(rgb, p, p + [18, 0], color, weight)
    for x in range(-400, 401, 16):
        pt = GUIDE + unit(streak) * x
        disk(rgb, pt, 6, SHADOW)
        disk(rgb, pt, 4, STRIPE)
    for pt, direction, alpha in arrows:
        vector(rgb, pt, direction, LENGTH, alpha)
    return Image.fromarray(rgb)


def signed(angle):
    return ("0.0°" if abs(angle) < 0.05 else f"{angle:+.1f}°").replace("-", "−")


def readout(streak, motion):
    rgb = np.full((88, WIDTH, 3), PANEL, np.uint8)
    x = np.array([69, 44])
    for d in range(-39, 40, 13):
        disk(rgb, x + d * unit(streak), 4, STRIPE)
    x = np.array([525, 44])
    vector(rgb, x - 31 * unit(motion), motion, 62)
    cv2.line(rgb, (456, 17), (456, 71), RULE, 2)
    result = Image.fromarray(rgb)
    draw = ImageDraw.Draw(result)
    for offset, color, label, angle in (
        (0, STRIPE, "Streaks", streak),
        (456, FLOW, "Motion", motion),
    ):
        text(draw, offset + 131, 44, label, 30, color, bold=True)
        text(draw, offset + 428, 44, signed(angle), 37, color, "rm", True, limit=168)
    return result


def caption(i, held):
    if i == 50 and held:
        return (
            "The fitted cloud motion slopes up 10.6° on the left and 1.0° on the right."
        )
    if i == 920 and held:
        return "At frame 920, the bands slope slightly up and the motion slopes slightly down."
    if i == 1000 and held:
        return "Both views show the same brief reversal. The arrows now point down and left."
    if i < 51:
        return "White dashes mark level. Yellow dots show streak direction. Turquoise arrows show motion."
    if i < 223:
        return "The two views follow the same cloud patches. Only the leveling rotation changes."
    if i < 370:
        return "The yellow dots follow the bands in one frame. The arrows track motion across frames."
    if i < 490:
        return (
            "The display switches polarity. The arrows still follow the moving patches."
        )
    if i < 650:
        return "The arrows show individual patches. The motion angle comes from the full fit."
    if i < 805:
        return "As the view swings forward, the two leveling angles draw together."
    if i < 963:
        return (
            "Look across each panel. The patches can move at slightly different angles."
        )
    if i <= 1016:
        return "The short motion average can differ from the movement in the very next frame."
    return "Projected up fits the early cloud directions better. The true horizon remains uncertain."


def render(i, raw, row, panels, held):
    result = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(result)
    text(d, 32, 44, "GIMBAL   /   How level are the clouds?", 39, bold=True)
    text(d, 1280, 44, f"Frame {i:04d}", 28, WHITE, "rm", True)
    text(d, 1515, 44, f"{i * 1001 / 30000:05.2f} s", 28, LIGHT, "rm", True)
    rate = (
        "Frame held" if held else {1: "Real time", 2: "½ speed", 5: "⅕ speed"}[speed(i)]
    )
    text(d, 1888, 44, rate, 28, FLOW, "rm", True)
    d.line((32, 84, 1888, 84), fill=RULE, width=2)
    gray = cv2.convertScaleAbs(raw, alpha=2.5)
    for x, (_, label, color), record in zip((32, 976), PANELS, panels, strict=True):
        _, theta, streak, motion, _ = record
        text(d, x, 117, label, 33, color, bold=True, limit=652)
        text(d, x + WIDTH, 117, f"{theta:.1f}° CCW", 28, LIGHT, "rm", True)
        result.paste(view(gray, record), (x, 150))
        result.paste(readout(streak, motion), (x, 790))
    text(d, 32, 922, caption(i, held), 33, WHITE, bold=True, limit=W - 64)
    text(d, 32, 985, "0° points right. Positive angles turn clockwise.", 27, LIGHT)
    text(
        d,
        1888,
        985,
        f"Motion fit    /    Frames {int(row['start'])}–{int(row['end'])}    /    {int(row['n'])} patches",
        27,
        LIGHT,
        "rm",
    )
    d.line((32, 1037, 1888, 1037), fill=RULE, width=4)
    x = 32 + round(i * 1856 / 1030)
    d.line((32, 1037, x, 1037), fill=FLOW, width=4)
    d.ellipse((x - 7, 1030, x + 7, 1044), fill=FLOW)
    return result


def encode(frames, m, display):
    output = OUT / "leveled-clouds.mp4"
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
        "6500k",
        "-bufsize",
        "12000k",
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
                im = render(i, frame, row, visible, frozen)
                if frozen:
                    print(f"Holding frame {i} at {n * 1001 / 30000:.2f} s", flush=True)
                    if i == 50:
                        im.save(OUT / "leveled-clouds.png")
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
        help="Use measurements in out/ after local_motion.py and feature_movie.py --fresh",
    )
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    cv2.setNumThreads(1)
    m, display = prepare(OUT if args.fresh else ROOT / "results")
    if len(display) != 1031:
        raise ValueError("Expected the complete 1031-frame release")
    encode(decode(), m, display)
