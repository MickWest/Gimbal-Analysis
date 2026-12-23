"""Plot the paired timing experiment from its saved tables. Run paired.py --check first."""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from paired import CLAIMS, SAVED, STUDY

INK = "#172f43"
MUTED = "#466073"
GROUND = "#116f69"
AIR = "#6747a7"
GOLD = "#ffe5ac"
EDGE = "#915100"
RED = "#ad411e"
GRID = "#dce4e9"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.top": False,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.major.pad": 7,
        "ytick.major.pad": 6,
        "legend.frameon": False,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
    }
)


def rows(name):
    with (SAVED / (name + ".csv")).open() as stream:
        return list(csv.DictReader(stream))


def columns(data, *keys):
    return np.array([[float(r[key]) for r in data] for key in keys])


def label(f, x, y, title, size=11, color=MUTED, bold=False):
    f.text(x, y, title, fontsize=size, color=color, weight="bold" if bold else "normal", va="top")


def chart(title, subtitle):
    f = plt.figure(figsize=(11, 7.4), facecolor="white")
    label(f, 0.086, 0.971, title, 18, INK, True)
    label(f, 0.086, 0.915, subtitle, 11)
    return f


def time_axis(ax, windows, labels=False):
    for a, mid, b in windows:
        ax.axvspan(a, b, color=GOLD, lw=0, zorder=-2)
    ax.grid(axis="y", color=GRID, lw=0.7, zorder=-1)
    ax.set_xlim(640, 1000)
    ax.set_xticks(np.arange(650, 1000, 50))
    if labels:
        ax.set_xlabel("Frame label", labelpad=8)
    else:
        ax.tick_params(labelbottom=False)
    ax.axhline(0, lw=1, color=MUTED)


def mark(ax, x, title, c, xoff, yoff):
    ax.plot(x, 0, "o", ms=8, mec="white", mew=1.4, color=c, zorder=5)
    ax.annotate(
        title,
        xy=(x, 0),
        xytext=(xoff, yoff),
        ha="center",
        va="center",
        textcoords="offset points",
        color=c,
        weight="bold",
        fontsize=11,
        arrowprops=dict(arrowstyle="-", color=c, shrinkA=4, shrinkB=6),
    )


def timeline(s, w):
    f = chart(
        "One nearby path puts both horizontal reversals in the turns",
        "Start at 6 NM. The track lies along the 120 kt wind from −26°. Shading shows 10% to 90% of each image turn.",
    )
    upper = f.add_axes([0.095, 0.62, 0.87, 0.18])
    lower = f.add_axes([0.095, 0.185, 0.87, 0.32])
    a = np.genfromtxt(STUDY / "data/axis.csv", delimiter=",", names=True)
    upper.set_title("Measured image angle  ·  degrees", fontsize=12)
    upper.plot(a["paper_label"], a["median5_deg"], lw=1.8, color=INK)
    upper.set_ylim(-80, 84)
    upper.set_yticks([-60, -30, 0, 30, 60])
    for title, (left, mid, right) in zip(["First turn    718–724", "Long turn    868–925"], w):
        upper.text(mid, 68, title, ha="center", va="bottom", color=EDGE, weight="bold", fontsize=10)
    time_axis(upper, w)
    lower.set_title("Modeled velocity along the track  ·  knots", fontsize=12)
    data = [r for r in rows("examples") if r["example"] == "paired"]
    t, g, a = columns(data, "midpoint", "ground_along_kt", "air_along_kt")
    lower.plot(t, g, "o-", color=GROUND, ms=3.5, lw=2)
    lower.plot(t, a, "o-", color=AIR, ms=3.5, lw=2)
    lower.set_ylim(-220, 210)
    lower.set_yticks([-200, -100, 0, 100, 200])
    time_axis(lower, w, True)
    z = s["examples"]["paired"]
    for k, txt, c in [("ground", "Ground", GROUND), ("air", "Air", AIR)]:
        at = z[k]["crossings"][0]
        mark(lower, at, f"{txt}  {at:.1f}", c, 36, 30)
    label(
        f,
        0.095,
        0.062,
        "Dots are ten-frame interval velocities. Lines interpolate between midpoints. The two curves differ by 120 kt.",
        10,
    )
    label(
        f,
        0.095,
        0.033,
        "Positive means upwind. Both horizontal components cross zero while the model is still climbing.",
        10,
    )
    return f


