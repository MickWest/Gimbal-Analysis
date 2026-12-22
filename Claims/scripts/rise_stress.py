"""Reproduce sensitivity checks against the saved video measurements."""
import numpy as np
import frame_timing as ft
from jet import Project,offsets,prior,az,D,unit
from cloud_parallax import PARAMS,SPEED,HEADING
from rise_control import model
from redline import save
from panorama_rise import load

def tests():
    track=load('rise-control')
    assert len(track)==216
    left=track['direct_left']
    up=track['direct_up']
    delta=np.hypot(left,up)-np.hypot(track['predicted_left'],track['predicted_up'])
    cuts=[]
    for k in [811,868,925]:
        mask=abs(track['first']-k)<=5
        assert mask.sum()==72
        v=delta[mask]
        if k==811:assert np.min(v)>1.33
        if k==925:assert np.max(v)<-.96
        for method in ['all','projected','additive','bank','streak']:
            sub=delta[mask if method=='all' else mask&(track['method']==method)]
            cuts.append(dict(first=k,last=k+57,method=method,rows=len(sub),
                             min_px=sub.min(),max_px=sub.max(),median_px=np.median(sub)))
    save('rise-lengths',cuts)

    # Reproject the same frozen trajectory onto S02's five earlier windows.
    m=Project(PARAMS,np.arange(705,925),anchor=867)
    _,*axes=m.project(SPEED,HEADING,return_geometry=True)
    prior_rows=[]
    for t in load('jet-prior'):
        i,j=int(t['start']),int(t['frame'])
        x,y=model(m,axes,i-705,j-705,np.array([-30.5,94.])-offsets([i])[0])
        prior_rows.append(dict(first=i+1,last=j+1,observed_left=-t['relative_right'],predicted_left=x,
                               observed_up=t['relative_up'],predicted_up=y,
                               left_error=-t['relative_right']-x,up_error=t['relative_up']-y))
    save('rise-backward',prior_rows)
    assert all(row['left_error']>0 for row in prior_rows)
    earlier=load('jet-video')
    from dataclasses import replace
    rms=lambda p:np.sqrt(np.mean(p**2))
    for nm in [25.,30.]:
        _,curve=prior(replace(PARAMS,nm=nm))
        print('Prior track at',nm,'NM. Direct RMS right, up',rms(earlier['relative_right']-curve[:,0]),
              rms(earlier['relative_up']-curve[:,1]))
    p=Project(PARAMS,np.array([0,867,924,1030]))
    _,fwd,_,_=p.project(SPEED,HEADING,return_geometry=True)
    u=p.local.inv().apply(fwd)[0]
    print('First bearing (deg), reconstruction',np.arctan2(u[0],u[1])/D,az(0))

    # Exploratory changes to two assumptions, never a replacement for a timed radar track.
    settings=[]
    original=(ft.along,ft.normal,ft.wind)
    try:
        for heading,speed,smooth in [(-20,120,False),(-27.9,120,False),(-20,100,False),(-20,100.2,False),(-20,100,True)]:
            ft.along=ft.vec(heading)
            ft.normal=np.array([ft.along[1],-ft.along[0]])
            ft.wind=-speed*ft.vec(-35)
            camera=ft.observer(ft.F,np.interp(ft.F,ft.L,ft.bank),np.interp(ft.F,ft.L,ft.V))
            case=ft.replay(camera,curved=smooth)
            v=case['v']
            def crossings(a):
                return ' '.join(str(j) for j in ft.F[1:-1][np.signbit(a[:-1])!=np.signbit(a[1:])])
            a,b=867,924
            gain=case['model_height_ft'][b]-case['model_height_ft'][a]
            closure=(case['range_nm'][b]-case['range_nm'][a])*np.sin((-2+.05*a/1040)*ft.D)*ft.FT
            settings.append(dict(heading_deg=heading,wind_kt=speed,scan='pchip' if smooth else 'linear',
                   ground_crossings=crossings(v['ground_along_kt']),air_crossings=crossings(v['air_along_kt']),
                   gain_ft=gain,closure_at_start_angle_ft=closure,angle_at_final_range_ft=gain-closure))
    finally:
        ft.along,ft.normal,ft.wind=original
    save('rise-crossings',settings)
    native=load('panorama-native')
    slope_rows=[]
    for name in ['projected','additive']:
        w=native[native['method']==name]
        for mid in (863,868,873):
            j=mid-771
            x,y=w['patch_left'],w['patch_up']
            slope=np.polyfit(x[j-57:j+1],y[j-57:j+1],1)[0]
            continued=(x[j+57]-x[j])*slope
            rise=y[j+57]-y[j]
            slope_rows.append(dict(method=name,start=mid,end=mid+57,previous_start=mid-57,
                  observed_up=rise,continued_up=continued,excess_up=rise-continued))
    save('rise-excess',slope_rows)
    # Hybrid stress test. Treat S08 angles as local directions in
    # S11's observer geometry, without assuming a physical range for the target.
    idx=np.array([867,924])
    scan=np.interp(idx+1,ft.L[ft.valid],ft.scan[ft.valid])
    azimuth=-ft.az[:5].mean()-.35*(scan-ft.scan[0])
    elevation=-2+.05*idx/1040
    hybrid=[]
    phi=azimuth*D
    e=elevation*D
    for altitude,dz in [(14000,0),(15000,0),(16000,0),(15000,6.006)]:
        p=replace(PARAMS,cloud_ft=altitude,el=elevation[0],az_adjust=azimuth[0]-az(867))
        m=Project(p,idx)
        fwd=m.local.apply(np.column_stack([np.cos(e)*np.sin(phi),np.cos(e)*np.cos(phi),np.sin(e)]))
        right=unit(np.cross(fwd,m.up))
        down=np.cross(fwd,right)
        cloud=m.cloud[-1]+dz*unit(m.cloud[-1]+m.camera[-1])
        left,up=m.f*np.array([cloud@right[-1],cloud@down[-1]])/(cloud@fwd[-1])-m.xy
        hybrid.append(dict(altitude_ft=altitude,imposed_cloud_ascent_m=dz,
                           ray_rise_px=m.f*(e[-1]-e[0]),predicted_left=left,predicted_up=up,
                           direct_left=-earlier['relative_right'][-1],direct_up=earlier['relative_up'][-1]))
    save('rise-ramp',hybrid)
    return track,delta

if __name__=='__main__':tests()
