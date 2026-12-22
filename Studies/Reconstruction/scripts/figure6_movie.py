"""Orbit the authors' Figure 6 using the actual lines from their Matplotlib axes.

Run from the Studies/Reconstruction folder. See docs/Figure6.md for the two
estimated viewpoints, source requirements and projection check.
"""

import argparse
import importlib.util
import os
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "fig6"
OUT.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(OUT)
os.environ["MPLBACKEND"] = "Agg"
os.environ["XDG_CACHE_HOME"] = str(OUT)
from matplotlib import colors, font_manager
from mpl_toolkits.mplot3d import proj3d
from scipy.ndimage import gaussian_filter1d

spec = importlib.util.spec_from_file_location("model", ROOT / "timing/scripts/model.py")
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)

WIDTH, HEIGHT, FPS = 1920, 1080, 30
DURATION = 23
INK = "#142636"
GRAY = "#526677"
TEAL = "#006B66"
BLACK = "#07080A"
ROSE = "#B21565"
PAPER = "#FFFFFF"
RED = "#D22F23"
RULE = "#C9D6DF"
# (elevation, azimuth, perspective focal length), matched to the published
# panels. Upstream's interactive script saves neither camera position.
TOP = np.array([85.07954, -89.55151, 0.743824])
SIDE = np.array([2.8678951, -33.3374687, 0.1721879573])


def inspect_figure(source):
    state = model.run_original(source)
    ax = state["fig2"].axes[0]
    lines = list(ax.lines)
    assert len(lines) == 207 and lines[0].get_color() == "black"
    jet = np.column_stack(lines[0].get_data_3d())
    np.testing.assert_array_equal(jet, np.column_stack([state[k] for k in "xyz"]))
    np.testing.assert_array_equal(jet[:, 2], np.zeros(104))
    rays = np.array([np.column_stack(line.get_data_3d()) for line in lines[1:105]])
    np.testing.assert_array_equal(rays[:, 0], jet)
    np.testing.assert_array_equal(
        rays[:, 1], np.column_stack([state["L" + k] for k in "xyz"])
    )
    parts = np.array([np.column_stack(line.get_data_3d()) for line in lines[105:]])
    assert all(line.get_color() == "hotpink" for line in lines[105:])
    np.testing.assert_array_equal(parts[:-1, 1], parts[1:, 0])
    obj = np.vstack((parts[:, 0], parts[-1, 1]))
    np.testing.assert_array_equal(
        obj, np.column_stack([state["G" + k][1:] for k in "xyz"])
    )
    # The standalone F-18 drawing uses the same x, y (source line 119).
    assert len(obj) == 103 and state["dist_init"] == 8 and state["Wind_speed"] == 120
    # The first sightline is zero length in the source.
    assert np.all(rays[0] == 0)
    palette = [colors.to_hex(line.get_color()) for line in lines[1:105]]
    return ax, np.vstack((jet, rays[:, 1], obj)), palette


def view(ax, data, t, edge=0):
    _, azim, fl = (1 - t) * TOP + t * SIDE
    elev = SIDE[0] + (TOP[0] - SIDE[0]) * (1 - t) ** 1.7
    ax.view_init(elev=elev * (1 - edge), azim=azim)
    if edge == 1:
        ax.set_proj_type("ortho")
    else:
        ax.set_proj_type("persp", focal_length=fl / (1 - edge))
    proj = ax.get_proj()
    x, y, _ = proj3d.proj_transform(*data.T, proj)
    points = np.c_[x, -y]
    lo = points.min(axis=0)
    hi = points.max(axis=0)
    # A common scale and translation keep the drawing inside the frame.
    # Soft minimum makes the change from height to width constraint smooth.
    scale = np.sum(((hi - lo) / [1420, 650]) ** 14) ** (-1 / 14)
    coords = (points - (hi + lo) / 2) * scale + [949, 535]
    if edge == 1:
        np.testing.assert_allclose(np.ptp(coords[:104, 1]), 0, atol=1e-8)
    return coords


