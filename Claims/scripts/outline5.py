"""Can rotation and linear stretching of the same outline explain its asymmetry?
Use a normalized third-moment tensor, invariant under nonsingular affine maps
in the continuum. Simulate re-sampling a finite binary silhouette as a control.
"""
from pathlib import Path
import csv, subprocess, math
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
out=Path('out')
out.mkdir(exist_ok=True)
raw=subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0',
    '-fps_mode','passthrough','-vf','crop=96:76:272:202','-pix_fmt','gray','-f','rawvideo','-'])
frames=np.frombuffer(raw,np.uint8).reshape(1031,76,96)
blocks=[(385,450),(600,715),(730,815),(835,855),(890,980),(1004,1030)]
def select(f,cut):
    n,labels,stats,centers=cv.connectedComponentsWithStats((f<=cut).astype('uint8'),connectivity=8)
    j=max((j for j in range(1,n) if np.linalg.norm(centers[j]-[48,38])<14),key=lambda i:stats[i,4])
    return (labels==j).astype('uint8')
def moments(pts):
    center=pts.mean(axis=0)
    p=pts-center
    eig,Q=np.linalg.eigh(p.T@p/len(p))
    assert eig[0]>0
    if Q[1,0]<0:Q[:,0]*=-1
    if Q[0,1]<0:Q[:,1]*=-1
    B=Q*np.sqrt(eig)
    u,v=(p@Q/np.sqrt(eig)).T
    m=np.array([(u**3).mean(),(u*u*v).mean(),(u*v*v).mean(),(v**3).mean()])
    norm=np.sqrt((np.array([1,3,3,1])*m**2).sum())
    return center,B,np.array([len(p),np.sqrt(eig[1]/eig[0]),m[0],norm])
def info(mask):
    return moments(np.argwhere(mask)[:,::-1].astype(float))
def med(v):return np.median(v,axis=0).round(5).tolist()
def trials(src,dest):
    # Match second moments in the continuum. A half-turn has the same norm.
    c,A,vals=info(src)
    _,B,_=info(dest)
    M=B @ np.linalg.inv(A)
    p=np.argwhere(src)[:,::-1]-c
    assert abs(moments(p@M.T)[2][-1]-vals[-1])<1e-10
    scores=[]
    # Rotate / stretch a piecewise constant pixel mask, then average 4x4
    # subpixels per destination pixel. Nine different phases on the pixel grid.
    for x in (-1/3,0,1/3):
        for y in (-1/3,0,1/3):
            t=np.array([48+x,38+y])-M@c
            tr=np.column_stack((4*M,4*t+1.5))
            fine=cv.warpAffine(src,tr,(384,304),flags=cv.INTER_NEAREST)
            counts=fine.reshape(76,4,96,4).sum(axis=(1,3))
            scores.append(info(counts>=8)[-1][-1])
    return scores
def sample(a,b):return np.linspace(a,b,15).round().astype(int)
with (out/'outline5.csv').open('w') as f,(out/'resample5.csv').open('w') as g:
    w=csv.writer(f,lineterminator='\n')
    s=csv.writer(g,lineterminator='\n')
    w.writerow('cut first last median_area median_ratio median_short_skew median_norm'.split())
    s.writerow('cut from_first from_last to_first to_last n original_subset_norm transformed_p10 transformed_median transformed_p90 destination_subset_norm'.split())
    for cut in [15,30,47]:
        masks={}
        for a,b in blocks:
            for i in range(a,b+1):masks[i]=select(frames[i],cut)
            line=[cut,a,b,*med([info(masks[i])[-1] for i in range(a,b+1)])]
            w.writerow(line)
            print(*line)
        for u,v in [(0,1),(0,2),(2,0),(2,4),(4,2),(2,5)]:
            left=blocks[u];right=blocks[v]
            src=sample(*left);dst=sample(*right)
            vals=[val for i,j in zip(src,dst) for val in trials(masks[i],masks[j])]
            orig=lambda ids:med([info(masks[i])[-1][-1] for i in ids])
            row=[cut,*left,*right,len(vals),orig(src),*np.percentile(vals,[10,50,90]).round(5).tolist(),orig(dst)]
            s.writerow(row)
            print('sample',*row)
