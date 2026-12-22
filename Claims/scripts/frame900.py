"""S05. Check the arm, image and model at the label in the frame 900 still."""
from pathlib import Path
import csv
import json
import subprocess
import numpy as np
from figure_samples import peaks as row_peaks
import sys
out = Path("out")
out.mkdir(exist_ok=True)
# Hand-read foreground labels. Several neighboring edit frames repeat or skip a number.
marks = [(143,848),(150,856),(162,868),(164,870),(170,876),(175,881),
         (180,886),(185,891),(189,895),(193,899),(194,900),(195,901),
         (199,904),(205,911),(210,915),(217,922),(220,925),(237,941)]
dec = np.genfromtxt("data/red-edit.csv",names=True,delimiter=",")
tri = np.genfromtxt("data/threeway.csv",names=True,delimiter=",")
event = json.loads(Path("data/checks.json").read_text())["Axis"]["late"][2]
a, middle, b = event["crossings"]
assert (a,middle,b) == (868,891,925)
rotation = 100 * (event["before"] + tri["screen_ccw_deg"]) / -event["change"]
native = {k:{} for k in ("projected","additive")}
with open("data/red-native.csv") as file:
    for row in csv.DictReader(file):
        native[row["method"]][int(row["label"])] = row


def save(name, rows):
    with (out / (name+".csv")).open("w") as file:
        w = csv.DictWriter(file,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: round(float(v),5) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})


# Frame 900, 2048 x 1164 still. Locate the red stripe and the two bright horizontal ridges.
stripe, peaks = row_peaks()
print("Frame 900 still. Red center",round(stripe,2),"arm peaks",peaks)

# These measurements are in the 1152 x 720 edit. No screenshot pixels enter the time series.
edit = []
for i, label in marks:
    subset = dec[np.abs(dec["edit_zero"]-i)<=3]
    assert len(subset)==7
    def median(k):
        return np.median(subset[k])
    edit.append(dict(label=label,edit_frame=i,seconds=median("seconds"),stripe_y=median("red_peak_y"),
        arms_y=median("arms_luma"),above_red=median("red_peak_y")-median("arms_luma"),
        above_red_green=median("red_peak_y")-median("arms_green"),patch_y=median("patch_y")))
save("frame900-edit",edit)
sig = []
for label in range(771, 961):
    i = label-1
    row = dict(label=label,wmv_zero=i,rotation_percent=rotation[i],
               leveled_turn_deg=tri["leveled_ccw_deg"][i]-tri["leveled_ccw_deg"][a-1],
               measured_rise_px=tri["rise_px"][i]-tri["rise_px"][a-1],
               model_ft=tri["model_gain_ft"][i]-tri["model_gain_ft"][a-1],
               ground_along_kt=tri["ground_along_kt"][i],air_along_kt=tri["air_along_kt"][i])
    for law, table in native.items():
        for name in ("center_up","arms_up","patch_up","ring_up","arms_relative_center"):
            row[law+"_"+name] = float(table[label][name])-float(table[a][name])
    sig.append(row)
save("frame900-native",sig)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

if sys.argv[1:] == ["--tables"]:
    sys.exit(0)

# Show the indicated labels directly. Apply one fixed vertical crop, following only in x.
examples = [868,881,891,900,925]
indices = [i for i,k in marks if k in examples]
clip = Path("local/Marik-red-line.mp4")
frames = subprocess.check_output(["ffmpeg","-v","error","-i",str(clip),"-vf",
    "select="+"+".join("eq(n\\,"+str(i)+")" for i in indices),
    "-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-"])
pictures = np.frombuffer(frames,np.uint8).reshape(len(indices),720,1152,3)
ink, muted, grid = "#162e40", "#476071", "#d9e2e8"
teal, orange, blue, plum, redline = "#00766c", "#ba560e", "#2853b2", "#824876", "#b32436"
plt.rcParams.update({"font.size":12,"text.color":ink,"axes.labelcolor":ink,
                    "xtick.color":muted,"ytick.color":muted,"font.family":"DejaVu Sans"})
fig = plt.figure(figsize=(14,11.45),facecolor="white")
fig.text(.043,.951,"What is already happening at frame 900?",fontsize=23,weight="bold")
fig.text(.043,.916,"Foreground of the supplied edit   •   Same vertical crop at all five labels   •   Red guide as supplied",fontsize=13,color=muted)
for j,(i,k) in enumerate(zip(indices,examples)):
    ax = fig.add_axes([.045+j*.184,.765,.176,.112])
    px = round(float(dec["patch_x"][dec["edit_zero"]==i][0]))
    ax.imshow(pictures[j,302:371,px-88:px+44],interpolation="nearest")
    ax.set_title(str(k),fontsize=13,weight="bold",color=redline if k==900 else ink,pad=4)
    ax.axis("off")
