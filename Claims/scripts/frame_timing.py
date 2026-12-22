"""Recompute the Figure 6 model at every frame and audit the original average timestamps."""
from pathlib import Path
import csv
import json
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

out = Path("out")
out.mkdir(exist_ok=True)
DT = 1001/30000   # elapsed WMV time per frame
RATE = 30         # paper's dynamical convention
D = 3.14159/180   # paper's numerical constant
FT = 6076.12
F = np.arange(1,1032)
L,bank,az,scan,ias = np.loadtxt("local/Data_Banking-Az-nFov",skiprows=1).T
assert np.array_equal(F[::10],L)
V = np.interp(ias, [238,239,240,241,242], [363,364,366,367,369])
points = np.loadtxt("data/figure6-tracks.csv",skiprows=1,delimiter=",")
def read(k):
    return np.genfromtxt("data/"+k+".csv",delimiter=",",names=True)
old = read("model")
observed = read("frame900-native")
checks = json.loads(Path("data/checks.json").read_text())
turn = checks["Axis"]["late"][2]
start,mid,end = turn["crossings"]
assert (start,mid,end)==(868,891,925)
assert np.array_equal(observed["label"],observed["wmv_zero"]+1)
assert np.array_equal(observed["label"],np.arange(771,961))
valid = np.isfinite(scan)

def vec(angle):
    return np.stack([np.sin(angle*D),np.cos(angle*D)],axis=-1)
wind = -120*vec(-35)
along = vec(-20)
normal = np.array([along[1],-along[0]])

def observer(frames,b,v):
    # Preserve original integration order. Each turn uses the previous bank,
    # and the step uses the new heading and the speed at the end of the step.
    seconds = np.diff(frames)/RATE
    turn_rate = 1091*np.tan(b*D)/v
    yaw = np.cumsum(turn_rate[:-1]*seconds)
    steps = (vec(yaw)*v[1:,None]+wind)*seconds[:,None]/3600
    return np.vstack((np.zeros(2),np.cumsum(steps,axis=0)))

def replay(cam,curved=False):
    # The recurrence for the smoothed bearing telescopes to the initial
    # bearing minus 0.35 degrees per scanned field of view.
    q = np.interp(F,L[valid],scan[valid])
    if curved:
        q = PchipInterpolator(L[valid],scan[valid])(F)
    azimuth = -az[:5].mean() - .35*(q-scan[0])
    elevation = -2+.05*(F-1)/1040
    ray = vec(azimuth)*np.cos(elevation[:,None]*D)
    anchor = 8*ray[0]
    distance = ((anchor-cam)@normal)/(ray@normal)
    target = np.column_stack((cam+distance[:,None]*ray,distance*np.sin(elevation*D)))
    assert abs(distance[0]-8)<1e-10 and min(distance)>0
    assert np.max(np.abs((target[:,:2]-anchor)@normal))<1e-9
    velocity = np.diff(target,axis=0)*3600*RATE
    ground = velocity[:,:2]
    air = ground-wind
    return dict(camera=cam,target=target,range_nm=distance,
        model_height_ft=(target[:,2]-target[0,2])*FT,
        v=dict(ground_along_kt=ground@along,air_along_kt=air@along,
            ground_speed_kt=np.linalg.norm(ground,axis=1),
            horizontal_airspeed_kt=np.linalg.norm(air,axis=1),vertical_kt=velocity[:,2]))

def switches(v):
    # Report the shared frame between adjacent intervals of opposite sign.
    return F[1:-1][(v[:-1]>0)&(v[1:]<=0)]

def events(result):
    v=result["v"]
    return [int(F[np.argmin(result["model_height_ft"])]),
            int(switches(v["ground_along_kt"]).item()),int(switches(v["air_along_kt"]).item())]

def save(name,rows):
    with (out/(name+".csv")).open("w") as handle:
        writer=csv.DictWriter(handle,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key:round(float(v),7) if isinstance(v,(float,np.floating)) else v
                             for key,v in row.items()})

