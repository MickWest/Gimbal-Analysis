"""Plot measured band directions on the two WMV panoramas. Run from Studies/Katana.

python3 scripts/streak_panorama.py

The top panels use original image coordinates, with the same scale on both axes.
The fits below use every fifth frame, including multiple frames at one azimuth.
"""

import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from analyze import read_pairs
from extract import ROOT, decode
from orientation import angles, axial, fit, texture
from three_methods import BG, INK, MODELS, MUTED, cloud_layer, font, transform

DATA = ROOT / "results"
W, X, Y = 4800, 4480, 60
DIVIDER = (61, 82, 102)
RULES = (("additive", "Bank plus pitch", MODELS[0][-1]),
         ("projected", "Projected aircraft up", MODELS[1][-1]))
# Center of the region used by orientation.texture, pixel centers numbered from 0.
WINDOW = np.array([285., 335.5])


def measurements(frames):
    def table(name):
        return np.genfromtxt(DATA / name, names=True, delimiter=",")

    s = table("streaks.csv")
    hud = table("display.csv")[::5]
    np.testing.assert_array_equal(s["frame"], np.arange(0, 1031, 5))
    np.testing.assert_array_equal(s["frame"], hud["frame"])
    np.testing.assert_array_equal(s["az"], hud["azimuth_deg"])
    raw = np.degrees([texture(f)[0] for f in frames])
    np.testing.assert_allclose(raw, s["streak"], atol=1e-5, rtol=0)
    edges = read_pairs(DATA / "matches.csv")
    with (DATA / "orientation_paths.csv").open() as file:
        paths = list(csv.DictReader(file))
    saved = json.loads((DATA / "texture_controls.json").read_text())["drift"]
    turns = angles(hud["bank_deg"], s["az"])
    views = []
    for (key, title, color), theta in zip(RULES, turns, strict=True):
        stats, path = fit(edges, theta)
        if stats["points"] != 8179:
            raise ValueError("Unexpected number of matches")
        ref = [[float(r[k]) for k in ("frame", "x_px", "y_px", "rotation_deg")]
               for r in paths if r["method"] == key]
        np.testing.assert_allclose(path[:, :4], ref, atol=1e-5, rtol=0)
        # Use the actual image transform for both the center and the direction.
        matrices = np.array([transform(-r[3], 1., r[1:3]) for r in path])
        centers = matrices @ np.r_[WINDOW, 1.]
        vectors = np.column_stack((np.cos(np.radians(raw)), np.sin(np.radians(raw))))
        dx, dy = np.einsum("ijk,ik->ij", matrices[:, :, :2], vectors).T
        # Show rises toward the right as positive. Image y grows downward.
        rise = axial(np.degrees(np.arctan2(-dy, dx)))
        np.testing.assert_allclose(rise, -s[key + "_residual"], atol=1e-5, rtol=0)
        line = np.polyfit(s["az"], rise, 1)
        check = saved[key]["base"]
        np.testing.assert_allclose(-line, [check["trend_deg_per_az_deg"],
                                           check["trend_intercept_deg"]], atol=1e-5)
        views.append((title, color, matrices, centers, rise, line))
    # Pair by frame. Use the mean x of its two window centers to give both
    # rules identical membership, even at the slight reversal near the end.
    x = np.mean([v[3][:, 0] for v in views], axis=0)
    sections = np.digitize(x, np.linspace(x.min(), x.max(), 10)[1:-1])
    np.testing.assert_array_equal(np.bincount(sections), [53, 29, 23, 20, 18, 17, 16, 16, 15])
    return views, sections, s["az"]


def strip(layers, matrices):
    total = np.zeros((800, W, 2), np.float32)
    for layer, matrix in zip(layers, matrices, strict=True):
        # cloud_layer starts at (112,265). Warp just the occupied rectangle.
        m = matrix.copy()
        m[:, 2] += m[:, :2] @ (112, 265) + (X, Y)
        h, w = layer.shape[:2]
        corners = np.array([[0, 0], [w, 0], [0, h], [w, h]]) @ m[:, :2].T + m[:, 2]
        x, y = np.floor(corners.min(0)).astype(int) - 2
        right, bottom = np.ceil(corners.max(0)).astype(int) + 2
        if min(x, y) < 0 or right > W or bottom > len(total):
            raise ValueError("Panorama would clip a cloud window")
        m[:, 2] -= (x, y)
        total[y:bottom, x:right] += cv2.warpAffine(layer, m, (right-x, bottom-y))
    light, weight = total.transpose(2, 0, 1)
    gray = np.clip(light / np.maximum(weight, 1e-5), 0, 255)[:, :, None]
    alpha = np.clip(weight * 2, 0, 1)[:, :, None]
    pixels = np.uint8(BG + alpha * (gray - BG))
    return Image.fromarray(pixels[:np.nonzero(weight)[0].max()+1])


