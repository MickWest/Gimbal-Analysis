"""S13. One camera, three adjacent 57-frame intervals, left/up positive.
Run from Claims/. The allowed target parameters never change camera calibration.
"""
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import least_squares, minimize
import frame_timing as paper
from jet import Project, FPS, KNOT, NM, FT, D, Z, norm, unit, bearing
from cloud_parallax import PARAMS, SPEED, HEADING
from redline import save
from panorama_rise import load

LO,HI=806,987
F=np.arange(LO,HI+1)
ANCH=868
T=(F-ANCH)/FPS
END=np.array([811,868,925,982])
DT=57/FPS
M=Project(PARAMS,F-1,anchor=ANCH-1)
PIV=load('pivot')
CROPS=load('jet-crops')
CONTROL=load('rise-control')
def dot(a,b):return (a*b).sum(axis=-1)
def basis(v):
    f=unit(v)
    r=unit(np.cross(f,M.up))
    return f,r,np.cross(f,r)
def direction(heading):
    return np.column_stack([np.sin(heading*D),np.cos(heading*D),np.zeros_like(heading)])
def advance(cloud,delta):
    # Parallel transport horizontal displacement at Z to each starting surface point.
    r=norm(cloud)[:,None]
    up=cloud/r
    tangent=delta-(dot(delta,up)/(1+up[:,2]))[:,None]*(up+Z)
    theta=norm(delta)[:,None]/r
    return cloud*np.cos(theta)+tangent*np.sinc(theta/np.pi)

def near_axes():
    # Exactly the S08 prescribed rays (also used by the paper's other range).
    scan=np.interp(F,paper.L[paper.valid],paper.scan[paper.valid])
    az=-paper.az[:5].mean()-.35*(scan-paper.scan[0])
    e=(-2+.05*(F-1)/1040)*D
    f=M.local.apply(direction(az)*np.cos(e[:,None])+Z*np.sin(e[:,None]))
    return basis(f)
NEAR=near_axes()

def jet_axes(x,kind='level',onset=925,el=-2.,az=None,info=False):
    # x = range, true airspeed, air heading, optional height terms in feet.
    slant,speed,heading=x[:3]
    ray=bearing(M.az if az is None else az)*np.cos(el*D)+Z*np.sin(el*D)
    initial=M.origin+slant*NM*ray
    delta=(speed*KNOT*bearing(heading)+M.wind)*T[:,None]
    z=np.zeros_like(T)
    tail=np.maximum(0.,(F-onset)/(982-onset))
    if kind in ('climb','signed'):z=x[3]*tail**2
    if kind=='arch':
        # Equal starting and ending height. x[3] is peak height relative to those ends.
        z=x[3]*(.25-(T/DT-.5)**2)/2.25

    j=M.transport(initial,delta,z*FT)
    v=j-M.camera
    if info:return j,v,z
    return basis(v)

class Sample:
    def __init__(self,method='projected',crops=(1,),shift=0,pan=False,rows=None):
        self.method=method
        p=PIV[PIV['method']==method]
        def col(k):return np.interp(F,p['frame'],p[k])
        self.offset=np.stack([col('object_x')-col('pivot_x'),col('pivot_up')-col('object_up')],axis=1)
        if rows is None:
            q=CONTROL[(CONTROL['method']==method)&np.isin(CONTROL['crop'],crops)&
                      np.isin(CONTROL['first'],END[:-1]+shift)]
            self.i=q['first']-LO
            self.j=q['last']-LO
            self.crop=q['crop']
            field='panorama' if pan else 'direct'
            self.obs=np.column_stack([q[field+'_left'],q[field+'_up']])
        else:
            self.i,self.j,self.crop,self.obs=rows
        box=CROPS[self.crop-1]
        self.uv=np.column_stack([box['x']+(box['w']-1)/2-280,box['y']+(box['h']-1)/2-180])-self.offset[self.i]
        self.org=M.camera[self.i]
        self.dt=(self.j-self.i)/FPS
    def predict(self,axes,height=15000.,wind=17.,source=-65.,vertical=0.,check=False):
        i,j=self.i,self.j
        f,r,d=axes
        ray=unit(f[i]+(r[i]*self.uv[:,:1]+d[i]*self.uv[:,1:])/M.f)
        b=-dot(self.org,ray)
        rad=M.radius+np.asarray(height)*FT
        c=dot(self.org,self.org)-rad*rad
        disc=b*b-c
        if np.min(disc)<=0:raise ValueError('Cloud layer missed')
        distance=c/(b+np.sqrt(disc))
        cloud=self.org+ray*distance[:,None]
        drift=-wind*KNOT*bearing(source)*self.dt[:,None]
        moved=advance(cloud,drift)
        v=moved+unit(moved)*(self.dt*vertical)[:,None]-M.camera[j]
        if check:return distance/NM,norm(v)/NM
        pos=M.f*np.column_stack([dot(v,r[j]),dot(v,d[j])])/dot(v,f[j])[:,None]
        return pos-self.uv

