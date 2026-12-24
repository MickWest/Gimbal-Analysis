// Run node display.mjs /path/to/Sitrec2-2.227.0 from this folder.
// Compare numerical display values, not the outlines of glyphs or their refresh phase.
import {readFileSync as read} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
const at = name => read(new URL(name, import.meta.url), 'utf8');
const hashes = JSON.parse(at('inputs.json'));
function load(name) {
    const data = read(resolve(process.argv[2], 'src/gimbalLab', name));
    assert.equal(createHash('sha256').update(data).digest('hex'), hashes[name]);
    return data;
}
const {trajectoryModel} = await import('data:text/javascript;base64,'+load('Flight.js').toString('base64'));
const d = JSON.parse(gunzipSync(load('data/Scene.bin')));
const m = trajectoryModel(d);
const air = JSON.parse(at('../../../Studies/Reconstruction/survey/code/data/control_validation/airdata_hud_verified.json')).rows;
const bars = at('../arms-video.csv').trim().split(/\r?\n/).slice(1)
    .filter(r=>r.startsWith('GIMBAL,')).map(r=>r.split(',').map(Number));
assert.equal(air.length,1031);
assert.equal(bars.length,1031);
const samples = new Map(d.azimuth);
const round = x=>+x.toFixed(5);
const rms = a=>Math.sqrt(a.reduce((sum,x)=>sum+x*x,0)/a.length);
const span = a=>[Math.min(...a),Math.max(...a)].map(round);
function compare(path,aim) {
    const p = {...m.defaults, path, aim}, f = m.flight(p);
    const poses = air.map((_,i)=>m.pose(i,p,f));
    const mismatches=[], diff=[], bar=[], digitChecks={};
    for (const key of ['airspeed','mach','altitude']) digitChecks[key]={equal:0,ambiguous:0,offOnClear:0};
    let all=0, downTwo=0;
    for (const [i,s] of poses.entries()) {
        assert.equal(air[i].frame,i);
        assert.equal(bars[i][2],i);
        if (bars[i][4]) bar.push(s.bank-bars[i][5]);
        // CloudLab.js hudReadout at 25,000 ft and CNodeATFLIRUI.js formatting in 2.227.0.
        const mach = (d.frame[i][1]*1852/3600)/Math.sqrt(1.4*287.05*246.19153485);
        const qc = 375.845*((1+0.2*mach*mach)**3.5-1);
        const cas = 340.294*Math.sqrt(5*((1+qc/1013.25)**(2/7)-1))*3600/1852;
        const digits={airspeed:+cas.toFixed(0),mach:+mach.toFixed(2),altitude:p.alt+10};
        let ok = Math.floor(0.49999+s.down)===2;
        if (ok) downTwo++;
        for (const [key,x] of Object.entries(digits)) {
            const a=air[i][key], b=digitChecks[key];
            if (a.candidate_values.length>1) b.ambiguous++;
            if (a.value===x) b.equal++;
            else { ok=false; if (a.candidate_values.length===1) b.offOnClear++; }
        }
        if (samples.has(i)) {
            const az = Math.sign(s.az)*Math.floor(0.499999+Math.abs(s.az));
            const ref=samples.get(i);
            diff.push(Math.abs(ref-s.az));
            if (az!==ref) mismatches.push({frame:i,video:ref,model:round(s.az),rounded:az});
            else if (ok) all++;
        }
    }
    return {path,aim,frames:poses.length,digitChecks,downTwo,azSamples:diff.length,
        allFiveAtSamples:all,azMaxAbs:round(Math.max(...diff)),azMismatches:mismatches,
        barsAccepted:bar.length,bankRmsDeg:round(rms(bar)),bankErrorDeg:span(bar),
        depressionDeg:span(poses.map(s=>s.down)),pitchDeg:span(poses.map(s=>s.pitch)),
        rollDegAtStart:round(poses[0].angle*180/Math.PI),
        bankDegAtStart:round(poses[0].bank),speedTrueKt:span(d.frame.map(r=>r[1])),
        observerEndEastNorthM:[f.at(-1).e,f.at(-1).n].map(round),
        targetRangeNM:span(poses.map(s=>s.range/1852)),
        targetErrorPx:round(rms(poses.map(s=>m.project(s,p).error)))};
}
const movie=compare('Turn50','bumps');
movie.byOptics=['standard','jax','era5','straight'].map(optics=>{
    const p={...m.defaults,path:'Turn50',aim:'bumps',optics}, f=m.flight(p);
    const downs=air.map((_,i)=>m.pose(i,p,f).down);
    return {optics,downDeg:span(downs),roundsToTwo:downs.filter(x=>Math.floor(x+.49999)===2).length};
});
console.log(JSON.stringify([movie,compare('Turn50','sweep'),compare('Level50','follow')],null,2));
