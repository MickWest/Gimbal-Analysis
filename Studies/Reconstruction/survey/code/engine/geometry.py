"""Camera/projected-cloud geometry. Units metres and radians; ENU x,y,z.

Roll r rotates image right toward world down. Camera axes are right/down/forward.
Cloud surface is a spherical layer by default, with an optional plane diagnostic.
Its altitude is assumed. Image observations alone do not identify depth or wind.
"""
import numpy as np
import os
import camera as shared_camera

FPS=30000/1001
CX,CY=317.5,241.5
# Default 0.35 deg across 428 source pixels. GIMBAL_FOV_DEG overrides it for
# explicit field-of-view profile runs only; every default run is unchanged.
FOV_DEG=float(os.environ.get('GIMBAL_FOV_DEG','0.35'))
FOCAL=428/(2*np.tan(np.deg2rad(FOV_DEG)/2))
EARTH_RADIUS=6371000.
PLATFORM_ALTITUDE=7620.

basis = shared_camera.basis

def rays(p,angles,intrinsics=None):
    return shared_camera.rays(p,angles,np.array([*(intrinsics[:2] if intrinsics is not None else (CX,CY)),*((intrinsics[2],)*2 if intrinsics is not None else (FOCAL,FOCAL))]))

def intersect(p,angles,centers,depth,surface='sphere',earth_radius=EARTH_RADIUS,intrinsics=None):
    ray=rays(p,angles,intrinsics); scale=(-depth-centers[:,2])/ray[:,2]
    if surface=='sphere':
        c=centers+[0,0,earth_radius+PLATFORM_ALTITUDE]
        aa=np.sum(ray*ray,axis=1);bb=np.sum(c*ray,axis=1)
        cc=np.sum(c*c,axis=1)-(earth_radius+PLATFORM_ALTITUDE-depth)**2
        disc=bb*bb-aa*cc
        # The tangent is the limit of this layer; points above it are invalid.
        scale=cc/(-bb+np.sqrt(np.maximum(disc,0)))
    return centers+ray*scale[:,None]

def tangent_clearance(p,angles,centers,depth,earth_radius=EARTH_RADIUS,intrinsics=None):
    """Positive metres means ray intersects the cloud sphere. Reject negatives.

    intersect() clips the discriminant solely to permit optimizer continuation;
    clipped rays are NOT valid surface observations or renderable cloud pixels.
    """
    ray=rays(p,angles,intrinsics);c=centers+[0,0,earth_radius+PLATFORM_ALTITUDE]
    bb=np.sum(c*ray,axis=1);aa=np.sum(ray*ray,axis=1)
    nearest=np.sqrt(np.maximum(0,np.sum(c*c,axis=1)-bb*bb/aa))
    return np.where(bb<0,earth_radius+PLATFORM_ALTITUDE-depth-nearest,-1e6)

def project(points,angles,centers,intrinsics=None):
    return shared_camera.project(points,angles,centers,np.array([*(intrinsics[:2] if intrinsics is not None else (CX,CY)),*((intrinsics[2],)*2 if intrinsics is not None else (FOCAL,FOCAL))]))

def platform(bank,speed_knots=351,wind=(0.,0.),earth_radius=EARTH_RADIUS):
    dt=1/FPS;v=speed_knots*.514444
    rate=9.78*np.tan(np.deg2rad(bank))/v
    heading=np.r_[0,np.cumsum((rate[1:]+rate[:-1])*.5*dt)]
    vel=np.column_stack([v*np.sin(heading)+wind[0],v*np.cos(heading)+wind[1],np.zeros(len(bank))])
    pos=np.vstack([np.zeros(3),np.cumsum((vel[1:]+vel[:-1])*.5*dt,axis=0)])
    radius=earth_radius+PLATFORM_ALTITUDE
    pos[:,2]=-np.sum(pos[:,:2]**2,axis=1)/(radius+np.sqrt(radius**2-np.sum(pos[:,:2]**2,axis=1)))
    return pos,heading

def projection_matrix(angles,center,depth):
    # maps [world_x, world_y, 1] on z=-depth to homogeneous pixels.
    R=basis(np.array([angles]))[0].T
    K=np.array([[FOCAL,0,CX],[0,FOCAL,CY],[0,0,1]])
    return K @ np.column_stack([R[:,0],R[:,1],R@(-np.array(center)-[0,0,depth])])
