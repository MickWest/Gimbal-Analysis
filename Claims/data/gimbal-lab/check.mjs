// Recompute the published comparisons from an unpacked Sitrec release, without a browser.
// node check.mjs /path/to/Sitrec2-2.227.0
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import {resolve} from "node:path";
import {gunzipSync} from "node:zlib";
import assert from "node:assert/strict";

if (!process.argv[2]) throw Error("Pass the path to an unpacked Sitrec 2.227.0 source tree");
const root = resolve(process.argv[2], "src/gimbalLab");
const hashes = JSON.parse(readFileSync(new URL("./inputs.json", import.meta.url)));
function checked(name) {
    const file = readFileSync(resolve(root, name));
    assert.equal(createHash("sha256").update(file).digest("hex"), hashes[name], name);
    return file;
}
// Flight is a standalone ES module. Require the reviewed bytes before importing.
const {trajectoryModel,targetSpeed} = await import("data:text/javascript;base64," + checked("Flight.js").toString("base64"));
const d = JSON.parse(gunzipSync(checked("data/Scene.bin")));
const buf = gunzipSync(checked("data/Clouds.bin"));
assert.equal(buf.length, 4 + 1024 * 80 * 760);
const scale = buf.readFloatLE();
d.density = new Float32Array(buf.length - 4);
for (let i=0; i<d.density.length; ++i) d.density[i] = scale * (buf[i+4]/255)**2;
const model = trajectoryModel(d);
// Record the matches accepted by the calm run in a separate pass, then use
// the unmodified model for both scores on those indices. Check all counts.
const tracedSource = checked("Flight.js").toString()
   .replace("for (const [i, k, x, y, px, py] of D.matches) {",
       "let index=-1; for (const [i, k, x, y, px, py] of D.matches) { ++index;")
   .replace("total += (wx / count", "D.accept.push(index); total += (wx / count");
const traced = await import("data:text/javascript;base64," + Buffer.from(tracedSource).toString("base64"));
function commonScores(p,calm,calmFlow) {
    const accept=[];
    const monitor=traced.trajectoryModel({...d,accept});
    const a=monitor.volumeScore(calm,monitor.flight(calm));
    assert.deepEqual(a,calmFlow);
    assert.equal(accept.length,a.n);
    const restricted=trajectoryModel({...d,matches:accept.map(i=>d.matches[i])});
    const wind=restricted.volumeScore(p,restricted.flight(p));
    assert.deepEqual(restricted.volumeScore(calm,restricted.flight(calm)),a);
    assert.equal(wind.n,a.n);
    return wind.rms;
}
const round = x => +x.toFixed(5);
const duration = d.frame.at(-1)[0];
const profile = {
    frames: d.frame.length, duration: round(duration), matches: d.matches.length,
    cloudKnots: round(d.cloud[0]), cloudFrom: round(d.cloud[1]),
    driftMetres: round(duration*d.cloud[0]*1852/3600),
    jetKnots: round(d.jet[0]), jetFrom: round(d.jet[1]),
};
const results = [];
for (const path of ["Level50","Turn50"]) {
    const start = d.paths[path][0];
    const ft = (Math.hypot(start[0],start[1],start[2]+d.C)-d.R)/0.3048;
    for (const aim of ["sweep","follow","bumps"]) {
        const p = {...model.defaults, path, aim};
        const flight = model.flight(p);
        const states = d.frame.map((_,i) => model.pose(i, p, flight));
        const flow = model.volumeScore(p,flight);
        const score = model.score(p,flight);
        assert.equal(flow.n,d.matches.length);
        const calm = {...p, cloud:0};
        const calmFlow = model.volumeScore(calm,model.flight(calm));
        const at = i => states[i].down;
        results.push({path, aim, startFeet: round(ft),
            airKnots: round(targetSpeed(d,path,0).tas),
            groundKnots: [0,1030].map(i => round(targetSpeed(d,path,i).gs)),
            nose: [0,1030].map(i=>round(states[i].heading)),
            bearing: [0,1030].map(i=>round(states[i].heading+states[i].az)),
            downAt0_600_1030: [0,600,1030].map(i=>round(at(i))),
            targetRmsSweepOnly: aim==="sweep" ? round(score.target) : null,
            volumeRms: round(flow.rms), n: flow.n, calmRms: round(calmFlow.rms), calmN: calmFlow.n,
            windRmsOnCalmSubset: round(commonScores(p,calm,calmFlow)), azHalfAndSixTenths: score.counts});
    }
}
console.log(JSON.stringify({profile,results},null,2));
