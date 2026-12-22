"""Check short-axis asymmetry on the original WMV in the rotating and screen coordinates.
No fitted optics. Measure the skewness of each centered binary region's projected pixels.
"""
import csv,subprocess
from pathlib import Path
import numpy as np
import cv2 as cv

raw=subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0','-fps_mode','passthrough','-vf','crop=96:76:272:202','-pix_fmt','gray','-f','rawvideo','-'])
frames=np.frombuffer(raw,np.uint8).reshape(1031,76,96)
def measure(f,cut):
    n,labels,stats,centers=cv.connectedComponentsWithStats((f<=cut).astype('uint8'),connectivity=8)
    j=max((j for j in range(1,n) if np.linalg.norm(centers[j]-[48,38])<14),key=lambda i:stats[i,4])
    y,x=np.nonzero(labels==j)
    pts=np.column_stack((x,y))-centers[j]
    eig,axes=np.linalg.eigh(pts.T@pts/len(pts))
    # Keep the short axis pointing into the lower half-plane.
    short=axes[:,0]*np.sign(axes[1,0])
    def skew(a):return np.mean(a**3)/np.mean(a**2)**1.5
    return [len(pts),np.sqrt(eig[1]/eig[0]),skew(pts@short),skew(pts[:,1]),skew(pts[:,0])]
Path('out').mkdir(exist_ok=True)
with open('out/asymmetry.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('cut first last area_px ratio skew_short skew_down skew_right'.split())
    for cut in [15,30,47]:
        for a,b in [(385,450),(600,715),(730,815),(835,855),(940,980),(1004,1030)]:
            values=[measure(frames[i],cut) for i in range(a,b+1)]
            line=[cut,a,b,*np.median(values,axis=0).round(4).tolist()]
            w.writerow(line)
            print(*line)
