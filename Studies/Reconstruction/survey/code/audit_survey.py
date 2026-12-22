"""Portable independent scene audit + descriptive paired block resampling.

Reads only exported survey cells and writes the chosen output directory.
Requires Python3 and NumPy; no application checkout, network or fitting modules.
"""
import hashlib,json,sys,csv
from pathlib import Path
import numpy as np
import argparse
parser=argparse.ArgumentParser(description='Independent geometry audit and descriptive statistics for an exported Gimbal survey; requires NumPy only.')
parser.add_argument('--survey',type=Path,required=True,help='Survey directory containing cells/, or survey folder containing results/survey/cells/.')
parser.add_argument('--out',type=Path,help='Output directory; defaults to SURVEY/audit.')
args=parser.parse_args()
W=args.survey.resolve()
if not (W/'cells').is_dir() and (W/'results/survey/cells').is_dir():W=W/'results/survey'
if not (W/'cells').is_dir():parser.error('Survey directory must contain cells/ with Scene.json, Result.json, start files and Residuals.npz.')
OUT=(args.out or W/'audit').resolve();OUT.mkdir(parents=True,exist_ok=True)

def basis(a):
 y,e,r=a.T
 f=np.array([np.sin(y)*np.cos(e),np.cos(y)*np.cos(e),np.sin(e)]).T
 right=np.array([np.cos(y),-np.sin(y),np.zeros(len(y))]).T
 down=np.cross(f,right)
 return np.stack([right*np.cos(r[:,None])+down*np.sin(r[:,None]),down*np.cos(r[:,None])-right*np.sin(r[:,None]),f],axis=2)

def project(P,B,C,F):
 v=np.einsum('nji,nj->ni',B,P-C)
 return v[:,:2]/v[:,2:]*F+[317.5,241.5]

def intersect(p,B,C,F,R,depth):
 ray=np.einsum('nij,nj->ni',B,np.c_[(p-[317.5,241.5])/F,np.ones(len(p))])
 center=C+[0,0,R+7620]
 aa=(ray*ray).sum(1); bb=(center*ray).sum(1);cc=(center*center).sum(1)-(R+7620-depth)**2
 disc=bb*bb-aa*cc
 lam=(-bb-np.sqrt(np.maximum(0,disc)))/aa
 P=C+lam[:,None]*ray
 nearest=np.sqrt(np.maximum(0,(center*center).sum(1)-bb*bb/aa))
 clear=np.where(bb<0,R+7620-depth-nearest,-1e6)
 return P,clear

def rms(v):return float(np.sqrt(np.mean(np.sum(v*v,axis=1))))

REFERENCE='nominal_r32_turn_smooth6';SEED=20261107;REPS=2000

