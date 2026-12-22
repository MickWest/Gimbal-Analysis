"""Patch and border in the same presentation frames. Fixed crop around central target, outside magnifying overlays."""
from pathlib import Path
import numpy as np, cv2, csv, subprocess as sp
Path('out').mkdir(exist_ok=True)
cmd=['ffmpeg','-v','error','-ss','795','-i','local/Marik1080.mp4','-t','32','-map','0:v:0',
     '-vf',r'select=not(mod(n\,30)),crop=160:140:1200:410','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-']
images=np.frombuffer(sp.check_output(cmd),np.uint8).reshape((-1,140,160))
def measure(im,cut,white):
    mask=im>cut if white else im<cut
    n,labels,stats,centers=cv2.connectedComponentsWithStats(mask.astype('uint8'))
    idx=min(range(1,n),key=lambda j:np.linalg.norm(centers[j]-[78,74]))
    y,x=np.where(labels==idx)
    assert len(x)>200 and np.linalg.norm(centers[idx]-[78,74])<20
    xx,xy,yy=np.cov(x,y).ravel()[[0,1,3]]
    return round(float(np.degrees(np.arctan2(2*xy,xx-yy))/2),3)
border=list(csv.DictReader(open('out/border.csv')))
with open('out/edited.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['second','screen_axis_a','screen_axis_b','screen_axis_c','edge_ccw','axis_b_minus_edge'])
    for t,(im,row) in enumerate(zip(images,border,strict=True),795):
        white=t<816
        vals=[measure(im,k,white) for k in ([90,110,130] if white else [30,45,60])]
        w.writerow([t,*vals,row['deg_10'],round(vals[1]+float(row['deg_10']),3)])
