"""Apply the disk example to the same fitted trajectories used for comparison."""
from pathlib import Path
import csv,hashlib,json,math as m,sys,zipfile
dest=Path('out')
dest.mkdir(exist_ok=True)
source=Path('data/turn-endpoints.json')
if len(sys.argv)>1:
    endpoints={}
    for setting,models in [('nominal',['r8_turn_smooth6','r20_turn_smooth6','r32_turn_smooth6','r32_turn_bankpitch']),
                           ('matchedlhs00',['r8_turn_smooth6','r32_turn_smooth6'])]:
        archive=Path(sys.argv[1])/('records-'+setting+'.zip')
        with zipfile.ZipFile(archive) as z:
            for model in models:
                key=setting+'_'+model
                name='cells/'+key+'/Scene.json'
                raw=z.read(name)
                scene=json.loads(raw)
                assert scene['fit_parameter_names'][0]=='heading0_deg'
                assert scene['target_speed_reference']=='airspeed'
                assert scene['frames']==scene['target_track_frames'][::5]
                assert scene['frames'][0]==0 and scene['frames'][-1]==1030
                endpoints[key]=dict(file=archive.name+'/'+name,sha256=hashlib.sha256(raw).hexdigest(),
                    heading0=scene['fit_parameters'][0],delta=scene['target_heading_change_deg'],
                    positions=[[scene['platform_m'][i],scene['target_track_m'][i]] for i in [0,-1]])
    (dest/source.name).write_text(json.dumps(endpoints,indent=2)+'\n')
else:
    endpoints=json.loads(source.read_text())

def disk(pair,h):
    p,t=pair
    distance=m.dist(p,t)
    phi=m.radians(h)
    heading=(m.sin(phi),m.cos(phi),0.)
    cosine=sum((b-a)*c for a,b,c in zip(p,t,heading))/distance
    assert 0<cosine<=1
    return distance/1852,m.degrees(m.acos(cosine)),cosine/distance**2

survey={r['cell']:r for r in csv.DictReader(open('data/survey.csv'))}
with (dest/'aspect.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('cell start_nm end_nm start_deg end_deg growth_percent local_px path_px converged at_bound'.split())
    for key,row in endpoints.items():
        r=survey[key]
        initial,final=row['positions']
        r0,a0,x=disk(initial,row['heading0'])
        r1,a1,y=disk(final,row['heading0']+row['delta'])
        assert abs(float(r['range_initial_nm'])-r0)<1e-6
        writer.writerow([key,*[round(v,6) for v in (r0,r1,a0,a1,100*(y/x-1),
                         float(r['all_local_rms_px']),float(r['geometry_path_rms_px']))],
                         r['solver_success'],bool(r['bound_contacts'])])