def reconstructed_ground_tracks(d,x):
 t=np.array(d['exposure_times_s']);dt=np.diff(t);selected=np.array(d['fit_parameters']);bank=np.array(d['bank_deg_all'])-selected[10]+x[10];v=np.array(d['platform_tas_knots_all'])*(1852/3600)
 rate=9.78*np.tan(np.deg2rad(bank))/v;h=np.r_[0,np.cumsum((rate[:-1]+rate[1:])*dt/2)];wp=np.array(d['winds']['localWind']['declared_vector_mps']);velocity=v[:,None]*np.c_[np.sin(h),np.cos(h),np.zeros(len(h))]+wp
 C=np.vstack([np.zeros(3),np.cumsum((velocity[:-1]+velocity[1:])*dt[:,None]/2,axis=0)]);radius=d['earth_radius_m']+7620.;xy2=np.sum(C[:,:2]**2,axis=1);C[:,2]=-xy2/(radius+np.sqrt(radius**2-xy2))
 th,el,yaw=np.deg2rad(x[:3]);r=d['target_initial_range_nm']*1852;p0=r*np.array([np.sin(yaw)*np.cos(el),np.cos(yaw)*np.cos(el),np.sin(el)])
 if d['descriptive_survey_metadata']['cell']['family']=='stop_climb':
  dd=t-x[5];distance=-.5*x[4]*(dd*dd-x[5]**2)-.25*x[6]*(dd**4-x[5]**4);T=p0+distance[:,None]*np.array([np.sin(th),np.cos(th),0.]);climb=x[7]*(1/(1+np.exp(-(t-x[16])/3))-1/(1+np.exp(x[16]/3)));rad=np.linalg.norm(p0+[0,0,radius])+climb
 else:
  ss=t/t[-1];theta=th+np.deg2rad(x[4]*ss+x[5]*ss*(1-ss)+x[6]*ss*(1-ss)*(2*ss-1)+x[7]*ss*(1-ss)*(2*ss-1)**2);wa=np.deg2rad(x[12]+180-315);wt=x[13]*(1852/3600)*np.array([np.sin(wa),np.cos(wa),0.]);speed=d['descriptive_survey_metadata']['cell']['nuisance']['target_speed_knots']*(1852/3600);velocity=speed*np.c_[np.sin(theta),np.cos(theta),np.zeros(len(theta))]+wt;T=p0+np.vstack([np.zeros(3),np.cumsum((velocity[:-1]+velocity[1:])*dt[:,None]/2,axis=0)]);rad=np.linalg.norm(p0+[0,0,radius])+x[16]*.3048/60*t
 T[:,2]=np.sqrt(rad**2-T[:,0]**2-T[:,1]**2)-radius
 return C,T

def track_feasibility(d,C,T):
 R=d['earth_radius_m'];origin=np.array([0.,0.,R+7620]);a=C+origin;b=T+origin;v=b-a;u=np.clip(-np.sum(a*v,axis=1)/np.sum(v*v,axis=1),0,1);clear=np.linalg.norm(a+u[:,None]*v,axis=1)-R;alt=np.linalg.norm(b,axis=1)-R
 return {'target_altitude_min_max_m':[float(alt.min()),float(alt.max())],'target_below_surface_frame_count':int(np.sum(alt<0)),'line_of_sight_min_surface_clearance_m':float(clear.min()),'occulted_frame_count':int(np.sum(clear<0)),'target_above_surface':bool(np.all(alt>=0)),'target_unocculted_all_frames':bool(np.all(clear>=0)),'sampled_frames':len(C),'earth_model':'Same spherical Earth, no refraction; independently reconstructed ground tracks at all1031times.'}

def track_kinematics(d,C,T):
 t=np.array(d['exposure_times_s']);keep=np.r_[True,np.diff(t)>0];tt=t[keep];gv=np.gradient(T[keep],tt,axis=0);wt=np.array(d['winds']['targetWind']['declared_vector_mps']);av=gv-wt;acc=np.gradient(gv,tt,axis=0);R=d['earth_radius_m'];alt=np.linalg.norm(T+[0,0,R+7620],axis=1)-R;vertical=np.gradient(alt[keep],tt);ranges=np.linalg.norm(T-C,axis=1)/1852;axis=np.array([np.sin(np.deg2rad(d['fit_parameters'][0])),np.cos(np.deg2rad(d['fit_parameters'][0]))]);signed=gv[:,:2]@axis;speed=lambda v:np.linalg.norm(v,axis=1)/(1852/3600)
 return {'target_ground_speed_min_knots':float(speed(gv).min()),'target_ground_speed_max_knots':float(speed(gv).max()),'target_airspeed_min_knots':float(speed(av).min()),'target_airspeed_max_knots':float(speed(av).max()),'target_acceleration_max_g':float(np.linalg.norm(acc,axis=1).max()/9.78),'target_altitude_min_m':float(alt.min()),'target_altitude_max_m':float(alt.max()),'target_altitude_change_m':float(alt[-1]-alt[0]),'target_max_radial_climb_mps':float(vertical.max()),'minimum_slant_range_nm':float(ranges.min()),'maximum_slant_range_nm':float(ranges.max()),'minimum_range_frame':int(np.argmin(ranges)),'signed_ground_axis_start_knots':float(signed[0]/(1852/3600)),'signed_ground_axis_end_knots':float(signed[-1]/(1852/3600)),'notes':'Independent finite differences on unique exposure times. Signed axis values meaningful as ground-stop diagnostic only for stop_climb; total acceleration is kinematic, not aircraft feasibility.'}

