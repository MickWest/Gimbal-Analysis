"""Carry S11's single jet into adjacent windows with no refit."""
import numpy as np
from cloud_parallax import PARAMS, SPEED, HEADING
from jet import Project, A, B, FPS, FT, KNOT, bearing, unit
from redline import decode, cv, center, save
from panorama_rise import load

def direct(frames,angle,first,last,box):
    # Same target-centered display coordinates as S02. Extend the search to
    # the right for the earlier, faster-moving clouds.
    origin=np.array([280.,180.])
    def level(f):
        mat=cv.getRotationMatrix2D(tuple(center),float(angle[f]),1.)
        mat[:,2]+=origin-center
        return cv.warpAffine(frames[f-1],mat,(560,460)).astype('float32')
    x,y,w,h=box
    a=level(first)[y:y+h,x:x+w]
    b=level(last)[y-25:y+h+25,x-20:x+w+195]
    z=cv.matchTemplate(b,a,cv.TM_CCOEFF_NORMED)
    _,corr,_,(i,j)=cv.minMaxLoc(z)
    assert 0<i<z.shape[1]-1 and 0<j<z.shape[0]-1
    def sub(a,b,c):return float(.5*(a-c)/(a-2*b+c))
    return np.array([i-20+sub(*z[j,i-1:i+2]),j-25+sub(*z[j-1:j+2,i])]),corr

def model(m,axes,i,j,uv):
    # Each window gets a new cloud feature, taken from the SAME cloud layer.
    # The target state and camera trajectory stay continuous across all windows.
    forward,right,down=axes
    ray=unit(forward[i]+(uv[0]*right[i]+uv[1]*down[i])/m.f)
    origin=m.camera[i]
    radius=m.radius+PARAMS.cloud_ft*FT
    b=-np.dot(ray,origin)
    c=np.dot(origin,origin)-radius**2
    cloud=origin+ray*(c/(b+np.sqrt(b*b-c)))
    wind=-PARAMS.wind*KNOT*bearing(PARAMS.from_deg)
    v=m.transport(cloud,wind*(j-i)/FPS,0.)-m.camera[j]
    image=m.f*np.array([v@right[j],v@down[j]])/(v@forward[j])
    return image-uv

def main():
    uid=np.arange(A-(B-A)-5,B+(B-A)+6)
    m=Project(PARAMS,uid,anchor=A)
    _,*axes=m.project(SPEED,HEADING,return_geometry=True)
    frames=decode()
    pivot=load('pivot')
    crops=load('jet-crops')
    windows=[(811,868),(868,925),(925,982),(806,863),(816,873),(863,920),(873,930),(920,977),(930,987)]
    rows=[]
    for name in ('projected','bank','additive','streak'):
        p={int(r['frame']):r for r in pivot if r['method']==name}
        angles={k:v['level_ccw_deg'] for k,v in p.items()}
        def offset(f):
            r=p[f]
            return np.array([r['object_x']-r['pivot_x'],r['pivot_up']-r['object_up']])
        for start,end in windows:
            i,j=start-1-uid[0],end-1-uid[0]
            assert 0<=i<j<len(uid) and j-i==57
            for idx,entry in enumerate(crops):
                box=x,y,w,h=tuple(int(entry[k]) for k in ('x','y','w','h'))
                uv=np.array([x+(w-1)/2-280,y+(h-1)/2-180])-offset(start)
                pred=model(m,axes,i,j,uv)
                obs,corr=direct(frames,angles,start,end,box)
                d=obs-(offset(end)-offset(start))
                if name=='projected' and start==868:
                    reference=load('jet-crop-test')[idx]
                    np.testing.assert_allclose(pred,[-reference['predicted_right'],reference['predicted_up']],atol=.0001,rtol=0)
                    np.testing.assert_allclose(d,[-reference['measured_right'],reference['measured_up']],atol=.001,rtol=0)
                rows.append(dict(method=name,first=start,last=end,crop=idx+1,correlation=corr,
                        direct_left=d[0],direct_up=d[1],predicted_left=pred[0],predicted_up=pred[1],
                        measured_minus_model_left=d[0]-pred[0],measured_minus_model_up=d[1]-pred[1],
                        panorama_left=p[start]['object_x']-p[end]['object_x'],
                        panorama_up=p[end]['object_up']-p[start]['object_up'],direct_pivot_up=obs[1]))
    save('rise-control',rows)

if __name__=='__main__':main()
