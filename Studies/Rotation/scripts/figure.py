"""Draw the displayed axis from the supplied frame table. Optional Matplotlib dependency."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
INK = "#162c42"
GRAY = "#4d6375"
PURPLE = "#684195"
GREEN = "#006d63"
ORANGE = "#a03e12"


def plot(out):
    with (ROOT/"results/axis.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    data = json.loads((ROOT/"results/summary.json").read_text())
    def column(key):
        return np.array([float(r[key] or "nan") for r in rows])
    frames, raw, smooth = map(column, ("paper_label","angle_deg","median5_deg"))
    primary = data["runs"][0]
    spans = data["windows_one_based_inclusive"]
    switch, = frames[np.isnan(raw)]
    early_end = spans["twenty_seconds"][1]
    plt.rcParams.update({"font.size":12,"text.color":INK,"ytick.color":GRAY,"xtick.color":GRAY,
                         "axes.labelcolor":INK,"axes.spines.top":False,"axes.spines.right":False,
                         "axes.spines.left":False,"axes.edgecolor":"#bac8d4"})
    fig,(top,detail) = plt.subplots(2,1,figsize=(11,8),gridspec_kw={"height_ratios":[1.22,1]})
    fig.subplots_adjust(left=.09,right=.95,bottom=.17,top=.794,hspace=.55)
    fig.text(.055,.939,"How the patch turns in the released picture",weight="bold",size=20)
    fig.text(.055,.886,"Long-axis angle from horizontal   ·   positive clockwise   ·   first picture = 1",size=13)
    for ax,end in ((top,frames[-1]), (detail,early_end)):
        ax.set_xlim(1,end)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos: f"{y:g}°".replace("-", "−")))
        ax.grid(axis="y",color="#d9e1e7",lw=.8)
        ax.tick_params(length=0,pad=7)
        ax.axvline(switch,color=ORANGE,ls="--",lw=1.4)
        ax.text(switch,1.045,f"Display changes at {switch:.0f}",color=ORANGE,ha="center",
                transform=ax.get_xaxis_transform(),size=10.5)
    top.set_title("A    Full recording",loc="left",size=14,pad=12,weight="bold")
    top.plot(frames,raw,lw=1,color="#aabcc6")
    top.plot(frames,smooth,color=PURPLE,lw=2.2)
    top.set_xticks([1,200,400,600,800,frames[-1]])
    top.set_yticks([-60,-30,0,30,60])
    top.set_ylim(-80,80)
    for key in ["first","second","third","fourth"]:
        f = primary[key]["f50"]
        top.scatter(f,smooth[f-1],s=72,facecolor=GREEN,edgecolor="white",lw=1.2,zorder=4)
        top.text(f,1.045,f"{f}",color=GREEN,ha="center",weight="bold",
                 transform=top.get_xaxis_transform(),size=11)
        top.plot([f,f],[69,smooth[f-1]],color=GREEN,linestyle=":",lw=1.2,zorder=1)
    detail.set_title("B    Early change, enlarged scale",loc="left",size=14,pad=12,weight="bold")
    detail.set_ylim(44,54)
    detail.set_yticks([44,46,48,50,52,54])
    detail.set_xticks([1,100,200,300,400,500,600])
    keep = frames<=early_end
    detail.scatter(frames[keep],raw[keep],s=10,c="#aabcc6")
    detail.plot(frames[keep],smooth[keep],color=PURPLE,lw=1.55)
    for key,side,y in (("early","left",44.7),("twenty_seconds","right",44.7)):
        x0,x1 = spans[key]
        v = primary["angle_deg"][key]
        detail.plot([x0,x1],[v,v],lw=4,color=GREEN,solid_capstyle="butt")
        detail.text(x0 if side=="left" else x1,y,f"{v:.2f}°",color=GREEN,weight="bold",va="center",ha=side)
    detail.set_xlabel("Picture number",labelpad=9,weight="bold")
    fig.text(.05,.052,"Gray shows single pictures. Purple shows a five-picture median. Green dots mark the four halfway crossings.",fontsize=10.5)
    fig.text(.05,.023,"Green bars show the median angles in the two early windows. The mixed picture at the polarity change is omitted.",fontsize=10.5,color=GRAY)
    out.mkdir(exist_ok=True,parents=True)
    fig.savefig(out/"axis.png",dpi=150)
    plt.close(fig)
    print("Transition",switch,"Early sample",spans["early"],spans["twenty_seconds"])
    print("Median angles",primary["angle_deg"])
    print("Halfway labels",*[primary[k]["f50"] for k in ["first","second","third","fourth"]])


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=ROOT/"out")
    plot(p.parse_args().out)
