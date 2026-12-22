"""Portable near/far local-motion + HUD fit from exported observations.

This baseline CLI does not include the later panorama-path objective. A saved
scene can be evaluated exactly with --evaluate-scene; this evaluates geometry
and local residuals, not the historical optimizer's global objective.
"""
import argparse,json,os,sys
from pathlib import Path
import numpy as np

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',default=str(Path(__file__).parent/'data'));ap.add_argument('--out',required=True);ap.add_argument('--family',choices=['near','far'],default='far');ap.add_argument('--range-nm',type=float);ap.add_argument('--speed-knots',type=float,default=340);ap.add_argument('--law',choices=['human','zaine','bank','sincos','level'],default='human');ap.add_argument('--fov-deg',type=float,default=.35);ap.add_argument('--roll-knots',type=int,default=0);ap.add_argument('--turn',action='store_true');ap.add_argument('--iterations',type=int,default=80);ap.add_argument('--evaluate-scene');args=ap.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True);os.environ['GIMBAL_REVIEW_DATA']=str(Path(args.data).resolve());os.environ['GIMBAL_REVIEW_RESULTS']=str(out.resolve());saved=json.loads(Path(args.evaluate_scene).read_text()) if args.evaluate_scene else None
    os.environ['GIMBAL_FOV_DEG']=str(saved.get('fov_deg',args.fov_deg) if saved else args.fov_deg)
    sys.path.insert(0,str(Path(__file__).parent/'engine'))
    from joint_validation import JointProblem
    from near_problem import NearProblem
    from sitrec_scene import pointing
    from scipy.interpolate import CubicSpline
    family=args.family
    if saved and ('ground_stop_time_s' in saved['fit_parameter_names']):family='near'
    base=NearProblem if family=='near' else JointProblem
    knots=len(saved.get('roll_correction_knots_deg',[])) if saved else args.roll_knots
    # Saved scenes can retain correction names without the redundant values field.
    if saved:knots=sum(n.startswith('output_roll_correction_') for n in saved['fit_parameter_names'])
    class Corrected(base):
        def __init__(self,**kw):
            super().__init__(**kw);self.physical_n=len(self.x0);self.correction_times=np.linspace(0,self.time[-1],knots) if knots else []
            if knots:
                self.names=list(self.names)+[f'output_roll_correction_{i}_deg' for i in range(knots)];self.steps=np.r_[self.steps,np.full(knots,.001)];self.x0=np.r_[self.x0,np.zeros(knots)];self.lo=np.r_[self.lo,np.full(knots,-40.)];self.hi=np.r_[self.hi,np.full(knots,40.)];self.active=np.flatnonzero(self.hi>self.lo)
        def scene(self,x):
            a,C,T,h,bb,mm,theta=super().scene(x[:self.physical_n])
            if knots:
                correction=CubicSpline(self.correction_times,x[self.physical_n:],bc_type='natural')(self.time[self.frames]);a=pointing(T[self.frames],C[self.frames],a[:,2]+np.deg2rad(correction),self.xy[self.frames])
            return a,C,T,h,bb,mm,theta
        def residual(self,x,weights=None):
            r=super().residual(x,weights)
            if knots:z=x[self.physical_n:];r=np.r_[r,z/8,np.diff(z,n=2)/3]
            return r
    options=dict(model=args.law,bank='line',range_nm=args.range_nm or (8 if family=='near' else 32),speed=args.speed_knots,holdout='none',freecloud=True,speedhud=True,latency_min=-24.)
    if saved:options={k:v for k,v in saved['options'].items() if k!='target_family'}
    problem=Corrected(**options)
    if not saved and family=='far' and not args.turn:problem.lo[4:8]=problem.hi[4:8]=problem.x0[4:8]=0;problem.active=np.flatnonzero(problem.hi>problem.lo)
    if saved:
        x=np.array(saved['fit_parameters']);pred,binerr,clear,*_=problem.diagnostics(x);a,C,T,*_=problem.scene(x)
        report={'scope':'Saved-scene geometry and local-motion evaluation only; not global-objective reproduction.','parameters':len(x),'matches':len(pred),'local_motion_rms_px':float(np.sqrt(np.mean(np.sum((pred-problem.q)**2,axis=1)))),'minimum_matched_ray_clearance_m':float(clear.min()),'angles_max_abs_difference_rad':float(np.max(abs(a-np.asarray(saved['angles_rad'])))),'platform_max_abs_difference_m':float(np.max(abs(C[problem.frames]-np.asarray(saved['platform_m'])))),'target_max_abs_difference_m':float(np.max(abs(T-np.asarray(saved['target_track_m']))))}
        (out/'evaluation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    else:
        x,fit=problem.fit(args.iterations);doc=problem.save('fit',x,fit);doc['public_cli_scope']='Local cloud-motion + HUD baseline; no panorama-path objective; no blind validation.';(out/'scene_fit.json').write_text(json.dumps(doc,indent=2))

if __name__=='__main__':main()
