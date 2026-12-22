"""Compare a resolved, fixed projected area with measured contrast regions by polarity."""
import csv,math,statistics as st
from pathlib import Path
def table(name):return list(csv.DictReader(open('data/'+name+'.csv')))
times=table('figure6-height')
dist=[float(t['horizontal_nm'])/math.cos(math.radians(float(t['model_elevation_deg']))) for t in times]
def area(n,offset):
    t=(int(n)+offset-1)/10
    i=max(0,min(len(dist)-2,math.floor(t)))
    d=dist[i]+(dist[i+1]-dist[i])*(t-i)
    return 1/d**2
Path('out').mkdir(exist_ok=True)
with open('out/size_path.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('mode n offset first last expected_area_pct measured_half_pct measured_tenth_pct'.split())
    for mode in ('white-hot','black-hot'):
        good=[r for r in table('gimbal_blob') if r['polarity']==mode and r['failed']=='False']
        for n in [15,30,50]:
            def pct(fn):
                a,b=(st.median(fn(row) for row in window) for window in [good[:n],good[-n:]])
                return round(100*(b/a-1),4)
            for offset in [1,3]:
                w.writerow([mode,n,offset,good[0]['frame'],good[-1]['frame'],pct(lambda r:area(r['frame'],offset)),
                            pct(lambda r:float(r['L50_area_px'])),pct(lambda r:float(r['L10_area_px']))])
