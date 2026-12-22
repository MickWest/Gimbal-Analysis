"""Build a dependency-free slider view of the bin inequalities."""
import json
import numpy as np
from bar_calibration import names,D,FT,FPS,ix,platform,norm,load,O

def package():
    q=load('cal-integrals');speed=load('cal-gofast')
    entries=[]
    for name in names:
        d=q[q['video']==name]; obj={}
        for key in ['angle527','angle700','time']:
            if key=='time':
                s=ix/FPS
            elif name=='GIMBAL':
                s=np.r_[0.,np.cumsum(norm(np.diff(platform(ix),axis=0)))]*D/FT
            else:s=np.cumsum(speed['step_m_'+key[-3:]])*D/FT
            obj[key]=[d[key].round(8).tolist(),s.round(8).tolist()]
        obj['a']=np.where(d['clean_ft']>0,d['clean_ft']-25000,-100).tolist()
        obj['q']=np.flatnonzero(d['refresh']).tolist()
        obj['b']=d['offset'].tolist()
        entries.append(obj)
    return json.dumps(entries,separators=(',',':'))

page="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Horizon bars and altitude • Gimbal and Go Fast</title>
<style>
*{box-sizing:border-box}body{background:#f8fafb;color:#132f45;font:16px/1.48 system-ui;margin:0 auto;padding:3vh 4vw 5vh;max-width:1270px}
h1{letter-spacing:-.035em;line-height:1.12;font-size:clamp(27px,4vw,42px);margin:4px 0 12px}h2{font-size:18px;margin:0}
p{margin:.45em 0;color:#476074}header{margin-bottom:22px}small{letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:#007363}
.controls{display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:22px;align-items:center}label{display:block;font-size:14px;font-weight:600}
select,button{font:inherit;color:#143d55;background:white;border:1px solid #b0c3d1;border-radius:6px;padding:.48em .68em}
select{width:100%;display:block;margin-top:.6em}button{cursor:pointer;font-size:14px;font-weight:600}button:hover{background:#eaf4f5}
input{display:block;width:99%;margin:14px 0 5px;accent-color:#007563}output{float:right;font-variant-numeric:tabular-nums;color:#006559}
.strip{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 10px}.legend{display:flex;gap:1.3em;flex-wrap:wrap;font-size:14px;margin:1.1em 0 .8em}
section{background:white;border-radius:10px;padding:16px 2.1% 10px;margin:.7em 0;border:1px solid #d1dfe6}
.row{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}.row span{font-size:14px;font-weight:600;color:#425c70}
svg{width:100%;display:block;touch-action:pan-y}section p{font-size:14px;font-variant-numeric:tabular-nums;margin:0 0 .4em}
#why{font-size:14px}a{color:#0b5772}footer{font-size:14px}details{margin-top:.8em}summary{cursor:pointer;font-weight:650}
@media(max-width:760px){.controls{grid-template-columns:1fr;gap:13px}section{padding:10px}.scroll{overflow:auto}svg{min-width:635px}}
</style>
<header><small>Gimbal &nbsp; / &nbsp; Go Fast &nbsp; • &nbsp; WMV measurements</small>
<h1>Can one scale explain both altimeters?</h1>
<p>The blue steps show the digits on screen. The shaded band is the ten-foot interval that could produce each reading. See whether a single conversion keeps the integrated path inside both bands.</p></header>
<div class="controls"><label>Conversion model<select id="law">
<option value="angle527">Flight path · Go Fast 0.527° scene</option>
<option value="angle700">Flight path · Go Fast 0.700° scene</option>
<option value="time">Vertical speed · integrate over time</option>
</select></label>
<label>Scale <output id="scaleval"></output><input type="range" id="scale" min="0" max="600" step="1" value="79"></label>
<label>Bar reading at level flight <output id="biasval"></output><input type="range" id="bias" min="-100" max="100" step="1" value="0"></label></div>
<div class="strip"><button id="noise">Joint fit with 1 ft scatter</button><button id="force">Force Go Fast to gain 10 ft</button><button id="flat">Zero scale</button><button id="center">Reset bar zero</button></div>
<p id="why"></p>
<div class="legend"><b style="color:#2458b0">━ Altitude display</b><b style="color:#007463">━ Integrated bar estimate</b><b style="color:#bd4122">● Outside the band at refresh</b></div>
<div id="movies"></div>
<footer>Move across a plot to inspect a frame. The videos are separate recordings. Heights on the axes are relative to 25,000 ft.
<details><summary>How the comparison works</summary><p>Each input is the centered bar offset measured in the WMV, positive when the bar is above the circle. The flight-path model integrates the negative offset times horizontal distance and a common angle scale. The vertical-speed model uses elapsed seconds. The Go Fast options use two reconstructed ground-speed histories. Gimbal uses the same observer path in both cases.</p>
<p>Each starting height floats independently to minimize the largest distance from the centers of that clip’s bins. The required extra tolerance is the smallest widening of each band needed for all 171 sampled updates. A zero scale places the track right on the shared boundary and cannot explain switches. The 1 ft option uses the fitted gain from a rounding model with assumed Gaussian scatter, then centers the path as above. Neither preset is a verified calibration.</p></details>
<p><a href="BarCalibration.md">Analysis and limitations</a> · <a href="data/cal-integrals.csv">Frame data</a> · <a href="data/BarCalibration.png">Static graph</a></p></footer>
<script>
const movies=DATAHERE, by=id=>document.getElementById(id),law=by('law'),scale=by('scale'),bias=by('bias');
function solve(m,key,k,z){
 const [I,L]=m[key],raw=I.map((v,i)=>k*(v+z*L[i])),res=m.q.map(i=>m.a[i]-raw[i]);
 const lo=Math.min(...res),hi=Math.max(...res),start=(lo+hi)/2;
 return {raw,H:raw.map(y=>y+start),extra:Math.max(0,(hi-lo)/2-5),start};
}
function signed(x){return (x>0?'+':'')+x.toFixed(2)}
function draw(){
 const key=law.value, clock=key==='time',k=+scale.value/(clock?1000:10000),z=+bias.value/100;
 by('scaleval').textContent=k.toFixed(clock?3:4)+(clock?' ft/s per px':'° per px');by('biasval').textContent=signed(z)+' px';
 by('why').textContent=k===0?'At zero scale, both paths sit exactly on the shared threshold. No switches can be generated.':'The starting altitude is chosen separately for each video to minimize the worst discrepancy. Extra tolerance is measured beyond rounding.';
 const root=by('movies');root.innerHTML='';
 movies.forEach((m,j)=>{
  const {raw,H,extra,start}=solve(m,key,k,z),bot=Math.min(-6,Math.floor(Math.min(...H))-1),top=Math.max(16,Math.ceil(Math.max(...H))+1);
  const X=i=>54+i*948/1030,Y=h=>12+155*(top-h)/(top-bot);
  let svg='',str='';
  const path=(pts,color,w,extra='')=>'<path d="M'+pts.join(' L')+'" fill="none" stroke="'+color+'" stroke-width="'+w+'" '+extra+'/>';
  for(let r=0;r<m.q.length;r++){
    let i=m.q[r],a=m.a[i],x=X(r?i:0),end=X(m.q[r+1]??1030);
    svg+='<rect x="'+x+'" y="'+Y(a+5)+'" width="'+(end-x+0.15)+'" height="'+(Y(a-5)-Y(a+5))+'" fill="#e3edfc"/>';
    str+=(r?' L':'M')+x+' '+Y(a)+' L'+end+' '+Y(a);
  }
  const step=(top-bot)>42?10:5;
  for(let h=Math.ceil(bot/step)*step;h<=top;h+=step)svg+=path([[54,Y(h)],[1002,Y(h)]],'#c2d3df',.7)+'<text x="43" y="'+(Y(h)+4)+'" text-anchor="end">'+h+'</text>';
  for(let r of [1,200,400,600,800,1000])svg+='<text x="'+X(r-1)+'" y="188" text-anchor="middle">'+r+'</text>';
  svg+='<path d="'+str+'" fill="none" stroke="#2458b0" stroke-width="1.6"/>'+path(H.map((v,i)=>[X(i),Y(v)]),'#007463',2.8);
  for(let i of m.q)if(Math.abs(m.a[i]-H[i])>5.0000001)svg+='<circle r="2.7" fill="#bd4122" cx="'+X(i)+'" cy="'+Y(H[i])+'"/>';
  const section=document.createElement('section');
  section.innerHTML='<div class="row"><h2>'+(j?'Go Fast':'Gimbal')+'</h2><span>Net change '+signed(raw[1030])+' ft &nbsp; • &nbsp; Extra tolerance '+extra.toFixed(2)+' ft</span></div><div class="scroll"><svg viewBox="0 0 1030 199" fill="#476074" font-size="13" aria-label="Altitude versus frame">'+svg+'<line stroke="#995922" y1="10" y2="168" stroke-dasharray="3,3"/></svg></div><p></p>';
  root.appendChild(section);
  const plot=section.querySelector('svg'),cursor=section.querySelector('line');
  function move(i){cursor.setAttribute('x1',X(i));cursor.setAttribute('x2',X(i));section.querySelector('p').textContent='Frame '+(i+1)+'   •   Bar '+signed(m.b[i])+' px   •   Display '+(m.a[i]<0?'mixed fields':(25000+m.a[i])+' ft')+'   •   Estimate '+(25000+H[i]).toFixed(2)+' ft'}
  move(j?732-1:915-1);
  plot.onpointermove=e=>{const r=plot.getBoundingClientRect();move(Math.max(0,Math.min(1030,Math.round(((e.clientX-r.left)*1030/r.width-54)*1030/948))))};
 });
}
function preset(which){bias.value=0;scale.value=which==='flat'?0:Math.round((law.value==='time'?1000:10000)*(which==='force'?10/movies[1][law.value][0][1030]:GAINS[law.value]));draw()}
law.onchange=()=>preset('noise');scale.oninput=bias.oninput=draw;
for(const id of ['noise','force','flat'])by(id).onclick=()=>preset(id);
by('center').onclick=()=>{bias.value=0;draw()};preset('noise');
</script></html>"""
if __name__=='__main__':
    table=load('cal-noise')
    gains={r['model']:r['gain'] for r in table if r['videos']=='GIMBAL+GOFAST' and r['sigma_ft']==1.}
    (O/'BarCalibration.html').write_text(page.replace('DATAHERE',package()).replace('GAINS',json.dumps(gains)))
