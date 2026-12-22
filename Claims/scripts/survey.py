"""Check whether the 15 distant turn candidates recede and what happens at fixed range."""
import csv,math,json,zipfile,sys
from pathlib import Path
out=Path('out')
out.mkdir(exist_ok=True)
survey={x['cell']:x for x in csv.DictReader(open('data/survey.csv'))}
pairs=list(csv.DictReader(open('data/pairs.csv')))
ids=sorted(set(p['turn'] for p in pairs))
assert len(ids)==15 and all(sum(r['turn']==k for r in pairs)==3 for k in ids)
assert all(survey[r['reversal']]['bound_contacts'] for r in pairs)
if len(sys.argv)>1:
    scenes={}
    for k in ids:
        with zipfile.ZipFile(Path(sys.argv[1])/('records-'+k.split('_')[0]+'.zip')) as z:
            scene=json.loads(z.read('cells/'+k+'/Scene.json'))
        assert scene['frames']==scene['target_track_frames'][::5]
        scenes[k]=list(zip(scene['frames'],scene['platform_m'],scene['target_track_m'][::5]))
    (out/'positions.json').write_text(json.dumps(scenes,separators=(',',':'))+'\n')
else:
    scenes=json.loads(Path('data/positions.json').read_text())
with open(out/'turns.csv','w') as dest:
    w=csv.writer(dest,lineterminator='\n')
    w.writerow('cell success32 start_nm end_nm net_receding monotonic_receding turn8_beats_stop8'.split())
    for k in ids:
        d=[math.dist(p,t)/1852 for _,p,t in scenes[k]]
        t,r=[survey[k.replace('r32_turn',model)] for model in ('r8_turn','r8_stop_climb')]
        better=all(float(t[m])<float(r[m]) for m in ['all_local_rms_px','geometry_path_rms_px'])
        w.writerow([k,survey[k]['solver_success'],round(d[0],6),round(d[-1],6),d[-1]>d[0],all(a<b for a,b in zip(d,d[1:])),better])
