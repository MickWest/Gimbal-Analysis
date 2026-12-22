"""Matched turns, changing aspect and independent disturbance cutoffs."""
from pathlib import Path
import json,csv,math as m
def data(f):return json.loads(Path('data/'+f+'.json').read_text())
def table(f):return list(csv.DictReader(open('data/'+f+'.csv')))
out=Path('out')
out.mkdir(exist_ok=True)
survey={r['cell']:r for r in table('survey')}
output={}
for km in [8,20]:
    rows=[]
    for cell in table('turns'):
        key=cell['cell']
        a,b=survey[key],survey[key.replace('r32_turn',f'r{km}_turn')]
        local,path=[float(a[k])<float(b[k]) for k in ['all_local_rms_px','geometry_path_rms_px']]
        conv=a['solver_success']==b['solver_success']=='True'
        rows.append(dict(cell=key,converged=conv,bound32=bool(a['bound_contacts']),bound_other=bool(b['bound_contacts']),lower_local32=local,lower_path32=path))
    output[f'vs{km}']=rows
    for subset in [rows,[r for r in rows if r['converged']],[r for r in rows if r['converged'] and not (r['bound32'] or r['bound_other'])]]:
        print(km,len(subset),'pairs, 32 wins local',sum(r['lower_local32'] for r in subset),'both',sum(r['lower_local32'] and r['lower_path32'] for r in subset))
# records-nominal.zip, cells/nominal_r32_turn_bankpitch/Scene.json
# fit_parameters[0] = heading0_deg and target_heading_change_deg (air heading)
h0,dh=-82.93010615901608,14.809438311755539
track=data('positions')['nominal_r32_turn_bankpitch']
def aspect(row,h):
    i,p,t=row
    dist=m.dist(p,t)
    phi=m.radians(h)
    mu=sum((b-a)*d for a,b,d in zip(p,t,(m.sin(phi),m.cos(phi),0)))/dist
    return dict(frame=i,air_heading=h,range_nm=dist/1852,aspect_deg=m.degrees(m.acos(mu)),area_factor=mu/dist**2)
a,b=aspect(track[0],h0),aspect(track[-1],h0+dh)
output['disk']=dict(start=a,end=b,growth_percent=100*(b['area_factor']/a['area_factor']-1))
onsets=[e['crossings'][0] for e in data('checks')['Axis']['late']]
for f in ['shifts','shifts_cv']:
    above=[int(r['end_label']) for r in table(f) if min(float(r['left_p']),float(r['right_p']))>.4]
    output[f]=dict(above=above,within=[x for x in above if any(abs(x-t)<=5 for t in onsets)],preceding=[x for x in above if any(0<t-x<=5 for t in onsets)])
tr={int(r['original_wmv_grid']):r for r in table('tracks')}
for level in [20,30]:
    y=lambda i:float(tr[i]['original_projected_'+str(level)])
    output['excess'+str(level)]={i:round(y(i)-2*y(i-20)+y(i-40),5) for i in [715,810,860,975]}
step=data('controller/fit_late')['fits'][0]['steps'][1]
nod=data('controller/checks')['F_shift_direction']['events']['E1']['nod_deg']
sweep=2*m.degrees(m.asin(m.sin(m.radians(nod))*m.sin(m.radians(abs(step['ring_step'])/2))))
output['fixed_nod']=dict(deg=sweep,seconds=(step['release']-step['onset'])/30,fields=sweep/.35)
print({k:v for k,v in output.items() if not k.startswith('vs')})
(out/'rivals.json').write_text(json.dumps(output,indent=2)+'\n')