def first_bump(s, w):
    f = chart(
        "When is the first bump?",
        "Two measurements of the same patch. The vertical line marks the ground reversal in the 6 NM example.",
    )
    data = np.genfromtxt(CLAIMS / "straight-centroids.csv", delimiter=",", names=True)
    angle = np.genfromtxt(STUDY / "data/axis.csv", delimiter=",", names=True)
    frame = s["examples"]["paired"]["ground"]["crossings"][0]
    ax = f.add_axes([0.095, 0.565, 0.87, 0.235])
    first, peak, last = np.array(s["centroids"][0]["wmv"]) + 1
    ax.axvspan(first, last, color=GOLD, lw=0)
    for k, c in [("y_alternate", MUTED), ("y", INK)]:
        y = data[k]
        ax.plot(data["wmv"] + 1, np.median(y[695:715]) - y, "o-", ms=4, lw=1.5, color=c)
    ax.axhline(1, color=EDGE, lw=1, ls="--")
    ax.text(710.5, 1.18, "1 pixel above baseline", color=EDGE)
    ax.text(724.5, 2.6, "First excursion   717–719", weight="bold", color=EDGE)
    ax.set_ylim(-2.9, 3.8)
    ax.set_title("Center of the patch   ·   pixels upward", fontsize=12)
    bx = f.add_axes([0.095, 0.19, 0.87, 0.235])
    bx.axvspan(w[0][0], w[0][2], color=GOLD, lw=0)
    bx.plot(angle["paper_label"], angle["median5_deg"], "o-", ms=4, lw=1.7, color=INK)
    bx.set_ylim(37, 55)
    bx.text(724.5, 51, "First turn   718–724", weight="bold", color=EDGE)
    bx.set_title("Angle of the patch   ·   degrees", fontsize=12)
    bx.set_xlabel("Frame label")
    for a in (ax, bx):
        a.set_xticks(np.arange(710, 731, 2))
        a.set_xlim(710, 730)
        a.axvline(frame, color=GROUND, lw=2, ls="--")
        a.grid(axis="y", color=GRID, lw=0.7)
    label(
        f,
        0.095,
        0.065,
        "The two traces above use different pixel cutoffs. Both peak at 718. The angle below uses a five-picture median.",
        10,
    )
    label(
        f,
        0.095,
        0.035,
        "The 6 NM example misses the upward excursion. Seven other settings match it and the long rotation.",
        10,
    )
    return f


def selection(s, w):
    f = chart(
        "How much does the second timing add?",
        "454 wind-aligned paths stay within 10 NM and close by 10–20%. Each panel uses the same paths.",
    )
    ax = f.add_axes([0.09, 0.59, 0.87, 0.215])
    ax.set_title("Air reversal after selecting paths by the first turn", fontsize=12)
    r = [x for x in rows("grid") if x["status"] == "ok" and 10 <= float(x["close_pct"]) <= 20]
    assert len(r) == 454
    cond = [x for x in r if any(w[0][0] <= float(y) <= w[0][-1] for y in x["ground"].split()[::2])]
    ys = sorted(float(x["air"].split()[0]) for x in cond)
    assert len(ys) == 27 and len([x for x in ys if w[1][0] <= x <= w[1][2]]) == 19
    ax.axvspan(w[1][0], w[1][2], color=GOLD, lw=0)
    for i, x in enumerate(ys):
        ax.scatter(
            x,
            1 + i % 5,
            s=43,
            c=GROUND if w[1][0] <= x <= w[1][2] else MUTED,
            edgecolor="white",
            lw=0.6,
        )
    ax.axvline(w[1][1], ls="--", color=EDGE, lw=1)
    ax.text(860, 6.55, "8 earlier", ha="center", weight="bold", color=MUTED)
    ax.text(876.7, 6.55, "19 inside", ha="center", weight="bold", color=GROUND)
    ax.text(893, 3, "Halfway at 891", color=EDGE)
    ax.text(917, 6.55, "Long turn", ha="center", color=EDGE, weight="bold")
    ax.set_xlim(850, 930)
    ax.set_ylim(0, 8)
    ax.set_xticks([850, 860, 868, 875, 880, 891, 900, 910, 920, 925, 930])
    ax.set_yticks([])
    ax.set_xlabel("Frame of the first air reversal  ·  one dot per path, staggered for visibility")
    ax = f.add_axes([0.09, 0.195, 0.87, 0.23])
    ax.set_title("How many paths fit if both windows move together?", fontsize=12)
    shifts = s["shifts"]
    for r in shifts:
        d = r["shift"]
        col = RED if d == 0 else "#507994"
        ax.bar(d, r["both"], width=7.5, color=col, zorder=2)
        if r["both"]:
            ax.text(
                d,
                r["both"] + 1.5,
                str(r["both"]),
                ha="center",
                color=col,
                weight="bold",
                fontsize=10,
            )
    ax.text(9, 18, "Original windows", color=RED, weight="bold")
    ax.set_xticks(np.arange(-100, 101, 20))
    ax.set_xlim(-106, 106)
    ax.set_ylim(0, 58)
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.set_xlabel("Shift in frames  ·  negative moves the two windows earlier", labelpad=7)
    label(
        f,
        0.09,
        0.068,
        "The same search fits 48 paths 20 frames earlier. Only the first and third of the four actual turns fit in order.",
        10,
    )
    label(
        f,
        0.09,
        0.038,
        "These counts describe a parameter grid. The shifted windows overlap and do not give a chance probability.",
        10,
    )
    return f


