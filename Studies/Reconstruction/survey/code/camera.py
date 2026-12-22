"""Standalone pinhole geometry in local right/forward/up coordinates.

Metres/radians; image x right and y down. Positive roll takes image right
into world down. Sphere Earth center is (0,0,-R-platform_altitude).
This module has no application, browser, network or private-file dependency.
"""
import numpy as np

def basis(angles):
    a=np.asarray(angles);yaw,el,roll=np.moveaxis(a,-1,0)
    sy,cy=np.sin(yaw),np.cos(yaw);se,ce=np.sin(el),np.cos(el);sr,cr=np.sin(roll),np.cos(roll)
    f=np.stack([sy*ce,cy*ce,se],axis=-1);r=np.stack([cy,-sy,np.zeros_like(yaw)],axis=-1);d=np.stack([sy*se,cy*se,-ce],axis=-1)
    return np.stack([r*cr[...,None]+d*sr[...,None],d*cr[...,None]-r*sr[...,None],f],axis=-1)

def intrinsics(scene):
    focal=428/(2*np.tan(np.deg2rad(scene.get('fov_deg',.35))/2))
    return np.array([317.5,241.5,focal,focal*scene.get('pixel_aspect_y_over_x',1.)])

def rays(p,angles,K):
    p=np.asarray(p);v=np.concatenate([(p-K[:2])/K[2:],np.ones(p.shape[:-1]+(1,))],axis=-1)
    return np.einsum('...ij,...j->...i',basis(angles),v)

def project(points,angles,centers,K):
    v=np.einsum('...ji,...j->...i',basis(angles),np.asarray(points)-centers)
    return v[...,:2]/v[...,2,None]*K[2:]+K[:2]

def intersect_layer(p,angles,centers,depth,K,earth_radius=6371000.,platform_altitude=7620.):
    ray=rays(p,angles,K);centers=np.asarray(centers);c=centers+[0,0,earth_radius+platform_altitude]
    aa=np.sum(ray*ray,axis=-1);bb=np.sum(c*ray,axis=-1);cc=np.sum(c*c,axis=-1)-(earth_radius+platform_altitude-depth)**2
    discriminant=bb*bb-aa*cc;valid=(discriminant>=0)&(bb<0)
    scale=np.full_like(bb,np.nan,dtype=float);scale[valid]=cc[valid]/(-bb[valid]+np.sqrt(discriminant[valid]));valid&=scale>0
    return centers+ray*scale[...,None],valid

def expand_scene(scene):
    frames=np.asarray(scene['frames'],int);n=len(scene.get('exposure_times_s',[])) or int(max(frames)+1)
    time=np.asarray(scene.get('exposure_times_s',np.maximum(np.arange(n)-2,0)/scene.get('fps',30000/1001)))
    def interp(values,knots):
        v=np.asarray(values);return np.column_stack([np.interp(time,time[np.asarray(knots,int)],v[:,j]) for j in range(3)])
    A=interp(scene['angles_rad'],frames);C=interp(scene['platform_m'],frames)
    T=interp(scene['target_track_m'],scene['target_track_frames']) if 'target_track_m' in scene else None
    return A,C,T,time
