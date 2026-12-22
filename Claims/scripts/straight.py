"""S03. Cloud-relative motion of one straight, level target throughout GIMBAL.wmv."""
from pathlib import Path
import numpy as np
from scipy.linalg import solveh_banded
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
import json
import csv
from redline import poses,center,save
from jet import NM,FT,KNOT,FPS,D,R,platform,unit,norm,bearing,Z

F=np.arange(0,1031,5)
T=F/FPS
KNOTS=CubicSpline(np.linspace(0,1030,6),np.eye(6),bc_type="natural")(F)
N=len(T)
O=R+25000*FT
VEL=-120*KNOT*bearing(-35)
def rotate(xy,a):
    x,y=xy.T
    c,s=np.cos(a),np.sin(a)
    return np.column_stack([c*x-s*y,s*x+c*y])

def column(path):
    return np.genfromtxt("data/"+path+".csv",delimiter=",",names=True)

def dot(a,b):
    return np.einsum("ij,ij->i",a,b)

def tangent(p,dx):
    # Parallel-transport initial east/north basis to radius vector p.
    k=unit(p)+Z
    return dx-k*(dx@k)[:,None]/k[2]

def track(p,dx):
    # One great circle if dx has constant heading.
    a=norm(dx)/norm(p)
    return np.cos(a)[:,None]*p+np.sinc(a[:,None]/np.pi)*tangent(p,dx)

def accumulate(i,j,weight):
    # Solve for anchor positions with frame zero fixed, using paired displacements.
    def add(a,w):return np.bincount(a,w,minlength=N)
    bands=np.zeros((4,N))
    bands[0]=add(i,weight)+add(j,weight)
    for gap in [1,2,3]:
        bands[gap]=-add(i,weight*(j-i==gap))
    def solve(delta):
        val=weight[:,None]*delta
        rhs=np.column_stack([add(j,k)-add(i,k) for k in val.T])
        return np.vstack([[0.,0.],solveh_banded(bands[:,1:],rhs[1:],lower=True,check_finite=False)])
    return solve

def load_obs(law="projected",suffix=""):
    raw=column("straight-centroids")
    theta=poses(law)
    xy=np.column_stack([raw['x'+suffix],raw['y'+suffix]])-center
    delta=rotate(xy,D*theta[:,2])
    mid=column("straight-flow")
    sky=(np.column_stack([mid["x"],mid["y"]]) if law=="projected" else theta[:,:2])+delta
    sky[F]=theta[F,:2]+delta[F]
    return delta,sky-sky[0],theta

