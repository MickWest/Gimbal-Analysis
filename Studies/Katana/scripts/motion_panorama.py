"""Compare band orientation and tracked cloud velocity in the two Katana panoramas.

Run python3 scripts/motion_panorama.py from Studies/Katana. Uses the original
WMV, retained feature positions and the same sections as streak_panorama.py.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from extract import ROOT, decode
from feature_movie import FLOW, STRIPE, load, points
from local_motion import CENTER, CLOUD, axial, fit, heading
from streak_panorama import (
    BG, DATA, DIVIDER, INK, MUTED, RULES, W, WINDOW, X, Y, degrees, label,
    measurements, strip,
)
from three_methods import cloud_layer


def velocities(matrices, groups, saved, streak):
    """Estimate motion in leveled frames, before the panorama cancels the shifts."""
    np.testing.assert_array_equal(CLOUD, WINDOW)
    np.testing.assert_array_equal(saved["frame"], np.arange(0, 1031, 5))
    np.testing.assert_allclose(streak, -saved["streak_deg"], atol=1e-5)
    rotations = matrices[:, :, :2]
    speeds = []
    for i, (group, ref) in enumerate(zip(groups[::5], saved, strict=True)):
        tracks = group[group["kept"] == 1]
        a, b = max(i-1, 0), min(i+1, len(rotations)-1)
        np.testing.assert_array_equal(
            [ref["start"], ref["end"], ref["tracks"]], [5*a, 5*b, len(tracks)]
        )
        if np.any(tracks["start"] != 5*a) or np.any(tracks["end"] != 5*b):
            raise ValueError(f"Unexpected tracking window at frame {5*i}")
        # Rotate each endpoint about the common pivot with its own frame's
        # correction. The panorama translations would register away the motion.
        p, start, end = [(points(tracks, suffix) - CENTER) @ rotations[j].T
                         for suffix, j in (("", i), ("_start", a), ("_end", b))]
        where = rotations[i] @ (CLOUD - CENTER)
        _, prediction = fit(p, start, end, where[None])
        d = prediction["rigid"][0]
        np.testing.assert_allclose(d, [ref["dx_px"], ref["dy_px"]], atol=1e-5, rtol=0)
        speeds.append(d / (5 * (b - a)))
    return np.array(speeds)


def mark(draw, x, y, angle, ink, arrow=False, length=356):
    """Fixed length. The arrowhead retains the sign of the mean velocity."""
    a = np.radians(angle)
    unit = np.array([np.cos(a), -np.sin(a)])
    cross = np.array([-unit[1], unit[0]])
    p = np.array([x, y])
    start, tip = p - length/2 * unit, p + length/2 * unit
    for fill, width, pad in ((BG, 27, 7), (ink, 15, 0)):
        end = tip - 39*unit if arrow else tip
        draw.line([tuple(start), tuple(end)], fill, width)
        if arrow:
            base = tip - (55+pad)*unit
            wing = (26+pad)*cross
            draw.polygon([tuple(tip+pad*unit), tuple(base+wing), tuple(base-wing)], fill)


def chart(draw, left, title, streak, motion):
    """All sampled frames. Mark extreme readings explicitly at the upper edge."""
    right = left + 1940
    x = np.linspace(right, left, len(motion))

    def y(angle):
        return 3340 - 23 * angle

    label(draw, left, 2780, title, 77)
    for tick in (-10, -5, 0, 5, 10, 15):
        draw.line((left, y(tick), right, y(tick)), MUTED if tick == 0 else DIVIDER, 4)
        text = (f"{tick:+d}°" if tick else "0°").replace("-", "−")
        label(draw, left-36, y(tick), text, 60, MUTED, "rm", False)
    for f, text, anchor in [(1030, "End  1030", "lm"), (750, "750", "mm"),
                            (500, "500", "mm"), (250, "250", "mm"), (0, "Start  0", "rm")]:
        label(draw, x[f//5], 3690, text, 65, MUTED, anchor, False)
    if np.min([motion, streak]) < -10 or streak.max() > 15:
        raise ValueError("Check angular range")
    for px, py in zip(x, y(streak), strict=True):
        draw.ellipse((px-10, py-10, px+10, py+10), fill=(*STRIPE, 168))
    for px, angle in zip(x, motion, strict=True):
        py = y(angle)
        if angle <= 15:
            draw.rectangle((px-8, py-8, px+8, py+8), fill=(*FLOW, 210))
        else:
            draw.polygon([(px-9, y(15)), (px+9, y(15)), (px, y(15)-26)], fill=FLOW)
    high = np.flatnonzero(motion > 15)
    np.testing.assert_array_equal(5 * high, [975, 1000, 1005])
    angles = "   ".join(degrees(v) for v in motion[high[::-1]])
    label(draw, left, 2905, f"↑  {angles}", 61, FLOW)


def render(dest, width):
    frames = decode()[::5]
    views, sections, az = measurements(frames)
    layers = [cloud_layer(frame) for frame in frames]
    _, groups = load(DATA)
    movie = np.genfromtxt(DATA / "leveled-motion.csv", names=True, delimiter=",",
                          dtype=None, encoding="utf-8")
    sheet = Image.new("RGB", (W, 3810), BG)
    draw = ImageDraw.Draw(sheet, "RGBA")
    label(draw, 110, 136, "GIMBAL   /   Do the clouds move along the streaks?", 115)
    mark(draw, 228, 316, 0, STRIPE, length=220)
    label(draw, 400, 315, "Streaks", 79, STRIPE)
    mark(draw, 1060, 316, 0, FLOW, True, 220)
    label(draw, 1230, 315, "Tracked motion", 79, FLOW)
    label(draw, W-110, 315, "Read right to left. Positive angles rise to the right.",
          74, MUTED, "rm", False)
    for i, ((key, *_), view) in enumerate(zip(RULES, views, strict=True)):
        title, _, matrices, centers, streak, _ = view
        v = velocities(matrices, groups, movie[movie["method"] == key][::5], streak)
        # A streak has no head. Compare axes modulo 180 degrees, but preserve
        # signed velocities for the local means, including the late reversal.
        motion = axial(-heading(v))
        gap = np.abs(axial(motion - streak))
        np.testing.assert_array_equal(5 * np.flatnonzero(v[:, 0] < 0), [1000, 1005])
        top = (620, 1850)[i]
        sheet.paste(strip(layers, matrices), (0, top))
        label(draw, 110, top-80, title, 100)
        label(draw, W-110, top-80, f"Median gap   {np.median(gap):.1f}°", 89, MUTED, "rm")
        print(title, "median angle between motion and streaks", np.median(gap))
        # Same line fit as the streak study. A separate sensitivity check
        # illustrates the leverage of the three large late angles.
        for use in (np.ones(len(az), dtype=bool), motion <= 15):
            change = np.polyfit(az[use], motion[use], 1)[0] * np.ptp(az[use])
            print(f"  {use.sum()} samples, fitted motion angle change {change:+.3f}°")
        for n in reversed(range(9)):
            use = sections == n
            x, y = centers[use].mean(0) + (X, top + Y)
            band = streak[use].mean()
            angle = -heading(v[use].mean(0))
            for k in range(-5, 6):
                mid = x + k*39
                for size, ink in ((14, BG), (7, INK)):
                    draw.line((mid-12, y, mid+12, y), ink, size)
            mark(draw, x, y-31, band, STRIPE)
            mark(draw, x, y+31, angle, FLOW, True)
            label(draw, x, y+235, degrees(band), 79, STRIPE, "mm")
            label(draw, x, y+329, degrees(angle), 79, FLOW, "mm")
            print(f"  {5*np.flatnonzero(use)[0]:4d}   {band:+6.2f}°   {angle:+6.2f}°")
        chart(draw, (325, 2740)[i], title, streak, motion)
    for y in (430, 1660, 2520):
        draw.line((110, y, W-110, y), DIVIDER, 4)
    label(draw, 115, 2640, "Angle from horizontal by frame", 88)
    label(draw, W-110, 2640, "207 pairs per view   ·   Triangles mark values above 15°",
          70, MUTED, "rm", False)
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.resize((width, round(sheet.height * width / W)), Image.Resampling.LANCZOS).save(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "out/motion-panorama.png")
    parser.add_argument("--width", type=int, default=2400)
    args = parser.parse_args()
    render(args.output, args.width)