def control_plot(s, w):
    f = chart(
        "A straight source can give the same apparent stops",
        "Synthetic test. The source starts at 23.51 NM and keeps moving. The reconstruction assumes 9 NM and a wind-aligned track.",
    )
    data = rows("control")
    curved = [r for r in data if r["observer"] == "turn"]
    chord = [r for r in data if r["observer"] == "chord"]
    t, g, a, real, real_air = columns(
        curved,
        "midpoint",
        "apparent_ground_along_kt",
        "apparent_air_along_kt",
        "true_ground_kt",
        "true_air_kt",
    )
    ax = f.add_axes([0.095, 0.625, 0.87, 0.17])
    ax.set_title("Actual speed of the simulated source  ·  knots", fontsize=12)
    for y, c, name in [(real, GROUND, "Ground speed"), (real_air, AIR, "Airspeed")]:
        ax.plot(t, y, lw=2.2, color=c)
        ax.text(
            965, np.interp(965, t, y) + 11, name, ha="right", color=c, weight="bold", fontsize=10
        )
    time_axis(ax, w)
    ax.set_yticks([0, 100, 180])
    ax.set_ylim(-10, 237)
    ax = f.add_axes([0.095, 0.187, 0.87, 0.315])
    ax.set_title("Reconstructed velocity along the nearby line  ·  knots", fontsize=12)
    cg, ca = columns(chord, "apparent_ground_along_kt", "apparent_air_along_kt")
    for y, flat, c, k, txt in [(g, cg, GROUND, "ground", "Ground"), (a, ca, AIR, "air", "Air")]:
        ax.plot(t, y, lw=2.3, color=c)
        ax.plot(t, flat, ls="--", lw=1.7, color=c)
        at = s["controls"]["turn"][k][0]
        mark(ax, at, f"{txt}  {at:.1f}", c, 30, -37)
    time_axis(ax, w, True)
    ax.set_ylim(-220, 270)
    ax.set_yticks([-150, -75, 0, 75, 150, 225])
    label(
        f,
        0.095,
        0.067,
        "Solid lines use the turning observer. Dashed lines straighten that route between the same endpoints. Both stops disappear.",
        10,
    )
    label(
        f,
        0.095,
        0.035,
        "The shaded windows come from the Gimbal video. The simulation tests the geometry and supplies no image rotation.",
        10,
    )
    return f


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    s = json.loads((SAVED / "summary.json").read_text())
    w = [s["windows"][i] for i in (0, 2)]
    for title, draw in [
        ("pair-timing", timeline),
        ("pair-bump", first_bump),
        ("pair-selection", selection),
        ("pair-control", control_plot),
    ]:
        fig = draw(s, w)
        fig.savefig(args.out / (title + ".png"), dpi=160)
        plt.close(fig)


if __name__ == "__main__":
    main()
