"""Plot the two camera trials from the saved panorama registrations."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
with (here / "drops.csv").open() as stream:
    samples = list(csv.DictReader(stream))
x = [int(row["frame"]) for row in samples]
assert x == list(range(0, 1031, 5))
fig, axes = plt.subplots(2, figsize=(10.6, 7.2), sharex=True, facecolor="#0b1b2a")
fig.subplots_adjust(left=.08, right=.955, top=.78, bottom=.115, hspace=.36)
fig.text(.05, .936, "How far down does the frame center move?", fontsize=20, weight="bold", color="white")
fig.text(.05, .884, "Drop since frame 0 in pixels    /    Projected aircraft up    /    428 pixels per 0.35°", fontsize=13, color="#b8cede")
for ax, flight, name in zip(axes, ("Turn50", "Level50"), ("Steady right turn", "Variable right turn")):
    ax.set_title(name+"   ·   50 NM", loc="left", color="white", fontsize=13, weight="bold", pad=9)
    ax.set_facecolor("#0b1b2a")
    for key, label, color, style in [
        ("navy", "Navy video", "#f5f9ff", "-"), ("sweep", "Fixed depression", "#5de4d9", "--"),
        (flight+"-follow", "Track center", "#ffbc63", "-"), (flight+"-bumps", "Track + bumps", "#ff83b8", ":")
    ]:
        y = [float(row[key+"_px"]) for row in samples]
        ax.plot(x, y, style, lw=2.9 if key=="navy" else 2.1, color=color, label=label)
    ax.set(yticks=[0,20,40,60], ylim=(62,-3), xticks=[0,200,400,600,800,1030], xlim=(0,1030))
    ax.grid(color="#294054")
    ax.axvline(600, color="#b8cede", linestyle="--", linewidth=1)
    ax.tick_params(colors="#b8cede", labelsize=12, length=0, pad=7)
    for spine in ax.spines.values():
        spine.set_visible(False)
axes[1].set_xlabel("WMV frame", color="#b8cede", fontsize=12, labelpad=10)
axes[0].legend(ncol=4, loc="lower center", bbox_to_anchor=(.49,1.115), frameon=False,
               fontsize=12, labelcolor="white", columnspacing=1.8)
fig.savefig(here/"drops.png",dpi=145)
