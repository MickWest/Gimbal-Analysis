"""Systematic, explicitly descriptive survey of Gimbal target-path families.

Run `python fit_survey.py --make-protocol`, then `--run --workers 2`.
Each fit runs in its own process so import-time FOV calibration cannot leak.
No raw pixel matching, browser, public write, or probability inference occurs.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor,as_completed

ROOT=Path(__file__).resolve().parent;W=Path(os.environ.get('GIMBAL_SURVEY_OUTPUT',ROOT/'survey_results'));ENGINE=ROOT/'engine'
RANGES=[2,4,6,8,12,20,32,50,80,120]
FAMILIES=['constant','turn','stop_climb']
CAMERAS=['vector','bankpitch','smooth6']
NOMINAL={'fov_deg':.35,'platform_wind_from_deg':270.,'platform_wind_knots':120.,'cloud_wind_from_deg':240.,'cloud_wind_knots':17.,
         'target_wind_from_deg':274.,'target_wind_knots':65.,'target_speed_knots':340.,'platform_temperature_K':238.61009,'pitch_deg':3.6,'climb_midpoint_s':27.}
NUISANCE_BOUNDS={'fov_deg':[.26,.44],'platform_wind_from_deg':[225.,315.],'platform_wind_knots':[60.,160.],
                 'cloud_wind_from_deg':[180.,300.],'cloud_wind_knots':[0.,45.],'target_wind_from_deg':[220.,330.],
                 'target_wind_knots':[0.,120.],'target_speed_knots':[180.,500.],'platform_temperature_K':[223.,253.],
                 'pitch_deg':[2.,6.],'climb_midpoint_s':[22.,30.]}

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,d):Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(d,indent=2)+'\n')

def make_protocol(args):
    from scipy.stats import qmc
    import numpy as np
    cells=[]
    for r in RANGES:
        for family in FAMILIES:
            for camera in CAMERAS:
                cells.append({'id':f'nominal_r{r}_{family}_{camera}','stage':'nominal_full_factorial','range_initial_nm':r,'family':family,'camera':camera,'nuisance':NOMINAL.copy(),'starts':args.starts,'iterations':args.iterations})
    # Matched nuisance settings are crossed with EVERY target/range/camera.
    # A setting is conditional, not a probability draw or known atmosphere.
    sampler=qmc.LatinHypercube(d=len(NUISANCE_BOUNDS),seed=20261107)
    values=qmc.scale(sampler.random(args.nuisance_settings),[b[0]for b in NUISANCE_BOUNDS.values()],[b[1]for b in NUISANCE_BOUNDS.values()]) if args.nuisance_settings else np.empty((0,len(NUISANCE_BOUNDS)))
    for idx in range(args.nuisance_settings):
        nuis=dict(zip(NUISANCE_BOUNDS,values[idx].tolist()))
        for r in RANGES:
            for family in FAMILIES:
                for camera in CAMERAS:
                    cells.append({'id':f'matchedlhs{idx:02d}_r{r}_{family}_{camera}','stage':'nuisance_latin_hypercube','range_initial_nm':r,'family':family,'camera':camera,'nuisance':nuis.copy(),'starts':args.starts,'iterations':args.iterations})
    zero=NOMINAL.copy()
    for key in ['platform_wind_knots','cloud_wind_knots','target_wind_knots']:zero[key]=0.
    for r in RANGES:
        for family in FAMILIES:
            for camera in CAMERAS:
                cells.append({'id':f'zerowind_r{r}_{family}_{camera}','stage':'zero_wind_matched','range_initial_nm':r,'family':family,'camera':camera,'nuisance':zero.copy(),'starts':args.starts,'iterations':args.iterations})
    source=ROOT/'data'
    inputs=['cloud_matches.json','target_measurements.json','sitrec_far_snapshot.json','hud_pixels.json','joint_validation/bank_calibration.json','control_validation/airdata_hud_verified.json']
    protocol={'created':'2026-11-07','question':'Which restricted target-path families fit cloud motion, displayed pointing and the registered shape across a wider conditional configuration range?',
      'selection':'Per cell: lowest motion-training objective among candidates with all accepted p/q cloud endpoints valid, nonnegative target altitude and unobstructed Earth line of sight. If none valid, preserve lowest cost diagnostic as inadmissible.',
      'statistics':'DESCRIPTIVE ONLY: errors and conditional profiles; no range probabilities, p-values, confidence intervals, calibrated noise model or independent trials assumed.',
      'historical_exclusion':{'blocks':[[400,500],[850,930]],'guard_frames':15,'training_patch_matches':6062,'excluded_patch_matches':1586,'guard_patch_matches':472,'blind':False,'warning':'These blocks have been inspected repeatedly in earlier work; excluded-from-this-fit is not fresh blind validation.'},
      'shape':'Full multi-lag rigid pose graph of model projections at accepted source patch locations, then chord alignment with one translation/rotation, NO scale. Derived from same clouds; not independent evidence. Not part of motion-fit objective in this survey.',
      'ray_policy':'All accepted p and q endpoints must have positive tangent clearance for a scene to be admissible. Strong 50m margin penalty helps fitting; the hard selection gate decides admissibility.',
      'weights':'Historical local1.5px, HUD0.03deg, robust f_scale2 and priors are chosen objective scales, not calibrated standard deviations.',
      'fixed':'Platform geometric altitude7620m, initial heading315true, coordinated-level turn, reviewed bankshape plus fitted offset, source centroid pointing, 6frameHUDrefresh, repeated openingframes. See copied original engine assumptions.',
      'free_bounds':{'depth_m':[300,7300],'bank_offset_deg':[-3,3],'display_latency_frames':[-36,24],'smooth6_extra_roll_deg':[-60,60],'turn_heading_delta_deg':[-40,40],'turn_heading_curve_deg':[-60,60],'stop_deceleration_mps2':[.05,30],'stop_time_s':[15,34],'stop_cubic_coefficient':[0,.025],'climb_amplitude_m':[0,400]},
      'range_reference':'ALL grid ranges are initial slant range. Minimum/closest approach is separately calculated; initial6or8NM is not the same constraint as closest6to8NM.',
      'nuisance_design':'Nominal full factorial followed by seeded LHS exploratory settings. EACH SAME nuisance setting is crossed with ALL ranges/families/cameras. LHS bounds are sensitivity choices, not probability distributions; fit frequencies depend on these choices.',
      'nuisance_bounds':NUISANCE_BOUNDS,'seed':20261107,'cells':cells,
      'input_hashes':{str(p.relative_to(ROOT)):digest(p)for p in [source/n for n in inputs]},
      'engine_hashes':{str(p.relative_to(ROOT)):digest(p)for p in sorted(ENGINE.glob('*.py'))+[ROOT/'survey_api.py',ROOT/'camera.py',ROOT/'fit_survey.py']}}
    dump(args.protocol,protocol);print('PROTOCOL',len(cells),'cells',flush=True)

def worker(args):
    protocol=json.loads(Path(args.protocol).read_text());cell=next(c for c in protocol['cells']if c['id']==args.cell)
    n=cell['nuisance'];os.environ['GIMBAL_FOV_DEG']=str(n['fov_deg']);os.environ['GIMBAL_REVIEW_DATA']=str(ROOT/'data');os.environ['GIMBAL_REVIEW_RESULTS']=str(W/'engine_outputs');(W/'engine_outputs').mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(ENGINE))
    import numpy as np
    from fit_driver import camera_variant,JointProblem
    from near_problem import NearProblem
    from joint_shape_outer import exact_path
    from joint_validation import wind_vector
    from survey_api import make_problem,full_graph_path
    p=make_problem(cell,holdout='all',output_dir=W/'engine_outputs')
    family=cell['family'];camera=cell['camera'];smooth=camera=='smooth6'
    dest=W/'cells'/cell['id'];dest.mkdir(parents=True,exist_ok=True)
    dump(dest/'Inputs.json',{'cell':cell,'parameter_names':p.names,'bounds':np.column_stack([p.lo,p.hi]).tolist(),'active_count':len(p.active),'protocol_sha256':digest(args.protocol),'driver_sha256':digest(__file__)})
    def target_feasibility(x):
        _,C,T,_,_,_,_=p.scene(x)
        wc=wind_vector(x[14],x[15]);earth=np.array([0.,0.,p.R+7620.])
        ce=C+p.time[:,None]*wc+earth;te=T+p.time[:,None]*wc+earth
        v=te-ce;u=np.clip(-np.sum(ce*v,axis=1)/np.sum(v*v,axis=1),0,1)
        clearance=np.linalg.norm(ce+u[:,None]*v,axis=1)-p.R
        altitude=np.linalg.norm(te,axis=1)-p.R
        return float(altitude.min()),float(clearance.min())
    candidates=[]
    for k in range(cell['starts']):
        x0=p.x0.copy()
        if k:
            x0[0]+=20*(-1 if k%2 else 1);x0[3]=2000 if k%2 else 5500;x0[11]=-15
            if family=='stop_climb':x0[4]=6.;x0[5]=28.;x0[7]=100.
        print('START',cell['id'],k,flush=True);x,fit=p.fit(cell['iterations'],initial=x0)
        pred,be,clear,a,displayed=p.diagnostics(x);minalt,minlos=target_feasibility(x)
        feasible=bool(np.isfinite(pred).all()and np.all(clear>0)and minalt>=0 and minlos>=0)
        record={'initial_parameters':x0.tolist(),'parameters':x.tolist(),'fit':fit,'feasible_all_accepted_endpoints':bool(np.all(clear>0)),'admissible':feasible,'target_minimum_altitude_m':minalt,'target_minimum_los_earth_clearance_m':minlos,'minimum_clearance_m':float(clear.min()),'invalid_endpoint_count':int((clear<=0).sum())}
        dump(dest/f'start_{k}.json',record);candidates.append((not feasible,fit['cost'],x,fit,record))
        print('FINISH',cell['id'],k,fit['cost'],fit['nfev'],feasible,flush=True)
    bad,_,x,fit,record=min(candidates,key=lambda v:(v[0],v[1]))
    d=p.save('survey20261107_'+cell['id'],x,fit)
    pred,be,clear,a,disp=p.diagnostics(x)
    full,katana=full_graph_path(p,pred);src=json.loads((ROOT/'data/source_katana.json').read_text());s=np.asarray(src['aligned_center_px']);err=full-s
    katana.update(path_rms_vs_source_px=float(np.sqrt(np.mean(np.sum(err**2,axis=1)))),cross_track_rms_vs_source_px=float(np.sqrt(np.mean(err[:,1]**2))),invalid_endpoint_count=int((clear<=0).sum()),interpretation='Derived motion consistency on same cloud observations; not an independent test. Invalid scene diagnostic is clipped and inadmissible.')
    a,C,T,h,bb,mm,theta=p.scene(x);ranges=np.linalg.norm(T-C,axis=1)/1852
    contacts=[p.names[k]for k in p.active if min(x[k]-p.lo[k],p.hi[k]-x[k])<.001*(p.hi[k]-p.lo[k])]
    all_hud=(np.abs(be)<.01);testhud=np.isin(p.frames,np.r_[np.arange(400,501),np.arange(850,931)])
    row={'cell':cell['id'],'stage':cell['stage'],'range_initial_nm':p.range_nm,'minimum_range_nm':float(ranges.min()),'family':family,'camera':camera,
         'active_parameters':len(p.active),'admissible':not bad,'train_local_rms_px':d['training']['rms_px'],'historical_excluded_rms_px':d['heldout']['rms_px'],
         'all_local_rms_px':float(np.sqrt(np.mean(np.sum((pred-p.q)**2,axis=1)))),'geometry_bow_px':katana['signed_max_sag_px'],'geometry_path_rms_px':katana['path_rms_vs_source_px'],
         'hud_train_bin_fraction':float(np.mean(all_hud[p.hud_train])),'hud_historical_excluded_bin_fraction':float(np.mean(all_hud[testhud])),
         'hud_train_rms_violation_deg':float(np.sqrt(np.mean(be[p.hud_train]**2))),'minimum_clearance_m':float(clear.min()),'invalid_endpoint_count':int((clear<=0).sum()),
         'depth_m':float(x[3]),'objective':fit['cost'],'solver_success':fit['success'],'optimality':fit['optimality'],'nfev':fit['nfev'],'starts':cell['starts'],
         'bound_contacts':';'.join(contacts),'fov_deg':n['fov_deg'],'maximum_abs_extra_roll_deg':float(np.max(abs(x[p.physical_n:])))if smooth else 0,
         'near_climb_m':d.get('target_climb_m'),'near_stop_s':d.get('target_ground_stop_time_s'),'near_max_acceleration_g':d.get('target_max_acceleration_g'),
         'target_minimum_altitude_m':record['target_minimum_altitude_m'],'target_minimum_los_earth_clearance_m':record['target_minimum_los_earth_clearance_m']}
    d.update(descriptive_survey_metadata={'cell':cell,'protocol_sha256':digest(args.protocol),'admissible':not bad,'bound_contacts':contacts,'historical_blocks_not_blind':True},
             heldout_is_independent=False,validation_note='Historical blocks excluded from this motion fit, but repeatedly inspected previously; not a fresh blind test.',
             roll_correction_knots_deg=x[p.physical_n:].tolist()if smooth else [],roll_correction_times_s=np.asarray(p.correction_times).tolist(),exact_model_katana=katana)
    if not bad and d.get('valid_cloud_surface') is False:raise AssertionError('Feasibility inconsistency')
    dump(dest/'Scene.json',d);dump(dest/'Katana.json',katana);dump(dest/'Result.json',row)
    np.savez_compressed(dest/'Residuals.npz',p=p.p,q=p.q,pred=pred,frames0=p.frames[p.i],frames1=p.frames[p.j],train=p.train,historical_excluded=p.test,hud_frames=p.frames,hud_bin_error=be,hud_train=p.hud_train,clearance=clear)
    print('RESULT',json.dumps(row),flush=True)

def summarize():
    rows=[json.loads(p.read_text())for p in sorted((W/'cells').glob('*/Result.json'))]
    failures=[str(p.parent.name)for p in (W/'cells').glob('*/FAILED.json')]
    dump(W/'Results.json',{'interpretation':'Descriptive conditional grid, not confidence intervals or range/identity probabilities. Historical excluded frames are not blind. Inadmissible candidates remain as diagnostic records.','results':rows,'failed_cells':failures})
    if rows:
        with(W/'Results.csv').open('w',newline='')as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)));w.writeheader();w.writerows(rows)
    print('SUMMARY',len(rows),'completed',len(failures),'failed',flush=True)

def run(args):
    protocol=json.loads(Path(args.protocol).read_text());cells=[c for c in protocol['cells']if args.stage=='all'or c['stage']==args.stage]
    if args.ranges:cells=[c for c in cells if c['range_initial_nm'] in args.ranges]
    cells=[c for c in cells if not(W/'cells'/c['id']/'Result.json').exists()]
    if args.limit:cells=cells[:args.limit]
    def launch(c):
        d=W/'cells'/c['id'];d.mkdir(parents=True,exist_ok=True)
        with(d/'Run.log').open('w')as log:
            env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
            code=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--protocol',str(args.protocol),'--cell',c['id']],stdout=log,stderr=subprocess.STDOUT,env=env).returncode
        if code:dump(d/'FAILED.json',{'exit_code':code,'log':'Run.log'})
        return c['id'],code
    with ThreadPoolExecutor(max_workers=args.workers)as pool:
        for future in as_completed([pool.submit(launch,c)for c in cells]):
            print('CELL_DONE',*future.result(),flush=True);summarize()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--make-protocol',action='store_true');p.add_argument('--run',action='store_true');p.add_argument('--summarize',action='store_true');p.add_argument('--cell')
    p.add_argument('--protocol',default=str(W/'Protocol.json'));p.add_argument('--nuisance-settings',type=int,default=3)
    p.add_argument('--ranges',nargs='+',type=float)
    p.add_argument('--stage',choices=['nominal_full_factorial','nuisance_latin_hypercube','zero_wind_matched','all'],default='nominal_full_factorial');p.add_argument('--workers',type=int,default=2);p.add_argument('--limit',type=int)
    p.add_argument('--starts',type=int,default=2);p.add_argument('--iterations',type=int,default=60);a=p.parse_args()
    if a.make_protocol:make_protocol(a)
    if a.cell:worker(a)
    if a.run:run(a)
    if a.summarize:summarize()