def rms(err):return np.sqrt(np.mean(err**2,axis=0))
def fit(sample,kind='level',bounds=(20.,40.),onset=925,mask=None,scene=None,seed=None,el=-2.,az=None,full=False):
    lower=[bounds[0],150.,-180.]
    upper=[bounds[1],800.,180.]
    guess=[min(max(28.,bounds[0]),bounds[1]),350.,-66.]
    if kind=='climb':
        lower+=[0.];upper+=[30.];guess+=[1.]
    elif kind in ('signed','arch'):
        lower+=[-30.];upper+=[30.];guess+=[0.]
    if seed is not None:guess[:len(seed)]=seed
    fixed=bounds[0]==bounds[1]
    def expand(q):return np.r_[bounds[0],q] if fixed else q
    def fun(q):
        axes=jet_axes(expand(q),kind,onset,el,az)
        e=sample.predict(axes,**(scene or {}))-sample.obs
        if mask is not None:e=e[mask]
        return e.ravel()
    skip=int(fixed)
    res=least_squares(fun,guess[skip:],bounds=(lower[skip:],upper[skip:]),method='trf',
        diff_step=1.e-5,x_scale='jac',ftol=1.e-10,xtol=1.e-10,gtol=1.e-9,max_nfev=120)
    assert res.success,res.message
    return expand(res.x)
def near_local(x,kind='level',info=False):
    # Flexible near control. Set the range and direction at 868 from S08.
    # Hold the horizontal ground line at -20 degrees and fit the motion along it.
    a=ANCH-LO
    initial=M.origin+NEAR[0][a]*NEAR_NM*NM
    along=x[0]*KNOT*T+.5*x[1]*T**2
    if kind=='jerk':along+=x[3]*T**3/6
    delta=bearing(-20.)*along[:,None]
    z=x[2]*T
    if kind=='arch':z=z+x[3]*(.25-(T/DT-.5)**2)/2.25
    p=M.transport(initial,delta,z*FT)
    if info:return p,p-M.camera,z
    return basis(p-M.camera)

NEAR_NM=float(load('timing-frames')[ANCH-1]['range_nm'])

def fit_near(s,kind='level',mask=None,scene=None):
    def res(x):
        a=s.predict(near_local(x,kind),**(scene or {}))-s.obs
        return (a[mask] if mask is not None else a).ravel()
    guess=[-75.,-9.,20.]+([0.] if kind in ('arch','jerk') else [])
    sol=least_squares(res,guess,diff_step=1e-5,x_scale=[50.,10.,20.,5.][:len(guess)],
            ftol=1.e-10,xtol=1.e-10,gtol=1.e-9)
    assert sol.success
    return sol.x

def series():
    # One fixed template per interval from the original WMV. Every subsequent picture
    # is independently matched to that start, with no per-frame calibration changes.
    from redline import decode
    from rise_control import direct
    frames=decode()
    rows=[]
    method='projected'
    q=PIV[PIV['method']==method]
    angles={r['frame']:r['level_ccw_deg'] for r in q}
    off=Sample().offset
    for crop,entry in enumerate(CROPS,1):
        box=tuple(int(entry[k]) for k in ('x','y','w','h'))
        for start,end in zip(END[:-1],END[1:]):
            for frame in range(start+1,end+1):
                obs,corr=direct(frames,angles,start,frame,box)
                left,up=obs-(off[frame-LO]-off[start-LO])
                rows.append(dict(start=start,frame=frame,crop=crop,observed_left=left,observed_up=up,corr=corr))
    save('three-frames',rows)
    return [as_sample(rows[171*k:171*(k+1)]) for k in range(6)]

def as_sample(rows):
    arr=lambda k:np.array([r[k] for r in rows])
    sample=Sample(rows=(arr('start')-LO,arr('frame')-LO,arr('crop'),
                         np.column_stack([arr('observed_left'),arr('observed_up')])))
    np.testing.assert_allclose(sample.obs[56::57],Sample(crops=(rows[0]['crop'],)).obs,atol=.00002)
    return sample
def measure(err):
    re=rms(err)
    size=norm(err)
    return dict(rms_left=re[0],rms_up=re[1],rms_2d=norm(re),max_2d=size.max())

