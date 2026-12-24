"""Plot measured values in the two screen comparisons."""

from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = Path(__file__).resolve().parent
a = np.genfromtxt(d / "gaps.csv", names=True, delimiter=",")
g = a[a["offset"] == 36]
h = np.genfromtxt(d.parent / "arms-video.csv", names=True, delimiter=",")[:1031]
fig, axes = plt.subplots(2, 1, figsize=(10.7, 6.2), sharex=True, facecolor="#0b1b2a")
fig.subplots_adjust(left=0.105, right=0.955, top=0.8, bottom=0.14, hspace=0.54)
sky, gold, light = "#74e2d0", "#ffc27d", "#e3effa"
fig.text(
    0.055, 0.92, "Two distances to check in the flyout", color=light, fontsize=20, weight="bold"
)
fig.text(0.056, 0.86, "Navy recording", color=sky, fontsize=14, weight="bold")
fig.text(0.272, 0.86, "Steady turn with measured offsets", color=gold, fontsize=14, weight="bold")
for ax, title in zip(
    axes,
    [
        "Target center to visible cloud edge   ·   80% contrast, 36 pixels either side",
        "Horizon line above the circle   ·   perpendicular distance",
    ],
):
    ax.set_facecolor("#0b1b2a")
    ax.tick_params(colors=light)
    ax.grid(alpha=0.2)
    ax.set_ylabel("Pixels", color=light)
    ax.set_title(title, loc="left", color=light, fontsize=12, pad=6)
    ax.set_xlim(0, 1030)
    for spine in ax.spines.values():
        spine.set_visible(False)
axes[0].plot(g["frame"], g["navy80"], color=sky, lw=1.4)
axes[0].plot(g["frame"], g["model80"], color=gold, lw=1.3)
axes[1].plot(h["wmv_zero"], np.where(h["accepted"], h["raw_offset"], np.nan), color=sky, lw=1)
axes[1].axhline(0, color=gold, lw=1.4)
for i in (867, 924):
    axes[1].scatter(i, h["raw_offset"][i], s=33, facecolor=sky, edgecolor="white", zorder=4)
axes[1].set_xlabel("Navy frame, starting at 0", color=light)
fig.savefig(d / "gaps.png", dpi=130)
