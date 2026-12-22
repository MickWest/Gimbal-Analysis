"""Locate the IR still on the 2021 AIAA slide within the released Navy clip.
All times here are local to their own recording. No range data enter the match.
"""
import cv2 as cv
import csv
import numpy as np
from pathlib import Path
import subprocess
cv.setNumThreads(1)
out=Path('out')
out.mkdir(exist_ok=True)
slide=cv.imdecode(np.frombuffer(subprocess.check_output(
    ['ffmpeg','-v','error','-ss','15','-i','local/graves/AIAA-clip.mp4','-frames:v','1','-f','image2pipe','-vcodec','png','-']),np.uint8),0)
assert slide.shape==(720,1280)
# Independent crops, pixel coordinates on the AIAA recording. Avoid the slide border.
boxes={'wide':(453,457,798,657),'clouds':(456,581,596,656),'axis':(597,551,653,599)}
# The inscribed view is ~360 px wide vs 426 in the WMV. Anchor on the
# artificial horizon symbol. Each crop independently allows ±4 pixels of shift.
scales=(.835,.845,.855)
padding=4
ox,oy=440,445
poses=[np.array([[s,0,626-ox-317.5*s],[0,s,524-oy-182.5*s]]) for s in scales]
def one(frame,pose):
    b=cv.warpAffine(frame,pose,(375,229),flags=cv.INTER_LINEAR)
    scores=[]
    for x,y,X,Y in boxes.values():
        patch=slide[y:Y,x:X]
        search=b[y-oy-padding:Y-oy+padding,x-ox-padding:X-ox+padding]
        m=cv.matchTemplate(search,patch,cv.TM_CCOEFF_NORMED)
        scores.append(float(m.max()))
    return scores
frames=[]
v=cv.VideoCapture('local/GIMBAL.wmv')
while True:
    ok,image=v.read()
    if not ok:break
    gray=cv.cvtColor(image,cv.COLOR_BGR2GRAY)
    frames.append([x for pose in poses for x in one(gray,pose)])
v.release()
assert len(frames)==1031
columns=[k+'_'+str(int(round(s*1000))) for s in scales for k in boxes]
with (out/'graves-frame.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['wmv_zero','wmv_seconds']+columns)
    for i,scores in enumerate(frames):
        w.writerow([i,round(i*1001/30000,5)]+[round(x,5) for x in scores])
for name,values in zip(columns,np.array(frames).T):
    peak=int(values.argmax())
    outside=np.flatnonzero(np.abs(np.arange(len(values))-peak)>30)
    alt=int(outside[np.argmax(values[outside])])
    print(name,peak,round(float(values[peak]),4),'best >30 frames away',alt,round(float(values[alt]),4))
