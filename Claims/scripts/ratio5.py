"""Compare constant, fitted stretch and conditional point-source ratios on identical masks.
Supply measured angles to both varying models. All intervals were seen during development.
"""
import csv, subprocess
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares
with open('data/cylinder5.csv') as f:
    grid=[r for r in csv.DictReader(f) if int(r['theta'])%2==0 and float(r['coma'])==0]
angle_grid=np.array([float(r['display_axis']) for r in grid])
assert len(grid)==66 and np.all(np.diff(angle_grid)>0)
frames=np.frombuffer(subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0',
    '-fps_mode','passthrough','-vf','crop=96:76:272:202','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(1031,76,96)
def axes(f):
    n,labels,stats,c=cv.connectedComponentsWithStats((f<=30).astype('uint8'),connectivity=8)
    j=max((j for j in range(1,n) if np.linalg.norm(c[j]-[48,38])<14),key=lambda j:stats[j,4])
    xy=np.argwhere(labels==j)[:,::-1]-c[j]
    eig,Q=np.linalg.eigh(xy.T@xy/len(xy))
    return np.arctan(Q[1,1]/Q[0,1]),np.sqrt(eig[1]/eig[0])
idx=np.arange(385,1031)
angle,ratio=np.array([axes(frames[i]) for i in idx]).T
inblock=lambda a,b:(idx>=a)&(idx<=b)
blocks=[(385,715),(730,815),(890,980),(1004,1030)]
fit=np.logical_or.reduce([inblock(*ab) for ab in blocks])
gaps=inblock(816,889)|inblock(981,1003)
def stretch(p):
    r,g,ax=p
    A=np.cosh(2*g)-np.sinh(2*g)*np.cos(2*(angle-ax))
    B=2*np.cosh(2*g)-A
    t=r+1/r
    return (t+np.sqrt(t*t-4*A*B))/(2*A)
p=least_squares(lambda p:(stretch(p)-ratio)[fit],[2,.05,1.1],bounds=([1.7,0,0],[2.6,.09,np.pi])).x
print('ratio only fit',p[:2],np.degrees(p[2]))
print('outside interpolation range (endpoints used)',sum((np.degrees(angle)<angle_grid[0])|(np.degrees(angle)>angle_grid[-1])))
even=np.interp(np.degrees(angle),angle_grid,[float(r['ratio']) for r in grid])
Path('out').mkdir(exist_ok=True)
with open('out/ratio5.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('interval count video_median flat_median stretch_median even_median flat_rms stretch_rms even_rms'.split())
    models=[np.full_like(angle,ratio[fit].mean()),stretch(p),even]
    for name,sel in [('fit',fit),('gaps',gaps)]+[(f'{a}-{b}',inblock(a,b)) for a,b in blocks]:
        vals=[np.median(x[sel]) for x in [ratio,*models]]+[np.sqrt(np.mean((x[sel]-ratio[sel])**2)) for x in models]
        line=[name,int(sel.sum()),*np.round(vals,6)]
        print(*line)
        w.writerow(line)
