"""Conditional sensitivity. No target or camera parameter is optimized."""
import json
from pathlib import Path
import numpy as np
from bar_calibration import G,F,load,save
import straight as st
import three_fit as m
from jet import FT,NM,D,unit,norm,bearing

def project(links,model,dh):
    # Rebuild the observer for the same frozen horizontal track and reproject
    # the original cloud pairs. The local camera radius now depends on frame.
    params=model['parameters']
    x=np.array([params[k] for k in st.names if k in params])
    ref=links.simulate(x,True)
    nm,kt,heading,el,cloud,wind,wdir,az0,fov,roll,pitch,ratio=x[:12]
    yaw=links.yaw/ratio
    air=ratio*links.tas[:,None]*np.column_stack([np.sin(yaw),np.cos(yaw),np.zeros(len(yaw))])
    steps=np.cumsum((air+st.VEL)*(10/st.FPS),axis=0)
    dp=np.column_stack([np.interp(st.F,st.F[::2],np.r_[0,v]) for v in steps.T])
    pos=st.track(st.O*st.Z,dp)
    up=unit(pos)
    origin=pos+up*(dh[st.F]*FT)[:,None]
    ray=unit(ref['ray']*(ref['range']*NM)[:,None]-(origin-pos))
    right=unit(np.cross(ray,up))
    down=np.cross(ray,right)
    i,j=links.i,links.j
    dr=ref['angle']
    f=428/(2*np.tan(fov*D/2))
    p=st.rotate(links.p,dr[i])
    s=unit(ray[i]+(p[:,:1]*right[i]+p[:,1:]*down[i])/f)
    radius=st.R+cloud*FT
    b=-st.dot(s,origin[i])
    c=st.dot(origin[i],origin[i])-radius**2
    length=c/(b+np.sqrt(b*b-c))
    assert np.all(length>ref['range'][i]*NM)
    pt=origin[i]+s*length[:,None]
    axis=np.cross(st.Z,-bearing(wdir))
    angle=links.dt*wind*st.KNOT/radius
    pt+=np.sin(angle)[:,None]*np.cross(axis,pt)+(1-np.cos(angle))[:,None]*((pt@axis)[:,None]*axis-pt)
    v=pt-origin[j]
    out=f*np.column_stack([st.dot(v,right[j]),st.dot(v,down[j])])/st.dot(v,ray[j])[:,None]
    xy=links.solve(st.rotate(out,-dr[j])-links.p)
    if np.max(np.abs(dh))<1e-10:np.testing.assert_allclose(xy,ref['pos'],atol=.0001,rtol=0)
    return st.interpolate(xy)

def near_effect(dh):
    # Locally anchor to the same frame 868 origin used in the three-interval test.
    base=m.M.camera.copy()
    v=m.NEAR[0]*(m.load('timing-frames')['range_nm'][m.F-1,None]*NM)
    fixed=base+v
    q=m.load('three-fits')
    jet=q[q['model']=='jet_level'][0]
    x=[jet[k] for k in ('nm_868','air_kt','heading')]
    def pred():
        s=m.Sample()
        return np.stack([s.predict(a)[:,1] for a in [m.jet_axes(x),m.basis(fixed-m.M.camera),m.NEAR]])
    y0=pred()
    try:
        m.M.camera=base+m.M.up*((dh[m.F-1]-dh[867])*FT)[:,None]
        return pred()-y0
    finally:m.M.camera=base

def ocean(gf,branch,dh):
    # Hold the target fixed and the sea point at the old center. Calculate
    # instantaneous differential elevation from a small observer displacement.
    i=368
    h=(dh-dh[i])*FT
    el=gf['el_rad_'+branch]
    def delta(key):
        r=gf[key+'_'+branch]
        return np.arctan2(r*np.sin(el)-h,r*np.cos(el))-el
    shift=gf['focal_'+branch]*(delta('range_m')-delta('water_m'))
    use=slice(i,None)
    return dict(locked_end_ft=dh[-1]-dh[i],locked_max_change_ft=max(abs(dh[use]-dh[i])),
        max_disp_px=max(abs(shift[use])),end_disp_px=shift[-1],
        max_vertical_speed_kt=max(abs(np.diff(h[use])))*st.FPS/st.KNOT,
        max_fpa_deg=(abs(np.arctan(np.diff(h[use])/gf['step_m_'+branch][i+1:]))/D).max())

def run():
    a=load('cal-integrals')
    g,f=[a[a['video']==s] for s in [G,F]]
    gf=load('cal-gofast')
    noise=load('cal-noise')
    models=json.loads(Path('data/straight-fit.json').read_text())['models']
    links=st.Links(group=False)
    out=[];motion=[];full=[]
    for case in ['angle527','angle700']:
        series=noise[(noise['model']==case)&(noise['videos']=='GIMBAL+GOFAST')]
        for k,gain in [('flat',0.),*[(f'sigma_{r["sigma_ft"]}',r['gain']) for r in series],
                       ('GF_endpoints',10./f[case][-1])]:
            dh=gain*g[case]
            effect=near_effect(dh)
            out.append(dict(model=case,scale=k,gain=gain,G_end_ft=dh[-1],G_low_ft=dh.min(),
                 G_late_dip_ft=dh[810]-dh[810:982].min(),G_turn_dh_ft=dh[924]-dh[867],
                 G_max_fpa_deg=gain*abs(g['offset']).max(),
                 **{name+'_'+span+'_px':effect[i,j] for i,name in enumerate(['far','near','rays'])
                    for j,span in enumerate(['before','during','after'])}))
            motion.append(dict(model=case,scale=k,gain=gain,F_end_ft=gain*f[case][-1],
                **ocean(gf,case[-3:],gain*f[case])))
            for key in ['nominal','smooth']:
                path=project(links,models[key],dh)
                rms=st.rms(path-links.all)
                if k=='flat':np.testing.assert_allclose(rms,models[key]['rms'],atol=.001,rtol=0)
                full.append(dict(model=case,scale=k,track=key,rms_left=rms[0],rms_up=rms[1],
                                 end_up=path[-1,1],middle_up=path[924,1]-path[867,1]))
    save('gimbal',out)
    save('ocean',motion)
    save('full',full)
if __name__=='__main__':run()
