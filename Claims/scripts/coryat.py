"""S07. Project a known level jet to the 8 NM near plane, then straighten the camera path."""
from pathlib import Path
import csv, json
import numpy as np
from scipy.optimize import least_squares
from straight import track, O, VEL, Z, platform, NM, FT, FPS, KNOT, D, bearing, unit, norm, Links, names

out=Path("out")
out.mkdir(exist_ok=True)
tab=np.loadtxt("data/figure6-tracks.csv",skiprows=1,delimiter=",")
f=tab[:,0]-1
camera=tab[:,1:4]*NM
pink=tab[1:,4:]*NM
d=bearing(-20)
n=bearing(70)
initial=np.cos(-2*D)*bearing(-53.6)+np.sin(-2*D)*Z
models=json.loads(Path("data/straight-fit.json").read_text())["models"]
ratio=f[:,None]/f[-1]


def save(name,rows):
    with (out/("coryat-"+name+".csv")).open("w") as handle:
        writer=csv.DictWriter(handle,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k:round(float(x),6) if isinstance(x,(float,np.floating)) else x
                             for k,x in r.items()})


def plane(P,T,dist=8.,angle=-20.):
    # A vertical plane in the observer's starting east/north/up coordinates.
    normal=bearing(angle+90)
    A=P[0]+dist*NM*unit(T[0]-P[0])
    k=((A-P)@normal)/((T-P)@normal)
    assert np.all((0<k) & (k<1))
    N=P+k[:,None]*(T-P)
    assert max(abs((N-A)@normal))<1e-6
    return N,k


def alt(N,sphere):
    h=norm(N) if sphere else N[:,2]
    return (h-h[0])/FT


def s03(which,links):
    p=models[which]["parameters"]
    s=p["tas_ratio"]
    a=links.yaw/s
    step=links.tas[:,None]*s*np.column_stack((np.sin(a),np.cos(a),np.zeros(len(a))))+VEL
    P=track(O*Z,np.vstack((np.zeros(3),np.cumsum(step*(10/FPS),axis=0))))
    el=p["elevation_deg"]*D
    T0=O*Z+p["range_nm"]*NM*(np.cos(el)*bearing(p["az_deg"])+np.sin(el)*Z)
    vel=p["speed_kt"]*KNOT*bearing(p["heading_deg"])+VEL
    T=track(T0,(f[:,None]/FPS)*vel)
    # Verify the sightlines independently against S03, including camera and target.
    x=np.array([p[key] for key in names if key in p])
    orig=links.simulate(x,True)["ray"][::2]
    assert np.max(norm(unit(T-P)-orig))<1e-8 and np.ptp(norm(T))<1e-5
    return P,T


def flat_fit():
    # Fit the *paper*, not the clouds. Its flat frame and prescribed elevation apply here.
    data=unit(pink-camera[1:])
    def angles(r):
        return np.column_stack((np.arctan2(r[:,0],r[:,1]),np.arcsin(r[:,2])))/D
    def far(q):
        return q[0]*NM*initial+(f[:,None]/30)*(KNOT*np.r_[q[1:],0.])
    def residual(q):
        return (angles(unit(far(q)[1:]-camera[1:]))-angles(data)).ravel()
    answers=[least_squares(residual,[r,-250.,50.],bounds=([12,-900,-900],[80,900,900]),
              x_scale="jac",ftol=1e-13,xtol=1e-13,gtol=1e-13) for r in [15,30,50,75]]
    fit=min(answers,key=lambda x:x.cost)
    T=far(fit.x)
    err=fit.fun.reshape(-1,2)
    N,k=plane(camera,T)
    check=np.sqrt(np.mean(norm(N[1:]-pink)**2))
    print("Flat fit",fit.x,"RMS az/el",np.sqrt((err**2).mean(0)),"RMS m",check)
    save("fit",[dict(range_nm=fit.x[0],east_kt=fit.x[1],north_kt=fit.x[2],
      az_rms_deg=np.sqrt(np.mean(err[:,0]**2)),el_rms_deg=np.sqrt(np.mean(err[:,1]**2)),
      max_az_deg=max(abs(err[:,0])),max_el_deg=max(abs(err[:,1])),near_rms_m=check)])
    return T


