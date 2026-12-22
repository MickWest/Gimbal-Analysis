"""Draw the observed image angle and the model's velocity components on the same labels."""
from pathlib import Path
import csv,json
out=Path('out')
out.mkdir(exist_ok=True)
def rows(k):return list(csv.DictReader(open('data/'+k+'.csv')))
axis=rows('axis')
model=rows('model')
checks=json.loads(Path('data/checks.json').read_text())
events=checks['Axis']['late']
speed=checks['Track']['timing']
x=lambda f:100+(f-680)*2.85
svg=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 677" role="img" aria-labelledby="title desc">
<title id="title">Rotation and reversal use different clocks</title>
<desc id="desc">The ground component changes sign at 771. The third tilt crosses halfway at 891 and the window for the speed at that label is centered on 931. Air motion along the line reverses at 941.</desc>
<rect width="1160" height="677" fill="#faf9f5"/><g font-family="Helvetica,Arial,sans-serif" fill="#183b49">''']
ink='#183b49'
teal='#00675e'
clay='#a24726'
muted='#46636c'
def text(x,y,s,size=17,color=ink,anchor='start',weight=400):
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{s}</text>')
def line(x1,y1,x2,y2,color='#ccd7d6',w=1,dash='none'):
    svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
def curve(data,key,val,y,color):
    series=[(float(r[key]),float(r[val])) for r in data if r[key] and r[val] and 680<=float(r[key])<=1030]
    points=' '.join(f'{x(i):.1f},{y(v):.1f}' for i,v in series)
    svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" points="{points}"/>')
text(40,44,'When does the modeled reversal happen?',31,ink,'start',700)
text(40,76,'Shading marks 10–90% of each image turn. Vertical lines mark changes of sign along the modeled track.',18,muted)
text(100,121,'Observed image angle  /  clockwise degrees',18,ink,'start',700)
text(100,345,'Velocity along track  /  kt',16,ink,'start',700)
for k,ev in enumerate(events,1):
    a,b,c=ev['crossings']
    for lo,hi in [(138,290),(365,540)]:
        svg.append(f'<rect x="{x(a)}" y="{lo}" width="{x(c)-x(a)}" height="{hi-lo}" fill="#f5dfa9"/>')
    text(x(b),311,f'Turn {k} · {b}',16,muted,'middle')
upper=lambda a:202-a*1.12
lower=lambda a:450-a*.48
for scale,marks in [(upper,[50,0,-50]),(lower,[150,75,0,-75,-150])]:
    for m in marks:
        y=scale(m)
        line(x(680),y,x(1030),y,'#92a6a4' if m==0 else '#d7dfdc')
        text(80,y+5,str(m),15,muted,'end')
curve(axis,'paper_label','median5_deg',upper,ink)
for key,color,label in [('ground',teal,'Ground'),('air',clay,'Air')]:
    curve(model,'midpoint',key+'_along_kt',lower,color)
    t=int(speed[key]["along_zero_bracket"][0])
    line(x(t),138,x(t),290,color,1.7,'5 5')
    line(x(t),365,x(t),540,color,1.7,'5 5')
    text(x(t),345,label+' · '+str(t),17,color,'middle',700)
for t in range(700,1030,50):
    text(x(t),563,str(t),16,muted,'middle')
r=speed['air']
start,end=map(int,r['window'])
line(x(start),588,x(end),588,clay,3)
for i in (start,end,r['center']):line(x(i),581,x(i),595,clay,3)
text(x(start)-15,594,'Speed average labeled 891 spans 881–981 and centers on 931',17,clay,'end',700)
text(40,645,'One-based labels with starts provisionally aligned. The lower curves use the 8 NM example. No radar clock is available.',17,muted)
(out/'timeline.svg').write_text('\n'.join(svg+['</g></svg>'])+'\n')