def earth_check(d):
 t=np.array(d['exposure_times_s']);frames=np.array(d['frames']);T=np.array(d['target_track_m']);wc=np.array(d['cloud_wind_mps']);radius=d['earth_radius_m'];origin=np.array([0.,0.,radius+7620.])
 G=T+t[:,None]*wc;C=np.array(d['platform_m'])+t[frames,None]*wc
 alt=np.linalg.norm(G+origin,axis=1)-radius
 a=C+origin;b=G[frames]+origin;delta=b-a;lam=np.clip(-np.sum(a*delta,axis=1)/np.sum(delta*delta,axis=1),0,1);nearest=a+lam[:,None]*delta;clear=np.linalg.norm(nearest,axis=1)-radius
 return {'target_altitude_min_max_m':[float(alt.min()),float(alt.max())],'target_below_surface_frame_count':int(np.sum(alt<0)),'line_of_sight_min_surface_clearance_m':float(clear.min()),'occulted_sampled_frame_count':int(np.sum(clear<0)),'sampled_frames':len(frames),'target_above_surface':bool(np.all(alt>=0)),'target_unocculted_all_frames':bool(np.all(clear>=0)),'earth_model':'Same spherical Earth as scene, no refraction. Target altitude all1031times; segment occultation all207saved camera poses. Ground coordinates restored by adding cloudwind*time.'}

