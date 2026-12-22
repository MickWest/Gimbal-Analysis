"""Re-run the tests in Claims/. --media also replays the video-based measurements."""
import hashlib,subprocess,sys
if not __debug__ or set(sys.argv[1:])-{"--media","--studies","--calibration-sources"}:
    raise SystemExit("Use normal Python with --media, --studies or --calibration-sources as needed.")
from pathlib import Path
def run(name,*args):
    print(name,*args,flush=True)
    subprocess.run([sys.executable,'scripts/'+name+'.py',*args],check=True)
def compare(*files):
    for file in files:
        ref=Path('source' if file=='alignment.json' else 'data')/file
        assert ref.read_bytes()==(Path('out')/file).read_bytes(),file
        print('MATCH',file)
# Only cataloged demonstrations can be absent in the saved-data check.
import json
movies={path.removeprefix("Claims/"):item["sha256"]
        for item in json.loads(Path("../Media/manifest.json").read_bytes())["assets"]
        for path in item["paths"] if path.startswith("Claims/") and path.endswith(".mp4")}
missing=set()
def manifest(file):
    for r in Path(file).read_text().splitlines():
        sha,p=r.split('  ',1)
        path=Path(p)
        if p in movies:
            assert movies[p]==sha,p
            if "--media" not in sys.argv and not path.exists() and not path.is_symlink():
                missing.add(p)
                continue
        if path.is_symlink() or not path.is_file():
            raise SystemExit("Missing or invalid input "+p+" (see Reproduce.md)")
        assert sha==hashlib.sha256(path.read_bytes()).hexdigest(),p
for file in ['source/three-fit-results.sha256','source/arms-results.sha256','source/calibration-results.sha256','source/red-results.sha256','source/jet-results.sha256','source/straight-results.sha256','source/threeway-results.sha256','source/figure6-results.sha256','source/timing-results.sha256','source/panorama-results.sha256','source/bank-results.sha256','source/pivot-results.sha256','source/files.sha256']:manifest(file)
if missing:
    print("Optional demonstration videos absent:",len(missing))
run("figure_samples")
for s in ['check','windows','size_path','survey','pod','rivals','timeline','range_check','aspect','shape']:run(s)
compare('checks.json','windows.csv','size_path.csv','turns.csv','cone.csv','rivals.json','timeline.svg','range_check.csv','aspect.csv','shape.csv')
if '--media' in sys.argv:
    manifest('source/inputs.sha256')
    run('stills')
    manifest('source/red-line.sha256')
    run('redline')
    compare('red-native.csv','red-direct.csv','red-edit.csv','red-summary.json')
    run('straight_measure')
    compare('straight-centroids.csv','straight-flow.csv')
    run('straight')
    compare('straight-paths.csv','straight-diagnostics.csv','straight-fit.json','straight-search.csv')
    run('threeway')
    compare('threeway.csv','threeway-changes.csv','threeway-correlation.csv')
    run('frame900')
    compare('frame900-edit.csv','frame900-native.csv')
    run('frame_timing')
    compare('timing-frames.csv','timing-offset.csv','timing-sensitivity.csv')
    run('panorama_rise')
    compare(*['panorama-'+k+'.csv' for k in ('copies','edit','native','trends','thresholds','clouds','holdout')])
    run('bank_rise')
    compare('bank-rise.csv')
    run('cloud_parallax')
    compare('cloud-parallax.csv','cloud-parallax-checks.csv')
    run('check_bank_movie','data')
    run('pivot')
    compare('pivot.csv','pivot-intervals.csv')
    run('check_pivot_movie','data')
    run('rise_control')
    compare('rise-control.csv')
    run('rise_stress')
    compare('rise-lengths.csv','rise-backward.csv','rise-crossings.csv','rise-excess.csv','rise-ramp.csv')
    run('three_fit')
    compare(*['three-'+n+'.csv' for n in ('frames','fits','endpoints','timeline','paths','onsets',
                                        'robust','film','layers','omitted','patches','cumulative')])
    manifest('source/arms-inputs.sha256')
    run('arms')
    compare('arms-video.csv','arms-summary.csv','arms-turn.csv')
    run('bar_calibration')
    compare(*['cal-'+n+'.csv' for n in ('integrals','changes','fits','bounds','clock','variants')])
    run('bar_noise')
    compare('cal-noise.csv')
    run('bar_consequences')
    compare('cal-gimbal.csv','cal-ocean.csv','cal-full.csv')
    run('coryat')
    compare(*['coryat-'+k+'.csv' for k in ('controls','exact','fit','paths','sources','variations','vectors')])
    run('jetvideo')
    compare('jet-crops.csv','jet-prior.csv','jet-video.csv')
    run('jet')
    compare(*['jet-'+k+'.csv' for k in ('levels','forecast','global','climbs','crop-test','sensitivity','timeline','stress')])
    for s in ['media','border','edited','selection','masks','shifts']:run(s)
    run('shifts','--opencv')
    run('asymmetry')
    compare('asymmetry.csv')
    run('outline5')
    run('phase5')
    run('phase5','--alternate')
    run('phase5','--cylinder')
    compare('alternate5.csv','cylinder5.csv')
    run('ratio5')
    compare('ratio5.csv')
    run('tips5')
    run('paired5')
    run('controls5')
    with Path('out/strip.csv').open('wb') as out:
        subprocess.run([sys.executable,'scripts/strip.py'],check=True,stdout=out)
    compare('outline5.csv','resample5.csv','phase5.csv','strip.csv','tips5.csv','paired5.csv','flow5.csv','area5.csv')
    run('graves_sources')
    run('graves_frame')
    compare('graves-frame.csv','graves-archive.csv')
    compare('alignment.json','border.csv','edited.csv','selection.csv','alternatives.csv','masks.csv','shifts.csv','shifts_cv.csv')
if '--calibration-sources' in sys.argv:
    manifest('source/calibration-gofast.sha256')
    run('bar_calibration','--export')
    compare('cal-gofast.csv')
    run('bar_ocean')
    compare('cal-pairs.csv')
if '--studies' in sys.argv:
    run('replicate')
    compare('replication.json')
