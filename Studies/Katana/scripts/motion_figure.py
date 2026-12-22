"""Draw per-frame directions and two examples of tracked patches."""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from extract import ROOT, decode
from local_motion import CLOUD, fit
from matplotlib.lines import Line2D

INK, TEXT, GRID = "#f6f8ff", "#b6cadb", "#2d4358"
BG, PAPER = "#0c1622", "#101f2e"
CYAN, ORANGE, GOLD, BLUE = "#5de4dc", "#ff966a", "#ffda77", "#b89dfa"
plt.rcParams.update(
    {
        "figure.facecolor": BG,
        "axes.facecolor": PAPER,
        "text.color": INK,
        "axes.labelcolor": TEXT,
        "axes.edgecolor": GRID,
        "xtick.color": TEXT,
        "ytick.color": TEXT,
        "font.size": 11,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def key(color, label, style="-", marker=None):
    return Line2D(
        [], [], lw=2.4, color=color, label=label, ls=style, marker=marker, markersize=6
    )


def tidy(ax):
    ax.set_axisbelow(True)
    ax.grid(color=GRID, linewidth=0.7)
    ax.tick_params(length=0, pad=7)


def series(m, out):
    fig = plt.figure(figsize=(13, 8.9))
    grid = fig.add_gridspec(
        3,
        2,
        height_ratios=[1.4, 1, 1],
        width_ratios=[2.65, 1],
        left=0.075,
        right=0.969,
        top=0.837,
        bottom=0.111,
        hspace=0.62,
        wspace=0.17,
    )
    fig.text(
        0.04,
        0.95,
        "GIMBAL   /   Which way do the cloud patches move?",
        fontsize=19,
        weight="bold",
    )
    fig.legend(
        handles=[
            key(CYAN, "Tracked motion"),
            key(GOLD, "Streak direction", "", "o"),
            key(BLUE, "Projected up", "--"),
            key(ORANGE, "Bank + pitch"),
        ],
        loc="upper left",
        bbox_to_anchor=(0.032, 0.93),
        ncol=4,
        frameon=False,
        fontsize=12,
    )
    f = m["frame"]
    for j, (lo, hi, ticks) in enumerate(
        [(0, 899, np.arange(0, 900, 100)), (900, 1030, [900, 930, 960, 990, 1030])]
    ):
        ax = fig.add_subplot(grid[0, j])
        tidy(ax)
        ax.set_title(
            "Direction clockwise from right (°)"
            if not j
            else "Last 131 frames  ·  wider scale",
            pad=10,
        )
        ax.scatter(f, m["streak_deg"], s=7, color=GOLD, alpha=0.66, edgecolors="none")
        ax.plot(f, m["additive_deg"], color=ORANGE, lw=1.95)
        ax.plot(f, m["cloud_deg"], color=CYAN, lw=1.5)
        ax.plot(f, m["projected_deg"], color=BLUE, ls="--", lw=2)
        ax.set(
            xticks=ticks,
            xlim=(lo, hi),
            ylim=(10, 48) if not j else (0, 180),
            yticks=[10, 20, 30, 40] if not j else [0, 45, 90, 135, 180],
        )
        if j:
            ax.axhline(90, color=TEXT, lw=0.8, ls=":")
            ax.text(908, 142, "Leftward\n998–1005", fontsize=11, color=CYAN)
        else:
            ax.axvline(500, color=TEXT, ls=":", lw=1)
            ax.text(510, 13, "Frame 500", color=TEXT)
    for row, field, title, first, second in [
        (1, "turn_deg", "Fitted turn across each window (°)", CYAN, ORANGE),
        (2, "velocity", "Motion at the cloud window’s center (px/frame)", CYAN, GOLD),
    ]:
        ax = fig.add_subplot(grid[row, :])
        tidy(ax)
        ax.set_title(title, pad=11)
        if field == "velocity":
            ax.plot(f, m["cloud_vx"], color=first, lw=1.5)
            ax.plot(f, m["cloud_vy"], color=second, lw=1.5)
            labels = ["Rightward", "Downward"]
            ax.set_xlabel("Frame number", labelpad=6)
        else:
            ax.plot(f, m["uncut_turn_deg"], color=second, lw=1.1, alpha=0.87)
            ax.plot(f, m["turn_deg"], color=first, lw=1.25)
            labels = ["After screening", "Before screening"]
        ax.axhline(0, color=TEXT, lw=0.8, ls=":")
        ax.set(xticks=np.arange(0, 1031, 100), xlim=(0, 1030))
        ax.legend(
            handles=[key(c, lab) for c, lab in zip([first, second], labels)],
            loc="lower right",
            bbox_to_anchor=(1, 1),
            frameon=False,
            ncol=2,
            borderpad=0.15,
        )
    fig.text(
        0.041,
        0.018,
        "Each frame uses endpoints up to five frames away. Positive turn is clockwise. The last two plots use the full timeline.",
        color=TEXT,
    )
    fig.savefig(out / "cloud-motion.png", dpi=140)
    plt.close(fig)


def examples(frames, m, tracks, out):
    fig = plt.figure(figsize=(13, 7.9))
    gs = fig.add_gridspec(
        2,
        2,
        width_ratios=[1.65, 1],
        left=0.035,
        right=0.972,
        bottom=0.137,
        top=0.79,
        hspace=0.44,
        wspace=0.16,
    )
    fig.text(
        0.035,
        0.941,
        "GIMBAL   /   Motion within the cloud layer",
        fontsize=19,
        weight="bold",
    )
    fig.text(
        0.035,
        0.89,
        "Arrows connect the two measured endpoints over 10 frames. The plots show each track’s vertical displacement.",
        color=TEXT,
        fontsize=12,
    )
    for row, i in enumerate([840, 920]):
        t = tracks[tracks["frame"] == i]
        valid = t["kept"].astype(bool)
        p, a, b = [
            np.column_stack([t["x" + s], t["y" + s]]) for s in ("", "_start", "_end")
        ]
        d = b - a
        ax = fig.add_subplot(gs[row, 0])
        ax.imshow(
            frames[i][268:400, 110:468],
            cmap="gray",
            vmin=0,
            vmax=125,
            extent=[109.5, 467.5, 399.5, 267.5],
            interpolation="nearest",
        )
        ax.set_axis_off()
        ax.set_title(
            f"Frame {i}   /   {i - 5} to {i + 5}      ·      {valid.sum()} of {len(t)} tracks kept",
            pad=9,
        )
        plot = fig.add_subplot(gs[row, 1])
        tidy(plot)
        plot.set(
            xlim=(110, 468),
            xticks=[150, 250, 350, 450],
            yticks=[0, 5, 10, 15, 20],
            ylim=(-3, 22),
        )
        plot.set_title("Pixels down vs. central frame x (px)", pad=9)
        for flag, color in [(False, ORANGE), (True, CYAN)]:
            g = valid == flag
            ax.quiver(
                *a[g].T,
                *d[g].T,
                angles="xy",
                scale_units="xy",
                scale=1,
                color=color,
                width=0.0031,
                headwidth=3.6,
                headlength=4,
                minlength=2.4,
            )
            plot.scatter(
                p[g, 0], d[g, 1], color=color, s=14, edgecolors="none", alpha=0.8
            )
        # Evaluate the full 2-D transform at one common y to show its slope.
        for mask, color, style, name in [
            (np.ones_like(valid), ORANGE, "--", "uncut_turn_deg"),
            (valid, INK, "-", "turn_deg"),
        ]:
            x = np.array([p[mask, 0].min(), p[mask, 0].max()])
            turn, field = fit(
                p[mask], a[mask], b[mask], np.column_stack([x, np.full(2, CLOUD[1])])
            )
            np.testing.assert_allclose(turn, m[name][i], atol=0.0001)
            plot.plot(x, field["rigid"][:, 1], color=color, ls=style, lw=1.8)
        plot.text(
            0.04,
            0.875,
            f"Turn    All {m['uncut_turn_deg'][i]:+.2f}°     Kept {m['turn_deg'][i]:+.2f}°",
            transform=plot.transAxes,
            weight="bold",
            bbox={"fc": PAPER, "ec": "none", "alpha": 0.88, "pad": 3},
        )
    fig.legend(
        handles=[
            key(CYAN, "Kept track", "", "o"),
            key(ORANGE, "Excluded track", "", "o"),
            key(INK, "Fit to kept tracks"),
            key(ORANGE, "Fit to all candidates", "--"),
        ],
        loc="lower left",
        bbox_to_anchor=(0.026, 0.041),
        frameon=False,
        ncol=4,
        fontsize=11,
    )
    fig.text(
        0.035,
        0.018,
        "Contrast increased. Short motions appear as dots. Lines show fitted vertical displacement at y = 335.5 px.",
        color=TEXT,
    )
    fig.savefig(out / "local-tracks.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", action="store_true", help="Read tables in out/")
    args = parser.parse_args()
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    data = out if args.fresh else ROOT / "results"
    m, t = [
        np.genfromtxt(data / name, delimiter=",", names=True)
        for name in ("local_motion.csv", "local_tracks.csv")
    ]
    assert len(m) == 1031 and m["cloud_deg"].min() >= 0 and m["cloud_deg"].max() <= 180
    assert m["cloud_deg"][:900].min() >= 10 and m["cloud_deg"][:900].max() <= 48
    series(m, out)
    examples(decode(), m, t, out)
