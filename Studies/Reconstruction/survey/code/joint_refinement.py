"""All-data local-motion and full-panorama refinement of a declared survey subset.

Run beside the portable code modules. No network or application checkout needed.
The panorama and local residuals reuse observations; neither is independent evidence.
"""
from pathlib import Path
import argparse,concurrent.futures,csv,hashlib,json,os,subprocess,sys,types
import numpy as np

HERE=Path(__file__).resolve().parent
PORT=HERE/'public_code' if (HERE/'public_code').exists() else HERE
sys.path.insert(0,str(PORT))
RANGES=[6,8,12,20,32,50]
FAMILIES=['constant','turn','stop_climb']
RULE={'ranges_nm':RANGES,'families':FAMILIES,'selection':'For each family and initial range, select the admissible broad-survey cell with lowest training objective across all five matched nuisance profiles and three camera models; ties break by cell identifier.',
      'selection_uses':'Training objective only, not Katana or historical excluded motion scores. The original survey used all accepted endpoint rays for physical admissibility.',
      'fit':'All 8120 cloud matches and retained nontransition HUD rows; three locally calibrated chain-surrogate passes, 100 evaluations per pass. Select feasible candidate including seed by exact full-graph joint objective.',
      'shape_weight_px':3.,'passes':3,'iterations':100,'validation':'None. The refinement fits all cloud observations and the derived panorama together. All results are conditional constructions, not probabilities or global optima.'}

