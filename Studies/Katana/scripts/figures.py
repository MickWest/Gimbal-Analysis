"""Draw the registered cloud strip and two distinct measurements from paths.csv."""

import csv
import json
import os

import cv2
import numpy as np
from clouds import polarity
from registration import CENTER, rotation


def mosaic(frames, poses):
    # Turn the finished panorama once to put the end on the left without flipping up.
    angle = np.pi - np.arctan2(*poses[-1, 1:3][::-1])
    orient = rotation(angle)
    yy, xx = np.mgrid[265:408, 112:467]
    keep = ~((xx > 280) & (xx < 356) & (yy < 281))
    x, y = xx[keep], yy[keep]
    p = np.column_stack([x, y]) - CENTER
    feather = np.minimum.reduce(
        [
            (x - 111) / 20,
            (467 - x) / 20,
            (y - 264) / 15,
            (408 - y) / 15,
            np.ones(len(x)),
        ]
    )
    chosen = list(poses[::4]) + [poses[-1]]
    coords = [
        (p @ rotation(np.deg2rad(row[3])).T + row[1:3]) @ orient.T for row in chosen
    ]
    origin = np.floor(np.min(coords, axis=(0, 1))) - 5
    w, h = (np.ceil(np.max(coords, axis=(0, 1))) - origin + 5).astype(int)
    total, weight = np.zeros((2, h, w))
    for row, uv in zip(chosen, coords):
        a = frames[int(row[0])]
        sign = polarity(a)
        sky = np.median(a[85:140, 190:285])
        contrast = max(15, sign * (a[290:390, 135:455].mean() - sky))
        value = (
            (cv2.GaussianBlur(a.astype(float), (0, 0), 1.25) - sky) * sign / contrast
        )[y, x]
        hud = cv2.dilate((a > 165).astype("uint8"), np.ones((7, 7), np.uint8))
        wt = feather * (1 - hud[y, x])
        xy = uv - origin
        ix, iy = np.floor(xy).astype(int).T
        fx, fy = (xy - np.floor(xy)).T
        for ox, oy, ww in [
            (0, 0, (1 - fx) * (1 - fy)),
            (1, 0, fx * (1 - fy)),
            (0, 1, (1 - fx) * fy),
            (1, 1, fx * fy),
        ]:
            np.add.at(total, (iy + oy, ix + ox), value * wt * ww)
            np.add.at(weight, (iy + oy, ix + ox), wt * ww)
    gray = np.uint8(np.clip(total / np.maximum(weight, 1e-6) * 127.5, 0, 255))
    gray[weight < 0.02] = 22
    return gray, origin, poses[:, 1:3] @ orient.T


def draw(frames, folder):
    os.environ.setdefault("MPLCONFIGDIR", str(folder / ".mpl"))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with (folder / "paths.csv").open() as stream:
        rows = list(csv.reader(stream))[1:]
    data = {
        k: np.array([row[1:] for row in rows if row[0] == k], float)
        for k in ("images", "bank", "pitch3.6")
    }
    stats = json.loads((folder / "summary.json").read_text())["fits"]
    gray, (x, y), centers = mosaic(frames, data["images"])
    h, w = gray.shape
    if not cv2.imwrite(str(folder / "clouds.png"), gray):
        raise OSError("Cannot save panorama")
    plt.rcParams.update(
        {
            "font.size": 12,
            "text.color": "#182c40",
            "axes.labelcolor": "#182c40",
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    fig = plt.figure(figsize=(13, 7.7), layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=[0.57, 1], wspace=0.06, hspace=0.1)
    top = fig.add_subplot(gs[0, :])
    top.set_facecolor("#161616")
    top.imshow(gray, extent=[x, x + w, y + h, y], cmap="gray", vmin=0, vmax=255)
    top.set_xlim(x, x + w)
    top.set_ylim(430, -245)
    top.set_aspect("equal")
    top.set(xticks=[], yticks=[])
    top.plot(*centers[[0, -1]].T, "--", color="white", lw=1.3)
    top.plot(*centers.T, color="#ffbc55", lw=2.7)
    top.scatter(*centers[[0, -1]].T, color="#ffbc55", s=26)
    for point, name, align in [
        (centers[0], "Start  ·  0", "right"),
        (centers[-1], "End  ·  1030", "left"),
    ]:
        top.text(point[0], -83, name, color="white", ha=align, weight="bold")
    peak = centers[np.argmax(abs(centers[:, 1]))]
    top.annotate(
        "",
        (peak[0], peak[1]),
        (peak[0], 0),
        arrowprops={"arrowstyle": "<->", "color": "white"},
    )
    top.text(
        peak[0] - 90,
        -170,
        f"{stats['images']['bow_px']:.1f} px",
        ha="right",
        color="#ffbc55",
        weight="bold",
    )
    top.set_title(
        "Clouds aligned from the video   /   frame centers in gold, endpoint line in white   /   true scale",
        loc="left",
        pad=10,
        fontsize=14,
        weight="bold",
    )
    a, b = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
    for ax, title in [
        (a, "Bend relative to each endpoint line"),
        (b, "Vertical travel in the chosen axes"),
    ]:
        ax.set_title(title, loc="left", pad=12, weight="bold", fontsize=14)
        ax.set_xlim(0, 1030)
        ax.set_xlabel("WMV frame   (first frame = 0)")
        ax.grid(color="#dee5ed", lw=0.7)
        ax.axhline(0, color="#69778a", lw=0.9)
        ax.set_axisbelow(True)
    for key, label, color, style in [
        ("images", "Clouds alone", "#225fbc", "-"),
        ("bank", "Bank", "#00816b", "--"),
        ("pitch3.6", "Bank + pitch", "#b44324", "-."),
    ]:
        path = data[key]
        a.plot(path[:, 0], path[:, 5], label=label, color=color, ls=style, lw=2.3)
        if key != "images":
            b.plot(path[:, 0], path[:, 2], label=label, color=color, ls=style, lw=2.3)
    a.set_ylabel("Signed distance (pixels)")
    b.set_ylabel("Pixels down from first center")
    b.invert_yaxis()
    a.legend(frameon=False, loc="upper right", fontsize=10)
    b.legend(frameon=False, loc="lower left", fontsize=10)
    fig.savefig(folder / "katana.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    from extract import ROOT, decode

    draw(decode(), ROOT / "out")
