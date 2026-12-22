"""One synthetic point, constant energy, a fixed display cutoff and varying coma.
No fitting to time or sensor calibration. This is an illustrative optical family.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter,label
import csv,sys

n=512
D=0.18
reference=4.35e-6
pix=np.deg2rad(.35)/428
s=4
radius=60
y,x=np.mgrid[-n//2:n//2,-n//2:n//2]/radius
r2=x*x+y*y
# The default is the original sweep. We selected the alternative after inspecting the data.
alternate='--alternate' in sys.argv
cylinder='--cylinder' in sys.argv
start,width=(.11,.89) if cylinder else ((.21,.79) if alternate else (.34,.66))
aperture=(r2<=1)*np.cos(np.clip((abs(y)-start)/width,0,1)*np.pi/2)**2
yp,xp=np.mgrid[-24*s:24*s+1,-24*s:24*s+1]/s

def make(waves,theta=None):
    phase=waves*y*(3*r2-2)
    if theta is not None:
        psi=np.deg2rad(66-theta)
        phase=phase+.25*(r2+(x*np.cos(psi)+y*np.sin(psi))**2)
    out=0
    for um in (3.83,4.09,4.35,4.61,4.87):
        lam=um*1e-6
        # Preserve multiplication order at the tied contour pixels in the original sweep.
        angle=2j*np.pi*(waves*reference/lam)*y*(3*r2-2) if theta is None else 2j*np.pi*(reference/lam)*phase
        amp=aperture*np.exp(angle)
        I=abs(np.fft.fftshift(np.fft.fft2(amp)))**2
        k=pix*(n/(2*radius))*D/lam
        out=out+k*k*map_coordinates(I,[n/2+yp*k,n/2+xp*k],order=1)
    return gaussian_filter(out,0.7*s)
def measure(g,cut):
    mask,_=label(g>=cut)
    ok=mask==mask.flat[np.argmax(g)]
    assert mask.flat[np.argmax(g)]!=0
    u=xp[ok]-xp[ok].mean()
    v=yp[ok]-yp[ok].mean()
    return len(u)/s**2,u.std()/v.std(),np.mean((v/v.std())**3),v.max()+v.min()
if cylinder:
    out=Path('out')
    out.mkdir(exist_ok=True)
    with (out/'cylinder5.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('theta coma display_axis ratio area_px short_skew'.split())
        cutoff=np.sort(make(0,46).ravel())[-214*s*s]
        selected=[46,36,18,-37,-59]
        for theta in sorted(set(range(-70,61,2))|set(selected)):
            for waves in ([0,-.1,-.2,-.3,-.35,.1,.2,.3,.35] if theta in selected else [0]):
                image=make(waves,theta)
                mask,_=label(image>=cutoff)
                ok=mask==mask.flat[np.argmax(image)]
                pts=np.stack((xp[ok],yp[ok]),axis=1)
                pts-=pts.mean(axis=0)
                eig,Q=np.linalg.eigh(pts.T@pts/len(pts))
                major=Q[:,1]*np.sign(Q[0,1])
                short=Q[:,0]*np.sign(Q[1,0])
                axis=theta+np.degrees(np.arctan2(major[1],major[0]))
                skew=np.mean((pts@short/np.sqrt(eig[0]))**3)
                row=[theta,waves,*np.round([axis,np.sqrt(eig[1]/eig[0]),len(pts)/s**2,skew],5)]
                w.writerow(row)
                if waves==0 and theta in selected:print(*row)
    sys.exit()
ref=make(0)
# Set the reference intensity cutoff once to match approximately 214 display pixels.
t=np.sort(ref.ravel())[-214*s*s]
print('fraction of unperturbed peak',t/ref.max())
out=Path('out')
out.mkdir(exist_ok=True)
with (out/('alternate5.csv' if alternate else 'phase5.csv')).open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('waves policy cutoff_scale area_px ratio short_skew extent_imbalance_px'.split())
    for i in range(-12,13):
        g=make(i*.05)
        # Last case forces the footprint area, one free threshold per simulated phase.
        # This diagnostic spends the area constraint. It cannot predict area.
        forced=np.sort(g.ravel())[-214*s*s]/t
        for policy,multiplier in [('fixed',.75),('fixed',1),('fixed',1.25),('forced',forced)]:
            row=[i/20,policy,round(multiplier,6),*np.round(measure(g,t*multiplier),5)]
            w.writerow(row)
            if i in (0,-5,-6,-7,-8):print(*row)
