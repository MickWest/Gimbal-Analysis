"""Explicit image-coordinate models. ENU, radians, positive camera roll down-right.

These are alternative output-orientation laws, not claims about undocumented
hardware. No measured glare angle enters these functions.
"""
import numpy as np
from camera import basis

def normalize(x):
    length=np.linalg.norm(x,axis=-1,keepdims=True)
    return np.divide(x,length,out=np.full_like(x,np.nan),where=length>1e-12)

def aircraft_axes(heading,pitch,bank):
    # Right/down/forward camera basis also describes an aircraft's attitude.
    b=basis(np.column_stack([heading,pitch,bank]))
    return b[:,:,0],-b[:,:,1],b[:,:,2]

def image_roll(right,angles):
    level=basis(np.column_stack([angles[:,:2],np.zeros(len(angles))]))
    return np.arctan2(np.sum(right*level[:,:,1],axis=1),np.sum(right*level[:,:,0],axis=1))

def laws(angles,heading,bank,pitch):
    b=basis(angles);los=b[:,:,2]
    ar,au,af=aircraft_axes(heading,pitch,bank)
    human=image_roll(normalize(np.cross(los,au)),angles)
    raw=image_roll(normalize(np.cross(los,af)),angles)
    raw=np.unwrap(raw)
    relative_az=angles[:,0]-heading
    return {
        'human':human,
        'zaine':bank+np.arctan(np.tan(pitch)*np.sin(relative_az)),
        'sincos':bank*np.cos(relative_az)+pitch*np.sin(relative_az),
        'bank':bank,
        'level':np.zeros(len(bank)),
        'raw_roll_nod':raw,
        'ring':np.unwrap(np.arctan2(-np.sum(los*ar,axis=1),-np.sum(los*au,axis=1))),
        'nod':np.arccos(np.clip(np.sum(los*af,axis=1),-1,1)),
    }