axes = fig.subplots(5,1,sharex=True,gridspec_kw=dict(left=.092,right=.76,top=.708,bottom=.122,hspace=.25))
tags = ["Arm ridge above red line","Rise at 900 vs. 868","Image rotation","Model altitude change","Model velocity along track"]
desc = ["Edited video  ·  px","WMV  ·  px and % of net rise","Screen axis  ·  %","8 NM example  ·  ft","8 NM example  ·  kt"]
x = np.array([r["label"] for r in sig])
def col(key):
    return np.array([r[key] for r in sig])
for p,(ax,title,unit) in enumerate(zip(axes,tags,desc)):
    ax.set_xlim(846,946)
    ax.axvspan(a,b,color="#fff1cf",zorder=-2)
    ax.axvline(900,ls=(0,(4,3)),lw=1.65,color=redline)
    ax.grid(axis="y",lw=.8,color=grid)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=6)
    ax.text(1.025,.85,title,transform=ax.transAxes,weight="bold",fontsize=12.2)
    ax.text(1.025,.62,unit,transform=ax.transAxes,fontsize=11.5,color=muted)
    for spine in ax.spines.values():
        spine.set_visible(False)
    if p in (1,3,4):
        ax.axhline(0,color="#869ba5",lw=1)
    def note(y,text,color):
        ax.text(1.025,y,text,transform=ax.transAxes,fontsize=11.7,color=color,weight="bold")
    if p==0:
        ax.plot([r["label"] for r in edit],[r["above_red"] for r in edit],color=plum,lw=2.2,
                marker="o",mec="white",ms=6)
        ax.set_ylim(0,6.8)
        ax.set_yticks([0,3,6])
        ax.axhline(0,color=redline,lw=2.3)
        ax.text(900,1.11,"900",ha="center",transform=ax.get_xaxis_transform(),weight="bold",color=redline)
        ax.text(868,1.11,"868   •   10% rotation",ha="center",transform=ax.get_xaxis_transform(),color="#865210",weight="bold")
        ax.text(925,1.11,"925   •   90% rotation",ha="center",transform=ax.get_xaxis_transform(),color="#865210",weight="bold")
        note(.31,"2.45 px by 891",plum)
        note(.08,"2.97 px by 900",plum)
    if p==1:
        for key,clr,ls in [("arms_up",plum,"-"),("center_up",ink,"--"),("patch_up",teal,"-")]:
            ax.plot(x,col("projected_"+key),lw=2.15,color=clr,ls=ls)
        ax.set_ylim(-1.35,6.7)
        ax.set_yticks([0,3,6])
        note(.38,"Arms    +3.23   (60%)",plum)
        note(.16,"Center  +2.40   (80%)",ink)
        note(-.06,"Patch   +1.86   (71%)",teal)
    if p==2:
        ax.plot(x,col("rotation_percent"),color=blue,lw=2.4)
        ax.set_yticks([0,50,100])
        note(.25,"60% complete at 900",blue)
    if p==3:
        ax.plot(x,col("model_ft"),color=orange,lw=2.45)
        ax.set_ylim(-18,62)
        ax.set_yticks([0,25,50])
        note(.25,"+21.4 ft by 900",orange)
    if p==4:
        for key,clr in [("ground",ink),("air",orange)]:
            ax.plot(x,col(key+"_along_kt"),color=clr,lw=2.4)
        ax.axvline(941,ls=":",color=ink,lw=1.2)
        ax.set_yticks([-100,0,50])
        note(.34,"Air    +12.6 at 900",orange)
        note(.08,"Ground   −103.3",ink)
        ax.set_xticks([850,860,868,880,891,900,910,925,941])
        ax.set_xlabel("Frame label  (first picture = 1)",labelpad=7)
fig.text(.046,.048,"Gold marks the long rotation. Displacements are measured from 868. The ground track reversed earlier, near 771.",fontsize=11.5,color=muted)
fig.text(.046,.021,"Camera center is a cloud-relative estimate. Model heights and velocities are computed. The frame alignment is approximate.",fontsize=11.5,color=muted)
fig.savefig(out/"Frame900.png",dpi=155)
plt.close(fig)