def minimax(s,kind,near=False,scene=None,fixed=None,positive=False):
    # Minimize the maximum Euclidean miss across the three intervals.
    settings=scene or {}
    if near:
        fn=near_local
        x=fit_near(s,kind,scene=settings)
        bounds=[(-400.,400.),(-80.,80.),(-100.,100.)]
    else:
        fn=jet_axes
        x=fit(s,kind,scene=settings,bounds=(fixed,fixed) if fixed else (20.,40.))
        bounds=[(20.,40.),(150.,800.),(-180.,180.)]
    if kind!='level':bounds+=[(0. if positive else -30.,30.)]
    def complete(y):return np.r_[fixed,y] if fixed else y
    def loss(y):return norm(s.predict(fn(complete(y),kind),**settings)-s.obs)
    if fixed:x=x[1:];bounds=bounds[1:]
    init=np.r_[x,loss(x).max()+.01]
    opt=minimize(lambda y:y[-1],init,method='SLSQP',
        bounds=bounds+[(0.,100.)],constraints=dict(type='ineq',fun=lambda y:y[-1]-loss(y[:-1])),
        options={'eps':1.e-5,'ftol':1.e-7,'maxiter':150})
    assert opt.success and abs(opt.x[-1]-loss(opt.x[:-1]).max())<.0001,(kind,near,opt.message)
    return complete(opt.x[:-1])

def table(file,rows):
    with Path('out/three-'+file+'.csv').open('w') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(float(x),7) if isinstance(x,(float,np.floating)) else x for k,x in r.items()})


