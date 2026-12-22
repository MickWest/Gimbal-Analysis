"""Challenge M52 and M55 with cloud flow and equal-area controls."""
import csv, math as m, statistics as st
from pathlib import Path
import cv2 as cv
import numpy as np
import subprocess

Path("out").mkdir(exist_ok=True)
rows=list(csv.DictReader(open('data/leveled-motion.csv')))
rot=m.radians(63.2684089244)
with open('out/flow5.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('method n gain_log rms_deg offset_deg corrected_rms_deg'.split())
    for method in ('projected','additive'):
        for g in (0,.0548164046):
            e=[]
            for r in rows:
                if r['method']!=method or int(r['frame'])>=700:continue
                x=m.radians(float(r['turn_ccw_deg']))-rot
                delta=m.degrees(m.atan2(m.exp(-2*g)*m.sin(x),m.cos(x))-x)
                e.append(float(r['motion_deg'])-delta)
            line=[method,len(e),g,*[round(v,6) for v in [m.sqrt(st.mean(v*v for v in e)),st.mean(e),st.pstdev(e)]]]
            w.writerow(line)
            print(*line)

raw=subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0',
    '-fps_mode','passthrough','-vf','crop=96:76:272:202','-pix_fmt','gray','-f','rawvideo','-'])
frames=np.frombuffer(raw,np.uint8).reshape(1031,76,96)
def sample(i):
    # Find the connected patch whose area comes closest to each target.
    white=i<371
    choices=[]
    for cut in (range(30,121) if white else range(5,76)):
        keep=frames[i]>=cut if white else frames[i]<=cut
        n,labels,stats,c=cv.connectedComponentsWithStats(keep.astype('uint8'),connectivity=8)
        ok=[j for j in range(1,n) if np.linalg.norm(c[j]-[48,38])<14]
        if not ok:continue
        j=max(ok,key=lambda j:stats[j,4])
        choices.append((int(stats[j,4]),cut,j))
    for size in [210,215]:
        # For 210 prefer lower cutoff on ties, for 215 smaller mask then lower cutoff.
        area,cut,j=min(choices,key=lambda a:(abs(a[0]-size),a[1] if size==210 else a[0],a[1]))
        keep=frames[i]>=cut if white else frames[i]<=cut
        n,labels,stats,c=cv.connectedComponentsWithStats(keep.astype('uint8'),connectivity=8)
        xy=np.argwhere(labels==j)[:,::-1]-c[j]
        eig,Q=np.linalg.eigh(xy.T@xy/len(xy))
        uv=(xy@Q/np.sqrt(eig))*np.sign([Q[1,0],Q[0,1]])
        yield [area,cut,*np.mean(uv**3,axis=0)]
with open('out/area5.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('target first last actual_px cutoff short_skew long_skew'.split())
    for a,b in [(20,130),(345,370),(385,410),(385,450),(600,715),(730,815),(940,980),(1004,1030)]:
        vals=np.median([list(sample(i)) for i in range(a,b+1)],axis=0)
        for size,row in zip([210,215],vals):
            line=[size,a,b,*row.round(5).tolist()]
            w.writerow(line)
            print(*line)
