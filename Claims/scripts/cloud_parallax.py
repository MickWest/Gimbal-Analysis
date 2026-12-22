"""S11. Replay the existing 30 NM example. No optimization or camera correction."""
from dataclasses import replace
import numpy as np
from jet import Project, Setup, A, B, NM, FT, R, FPS, norm, unit, offsets, table
from redline import save, center
from panorama_rise import load

# Deliberately frozen to the S02 example.
PARAMS=Setup(nm=30.,el=-2.,fov=.35,cloud_ft=15000.,wind=17.,from_deg=-65.,
             platform_dz=0.,az_adjust=0.,k=0.,flat=False,jet_wind=120.,jet_from=-35.)
SPEED=350.
HEADING=-65.609519
K=np.arange(A,B+1)
assert (A+1,B+1,len(K))==(868,925,58)

def series(p,xy):
    # Project expects a location relative to the frame center and subtracts the
    # earlier study's centroid offset. Give it the explicit patch-relative ray.
    m=Project(p,K,xy=xy+offsets([A])[0])
    np.testing.assert_allclose(m.xy,xy,rtol=0,atol=1e-9)
    relative,elevation,range_nm,gain=m.project(SPEED,HEADING,gamma=0.)
    target,_,_,_=m.project(SPEED,HEADING,gamma=0.,return_geometry=True)
    # Check constant spherical altitude. Cross-check the cloud's apparent depression
    # against local up without using the image-plane subtraction.
    np.testing.assert_allclose(norm(target+m.camera)-R,m.alt,rtol=0,atol=1e-6)
    np.testing.assert_allclose(norm(m.camera)-R,25000*FT,rtol=0,atol=1e-6)
    np.testing.assert_allclose(norm(m.cloud+m.camera)-R,p.cloud_ft*FT,rtol=0,atol=1e-6)
    assert (gain==0).all()
    el=np.arcsin(np.sum(unit(m.cloud)*m.up,axis=1))
    cloud_angle=(el-el[0])*m.f
    cloud_in_view=elevation-relative[:,1]
    assert np.max(np.abs(cloud_angle-cloud_in_view))<.01
    return dict(level_up=relative[:,1],level_left=-relative[:,0],jet_elevation=elevation,
                cloud_elevation=cloud_angle,cloud_reference=cloud_in_view,
                jet_nm=range_nm,cloud_nm=norm(m.cloud)/NM,jet_alt_ft=m.alt/FT)

def compute():
    prior=next(r for r in table("jet-levels") if float(r["kt"])==350.)
    assert float(prior["heading"])==HEADING and float(prior["nm"])==PARAMS.nm
    track=load("bank-rise")
    patch=load("straight-centroids")[K]
    assert np.array_equal(patch["wmv"],K)
    dx,dy=patch["x"]-center[0],patch["y"]-center[1]
    results=[]
    controls=[]
    for mode in ("bank","projected"):
        t=track[(track["method"]==mode)&(track["frame"]>=A+1)&(track["frame"]<=B+1)]
        assert np.array_equal(t["frame"],K+1)
        a=np.deg2rad(t["level_ccw_deg"])
        x=dx*np.cos(a)+dy*np.sin(a)
        y=dy*np.cos(a)-dx*np.sin(a)
        observed_left=t["center_left"]-(x-x[0])
        center_up=t["ring_residual"]
        shape_up=t["patch_observed"]
        np.testing.assert_allclose(center_up-(y-y[0]),shape_up,atol=.00003)
        # Same 150 x 75 reference region used for the original level-flight example.
        sky=np.array([-30.5,94.])-np.array([x[0],y[0]])
        z=series(PARAMS,sky)
        still=series(replace(PARAMS,wind=0.),sky)
        if mode=="projected":
            old=load("jet-timeline")
            np.testing.assert_allclose(z["level_up"],old["level_up"],rtol=0,atol=.00001)
            np.testing.assert_allclose(z["level_left"],-old["level_right"],rtol=0,atol=.00001)
        if mode=="bank":
            for alt,wind in [(14000.,17.),(15000.,0.),(15000.,17.),(16000.,17.)]:
                c=series(replace(PARAMS,cloud_ft=alt,wind=wind),sky)
                controls.append(dict(cloud_ft=alt,cloud_wind_kt=wind,heading=HEADING,
                    jet_kt=SPEED,cloud_distance_nm=c["cloud_nm"][0],
                    cloud_reference_px=c["cloud_reference"][-1],
                    jet_elevation_px=c["jet_elevation"][-1],model_up_px=c["level_up"][-1],
                    model_left_px=c["level_left"][-1],center_minus_model_px=center_up[-1]-c["level_up"][-1],
                    shape_minus_model_px=shape_up[-1]-c["level_up"][-1]))
        for j,i in enumerate(K):
            prediction=z["level_up"][j]
            results.append(dict(method=mode,frame=int(i+1),elapsed_s=j/FPS,level_deg=t["level_ccw_deg"][j],
                ring_up=t["ring_observed"][j],rotation=t["ring_rotation"][j],center_up=center_up[j],
                shape_up=shape_up[j],shape_left=observed_left[j],shape_vs_center=shape_up[j]-center_up[j],
                jet_nm=z["jet_nm"][j],cloud_nm=z["cloud_nm"][j],jet_alt_ft=z["jet_alt_ft"],
                jet_elevation=z["jet_elevation"][j],cloud_elevation=z["cloud_elevation"][j],
                cloud_reference=z["cloud_reference"][j],stationary_cloud_reference=still["cloud_reference"][j],
                model_up=prediction,model_left=z["level_left"][j],
                center_minus_model=center_up[j]-prediction,shape_minus_model=shape_up[j]-prediction,
                shape_left_minus_model=observed_left[j]-z["level_left"][j]))
        e=center_up-z["level_up"]
        err=shape_up-z["level_up"]
        print(mode,"center endpoint fraction",z["level_up"][-1]/center_up[-1],
              "shape endpoint fraction",z["level_up"][-1]/shape_up[-1],
              "center and shape vertical RMS",np.sqrt(np.mean(e*e)),np.sqrt(np.mean(err*err)))
        print(mode,"maximum center miss",np.max(abs(e)),"frame",K[np.argmax(abs(e))]+1)
    save("cloud-parallax",results)
    save("cloud-parallax-checks",controls)
    return results,controls

if __name__=="__main__":
    compute()
