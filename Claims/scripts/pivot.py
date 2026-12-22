"""S12. Katana panoramas with an image pivot on every source frame, numbered from 1."""
import numpy as np
from redline import center,save,decode,cv
from bank_rise import rotation,register,RADIUS
from panorama_rise import load

LO,HI=717,1017
K=np.arange(LO-1,HI)
MODES={'additive':'Bank plus pitch','projected':'Projected aircraft up',
       'streak':'Cloud streaks','bank':'Display bank only'}
def fits():
    t=load('streaks')
    h=load('display')
    assert np.array_equal(t['frame'],np.arange(0,1031,5))
    assert np.array_equal(h['frame'],np.arange(1031))
    for name in MODES:
        degrees=-h['bank_deg'] if name=='bank' else np.interp(h['frame'],t['frame'],t[name])
        poses=register(np.deg2rad(degrees))
        if name!='bank':
            np.testing.assert_allclose(poses[::5,1]*.35/428,t[name+'_drop'],atol=.005*.35/428,rtol=0)
        else:
            assert abs(poses[-1,1]-280.23)<.01
        yield name,degrees,poses

def view(f,angle):
    m=cv.getRotationMatrix2D(tuple(center),angle,1)
    m[:,2]+=[200,0]-center
    return cv.GaussianBlur(cv.warpAffine(f.astype(np.float32),m,(400,170)),(0,0),1.3)

def match(a,b):
    # Same cloud template as straight_measure.flow, now in the chosen leveling.
    r=cv.matchTemplate(b[68:154,80:310],a[79:143,124:266],cv.TM_CCOEFF_NORMED)
    _,peak,_,(x,y)=cv.minMaxLoc(r)
    assert 0<x<88 and 0<y<22 and peak>.75, (x,y,peak)
    def sub(a,b,c): return .5*(a-c)/(a-2*b+c)
    return np.array([x-44+sub(*r[y,x-1:x+2]),y-11+sub(*r[y-1:y+2,x])]), peak

def bridge(frames,degrees,poses):
    # Compare the actual picture to both surrounding Katana anchors. Their
    # weights vary linearly with distance in time, reaching 1 at each anchor.
    views={k:view(frames[k],degrees[k]) for k in range(715,1021)}
    q=poses.copy()
    scores=np.ones((1031,3))
    for i in K:
        scores[i,2]=0
        j=i-i%5
        if i==j:continue
        u,p=match(views[i],views[j])
        v,r=match(views[i],views[j+5])
        a,b=poses[j]+u,poses[j+5]+v
        q[i]=a+(b-a)*(i-j)/5
        scores[i]=p,r,np.linalg.norm(a-b)
    return q,scores

def compute(frames):
    dark=load('straight-centroids')
    assert np.array_equal(dark['wmv'],np.arange(1031))
    xy=np.column_stack([dark['x'],dark['y']])-center
    ref=load('bank-rise')
    rows,stats=[],[]
    for name,deg,poses in fits():
        q,scores=bridge(frames,deg,poses)
        a=np.deg2rad(deg)
        z=q+rotation(xy,a)
        ring=q+rotation(np.tile([0,-RADIUS],(len(a),1)),a)
        if name in ['bank','projected']:
            old=ref[ref['method']==name]
            np.testing.assert_allclose(poses[867,1]-poses[830:1016,1],old['ring_residual'],atol=.00002)
        for i in K:
            rows.append(dict(method=name,frame=i+1,wmv_zero=int(i),time_s=i*1001/30000,
                  cutout=int((i-K[0])%10==0),katana_anchor=int(i%5==0),level_ccw_deg=deg[i],
                  pivot_x=q[i,0]-q[867,0],pivot_up=q[867,1]-q[i,1],
                  object_x=z[i,0]-q[867,0],object_up=q[867,1]-z[i,1],
                  symbol_x=ring[i,0]-q[867,0],symbol_up=q[867,1]-ring[i,1],
                  interpolated_x=poses[i,0]-poses[867,0],interpolated_up=poses[867,1]-poses[i,1],
                  corr_before=scores[i,0],corr_after=scores[i,1],anchor_gap=scores[i,2]))
        for first,last in [(717,1017),(717,868),(868,925),(925,1017),(976,996),(996,1006)]:
            j,k=first-1,last-1
            stats.append(dict(method=name,full_drop_deg=poses[-1,1]*.35/428,first=first,last=last,
                        pivot_up=q[j,1]-q[k,1],object_up=z[j,1]-z[k,1],symbol_up=ring[j,1]-ring[k,1],
                        interpolated_up=poses[j,1]-poses[k,1],pivot_left=q[j,0]-q[k,0]))
        print(name,'lowest correlation',scores[K,:2].min(),'95% gap',np.percentile(scores[K,2],95))
    assert len(rows)==4*301
    save('pivot',rows)
    save('pivot-intervals',stats)
    return rows
if __name__=='__main__':compute(decode())
