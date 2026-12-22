"""Reconstruct a plausible 15 percent area increase and check sensitivity to polarity scaling."""
import cv2,numpy as np,subprocess,csv,itertools
from pathlib import Path
raw=subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i','local/GIMBAL.wmv','-map','0:v:0','-fps_mode','passthrough','-vf','crop=96:76:272:202','-pix_fmt','gray','-f','rawvideo','-'])
frames=np.frombuffer(raw,np.uint8).reshape(1031,76,96)
def count(i,k):
    src=frames[i]
    sel=src>=k if i<371 else src<=k
    n,_,stats,centers=cv2.connectedComponentsWithStats(sel.astype(np.uint8),connectivity=8)
    return max(stats[j,4] for j in range(1,n) if np.linalg.norm(centers[j]-[48,38])<14)
def area(i,k,h=10):return float(np.median([count(j,k) for j in range(i-h,i+h+1)]))
Path('out').mkdir(exist_ok=True)
result=[]
for white,black,w in itertools.product([70,85,110,135],[5,15,30,47],[5,10,15]):
    ratio=area(351,white,w)/area(391,black,w)
    growth=100*(area(1015,black)*ratio/area(15,white)-1)
    result.append([white,black,w,round(ratio,6),round(growth,5),area(400,black),area(1000,black)])
with open('out/masks.csv','w') as dest:
    wr=csv.writer(dest,lineterminator='\n')
    wr.writerow('white_min black_max half_window factor growth_pct area400 area1000'.split())
    wr.writerows(result)
print(min(r[4] for r in result),max(r[4] for r in result),next(r for r in result if r[:3]==[110,47,10]))
