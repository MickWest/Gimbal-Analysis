"""S04. Compare the centroid, image axis and Fig. 6 velocities without refitting or lag search."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter

out = Path("out")
out.mkdir(exist_ok=True)
dt = 1001 / 30000
deg = np.pi / 180


def table(name):
    return np.genfromtxt("data/" + name + ".csv", names=True, delimiter=",")


def med(arr):
    return median_filter(arr, 5, mode="nearest")


def bearing(angle):
    return np.array([np.sin(angle * deg), np.cos(angle * deg), 0.])


def unit(v):
    return v / np.linalg.norm(v, axis=1)[:, None]


def dot(a, b):
    return np.sum(a * b, axis=1)


def save(name, records):
    with (out / (name + ".csv")).open("w") as handle:
        w = csv.DictWriter(handle, fieldnames=records[0], lineterminator="\n")
        w.writeheader()
        for row in records:
            w.writerow({k: round(float(v), 5) if isinstance(v, (float, np.floating))
                        and np.isfinite(v) else ("" if isinstance(v, (float, np.floating)) else v)
                        for k, v in row.items()})


# Observations only. The S03 fitted tracks and roll adjustments play no role.
obs = table("straight-paths")
ax = table("axis")
frame = np.arange(len(obs))
assert np.array_equal(frame, obs["frame"]) and np.array_equal(frame, ax["frame_zero"])
with open("data/orientation_paths.csv") as handle:
    poses = [p for p in csv.DictReader(handle) if p["method"] == "projected"]
roll = -np.interp(frame, [float(p["frame"]) for p in poses], [float(p["rotation_deg"]) for p in poses])
screen = med(-ax["angle_deg"])
level = med(roll - ax["angle_deg"])
raw = obs["up"]
height = med(raw)
low = int(height.argmin())
rise = height - height[low]
checks = json.loads(Path("data/checks.json").read_text())
events = [np.array(e["crossings"])-1 for e in checks["Axis"]["late"]]
start, mid, end = events[2]
assert (start, mid, end) == (867, 890, 924)
ground_zero, air_zero = [int(checks["Track"]["timing"][k]["along_zero_bracket"][0])-1
                         for k in ("ground", "air")]

# Ten-frame velocity intervals, in the original reconstruction's 30 Hz convention.
# Label 1 provisionally corresponds to WMV 0. No model velocity outside these midpoints.
model = table("model")[2:]
track = table("figure6-tracks")[1:]
f = model["midpoint"].astype(int)-1
assert np.all(track["frame"][:-1] == model["start"]) and np.all(track["frame"][1:] == model["end"])
xyz = lambda name: np.column_stack([track[name+"_"+k+"_nm"] for k in "xyz"])
pos = xyz("object")
ray = pos - xyz("jet")
view = unit(ray[:-1] + ray[1:])
right = unit(np.cross(view, [0., 0., 1.]))
up = np.cross(right, view)
ground = np.diff(pos, axis=0) * 10800
air = ground + 120 * bearing(-35)
line = bearing(-20)
for vec, key, crossing in [(ground, "ground", ground_zero), (air, "air", air_zero)]:
    assert np.max(np.abs(vec @ line - model[key+"_along_kt"])) < 0.0001
    assert np.max(np.abs(np.linalg.norm(vec[:, :2], axis=1) - model[key+"_kt"])) < 0.0001
    assert list(f[np.where(np.diff(np.sign(vec @ line)))[0]] + 5) == [crossing]


def project(v):
    # Project the absolute travel direction, as for a hypothetical velocity-aligned rod.
    # The observer defines the viewing direction. Subtracting its velocity would test image flow.
    return np.unwrap(np.arctan2(dot(v, up), dot(v, right))) / deg


def interpolate(v):
    return np.interp(frame, f, v, left=np.nan, right=np.nan)


pg = interpolate(project(ground))
pa = interpolate(project(air))
ground_angle = interpolate(np.arctan2(ground[:, 2], ground @ line) / deg)
air_heading = interpolate(np.arctan2(air @ bearing(-110), air @ line) / deg)
velocity30 = np.column_stack([np.convolve(col, np.ones(3)/3, "valid") for col in air.T])
pa30 = interpolate(project(np.vstack((air[0], velocity30, air[-1]))))
pa30[(frame < f[1]) | (frame > f[-2])] = np.nan
h = table("figure6-height")
alt = np.interp(frame, h["frame"]-1, h["model_gain_ft"])
series = dict(up_px=raw, rise_px=rise, screen_ccw_deg=screen, leveled_ccw_deg=level,
              projected_air_ccw_deg=pa, projected_ground_ccw_deg=pg,
              ground_along_kt=interpolate(ground @ line), air_along_kt=interpolate(air @ line),
              ground_path_deg=ground_angle, air_heading_left_deg=air_heading,
              horizontal_airspeed_kt=interpolate(model["air_kt"]), model_gain_ft=alt,
              projected_air_30f_deg=pa30)
save("threeway", [dict(frame=i, seconds=i*dt, model_midpoint=int(i in f),
                       **{k: v[i] for k,v in series.items()}) for i in frame])
spans = {f"turn_{n+1}": (a,b) for n,(a,_,b) in enumerate(events)}
spans.update(to_turn=(low,start), ground_bracket=(765,775), ground_two_seconds=(740,800),
             before=(810,867), early=(867,890), late=(890,924), after=(924,981),
             air_bracket=(935,945), last_five=(880,1030), turn_end_to_finish=(924,1030))
save("threeway-changes", [dict(interval=name, first=i, last=j, seconds=(j-i)*dt,
                               **{k:v[j]-v[i] for k,v in series.items()}) for name,(i,j) in spans.items()])
records = []
for left, stop in [(0,1030),(680,1030),(680,970),(880,1030),(867,1030),(867,924),(880,975),(810,981)]:
    sample = f[(f>=left) & (f<=stop)]
    for key, predicted in [("air",pa),("ground",pg)]:
        data = np.array([rise[sample],level[sample],predicted[sample]])
        for step in [0,10,30]:
            if len(sample) - step//10 < 4:
                continue
            n = step//10
            d = data[:,n:]-data[:,:-n] if n else data
            r = np.corrcoef(d)
            records.append(dict(start=left,end=stop,projection=key,difference_frames=step,
                        count=d.shape[1],rise_axis=r[0,1],rise_projection=r[0,2],axis_projection=r[1,2]))
save("threeway-correlation", records)
# All curves use the same time origin. The second scale is solely for pixels.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ink, muted, grid = "#152f43", "#476071", "#d9e2e8"
teal, orange, blue, plum = "#00766c", "#c65313", "#2853b2", "#824876"
plt.rcParams.update({"font.size":12, "text.color":ink, "axes.labelcolor":ink,
                     "xtick.color":muted, "ytick.color":muted, "font.family":"DejaVu Sans"})
t = frame * dt


def graph(wide):
    fig = plt.figure(figsize=(13.8, 7.75), facecolor="white")
    ax1 = fig.add_axes([.078,.195,.843,.56])
    ax2 = ax1.twinx()
    first = 630 if wide else start
    ref = low if wide else start
    last5 = t[-1]-5
    fig.text(.05,.922, "GIMBAL    /    THE NEARBY TRACK     •     " +
             ("WIDER VIEW" if wide else "FINAL 5.44 SECONDS"), color=muted, fontsize=12, weight="bold")
    fig.text(.05,.853, "When does the reconstructed path turn?" if wide else
             "The rise, the patch angle and the modeled turn", fontsize=23, weight="bold")
    ax1.set_xlim(t[first], t[-1])
    top = 200 if wide else 80
    ax1.set_ylim(-.055*top,top*1.04)
    ax2.set_ylim(-.055*top/20,top*1.04/20)
    ticks = np.arange(0,top+1,40 if wide else 20)
    ax1.set_yticks(ticks, [f"{i}°" for i in ticks])
    ax2.set_yticks(ticks/20, [f"{i/20:g} px" for i in ticks], color=teal)
    ax1.set_xticks(np.arange(22,35,1) if wide else np.arange(29,34.5,.5))
    for ax0 in [ax1,ax2]:
        for spine in ax0.spines.values():
            spine.set_visible(False)
        ax0.tick_params(length=0, pad=9)
    ax1.grid(axis="y", color=grid, lw=.9)
    ax1.set_axisbelow(True)
    ax1.set_xlabel("Elapsed time in the released video  (seconds)", labelpad=10, fontsize=12)
    def flag(x, label, fraction, color=muted, anchor="center"):
        ax1.axvline(x, color=color, lw=1, dashes=(3,4), alpha=.75)
        ax1.text(x, fraction, label, ha=anchor, va="top", transform=ax1.get_xaxis_transform(),
                 fontsize=10.8, weight="bold", color=color,
                 bbox=dict(boxstyle="round,pad=.21", fc="white", ec="none", alpha=.92))
    for n,(i,_,j) in enumerate(events):
        ax1.axvspan(t[i],t[j], color="#fff2d4" if n==2 else "#edf0f5",zorder=0)
        if n==2:
            ax1.text((t[i]+t[j])/2,.975,"Long rotation" if wide else "Long rotation   ·   28.93 – 30.83 s",
                     transform=ax1.get_xaxis_transform(),ha="center",va="top",weight="bold",color="#855613")
        elif not wide and n==3:
            flag(t[982],"Fourth turn",.255)
    if wide:
        flag(t[ground_zero],"Ground reversal\n25.69 s",.963,plum)
        flag(t[air_zero],"Along-track air velocity\nchanges sign",.227,orange)
    else:
        flag(last5,"5 s left",.855)
        flag(t[air_zero],"Along-track air velocity\nchanges sign",.355,orange)
    ha, = ax1.plot(t,level-level[ref],color=blue,lw=2.5,label="Patch angle, leveled")
    hb, = ax1.plot(t[f],pa[f]-pa[ref],color=orange,lw=2.4,marker="o",ms=5.5,mec="white",
                   label="Modeled air-relative direction")
    hc, = ax2.plot(t,rise-rise[ref],color=teal,lw=2.65,label="Rise against clouds  (right)")
    handles = [hc,ha,hb]
    if wide:
        hd, = ax1.plot(t[f],pg[f]-pg[ref],color=plum,lw=2,ls="--",
                       label="Modeled ground direction")
        handles.append(hd)
    fig.legend(handles=handles, loc="center", bbox_to_anchor=(.5,.8),frameon=False,
               ncol=len(handles),fontsize=11.0 if wide else 12.5,columnspacing=1.7)
    fig.text(.05,.064,("Changes from the low point at 21.79 s. Bands mark the four image rotations. " if wide else
             "Changes from frame 867. Shading marks the middle 80% of each image rotation. ")+
             "Angles use the leveled image plane.",fontsize=11.2,color=muted)
    fig.text(.05,.028,"Dots mark 10-frame model estimates. Pixel and degree scales are independent. "
             "No fitted roll correction or time shift.",fontsize=11.2,color=muted)
    fig.savefig(out / ("ThreeWayContext.png" if wide else "ThreeWay.png"),dpi=160)
    plt.close(fig)


graph(False)
graph(True)
def five_seconds():
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(13, 8.25))
    fig.subplots_adjust(left=.095, right=.955, top=.822, bottom=.165, hspace=.16)
    fig.text(.053, .923, "GIMBAL    /    LAST FIVE SECONDS", fontsize=12, color=muted, weight="bold")
    fig.text(.053, .863, "Apparent rise and angles in the leveled view", fontsize=22, weight="bold")
    for pane in axes:
        pane.set_xlim(t[-1]-5, t[-1])
        pane.set_axisbelow(True)
        pane.grid(axis="y", color=grid)
        for n,(i,_,j) in enumerate(events):
            pane.axvspan(t[i],t[j],color="#fff2d4" if n==2 else "#edf0f5",zorder=0)
        pane.axvline(t[air_zero], color=muted, lw=1, dashes=(4,4))
        pane.tick_params(length=0, pad=7)
        for spine in pane.spines.values():
            spine.set_visible(False)
    a,b,c = axes
    a.plot(t, raw-height[low], lw=1.15, color=teal, alpha=.36)
    a.plot(t, rise, lw=2.25, color=teal)
    a.set_ylim(6.25,9.7)
    a.set_yticks([7,8,9],["7 px","8 px","9 px"])
    a.text(.615,.12,"Patch height above the low point",color=teal,weight="bold",
           transform=a.transAxes,ha="right",fontsize=11.5)
    a.text(.012,.83,"Long rotation",color="#805916",weight="bold",transform=a.transAxes)
    b.plot(t, level, color=blue,lw=2.4)
    b.set_ylim(28,111)
    b.set_yticks([40,70,100],["40°","70°","100°"])
    b.text(.975,.1,"Apparent patch angle",color=blue,weight="bold",transform=b.transAxes,ha="right")
    c.plot(t[f], pa[f], color=orange,lw=2.4,marker="o",ms=6,mec="white")
    c.plot(t[f], pg[f], color=plum,lw=2,ls="--")
    c.set_ylim(103,186)
    c.set_yticks([110,140,170],["110°","140°","170°"])
    c.text(.975,.09,"Projected air-relative direction",color=orange,weight="bold",transform=c.transAxes,ha="right")
    c.text(.02,.62,"Projected ground direction",color=plum,weight="bold",transform=c.transAxes)
    c.set_xticks(np.arange(29.5,34.5,.5))
    c.set_xlabel("Elapsed time in the released video  (seconds)",labelpad=9)
    fig.text(.052,.055,"Angles are counterclockwise from horizontal. The dashed vertical line marks the air component changing sign at 31.36 s.",fontsize=11,color=muted)
    fig.text(.052,.022,"Shading marks the two rotation intervals. The ground track reversed at about 25.69 s, before this window.",fontsize=11,color=muted)
    fig.savefig(out/"ThreeWayFive.png",dpi=160)
    plt.close(fig)


five_seconds()
