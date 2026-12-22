"""Draw the comparison from the saved tables. No model fit or video decoding."""
import argparse
import csv
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
ink, gray, plum, teal, rust, band = "#172c40", "#526374", "#684195", "#006d63", "#ad451c", "#fbebc9"


def figure(out):
    meta = json.loads((ROOT/"timing/results/model.json").read_text())
    comparison = json.loads((ROOT/"results/comparison.json").read_text())
    with (ROOT/"data/axis.csv").open() as stream:
        angle = {int(row["paper_label"]):float(row["angle_deg"]) for row in csv.DictReader(stream)
                 if row["angle_deg"]}
    with (ROOT/"timing/results/model.csv").open() as stream:
        data = list(csv.DictReader(stream))
    m = meta["air_minimum"]
    moment = comparison["image"]["runs"][0]
    a, b = moment["before_deg"], moment["after_deg"]
    l, c = m["plotted_label"], int(m["mean_center"])
    start, end = meta["shaded_band"]
    left, right = start-31, comparison["image"]["after"][1]
    pct = [100*moment[k] for k in ("fraction_at_label","fraction_at_center")]
    frames = list(range(left, right+1))
    delta = [100*(statistics.median(angle[f+i] for i in range(-2,3))-a)/(b-a) for f in frames]
    plt.rcParams.update({"font.size":12, "text.color":ink, "ytick.color":gray, "xtick.color":gray,
                         "axes.labelcolor":ink, "axes.spines.top":False, "axes.spines.right":False,
                         "axes.spines.left":False, "axes.edgecolor":"#c4cdd3"})
    fig,(ax,sp) = plt.subplots(2,1,figsize=(11.4,8.2), sharex=True)
    fig.subplots_adjust(left=.1,right=.964,bottom=.174,top=.79,hspace=.45)
    fig.text(.06,.942,"How close is the timing match in Figure 7?",weight="bold",size=21)
    fig.text(.06,.894,f"Figure 7 shades frames {start}–{end} for the long rotation. The lowest mean covers {m['mean_start']}–{m['mean_end']}.",size=13)
    for p in (ax,sp):
        p.set_xlim(left,right)
        p.axvspan(start,end,color=band,zorder=0)
        p.grid(axis="y",color="#d5dde2",lw=.75)
        p.tick_params(length=0,pad=8)
        for x,color in [(l,rust),(c,teal)]:
            p.axvline(x,color=color,lw=1.4,linestyle=(0,(2,2)),zorder=1)
    ax.set_title("A    Estimated rotation",loc="left",pad=14,weight="bold",size=14)
    ax.plot(frames,delta,color=plum,lw=2.7)
    ax.set_yticks([0,25,50,75,100])
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_ylim(-10,115)
    for x,y,color in [(l,pct[0],rust),(c,pct[1],teal)]:
        ax.scatter(x,y,s=85,facecolor=color,edgecolor="white",lw=1.5,zorder=5)
        ax.text(x,1.077,f"{x}   ·   {y:.0f}%",ha="center",transform=ax.get_xaxis_transform(),color=color,weight="bold",size=13)
    sp.set_title("B    Horizontal airspeed in the 8 NM model",loc="left",pad=15,weight="bold",size=14)
    for key, color, label, ls in [("label",rust,"As plotted","--"),("mean_center",teal,"Centered","-")]:
        sp.plot([float(r[key]) for r in data],[float(r["mean_air_kt"]) for r in data],
                color=color,label=label,linestyle=ls,lw=2.6)
    sp.scatter([float(r["midpoint"]) for r in data[2:]],[float(r["air_kt"]) for r in data[2:]],
               s=28,color=gray,marker="D",label="10-frame speed",zorder=4)
    for x,color in [(l,rust),(c,teal)]:
        sp.scatter(x,m["mean_kt"],s=85,facecolor=color,edgecolor="white",lw=1.5,zorder=5)
    sp.legend(loc="upper right",bbox_to_anchor=(1.013,1.215),frameon=False,ncol=3,
              handlelength=2,columnspacing=1.2,fontsize=10.5)
    sp.set_xticks(list(range(left+10,right+1,20)))
    sp.set_ylim(24,86)
    sp.set_yticks([30,40,50,60,70,80],labels=[f"{k} kt" for k in range(30,81,10)])
    sp.set_xlabel("Model frame number   ·   first picture assigned to 1",labelpad=10,weight="bold")
    fig.text(.06,.054,f"Both circles on the speed graph represent the same {m['mean_kt']:.2f} kt average. Its center is {c-l} frames later ({(c-l)/meta['fps']:.2f} s).",size=11.5)
    fig.text(.06,.023,"Rotation is the change in the patch’s long axis between two holds. The model has no synchronized radar data.",size=10.8,color=gray)
    out.mkdir(exist_ok=True,parents=True)
    fig.savefig(out/"timing.png",dpi=155)
    plt.close(fig)
    print(f"100% = {b-a:.4f} degrees. Label {l}: {pct[0]:.3f}%. Center {c}: {pct[1]:.3f}%.")
    print("Air minimum:", m)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT/"out")
    figure(parser.parse_args().out)