report=[]
paths=[]
shares=[]
def record(name,P,X,sphere,k=None,angle=-20.):
    frames=f[-len(P):]
    H=alt(X,sphere)
    S=(X-X[0])@bearing(angle)
    v=np.diff(S)*(FPS if sphere else 30)/(10*KNOT)
    rev=frames[1:-1][(v[:-1]>0)&(v[1:]<=0)]
    ix=int(np.argmax(S))
    tr=np.interp([867,924],frames,H)
    report.append(dict(case=name,first_frame=frames[0],range_start_nm=norm(X[0]-P[0])/NM,
      range_end_nm=norm(X[-1]-P[-1])/NM,first_ground_reversal_wmv=rev[0] if len(rev) else "",
      return_from_max_m=S[ix]-S[-1],gain_after_max_ft=H[-1]-H[ix],
      height_change_ft=H[-1],rise_867_924_ft=tr[1]-tr[0],min_along_kt=v.min(),max_along_kt=v.max(),
      ratio_first=k[0] if k is not None else "",ratio_last=k[-1] if k is not None else ""))
    for i,g in enumerate(frames):
        paths.append(dict(case=name,frame=g,along_m=S[i],up_ft=H[i],
            ratio=k[i] if k is not None else "",east_m=X[i,0],north_m=X[i,1],z_m=X[i,2]-P[0,2]))
    # Fixed-scale vector share, the first screen in Sitrec's platform match test.
    ix=np.arange(12,len(X)-12)
    for h in (3,6,12):
        def accel(x):
            return (x[ix+h]+x[ix-h]-2*x[ix])/(10*h/(FPS if sphere else 30))**2
        p,x=accel(P),accel(X)
        use=norm(p)>=.01*9.80665
        p,x=p[use],x[use]
        if not len(p):
            shares.append(dict(case=name,half_window_samples=h,active=0,beta="",matching=""))
            continue
        beta=np.median((x*p).sum(1)/norm(p)**2)
        ok=norm(x-beta*p)<=.5*abs(beta)*norm(p)
        shares.append(dict(case=name,half_window_samples=h,active=len(x),beta=beta,matching=int(ok.sum())))


def main():
    links=Links()
    record("Figure 6",camera[1:],pink,False)
    # Preserve all original Figure 6 directions. This supplies an exact same-ray rival.
    r=unit(pink-camera[1:])
    altfixed=camera[1:]+r*((30*NM*r[0,2])/r[:,2])[:,None]
    record("Exact rays at fixed altitude",camera[1:],altfixed,False)
    # At a fixed height in this flat model any exact track is P + r0*basis.
    # Remove its best affine motion. The remainder is linear in initial range.
    trial=np.column_stack((np.ones(len(pink)),f[1:]/30))
    def residual(Y):
        return Y-trial @ np.linalg.lstsq(trial,Y,rcond=None)[0]
    basis=(altfixed-camera[1:])/30
    y,z=residual(camera[1:]),residual(basis)
    optimum=-np.sum(y*z)/np.sum(z*z)
    exact=[]
    for nm in [8.,29.4,30.,38.43,optimum]:
        X=camera[1:]+nm*basis
        assert np.max(norm(unit(X-camera[1:])-r))<1e-10 and np.ptp(X[:,2])<1e-8
        err=norm(residual(X))
        exact.append(dict(range_at_label_11_nm=nm,rms_m=np.sqrt(np.mean(err**2)),maximum_m=err.max()))
    save("exact",exact)
    T=flat_fit()
    variations=[]
    sources=[]
    for case in ("Paper ray approximation","smooth","smooth_thirty","nominal","fixed_level"):
        sphere=case!="Paper ray approximation"
        P,T=s03(case,links) if sphere else (camera,T)
        C=P[0]+ratio*(P[-1]-P[0])
        if sphere:
            C=unit(C)*O
        for i,g in enumerate(f):
            sources.append(dict(case=case,wmv=g,**{prefix+axis+"_m":v[i,j] for prefix,v in
                                [("camera_",P),("control_",C),("far_",T)] for j,axis in enumerate("xyz")}))
        N,k=plane(P,T)
        N0,k0=plane(C,T)
        assert max(norm(N[[0,-1]]-N0[[0,-1]]))<1e-5
        delta=P-C
        rhs=(1-k[:,None])*(delta-(T-C)*((delta@n)/((T-C)@n))[:,None])
        assert np.max(norm((N-N0)-rhs))<1e-5
        record(case,P,N,sphere,k)
        record(case+" chord",C,N0,sphere,k0)
        constant=np.full(len(k),k[0])
        record(case+" fixed ratio",P,P+k[0]*(T-P),sphere,constant)
        if case=="smooth":
            record("True level source",P,T,sphere)
            for dist in (6,7,8,9,10,12):
                for angle in (-35,-30,-25,-20,-15,-10):
                    trial,_=plane(P,T,dist,angle)
                    along=(trial-trial[0])@bearing(angle)
                    peak=int(along.argmax())
                    variations.append(dict(range_nm=dist,heading=angle,turn_wmv=f[peak] if peak not in [0,len(f)-1] else "",
                        return_m=along[peak]-along[-1],rise_ft=alt(trial,True)[-1]))
    save("sources",sources)
    save("controls",report)
    save("paths",paths)
    save("vectors",shares)
    save("variations",variations)
    print("Reverse in sensitivity grid",sum(x["turn_wmv"]!="" for x in variations),"/",len(variations))


if __name__=="__main__":
    main()
