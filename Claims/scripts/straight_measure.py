"""S03. Track the image centroid on every original frame, with two polarity rules."""
import cv2 as cv
import numpy as np
from redline import decode,save

def measure():
    frames=decode()
    rows=[]
    for i,im in enumerate(frames):
        row=dict(wmv=i)
        for suffix,w,b in [("",110,20),("_alternate",135,10)]:
            crop=im[202:278,272:368]
            if i==371: # Last bright field. Opposite polarity on the other lines.
                crop=crop[::2]
            mask=crop>w if i<=371 else crop<=b
            n,_,s,c=cv.connectedComponentsWithStats(mask.astype(np.uint8))
            k=1+s[1:,4].argmax()
            x,y,width,h,count=s[k]
            assert 20<count<500 and min(x,y,96-x-width,76-y-h)>0,(i,s[k])
            row["x"+suffix],row["y"+suffix]=c[k]*[1,2 if i==371 else 1]+[272,202]
            row["area"+suffix]=int(count)
        rows.append(row)
    save("straight-centroids",rows)

def flow():
    # Match intervening frames to BOTH surrounding anchors. No physical jet model.
    from redline import poses,center
    pose=poses("projected")
    frames=decode()
    views=[]
    for i,f in enumerate(frames):
        im=f.astype(np.float32)
        if i==371:
            im[1:-1:2]=.5*(im[::2][:-1]+im[2::2])
        m=cv.getRotationMatrix2D(tuple(center),-pose[i,2],1)
        m[:,2]+=[200,0]-center
        part=cv.warpAffine(im,m,(400,170))
        views.append(cv.GaussianBlur(part,(0,0),1.3)*(-1 if i<=371 else 1))
    def match(i,j):
        template=views[i][79:143,124:266]
        scores=cv.matchTemplate(views[j][68:154,80:310],template,cv.TM_CCOEFF_NORMED)
        _,peak,_,(x,y)=cv.minMaxLoc(scores)
        def refine(a,b,c):
            return .5*(a-c)/(a-2*b+c)
        assert 0<x<88 and 0<y<22,(i,j,x,y,peak)
        step=np.array([x-44+refine(*scores[y,x-1:x+2]),y-11+refine(*scores[y-1:y+2,x])])
        return pose[j,:2]+step,peak
    rows=[]
    for i in range(1031):
        a=5*(i//5)
        if a==i:
            pos=pose[i,:2]
            p=q=1.
            gap=0.
        else:
            u,p=match(i,a)
            v,q=match(i,a+5)
            gap=np.linalg.norm(u-v)
            pos=(u+v)/2
        rows.append(dict(frame=i,x=pos[0],y=pos[1],corr_before=p,corr_after=q,disagreement=gap))
    save("straight-flow",rows)

if __name__=="__main__":
    measure()
    flow()
