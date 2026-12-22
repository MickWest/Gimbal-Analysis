"""Measure sky patch vs cloud texture directly in each WMV image.
Only the rotation column is taken from the alignment study. No path translations are used.
"""
import numpy as np
import cv2 as cv
from redline import center, decode, poses, centroid, save

A,B=867,924
frames=decode()
angles=poses("projected")[:,2]
C=np.array([280.,180.])
def level(i):
    m=cv.getRotationMatrix2D(tuple(center),-angles[i],1)
    m[:,2]+=C-center
    image=cv.warpAffine(frames[i],m,(560,460)).astype("float32")
    p,_,_=centroid(frames[i,216:261,299:337],20)
    return image,m@np.r_[p+[299,216],1.]
def peak(s):
    _,q,_,(x,y)=cv.minMaxLoc(s)
    assert 0<x<s.shape[1]-1 and 0<y<s.shape[0]-1
    def dx(a,b,c):
        return float(.5*(a-c)/(a-2*b+c))
    return np.array([x+dx(*s[y,x-1:x+2]),y+dx(*s[y-1:y+2,x])]),q

def compare(i,j,box):
    a,p=level(i)
    b,q=level(j)
    x,y,w,h=box
    template=a[y:y+h,x:x+w]
    search=b[y-25:y+h+25,x-20:x+w+130]
    loc,score=peak(cv.matchTemplate(search,template,cv.TM_CCOEFF_NORMED))
    motion=loc-[20.,25.] if i!=j else np.zeros(2)
    shift=((q-p)-motion)*[1.,-1.]
    return dict(start=i,frame=j,x=x,y=y,w=w,h=h,corr=score,cloud_right=motion[0],cloud_down=motion[1],
                patch_right=(q-p)[0],patch_up=(p-q)[1],relative_right=shift[0],relative_up=shift[1])

boxes=[(175,237,150,75),(175,237,150,43),(175,280,150,32),
       (175,235,72,60),(250,235,72,60),(150,275,145,51)]
series=[compare(A,i,boxes[0]) for i in range(A,B+1)]
ends=[compare(A,B,b) for b in boxes]
assert min(v["corr"] for v in series+ends)>.70
prior=[compare(i,i+29,boxes[0]) for i in range(705,850,29)]
assert prior[-1]["frame"]==850 and min(v["corr"] for v in prior)>.70
save("jet-prior",prior)
save("jet-video",series)
save("jet-crops",ends)
print("Directly from 58 WMV frames",series[-1])