def label(draw, x, y, value, size=70, color=INK, anchor="lm", bold=True):
    draw.text((x, y), value, fill=color, font=font(size, bold), anchor=anchor)


def degrees(value):
    return ("0.0°" if abs(value) < .05 else f"{value:+.1f}°").replace("-", "−")


def direction(draw, x, y, rise, color):
    # Each bar passes through its local horizontal. Length encodes no speed.
    for k in range(-5, 6):
        mid = x + k * 39
        for width, ink in ((16, BG), (9, INK)):
            draw.line((mid-12, y, mid+12, y), ink, width)
    angle = np.radians(rise)
    dx, dy = 178 * np.array([np.cos(angle), -np.sin(angle)])
    for width, ink in ((23, BG), (14, color)):
        draw.line((x-dx, y-dy, x+dx, y+dy), ink, width)
    label(draw, x, y+239, degrees(rise), 80, color, "mm")


def plot(draw, left, title, color, az, rise, line):
    # Both graphs run from start (right) to finish (left), as do the pictures.
    right = left + 1930
    def x(a):
        return right - (a + 54) * (right - left) / 61

    def y(r):
        return 3095 - 26 * r

    label(draw, left, 2590, title, 78, color)
    for tick in (-5, 0, 5, 10, 15):
        draw.line((left, y(tick), right, y(tick)), MUTED if tick == 0 else DIVIDER, 4)
        text = (f"{tick:+d}°" if tick else "0°").replace("-", "−")
        label(draw, left-42, y(tick), text, 62, MUTED, "rm", False)
    for a, text, anchor in [(7, "End  7° R", "lm"), (-10, "10° L", "mm"),
                            (-30, "30° L", "mm"), (-54, "Start  54° L", "rm")]:
        label(draw, x(a), 3410, text, 65, MUTED, anchor, False)
    for px, py in zip(x(az), y(rise), strict=True):
        draw.ellipse((px-10, py-10, px+10, py+10), fill=(*color, 138))
    ends = np.polyval(line, [-54, 7])
    for ink, width in ((BG, 20), (color, 11)):
        draw.line((right, y(ends[0]), left, y(ends[1])), ink, width)
    for px, py in zip((right, left), y(ends), strict=True):
        draw.ellipse((px-17, py-17, px+17, py+17), color, BG, width=5)


def render(dest, width):
    frames = decode()[::5]
    views, sections, az = measurements(frames)
    layers = [cloud_layer(frame) for frame in frames]
    sheet = Image.new("RGB", (W, 3520), BG)
    draw = ImageDraw.Draw(sheet, "RGBA")
    label(draw, 115, 135, "GIMBAL   /   Which way do the cloud streaks slope?", 116)
    label(draw, 120, 310, "Read right to left. Solid lines show local averages. Dashes mark horizontal. Positive angles rise to the right.",
          76, MUTED, bold=False)
    for i, (title, color, matrices, centers, rise, line) in enumerate(views):
        top = (620, 1750)[i]
        sheet.paste(strip(layers, matrices), (0, top))
        label(draw, 110, top-80, title, 101, color)
        change = abs(line[0]) * np.ptp(az)
        label(draw, W-110, top-80, f"Fitted change   {change:.1f}°", 95, color, "rm")
        local = []
        for n in range(9):
            use = sections == n
            x, y = centers[use].mean(0)
            local.append(rise[use].mean())
            direction(draw, X+x, top+Y+y, local[-1], color)
        plot(draw, (320, 2740)[i], title, color, az, rise, line)
        print(title, "from right to left:", "  ".join(map(degrees, reversed(local))))
        print(f"{title}, fit at start and end {np.polyval(line, [-54, 7])}, change {change:.4f}°")
    for y in (430, 1560, 2310):
        draw.line((110, y, W-110, y), DIVIDER, 4)
    label(draw, 115, 2430, "Streak angle by viewing direction", 88)
    label(draw, W-110, 2430, "207 frames per plot   ·   Lines show the fits", 74, MUTED, "rm", False)
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.resize((width, round(sheet.height * width / W)), Image.Resampling.LANCZOS).save(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "out/streak-panorama.png")
    parser.add_argument("--width", type=int, default=2400)
    args = parser.parse_args()
    render(args.output, args.width)
