"""Only the numerical target-centering routine; no Sitrec dependency."""
import numpy as np
from geometry import CX,CY,FOCAL,project

def pointing(target,C,roll,xy):
    los=target-C;distance=np.linalg.norm(los,axis=1);uv=(xy-[CX,CY])/FOCAL
    bearing=np.unwrap(np.arctan2(los[:,0],los[:,1]));el=np.arcsin(los[:,2]/distance)
    yaw=bearing-(uv[:,0]*np.cos(roll)-uv[:,1]*np.sin(roll))/np.cos(el)
    elev=el+uv[:,0]*np.sin(roll)+uv[:,1]*np.cos(roll);a=np.column_stack([yaw,elev,roll])
    for _ in range(3):
        err=(project(target,a,C)-xy)/FOCAL
        a[:,0]+=(err[:,0]*np.cos(roll)-err[:,1]*np.sin(roll))/np.cos(a[:,1])
        a[:,1]-=err[:,0]*np.sin(roll)+err[:,1]*np.cos(roll)
    return a

