"""Check encoded output against the bank-angle table in original pixel units."""
from pathlib import Path
import sys
import numpy as np
import cv2 as cv

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("out")
data=np.genfromtxt(root/"bank-rise.csv",delimiter=",",names=True,dtype=None,encoding="utf-8")
rows={r["frame"]:r for r in data if r["method"]=="bank"}
parallax=np.genfromtxt(root/"cloud-parallax.csv",delimiter=",",names=True,dtype=None,encoding="utf-8")
model={r["frame"]:r for r in parallax if r["method"]=="bank"}
assert sorted(model)==list(range(868,926))
card=cv.imread(str(root/"CloudResult.png"))
for title,length in [("FixedElevation",481),("BankRise",1386),("CloudParallax",588)]:
    movie=cv.VideoCapture(str(root/(title+".mp4")))
    assert abs(movie.get(cv.CAP_PROP_FPS)-30000/1001)<.001
    visited=set()
    points=[]
    red_rows=[]
    for n in range(length):
        ok,im=movie.read()
        assert ok and im.shape==(1080,1920,3)
        j=n if title=="CloudParallax" else n-798
        if j>=0:
            if j>=378:
                if j in [378,587]:assert cv.absdiff(im,card).mean()<4
                continue
            f=868+max(0,min(57,(j-60)//4))
            if f in visited: continue
            visited.add(f)
            item=model[f]
            assert abs(item['jet_elevation']-item['cloud_reference']-item['model_up'])<.00002
            # Find both moving height bars in the encode and compare their actual y positions.
            for x,key,channel in [(1305,'jet_elevation',2),(1470,'cloud_reference',0)]:
                strip=im[350:600,x-30:x+30,channel].astype(float).mean(1)
                where=np.where(strip>160)[0]
                assert len(where)>0 and abs(350+where.mean()-(376-62*item[key]))<2,(title,n,f,key)
            # Verify the time cursor and level-jet trace at this source frame.
            x=round(118+(f-868)*1102/57)
            y=round(938-37*item['model_up'])
            b,g,r=im[y-2:y+3,x-2:x+3].mean(axis=(0,1))
            assert r>b+55 and r>190 and g>145
            continue
        if n<141:continue
        real=n>=481
        frame=868+max(0,min(57,(n-(520 if real else 180))//(3 if real else 4)))
        row=rows[frame]
        # The largest filled gold disk in this area marks the center of the ring.
        b,g,r=cv.split(im[280:410,1190:1340].astype(np.int16))
        mask=((r>180)&(r-b>65)&(g>145)).astype(np.uint8)
        peak, (x,y) = cv.minMaxLoc(cv.distanceTransform(mask,cv.DIST_L2,5))[1::2]
        assert peak>5
        shift=row["ring_residual"] if real else 0
        expected=np.array([1485+6.5*row["ring_x"],671-6.5*(row["ring_height"]+shift)])
        e=(np.array([1190+x,280+y])-expected)/6.5
        points.append(e)
        red=im[352:390,1010:1130,2].astype(float)-im[352:390,1010:1130,1]
        red_rows.append(352+np.argmax(red.mean(1)))
    assert not movie.read()[0]
    movie.release()
    if title!="FixedElevation":
        assert sorted(visited)==list(range(868,926))
        print(title,'checked both height bars and chart position for',len(visited),'frames')
    if not points:continue
    error=np.max(np.abs(points))
    print(title,length,"frames. Peak absolute coordinate error", round(error,4),"source pixels. Red rows",set(red_rows))
    assert error<.35 and np.ptp(red_rows)<=2 and abs(np.median(red_rows)-373)<2
