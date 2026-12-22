"""Derived exact rigid panorama path from projected cloud endpoints."""
import numpy as np
from panorama import fit_poses,curve

def exact_path(p,pred):
    edges=[]
    for i,j in np.unique(np.column_stack([p.i,p.j]),axis=0):
        take=(p.i==i)&(p.j==j);a=p.p[take];b=pred[take]
        ac=a-a.mean(0);bc=b-b.mean(0)
        angle=np.arctan2(np.sum(ac[:,0]*bc[:,1]-ac[:,1]*bc[:,0]),np.sum(ac*bc))
        c,s=np.cos(angle),np.sin(angle);R=np.array([[c,-s],[s,c]])
        trans=b.mean(0)-R @ a.mean(0)
        edges.append({'f0':int(i*5),'f1':int(j*5),'matches':np.column_stack([a,b]).tolist(),'transform':[float(angle),*trans.tolist()]})
    z,stats,_=fit_poses(edges,max_iterations=60)
    cv=curve(z)
    return np.asarray(cv['aligned_center_px']),{'statistics':stats,**cv}

