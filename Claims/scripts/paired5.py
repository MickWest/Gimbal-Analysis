"""Test asymmetry at every shared left/right azimuth, taking all bins.
Use the same center/brightness rule as the strip calculation. Keep the polarity fixed.
"""
from pathlib import Path
import numpy as np
import cv2 as cv
import csv,subprocess
frames=np.frombuffer(subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0',
    '-fps_mode','passthrough','-vf','crop=96:76:272:202','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(1031,76,96)
az=np.array([int(r['azimuth_deg']) for r in csv.DictReader(open('data/display.csv'))])
def skew(i,cut):
    n,labels,stats,c=cv.connectedComponentsWithStats((frames[i]<=cut).astype('uint8'),connectivity=8)
    j=max((j for j in range(1,n) if np.linalg.norm(c[j]-[48,38])<14),key=lambda j:stats[j,4])
    xy=np.argwhere(labels==j)[:,::-1]-c[j]
    # Clockwise in screen coordinates.
    a,b,d=(xy.T@xy).flat[[0,1,3]]
    theta=.5*np.arctan2(2*b,a-d)
    u,v=(xy @ np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])).T
    u,v=u/u.std(),v/v.std()
    m=np.array([(u**3).mean(),(u*u*v).mean(),(u*v*v).mean(),(v**3).mean()])
    return m[3],np.sqrt((np.array([1,3,3,1])*m*m).sum())
Path('out').mkdir(exist_ok=True)
with open('out/paired5.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('cut az_abs n_left n_right first_left last_left first_right last_right skew_left skew_right left_minus_right magnitude_left magnitude_right'.split())
    for cut in [15,30,47]:
        for k in range(1,8):
            l,r=(np.flatnonzero((az==side*k)&(np.arange(len(az))>=385)) for side in [-1,1])
            (x,a),(y,b)=[np.median([skew(i,cut) for i in g],axis=0) for g in [l,r]]
            line=[cut,k,len(l),len(r),l[0],l[-1],r[0],r[-1],*np.round([x,y,x-y,a,b],5)]
            w.writerow(line)
            print(*line)
