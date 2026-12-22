"""Render the Katana comparison using public measurements and the source WMV.

Run python scripts/three_methods.py to write out/three-methods.{mp4,png}.
Each movie step is a measured frame. No interpolation in time. Bilinear
resampling and contrast changes affect display only. The two aircraft models
use 3.6° / cos(bank) pitch, with −2° elevation for the projected roll. The
third treats the measured single-frame cloud direction as horizontal.
"""

import argparse
import subprocess
from functools import lru_cache

import cv2
import numpy as np
from analyze import read_pairs
from cloud_pixels import FONTS
from clouds import polarity
from extract import ROOT, decode
from orientation import SCALE, fit, texture
from PIL import Image, ImageDraw, ImageFont
from registration import CENTER

MODELS = [
    ("additive", "Bank + pitch", "Zaine M.  ·  Additive rule", (255, 184, 91)),
    ("projected", "Projected up", "Logicbear  ·  Human Horizon", (83, 226, 201)),
    ("streak", "Cloud streaks", "Measured in each frame", (202, 169, 255)),
]
BG, INK, MUTED = (12, 22, 34), (246, 249, 252), (185, 205, 222)
WIDTH, HEIGHT = 1920, 1080
PANEL, LIVE, STRIP = 600, 455, 154
START = (562, 45)
SHRINK = 1 / 8
HOLD = 36


def registrations(source, frames):
    data = np.genfromtxt(source / "streaks.csv", names=True, delimiter=",")
    np.testing.assert_array_equal(data["frame"], np.arange(0, 1031, 5))
    angles = np.degrees([texture(f)[0] for f in frames])
    np.testing.assert_allclose(angles, data["streak"], atol=1e-5, rtol=0)
    edges = read_pairs(source / "matches.csv")
    paths = []
    for key, *_ in MODELS:
        # A positive clockwise slope needs an equal counterclockwise correction.
        _, poses = fit(edges, -np.deg2rad(data[key]))
        np.testing.assert_array_equal(poses[:, 0], data["frame"])
        np.testing.assert_allclose(poses[:, 2] * SCALE, data[key + "_drop"], atol=1e-8)
        paths.append(poses[:, 1:3] * SHRINK + START)
    gap = data["additive_drop"] - data["projected_drop"]
    if round(100 * gap[99] / gap[-1]) != 89:
        raise ValueError("Check the caption for frame 495")
    return data, paths


def transform(turn, scale, target):
    matrix = cv2.getRotationMatrix2D(tuple(CENTER), turn, scale)
    matrix[:, 2] += target - CENTER
    return matrix


def view(raw, turn, streak, color):
    # Equal display gain and crop for all views, retaining the WMV polarity.
    matrix = transform(turn, 1.68, (PANEL / 2, 172))
    gray = cv2.warpAffine(raw, matrix, (PANEL, LIVE))
    rgb = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
    # Central guide shows an orientation, not the location of a specific band.
    y = 340
    for x in range(12, PANEL - 12, 24):
        for ink, width in [(BG, 5), (INK, 2)]:
            cv2.line(rgb, (x, y), (x + 12, y), ink, width, cv2.LINE_AA)
    a = np.deg2rad(streak - turn)
    vector = 135 * np.array([np.cos(a), np.sin(a)])
    ends = np.array([PANEL / 2, y]) + [-vector, vector]
    p, q = np.rint(16 * ends).astype(np.int32)
    for ink, width in [(BG, 7), (color, 4)]:
        cv2.line(rgb, p, q, ink, width, cv2.LINE_AA, 4)
    return Image.fromarray(rgb)


def cloud_layer(raw):
    # Same support, sky reference and polarity normalization as figures.mosaic.
    y, x = np.mgrid[265:408, 112:467]
    edge = np.minimum(
        np.minimum(x - 111, 467 - x) / 20, np.minimum(y - 264, 408 - y) / 15
    )
    weight = np.minimum(edge, 1).astype(np.float32)
    weight[(x > 280) & (x < 356) & (y < 281)] = 0
    weight *= 1 - cv2.dilate(np.uint8(raw > 165), np.ones((7, 7), np.uint8))[y, x]
    sky, sign = np.median(raw[85:140, 190:285]), polarity(raw)
    span = max(15, sign * (raw[290:390, 135:455].mean() - sky))
    gray = sign * (raw[y, x] - sky) * (127.5 / span)
    # Antialias before the 8:1 reduction. Blur weights together with intensities.
    layer = np.float32(np.dstack((gray * weight, weight)))
    return cv2.GaussianBlur(layer, (0, 0), 2.4, borderType=cv2.BORDER_CONSTANT)


