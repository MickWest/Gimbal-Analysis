"""Measure the edited picture edge in the 1080p presentation, separately from HUD and target."""
import numpy as np, subprocess as sp,csv
from pathlib import Path
# 30 fps here. Read frames at whole seconds 795, 796, ... 826.
cmd=['ffmpeg','-v','error','-ss','795','-i','local/Marik1080.mp4','-t','32','-map','0:v:0',
    '-vf',r'select=not(mod(n\,30)),crop=340:450:1400:590','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-']
frames=np.frombuffer(sp.check_output(cmd),np.uint8).reshape((-1,450,340))
def angle(im,cut):
    y,x=np.indices(im.shape)
    ys=np.where(im>cut,y,-1).max(axis=0)
    ok=(ys>0)&(ys<449)
    xs=x[0]
    for _ in range(3):
        slope,b=np.polyfit(xs[ok],ys[ok],1)
        ok=ok&(np.abs(ys-xs*slope-b)<5)
    return round(float(-np.rad2deg(np.arctan(slope))),3),int(ok.sum())
Path('out').mkdir(exist_ok=True)
with open('out/border.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['video_second','deg_6','cols_6','deg_10','cols_10','deg_15','cols_15'])
    for t,frame in enumerate(frames,795):
        w.writerow([t,*[v for cut in [6,10,15] for v in angle(frame,cut)]])
