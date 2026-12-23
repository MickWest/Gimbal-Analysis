"""Render one unmodified cloud fit and its apparent stops. Run in Claims/."""

from pathlib import Path
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    data = Path("data")
    stats = json.loads((data / "cloud-stops.json").read_text())["cases"]["omitted"]
    tracks = np.genfromtxt(data / "cloud-stop-paths.csv", delimiter=",", names=True)
    speeds = np.genfromtxt(
        data / "cloud-stops.csv", delimiter=",", names=True, dtype=None, encoding="utf8"
    )
    speeds = speeds[speeds["case"] == "omitted"]
    ink, gray, green, purple, gold = "#152F45", "#48637B", "#007669", "#7355ad", "#ffdf99"
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": ink,
            "axes.labelcolor": gray,
            "axes.edgecolor": "#c8d5df",
            "xtick.color": gray,
            "ytick.color": gray,
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            "xtick.major.pad": 8,
            "ytick.major.pad": 7,
            "axes.titlelocation": "left",
            "axes.titleweight": "bold",
            "axes.titlepad": 10,
            "axes.titlecolor": ink,
        }
    )
    fig = plt.figure(figsize=(12, 8.3))
    fig.text(
        0.07,
        0.944,
        "The cloud fit depends on roll. The two stop times stay the same.",
        weight="bold",
        fontsize=18,
    )
    fig.text(
        0.07,
        0.900,
        f"For the same {stats['far_start_nm']:.2f} NM flight, vertical RMS error is {stats['without_roll_rms_px'][1]:.2f} px "
        f"with the original leveling and {stats['rms_px'][1]:.2f} px with six fitted roll values.",
        color=gray,
    )
    left = fig.add_axes([0.07, 0.59, 0.401, 0.215])
    right = fig.add_axes([0.562, 0.59, 0.401, 0.215])
    t = tracks["label"]
    for ax in (left, right):
        ax.grid(axis="y", color="#dce6eb", lw=0.75)
        ax.set_xlim(1, 1031)
        ax.set_xticks([1, 250, 500, 750, 1031])
        ax.set_xlabel("Frame label", labelpad=6)
        ax.axvspan(868, 925, lw=0, color=gold, alpha=0.55)
    left.set_title("Height in the image relative to clouds  ·  px")
    left.plot(t, tracks["up"], color=green, lw=2.2, label="Measured")
    left.plot(t, tracks["omitted_up"], color="#d2642c", lw=1.7, ls="--", label="Fitted roll")
    left.plot(
        t, tracks["no_roll_adjustment_up"], color=ink, lw=1.6, ls=":", label="Original leveling"
    )
    left.legend(frameon=False, loc="lower left", fontsize=9, handlelength=1.7)
    left.set_ylim(-57, 20)
    right.set_title("Error with fitted roll  ·  px")
    for key, c, title, rms in zip(
        ["left", "up"], [ink, green], ["Horizontal", "Vertical"], stats["rms_px"]
    ):
        right.plot(
            t,
            tracks["omitted_" + key] - tracks[key],
            color=c,
            lw=1.1,
            label=f"{title}   {rms:.2f} RMS",
        )
    right.set_ylim(-4.2, 5.8)
    right.set_yticks([-4, -2, 0, 2, 4])
    right.legend(frameon=False, ncol=2, loc="upper center", fontsize=9.5, columnspacing=1)
    ax = fig.add_axes([0.07, 0.188, 0.893, 0.25])
    ax.set_title("Velocity along the assumed nearby line  ·  knots")
    ax.grid(axis="y", color="#dce6eb", lw=0.75)
    ax.set_xlim(640, 1000)
    ax.set_ylim(-240, 260)
    ax.set_yticks([-200, -100, 0, 100, 200])
    ax.set_xlabel("Frame label", labelpad=6)
    ax.axhline(0, color=gray, lw=1)
    for a, b, title in [(718, 724, "First turn"), (868, 925, "Long rotation")]:
        ax.axvspan(a, b, color=gold, alpha=0.73, lw=0)
        ax.text((a + b) / 2, 221, title, ha="center", weight="bold", color="#895108", fontsize=10)
    for key, color, title in [("ground", green, "Ground"), ("air", purple, "Air")]:
        ax.plot(speeds["midpoint"], speeds[key + "_kt"], "o-", ms=3.5, lw=2, color=color)
        crossing = stats["ten_frame"][key][0]
        ax.plot(crossing, 0, "o", ms=9, color=color, mec="white", mew=1.5)
        ax.annotate(
            f"{title} near {crossing:.0f}",
            xy=(crossing, 0),
            xytext=(20, 13 if key == "ground" else 30),
            textcoords="offset points",
            weight="bold",
            color=color,
            fontsize=11,
            arrowprops=dict(arrowstyle="-", color=color, shrinkA=4, shrinkB=6),
        )
    fig.text(
        0.07,
        0.068,
        "The fit uses the cloud motion being tested. Both roll choices give the same viewing directions for this particular flight.",
        color=gray,
        fontsize=10,
    )
    fig.text(
        0.07,
        0.038,
        f"In the lower panel, the wind-aligned path starts at {stats['near_start_nm']:.2f} NM. Dots span ten frames. Shading marks image turns. The jet never stops.",
        color=gray,
        fontsize=10,
    )
    path = Path("out/CloudStops.png")
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
