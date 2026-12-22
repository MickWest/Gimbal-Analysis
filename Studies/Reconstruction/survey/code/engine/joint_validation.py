"""Conditional flight/camera hypotheses with explicit observation holdouts.

Target-axis angles and appearance are never fit inputs. Held intervals can hide
all source channels, including bank and tracker centroid. Source frame labels,
initial repeated images, HUD refresh cadence and display assumptions are saved.
"""
import argparse, json, time as clock
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
from data_paths import DATA as OUT, RESULTS
from geometry import FPS, PLATFORM_ALTITUDE, CX, CY, intersect, project, tangent_clearance
from sitrec_scene import pointing
from camera_models import laws
from airdata import KNOT_MPS, tas_knots_from_mach, wind_from_heading_speed, isa_temperature_from_pressure_altitude_ft
from airdata_observations import profile as airdata_profile, DEFAULT_PRESSURE_ALTITUDE_FT
from hud_pixels import reviewed_hud

DEST=OUT/'joint_validation'

BLOCKS=[[400,500],[850,930]]
KNOTS=KNOT_MPS

def reserved(frames,guard=0):
    return np.any([(frames>=lo-guard)&(frames<=hi+guard) for lo,hi in BLOCKS],axis=0)

def wind_vector(heading_from,knots):
    # All exported headings are true; initial local forward points 315 true.
    return wind_from_heading_speed(heading_from,knots,315)