def audit():
    # Recover the original 10-interval averaging support directly from 3D positions.
    v=np.diff(points[1:,4:6],axis=0)*3600*RATE/10
    records=[]
    for key,vecs in (("ground",v),("air",v-wind)):
        speeds=np.linalg.norm(vecs,axis=1)
        assert np.max(np.abs(speeds-old[key+"_kt"][2:]))<.0001
        for i in range(2,len(L)):
            j=min(i+10,len(L))
            a,b=L[i-1],L[j-1]
            mean=speeds[i-2:j-2].mean()
            assert abs(mean-old["mean_"+key+"_kt"][i])<.0001
            assert (a,b,(a+b)/2)==tuple(old[k][i] for k in ("mean_start","mean_end","mean_center"))
            offset=(a+b)/2-L[i]
            if b-a==100:
                assert offset==40
            records.append(dict(series=key,plotted_frame=int(L[i]),window_start=int(a),
                window_end=int(b),center_frame=(a+b)/2,offset_frames=offset,
                offset_seconds=offset*DT,speed_kt=old["mean_"+key+"_kt"][i]))
    return records

def compute():
    assert np.max(np.abs(observer(L,bank,V)-points[:,1:3]))<1e-8
    b=np.interp(F,L,bank)
    v=np.interp(F,L,V)
    cam=observer(F,b,v)
    current=replay(cam)
    # Control changing only the between-sample reconstruction of the same published observer path.
    fixed=replay(CubicSpline(L,points[:,1:3])(F))
    measured=replay(observer(F,read("display")["bank_deg"],v))
    alternate=replay(cam,curved=True)
    controls=[]
    for k,r in [("one_frame",current),("fixed_camera_anchors",fixed),
                ("video_bank",measured),("pchip_scan",alternate)]:
        a,g,w=events(r)
        controls.append(dict(method=k,low_frame=a,ground_frame=g,air_frame=w,
            ground_to_mid_s=(mid-g)*DT,mid_to_air_s=(w-mid)*DT,
            rise_ft=r["model_height_ft"][end-1]-r["model_height_ft"][start-1],
            max_camera_difference_m=np.max(np.linalg.norm(r["camera"][::10]-points[:,1:3],axis=1))*1852))
    for k in ("ground","air"):
        assert len(switches(current["v"][k+"_along_kt"]))==1
    assert np.max(abs(current["v"]["air_along_kt"]-current["v"]["ground_along_kt"]+wind@along))<1e-7
    windows={}
    for key in ("ground_speed_kt","horizontal_airspeed_kt"):
        averages=np.convolve(current["v"][key],np.full(100,.01),mode="valid")
        windows[key]=averages
    series=[]
    for i,frame in enumerate(F):
        row=dict(frame=frame,seconds=i*DT,range_nm=current["range_nm"][i],
                 model_height_ft=current["model_height_ft"][i],
                 interval_start=frame if i+1<len(F) else "",interval_end=frame+1 if i+1<len(F) else "",
                 interval_midpoint=frame+.5 if i+1<len(F) else "")
        for k,values in current["v"].items():
            row[k]=values[i] if i+1<len(F) else ""
        for key,values in windows.items():
            row["centered_100_"+key]=values[i-50] if 50<=i<len(F)-50 else ""
        for k in ("rotation_percent","projected_center_up","projected_arms_up","projected_patch_up","projected_ring_up"):
            row[k]=observed[k][frame-771] if 771<=frame<=960 else ""
        series.append(row)
    save("timing-frames",series)
    save("timing-sensitivity",controls)
    save("timing-offset",audit())
    print("Frame events",events(current),"bank samples",len(L),"cloud anchors",valid.sum())
    for key in ("ground_speed_kt","horizontal_airspeed_kt"):
        s=current["v"][key]
        print(key,"minimum interval starts",1+s.argmin(),s.min(),"100-interval mean minimum centered",
              51+np.convolve(s,np.full(100,.01),mode="valid").argmin())
    return current

if __name__=="__main__":
    compute()
