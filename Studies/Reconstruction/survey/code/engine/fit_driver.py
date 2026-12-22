"""Shared camera correction family, independent of application IO."""
import numpy as np
from scipy.interpolate import CubicSpline
from joint_validation import JointProblem,reserved
from sitrec_scene import pointing

def camera_variant(base,knots):
    class Corrected(base):
        def __init__(self,**kw):
            super().__init__(**kw)
            self.physical_n=len(self.x0)
            self.correction_times=np.linspace(0,self.time[-1],knots) if knots else []
            if knots:
                self.names=list(self.names)+[f'output_roll_correction_{i}_deg'for i in range(knots)]
                self.steps=np.r_[self.steps,np.full(knots,.001)]
                self.x0=np.r_[self.x0,np.zeros(knots)];self.lo=np.r_[self.lo,np.full(knots,-12.)];self.hi=np.r_[self.hi,np.full(knots,12.)]
                self.active=np.flatnonzero(self.hi>self.lo)
        def scene(self,x):
            a,C,T,h,bb,mm,theta=super().scene(x[:self.physical_n])
            if knots:
                corr=CubicSpline(self.correction_times,x[self.physical_n:],bc_type='natural')(self.time[self.frames])
                a=pointing(T[self.frames],C[self.frames],a[:,2]+np.deg2rad(corr),self.xy[self.frames])
            return a,C,T,h,bb,mm,theta
        def residual(self,x,weights=None):
            r=super().residual(x,weights)
            if knots:
                z=x[self.physical_n:];r=np.r_[r,z/8,np.diff(z,n=2)/3]
            return r
    return Corrected