def mask_reserved(f,g=0):return ((f>=400-g)&(f<=500+g))|((f>=850-g)&(f<=930+g))
results={};loaded={};failures=[]
for sp in sorted((W/'cells').glob('*/Scene.json')):
 tag=sp.parent.name
 try:
  d=json.loads(sp.read_text());row=json.loads((sp.parent/'Result.json').read_text());n=np.load(sp.parent/'Residuals.npz');A=np.array(d['angles_rad']);B=basis(A);C=np.array(d['platform_m']);frames=np.array(d['frames']);i=np.searchsorted(frames,n['frames0']);j=np.searchsorted(frames,n['frames1']);p=n['p'];q=n['q'];F=428/(2*np.tan(np.deg2rad(d['fov_deg'])/2));R=d['earth_radius_m'];dep=d['depth_m']
  P,cp=intersect(p,B[i],C[i],F,R,dep);_,cq=intersect(q,B[j],C[j],F,R,dep);pred=project(P,B[j],C[j],F);err=pred-q;fullC,fullT=reconstructed_ground_tracks(d,np.array(d['fit_parameters']));earth=track_feasibility(d,fullC,fullT);savedT=np.array(d['target_track_m'])+np.array(d['exposure_times_s'])[:,None]*np.array(d['cloud_wind_mps']);trackdiff=float(np.max(abs(savedT-fullT)))
  tr=~(mask_reserved(n['frames0'],15)|mask_reserved(n['frames1'],15));held=mask_reserved(n['frames0'])|mask_reserved(n['frames1']);valid=np.isfinite(pred).all()and np.all(cp>0)and np.all(cq>0)
  starts=[]
  for st in sorted(sp.parent.glob('start_*.json')):
   z=json.loads(st.read_text());stC,stT=reconstructed_ground_tracks(d,np.array(z['parameters']));stearth=track_feasibility(d,stC,stT);starts.append({'file':st.name,'cost':z['fit']['cost'],'success':z['fit']['success'],'nfev':z['fit']['nfev'],'optimality':z['fit']['optimality'],'recorded_cloud_feasible':z['feasible_all_accepted_endpoints'],'physical_feasible':bool(z['feasible_all_accepted_endpoints']and stearth['target_above_surface']and stearth['target_unocculted_all_frames']),'independent_earth_check':stearth,'record_keys':list(z),'parameters':z['parameters']})
  feasible=[s for s in starts if s['physical_feasible']];best=min(feasible or starts,key=lambda s:s['cost']) if starts else None
  selected=np.array(d['fit_parameters']);chosen=[s['file']for s in starts if np.allclose(s['parameters'],selected,atol=1e-9,rtol=0)]
  a={'cell':tag,'scene_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'current_use':'Historical blocks excluded from objective but repeatedly inspected AND their measured q endpoints enter all-endpoint admissibility selection. These are not fully untouched observations; all metrics descriptive.','independent_train_rms_px':rms(err[tr]),'independent_historical_excluded_rms_px':rms(err[held]),'independent_all_rms_px':rms(err),'saved_prediction_max_difference_px':float(np.max(abs(pred-n['pred']))),'same_split':bool(np.array_equal(tr,n['train'])and np.array_equal(held,n['historical_excluded'])),'train_historical_guard_counts':[int(tr.sum()),int(held.sum()),int((~tr&~held).sum())],'accepted_cloud_rays_valid':bool(valid),'minimum_accepted_cloud_clearance_m':float(min(cp.min(),cq.min())),'earth_check':earth,'kinematics':track_kinematics(d,fullC,fullT),'independent_ground_track_max_difference_m':trackdiff,'combined_physical_admissibility':bool(valid and earth['target_above_surface']and earth['target_unocculted_all_frames']),'original_selection_gate_recorded_target_earth_checks':bool(starts and all('target_minimum_altitude_m'in z['record_keys']and 'target_minimum_los_earth_clearance_m'in z['record_keys']and 'admissible'in z['record_keys']for z in starts)),'target_earth_audit_scope':'All starts independently checked retrospectively; original gate presence explicitly recorded.','selected_start_files':chosen,'minimum_physically_feasible_objective_start':None if best is None else best['file'],'selected_is_minimum_physically_feasible_objective':bool(best and best['file']in chosen),'starts':[{k:v for k,v in s.items()if k not in ['parameters']}for s in starts],'reported':row}
  results[tag]=a
  loaded[tag]={'error2':np.sum((n['pred']-q)**2,axis=1),'train':tr,'historical':held,'f0':n['frames0'],'identity':hashlib.sha256(np.c_[n['frames0'],n['frames1'],p,q].tobytes()).hexdigest(),'fps':d['fps']}
 except Exception as ex:failures.append({'cell':tag,'error':str(ex)})

protocol_inventory=[]
for proto in sorted(W.glob('Protocol*.json')):
 pd=json.loads(proto.read_text());planned=[c['id']for c in pd.get('cells',[])];protocol_inventory.append({'file':proto.name,'sha256':hashlib.sha256(proto.read_bytes()).hexdigest(),'planned_cell_count':len(planned),'completed_cell_count':sum(k in results for k in planned),'all_planned_scenes_present':all(k in results for k in planned)})
primary_path=W/'ProtocolFull.json'
if not primary_path.exists():primary_path=W/'Protocol.json'
primary_ids=set(c['id']for c in json.loads(primary_path.read_text()).get('cells',[]))if primary_path.exists()else set()
complete=bool(primary_ids and primary_ids.issubset(results))
scope=f'Complete {len(primary_ids)}-cell primary protocol grid; historical protocol inventories are provenance, not missing final cells.'if complete else f'Partial primary protocol: {len(primary_ids&set(results))}/{len(primary_ids)} cells; rankings are provisional.'

pareto_axes=['all_local_rms_px','hud_train_rms_violation_deg','geometry_path_rms_px']
feasible=[a for a in results.values()if a['combined_physical_admissibility']]
front=[]
for a in feasible:
 av=np.array([a['reported'][k]for k in pareto_axes]);dominated=[]
 for b in feasible:
  if a is b:continue
  bv=np.array([b['reported'][k]for k in pareto_axes])
  if np.all(bv<=av+1e-10)and np.any(bv<av-1e-10):dominated.append(b['cell'])
 a['exploratory_union_pareto_dominators']=dominated
 if not dominated:front.append(a['cell'])

bootstrap=[]
if REFERENCE in loaded and results[REFERENCE]['combined_physical_admissibility']:
 ref=loaded[REFERENCE]
 for maskname in ['train','historical']:
  mask=ref[maskname];block=np.floor(np.maximum(ref['f0']-2,0)/ref['fps']/2).astype(int);ids=np.unique(block[mask]);counts=np.array([np.sum(mask&(block==k))for k in ids]);rng=np.random.default_rng(SEED+(maskname=='historical'));draw=rng.multinomial(len(ids),np.ones(len(ids))/len(ids),size=REPS)
  for tag,z in loaded.items():
   if z['identity']!=ref['identity']or not np.array_equal(z[maskname],mask):continue
   delta=z['error2']-ref['error2'];sums=np.array([delta[mask&(block==k)].sum()for k in ids]);dist=(draw@sums)/(draw@counts)
   bootstrap.append({'cell':tag,'reference':REFERENCE,'subset':maskname,'block_count':len(ids),'patch_match_count':int(mask.sum()),'observed_mean_squared_endpoint_error_difference_px2':float(delta[mask].mean()),'conditional_resampling_percentiles_2_5_50_97_5_px2':np.percentile(dist,[2.5,50,97.5]).tolist(),'cell_combined_admissible':results[tag]['combined_physical_admissibility']})
# Candidate selection is explicitly postselected; resampling does NOT repeat it.
selected_candidates={};paired_selected=[]
for camera in ['vector','smooth6']:
 for family in ['constant','turn','stop_climb']:
  eligible=[a for a in feasible if a['reported']['stage']=='nominal_full_factorial'and a['reported']['camera']==camera and a['reported']['family']==family]
  if eligible:selected_candidates[camera+'/'+family]=min(eligible,key=lambda a:(a['reported']['train_local_rms_px'],a['cell']))['cell']
for camera in ['vector','smooth6']:
 names=[selected_candidates[camera+'/'+family]for family in ['constant','turn','stop_climb']if camera+'/'+family in selected_candidates]
 for ai in range(len(names)):
  for bi in range(ai+1,len(names)):
   ta,tb=names[ai],names[bi];a,b=loaded[ta],loaded[tb]
   if a['identity']!=b['identity']:raise ValueError('Paired bootstrap source identities differ')
   for maskname in ['train','historical']:
    mask=a[maskname]
    if not np.array_equal(mask,b[maskname]):raise ValueError('Paired bootstrap masks differ')
    block=np.floor(np.maximum(a['f0']-2,0)/a['fps']/2).astype(int);ids=np.unique(block[mask]);counts=np.array([np.sum(mask&(block==k))for k in ids]);rng=np.random.default_rng(SEED+(maskname=='historical'));draw=rng.multinomial(len(ids),np.ones(len(ids))/len(ids),size=REPS);delta=a['error2']-b['error2'];sums=np.array([delta[mask&(block==k)].sum()for k in ids]);dist=(draw@sums)/(draw@counts)
    paired_selected.append({'camera':camera,'candidate_a':ta,'candidate_b':tb,'difference_direction':'A minus B mean squared 2D endpoint error','subset':maskname,'block_count':len(ids),'patch_match_count':int(mask.sum()),'observed_mse_difference_px2':float(delta[mask].mean()),'conditional_percentiles_2_5_50_97_5_px2':np.percentile(dist,[2.5,50,97.5]).tolist()})
threshold_rows=[]
for motion in [2.,3.,5.]:
 for hud in [.90,.95,1.]:
  for shape in [10.,25.,50.]:
   passed=[a for a in feasible if a['reported']['all_local_rms_px']<=motion and a['reported']['hud_train_bin_fraction']>=hud-1e-12 and a['reported']['geometry_path_rms_px']<=shape]
   by={}
   for family in ['constant','turn','stop_climb']:
    for camera in ['vector','bankpitch','smooth6']:
     pool=[a for a in feasible if a['reported']['family']==family and a['reported']['camera']==camera];passpool=[a for a in passed if a in pool];by[family+'/'+camera]={'eligible_count':len(pool),'pass_count':len(passpool),'passing_ranges_nm':sorted(set(a['reported']['range_initial_nm']for a in passpool))}
   profiles={}
   for a in feasible:
    rr=a['reported'];profile=rr['cell'].split('_r')[0];profiles.setdefault(profile,{'eligible_count':0,'pass_count':0,'passing_ranges_nm':[]});profiles[profile]['eligible_count']+=1
    if a in passed:profiles[profile]['pass_count']+=1;profiles[profile]['passing_ranges_nm'].append(rr['range_initial_nm'])
   for v in profiles.values():v['passing_ranges_nm']=sorted(set(v['passing_ranges_nm']))
   threshold_rows.append({'by_nuisance_profile':profiles,'all_local_rms_max_px':motion,'hud_training_bin_fraction_min':hud,'geometry_fullpath_rms_max_px':shape,'eligible_physical_count':len(feasible),'pass_count':len(passed),'passing_cells':[a['cell']for a in passed],'by_family_camera':by})
(OUT/'ThresholdSensitivity.json').write_text(json.dumps({'completed_scene_count':len(results),'scope':scope,'complete_primary_protocol':complete,'meaning':'CHOSEN DESCRIPTIVE BENCHMARKS, NOT calibrated compatibility/exclusion thresholds. Counts depend on searched grid, nuisance settings, candidate selection and convergence. No model probabilities or independent-trial rates.','axes':{'motion':'RMS of 2D endpoint error over all8120accepted patch matches (both fit and repeatedly inspected excluded blocks)','hud':'Fraction of selected HUD training samples inside bins plus existing0.01degree tolerance; not independent telemetry updates','shape':'RMS of full207point chord-aligned source versus model registered centerpath, no scale; derived from sameclouds'},'rows':threshold_rows},indent=2)+'\n')
summary={'protocol_inventory':protocol_inventory,'scope':scope,'complete_primary_protocol':complete,'primary_protocol_file':primary_path.name,'completed_scene_count':len(results),'audit_failures':failures,'combined_admissible_count':sum(a['combined_physical_admissibility']for a in results.values()),'cloud_valid_but_earth_invalid':[a['cell']for a in results.values()if a['accepted_cloud_rays_valid']and not a['combined_physical_admissibility']],'all_cloudvalid_projection_max_difference_px':max([a['saved_prediction_max_difference_px']for a in results.values()if a['accepted_cloud_rays_valid']],default=None),'same_split_all':all(a['same_split']for a in results.values()),'selected_nominal_candidates':selected_candidates,'pareto':{'axes':pareto_axes,'exploratory_union_front':front,'interpretation':'Descriptive union of searched assumptions, not a matched-nuisance comparison or model probability. Excluded-block scores are reused diagnostics; dependence, complexity and convergence differ.'},'cells':results}
matched_fronts={}
for profile in sorted(set(a['cell'].split('_r')[0]for a in feasible)):
 pool=[a for a in feasible if a['cell'].split('_r')[0]==profile];ff=[]
 for a in pool:
  av=np.array([a['reported'][k]for k in pareto_axes]);dom=any(np.all(np.array([b['reported'][k]for k in pareto_axes])<=av+1e-10)and np.any(np.array([b['reported'][k]for k in pareto_axes])<av-1e-10)for b in pool if b is not a)
  if not dom:ff.append(a['cell'])
 matched_fronts[profile]=ff
(OUT/'Pareto.json').write_text(json.dumps({'scope':scope,'complete_primary_protocol':complete,'axes':pareto_axes,'definition':'An alternative dominates if no worse on all three axes and strictly better on at least one (numerical tolerance1e-10).','union_front_records':[results[k]['reported']for k in front],'matched_nuisance_fronts':matched_fronts,'limitations':'Descriptive searched-grid comparisons, not probabilities or adequate-fit declarations. Camera/target complexity and convergence differ; cloud and shape observations are dependent.'},indent=2)+'\n')
geometry_rows=[]
for tag,a in results.items():
 e=a['earth_check'];geometry_rows.append({'cell':tag,'independent_geometric_admissibility':a['combined_physical_admissibility'],'accepted_cloud_rays_valid':a['accepted_cloud_rays_valid'],'minimum_accepted_cloud_clearance_m':a['minimum_accepted_cloud_clearance_m'],'target_minimum_altitude_m':e['target_altitude_min_max_m'][0],'target_minimum_los_earth_clearance_m':e['line_of_sight_min_surface_clearance_m'],'original_selection_gate_recorded_target_earth_checks':a['original_selection_gate_recorded_target_earth_checks'],'retrospective_all_starts_target_earth_audit':True,'independent_ground_track_max_difference_m':a['independent_ground_track_max_difference_m']})
kinematic_rows=[]
for tag,a in results.items():kinematic_rows.append({'cell':tag,'family':a['reported']['family'],'camera':a['reported']['camera'],'nuisance_profile':tag.split('_r')[0],'geometric_admissibility':a['combined_physical_admissibility'],**a['kinematics']})
if kinematic_rows:
 with(OUT/'IndependentKinematics.csv').open('w',newline='')as stream:
  writer=csv.DictWriter(stream,fieldnames=list(kinematic_rows[0]));writer.writeheader();writer.writerows(kinematic_rows)
if geometry_rows:
 with(OUT/'IndependentGeometry.csv').open('w',newline='')as stream:
  writer=csv.DictWriter(stream,fieldnames=list(geometry_rows[0]));writer.writeheader();writer.writerows(geometry_rows)
(OUT/'SurveyAudit.json').write_text(json.dumps(summary,indent=2)+'\n')
(OUT/'ConditionalBlockResampling.json').write_text(json.dumps({'completed_scene_count':len(results),'scope':scope,'complete_primary_protocol':complete,'reference':REFERENCE,'reference_choice':'Declared fixed nominal32NM turning smooth6 comparator, not selected by best score.','seed':SEED,'replicates':REPS,'method':'Paired nonoverlapping2second blocks assigned by source-frame exposuretime; resample observed blocks with replacement and retain all overlapping matches within each chosen block; weighted by patch counts. Fits held fixed; no refitting or selection repeated.','interpretation':'DESCRIPTIVE conditional resampling distribution of MSE differences only. Percentiles are NOT confidence limits, hypothesis tests, pvalues, range probabilities or calibrated compatibility thresholds. Adjacent blocks can share lagged endpoints; dependence may extend beyond2seconds. Historical subset has especially few blocks.','rows':bootstrap,'selected_candidate_policy':'For each nominal vector/smooth6 camera and targetfamily, choose physically eligible minimum TRAINING localRMS over available ranges; postselected and not refitted/resampled. Nominal settings only, avoiding nuisance-pool confounding. This is not the best jointfit or globally converged family optimum.','selected_candidates':selected_candidates,'paired_selected_candidate_rows':paired_selected},indent=2)+'\n')
print('audited',len(results),'admissible',summary['combined_admissible_count'],'earth_invalid',summary['cloud_valid_but_earth_invalid'],'failures',failures,'bootstraprows',len(bootstrap),'selectedpairedrows',len(paired_selected),flush=True)