def calculate():
    s=Sample()
    samples=series()
    frames=samples[0]
    idx=END-LO
    all_frames=load('timing-frames')
    np.testing.assert_allclose(s.predict(NEAR)[1],np.array([114.32593,6.22588]),atol=.00003,rtol=0)
    # Reproduce the previous S11 and S12 comparisons before fitting.
    frozen=jet_axes([30,SPEED,HEADING])
    for law in ['projected','bank','additive','streak']:
        for h in [-5,0,5]:
            test=Sample(law,tuple(range(1,7)),shift=h)
            old=CONTROL[(CONTROL['method']==law)&np.isin(CONTROL['first'],END[:-1]+h)]
            np.testing.assert_allclose(test.predict(frozen),np.column_stack(
                [old['predicted_left'],old['predicted_up']]),atol=1e-5,rtol=0)
    # Confirm the S08 camera directions from the saved Fig. 6 positions at every shared anchor.
    ref=paper.points[np.isin(paper.points[:,0],F)]
    axes_check=M.local.inv().apply(NEAR[0])
    # S08 uses the model's numerical pi approximation. Allow for the original angle and range rounding.
    anchor_diff=norm(unit(ref[:,4:7]-ref[:,1:4])-axes_check[ref[:,0].astype(int)-LO])*M.f
    print('Maximum S08 ray difference at Fig. 6 anchors (px)',anchor_diff.max())
    assert anchor_diff.max()<.1
    track_rows=[]
    fit_rows=[]
    breakdown=[]
    timeline=[]
    variants=[]
    algos={}
    def report(name,x=None,kind='level',near=False,scene=None,criterion='fixed',onset=925,cam=None):
        scene=scene or {}
        params=cam or {}
        is_paper=x is None
        if is_paper:
            axes=NEAR
            dist=all_frames['range_nm'][F-1]
            z=all_frames['model_height_ft'][F-1]
        else:
            fn=near_local if near else jet_axes
            options={} if near else dict(onset=onset,**params)
            axes=fn(x,kind,**options)
            j,v,z=fn(x,kind,info=True,**options)
            dist=norm(v)/NM
            np.testing.assert_allclose(norm(j)-M.radius,(norm(j[ANCH-LO])-M.radius)+z*FT,atol=1e-5,rtol=0)
            if kind=='level' and not near:assert np.ptp(norm(j))<1e-5
        a,b=s.predict(axes,check=True,**scene)
        assert (a>dist[s.i]).all() and (b>dist[s.j]).all()
        ep=s.predict(axes,**scene)
        pr=frames.predict(axes,**scene)
        np.testing.assert_allclose(ep,pr[56::57],atol=1e-8)
        err=ep-s.obs
        sl=slice(idx[0],idx[-1]+1)
        air=not (near or is_paper)
        base=dist[ANCH-LO]
        av=axes[0]
        elev=np.arcsin(dot(av,M.up))/D
        fit_rows.append(dict(model=name,criterion=criterion,nm_868=base,cloud_ft=scene.get('height',15000),
                  air_kt=x[1] if air else '',heading=x[2] if air else '',
                  near_ground_kt_868=x[0] if near and not is_paper else '',
                  near_accel_mps2=x[1] if near and not is_paper else '',
                  near_vertical_fps=x[2] if near and not is_paper else '',
                  height_parameter_ft=x[3] if not is_paper and len(x)>3 and kind!='jerk' else '',
                  jerk_mps3=x[3] if kind=='jerk' else '',
                  height_span_ft=np.ptp(z[sl]),gain_ft=z[idx[-1]]-z[idx[0]],
                  start_elevation=elev[idx[0]],end_elevation=elev[idx[-1]],**measure(err),
                  **{'frames_'+k:v for k,v in measure(pr-frames.obs).items()}))
        for a,p in enumerate(ep):
            item=dict(model=name,first=END[a],last=END[a+1],
                      left=s.obs[a,0],up=s.obs[a,1],model_left=p[0],model_up=p[1],
                      error_left=err[a,0],error_up=err[a,1],error_2d=norm(err[a]))
            breakdown.append(item)
        for n,(i,k) in enumerate(zip(frames.i,frames.j)):
            timeline.append(dict(model=name,first=i+LO,frame=k+LO,left=frames.obs[n,0],up=frames.obs[n,1],
                                 model_left=pr[n,0],model_up=pr[n,1]))
        for i in range(idx[0],idx[-1]+1):
            track_rows.append(dict(model=name,frame=i+LO,nm=dist[i],up_from_811_ft=z[i]-z[idx[0]],elevation=elev[i]))
        algos[name]=(axes,scene)
        print(name,' '.join(f'{v:.3f}' for v in measure(err).values()))
    report('S08',near=True)
    report('S11',[30.,SPEED,HEADING])
    for kind in ['level','arch']:
        for near in [False,True]:
            n=('near_' if near else 'jet_')+kind
            # The near control's baseline uses constant climb. Only the jet baseline is level.
            if n=='near_level':n='near_linear'
            fn=fit_near if near else fit
            x=fn(s,kind)
            report(n+'_ls',x,kind,near,criterion='endpoints_LS')
            y=minimax(s,kind,near)
            report(n,y,kind,near,criterion='endpoints_minimax')
            z=fn(frames,kind)
            report(n+'_frames',z,kind,near,criterion='all_frames_LS')
    report('near_jerk',minimax(s,'jerk',True),'jerk',True,criterion='endpoints_minimax')
    report('near_jerk_ls',fit_near(s,'jerk'),'jerk',True,criterion='endpoints_LS')
    report('near_jerk_frames',fit_near(frames,'jerk'),'jerk',True,criterion='all_frames_LS')
    report('jet30_arch',minimax(s,'arch',fixed=30.),'arch',criterion='endpoints_minimax')
    report('jet30',minimax(s,'level',fixed=30.),criterion='endpoints_minimax')
    report('jet30_low',minimax(s,'level',fixed=30.,scene=dict(height=12000.)),
           criterion='endpoints_minimax',scene=dict(height=12000.))
    report('jet30_low_arch',minimax(s,'arch',fixed=30.,scene=dict(height=12000.)),
           'arch',criterion='endpoints_minimax',scene=dict(height=12000.))
    # Repeat with S08's exact anchor direction, without fitting it to the video.
    u=axes_check[ANCH-LO]
    cam=dict(el=np.arcsin(u[2])/D,az=np.arctan2(u[0],u[1])/D)
    report('jet_common_ray',fit(s,**cam),criterion='endpoints_LS',cam=cam)
    report('jet_climb',minimax(s,'climb',positive=True),'climb',criterion='endpoints_minimax')
    report('jet_signed',minimax(s,'signed'),'signed',criterion='endpoints_minimax')
    report('jet_signed_frames',fit(frames,'signed'),'signed',criterion='all_frames_LS')
    for t in [811,830,850,868,891,900,925,940]:
        for kind in ('climb','signed'):
            x=fit(s,kind,onset=t)
            err=s.predict(jet_axes(x,kind,t))-s.obs
            variants.append(dict(assumption=kind,start=t,nm=x[0],speed=x[1],heading=x[2],gain_ft=x[3],
                    end_fpm=120*x[3]*FPS/(982-t),**measure(err)))
    table('onsets',variants)
    table('fits',fit_rows)
    table('endpoints',breakdown)
    table('paths',track_rows)
    table('timeline',timeline)
    return algos,s,samples
