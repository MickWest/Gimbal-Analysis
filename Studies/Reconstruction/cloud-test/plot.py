"""Generate charts from compare.py's outputs and the authors' numerical track table."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
ink = "#132E45"
slate = "#425B6B"
sea = "#007768"
blue = "#254FA8"
orange = "#CE5116"
berry = "#774086"
gray = "#607885"
edge = "#D1DEE4"
matplotlib.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "pdf.fonttype": 42,
        "axes.unicode_minus": True,
    }
)


def txt(x, y, s, size=12, color=ink, bold=False, **kw):
    fig.text(
        x,
        y,
        s,
        fontsize=size,
        color=color,
        fontweight="bold" if bold else "normal",
        va="top",
        **kw,
    )


def header(tag, title, desc):
    global fig
    fig = plt.figure(figsize=(14, 8), facecolor="white")
    txt(0.052, 0.952, "GIMBAL     /     " + tag.upper(), 11, sea, True)
    txt(0.05, 0.901, title, 24, ink, True)
    txt(0.052, 0.83, desc, 13, slate)


def graph(rect, limits, yticks, xticks, units):
    a = fig.add_axes(rect)
    for spine in a.spines.values():
        spine.set_visible(False)
    a.set(ylim=limits, xticks=xticks, yticks=yticks)
    a.tick_params(axis="both", labelsize=11.2, length=0, pad=8, colors=slate)
    a.set_axisbelow(True)
    a.grid(axis="y", lw=0.78, c=edge)
    a.axhline(0, lw=1.2, c="#96AAB6", zorder=1)
    a.set_ylabel(units, fontsize=11.5, color=slate, labelpad=8)
    a.set_xlabel("Paper frame", fontsize=11.5, color=slate, labelpad=9)
    return a


def late(rect, limits, yticks):
    a = graph(
        rect,
        limits,
        yticks,
        np.arange(821, 942, 30),
        "Rise above tracked clouds  (pixels)",
    )
    a.set_xlim(819, 945)
    a.axvline(881, lw=1.1, c="#92A9B8", ls=(0, (3, 3)), zorder=1)
    return a


def obs(a, data):
    v = np.array([data[n] for n in data.dtype.names if n.startswith("panels_")])
    a.fill_between(
        data["label"], v.min(0), v.max(0), color="#ABDCD3", alpha=0.9, lw=0, zorder=5
    )
    a.plot(
        data["label"],
        data["observed_up"],
        lw=2.2,
        ms=4.5,
        marker="o",
        color=sea,
        zorder=6,
    )


def key(x, y, col, label, style="-", mark=None, width=0.027, sz=11.6):
    fig.add_artist(
        Line2D(
            [x, x + width],
            [y - 0.011] * 2,
            color=col,
            linestyle=style,
            lw=2.7,
            marker=mark,
            ms=4.3,
            transform=fig.transFigure,
        )
    )
    txt(x + width + 0.009, y, label, sz, col, True)


def pair(a, data, prefix):
    a.plot(data["label"], data[prefix + "_near_up"], c=blue, lw=4.3, zorder=3)
    a.plot(
        data["label"],
        data[prefix + "_far_up"],
        c=orange,
        ls=(0, (4, 4)),
        lw=3.2,
        zorder=4,
    )


def save(stem):
    for ext in ["pdf", "png"]:
        fig.savefig(dest / f"{stem}.{ext}", dpi=156, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=ROOT / "results")
    parser.add_argument("--out", type=Path, default=ROOT / "figures")
    opt = parser.parse_args()
    dest = opt.out
    dest.mkdir(exist_ok=True, parents=True)
    d = np.genfromtxt(opt.data / "figure9.csv", names=True, delimiter=",")
    full = np.genfromtxt(opt.data / "tracks.csv", names=True, delimiter=",")
    x = d["label"]
    header(
        "Figure 9   •   four seconds",
        "Different distances, identical image motion",
        "The published 8 NM and 30 NM paths share the same viewing angles. Their curves lie on top of each other in both tests.",
    )
    key(0.052, 0.761, sea, "Video measurements", mark="o")
    key(0.305, 0.761, blue, "8 NM climbing path")
    key(0.536, 0.761, orange, "30 NM level path", (0, (3, 2)))
    txt(0.052, 0.68, "A    Fixed cloud bearings", 15, ink, True)
    txt(0.532, 0.68, "B    Moving cloud patches", 15, ink, True)
    for i, (prefix, limit, ticks) in enumerate(
        [
            ("fixed", (-0.35, 8.4), [0, 2, 4, 6, 8]),
            ("flat_15000_17", (-1, 26.6), [0, 5, 10, 15, 20, 25]),
        ]
    ):
        a = late([0.092 + 0.48 * i, 0.242, 0.374, 0.37], limit, ticks)
        pair(a, d, prefix)
        obs(a, d)
        for column, col, delta in [
            (prefix + "_near_up", ink, (-10, 7)),
            ("observed_up", sea, (-4, -23)),
        ]:
            y = d[column][-1]
            a.annotate(
                f"{y:+.2f} px",
                (941, y),
                xytext=delta,
                textcoords="offset points",
                ha="right",
                weight="bold",
                color=col,
                fontsize=12.2,
            )
    txt(
        0.052,
        0.129,
        "A keeps cloud directions fixed. B uses an illustrative flat layer at 15,000 ft moving at 17 kt. The vertical scales differ.",
        11.6,
        slate,
    )
    txt(
        0.052,
        0.092,
        "Both panels use the same 25 measurements. The green band spans two leveling rules and three patch thresholds.",
        11.6,
        slate,
    )
    txt(
        0.052,
        0.046,
        "Sources    Peings & von Rennenkampff (2023), Figs. 6, 9 and A7   •   source revision 0ed79b3   •   Navy Gimbal WMV, frames 818–938",
        9.75,
        slate,
    )
    save("figure9")
    header(
        "Sensitivity   •   full recording",
        "How much does the cloud assumption matter?",
        "The shared prediction rises across the clip. In the panorama, the measured patch first moves down, then rises slightly.",
    )
    key(0.052, 0.751, sea, "Measured patch")
    key(0.277, 0.751, gray, "Fixed bearings")
    key(0.493, 0.751, berry, "Curved layer")
    key(0.715, 0.751, blue, "Flat layer")
    a = graph(
        [0.1, 0.231, 0.78, 0.44],
        (-65, 198),
        [-50, 0, 50, 100, 150],
        [1, 201, 401, 601, 821, 941, 1031],
        "Vertical change from start  (pixels)",
    )
    a.set_xlim(1, 1085)
    a.axvspan(821, 941, fc="#E7F0F4", zorder=0)
    a.text(881, 179, "Fig. 9", ha="center", color=ink, size=10.3, weight="bold")
    for k, c in [
        ("flat_15000_17_near_up", blue),
        ("sphere_15000_17_near_up", berry),
        ("fixed_near_up", gray),
        ("observed_up", sea),
    ]:
        s = full[k]
        a.plot(full["label"], s, c=c, lw=2.7)
        a.annotate(
            f"{s[-1]:+.1f} px",
            (1031, s[-1]),
            xytext=(7, -3),
            textcoords="offset points",
            ha="left",
            color=c,
            fontsize=11.5,
            weight="bold",
        )
    txt(
        0.052,
        0.117,
        "All three predictions apply to both published paths. The finite layers use 15,000 ft and 17 kt. Each curve begins at zero.",
        11.5,
        slate,
    )
    txt(
        0.052,
        0.078,
        "The full-clip comparison assumes the Figure 9 frame offset throughout. Early measurements depend strongly on leveling.",
        11.5,
        slate,
    )
    txt(
        0.052,
        0.036,
        "Source    Gimbal video and published tracks. The finite layers are additional tests. Background cloud height and drift are unknown.",
        9.7,
        slate,
    )
    save("full")
    header(
        "Additional test   •   constant airspeed",
        "What if a jet flies straight and level at 30 NM?",
        "These examples fit only the air heading to the horizontal bearings. The published distant track changes speed and heading.",
    )
    key(0.052, 0.75, sea, "Video")
    key(0.188, 0.75, blue, "Both published paths")
    key(0.462, 0.75, berry, "300 kt")
    key(0.615, 0.75, orange, "340 kt")
    key(0.758, 0.75, gray, "450 kt")
    for i in range(2):
        a = graph(
            [0.093 + i * 0.48, 0.24, 0.37, 0.414],
            (-1, 26.5) if i == 0 else (-260, 15),
            [0, 5, 10, 15, 20, 25] if i == 0 else [-250, -200, -150, -100, -50, 0],
            np.arange(821, 942, 30),
            "Rise above tracked clouds  (pixels)"
            if i == 0
            else "Horizontal change, right positive  (pixels)",
        )
        a.set_xlim(819, 945)
        col = "up" if i == 0 else "x"
        for label, color, style in [
            ("near", blue, "-"),
            ("jet300", berry, "--"),
            ("jet340", orange, "-."),
            ("jet450", gray, ":"),
        ]:
            a.plot(
                x, d["flat_15000_17_" + label + "_" + col], lw=2.5, c=color, ls=style
            )
        a.plot(x, d["observed_" + col], ms=4, marker="o", lw=2.2, c=sea)
    txt(
        0.052,
        0.129,
        "At 340 kt, the jet moves 14.7 pixels up and 105 pixels left. The video shows 4.6 pixels up and 225 pixels left.",
        11.8,
        slate,
    )
    txt(
        0.052,
        0.088,
        "All curves use the same illustrative flat cloud layer at 15,000 ft with a 17 kt wind. No vertical changes were fitted.",
        11.5,
        slate,
    )
    txt(
        0.052,
        0.043,
        "Source    The alternative jets use the paper’s F/A-18 path, wind and initial angles. They are separate tests of a constant-velocity assumption.",
        9.65,
        slate,
    )
    save("jets")
    t = np.genfromtxt(ROOT / "input/tracks.csv", names=True, delimiter=",")
    header(
        "Reconstruction    •    altitude and timing",
        "How much does the nearby target climb?",
        "The 8 NM path gains 79 feet in four seconds. Most of that climb follows from keeping a closing target in view.",
    )
    txt(0.055, 0.738, "A    Height change since frame 821", 15, ink, True)
    txt(0.535, 0.738, "B    Horizontal speed through the air", 15, ink, True)
    a = graph(
        [0.092, 0.25, 0.369, 0.408],
        (-10, 96),
        [0, 20, 40, 60, 80],
        np.arange(821, 942, 30),
        "Height change  (feet)",
    )
    a.set_xlim(819, 944)
    D = np.hypot(t["near_x"] - t["x"], t["near_y"] - t["y"])
    change_z = (D - D[82]) * np.tan(t["El"][82] * 3.14159 / 180) * 6076.12
    for v, c, l in [
        (t["near_z"] * 6076.12, blue, "-"),
        (change_z, berry, "--"),
        (t["far_z"] * 6076.12, orange, "-"),
    ]:
        a.plot(t["frame"][82:95], v[82:95] - v[82], lw=2.7, c=c, ls=l)
    a.text(824, 82, "8 NM   +79.0 ft", color=blue, weight="bold")
    a.text(824, 69, "Fixed angle   +74.6 ft", color=berry, weight="bold")
    a.text(874, 6, "30 NM   ≈ 0 ft", color=orange, weight="bold")
    a = graph(
        [0.57, 0.25, 0.369, 0.408],
        (0, 115),
        [0, 25, 50, 75, 100],
        [821, 861, 891, 931, 981],
        "Horizontal airspeed  (knots)",
    )
    a.set_xlim(810, 995)
    a.axvspan(861, 920, color="#FDECCD", zorder=0)
    a.text(
        890.5,
        103,
        "Rotation",
        color="#895400",
        weight="bold",
        fontsize=10.8,
        ha="center",
    )
    a.plot(t["frame"] - 5, t["horiz_air_kt"], color=blue, marker="o", lw=2, ms=4)
    avg = t["near_smooth_kt"][89]
    a.plot([881, 981], [avg, avg], marker="|", ms=12, mew=2, lw=2.5, c=orange)
    a.scatter(
        [891, 931],
        [avg] * 2,
        c=["white", orange],
        s=75,
        edgecolors=orange,
        lw=2,
        zorder=6,
    )
    for f, cap, xy, h in [
        (891, "Plotted at 891", (868, 14), "center"),
        (931, "Centered at 931", (948, 73), "center"),
    ]:
        a.annotate(
            cap,
            (f, avg),
            xytext=xy,
            color=orange,
            fontsize=10.7,
            ha=h,
            weight="bold",
            arrowprops={"arrowstyle": "-", "lw": 1.35, "color": orange, "shrinkB": 7},
        )
    txt(
        0.052,
        0.135,
        "A holds the nearby horizontal positions fixed for the dashed comparison. B shows ten-frame speeds in blue.",
        11.6,
        slate,
    )
    txt(
        0.052,
        0.096,
        "The lowest plotted average covers frames 881–981. Its center is 40 frames later than its label. No positions were shifted.",
        11.5,
        slate,
    )
    txt(
        0.052,
        0.047,
        "Source    Peings & von Rennenkampff (2023), Figures 6–9 and A7. The band uses the exact rotation markers in their plotting code.",
        9.75,
        slate,
    )
    save("timing")
