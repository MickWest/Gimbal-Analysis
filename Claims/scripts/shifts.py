"""Exploratory one-frame cloud shifts. Visibility varies across the image."""
import sys
import numpy as np,cv2,subprocess as sp,csv,json
from pathlib import Path
cv2.setNumThreads(1)
raw=sp.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
images=np.frombuffer(raw,np.uint8).reshape((1031,480,640))
variant=len(sys.argv)>1
if variant:
    cap=cv2.VideoCapture('local/GIMBAL.wmv')
    images=np.array([cv2.cvtColor(cap.read()[1],cv2.COLOR_BGR2GRAY) for _ in range(1031)])
    cap.release()
flow=list(csv.DictReader(open('data/leveled-motion.csv')))
start=[x['crossings'][0] for x in json.load(open('data/checks.json'))['Axis']['late']]
def angles(k):
    subset=[r for r in flow if r['method']==k]
    print(k,'early RMS',*[round(np.mean([float(r[f])**2 for r in subset[:500]])**.5,4) for f in ['motion_deg','streak_deg']])
    return np.deg2rad([float(r['turn_ccw_deg']) for r in subset])
roll={k:angles(k) for k in ['projected','additive']}
points=np.array([(x,y) for x in range(136,441,16) for y in range(296,393,16)],np.float32)
def vertical(p,a):return (p[:,1]-241.5)*np.cos(a)-(p[:,0]-317.5)*np.sin(a)
def follow(i,j,p):return cv2.calcOpticalFlowPyrLK(images[i],images[j],p,None,winSize=(31,31),maxLevel=1)[:2]
def measure(i):
    q,ok=follow(i-1,i,points)
    back,ok2=follow(i,i-1,q)
    sel=(ok*ok2).ravel().astype(bool)&(np.linalg.norm(back-points,axis=1)<1)
    p=points[sel]
    def values(ang):
        up=vertical(p,ang[i-1])-vertical(q[sel],ang[i])
        return [round(float(np.median(s)),5) for s in [up,up[p[:,0]<288],up[p[:,0]>=288]]]
    return [i+1,len(p),min(abs(i+1-j) for j in start),*values(roll['projected']),*values(roll['additive'])]
Path('out').mkdir(exist_ok=True)
rows=[measure(i) for i in range(600,1031)]
with open('out/shifts_cv.csv' if variant else 'out/shifts.csv','w') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow('end_label n delta_frames projected left_p right_p additive left_a right_a'.split())
    w.writerows(rows)
for c in (3,6):
    for j in start:
        print(max((r for r in rows if abs(r[0]-j)<=5),key=lambda r:r[c]))
    for cut in [.3,.4,.5]:
        print(c,cut,sum(r[c]>cut and r[2]<=5 for r in rows),sum(r[c]>cut for r in rows))
for s,t in [(901,80),(936,30)]:
    patch=cv2.cvtColor(cv2.imread(f'local/stills/{s}.png'),cv2.COLOR_BGR2GRAY)[460:510,1252:1305]
    y,x=np.where(patch>t if s==901 else patch<t)
    a,b,d=np.cov(x,y).ravel()[[0,1,3]]
    print(s,np.rad2deg(np.arctan2(2*b,a-d))/2)