class JointProblem:
    names=['heading0_deg','el0_deg','az0_deg','depth_m','heading_delta_deg','heading_curve_deg',
           'heading_cubic_deg','heading_quartic_deg','pitch0_deg','roll_offset_deg','bank_offset_deg',
           'display_latency_frames','target_wind_from_deg','target_wind_knots','cloud_wind_from_deg','cloud_wind_knots','target_climb_fpm','platform_temperature_K','platform_wind_from_deg']
    steps=np.array([.001,.0001,.0001,.1,.01,.01,.01,.01,.001,.001,.001,.01,.01,.01,.01,.01,.1,.01,.01])
    def __init__(self,model='human',bank='line',range_nm=32,speed=340,holdout='all',
                 sample_hold=True,rounding='nearest',freecloud=False,freewind=False,
                 freepitch=False,freeoffset=False,climb=False,aspect=1.,hud_sigma=.03,bank_sigma=.25,wind_profile='far',speedhud=False,free_temperature=False,
                 pressure_altitude_ft=DEFAULT_PRESSURE_ALTITUDE_FT,airdata_latency_frames=0.,
                 hud_period=None,latency_min=0.,free_platform_wind=False,platform_wind_from=None,platform_wind_knots=None,bank_lead_frames=0.,bank_gain=1.):
        self.options={k:v for k,v in locals().items() if k!='self'}
        self.model=model;self.range_nm=range_nm;self.speed=speed;self.aspect=aspect
        self.ff=np.arange(1031);self.frames=self.ff[::5];self.time=np.maximum(self.ff-2,0)/FPS
        self.dt=np.diff(self.time);self.n=len(self.frames);self.R=json.loads((OUT/'sitrec_far_snapshot.json').read_text())['earth_radius_m']
        snap=json.loads((OUT/f'sitrec_{wind_profile}_snapshot.json').read_text());self.winds=snap['winds']
        self.Wp=np.array(self.winds['localWind']['declared_vector_mps'])
        # Platform (jet-altitude) wind. Default = the declared Sitrec wind,
        # 120 kt from 270 true; heading is not recorded, so its direction
        # relative to the path may be overridden or fitted explicitly.
        self.platform_wind_knots=float(self.winds['localWind']['knots'] if platform_wind_knots is None else platform_wind_knots)
        pw_from=float(self.winds['localWind']['from'] if platform_wind_from is None else platform_wind_from)
        from geometry import FOV_DEG;self.fov_deg=FOV_DEG
        hud=reviewed_hud();rows=hud['rows'];self.hud=rows
        cal=json.loads((DEST/'bank_calibration.json').read_text())
        if bank=='line':rawbank=np.array([r['both']['bank_deg'] for r in cal['rows']]);bf=np.array(cal['frames'])
        elif bank=='pixels':rawbank=np.array([r['bank_pixel_deg'] for r in rows]);bf=self.ff
        else:rawbank=np.array([r['bank'] for r in snap['rows']]);bf=self.ff
        rawbank=np.rad2deg(np.arctan(np.tan(np.deg2rad(rawbank))/aspect))
        rawbank=rawbank*bank_gain  # explicit display-scale hypothesis; default 1
        # No globally smoothed bank crosses a withheld boundary. Legacy remains
        # a sensitivity branch because its original smoothing is not recovered.
        kept=~reserved(bf,15) if holdout=='all' else np.ones(len(bf),bool)
        # bank_lead_frames>0 hypothesises that the displayed attitude line lags
        # true bank: the physical bank at frame f is the line shown at f+lead.
        # Default 0 reproduces every earlier scene exactly.
        self.bank=PchipInterpolator(bf[kept],rawbank[kept])(np.clip(self.ff+bank_lead_frames,0,1030))
        target=json.loads((OUT/'target_measurements.json').read_text())['rows']
        tf=np.array([r['frame']for r in target]);xy=np.array([r['centroid']for r in target])
        keep=~reserved(tf,15) if holdout=='all' else np.ones(len(tf),bool)
        self.xy=np.column_stack([PchipInterpolator(tf[keep],xy[keep,k])(self.ff) for k in range(2)])
        self.xy[:3]=self.xy[0]
        self.xy[:,1]=CY+(self.xy[:,1]-CY)/aspect
        self.bank[:3]=self.bank[0]
        self.airdata=None
        self.isa_temperature=float(isa_temperature_from_pressure_altitude_ft(pressure_altitude_ft))
        if speedhud:
            excluded=[[lo-15,hi+15]for lo,hi in BLOCKS] if holdout=='all' else []
            self.cas,self.mach,self.airdata=airdata_profile(excluded,pressure_altitude_ft,airdata_latency_frames)
        else:self.cas=None;self.mach=None
        self.rawaz=np.array([r['az_deg']for r in rows]);az=self.rawaz[self.frames]
        # Display holds quantized telemetry between updates. Infer the update
        # lattice using only observed transition times, not the geometric model.
        transitions=np.array(hud['transitions']);take=~reserved(transitions,15) if holdout=='all' else np.ones(len(transitions),bool)
        changes=transitions[take];cycles=np.round((changes-4.8)/6)
        fit=least_squares(lambda z:changes-(z[0]+cycles*z[1]),[4.8,6.],loss='soft_l1',f_scale=.5)
        self.phase,self.period=fit.x
        if hud_period is not None:
            # Fixed clock, e.g. 5 Hz in physical time = (30000/1001)/5 frames.
            # Only the phase is fitted to the observed transitions.
            for _ in range(3):
                cycles=np.round((changes-self.phase)/hud_period)
                fit=least_squares(lambda z:changes-(z[0]+cycles*hud_period),[self.phase],loss='soft_l1',f_scale=.5)
                self.phase=fit.x[0]
            self.period=float(hud_period)
        self.cadence_residual=changes-(self.phase+cycles*self.period)
        if sample_hold:
            self.display_frame=self.phase+self.period*np.floor((self.frames-self.phase+.5)/self.period)
            self.display_frame=np.maximum(self.display_frame,0)
        else:self.display_frame=self.frames.astype(float)
        shift={'nearest':0,'truncate':.5,'ceil':-.5}[rounding]
        center=az+np.sign(az)*shift;self.lower=center-.5;self.upper=center+.5
        if rounding=='truncate':self.lower[az==0]=-1;self.upper[az==0]=1
        if rounding=='ceil':self.lower[az==0]=-.01;self.upper[az==0]=.01
        # Exclude uncertain source transition frames rather than widening every
        # telemetry constraint. Preserve all rows for diagnostic reporting.
        near=np.min(abs(self.frames[:,None]-transitions[None]),axis=1)<=2
        self.hud_train=~near
        if holdout=='all':self.hud_train&=~reserved(self.frames,15)
        p=[];q=[];ii=[];jj=[]
        for e in json.loads((OUT/'cloud_matches.json').read_text())['edges']:
            v=np.array(e['matches']);p.extend(v[:,:2]);q.extend(v[:,2:4]);ii.extend([e['f0']//5]*len(v));jj.extend([e['f1']//5]*len(v))
        self.p=np.array(p);self.q=np.array(q);self.i=np.array(ii);self.j=np.array(jj)
        self.test=reserved(self.frames[self.i])|reserved(self.frames[self.j])
        self.train=~(reserved(self.frames[self.i],15)|reserved(self.frames[self.j],15)) if holdout!='none' else np.ones(len(self.i),bool)
        self.x0=np.array([-77.3,-2.088,-54.1,4041.648,8.7,-11.2,0,0,3.6,0,0,3.,
                          self.winds['targetWind']['from'],self.winds['targetWind']['knots'],self.winds['cloudWind']['from'],self.winds['cloudWind']['knots'],0.,self.isa_temperature,pw_from])
        if range_nm<15:self.x0[0]=-25;self.x0[4]=10;self.x0[5]=0
        self.lo=np.array([-180,-2.49,-56,1500,-100,-160,-160,-160,1,-15,-1.5,latency_min,210,0,0,0,-6000.,218.,pw_from-180])
        self.hi=np.array([180,-1.51,-52,6500,100,160,160,160,8,15,1.5,12,330,180,360,160,6000.,258.,pw_from+180])
        fixed=[]
        if not freecloud:fixed+=[3]
        if not freepitch:fixed+=[8]
        if not freeoffset:fixed+=[9]
        if not freewind:fixed+=[12,13,14,15]
        if not climb:fixed+=[16]
        if not free_temperature or not speedhud:fixed+=[17]
        if bank_sigma==0:fixed+=[10]
        if not free_platform_wind:fixed+=[18]
        for k in fixed:self.lo[k]=self.x0[k];self.hi[k]=self.x0[k]
        self.active=np.flatnonzero(self.hi>self.lo)
        self.hud_sigma=hud_sigma;self.bank_sigma=bank_sigma

    def square(self,p):
        q=p.copy();q[:,1]=CY+(q[:,1]-CY)/self.aspect;return q
    def native(self,p):
        q=p.copy();q[:,1]=CY+(q[:,1]-CY)*self.aspect;return q
    def scene(self,x):
        bb=self.bank+x[10]
        v=tas_knots_from_mach(self.mach,x[17])*KNOTS if self.options['speedhud'] else np.full(1031,351*KNOTS)
        rate=9.78*np.tan(np.deg2rad(bb))/v
        h=np.r_[0,np.cumsum((rate[:-1]+rate[1:])*self.dt/2)]
        o=self.options;custom=o['free_platform_wind'] or o['platform_wind_from'] is not None or o['platform_wind_knots'] is not None
        Wp=wind_vector(x[18],self.platform_wind_knots) if custom else self.Wp
        vel=v[:,None]*np.column_stack([np.sin(h),np.cos(h),np.zeros(len(h))])+Wp
        C=np.vstack([np.zeros(3),np.cumsum((vel[:-1]+vel[1:])*self.dt[:,None]/2,axis=0)])
        radius=self.R+PLATFORM_ALTITUDE;C[:,2]=-np.sum(C[:,:2]**2,axis=1)/(radius+np.sqrt(radius**2-np.sum(C[:,:2]**2,axis=1)))
        Wt=wind_vector(x[12],x[13]);Wc=wind_vector(x[14],x[15]);th,el,yaw=np.deg2rad(x[:3]);r=self.range_nm*1852
        p0=r*np.array([np.sin(yaw)*np.cos(el),np.cos(yaw)*np.cos(el),np.sin(el)])
        s=self.time/self.time[-1]
        theta=th+np.deg2rad(x[4]*s+x[5]*s*(1-s)+x[6]*s*(1-s)*(2*s-1)+x[7]*s*(1-s)*(2*s-1)**2)
        vel=self.speed*KNOTS*np.column_stack([np.sin(theta),np.cos(theta),np.zeros(len(theta))])+Wt
        T=p0+np.vstack([np.zeros(3),np.cumsum((vel[:-1]+vel[1:])*self.dt[:,None]/2,axis=0)])
        rad=np.linalg.norm(p0+[0,0,radius])+x[16]*.3048/60*self.time
        T[:,2]=np.sqrt(rad**2-T[:,0]**2-T[:,1]**2)-radius
        C-=self.time[:,None]*Wc;T-=self.time[:,None]*Wc
        pitch=np.deg2rad(x[8])/np.cos(np.deg2rad(bb[self.frames]));roll=np.deg2rad(bb[self.frames])
        for _ in range(4):
            a=pointing(T[self.frames],C[self.frames],roll,self.xy[self.frames])
            mm=laws(a,h[self.frames],np.deg2rad(bb[self.frames]),pitch)
            roll=mm[self.model]+np.deg2rad(x[9])
        a=pointing(T[self.frames],C[self.frames],roll,self.xy[self.frames])
        return a,C,T,h,bb,mm,theta

    def diagnostics(self,x):
        a,C,T,h,bb,mm,theta=self.scene(x);cc=C[self.frames]
        P=intersect(self.square(self.p),a[self.i],cc[self.i],x[3],earth_radius=self.R)
        pred=self.native(project(P,a[self.j],cc[self.j]))
        az=np.rad2deg(a[:,0]-h[self.frames]);displayed=np.interp(np.maximum(self.display_frame-x[11],0),self.frames,az)
        binerr=np.minimum(displayed-self.lower,0)+np.maximum(displayed-self.upper,0)
        cp=tangent_clearance(self.square(self.p),a[self.i],cc[self.i],x[3],earth_radius=self.R)
        cq=tangent_clearance(self.square(self.q),a[self.j],cc[self.j],x[3],earth_radius=self.R)
        return pred,binerr,np.column_stack([cp,cq]),a,displayed

    def residual(self,x,weights=None):
        pred,binerr,clear,a,_=self.diagnostics(x)
        image=(pred-self.q)[self.train]/1.5
        if weights is not None:image*=np.sqrt(weights)[:,None]
        el=np.rad2deg(a[:,1]);elerr=np.minimum(el+2.49,0)+np.maximum(el+1.51,0)
        if self.options['holdout']=='all':elerr=elerr[~reserved(self.frames,15)]
        return np.r_[image.ravel(),binerr[self.hud_train]/self.hud_sigma,elerr/self.hud_sigma,
                     np.minimum(clear[self.train]-50,0).ravel()/2,
                     x[10]/max(self.bank_sigma,1e-9),x[9]/5,(x[8]-3.6)/2,x[4:8]/60,x[16]/3000,(x[17]-self.isa_temperature)/12]

    def fit(self,iterations=80,initial=None,weights=None):
        x0=self.x0.copy() if initial is None else np.array(initial).copy()
        if len(x0)==17:x0=np.r_[x0,self.x0[17]]
        if len(x0)==18:x0=np.r_[x0,self.x0[18]]
        fixed=np.flatnonzero(self.hi==self.lo);x0[fixed]=self.lo[fixed]
        x0[self.active]=np.clip(x0[self.active],self.lo[self.active]+1e-7,self.hi[self.active]-1e-7)
        def unpack(z):
            x=x0.copy();x[self.active]=z;return x
        def fun(z):return self.residual(unpack(z),weights)
        def jac(z):
            cols=[]
            for k,j in enumerate(self.active):
                zp=z.copy();zm=z.copy();zp[k]+=self.steps[j];zm[k]-=self.steps[j]
                cols.append((fun(zp)-fun(zm))/(2*self.steps[j]))
            return np.column_stack(cols)
        n=2*int(self.train.sum())
        def loss(z):
            rho=np.array([z.copy(),np.ones_like(z),np.zeros_like(z)]);v=1+z[:n]
            rho[0,:n]=2*(np.sqrt(v)-1);rho[1,:n]=v**-.5;rho[2,:n]=-.5*v**-1.5;return rho
        t0=clock.time()
        fit=least_squares(fun,x0[self.active],jac=jac,bounds=(self.lo[self.active],self.hi[self.active]),loss=loss,
                          f_scale=2,x_scale='jac',max_nfev=iterations,ftol=2e-7,xtol=1e-7,verbose=0)
        x=unpack(fit.x);return x,{'success':bool(fit.success),'message':fit.message,'cost':float(fit.cost),'nfev':fit.nfev,'optimality':float(fit.optimality),'seconds':clock.time()-t0}

    def save(self,tag,x,fit):
        pred,binerr,clear,a,displayed=self.diagnostics(x);a,C,T,h,bb,mm,theta=self.scene(x);error=np.linalg.norm(pred-self.q,axis=1)
        def stats(mask):
            e=error[mask];return {'n':len(e),'median_px':float(np.median(e)),'rms_px':float(np.sqrt(np.mean(e*e))),'p95_px':float(np.percentile(e,95))}
        moving=np.r_[False,np.diff(self.time)>0];rate=np.gradient(theta[moving],self.time[moving]);g=abs(rate)*self.speed*KNOTS/9.78
        Wc=wind_vector(x[14],x[15]);true=T+self.time[:,None]*Wc;alt=np.linalg.norm(true+[0,0,self.R+PLATFORM_ALTITUDE],axis=1)-self.R
        winds=json.loads(json.dumps(self.winds))
        for name,angle,knots in [('targetWind',x[12],x[13]),('cloudWind',x[14],x[15]),('localWind',x[18],self.platform_wind_knots)]:
            winds[name]={'from':float(angle),'knots':float(knots),'declared_vector_mps':wind_vector(angle,knots).tolist()}
        doc={'tag':tag,'options':self.options,'fit_parameters':x.tolist(),'fit_parameter_names':self.names,'fit_parameter_bounds':np.column_stack([self.lo,self.hi]).tolist(),
             'frames':self.frames.tolist(),'fps':FPS,'angles_rad':a.tolist(),'platform_m':C[self.frames].tolist(),'target_track_m':T.tolist(),'target_track_frames':self.ff.tolist(),
             'heading_rad':h[self.frames].tolist(),'bank_deg_all':bb.tolist(),'tracker_centroid_used_square_px':self.xy.tolist(),
             'depth_m':float(x[3]),'earth_radius_m':self.R,'speed_knots':float(tas_knots_from_mach(self.mach[0],x[17])) if self.options['speedhud'] else 351,'target_speed_knots':self.speed,
             'platform_tas_knots_all':tas_knots_from_mach(self.mach,x[17]).tolist() if self.options['speedhud'] else [351.]*1031,
             'airdata':None if self.airdata is None else {**self.airdata,'static_temperature_K':float(x[17]),'temperature_fitted':self.options['free_temperature'],'temperature_prior_sigma_K_assumed':12},
             'target_initial_range_nm':self.range_nm,'target_initial_position_m':T[0].tolist(),'target_model':('constant spherical altitude' if x[16]==0 else 'constant climb')+'; constant horizontal TAS; quartic air heading',
             'target_speed_reference':'airspeed','platform_model':'coordinated level turn; source HUD bank under explicit calibration branch',
             'camera_output_model':self.model,'fov_deg':self.fov_deg,'pixel_aspect_y_over_x':self.aspect,'initial_repeated_frames':2,'exposure_times_s':self.time.tolist(),
             'winds':winds,'cloud_wind_mps':Wc.tolist(),'wind_shear_mps':(wind_vector(x[18],self.platform_wind_knots)-Wc).tolist(),'initial_heading_deg':315,
             'training':stats(self.train),'heldout':stats(self.test),'median_error_px':float(np.median(error)),'rms_error_px':float(np.sqrt(np.mean(error*error))),'p95_error_px':float(np.percentile(error,95)),
             'heldout_is_independent':self.options['holdout']!='none',
             'hud_train_n':int(self.hud_train.sum()),'hud_train_fraction_in_bins':float(np.mean(abs(binerr[self.hud_train])<.01)),
             'hud_train_max_violation_deg':float(max(abs(binerr[self.hud_train]))),'hud_train_rms_violation_deg':float(np.sqrt(np.mean(binerr[self.hud_train]**2))),
             'minimum_cloud_ray_clearance_m':float(clear.min()),'valid_cloud_surface':bool(clear.min()>0),'heldout_invalid_ray_pairs':int(np.sum(np.any(clear[self.test]<0,axis=1))),
             'delta_elevation_deg':float(np.rad2deg(a[-1,1]-a[0,1])),'delta_camera_roll_deg':float(np.rad2deg(a[-1,2]-a[0,2])),
             'target_altitude_min_max_m':[float(alt.min()),float(alt.max())],'target_max_normal_acceleration_g':float(max(g)),
             'target_heading_change_deg':float(np.rad2deg(theta[-1]-theta[0])),
             'ideal_ring_deg':np.rad2deg(mm['ring']).tolist(),'fit':fit,
             'hud_refresh':{'enabled':self.options['sample_hold'],'phase_frame':float(self.phase),'period_frames':float(self.period),'transition_lattice_rms_frames':float(np.sqrt(np.mean(self.cadence_residual**2)))},
             'holdout_frame_blocks':BLOCKS,'holdout_guard_frames':15,
             'assumptions':['Range, TAS and any fixed winds/depth/pitch are explicit hypothesis inputs.','HUD azimuth is horizontal sightline azimuth relative to platform heading; display quantization and refresh lattice are tested assumptions.','Opening source frames 0–2 are identical; equal later acquisition spacing is assumed.','No measured target-angle history enters scene fitting.','All-channel holdout excludes bank, centroid, azimuth and air-data within guarded blocks; legacy bank may retain unknown original smoothing.','Source-speed branch uses independently verified CAS/Mach candidate bins, a stated pressure-altitude reference and fixed/fitted ambient static temperature; none establishes true geometric height or atmospheric temperature.','Cloud appearance and optical hardware/controller behavior are not validated by this geometry fit.']}
        (RESULTS/f'scene_{tag}.json').write_text(json.dumps(doc,indent=2))
        np.savez_compressed(RESULTS/f'residuals_{tag}.npz',p=self.p,q=self.q,pred=pred,frames0=self.frames[self.i],frames1=self.frames[self.j],train=self.train,heldout=self.test,
                            hud_frames=self.frames,hud_model=displayed,hud_raw=self.rawaz[self.frames],hud_bin_error=binerr,hud_train=self.hud_train,clearance=clear)
        print(tag,{k:doc[k]for k in ['training','heldout','hud_train_fraction_in_bins','hud_train_max_violation_deg','delta_elevation_deg','valid_cloud_surface','target_max_normal_acceleration_g']},'fit',fit,'params',dict(zip(self.names,np.round(x,5))),flush=True)
        return doc
