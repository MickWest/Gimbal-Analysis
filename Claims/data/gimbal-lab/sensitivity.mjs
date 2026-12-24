// Conditional replays using the model and input hashes at tag 2.227.0.
// Keep the original camera sweep, cloud grid and Turn50 target fixed.
// Usage: node sensitivity.mjs /path/to/Sitrec2-2.227.0 > sensitivity.json
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const hashes=JSON.parse(readFileSync(new URL('inputs.json',import.meta.url)));
function checked(name) {
    const data=readFileSync(resolve(process.argv[2],'src/gimbalLab',name));
    assert.equal(createHash('sha256').update(data).digest('hex'),hashes[name]);
    return data;
}
const {trajectoryModel}=await import('data:text/javascript;base64,'+checked('Flight.js').toString('base64'));
const d=JSON.parse(gunzipSync(checked('data/Scene.bin')));
const buf=gunzipSync(checked('data/Clouds.bin'));
const scale=buf.readFloatLE();
d.density=Float32Array.from(buf.subarray(4),x=>scale*(x/255)**2);
const m=trajectoryModel(d), baseline={...m.defaults,path:'Turn50',aim:'sweep'};
const flight=m.flight(baseline);
const rnd=x=>+x.toFixed(6);
const deg=x=>x*180/Math.PI;
const az=(f,i)=>d.frame[i][5]-deg(f[i].heading);
const changes=[];
const offsets=[];
for(const optics of ['jax','straight']) {
    const p={...baseline,optics};
    const lift=(cloud,s)=>s*s*.5*(1/m.radius(p,cloud)-1/d.R);
    offsets.push({optics,layer:Math.round(3100+lift(true,231000)/.3048),
        targetUp:+lift(false,Math.hypot(...d.paths.Turn50[0])).toFixed(2)});
}
// Integrate an illustrative wind change in the observer's east/north plane.
// It grows from zero to +5 kt along the original wind direction.
function rampWind(f) {
    return f.map((g,i)=>{
        const distance=2.5*1852/3600*g.t*g.t/f.at(-1).t;
        const dir=d.jet[1]*Math.PI/180, r=d.C;
        const e=g.e-distance*Math.sin(dir), n=g.n-distance*Math.cos(dir);
        const tilt=[-n/r,e/r,0];
        const a=Math.hypot(e,n)/r, k=a?Math.sin(a)/a:1;
        return {...g,e,n,tilt,pos:[k*e,k*n,r*(Math.cos(a)-1)]};
    });
}
function test(label,params={},edit=null) {
    const p={...baseline,...params};
    // Generate an altered flight, then use the ORIGINAL model as the roll reference.
    let f=edit ? trajectoryModel({...d,frame:d.frame.map(row=>edit([...row]))}).flight(p) : m.flight(p);
    if(label==="windRamp") f=rampWind(f);
    const s=m.score(p,f), flow=m.volumeScore(p,f);
    const errors=d.azimuth.map(([i,x])=>Math.abs(az(f,i)-x));
    const at=i=>({noseChangeDeg:rnd(deg(f[i].heading-flight[i].heading)),
        separationM:rnd(Math.hypot(f[i].e-flight[i].e,f[i].n-flight[i].n))});
    const counts=[.1,.5,.6,.8].map(b=>errors.filter(v=>v<=b+1e-9).length);
    assert.deepEqual(s.counts,counts.slice(1,3));
    changes.push({label,counts,maxAngleErrorDeg:rnd(Math.max(...errors)),frame150:at(150),end:at(1030),
        targetRmsPx:rnd(s.target),flowRmsPx:rnd(flow.rms),rayCount:flow.n});
}
test('baseline');
test('noExtraForce',{force:'off'});
test('priorConstant',{force:'original'});
test('spline',{force:'spline'});
for(const sign of [-1,1]) {
    test('earlyBank'+sign,{},r=>{if(r[0]<5) r[2]+=sign*.1; return r;});
    test('bank'+sign,{bank:sign*.1});
    test('tas'+sign,{speed:sign});
    test('height'+sign,{alt:25000+sign*100});
    test('jetWind'+sign,{jet:d.jet[0]+sign*5});
    test('cloudWind'+sign,{cloud:d.cloud[0]+sign*5});
    test('layer'+sign,{layer:3100+sign*100});
    test('pitch'+sign,{pitch:sign*.5});
}
test('windRamp');
test('straight',{optics:'straight'});
test('jacksonville',{optics:'jax'});
test('era5',{optics:'era5'});
for(const trial of offsets) test(trial.optics+'Shifted',trial);
// With fixed bearing, bank, TAS and starting heading the integrated azimuth
// is affine in a constant q. Intersect all 172 allowed q intervals.
const zero=m.flight({...baseline,force:'off'}), prior=m.flight({...baseline,force:'original'});
const bounds=t=>{
    let lo=-Infinity,hi=Infinity;
    for(const [i,obs] of d.azimuth) {
        const a=az(zero,i)-obs, b=(az(prior,i)-az(zero,i))/.0107;
        assert(b<0);
        lo=Math.max(lo,(t-a)/b);
        hi=Math.min(hi,(-t-a)/b);
    }
    return {lo,hi};
};
let low=0,high=5;
for(let i=0;i<60;i++){
    const mid=(low+high)/2,{lo,hi}=bounds(mid);
    if(lo>hi)low=mid;else high=mid;
}
const q=bounds(high).lo;
test('bestConstant',{},r=>{r[4]=q;return r;});
assert.equal(changes.at(-1).maxAngleErrorDeg,rnd(high));
// For a freely chosen linear q(t), find the least possible PEAK force
// at each tolerance by clipping a square in the (q0,q1) plane.
function interval(t) {
    const endpoint=m.flight(baseline);
    const q0=d.frame[0][4], q1=d.frame.at(-1)[4];
    const limits=[];
    for (const [i,obs] of d.azimuth) {
        const v=az(zero,i), sum=(az(prior,i)-v)/.0107;
        // The released ramp extends back two frames (linearity checked below).
        const right=(az(endpoint,i)-v-q0*sum)/(q1-q0);
        for (const k of [-1,1]) limits.push([k*(sum-right),k*right,t-k*(v-obs)]);
    }
    function feasible(b) {
        let poly=[[-b,-b],[b,-b],[b,b],[-b,b]];
        for(const [x,y,h] of limits){
            const next=[];
            for (let j=0;j<poly.length;j++) {
                const a=poly[j],c=poly[(j+1)%poly.length];
                const s=x*a[0]+y*a[1]-h, r=x*c[0]+y*c[1]-h;
                if(s<=0) next.push(a);
                if((s>0)!==(r>0)) next.push(a.map((z,k)=>z+(c[k]-z)*s/(s-r)));
            }
            poly=next;
            if(!poly.length) break;
        }
        return poly[0];
    }
    let a=0,b=.03;
    if (!feasible(b)) return null;
    for(let k=0;k<50;k++) {
        const mid=(a+b)/2;
        if(feasible(mid)) b=mid;else a=mid;
    }
    const [start,end]=feasible(b);
    test('smallestPeak'+t,{},r=>{r[4]=start+(end-start)*r[0]/d.frame.at(-1)[0];return r;});
    assert(changes.at(-1).maxAngleErrorDeg<=t+.000001);
    return [start,end].map(rnd);
}
const limits=[.5,.6,.8].map(t=>({t,ramp:interval(t)}));
const nearZero=d.azimuth.filter(([,obs])=>Math.abs(obs)<=1)
    .map(([i,obs])=>({i,obs,az:rnd(az(flight,i))}));
const clock=[-3,-1,0,1,3].map(offset=>({offset,inside:d.azimuth.filter(([i,v])=>
    Math.abs(az(flight,Math.min(i+offset,1030))-v)<=.5).length}));
console.log(JSON.stringify({bands:[.1,.5,.6,.8],changes,minimax:{q:rnd(q),worst:rnd(high)},limits,nearZero,clock,offsets},null,2));
