// Run from Claims with Node and jsdom. No browser, video decoding or network.
const {JSDOM,VirtualConsole}=require('jsdom');
const {readFileSync,existsSync}=require('node:fs');
const {pathToFileURL,fileURLToPath}=require('node:url');
const assert=require('node:assert/strict');
const errors=[],vc=new VirtualConsole();
vc.on('jsdomError',e=>errors.push(e.message));
const {window:w}=new JSDOM(readFileSync('Reader.html','utf8'),{
  url:pathToFileURL('Reader.html').href+'#C38',runScripts:'outside-only',virtualConsole:vc
});
w.HTMLMediaElement.prototype.pause=()=>{};
const doc=w.document,el=id=>doc.getElementById(id),all=q=>Array.from(doc.querySelectorAll(q));
for(const script of all("script"))w.eval(script.textContent);
assert.match(el("tag").textContent,/^C38 /);
assert.equal(all("#list button").length,94);
const files=new Set(), seen=new Set();
for(const b of all("#list button")){
  b.click();
  seen.add(b.dataset.id);
  assert.equal(w.location.hash,'#'+b.dataset.id);
  assert.ok(el('title').textContent && el('check').textContent);
  assert.ok(all("#references a").length && all("#passage-list section").length);
  assert.equal(all('#list [aria-current=true]').length,1);
  assert.ok(all("#slides a").length>0);
  for(const a of all("#slides a")){
    assert.match(a.href,/^https:\/\/www\.youtube\.com\/watch\?v=hk_cuDp3pY4&t=\d+s$/);
    const value=Number(new URL(a.href).searchParams.get("t").slice(0,-1));
    const [min,sec]=a.textContent.split(":").map(Number);
    assert.equal(min*60+sec,value);
  }
  for(const button of all("#slides button")){
    button.click();
    assert.equal(el("player").open,true);
  }
  for(const a of all("a[href]")){
    const url=new URL(a.href);
    if(url.protocol!=="file:")continue;
    const path=fileURLToPath(url);
    files.add(path);
    assert.ok(existsSync(path),a.href);
  }
}
assert.equal(seen.size,94);
assert.equal(el("count").textContent,"94 of 94 entries");
assert.equal(all("template").filter(t=>t.content.querySelector('a[href^="Outcomes.md"]')).length,13);
function change(id,value,type){el(id).value=value;el(id).dispatchEvent(new w.Event(type))}
change("q","C38","input");assert.equal(all("#list button").length,1);
change("q","no matches for this 0123456789","input");assert.equal(el("article").hidden,true);
el("clear").click();assert.equal(all("#list button").length,94);
change("category","Track","change");
assert.ok(all("#list button").length>1 && all("#list button").length<94);
all("#list button")[0].click();
el("forward").click();assert.equal(w.location.hash,'#'+all("#list button")[1].dataset.id);
el("back").click();assert.equal(el("back").disabled,true);
assert.deepEqual(errors,[]);
console.log("Checked all 94 presentation entries, source links, slide times, search and subject controls.");
