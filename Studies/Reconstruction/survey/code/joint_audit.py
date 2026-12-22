"""Portable independent audit of saved all-data joint refinements.
No fitting or network. Requires NumPy, SciPy and the supplied pure panorama module.
"""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
ap=argparse.ArgumentParser();ap.add_argument('--joint',type=Path,required=True);ap.add_argument('--survey',type=Path,required=True);ap.add_argument('--code',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
sys.path.insert(0,str(args.code/'engine'))
from panorama import fit_poses,curve
args.out.mkdir(parents=True,exist_ok=True)
source=np.array(json.loads((args.code/'data/source_katana.json').read_text())['aligned_center_px'])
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

def reconstructed_ground_tracks(d,x):
 t=np.array(d['exposure_times_s']);dt=np.diff(t);selected=np.array(d['fit_parameters']);bank=np.array(d['bank_deg_all'])-selected[10]+x[10];v=np.array(d['platform_tas_knots_all'])*(1852/3600)
 rate=9.78*np.tan(np.deg2rad(bank))/v;h=np.r_[0,np.cumsum((rate[:-1]+rate[1:])*dt/2)];wp=np.array(d['winds']['localWind']['declared_vector_mps']);velocity=v[:,None]*np.c_[np.sin(h),np.cos(h),np.zeros(len(h))]+wp
 C=np.vstack([np.zeros(3),np.cumsum((velocity[:-1]+velocity[1:])*dt[:,None]/2,axis=0)]);radius=d['earth_radius_m']+7620.;xy2=np.sum(C[:,:2]**2,axis=1);C[:,2]=-xy2/(radius+np.sqrt(radius**2-xy2))
 th,el,yaw=np.deg2rad(x[:3]);r=d['target_initial_range_nm']*1852;p0=r*np.array([np.sin(yaw)*np.cos(el),np.cos(yaw)*np.cos(el),np.sin(el)])
 if d['refinement_selection']['cell']['family']=='stop_climb':
  dd=t-x[5];distance=-.5*x[4]*(dd*dd-x[5]**2)-.25*x[6]*(dd**4-x[5]**4);T=p0+distance[:,None]*np.array([np.sin(th),np.cos(th),0.]);climb=x[7]*(1/(1+np.exp(-(t-x[16])/3))-1/(1+np.exp(x[16]/3)));rad=np.linalg.norm(p0+[0,0,radius])+climb
 else:
  ss=t/t[-1];theta=th+np.deg2rad(x[4]*ss+x[5]*ss*(1-ss)+x[6]*ss*(1-ss)*(2*ss-1)+x[7]*ss*(1-ss)*(2*ss-1)**2);wa=np.deg2rad(x[12]+180-315);wt=x[13]*(1852/3600)*np.array([np.sin(wa),np.cos(wa),0.]);speed=d['refinement_selection']['cell']['nuisance']['target_speed_knots']*(1852/3600);velocity=speed*np.c_[np.sin(theta),np.cos(theta),np.zeros(len(theta))]+wt;T=p0+np.vstack([np.zeros(3),np.cumsum((velocity[:-1]+velocity[1:])*dt[:,None]/2,axis=0)]);rad=np.linalg.norm(p0+[0,0,radius])+x[16]*.3048/60*t
 T[:,2]=np.sqrt(rad**2-T[:,0]**2-T[:,1]**2)-radius
 return C,T

def track_feasibility(d,C,T):
 R=d['earth_radius_m'];origin=np.array([0.,0.,R+7620]);a=C+origin;b=T+origin;v=b-a;u=np.clip(-np.sum(a*v,axis=1)/np.sum(v*v,axis=1),0,1);clear=np.linalg.norm(a+u[:,None]*v,axis=1)-R;alt=np.linalg.norm(b,axis=1)-R
 return {'target_altitude_min_max_m':[float(alt.min()),float(alt.max())],'target_below_surface_frame_count':int(np.sum(alt<0)),'line_of_sight_min_surface_clearance_m':float(clear.min()),'occulted_frame_count':int(np.sum(clear<0)),'target_above_surface':bool(np.all(alt>=0)),'target_unocculted_all_frames':bool(np.all(clear>=0)),'sampled_frames':len(C),'earth_model':'Same spherical Earth, no refraction; independently reconstructed ground tracks at all1031times.'}


def independently_score_objective(d,npz,pred,cp,cq,path,source,angles,frames):
 x=np.array(d['fit_parameters']);options=d['options'];rawdoc=json.loads((args.code/'data/hud_pixels.json').read_text());raw=np.array([r['az_deg']for r in rawdoc['rows']]);raw[[662,663,664]]=-19.;transitions=np.flatnonzero(np.diff(raw)!=0)+1;fitmask=np.min(abs(frames[:,None]-transitions[None,:]),axis=1)>2
 refresh=d['hud_refresh'];phase=refresh['phase_frame'];period=refresh['period_frames'];sample=np.maximum(0,phase+period*np.floor((frames-phase+.5)/period))if refresh['enabled']else frames.astype(float);az=np.rad2deg(angles[:,0]-np.array(d['heading_rad']));displayed=np.interp(np.maximum(sample-x[11],0),frames,az);observed=raw[frames];rounding=options['rounding'];shift={'nearest':0,'truncate':.5,'ceil':-.5}[rounding];center=observed+np.sign(observed)*shift;lower=center-.5;upper=center+.5
 if rounding=='truncate':lower[observed==0]=-1;upper[observed==0]=1
 if rounding=='ceil':lower[observed==0]=-.01;upper[observed==0]=.01
 be=np.minimum(displayed-lower,0)+np.maximum(displayed-upper,0);el=np.rad2deg(angles[:,1]);elerr=np.minimum(el+2.49,0)+np.maximum(el+1.51,0);clear=np.c_[cp,cq];margin=np.minimum(clear-50,0);isa=d['airdata']['ISA_static_temperature_K'];common=[x[10]/max(options['bank_sigma'],1e-9),x[9]/5,(x[8]-3.6)/2,(x[17]-isa)/12]
 if d['refinement_selection']['cell']['family']=='stop_climb':priors=np.r_[common,x[4]/10,x[6]/.012,x[7]/220]
 else:priors=np.r_[common,x[4:8]/60,x[16]/3000]
 extra=x[19:]
 if len(extra):priors=np.r_[priors,extra/8,np.diff(extra,n=2)/3]
 local=(pred-npz['q'])/1.5;localcost=float(np.sum(4*(np.sqrt(1+(local/2)**2)-1)));hudcost=float(.5*np.sum((be[fitmask]/options['hud_sigma'])**2));elcost=float(.5*np.sum((elerr/options['hud_sigma'])**2));priorcost=float(.5*np.sum(priors**2));weak=float(.5*np.sum((margin/2)**2));strong=float(.5*np.sum((margin/.2)**2));shape=float(.5*np.sum(((path-source)/3)**2));objective=localcost+hudcost+elcost+priorcost+weak+strong+shape
 return {'exact_joint_objective':objective,'difference_from_saved_exact_objective':float(objective-d['exact_model_katana']['exact_joint_objective']),'local_robust_cost':localcost,'hud_cost':hudcost,'elevation_cost':elcost,'parameter_prior_cost':priorcost,'weak_clearance_cost':weak,'strong_clearance_cost':strong,'shape_cost':shape,'hud_error_max_difference_deg':float(np.max(abs(be-npz['hud_bin_error']))),'hud_fit_mask_matches':bool(np.array_equal(fitmask,npz['hud_train'])),'hud_fit_samples':int(fitmask.sum()),'hud_all_samples':len(frames),'hud_all_bin_fraction':float(np.mean(abs(be)<.01)),'hud_all_rms_violation_deg':float(np.sqrt(np.mean(be**2))),'hud_fit_bin_fraction':float(np.mean(abs(be[fitmask])<.01)),'hud_fit_rms_violation_deg':float(np.sqrt(np.mean(be[fitmask]**2))),'interpretation':'Independent reconstruction of chosen componentwise robust cost and quadratic penalties, not a calibrated likelihood.'}

rows={};failures=[]
surveyrows=[json.loads(p.read_text())for p in (args.survey/'cells').glob('*/Result.json')]
for sp in sorted((args.joint/'cells').glob('*/Scene.json')):
 try:
  d=json.loads(sp.read_text());tag=sp.parent.name;npz=np.load(sp.parent/'Residuals.npz');frames=np.array(d['frames']);i=np.searchsorted(frames,npz['frames0']);j=np.searchsorted(frames,npz['frames1']);A=np.array(d['angles_rad']);B=basis(A);C=np.array(d['platform_m']);F=428/(2*np.tan(np.deg2rad(d['fov_deg'])/2));p=npz['p'];q=npz['q'];P,cp=intersect(p,B[i],C[i],F,d['earth_radius_m'],d['depth_m']);_,cq=intersect(q,B[j],C[j],F,d['earth_radius_m'],d['depth_m']);pred=project(P,B[j],C[j],F)
  edges=[]
  for ii,jj in np.unique(np.c_[i,j],axis=0):
   mask=(i==ii)&(j==jj);pa=p[mask];qa=pred[mask];pc=pa-pa.mean(0);qc=qa-qa.mean(0);a=np.arctan2(np.sum(pc[:,0]*qc[:,1]-pc[:,1]*qc[:,0]),np.sum(pc*qc));c,s=np.cos(a),np.sin(a);R=np.array([[c,-s],[s,c]]);tr=qa.mean(0)-R @ pa.mean(0);edges.append({'f0':int(frames[ii]),'f1':int(frames[jj]),'matches':np.c_[pa,qa].tolist(),'transform':[float(a),*tr.tolist()]})
  z,stats,_=fit_poses(edges,max_iterations=60);shape=curve(z);path=np.array(shape['aligned_center_px']);delta=path-source;fullC,fullT=reconstructed_ground_tracks(d,np.array(d['fit_parameters']));earth=track_feasibility(d,fullC,fullT);times=np.array(d['exposure_times_s']);savedT=np.array(d['target_track_m'])+times[:,None]*np.array(d['cloud_wind_mps']);savedC=C+times[frames,None]*np.array(d['cloud_wind_mps'])
  protocol=json.loads((sp.parent/'Protocol.json').read_text());passes=protocol['records'];feasible=[r for r in passes if r['admissible']];best=min(feasible,key=lambda r:r['exact_joint_objective']);selectedpass=d['selected_pass'];record=d['refinement_selection'];cell=record['cell'];eligible=[r for r in surveyrows if r['family']==cell['family']and r['range_initial_nm']==cell['range_initial_nm']and r['admissible']];seed=min(eligible,key=lambda r:(r['objective'],r['cell']))
  result={'cell':tag,'scene_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'all_cloud_training_mask':bool(np.all(npz['train'])),'all_local_rms_px':rms(pred-q),'saved_prediction_max_difference_px':float(np.max(abs(pred-npz['pred']))),'minimum_accepted_cloud_clearance_m':float(min(cp.min(),cq.min())),'accepted_cloud_rays_valid':bool(np.all(cp>0)and np.all(cq>0)),'earth_check':earth,'independent_objective_and_hud':independently_score_objective(d,npz,pred,cp,cq,path,source,A,frames),'independent_target_track_max_difference_m':float(np.max(abs(fullT-savedT))),'independent_platform_track_max_difference_m':float(np.max(abs(fullC[frames]-savedC))),'geometry_bow_px':shape['signed_max_sag_px'],'geometry_path_rms_px':rms(delta),'cross_track_rms_px':float(np.sqrt(np.mean(delta[:,1]**2))),'saved_shape_path_rms_difference_px':float(rms(delta)-d['exact_model_katana']['geometry_path_rms_px']),'recorded_passes':[r['pass']for r in passes],'seed_candidate_recorded':any(r['pass']==0 for r in passes),'three_pass_budget_respected':bool(sorted(r['pass']for r in passes)==[0,1,2,3]and all(r['fit']['nfev']<=100 for r in passes if r['pass']>0)),'original_seed_parameters_match_selection':bool(np.allclose(next(r for r in passes if r['pass']==0)['parameters'],record['seed_parameters'],atol=1e-9,rtol=0)),'selected_pass_parameters_match_scene':bool(np.allclose(next(r for r in passes if r['pass']==selectedpass)['parameters'],d['fit_parameters'],atol=1e-9,rtol=0)),'selected_pass_is_minimum_feasible_exact_objective':bool(best['pass']==selectedpass),'selected_seed_matches_declared_training_objective_rule':bool(seed['cell']==record['source_cell']),'source_cell':record['source_cell'],'selected_pass':selectedpass,'selected_solver_success':d['fit']['success'],'interpretation':'All-data fit: no withheld validation. Exact registered path reuses cloud observations; joint objective is chosen, not a calibrated likelihood.'}
  rows[tag]=result
 except Exception as error:failures.append({'cell':sp.parent.name,'error':str(error)})
protocol_path=args.survey/'ProtocolFull.json'
if not protocol_path.exists():protocol_path=args.survey/'Protocol.json'
protocol_ids=set(c['id']for c in json.loads(protocol_path.read_text()).get('cells',[])) if protocol_path.exists()else set()
result={'survey_protocol_file':protocol_path.name,'survey_ids_match_protocol':bool(protocol_ids and protocol_ids==set(r['cell']for r in surveyrows)),'completed_joint_cells':len(rows),'expected_selected_cells':18,'failures':failures,'rows':rows}
(args.out/'JointAudit.json').write_text(json.dumps(result,indent=2)+'\n')
print('jointaudited',len(rows),'failures',failures)