def time_map(ax, data):
    # More time for views with rapid apparent changes. This changes playback
    # of the orbit, never the positions or timing of the modeled encounter.
    q = np.linspace(0, 1, 900)
    frames = np.array([view(ax, data, v) for v in q])
    delta = np.diff(frames, axis=0)
    speed = np.sqrt((delta**2).sum(axis=-1).mean(axis=-1))
    speed = gaussian_filter1d(speed, 8)
    d = np.r_[0, np.cumsum(speed + speed.mean() * 0.24)]
    return d / d[-1], q


def ease(t, start, stop):
    v = min(1, max(0, (t - start) / (stop - start)))
    return v * v * (3 - 2 * v)


@lru_cache(None)
def font(size, bold):
    name = font_manager.findfont(
        font_manager.FontProperties(
            family="DejaVu Sans", weight="bold" if bold else "normal"
        )
    )
    return ImageFont.truetype(name, size)


def text(d, x, y, s, size, c=INK, bold=False, anchor="lm", halo=0):
    f = font(size, bold)
    box = d.textbbox((x, y), s, font=f, anchor=anchor)
    if box[0] < 12 or box[2] > WIDTH - 12:
        raise ValueError((s, box))
    d.text(
        (x, y), s, fill=c, font=f, anchor=anchor, stroke_width=halo, stroke_fill=PAPER
    )


def mix(h, opacity):
    return tuple(
        round(255 * (1 - opacity) + int(h[i : i + 2], 16) * opacity) for i in (1, 3, 5)
    )


