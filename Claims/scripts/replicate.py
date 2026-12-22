"""Run the four study programs in a fresh isolated scratch folder."""
import subprocess as sp, tempfile, sys, os, shutil, json, hashlib
from pathlib import Path
root=Path.cwd()
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
video=root.parent/'Studies/Katana/source/GIMBAL.wmv'
ib=Path(os.environ.get('IB6830_ROOT','local/IB6830')).expanduser().resolve()
if not ib.is_dir():
    raise SystemExit('Set IB6830_ROOT to the downloaded IB6830 study. See Reproduce.md')
for line in Path('source/inputs.sha256').read_text().splitlines():
    expected,file=line.split('  ',1)
    if file in ('local/GIMBAL.wmv','local/Gimbal_LoS_main.py','local/Data_Banking-Az-nFov'):
        src=video if file=='local/GIMBAL.wmv' else Path(file)
        if digest(src)!=expected: raise SystemExit('Changed input '+file)
out=root/'out'
out.mkdir(exist_ok=True)
results={}
with tempfile.TemporaryDirectory(dir=out) as tmp:
    w=Path(tmp)
    studies=root.parent/'Studies'
    for folder in ('axis','track','katana/source'):
        (w/folder).mkdir(parents=True)
    shutil.copyfile(studies/'Rotation/scripts/measure.py',w/'axis/measure.py')
    shutil.copyfile(studies/'Reconstruction/timing/scripts/model.py',w/'track/model.py')
    shutil.copytree(studies/'Katana/scripts',w/'katana/scripts',
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copyfile(studies/'Katana/source/azimuth.csv',w/'katana/source/azimuth.csv')
    for row in Path('source/ib-files.sha256').read_text().splitlines():
        expected,filename=row.split('  ',1)
        rel=Path(filename).relative_to('local/IB6830')
        if '..' in rel.parts or not (ib/rel).resolve().is_relative_to(ib):
            raise ValueError(filename)
        data=(ib/rel).read_bytes()
        if hashlib.sha256(data).hexdigest()!=expected:
            raise SystemExit('Changed IB6830 input '+str(rel))
        dest=w/'size'/rel
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_bytes(data)
    shutil.copyfile(video,w/'katana/source/GIMBAL.wmv')
    def run(folder,*cmd):
        print(folder,cmd[0],flush=True)
        env=dict(os.environ,MPLBACKEND='Agg',MPLCONFIGDIR=tmp,XDG_CACHE_HOME=tmp)
        sp.run([sys.executable,*cmd],cwd=w/folder,env=env,stdout=sp.DEVNULL,check=True)
    def compare(folder,*names):
        for name in names:
            path=w/folder/(name+'.csv')
            same=digest(path)==digest(root/'data'/path.name)
            results[path.name]=dict(sha256=digest(path),byte_equal=same)
            print(path.name,'MATCH' if same else 'DIFFERENT',flush=True)
            if not same:shutil.copy(path,out/path.name)
    run('axis','measure.py','--video',video,'--out','results')
    compare('axis/results','axis')
    run('track','model.py','--inputs',root/'local','--out','results')
    compare('track/results','model')
    (w/'size/results').mkdir()
    run('size','scripts/frames_from_navair.py','--video',video,'--out','frames')
    run('size','scripts/gimbal_blob.py','--frames','frames')
    compare('size/results','gimbal_blob')
    run('katana/scripts','-c',"""
from extract import ROOT,extract,match_clouds
from analyze import analyze
from orientation import run
from streaks import run as streaks
out=ROOT/'out'
out.mkdir()
frames,_,_,_=extract(out)
match_clouds([frames[0]]*2+frames[:-2],out,'padded_')
analyze(out,out)
run(out,out,frames)
streaks(out,out,frames)
""")
    compare('katana/out','matches','display','orientation_paths','streaks')
(out/'replication.json').write_text(json.dumps(results,indent=2)+'\n')
if not all(r['byte_equal'] for r in results.values()):raise SystemExit('See out/replication.json')