def load(p):return json.loads(Path(p).read_text())
def dump(p,x):Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(x,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

class ChainShape:
    def __init__(self,p,i,j,n):
        self.take=np.flatnonzero(j==i+1);self.group=i[self.take];self.n=n
        self.count=np.bincount(self.group,minlength=n-1)
        if np.any(self.count<3):raise ValueError('Missing adjacent-frame transform')
        self.p=p[self.take];self.pm=self.means(self.p);self.pc=self.p-self.pm[self.group]
    def sums(self,x):return np.bincount(self.group,weights=x,minlength=self.n-1)
    def means(self,p):return np.column_stack([self.sums(p[:,k])/self.count for k in range(2)])
    def path(self,q):
        qm=self.means(q[self.take]);qc=q[self.take]-qm[self.group]
        angle=np.arctan2(self.sums(self.pc[:,0]*qc[:,1]-self.pc[:,1]*qc[:,0]),self.sums(np.sum(self.pc*qc,axis=1)))
        c,s=np.cos(angle),np.sin(angle);center=np.array([317.5,241.5]);pp=center-self.pm
        delta=qm+np.column_stack([c*pp[:,0]-s*pp[:,1],s*pp[:,0]+c*pp[:,1]])-center
        theta=np.r_[0,-np.cumsum(angle)];c,s=np.cos(theta[1:]),np.sin(theta[1:])
        increments=-np.column_stack([c*delta[:,0]-s*delta[:,1],s*delta[:,0]+c*delta[:,1]])
        path=np.vstack([np.zeros(2),np.cumsum(increments,axis=0)])
        phi=np.arctan2(path[-1,1],path[-1,0]);c,s=np.cos(phi),np.sin(phi)
        return path @ np.array([[c,-s],[s,c]])

def select(survey,out):
    rows=[load(p) for p in (survey/'cells').glob('*/Result.json')]
    protocol_path=survey/'ProtocolFull.json' if (survey/'ProtocolFull.json').exists() else survey/'Protocol.json'
    expected={c['id']for c in load(protocol_path)['cells']}
    if len(expected)!=450 or {r['cell']for r in rows}!=expected:raise ValueError(f'Expected exact complete 450-cell protocol, found {len(rows)} results')
    selected=[]
    for family in FAMILIES:
        for distance in RANGES:
            pool=[r for r in rows if r['family']==family and r['range_initial_nm']==distance and r['admissible']]
            if not pool:raise ValueError(f'No admissible seed for {family} {distance}')
            row=min(pool,key=lambda r:(r['objective'],r['cell']));d=survey/'cells'/row['cell']
            selected.append({'id':f'joint_r{distance}_{family}','source_cell':row['cell'],'cell':load(d/'Inputs.json')['cell'],
                             'seed_parameters':load(d/'Scene.json')['fit_parameters'],'seed_training_objective':row['objective'],
                             'seed_scene_sha256':sha(d/'Scene.json'),'seed_solver_success':row['solver_success']})
    dump(out/'Selection.json',{'rule':RULE,'driver_sha256':sha(__file__),'selected':selected})
    return selected

def worker(selection,out,cell_id):
    from survey_api import make_problem,full_graph_path
    record=next(r for r in load(selection)['selected']if r['id']==cell_id)
    dest=out/'cells'/cell_id;dest.mkdir(parents=True,exist_ok=True)
    cell=record['cell'];p=make_problem(cell,holdout='none',output_dir=dest/'engine_outputs')
    from joint_validation import wind_vector
    source=np.asarray(load(PORT/'data/source_katana.json')['aligned_center_px'])
    chain=ChainShape(p.p,p.i,p.j,len(p.frames));base_residual=p.residual
    target=source.copy()
    def residual(self,x,weights=None):return np.r_[base_residual(x,weights),(chain.path(self.diagnostics(x)[0])-target).ravel()/3.]
    p.residual=types.MethodType(residual,p)
    def score(x):
        pred,be,clear,a,disp=p.diagnostics(x);full,katana=full_graph_path(p,pred);ch=chain.path(pred)
        r=base_residual(x);n=2*int(p.train.sum())
        local=float(np.sum(4*(np.sqrt(1+(r[:n]/2)**2)-1))+.5*np.sum(r[n:]**2))
        shape=float(.5*np.sum(((full-source)/3)**2))
        _,C,T,_,_,_,_=p.scene(x);wc=wind_vector(x[14],x[15]);earth=np.array([0,0,p.R+7620.])
        ce=C+p.time[:,None]*wc+earth;te=T+p.time[:,None]*wc+earth;v=te-ce
        u=np.clip(-np.sum(ce*v,axis=1)/np.sum(v*v,axis=1),0,1)
        alt=float((np.linalg.norm(te,axis=1)-p.R).min());los=float((np.linalg.norm(ce+u[:,None]*v,axis=1)-p.R).min())
        valid=bool(np.isfinite(pred).all()and np.all(clear>0)and alt>=0 and los>=0)
        katana.update(exact_joint_objective=local+shape,local_robust_and_prior_cost=local,exact_shape_cost=shape,
                      admissible=valid,minimum_clearance_m=float(clear.min()),invalid_endpoint_count=int((clear<=0).sum()),
                      target_minimum_altitude_m=alt,target_minimum_los_earth_clearance_m=los,
                      all_local_rms_px=float(np.sqrt(np.mean(np.sum((pred-p.q)**2,axis=1)))),
                      geometry_path_rms_px=float(np.sqrt(np.mean(np.sum((full-source)**2,axis=1)))),
                      hud_all_bin_fraction=float(np.mean(abs(be)<.01)),hud_all_rms_violation_deg=float(np.sqrt(np.mean(be**2))))
        return full,ch,katana
    x=np.asarray(record['seed_parameters']);full,ch,meta=score(x)
    candidates=[];records=[]
    for k in range(4):
        if k:
            target=source-(full-ch)
            dump(dest/f'pass_{k}_target.json',{'aligned_target_px':target.tolist(),'previous_parameters':x.tolist()})
            x,fit=p.fit(100,initial=x);full,ch,meta=score(x)
        else:fit={'success':False,'message':'Survey seed retained as candidate; not an all-data joint optimum','nfev':0,'optimality':None,'cost':meta['exact_joint_objective']}
        item={'pass':k,'parameters':x.tolist(),'fit':fit,**meta};records.append(item);dump(dest/f'pass_{k}.json',item)
        if meta['admissible']:candidates.append((meta['exact_joint_objective'],k,x.copy(),meta,fit))
        print(cell_id,k,meta['all_local_rms_px'],meta['geometry_path_rms_px'],meta['admissible'],flush=True)
    if not candidates:raise ValueError('No admissible seed or refined candidate')
    _,k,x,meta,fit=min(candidates,key=lambda q:q[0]);d=p.save(cell_id,x,fit)
    contacts=[p.names[j]for j in p.active if min(x[j]-p.lo[j],p.hi[j]-x[j])<.001*(p.hi[j]-p.lo[j])]
    d.update(refinement_selection=record,refinement_rule=RULE,selected_pass=k,exact_model_katana=meta,
             heldout_is_independent=False,heldout_excluded_from_this_fit=False,validation_note=RULE['validation'],
             roll_correction_knots_deg=x[p.physical_n:].tolist(),roll_correction_times_s=np.asarray(p.correction_times).tolist(),bound_contacts=contacts)
    d['heldout']['interpretation']='Included in all-data fit; not validation.'
    dump(dest/'Scene.json',d);dump(dest/'Katana.json',meta)
    row={key:meta[key]for key in ['admissible','all_local_rms_px','geometry_path_rms_px','hud_all_bin_fraction','hud_all_rms_violation_deg','minimum_clearance_m','invalid_endpoint_count','target_minimum_altitude_m','target_minimum_los_earth_clearance_m','exact_joint_objective']}
    row.update(cell=cell_id,source_cell=record['source_cell'],family=cell['family'],range_initial_nm=cell['range_initial_nm'],camera=cell['camera'],stage=cell['stage'],
               active_parameters=len(p.active),geometry_bow_px=meta['signed_max_sag_px'],fov_deg=cell['nuisance']['fov_deg'],selected_pass=k,
               selected_solver_success=fit['success'],selected_nfev=fit['nfev'],selected_optimality=fit['optimality'],bound_contacts=';'.join(contacts),
               depth_m=float(x[3]),minimum_range_nm=d.get('target_minimum_range_nm',float(np.linalg.norm(np.asarray(d['target_track_m'])[p.frames]-np.asarray(d['platform_m']),axis=1).min()/1852)))
    dump(dest/'Result.json',row)
    pred,be,clear,*_=p.diagnostics(x)
    np.savez_compressed(dest/'Residuals.npz',p=p.p,q=p.q,pred=pred,frames0=p.frames[p.i],frames1=p.frames[p.j],train=p.train,hud_frames=p.frames,hud_bin_error=be,hud_train=p.hud_train,clearance=clear)
    dump(dest/'Protocol.json',{'selection':record,'rule':RULE,'records':records,'driver_sha256':sha(__file__)})

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--survey',type=Path,default=HERE/'survey_results');ap.add_argument('--out',type=Path,default=HERE/'joint_results')
    ap.add_argument('--select',action='store_true');ap.add_argument('--run',action='store_true');ap.add_argument('--cell');ap.add_argument('--workers',type=int,default=4);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if a.select:select(a.survey,a.out)
    if a.cell:return worker(a.out/'Selection.json',a.out,a.cell)
    if a.run:
        ids=[r['id']for r in load(a.out/'Selection.json')['selected']]
        def runone(i):
            dest=a.out/'cells'/i;dest.mkdir(parents=True,exist_ok=True)
            with(dest/'Run.log').open('w')as log:
                e=os.environ.copy();e.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
                r=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--out',str(a.out.resolve()),'--cell',i],stdout=log,stderr=subprocess.STDOUT,env=e)
            if r.returncode:raise RuntimeError(f'{i} failed: see Run.log')
            return i
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers)as pool:
            for i in pool.map(runone,ids):print('COMPLETE',i,flush=True)
    results=[load(p)for p in sorted((a.out/'cells').glob('*/Result.json'))]
    dump(a.out/'Results.json',{'rule':RULE,'results':results})
    if results:
        with(a.out/'Results.csv').open('w')as f:w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
if __name__=='__main__':main()