def draw(t, coords, palette):
    jet, rays, obj = coords[:104], coords[104:208], coords[208:]
    full = 2
    im = Image.new("RGB", (WIDTH * full, HEIGHT * full), PAPER)
    d = ImageDraw.Draw(im)

    def path(points, color, w=2):
        d.line(
            [tuple(np.rint(np.asarray(x) * full).astype(int)) for x in points],
            color,
            round(w * full),
            joint="curve",
        )

    def dot(xy, r, color):
        x, y = xy
        d.ellipse(
            tuple(round(u * full) for u in (x - r, y - r, x + r, y + r)), fill=color
        )

    def guide(a, b, c, fill):
        path([a, b, c], PAPER, 7)
        path([a, b, c], fill, 2.2)

    # Sightlines have exactly the source colors at both Figure 6 stops.
    fade = ease(t, 12.55, 13.8) - ease(t, 18.75, 20.4)
    for i in range(1, len(jet)):
        path((jet[i], rays[i]), mix(palette[i], 1 - 0.87 * fade), 2)
    path(obj, "#ff69b4", 10)
    path(jet, "#000000", 10.5)
    # The leaders track the same vertices throughout the orbit.
    left = obj[42]
    right = jet[78]
    ly = left[1] - 64
    lx = max(385, min(left[0] - 107, 652))
    if left[0] < lx + 17:
        raise ValueError(left)
    guide(left, (lx + 45, ly), (lx, ly), ROSE)
    rx = 1703
    ry = right[1] + 87
    guide(right, (rx - 15, ry), (rx + 12, ry), INK)
    for a, col in ((left, ROSE), (right, BLACK)):
        dot(a, 10, col)
        dot(a, 5, PAPER)
    ring = ease(t, 10.5, 11.1) - ease(t, 12.5, 13.3) + ease(t, 20.6, 21.3)
    if ring > 0:
        s = jet[52:]
        x0, y0 = s.min(0)
        x1, y1 = s.max(0)
        t0 = np.linspace(0, 2 * np.pi, 171)
        oval = np.c_[
            (x0 + x1) / 2 + ((x1 - x0) / 2 + 42) * np.cos(t0),
            (y0 + y1) / 2 + ((y1 - y0) / 2 + 18) * np.sin(t0),
        ]
        path(oval, mix(RED, ring), 5)
    im = im.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(im)
    text(d, lx - 15, ly, "Modeled object", 35, ROSE, True, "rm", 4)
    text(d, rx + 23, ry, "F/A-18", 36, BLACK, True, "lm", 4)
    if t < 3:
        title = "Top view   /   Figure 6a"
    elif t < 10.5:
        title = "Rotating the plot"
    elif t < 13.8 or t >= 20.5:
        title = "Side view   /   Figure 6b"
    elif t < 15.8:
        title = "Moving to an edge-on view"
    elif t < 18.4:
        title = "Edge-on view   /   Level with the jet"
    else:
        title = "Returning to Figure 6b"
    text(
        d, 65, 46, "GIMBAL     /     PEINGS & VON RENNENKAMPFF   (2023)", 24, TEAL, True
    )
    text(d, 62, 112, title, 49, INK, True)
    text(d, 1855, 47, "F/A-18 ALTITUDE CHANGE", 24, GRAY, True, "rm")
    text(d, 1855, 108, "0 ft", 53, INK, True, "rm")
    d.line((65, 167, 1855, 167), fill=RULE, width=2)
    d.line((65, 904, 1855, 904), fill=RULE, width=2)
    if t < 3:
        caption = "The black line traces the F/A-18’s turn. The pink line traces the modeled object."
    elif t < 7:
        caption = "The two dots stay on the same points as we change our viewing angle."
    elif t < 10.5:
        caption = "Watch the black curve as we look along the lines of sight."
    elif t < 13.8:
        caption = (
            "The black hook belongs to the F/A-18. The pink track has a separate bend."
        )
    elif t < 18.4:
        caption = (
            "Viewed exactly edge-on, the entire F/A-18 track lies on a horizontal line."
        )
    elif t < 20.5:
        caption = "The plane turns at a constant altitude. Perspective changes the shape we see."
    else:
        caption = "Back in the paper’s view, the hook returns. All 104 jet positions are level."
    text(d, 65, 955, caption, 34, INK, True)
    text(d, 65, 1028, "Lines of sight", 25, GRAY, True)
    text(d, 284, 1028, "Early", 25, GRAY)
    for i in range(320):
        d.line((361 + i, 1019, 361 + i, 1036), fill=palette[round(i * 103 / 319)])
    text(d, 697, 1028, "Late", 25, GRAY)
    text(
        d,
        1855,
        1028,
        "8 NM example    /    Original code  0ed79b3    /    View angles estimated",
        24,
        GRAY,
        False,
        "rm",
    )
    return im


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ROOT / "out/inputs")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    ax, data, palette = inspect_figure(args.inputs)
    clock = time_map(ax, data)
    sample = {}

    def frame(t):
        v = np.interp(ease(t, 3, 10.5), *clock)
        edge = ease(t, 13.8, 15.8) - ease(t, 18.4, 20.5)
        coords = view(ax, data, v, edge)
        return draw(t, coords, palette)

    for t in (0, 5, 6.5, 8, 9, 10.5, 12, 15, 17, 21.5):
        im = frame(t)
        im.resize((960, 540), Image.Resampling.LANCZOS).save(OUT / f"test-{t}.png")
        if t in (0, 12, 17):
            im.save(OUT / f"figure6-{t}.png")
    print(
        "Checked Figure 6. Black line altitude span:",
        np.ptp(data[:104, 2]),
        "NM.",
        flush=True,
    )
    np.savez(
        OUT / "s.npz",
        f=data[:104],
        l=data[104:208],
        g=np.vstack((np.zeros(3), data[208:])),
        lim=np.array([ax.get_xlim(), ax.get_ylim(), ax.get_zlim()]),
        box=ax.get_box_aspect(),
    )
    np.savetxt(
        OUT / "figure6-tracks.csv",
        np.column_stack(
            (
                np.arange(1, 1032, 10),
                data[:104],
                np.vstack((np.full(3, np.nan), data[208:])),
            )
        ),
        header="frame,jet_x_nm,jet_y_nm,jet_z_nm,object_x_nm,object_y_nm,object_z_nm",
        comments="",
        fmt=["%d"] + ["%.10f"] * 6,
        delimiter=",",
    )
    if args.preview:
        return
    out = OUT / "figure6-orbit.mp4"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        "1920x1080",
        "-framerate",
        str(FPS),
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
        "15",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(FPS * DURATION):
            t = i / FPS
            if t < 3:
                t = 0
            if 11.1 <= t < 12.5:
                t = 12
            if 15.8 <= t < 18.4:
                t = 17
            if t >= 21.3:
                t = 21.5
            if t in [0, 12, 17, 21.5]:
                if t not in sample:
                    sample[t] = frame(t).tobytes()
                pixels = sample[t]
            else:
                pixels = frame(t).tobytes()
            proc.stdin.write(pixels)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg encoding failed")
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main()
