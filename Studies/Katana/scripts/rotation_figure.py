"""Show how three choices differ in relative turn, absolute direction and net drop."""

import os

import numpy as np


def draw(out):
    os.environ.setdefault("MPLCONFIGDIR", str(out / ".mpl"))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FormatStrFormatter

    d = np.genfromtxt(out / "orientation.csv", names=True, delimiter=",")
    f = d["frame"]
    blue = "#235584"
    red = "#af4821"
    green = "#00745f"
    ink = "#1c3342"
    with plt.rc_context(
        {
            "font.size": 12,
            "text.color": ink,
            "axes.labelcolor": ink,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    ):
        fig, axes = plt.subplots(3, 1, figsize=(12.2, 10.4), layout="constrained")
        for ax in axes:
            ax.grid(color="#dae3ea", lw=0.7)
            ax.set_axisbelow(True)
            ax.set_xlim(0, 1210)
            ax.set_xticks([0, 200, 400, 600, 800, 1030])
            ax.axvline(1030, color="#b5c6ce", lw=0.8)
            ax.tick_params(colors=ink)

        def line(ax, series, color, fmt, style="-", offset=0):
            ax.plot(f, series, color=color, lw=2.3, ls=style)
            ax.scatter(1030, series[-1], s=36, color=color, zorder=4, edgecolor="white")
            ax.annotate(
                fmt.format(series[-1]),
                (1030, series[-1]),
                xytext=(8, offset),
                textcoords="offset points",
                va="center",
                color=color,
                weight="bold",
            )

        a, b, c = axes
        a.set_title(
            "1   Change in applied rotation since the first frame",
            loc="left",
            pad=10,
            weight="bold",
        )
        a.set_ylabel("Clockwise degrees")
        line(a, d["free_change_deg"], blue, "{:+.2f}°")
        for key, col, style in [("additive", red, "-"), ("projected", green, "--")]:
            t = d[key + "_deg"]
            line(a, t - t[0], col, "{:+.2f}°", style)
        a.legend(
            a.lines[1:],
            ["Free cloud fit", "Bank + pitch", "Projected up"],
            loc="lower left",
            ncol=3,
            fontsize=10,
            framealpha=0.95,
        )
        a.set_ylim(-46, 4)
        b.set_title(
            "2   Cloud streaks in single frames and the predicted horizon",
            loc="left",
            pad=10,
            weight="bold",
        )
        b.set_ylabel("Clockwise degrees")
        b.scatter(
            f,
            d["texture_base"],
            s=16,
            c="#5c6877",
            alpha=0.58,
            label="Streak direction",
        )
        b.plot(f, -d["additive_deg"], color=red, lw=2.2, label="Bank + pitch")
        b.plot(
            f, -d["projected_deg"], color=green, ls="--", lw=2.2, label="Projected up"
        )
        b.legend(loc="upper left", ncol=3, fontsize=10)
        b.text(
            1142,
            24,
            "Streaks may\nbe tilted",
            ha="center",
            va="center",
            fontsize=10,
            color="#536574",
        )
        c.set_title(
            "3   Apparent drop with the same cloud matches, two leveling rules",
            loc="left",
            pad=10,
            weight="bold",
        )
        c.set_ylabel("Degrees down from start")
        c.set_xlabel("Video frame")
        c.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
        c.invert_yaxis()
        line(c, d["additive_drop_deg"], red, "{:.4f}°")
        line(c, d["projected_drop_deg"], green, "{:.4f}°", "--")
        c.legend(
            c.lines[1:],
            ["Bank + pitch", "Projected up"],
            ncol=2,
            loc="center right",
            fontsize=10,
        )
        fig.savefig(out / "rotation.png", dpi=135, bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    from pathlib import Path

    draw(Path(__file__).resolve().parents[1] / "out")
