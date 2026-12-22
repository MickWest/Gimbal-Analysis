"""Sensitivity of the Figure 5 selection to dimensions. Exact horizontal intersections."""
import numpy as np,csv,itertools
from pathlib import Path
t,b,az,fov,ias=np.loadtxt('local/Data_Banking-Az-nFov',skiprows=1).T
rad=3.14159/180
mask=np.isfinite(fov)
bearing=-az[:5].mean()-.35*np.interp(t,t[mask],fov[mask])
unit=lambda h: np.exp(1j*h*rad)  # real north, imaginary east
ray=unit(bearing)*np.cos(rad*(-2+.05*np.arange(104)/104))
speed=np.array([363,364,366,367,369])[ias.astype(int)-238]
heading=np.cumsum(1091*np.tan(rad*b[:-1])/speed[:-1]/3)
Path('out').mkdir(exist_ok=True)
rows=[]
for wind,off in list(itertools.product(range(-70,71,5),[-40,-20,-10,-5,0,5,10,20,40]))+[(-35,15)]:
    platform=np.r_[0,np.cumsum((speed[1:]*unit(heading)-120*unit(wind))/10800)]
    normal=lambda z:np.imag(z/unit(wind+off))
    den=normal(ray)
    distance=normal(8*ray[0]-platform)/den
    valid=(distance.min()>0 and (den.min()>0 or den.max()<0))
    c=1-distance[-1]/distance[0]
    rows.append([wind,off,bool(valid),round(100*c,6),bool(valid and .1<=c<=.2),bool(valid and 1-np.sqrt(.90)<=c<=1-np.sqrt(.80))])
with open('out/selection.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('wind_deg offset_deg valid closure_pct linear_band area_band'.split())
    w.writerows(rows)
print('261 grid cases, linear and transformed counts',*[sum(row[i] for row in rows[:-1]) for i in [4,5]],'preferred case',rows[-1])
# Two additional scenarios for sensitivity testing. Repeat the discrete arctan search.
timing=[]
for wind,off in [(-35,15),(-36.193,5),(-41.926,15)]:
    obs=np.r_[0,np.cumsum((speed[1:]*unit(heading)-120*unit(wind))/10800)]
    d=[8.]
    xy=[ray[0]*8]
    for observer,r in zip(obs[1:],ray[1:]):
        trial=np.arange(d[-1]-.05,d[-1]+.05,.0001)
        step=observer+r*trial-xy[-1]
        score=abs(np.arctan(step.imag/step.real)/rad-(wind+off))
        d.append(trial[score.argmin()])
        xy.append(observer+r*d[-1])
    ground=np.diff(xy)*10800
    air=ground+120*unit(wind)
    def rev(vel):
        along=(vel/unit(wind+off)).real
        return ' '.join(str(int(t[j+1])) for j in np.where(along[:-1]*along[1:]<0)[0])
    i=abs(air).argmin()
    timing.append([wind,off,round(d[-1],5),round(100*(1-d[-1]/8),6),rev(ground),rev(air),round(abs(air[i]),4),int(t[i]+5),round(max(abs(np.diff(d))),6),bool(d[1]>8)])
print(timing)
with open('out/alternatives.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('wind_from offset end_nm closure_percent ground_sign air_sign min_kt midpoint max_abs_step_nm initially_recedes'.split())
    w.writerows(timing)
