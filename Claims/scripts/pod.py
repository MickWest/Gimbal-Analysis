"""Illustrative fixed-cone roll demand. The displayed azimuth is a proxy, not mechanical roll."""
import csv,math as m,json
from pathlib import Path
hud=list(csv.DictReader(open('data/display.csv')))
checks=json.loads(Path('data/checks.json').read_text())
tracks={int(r['original_wmv_grid']):r for r in csv.DictReader(open('data/tracks.csv'))}
def cone(r,axis_down=0):
    pitch=3.6/m.cos(m.radians(float(r['bank_deg'])))-axis_down
    az,el,p=map(m.radians,[float(r['azimuth_deg']),-2,pitch])
    return m.degrees(m.acos(m.sin(p)*m.sin(el)+m.cos(p)*m.cos(el)*m.cos(az)))
def fields(alpha,turn):
    return 2*m.degrees(m.asin(m.sin(m.radians(alpha))*m.sin(m.radians(abs(turn)/2))))/.35
Path('out').mkdir(exist_ok=True)
with open('out/cone.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('label display_az_deg axis_change_deg cone_if_nose_deg fields_if_az fields_if_nose before_frame_zero pre20_projected_px pre20_additive_px'.split())
    for ev in checks['Axis']['late']:
        onset,t,_=ev['crossings']
        r=hud[t-1]
        az=float(r['azimuth_deg'])
        b=((onset-2)//5)*5
        def rise(k):return float(tracks[b][k])-float(tracks[b-20][k])
        v=[ev['change'],cone(r),fields(abs(az),ev['change']),fields(cone(r),ev['change']),b,
           rise('original_projected_20'),rise('original_additive_20')]
        w.writerow([t,az,*[round(x,5) for x in v]])
print('minimum separation if nose-aligned (deg)',min(map(cone,hud)))
