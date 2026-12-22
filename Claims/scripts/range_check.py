"""Range sensitivity. Read the saved broad survey without refitting."""
from pathlib import Path
import csv
from statistics import median
from math import dist
import json

survey={r['cell']:r for r in csv.DictReader(open('data/survey.csv')) if r['family']=='turn'}
positions=json.loads(Path('data/positions.json').read_text())
keys=sorted(positions)
assert len(keys)==15 and all('r32_turn' in k for k in keys)
out=Path('out')
out.mkdir(exist_ok=True)
scores=['all_local_rms_px','historical_excluded_rms_px','geometry_path_rms_px']
with (out/'range_check.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['other_nm','subset','pairs','wins32_local','wins32_excluded','wins32_path',
                     'wins32_local_and_path','median_other_minus_32_local_px','median_other_minus_32_excluded_px','median_other_minus_32_path_px'])
    for other in (6,8,12,20):
        pairs=[(survey[k],survey[k.replace('r32_turn',f'r{other}_turn')]) for k in keys]
        assert all(a['admissible']==b['admissible']=='True' and a['camera']==b['camera'] for a,b in pairs)
        for subset in ('all','converged','interior','converged_without_nominal'):
            if subset=='converged':
                pairs=[(a,b) for a,b in pairs if a['solver_success']==b['solver_success']=='True']
            if subset=='interior':
                pairs=[(a,b) for a,b in pairs if not a['bound_contacts'] and not b['bound_contacts']]
            if subset=='converged_without_nominal':
                pairs=[(a,b) for a,b in converged if not a['cell'].startswith('nominal_')]
            if subset=='converged':
                converged=list(pairs)
            differences=[[float(b[s])-float(a[s]) for a,b in pairs] for s in scores]
            both=sum(x>0 and y>0 for x,y in zip(differences[0],differences[2]))
            writer.writerow([other,subset,len(pairs),*[sum(x>0 for x in col) for col in differences],
                             both,*[round(median(col),4) for col in differences]])

ranges=[dist(p,t)/1852 for k in keys for _,p,t in positions[k]]
assert all(len(positions[k])==207 for k in keys)
span=1030*1001/30000
print('Range in NM at sampled instants',min(ranges),max(ranges),'first to last seconds',span)
# Conditional kinematic comparisons only. No assumed aircraft speed is a measured bound.
for far,near in [(30,10),(32,8)]:
    print(far,near,'NM. Mean absolute range rate lower limit over clip in kt',round(3600*(far-near)/span),
          'minimum seconds with illustrative 600 or 1200 kt bound',*[3600*(far-near)/v for v in (600,1200)])
# Two examples of why time and calibration matter to the interpretation.
xy={int(r['frame']):tuple(float(r[f'object_{k}_nm']) for k in 'xy')
    for r in csv.DictReader(open('data/figure6-tracks.csv'))}
print('Example ground displacement after 771 (NM)',
      {i:round(dist(xy[771],xy[i]),5) for i in [801,891,941,1031]})
for key in keys:
    if key.endswith('smooth6'):
        cases=[survey[key.replace('r32_turn',f'r{radius}_turn')] for radius in [8,32]]
        if all(not r['bound_contacts'] and r['solver_success']=='True' for r in cases):
            print(key,'peak absolute extra roll for 8, 32 (degrees)',
                  [round(float(r['maximum_abs_extra_roll_deg']),4) for r in cases])
for threshold in (.10,.20):
    label=next(i for i in sorted(xy) if i>771 and dist(xy[771],xy[i])>threshold)
    print('Displacement above',threshold,'NM at label',label,'seconds left',(1031-label)/30)
