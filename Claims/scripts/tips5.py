"""Reconstruct the central strip test and change the assumed tip width."""
import csv,subprocess
from pathlib import Path
import numpy as np
import cv2 as cv
raw=subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0',
    '-fps_mode','passthrough','-vf','crop=96:76:272:202','-pix_fmt','gray','-f','rawvideo','-'])
frames=np.frombuffer(raw,np.uint8).reshape(1031,76,96)
az=[abs(float(r['azimuth_deg'])) for r in csv.DictReader(open('data/display.csv'))]
def sample(i):
    n,labels,stats,c=cv.connectedComponentsWithStats((frames[i]<=30).astype('uint8'),connectivity=8)
    j=max((j for j in range(1,n) if np.linalg.norm(c[j]-[48,38])<14),key=lambda j:stats[j,4])
    y,x=np.nonzero(labels==j)
    p=np.column_stack([x,y])-c[j]
    _,s,V=np.linalg.svd(p,full_matrices=False)
    u,v=(p@V.T).T
    v=v*np.sign(V[1,1])
    m=.1*min(1,max(0,(34-az[i])/26))
    return len(x)*m/(2*2.35),m*s[1]/np.sqrt(len(x)),u,v
Path('out').mkdir(exist_ok=True)
with open('out/tips5.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('first last strip_width median_observed median_model median_absolute_error'.split())
    for a,b in [(385,450),(600,715),(730,815),(835,855),(940,980),(1004,1030)]:
        measures=[sample(i) for i in range(a,b+1)]
        for width in [2.6,3.6,4.6]:
            obs=[];model=[]
            for area,offset,u,v in measures:
                cap=v[abs(u)<width/2]
                obs.append(cap.max()+cap.min())
                model.append(2*(area/width-offset))
            line=[a,b,width,*np.median([obs,model,abs(np.subtract(obs,model))],axis=1).round(5).tolist()]
            print(*line)
            w.writerow(line)
