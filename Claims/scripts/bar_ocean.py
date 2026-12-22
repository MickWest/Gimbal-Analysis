"""Replay the two existing Go Fast scenes against the original 18,021 post-lock water matches."""
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.spatial.transform import Rotation
from jet import norm,unit,FT
from bar_calibration import F,load,save
root=Path('data/gofast')
def source(path):
    b=(root/path).read_bytes()
    print(path,hashlib.sha256(b).hexdigest())
    return json.loads(b)
def dot(x,y):return np.sum(x*y,axis=-1)
def mv(a,x):return np.einsum('nij,nj->ni',a,x)
def rms(v):return np.sqrt(np.mean(dot(v,v)))
def run():
    data=np.loadtxt(root/'water.csv',delimiter=',',skiprows=1)
    i,j=data[:,:2].astype(int).T
    assert len(i)==18021 and (i.min(),j.max())==(370,1031) and max(j-i)==5
    table=load('cal-integrals')
    b=table[table['video']==F]
    tests=load('cal-ocean')
    results=[]
    axes=np.array([6378137.,6378137.,6356752.314245])
    for model in ('angle527','angle700'):
        t=source('scene'+model[-3:]+'.json')
        cx,cy,f=t['source_intrinsics']
        p=np.array(t['platform_ecef_m'])
        target=np.array(t['target_ecef_m'])
        basis=np.array(t['camera_basis_ecef'])
        vertical=unit(p/axes**2)
        old_ray=unit(target-p)
        assert np.max(np.abs(norm(np.array(t['frame_center_ecef_m'])[370:]/axes)-1))<1e-7
        def project(h):
            # Hold target coordinates fixed. The smallest rigid rotation that
            # retracks the target changes no separate roll parameter.
            cam=p+vertical*h[:,None]*FT
            ray=unit(target-cam)
            cross=np.cross(old_ray,ray)
            rot=Rotation.from_rotvec(cross/np.sinc(np.arcsin(norm(cross))[:,None]/np.pi))
            matrix=rot.as_matrix()@basis
            v=mv(matrix.transpose(0,2,1),ray)
            xy=np.column_stack([cx+f*v[:,0]/v[:,2],cy-f*v[:,1]/v[:,2]])
            np.testing.assert_allclose(xy[370:],t['source_target_pixels_fitted'],atol=.001,rtol=0)
            raw=np.column_stack([data[:,2]-cx,cy-data[:,3],np.full(len(i),f)])
            d=mv(matrix[i],raw)
            a=cam[i]/axes;u=d/axes
            y=-dot(a,u);z=dot(a,a)-1.
            dist=z/(y+np.sqrt(y*y-dot(u,u)*z))
            world=cam[i]+dist[:,None]*d
            v=mv(matrix[j].transpose(0,2,1),world-cam[j])
            return np.column_stack([cx+f*v[:,0]/v[:,2],cy-f*v[:,1]/v[:,2]])
        ref=project(np.zeros(len(p)))
        for row in tests[tests['model']==model]:
            # WMV 369 corresponds to fitted-crop frame 370. Anchor at this instant.
            dh=np.r_[0.,0.,(b[model]-b[model][368])*row['gain']]
            v=project(dh)
            err=v-data[:,4:6]
            results.append(dict(model=model,scale=row['scale'],matches=len(v),water_rms=rms(err),
                change_rms=rms(v-ref),max_change=norm(v-ref).max(),
                one_frame_change=rms((v-ref)[j-i==1]),five_frame_change=rms((v-ref)[j-i==5])))
    save('pairs',results)
if __name__=='__main__':run()