def checks(algos,s,samples):
    frames=samples[0]
    # Keep each solution frozen on alternate measurements. The panorama has no
    # single cloud location. Use the primary patch center as a comparison proxy.
    names=['S08','S11','jet_level','jet_arch','near_linear','near_jerk','jet_arch_frames','near_jerk_frames']
    rows=[]
    for law in ['projected','bank','additive','streak']:
        for h in [-5,0,5]:
            for crop in range(1,8):
                pan=crop==7
                t=Sample(law,(1 if pan else crop,),shift=h,pan=pan)
                for name in names:
                    axes,scene=algos[name]
                    err=t.predict(axes,**scene)-t.obs
                    rows.append(dict(model=name,leveling=law,offset=h,crop='panorama' if pan else crop,
                        **measure(err)))
    table('robust',rows)
    rows=[]
    for t in samples:
        for name in names:
            axes,scene=algos[name]
            rows.append(dict(model=name,crop=t.crop[0],**measure(t.predict(axes,**scene)-t.obs)))
    table('film',rows)
    # Refit the four-parameter jet to the six projected rectangles individually,
    # then together, to the panorama as a proxy and to nearby time placements.
    rows=[]
    for h in [-5,0,5]:
        for crop in [1,2,3,4,5,6,'all','panorama']:
            t=Sample(crops=tuple(range(1,7)) if crop=='all' else (1 if crop=='panorama' else crop,),
                     shift=h,pan=crop=='panorama')
            x=fit(t,'arch')
            rows.append(dict(offset=h,crop=crop,nm=x[0],speed=x[1],heading=x[2],
                       peak_ft=x[3],**measure(t.predict(jet_axes(x,'arch'))-t.obs)))
    table('patches',rows)
    # Refit three-parameter models to two intervals. Evaluate the untouched third.
    rows=[]
    for k in range(3):
        train=np.arange(3)!=k
        for name,solver,fn in [('jet_level',fit,jet_axes),('near_linear',fit_near,near_local)]:
            x=solver(s,mask=train)
            err=s.predict(fn(x))-s.obs
            rows.append(dict(model=name,first=END[k],last=END[k+1],p1=x[0],p2=x[1],p3=x[2],
                   train_rms=measure(err[train])['rms_2d'],error_left=err[k,0],error_up=err[k,1],
                   error_2d=norm(err[k])))
    table('omitted',rows)
    rows=[]
    for alt in range(12000,17001,1000):
        scene=dict(height=alt)
        for name in ['jet_level','jet_arch','near_jerk','S08']:
            if name=='S08':
                axes=NEAR
                nm=NEAR_NM
            elif name=='near_jerk':
                axes=near_local(fit_near(s,'jerk',scene=scene),'jerk')
                nm=NEAR_NM
            else:
                kind=name[4:]
                x=fit(s,kind,scene=scene)
                axes=jet_axes(x,kind)
                nm=x[0]
            d0,d1=s.predict(axes,check=True,**scene)
            assert min(d0.min(),d1.min())>nm+1.
            rows.append(dict(cloud_ft=alt,model=name,nm_868=nm,**measure(s.predict(axes,**scene)-s.obs)))
    table('layers',rows)
    # Show what the small altitude term
    # alone changes, holding the fitted range, speed and heading fixed.
    x=minimax(s,'arch')
    j,v,z=jet_axes(x,'arch',info=True)
    a=s.predict(jet_axes(x,'arch'))
    b=s.predict(jet_axes(x))
    np.testing.assert_allclose(a, s.predict(algos['jet_arch'][0]), atol=.0001)
    np.testing.assert_allclose(z[END-LO]-z[811-LO], [0.,8*x[3]/9,8*x[3]/9,0.], atol=1e-8)
    print('ft per px at 868, alt ft at 811, vertical rate magnitude fpm at ends',
          x[0]*NM/M.f/FT,(norm(j[811-LO])-M.radius)/FT,4*x[3]*60/(3*DT))
    print('change from height alone, left and up',a-b)
    # Cumulative displacements make successive offsets visible instead of zeroing
    # each panel. This assumes a common layer across all three matched features.
    rows=[]
    for name in names:
        axes,scene=algos[name]
        def chain(a):
            a=a.reshape(3,57,2)
            return (a+np.vstack([np.zeros(2),a[:-1,-1].cumsum(0)])[:,None,:]).reshape(-1,2)
        obs=chain(frames.obs)
        pred=chain(frames.predict(axes,**scene))
        rows.append(dict(model=name,left=obs[-1,0],up=obs[-1,1],
              predicted_left=pred[-1,0],predicted_up=pred[-1,1],**measure(pred-obs)))
    table('cumulative',rows)

if __name__=='__main__':
    checks(*calculate())
