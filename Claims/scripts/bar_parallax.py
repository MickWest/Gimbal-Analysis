"""Conditional sensitivity to observer motion. No conversion from display pixels to feet is assumed known."""
import csv
from pathlib import Path
import numpy as np
from jet import platform
from three_fit import (M, NEAR, F, END, ANCH, FT, NM, Sample, basis, norm,
                       jet_axes, near_local, fit, fit_near, minimax, load, measure, as_sample)

def write(name,rows):
    with Path('out/bar-'+name+'.csv').open('w') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(float(v),6) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})

def profile(bars,key):
    # If the signed gap is proportional to downward flight path angle,
    # integrate gap times horizontal distance in the small-angle limit.
    # Fix the overall size by a hypothetical drop from 811 to the local low.
    h=bars[key]
    ds=norm(np.diff(platform(bars['wmv_zero']),axis=0))
    z=np.r_[0.,-np.cumsum(.5*(h[1:]+h[:-1])*ds)]
    z-=z[810]
    z/=(-z[810:982].min())
    return z

def run():
    bars=load('arms-video')[:1031]
    assert np.all(bars['video']=='GIMBAL') and np.all(bars['altitude_ft'][530:]==25010)
    assert bars['altitude_ft'][529]==25000
    samples=load('three-frames')[:171]
    original={q['model']:q for q in load('three-fits')}
    base=M.camera.copy()
    # Freeze the modeled 3D positions implied by the reference directions and range.
    # Alternatively keep the published directions fixed and let the points move.
    physical=base+NEAR[0]*(load('timing-frames')['range_nm'][F-1,None]*NM)
    def old(name):
        q=original[name]
        p=[q['nm_868'],q['air_kt'],q['heading']]
        if name=='jet_arch':p.append(q['height_parameter_ft'])
        if name=='near_jerk':
            p=[q[k] for k in ['near_ground_kt_868','near_accel_mps2','near_vertical_fps','jerk_mps3']]
        return np.array(p)
    trials=[]
    scales=[]
    for key in ('centered_offset','raw_offset','nominal_center'):
        z=profile(bars,key)
        ix=END-1
        scales.append(dict(indicator=key,low_frame=811+np.argmin(z[810:982]),before_ft=z[ix[1]],
            during_ft=z[ix[2]]-z[ix[1]],after_ft=z[ix[3]]-z[ix[2]],span_531_1031_ft=np.ptp(z[530:]),
            limit_if_10ft_bin=10/np.ptp(z[530:])))
        for drop in ([0.,1.,2.,3.,3.5,5.] if key=='centered_offset' else [3.]):
            # Anchor the camera at 868 as in the earlier study. Change height only.
            dh=drop*(z[F-1]-z[ANCH-1])
            M.camera=base+M.up*dh[:,None]*FT
            s=Sample()
            movie=as_sample(samples)
            def evaluate(name,mode,axes,params=None):
                pred=s.predict(axes)
                err=pred-s.obs
                scores=measure(err)
                full=measure(movie.predict(axes)-movie.obs)
                if drop==0 and mode=='frozen':
                    q=original['S08' if name=='same_rays' else name]
                    np.testing.assert_allclose([scores['max_2d'],full['rms_2d']],
                          [q['max_2d'],q['frames_rms_2d']],atol=.00005,rtol=0.)
                p=[] if params is None else list(params)
                trials.append(dict(indicator=key,drop_ft=drop,model=name,mode=mode,
                    **{'p'+str(i+1):v for i,v in enumerate(p+['']*(4-len(p)))},
                    **{k+'_'+a:pred[i,j] for i,k in enumerate(['before','during','after'])
                        for j,a in enumerate(['left','up'])},
                    **scores,frames_rms=full['rms_2d'],frames_max=full['max_2d']))
            evaluate('S08','frozen',basis(physical-M.camera))
            evaluate('same_rays','frozen',NEAR)
            for name,kind in [('jet_level','level'),('jet_arch','arch'),('near_jerk','jerk')]:
                near=name=='near_jerk'
                fn=near_local if near else jet_axes
                x=old(name)
                evaluate(name,'frozen',fn(x,kind),x)
                if key!='centered_offset':continue
                ls=fit_near if near else fit
                for mode,p in [('refit_endpoints',minimax(s,kind,near)),('refit_frames',ls(movie,kind))]:
                    evaluate(name,mode,fn(p,kind),p)
    M.camera=base
    assert len(trials)==76 and len(scales)==3
    write('sensitivity',trials)
    write('scale',scales)
if __name__=='__main__':run()
