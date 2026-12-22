"""Restricted near stop/reversal hypothesis; all target speeds defined on ground.

Slots 4:8 replace the historical heading polynomial with deceleration, stopping
time, cubic speed coefficient and late climb. Range means INITIAL slant range.
"""
import json
import numpy as np
from scipy.special import expit
from joint_validation import JointProblem, reserved, wind_vector, DEST
from data_paths import RESULTS as OUT
from geometry import PLATFORM_ALTITUDE
from sitrec_scene import pointing
from camera_models import laws
from airdata import tas_knots_from_mach, KNOT_MPS


class NearProblem(JointProblem):
    names = JointProblem.names.copy()
    names[0] = 'ground_axis_heading_deg'
    names[4:8] = ['deceleration_mps2', 'ground_stop_time_s',
                  'cubic_speed_coefficient_mps4', 'climb_amplitude_m']
    names[16] = 'climb_midpoint_s'
    steps = JointProblem.steps.copy()
    steps[4:8] = [.001, .001, .000001, .01]
    steps[16] = .001

    def __init__(self, **kwargs):
        kwargs.setdefault('range_nm', 8.)
        kwargs.setdefault('freecloud', True)
        super().__init__(**kwargs)
        self.options['target_family'] = 'near signed ground speed and late climb'
        self.climb_width_s = 3.
        self.x0[0] = -25.
        self.x0[4:8] = [3.5, 27., .001, 75.]
        self.lo[4:8] = [.05, 20., 0., 0.]
        self.hi[4:8] = [10., 32., .012, 220.]
        self.x0[16] = 27.
        self.lo[16] = self.hi[16] = 27.
        # Target wind affects reported airspeed only, never this ground track.
        self.lo[12:14] = self.hi[12:14] = self.x0[12:14]
        self.active = np.flatnonzero(self.hi > self.lo)

    def starting_vectors(self):
        starts = [self.x0.copy(), self.x0.copy(), self.x0.copy()]
        starts[1][0] = -35.
        starts[1][4:8] = [5., 26., 0., 100.]
        starts[2][0] = -15.
        starts[2][4:8] = [2., 29., .004, 40.]
        return starts

    def scene(self, x):
        bb = self.bank + x[10]
        v = (tas_knots_from_mach(self.mach, x[17])*KNOT_MPS
             if self.options['speedhud'] else np.full(1031,351*KNOT_MPS))
        rate = 9.78*np.tan(np.deg2rad(bb))/v
        h = np.r_[0, np.cumsum((rate[:-1]+rate[1:])*self.dt/2)]
        o = self.options
        custom = o['free_platform_wind'] or o['platform_wind_from'] is not None or o['platform_wind_knots'] is not None
        wp = wind_vector(x[18],self.platform_wind_knots) if custom else self.Wp
        vel = v[:,None]*np.column_stack([np.sin(h),np.cos(h),np.zeros(len(h))])+wp
        C = np.vstack([np.zeros(3),np.cumsum((vel[:-1]+vel[1:])*self.dt[:,None]/2,axis=0)])
        radius = self.R+PLATFORM_ALTITUDE
        C[:,2] = -np.sum(C[:,:2]**2,axis=1)/(radius+np.sqrt(radius**2-np.sum(C[:,:2]**2,axis=1)))
        th,el,yaw = np.deg2rad(x[:3])
        p0 = self.range_nm*1852*np.array([np.sin(yaw)*np.cos(el),np.cos(yaw)*np.cos(el),np.sin(el)])
        d = self.time-x[5]
        distance = -.5*x[4]*(d*d-x[5]**2)-.25*x[6]*(d**4-x[5]**4)
        T = p0+distance[:,None]*np.array([np.sin(th),np.cos(th),0.])
        climb = x[7]*(expit((self.time-x[16])/self.climb_width_s)-expit(-x[16]/self.climb_width_s))
        rad = np.linalg.norm(p0+[0,0,radius])+climb
        T[:,2] = np.sqrt(rad**2-T[:,0]**2-T[:,1]**2)-radius
        wc = wind_vector(x[14],x[15])
        C -= self.time[:,None]*wc
        T -= self.time[:,None]*wc
        pitch = np.deg2rad(x[8])/np.cos(np.deg2rad(bb[self.frames]))
        roll = np.deg2rad(bb[self.frames])
        for _ in range(4):
            a = pointing(T[self.frames],C[self.frames],roll,self.xy[self.frames])
            mm = laws(a,h[self.frames],np.deg2rad(bb[self.frames]),pitch)
            roll = mm[self.model]+np.deg2rad(x[9])
        a = pointing(T[self.frames],C[self.frames],roll,self.xy[self.frames])
        # Axis, not velocity heading: speed changes sign at the ground stop.
        theta = np.full(len(self.time), th)
        return a,C,T,h,bb,mm,theta

    def residual(self, x, weights=None):
        pred,binerr,clear,a,_ = self.diagnostics(x)
        image = (pred-self.q)[self.train]/1.5
        if weights is not None:
            image *= np.sqrt(weights)[:,None]
        el = np.rad2deg(a[:,1])
        elerr = np.minimum(el+2.49,0)+np.maximum(el+1.51,0)
        if self.options['holdout']=='all':
            elerr = elerr[~reserved(self.frames,15)]
        return np.r_[image.ravel(),binerr[self.hud_train]/self.hud_sigma,
                     elerr/self.hud_sigma,np.minimum(clear[self.train]-50,0).ravel()/2,
                     x[10]/max(self.bank_sigma,1e-9),x[9]/5,(x[8]-3.6)/2,
                     x[4]/10,x[6]/.012,x[7]/220,
                     (x[17]-self.isa_temperature)/12]

    def physical_metrics(self,x):
        a,C,T,h,bb,mm,theta = self.scene(x)
        ground = T+self.time[:,None]*wind_vector(x[14],x[15])
        valid = np.r_[True,np.diff(self.time)>0]
        t = self.time[valid]
        gv = np.gradient(ground[valid],t,axis=0)
        av = gv-wind_vector(x[12],x[13])
        acc = np.gradient(gv,t,axis=0)
        alt = np.linalg.norm(ground+[0,0,self.R+PLATFORM_ALTITUDE],axis=1)-self.R
        ranges = np.linalg.norm(T-C,axis=1)/1852
        signed = -x[4]*(self.time-x[5])-x[6]*(self.time-x[5])**3
        return {'target_model':'straight horizontal ground axis; signed cubic speed crosses zero; logistic late climb; spherical altitude',
                'target_speed_reference':'ground; target wind used only for airspeed diagnostics',
                'target_speed_knots':None,'target_max_normal_acceleration_g':None,
                'target_max_acceleration_g':float(np.max(np.linalg.norm(acc,axis=1))/9.78),
                'target_ground_speed_knots_all':(np.linalg.norm(gv,axis=1)/KNOT_MPS).tolist(),
                'target_airspeed_knots_all':(np.linalg.norm(av,axis=1)/KNOT_MPS).tolist(),
                'target_kinematic_frames':self.ff[valid].tolist(),
                'target_signed_horizontal_ground_speed_knots_all':(signed/KNOT_MPS).tolist(),
                'target_ground_stop_time_s':float(x[5]),'target_ground_stop_frame':float(x[5]*self.options_fps()+2),
                'target_horizontal_reversal':bool(signed[0]>0 and signed[-1]<0),
                'target_range_nm_all':ranges.tolist(),'target_minimum_range_nm':float(ranges.min()),
                'target_minimum_range_frame':int(np.argmin(ranges)),
                'target_altitude_min_max_m':[float(alt.min()),float(alt.max())],
                'target_climb_m':float(alt[-1]-alt[0]),'climb_width_s':self.climb_width_s,
                'range_constraint_reference':'initial slant range; not closest approach'}

    @staticmethod
    def options_fps():
        from geometry import FPS
        return FPS

    def save(self,tag,x,fit):
        # Parent writes the common schema and residual arrays. Replace historical
        # constant-TAS/heading diagnostic fields immediately in the saved document.
        doc = super().save(tag,x,fit)
        doc.update(self.physical_metrics(x))
        doc['assumptions'] += ['Near horizontal speed is signed GROUND speed; zero is a horizontal radar-view stop, not a complete 3-D stop.',
                               '6-8 NM testimony may refer to closest approach; this fit fixes INITIAL range.',
                               'Stop-time bounds 20-32 s and a 3-s logistic climb width are declared model restrictions.']
        (OUT/f'scene_{tag}.json').write_text(json.dumps(doc,indent=2))
        return doc
