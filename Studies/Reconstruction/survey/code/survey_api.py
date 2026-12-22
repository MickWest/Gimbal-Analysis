"""Portable shared survey construction and exact derived panorama API.

Call make_problem once per process/FOV calibration. The function loads only
exported observations. Saving a problem writes to the explicit output directory.
"""
import os,sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent

def make_problem(cell, *, holdout='all', data_dir=None, output_dir=None):
    n=cell['nuisance']
    wanted=float(n['fov_deg'])
    if 'geometry' in sys.modules and abs(sys.modules['geometry'].FOV_DEG-wanted)>1e-12:
        raise RuntimeError('Different FOV already imported: use a fresh worker process for each calibration')
    os.environ['GIMBAL_FOV_DEG']=str(wanted)
    data=Path(data_dir or ROOT/'data').resolve()
    if 'data_paths' in sys.modules and sys.modules['data_paths'].DATA.resolve()!=data:
        raise RuntimeError('Different observations already imported: use a fresh worker process')
    os.environ['GIMBAL_REVIEW_DATA']=str(data)
    dest=Path(output_dir or os.environ.get('GIMBAL_REVIEW_RESULTS','results')).resolve();dest.mkdir(parents=True,exist_ok=True)
    os.environ['GIMBAL_REVIEW_RESULTS']=str(dest)
    if str(ROOT/'engine') not in sys.path:sys.path.insert(0,str(ROOT/'engine'))
    from fit_driver import camera_variant,JointProblem
    from near_problem import NearProblem
    import data_paths
    # This explicit update permits another output destination, never an input write.
    data_paths.RESULTS=dest
    import joint_validation,near_problem
    joint_validation.RESULTS=dest;near_problem.OUT=dest
    family=cell['family'];camera=cell['camera'];smooth=camera=='smooth6'
    base=camera_variant(NearProblem if family=='stop_climb' else JointProblem,6 if smooth else 0)
    class Problem(base):
        def residual(self,x,weights=None):
            r=super().residual(x,weights)
            # Only TRAINING endpoints enter the feasibility objective; accepted
            # endpoints in all blocks are checked after fitting for admissibility.
            clear=self.diagnostics(x)[2]
            return np.r_[r,np.minimum(clear[self.train]-50,0).ravel()/.2]
    p=Problem(model='zaine'if camera=='bankpitch'else'human',bank='line',range_nm=cell['range_initial_nm'],speed=n['target_speed_knots'],
              holdout=holdout,freecloud=True,freewind=False,freepitch=False,freeoffset=False,speedhud=True,free_temperature=False,
              latency_min=-36.,bank_sigma=.25,wind_profile='far',platform_wind_from=n['platform_wind_from_deg'],platform_wind_knots=n['platform_wind_knots'])
    p.lo[3]=300;p.hi[3]=7300;p.lo[10]=-3;p.hi[10]=3;p.lo[11]=-36;p.hi[11]=24
    for k,key in [(8,'pitch_deg'),(12,'target_wind_from_deg'),(13,'target_wind_knots'),(14,'cloud_wind_from_deg'),(15,'cloud_wind_knots'),(17,'platform_temperature_K')]:
        p.x0[k]=n[key];p.lo[k]=p.hi[k]=n[key]
    if smooth:p.lo[p.physical_n:]=-60;p.hi[p.physical_n:]=60
    if family=='stop_climb':
        p.lo[4:8]=[.05,15,0,0];p.hi[4:8]=[30,34,.025,400];p.x0[16]=n['climb_midpoint_s'];p.lo[16]=p.hi[16]=p.x0[16]
    else:
        p.x0[4:8]=0;p.lo[4:8]=0;p.hi[4:8]=0
        if family=='turn':p.lo[4:6]=[-40,-60];p.hi[4:6]=[40,60]
    p.active=np.flatnonzero(p.hi>p.lo)
    return p

def full_graph_path(problem,pred):
    """Use all accepted source starts, recomputed rigid edges, 60 pose iterations."""
    from joint_shape_outer import exact_path
    return exact_path(problem,pred)
