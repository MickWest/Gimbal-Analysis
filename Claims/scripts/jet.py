"""S02. Straight air tracks relative to a finite, moving cloud layer.
Run at Claims/. Coordinates are east, north, up in the start tangent basis.
The horizontal observation selects a heading, never a vertical correction.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import brentq, least_squares
from scipy.spatial.transform import Rotation

NM, FT, KNOT = 1852., .3048, 1852./3600
R = 6371000.
A, B = 867, 924
FPS = 30000/1001
OUT = Path("out")
OUT.mkdir(exist_ok=True)
D = np.pi/180
Z = np.array([0.,0.,1.])
norm = lambda x: np.linalg.norm(x,axis=-1)
def unit(x):
    return x/norm(x)[...,None]

def bearing(angle):
    return np.array([np.sin(angle*D),np.cos(angle*D),0.])

def table(name):
    with open("data/"+name+".csv") as f:
        return list(csv.DictReader(f))

def write(name,rows):
    with (OUT/("jet-"+name+".csv")).open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k:round(float(x),6) if isinstance(x,(float,np.floating)) else x for k,x in row.items()})

obs = {int(r["wmv_zero"]):{k:float(x) for k,x in r.items() if k!="method"}
       for r in table("red-native") if r["method"]=="projected"}

def observed(indices,anchor=A):
    return np.array([[obs[int(i)][k]-obs[anchor][k] for k in ("patch_x","patch_up")] for i in indices])

total = observed([B])[0]
track = np.loadtxt("data/figure6-tracks.csv",skiprows=1,delimiter=",")
grid = track[:,0]-1
def interpolate(frames,a):
    return np.column_stack([np.interp(frames,grid,v) for v in a.T])
def platform(frames):
    return interpolate(frames,track[:,1:4])*NM

def az(i):
    if i==0: return -53.6   # initial smoothed bearing in the authors' model
    delta=interpolate([i],track[:,4:6]-track[:,1:3])[0]
    return np.arctan2(*delta)/D

@dataclass(frozen=True)
class Setup:
    nm: float=30.
    el: float=-2.
    cloud_ft: float=15000.
    wind: float=17.
    from_deg: float=-65.
    fov: float=.35
    k: float=0.           # effective radius R/(1-k)
    flat: bool=False
    # Orientation of the ray through the measured dark patch at the anchor
    az_adjust: float=0.
    platform_dz: float=0. # ft gained across the interval
    jet_wind: float=120.
    jet_from: float=-35.

class Project:
    def __init__(self,params,frames,anchor=A,xy=(-30.5,94.0)):
        self.p=params
        r=self.radius=R/(1-params.k)
        O=r+25000*FT
        self.az=az(anchor)+params.az_adjust
        self.f=428/(2*np.tan(params.fov*D/2))
        self.t=(np.asarray(frames)-anchor)/FPS
        self.origin=O*Z
        # Use the authors' displacement sequence scaled to the physical WMV time.
        step=(platform(frames)-platform([anchor]))*(30/FPS)
        dz=params.platform_dz*FT*self.t/((B-A)/FPS)
        self.local=Rotation.from_rotvec(np.cross(Z,step)/O)
        self.camera=self.local.apply(self.origin)+self.local.apply(dz[:,None]*Z)
        if params.flat:
            self.camera=self.origin+step+dz[:,None]*Z
        self.up=np.broadcast_to(Z,step.shape) if params.flat else self.local.apply(Z)
        right=bearing(self.az+90)
        forward=bearing(self.az)*np.cos(params.el*D)+Z*np.sin(params.el*D)
        down=np.cross(forward,right)
        self.initial=self.origin+params.nm*NM*forward
        self.alt=(self.initial[2] if params.flat else norm(self.initial))-r
        # The first image's cloud ROI is expressed in pixels relative to the patch.
        self.xy=np.array(xy)-(offsets([anchor])[0] if anchor in obs else np.zeros(2))
        ray=unit(forward+(self.xy[0]*right+self.xy[1]*down)/self.f)
        rad=r+params.cloud_ft*FT
        b=-ray[2]*O
        if params.flat:
            length=(rad-O)/ray[2]
        else:
            disc=b*b-(O*O-rad*rad)
            if disc<=0: raise ValueError("cloud ray misses layer")
            length=(O*O-rad*rad)/(b+np.sqrt(disc))
        self.cloud_nm=length/NM
        if length<=params.nm*NM or self.alt<=params.cloud_ft*FT:
            raise ValueError("cloud at or in front of target")
        cloud0=self.origin+length*ray
        wind=-params.wind*KNOT*bearing(params.from_deg)
        self.cloud=self.transport(cloud0,self.t[:,None]*wind,0.)-self.camera
        self.wind=-params.jet_wind*KNOT*bearing(params.jet_from)

    def transport(self,p,displacement,gain):
        if self.p.flat:
            return p+displacement+np.asarray(gain)[...,None]*Z
        # A great-circle translation with the tangent direction transported to the
        # starting point. Constant radius for level flight. Apply height separately.
        up=unit(p)
        v=Rotation.from_rotvec(np.cross(Z,up)*np.arccos(up[2])/max(norm(np.cross(Z,up)),1e-14)).apply(displacement)
        direction=Rotation.from_rotvec(np.cross(up,v)/norm(p)).apply(up)
        return direction*(norm(p)+np.asarray(gain)[...,None])

    def project(self,speed,heading,gamma=0.,onset=None,ramp=0.,return_geometry=False):
        # Gamma is the flight-path angle in the air mass, not pitch or bank.
        t=self.t
        g=gamma*D
        if onset is None:
            horiz=t*np.cos(g)
            rise=t*np.sin(g)
        else:
            assert np.all(t>=0) and onset>=0
            dur=np.maximum(t-onset,0.)
            u=np.minimum(dur,ramp)
            w=g/ramp if ramp and g else 1.
            horiz=t-dur+np.sin(w*u)/w+(dur-u)*np.cos(g)
            rise=(1-np.cos(w*u))/w+(dur-u)*np.sin(g)
        v=speed*KNOT
        delta=v*horiz[:,None]*bearing(heading)+t[:,None]*self.wind
        target=self.transport(self.initial,delta,v*rise)-self.camera
        fwd=unit(target)
        right=unit(np.cross(fwd,self.up))
        down=np.cross(fwd,right)
        if return_geometry:
            return target,fwd,right,down
        dot=lambda x,y:(x*y).sum(axis=1)
        q=self.f*np.column_stack([dot(self.cloud,right),dot(self.cloud,down)])/dot(self.cloud,fwd)[:,None]
        shift=(q-self.xy)*[-1,1]
        elev=np.arcsin(dot(fwd,self.up))
        return shift,(elev-self.p.el*D)*self.f,norm(target)/NM,v*rise/FT

    def fit_x(self,speed,gamma=0.,required=total[0],branch=0,**kwargs):
        def error(h):
            return self.project(speed,h,gamma,**kwargs)[0][-1,0]-required
        # Branch zero is seen from behind. Also test the opposite radial direction.
        mid=self.az+branch*180
        return brentq(error,mid-78,mid+78,xtol=1e-9)

    def row(self,speed,gamma=0.,heading=None,branch=0,**kwargs):
        if heading is None:
            heading=self.fit_x(speed,gamma,branch=branch,**kwargs)
        xy,angle,distance,gain=self.project(speed,heading,gamma,**kwargs)
        x,y=xy[-1]
        return dict(nm=self.p.nm,kt=speed,heading=heading,aspect=heading-self.az,gamma=gamma,
                    cloud_nm=self.cloud_nm,jet_ft=self.alt/FT,end_nm=distance[-1],gain_ft=gain[-1],
                    right_px=x,up_px=y,jet_elevation_px=angle[-1],cloud_reference_px=y-angle[-1],
                    dx_error_px=x-total[0],dy_error_px=y-total[1])
def offsets(frames):
    return np.array([[obs[i]["patch_x"]-obs[i]["center_x"],obs[i]["center_up"]-obs[i]["patch_up"]] for i in frames])

def earlier(model,speed,heading):
    # Transport one jet through all prior frames. Acquire a new cloud ROI at the
    # start of each pair, with its own intersection and its own relative displacement.
    target,fwd,right,down=model.project(speed,heading,return_geometry=True)
    dot=lambda a,b:(a*b).sum(axis=-1)
    ia=np.arange(5)
    ib=ia+1
    uv=np.array([-30.5,94.])-offsets(range(705,850,29))
    ray=unit(fwd[ia]+(uv[:,0,None]*right[ia]+uv[:,1,None]*down[ia])/model.f)
    org=model.camera[ia]
    r=model.radius+model.p.cloud_ft*FT
    b=-dot(org,ray)
    disc=b*b-(dot(org,org)-r*r)
    assert np.all(disc>0)
    cloud=org+(b-np.sqrt(disc))[:,None]*ray
    wind=-model.p.wind*KNOT*bearing(model.p.from_deg)
    rotation=Rotation.from_rotvec(np.cross(Z,wind)*29/FPS/r)
    c=rotation.apply(cloud)-model.camera[ib]
    q=model.f*np.column_stack([dot(c,right[ib]),dot(c,down[ib])])/dot(c,fwd[ib])[:,None]
    return (q-uv)*[-1,1]

def transfer(p,speed,h,anchor=705):
    # Get a fresh camera and fresh cloud patch at A while keeping the earlier track.
    m=Project(p,[A],anchor=anchor)
    t,v,_,_=m.project(speed,h,return_geometry=True)
    n=m.local.inv().apply(v)[0]
    setup=replace(p,nm=norm(t[0])/NM,el=np.arcsin(n[2])/D,az_adjust=np.arctan2(n[0],n[1])/D-az(A))
    return Project(setup,np.arange(A,B+1))

def prior(p,free=False):
    pairs=table("jet-prior")
    target=np.array([[float(r[k]) for k in ("relative_right","relative_up")] for r in pairs])
    def objective(x):
        q=replace(p,nm=x[2]) if free else p
        m=Project(q,np.arange(705,851,29),anchor=705)
        return (earlier(m,*x[:2])-target).ravel()
    x0=[340,-65]+([p.nm] if free else [])
    bounds=([180,-95]+([20] if free else []),[550,-40]+([40] if free else []))
    fit=least_squares(objective,x0,bounds=bounds,x_scale=[100,10]+([10] if free else []),
                      diff_step=1.e-5,ftol=1.e-11,xtol=1.e-10)
    assert fit.success
    if free:p=replace(p,nm=fit.x[2])
    speed,h=fit.x[:2]
    m=transfer(p,speed,h)
    r=m.row(speed,heading=h)
    rx,ry=np.sqrt(np.mean(fit.fun.reshape(-1,2)**2,axis=0))
    series=m.project(speed,h)[0]
    return dict(start_nm=p.nm,prior_x_rms=rx,prior_y_rms=ry,**r),series
def full_check(r):
    # Compare the extrapolated earlier-only fit against the 104-sample horizontal
    # bearing series. This smoothed series uses clouds; it is not independent radar.
    m=Project(Setup(nm=r["start_nm"]),grid,anchor=705)
    _,f,_,_=m.project(r["kt"],r["heading"],return_geometry=True)
    lines=m.local.inv().apply(f)
    dy=np.arctan2(lines[:,0],lines[:,1])/D-np.array([az(i) for i in grid])
    return dict(initial_bearing_error_deg=dy[0],bearing_rms_deg=np.sqrt(np.mean(dy**2)))

def main():
    frames=np.arange(A,B+1)
    video=table("jet-video")
    direct=np.array([[float(r[c]) for c in ("relative_right","relative_up")] for r in video])
    assert len(video)==58 and np.allclose(total,[-99.38733,2.63907])
    p=Setup()
    m=Project(p,frames)
    point=Project(p,[B])
    levels=[point.row(s) for s in (300,340,350,375,450)]
    write("levels",levels)
    # Small-angle check in the local vertical plane. For constant altitude,
    # d(elevation) / d(horizontal range) is approximately sin(depression)/r - 1/R.
    t=m.t[-1]
    los=bearing(m.az)
    platform_step=m.camera[-1]-m.camera[0]
    radial_jet=los@(t*(350*KNOT*bearing(levels[2]["heading"])+m.wind)-platform_step)
    radial_cloud=los@(-t*p.wind*KNOT*bearing(p.from_deg)-platform_step)
    depression=-D*p.el+np.arctan(m.xy[1]/m.f)
    rough_jet=m.f*radial_jet*(np.sin(-D*p.el)/(p.nm*NM)-1/(R+25000*FT))
    rough_cloud=m.f*radial_cloud*(np.sin(depression)/(m.cloud_nm*NM)-1/(R+25000*FT))
    assert abs(rough_jet-levels[2]["jet_elevation_px"])<.03
    assert abs(-rough_cloud-levels[2]["cloud_reference_px"])<.03
    print("First-order local tangent check (m, px)",radial_jet,radial_cloud,rough_jet,rough_cloud)
    fits=[]
    for d in (20,25,30,32,0):
        r,curve=prior(replace(p,nm=d or 30),not d)
        if d==30: forecast=curve
        fits.append(dict(fit="fixed" if d else "free",**r,**full_check(r)))
    write("forecast",fits)
    # Whole-clip heading controls transcribed at reported precision from
    # Studies/Reconstruction/cloud-test/Gimbal-Figure9.md section 5.
    controls=[]
    for s,h in [(300,-57.62),(340,-57.47),(375,-57.36),(450,-57.18)]:
        c=transfer(p,s,h,anchor=0)
        controls.append(c.row(s,heading=h))
    write("global",controls)
    crops=[]
    for r in table("jet-crops"):
        x,y,w,h=[float(r[k]) for k in ("x","y","w","h")]
        test=Project(p,[B],xy=(x+(w-1)/2-280,y+(h-1)/2-180))
        pred=test.row(350,heading=levels[2]["heading"])
        crops.append(dict(x=x,y=y,measured_up=r["relative_up"],measured_right=r["relative_right"],
                          predicted_up=pred["up_px"],predicted_right=pred["right_px"]))
    write("crop-test",crops)
    def experiment(label,g,onset=None,ramp=0.,branch=0):
        kw=dict(onset=onset,ramp=ramp)
        result=point.row(350,g,branch=branch,**kw)
        curve=m.project(350,result["heading"],g,**kw)[0]
        error=(curve-direct)
        return dict(case=label,**result,rms_y_vs_direct=np.sqrt(np.mean(error[:,1]**2)),
                    rms_x_vs_direct=np.sqrt(np.mean(error[:,0]**2))),curve
    climbs=[]
    paths={}
    duration=(B-A)/FPS
    for deg in (0,1,5,10,20,30):
        row,curve=experiment("constant",deg)
        paths[deg]=curve
        climbs.append(row)
    for name,g,onset,ramp,br in (("gradual_pull",10,0,duration,0),
            ("last_half_second",10,duration-.5,.5,0),
            ("toward",0,None,0,1),("toward",5,None,0,1),("toward",10,None,0,1),
            ("toward",20,None,0,1)):
        row,_=experiment(name,g,onset,ramp,br)
        climbs.append(row)
    write("climbs",climbs)
    both=observed(frames)
    timeline=[]
    for j,i in enumerate(frames):
        timeline.append(dict(frame=i,sec=(i-A)/FPS,observed_right=both[j,0],observed_up=both[j,1],
              direct_right=direct[j,0],direct_up=direct[j,1],level_right=paths[0][j,0],level_up=paths[0][j,1],
              prior_right=forecast[j,0],prior_up=forecast[j,1],climb5=paths[5][j,1],climb10=paths[10][j,1],
              climb20=paths[20][j,1]))
    write("timeline",timeline)
    # Change one item at a time, solving only the horizontal heading for each one.
    changes=[("base",{}),("flat",dict(flat=True)),("k0.11",dict(k=.11)),
             ("still_cloud",dict(wind=0)),("shared_wind",dict(wind=120,from_deg=-35))]
    for key,values in [("cloud_ft",[12500,14000,16000,17000]),("nm",[20,25,32,40]),
                       ("el",[-1.8,-2.2]),("fov",[.30,.40]),("platform_dz",[-10,10]),
                       ("jet_wind",[80,160]),("az_adjust",[-1,1])]:
        changes.extend((key+"_"+str(a),{key:a}) for a in values)
    sensitivity=[]
    for name,settings in changes:
        sens=Project(replace(p,**settings),[B])
        r=sens.row(350)
        need=brentq(lambda g:sens.row(350,g)["dy_error_px"],-4,4)
        sensitivity.append(dict(case=name,**r,matching_gamma=need,matching_gain_ft=sens.row(350,need)["gain_ft"]))
    write("sensitivity",sensitivity)
    stress=[]
    for nm in (20,30,32,40):
        for elev in (-1.8,-2.,-2.2):
            for alt in (14000,15000,17000):
                for wind,angle in ((0,0),(17,-65),(120,-35)):
                    setup=replace(p,nm=nm,el=elev,cloud_ft=alt,wind=wind,from_deg=angle)
                    try: test=Project(setup,[B])
                    except ValueError: continue
                    for s in (250,350,450):
                        for mode in (0,1):
                            results=[test.row(s,g,branch=mode) for g in (0,5,10,20)]
                            stress.append(dict(range_nm=nm,elevation=elev,layer_ft=alt,wind_kt=wind,speed_kt=s,
                                 view="toward" if mode else "away",**{"rise_"+str(r["gamma"]):r["up_px"] for r in results}))
    write("stress",stress)
    assert max(abs(x["dx_error_px"]) for x in levels+climbs+sensitivity)<1e-6
    assert np.max(abs(paths[0][0]))<1e-6
    for b in ("away","toward"):
        sub=[r for r in stress if r["view"]==b]
        print(b,len(sub),"minimum rises 0,5,10,20 degrees",*[round(min(r["rise_"+str(g)] for r in sub),3) for g in (0,5,10,20)])
    print("30 NM at 350 kt, fitted to horizontal only",levels[2])
    print("30 NM at prior start, no event timing used to fit velocities",fits[2])

if __name__=="__main__":
    main()