class Links:
    def __init__(self,group=True,law="projected",suffix=""):
        delta,sky,theta=load_obs(law,suffix)
        self.measured=-sky[F]
        self.all=-sky
        self.theta=theta
        pairs=np.loadtxt("data/matches.csv",delimiter=",",skiprows=1)
        i,j=(pairs[:,:2].astype(int)//5).T
        def relative(k,xy):
            return rotate(xy-center,D*theta[F[k],2])-delta[F[k]]
        p=relative(i,pairs[:,2:4])
        q=relative(j,pairs[:,4:6])
        change=q-p
        err=change-(self.measured[j]-self.measured[i])
        weight=1/np.sqrt(1+np.sum(err**2,axis=1)/1.5**2)
        if group:
            groupid,g=np.unique(i*N+j,return_inverse=True)
            i,j=groupid//N,groupid%N
            w=np.bincount(g,weight)
            def means(a):return np.column_stack([np.bincount(g,weight*x)/w for x in a.T])
            p,q,weight=means(p),means(q),w
        self.i,self.j,self.p,self.q=i,j,p,q
        self.solve=accumulate(i,j,weight)
        self.dt=T[j]-T[i]
        assert abs(self.solve(q-p)-self.measured).max()<.001
        # Infer the nominal air headings by removing the original uniform wind.
        air=np.diff(platform(F[::2]),axis=0)*3.-VEL
        self.tas=norm(air)
        self.yaw=np.arctan2(air[:,0],air[:,1])
        screen=column("display")
        self.bank=screen["bank_deg"][F]*D
        self.az=screen["azimuth_deg"][F]*D

    def simulate(self,x,detail=False):
        nm,kt,heading,el,cloud,wind,wdir,az0,fov,roll,pitch,ratio=x[:12]
        airheading=self.yaw/ratio
        hdg=np.interp(F,F[::2],np.r_[0,airheading])
        air=ratio*self.tas[:,None]*np.column_stack([np.sin(airheading),np.cos(airheading),np.zeros(len(airheading))])
        steps=np.cumsum((air+VEL)*(10/FPS),axis=0)
        dp=np.column_stack([np.interp(F,F[::2],np.r_[0,v]) for v in steps.T])
        camera=track(O*Z,dp)
        up=unit(camera)
        f=428/(2*np.tan(fov*D/2))
        initial=O*Z+nm*NM*(np.cos(el*D)*bearing(az0)+np.sin(el*D)*Z)
        vel=KNOT*kt*bearing(heading)+VEL
        target=track(initial,T[:,None]*vel)
        ray=unit(target-camera)
        right=unit(np.cross(ray,up))
        down=np.cross(ray,right)
        # Rotation from measured leveled frame to modeled level. No time splines.
        b,a=self.bank,self.az
        def proj(p):
            y,z=-np.cos(b)*np.sin(p),np.cos(b)*np.cos(p)
            return np.arctan2(np.sin(b)*np.cos(a)-y*np.sin(a),
                              -(np.sin(b)*np.sin(a)+y*np.cos(a))*np.sin(-2*D)+z*np.cos(-2*D))
        dr=roll*D + proj(pitch*D/np.cos(b))-proj(3.6*D/np.cos(b))
        if len(x)>12:dr=dr+D*(KNOTS@x[12:])
        i,j=self.i,self.j
        p=rotate(self.p,dr[i])
        # Actual cloud features are offset from the target. Intersect each sightline
        # with a spherical surface, then advect that feature before reprojecting.
        s=unit(ray[i]+(p[:,:1]*right[i]+p[:,1:]*down[i])/f)
        raycos=-dot(s,up[i])
        radius=R+cloud*FT
        disc=(O*raycos)**2-(O*O-radius**2)
        distance=(O*O-radius**2)/(O*raycos+np.sqrt(disc.clip(min=0)))
        pt=camera[i]+s*distance[:,None]
        # Rigid spin of cloud sphere around a horizontal axis.
        direction=-bearing(wdir)
        axis=np.cross(Z,direction)
        angle=self.dt*wind*KNOT/radius
        pt+=np.sin(angle)[:,None]*np.cross(axis,pt)+(1-np.cos(angle))[:,None]*((pt@axis)[:,None]*axis-pt)
        moved=pt-camera[j]
        out=f*np.column_stack([dot(moved,right[j]),dot(moved,down[j])])/dot(moved,ray[j])[:,None]
        out=rotate(out,-dr[j])
        pos=self.solve(out-self.p)
        # Compare the predicted horizontal/vertical sightline to rounded display bins.
        # A three-frame center delay approximates the six-frame HUD update period.
        direction=ray-((dot(ray,up)+ray[:,2])/(1+up[:,2]))[:,None]*(up+Z)
        angle=np.arctan2(direction[:,0],direction[:,1])-hdg
        hud=np.interp(F-3,F,angle)/D-self.az/D
        elevation=np.arcsin(dot(ray,up))/D
        if detail:
            return dict(visible=dot(pt,camera[j]-pt),hud=hud,elevation=elevation,pos=pos,angle=dr,ray=ray,local=out-self.q,distance=distance/NM,
                        discr=disc,range=norm(target-camera)/NM,alt=(norm(initial)-R)/FT,
                        ground=vel,clearance=(norm(target)-radius)/FT)
        return pos,disc,(norm(initial)-radius)/FT,hud,elevation

names="range_nm speed_kt heading_deg elevation_deg layer_ft cloud_kt cloud_from az_deg fov_deg roll_deg pitch_deg tas_ratio".split()
names+=["roll_at_"+str(i) for i in range(0,1031,206)]
base=np.array([30.,350.,-60.,-2.,15000.,17.,-65.,-53.6,.35,0.,3.6,1.])
lo=np.array([12,180,-105,-2.45,11000,0,-160,-54.5,.30,-3,2.,.93])
hi=np.array([45,520,-10,-1.55,20000,50,10,-53.5,.40,3,6.,1.03])

def fit(links,initial=base,active=range(5),balance=1.,iterations=160,show=True,hud_weight=0.,train=None):
    idx=list(active)
    x=initial.copy()
    lower=np.r_[lo,[-4.]*6]
    upper=np.r_[hi,[4.]*6]
    def fun(u):
        x[idx]=u
        path,disc,clearance,hud,el=links.simulate(x)
        res=(path-links.measured)*[1.,balance]
        if train is not None:
            res,hud,el=res[train],hud[train],el[train]
        bins=np.c_[np.maximum(0,abs(hud)-.5),np.maximum(0,abs(el+2.)-.5)]
        margin=4.e9 if len(disc)<1000 else 1.e8
        return np.r_[res.ravel(),hud_weight*bins.ravel(),min(0,clearance-200)*3,min(0.,disc.min()-margin)/2.e6]
    res=least_squares(fun,x[idx],bounds=(lower[idx],upper[idx]),x_scale=(upper-lower)[idx],max_nfev=iterations,
                      diff_step=1e-6,ftol=1e-9)
    x[idx]=res.x
    if show: describe(links,x,res.nfev)
    return x,res

def rms(a):return np.sqrt(np.mean(a*a,axis=0))
def describe(links,x,nb=0):
    out=links.simulate(x,True)
    err=out["pos"]-links.measured
    print("n",nb,"parameters",x.round(4),"RMS",rms(err).round(3),"max",np.abs(err).max(0).round(2),
          "end",err[-1].round(2),"local",rms(out["local"]).round(2),"alt",round(out["alt"]),"disc",round(out["discr"].min()/1e6,2),flush=True)
def interpolate(pos):
    return np.column_stack([np.interp(np.arange(1031),F,x) for x in pos.T])

def solve_models():
    grouped=Links()
    full=Links(group=False)
    actual=full.all
    curves={}
    models={}
    history=[]
    # Named controls. A 25 px/deg soft cost only applies outside the rounded
    # azimuth and elevation bins. The zero-weight fit ignores the display bins.
    cases=[
        ("nominal",[0,1,2],0,1),
        ("fixed_level",[*range(9),11],25,2),
        ("simple",[0,1,2,9,10,11],25,1),
        ("cloud_only",list(range(12)),0,3),
        ("thirty",list(range(1,12)),25,2),
        ("joint",list(range(12)),25,4),
        ("prefix",list(range(12)),25,2),
        ("smooth",[0,1,2,11,*range(12,18)],25,1),
        ("smooth_thirty",[1,2,4,8,11,*range(12,18)],25,1),
        ("smooth_hold",[0,1,2,11,*range(12,18)],25,1)]
    starts=[
        [25,330,-65,-2.27,14500,17,-65,-53.6,.33,.8,2.3,.98],
        [30,365,-66,-2.32,13000,32,-85,-54,.31,.7,2.65,.98],
        [18,260,-58,-2.18,18200,17,-65,-53.8,.34,1,3.,.96],
        [22,310,-61,-2.05,15700,8,-45,-53.7,.36,.5,2.5,.97]]
    for name,idx,w,ns in cases:
        train=F<=800 if name=="prefix" else F>=0
        if name=="smooth_hold":train=(F<815)|(F>950)
        choices=[]
        for seed,initial in enumerate(starts[:ns]):
            x=base.copy()
            if not name.startswith("smooth"):x[idx]=np.array(initial)[idx]
            if name.startswith("smooth"):
                x=np.r_[base,[1.,1.,1.,0.,-1.,-3.]]
                x[:3]=[30 if name=="smooth_thirty" else 25,300,-68]
                if name=="smooth_thirty":x[8]=.31
                x[11]=.98
            a,_=fit(grouped,x,idx,iterations=145,show=False,hud_weight=w,train=train)
            b,res=fit(full,a,idx,iterations=260 if name=="cloud_only" else 75,show=False,hud_weight=w,train=train)
            result=full.simulate(b,True)
            valid=(result["discr"].min()>0 and result["visible"].min()>0 and
                   result["clearance"].min()>199 and np.all(result["distance"]>result["range"][full.i]))
            history.append(dict(case=name,seed=seed,cost=res.cost,valid=int(valid),converged=int(res.success),
                                **dict(zip(names,list(b)+[""]*(len(names)-len(b))))))
            if valid:choices.append((res.cost,seed,b,res,result))
        cost,seed,x,res,d=min(choices,key=lambda item:item[0])
        pos=interpolate(d["pos"])
        err=pos-actual
        pred=pos[924]-pos[867]
        hud=d["hud"]
        q=rms(err)
        stats=dict(seed=seed,converged=bool(res.success),cost=cost,weight=w,active=[names[k] for k in idx],
                   parameters=dict(zip(names,x)),alt_ft=d["alt"],range_end_nm=d["range"][-1],
                   ground_kt=norm(d["ground"])/KNOT,ground_course_deg=np.arctan2(*d["ground"][:2])/D,
                   rms=q,max_error=np.max(abs(err),0),anchor_rms=rms(err[F]),
                   final=pos[-1],end_error=err[-1],turn_delta=pred,
                   turn_measured=actual[924]-actual[867],first800_rms=rms(err[:801]),tail_rms=rms(err[801:]),
                   low_frame=int(pos[:,1].argmin()),min_up=pos[:,1].min(),
                   az_in_bin=np.mean(abs(hud)<=.5),az_violation_rms=rms(np.maximum(abs(hud)-.5,0)),
                   el_bounds=[min(d["elevation"]),max(d["elevation"])],
                   local_rms=rms(d["local"]),local_vector_rms=rms(norm(d["local"])),
                   min_cloud_nm=d["distance"].min(),max_cloud_nm=d["distance"].max(),
                   correction_deg=d["angle"][[0,-1]]/D)
        residual=column("streaks")["projected_residual"]
        stats.update(roll_streak_rms_deg=rms(residual+d["angle"]/D),
                     test815_950=rms(err[815:951]),step_min_nm=d['range'].min(),
                     step_max_nm=d['range'].max())
        if name=="smooth":
            curves["same_without_roll"]=interpolate(full.simulate(x[:12],True)["pos"])
            stats["same_without_roll_rms"]=rms(curves["same_without_roll"]-actual)
            stats["roll_range_deg"]=[min(d["angle"])/D,max(d["angle"])/D]
            stats["az_rms"]=rms(d["hud"])
            stats["late_gain"]=pos[-1,1]-min(pos[:,1])
            stats["selected_gaps"]=dict()
            for start,end in [(0,350),(350,700),(700,1030),(867,924)]:
                stats["selected_gaps"][str(start)+"-"+str(end)]=[actual[end]-actual[start],pos[end]-pos[start]]
        curves[name]=pos
        models[name]=stats
        print(name,seed,res.success,"RMS",q.round(2),"peak",stats["max_error"].round(2),
              "alt",round(d["alt"]),"local",round(stats["local_vector_rms"],2),"turn",pred.round(2),flush=True)
    # Independent threshold check. The same cloud translations are retained.
    _,alt,_=load_obs(suffix="_alternate")
    models["joint"]["alternate_rms"]=rms(curves["joint"]+alt)
    models["smooth"]["alternate_rms"]=rms(curves["smooth"]+alt)
    assert models["smooth"]["converged"] and models["smooth_thirty"]["converged"]
    assert np.max(models["smooth"]["rms"])<1 and len(actual)==1031
    assert (models["fixed_level"]["turn_delta"][1]<0<models["smooth"]["turn_delta"][1])
    z=np.array(list(models["smooth"]["parameters"].values()))
    result=full.simulate(z,True)
    save("straight-diagnostics",[dict(frame=f,range_nm=result["range"][j],el_deg=result["elevation"][j],
         roll_correction_deg=result["angle"][j]/D,hud_error_deg=result["hud"][j],
         displayed_az=full.az[j]/D) for j,f in enumerate(F)])
    rows=[]
    for i,(left,up) in enumerate(actual):
        row=dict(frame=i,seconds=i/FPS,anchor=int(i%5==0),left=left,up=up)
        for key,path in curves.items():
            row[key+"_left"],row[key+"_up"]=path[i]
        row["joint_dx"],row["joint_dy"]=curves["joint"][i]-actual[i]
        row["smooth_dx"],row["smooth_dy"]=curves["smooth"][i]-actual[i]
        rows.append(row)
    save("straight-paths",rows)
    save("straight-search",history)
    summary=dict(measured=dict(final=actual[-1],min_up=actual[:,1].min(),low_frame=int(actual[:,1].argmin())),
                 bounds=dict(zip(names,np.c_[np.r_[lo,[-4.]*6],np.r_[hi,[4.]*6]])),models=models)
    s=json.dumps(summary,default=lambda a:a.tolist())
    Path("out/straight-fit.json").write_text(json.dumps(json.loads(s,parse_float=lambda v:round(float(v),8)),indent=2)+"\n")

if __name__=="__main__":
    solve_models()
