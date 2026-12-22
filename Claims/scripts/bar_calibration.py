"""Test the blue-line gain using two WMV altitude readouts. Run from Claims/."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from arms import decode, names, O
from jet import platform, FPS, FT, D, norm
from panorama_rise import load

N=1031
ix=np.arange(N)
G,F=names
cases=['time','angle527','angle700']
def save(key,rows):
    with (O/('cal-'+key+'.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(float(v),9) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})

def export():
    # Only model distances and angles. No geographic location is used.
    src=Path('data/gofast')
    both=[dict(frame=i+1) for i in range(N)]
    for branch in ('527','700'):
        path=src/f'scene{branch}.json'
        print(path.name,hashlib.sha256(path.read_bytes()).hexdigest())
        t=json.loads(path.read_text())
        assert t['first_fitted_frame']==370 and t['frames']==list(range(1033))
        # Crop 0 black. First pure WMV altitude change at 636 maps to crop 637.
        # Use crop 2..1032 for the 1..1031 WMV positions.
        p=np.array(t['platform_ecef_m'])[2:]
        obj=norm(np.array(t['target_ecef_m'])[2:]-p)
        ocean=norm(np.array(t['frame_center_ecef_m'])[2:]-p)
        ds=np.r_[0,norm(np.diff(p,axis=0))]
        elev=np.array(t['camera_elevation_rad'])[2:]
        press=np.array(t['platform_pressure_altitude_ft'])[2:]
        assert len(p)==N and np.all(ocean[368:]>obj[368:])
        for j,r in enumerate(both):
            r.update({k+'_'+branch:x for k,x in
             dict(step_m=ds[j],range_m=obj[j],water_m=ocean[j],el_rad=elev[j],
                focal=t['source_intrinsics'][2],pressure_ft=press[j]).items()})
    with (src/'altitude.csv').open() as f:alt=np.array([r['altitude'] for r in csv.DictReader(f)])[2:]
    print('Crop aligned clean changes',np.where(alt[1:]!=alt[:-1])[0]+2)
    save('gofast',both)

def check_digits(name,a):
    # Classify every other raster row separately. These examples were read by eye.
    src=decode(name)[:,418:438,450:466].astype(float)
    t0,t1=(420,60) if name==G else (40,860)
    scores=[]
    for parity in [0,1]:
        u=src[:,parity::2].copy()
        u-=u.mean((1,2),keepdims=True)
        u/=norm(u.reshape(N,-1))[:,None,None]
        a0,a1=[np.median(u[i-4:i+5],axis=0) for i in (t0,t1)]
        scores.append(((u-(a0+a1)/2)*(a1-a0)).sum((1,2))/np.sum((a1-a0)**2))
    score=np.array(scores)
    assert np.min(abs(score))>.15
    sets=np.where(score>0,25010,25000)
    clean=np.where(sets[0]==sets[1],sets[0],-1)
    assert np.array_equal(clean,a['altitude_ft'])
    assert sum(clean<0)==(0 if name==G else 17)
    return sets,clean

def integrated(line,weights):
    return np.r_[0.,np.cumsum(-.5*(line[1:]+line[:-1])*weights)]

def slope(x,y):
    return np.sum((x-x.mean())*(y-y.mean()))/np.sum((x-x.mean())**2)

def fit_error(x,y,k):
    # With an arbitrary per-video starting height the smallest extra bin half-width
    # equals half the residual range minus 5, floored at zero.
    return max(0.,.5*np.ptp(y-k*x)-5.)

def limit(x,y,extra):
    # Each pair yields k (x_i - x_j) <= y_i - y_j + 10 + 2 extra.
    dx=x[:,None]-x
    m=dx>1e-12
    q=(y[:,None]-y+10.+2.*extra)[m]/dx[m]
    return q.min()

def free_zero(samples,extra,zero_bound=None):
    # A shared zero bias enters as gain * zero. Intercepts are distinct.
    A=[]; B=[]
    for j,(x,s,y) in enumerate(samples):
        a=np.column_stack([x,s,np.ones_like(x)*(j==0),np.ones_like(x)*(j==1)])
        A.extend([a,-a])
        B.extend([y+5+extra,-y+5+extra])
    if zero_bound is not None:
        A.append(np.array([[-zero_bound,1,0,0],[-zero_bound,-1,0,0]]))
        B.append([0.,0.])
    r=linprog([-1,0,0,0],A_ub=np.vstack(A),b_ub=np.concatenate(B),
        bounds=[(0,None),(None,None),(None,None),(None,None)],method='highs')
    assert r.success
    return max(0.,r.x[0]),r.x[1]/r.x[0] if r.x[0]>1e-8 else np.nan

def run():
    a=load('arms-video')
    gf=load('cal-gofast')
    traces=[];trans=[];summary=[];checks=[];bounds=[];directions=[];lines={}
    inputs={}
    for name in names:
        b=a[a['video']==name]
        assert np.array_equal(b['frame'],ix+1)
        sets,alt=check_digits(name,b)
        moves=np.flatnonzero(np.diff(sets[0]))+1
        # One observation per refresh cycle, skip incomplete cycles at the ends.
        phase=moves[0]%6
        assert all(moves%6==phase)
        at=np.arange(phase,N-5,6)
        assert np.all(alt[at]>0)
        assert np.array_equal(sets[0,at[1:]]!=sets[0,at[:-1]],np.isin(at[1:],moves))
        y=alt[at].astype(float)-25000
        main=b['centered_offset']
        valid=b['accepted']==1
        t=integrated(main,np.full(N-1,1/FPS))
        for i in moves:
            trans.append(dict(video=name,first_clean=i+1,mixed_frame=i if alt[i-1]<0 else '',
               from_ft=sets[0,i-1],to_ft=alt[i],bar=main[i],integral=t[i],
               gap_previous_update=main[i-6],gap_at_update=main[i]))
        c={}
        for case in cases:
            time=case=='time'
            if time:w=np.full(N-1,1/FPS)
            elif name==G:w=norm(np.diff(platform(ix),axis=0))/FT*D
            else:w=gf['step_m_'+case[-3:]][1:]/FT*D
            s=np.r_[0.,np.cumsum(w)]
            x=integrated(main,w)
            c[case]=x
            inputs[name,case]=(x,s,at,y,w)
            u=x[at]
            hi=at[y>0];lo=at[y==0]
            late=hi[x[hi].argmin()];early=lo[x[lo].argmax()]
            dif=x[early]-x[late]
            summary.append(dict(video=name,model=case,refresh_samples=len(at),changes=len(moves),
                start=x[0],end=x[-1],span=np.ptp(x),at_min=x.argmin()+1,at_max=x.argmax()+1,
                endpoint_gain=(alt[-1]-alt[0])/x[-1],center_LS=slope(u,y),
                low_readout_frame=early+1,high_readout_frame=late+1,reversed_span=dif,
                conflict_fraction=np.mean(x[hi,None]<=x[lo]),same_bin_limit=min(10/np.ptp(x[lo]),10/np.ptp(x[hi]))))
            # An increase across consecutive refresh samples requires the true bar zero
            # to exceed the travel-weighted mean offset over that span. A decrease requires less.
            for lag in range(-30,31):
                # A positive lag means altitude is late relative to the bars.
                m=moves-lag
                assert m.min()>=6 and m.max()<N
                rises=alt[moves]==25010
                q=-(x[m]-x[m-6])/(s[m]-s[m-6])
                L=q[rises].max();U=q[~rises].min()
                directions.append(dict(video=name,model=case,lag=lag,required_min_zero=L,
                    required_max_zero=U,gap=L-U,up_at=moves[rises][np.argmax(q[rises])]+1,
                    down_at=moves[~rises][np.argmin(q[~rises])]+1))
            for key in ['centered_offset','chart_offset','raw_offset','nominal_center','moving_center']:
                arr=b[key] if key in ['centered_offset','chart_offset'] else np.interp(ix,ix[valid],b[key][valid])
                v=integrated(arr,w)
                for lag in [-30,-15,-6,0,6,15,30]:
                    keep=(at-lag>=0)&(at-lag<N)
                    p=v[at[keep]-lag]; h=y[keep]
                    checks.append(dict(video=name,model=case,key=key,lag=lag,end=v[-1],span=np.ptp(v),
                        center_LS=slope(p,h),limit0=limit(p,h,0.),limit1=limit(p,h,1.)))
        for i in ix:
            traces.append(dict(video=name,frame=i+1,time_s=i/FPS,offset=main[i],
                    chart=b['chart_offset'][i],even_ft=sets[0,i],odd_ft=sets[1,i],
                    clean_ft=alt[i] if alt[i]>0 else '',refresh=int(i in at),**{k:v[i] for k,v in c.items()}))
    for case in cases:
        blocks=[]
        for name in names:
            x,s,at,y,_=inputs[name,case]
            blocks.append((x[at],s[at],y))
        joint=sum(np.sum((x-x.mean())*(y-y.mean())) for x,s,y in blocks)/sum(np.sum((x-x.mean())**2) for x,s,y in blocks)
        gf_gain=10./inputs[F,case][0][-1]
        for extra in [0.,.25,.5,1.,2.,3.,5.]:
            gs=[limit(x,y,extra) for x,s,y in blocks]
            a0,_=free_zero(blocks,extra,.25)
            a1,offset=free_zero(blocks,extra)
            row=dict(model=case,extra_ft=extra,gimbal=gs[0],gofast=gs[1],joint=min(gs),
                    joint_zero_quarter=a0,joint_zero_free=a1,zero_at_free_max=offset,
                    center_LS_joint=joint,GF_endpoint_gain=gf_gain)
            for name in names:
                x,s,at,y,_=inputs[name,case]
                row[name+'_error_at_GF_gain']=fit_error(x[at],y,gf_gain)
                row[name+'_gain_times_end']=gf_gain*x[-1]
            bounds.append(row)
    assert min(x['gap'] for x in directions)>0
    assert max(x['limit0'] for x in checks)==0
    for key,rows in [('integrals',traces),('changes',trans),('fits',summary),('bounds',bounds),
            ('variants',checks),('clock',directions)]:
        save(key,rows)
    return inputs

if __name__=='__main__':
    if '--export' in sys.argv:export()
    else:run()