def panorama(buffer, layer, turn, path, color):
    matrix = transform(turn, SHRINK, path[-1])
    matrix[:, 2] += matrix[:, :2] @ (112, 265)
    corners = np.array([[0, 0], [354, 0], [0, 142], [354, 142]])
    box = corners @ matrix[:, :2].T + matrix[:, 2]
    if np.any(box < 0) or np.any(box >= [PANEL, STRIP]):
        raise ValueError("Cloud strip clipped")
    buffer += cv2.warpAffine(layer, matrix, (PANEL, STRIP))
    light, weight = buffer.transpose(2, 0, 1)
    intensity = np.clip(light / np.maximum(weight, 1e-5), 0, 255)
    alpha = np.clip(2.6 * weight, 0, 1)[:, :, None]
    ground = np.float32([21, 35, 50])
    image = np.uint8(ground + alpha * (intensity[:, :, None] - ground))
    for x in range(12, START[0], 21):
        cv2.line(image, (x, START[1]), (x + 10, START[1]), MUTED, 1, cv2.LINE_AA)
    points = np.rint(16 * path).astype(np.int32)
    for ink, width in [(BG, 6), (color, 3)]:
        cv2.polylines(image, [points], False, ink, width, cv2.LINE_AA, 4)
    cv2.circle(image, START, 5, INK, -1, cv2.LINE_AA)
    for radius, ink in [(11, BG), (8, color), (3, BG)]:
        cv2.circle(image, points[-1], radius * 16, ink, -1, cv2.LINE_AA, 4)
    return Image.fromarray(image)


@lru_cache(None)
def font(size, bold):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONTS / name), size)


def caption(frame):
    if frame < 220:
        return "Solid lines show the cloud band angle. Dashes mark horizontal."
    if frame < 495:
        return (
            "The extra rotation on the left tips part of the sideways sweep downward."
        )
    if frame < 690:
        return "At 16.5 seconds the two aircraft models already show 89% of their final gap."
    if frame < 845:
        return "As the view turns forward, the two aircraft corrections converge."
    if frame < 1030:
        return "The views look similar now. Most of the difference arose early."
    return "Cloud bands can slope. The true camera tilt remains uncertain."


def render(i, raw, row, paths, buffers):
    sheet = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(sheet)

    def text(x, y, label, size, fill=INK, align="l", bold=True):
        face = font(size, bold)
        draw.text((x, y), label, fill, face, anchor=align + "m")

    f = int(row["frame"])
    text(36, 43, "GIMBAL   /   Three ways to level the Katana", 34)
    text(1270, 43, f"Frame {f:04d}", 27, MUTED, "r")
    text(1540, 43, f"{row['seconds']:05.2f} s", 28, INK, "r")
    text(1884, 43, "Final view" if f == 1030 else "2× speed", 27, MUTED, "r")
    draw.line((36, 82, 1884, 82), fill=(64, 82, 101))
    layer = cloud_layer(raw)
    active = np.zeros_like(raw)
    active[28:456, 104:532] = cv2.convertScaleAbs(raw[28:456, 104:532], alpha=1.95)
    for j, (key, title, subtitle, color) in enumerate(MODELS):
        left = 36 + 624 * j
        right = left + PANEL
        turn = row[key]
        text(left, 123, title, 37, color)
        text(right, 124, f"{turn:.1f}° CCW", 28, INK, "r")
        text(left, 164, subtitle, 26, MUTED, bold=False)
        sheet.paste(view(active, turn, row["streak"], color), (left, 197))
        drop = row[key + "_drop"]
        text(left, 697, "Apparent rise" if drop < -0.0005 else "Apparent drop", 29)
        text(right, 695, f"{abs(drop):.3f}°", 45, color, "r")
        strip = panorama(buffers[j], layer, turn, paths[j][: i + 1], color)
        sheet.paste(strip, (left, 740))
        text(left + START[0], 759, "Start", 20, MUTED, "m")
    text(960, 942, caption(f), 33, INK, "m")
    path_note = "Dots trace the frame center against the clouds from right to left."
    scale_note = "Equal panorama scale on both axes    ·    Assumed field of view 0.35°"
    text(960, 999, path_note, 27, MUTED, "m", False)
    text(960, 1040, scale_note, 25, MUTED, "m", False)
    return sheet


def run(out=ROOT / "out", fresh=False):
    out.mkdir(exist_ok=True)
    cv2.setNumThreads(2)
    frames = decode()[::5]
    data, paths = registrations(out if fresh else ROOT / "results", frames)
    buffers = np.zeros((3, STRIP, PANEL, 2), dtype=np.float32)
    # Sampling every fifth source frame at 2x gives exactly 12000/1001 fps.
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
        f"{WIDTH}x{HEIGHT}",
        "-framerate",
        "12000/1001",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-crf",
        "24",
        "-maxrate",
        "3800k",
        "-bufsize",
        "7600k",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out / "three-methods.mp4"),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
        for i, (frame, row) in enumerate(zip(frames, data)):
            image = render(i, frame, row, paths, buffers)
            proc.stdin.write(image.tobytes())
        image.save(out / "three-methods.png")
        final = image.tobytes()
        for _ in range(HOLD):
            proc.stdin.write(final)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Video encoding failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", action="store_true", help="Read tables from out/")
    run(fresh=parser.parse_args().fresh)
