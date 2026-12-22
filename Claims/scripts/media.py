"""Compare two local presentations and the captions. Python 3, NumPy, FFmpeg."""
from pathlib import Path
import subprocess as sp, numpy as np, re, json
def audio(name):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','local/'+name+'.mp4','-map','0:a:0','-ac','1','-ar','8000','-f','f32le','-']),'<f4')
def cues(name):
    def ms(stamp):
        h,m,s,u = map(int,re.split('[:,]',stamp))
        return ((60*h+m)*60+s)*1000+u
    for block in Path('local/'+name+'.srt').read_text().strip().split('\n\n'):
        n,t,*words=block.splitlines()
        yield (int(n), *map(ms,t.split(' --> ')), words)
a,b = audio('presentation'),audio('Marik1080')
ts=list(range(0,min(len(a),len(b))//8000-1,10))
lags=[]; correls=[]
for t in ts:
    j=t*8000+160
    x=a[j:j+16000]
    y=b[j-160:j+16160]
    l=np.correlate(y,x,'valid').argmax().item()-160
    lags.append(l)
    k=min(80000,len(a)-j,len(b)-j-l)
    correls.append(round(float(np.corrcoef(a[j:j+k],b[j+l:j+l+k])[0,1]),6))
assert list(cues('older'))==list(cues('new'))
import csv
with Path('source/times.csv').open() as stream:
    index = [(int(r['cue']), round(float(r['start_s'])*1000), round(float(r['stop_s'])*1000))
             for r in csv.DictReader(stream)]
assert index == [row[:3] for row in cues('new')]
report=dict(cues=len(list(cues('new'))),sample_rate=8000,block_s=ts,lag_samples=lags,correlation=correls)
print('cues, lag range, blocks, minimum correlation',report['cues'],min(lags),max(lags),len(ts),min(correls))
Path('out').mkdir(exist_ok=True)
Path('out/alignment.json').write_text(json.dumps(report,indent=1)+'\n')
