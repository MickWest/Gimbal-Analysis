"""Summarize the measured display patch. No target or camera model is fitted."""
from pathlib import Path
import csv
from statistics import median
from math import atan, radians

rows=list(csv.DictReader(open('data/gimbal_blob.csv')))
assert [int(r['frame']) for r in rows if r['failed']=='True']==list(range(371,375))
good=[r for r in rows if r['failed']=='False']
assert len(good)==1025
Path('out').mkdir(exist_ok=True)
def med(group,k):
    return round(median(float(r[k]) for r in group),4)
with open('out/shape.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('first last polarity count major_px minor_px median_axis_ratio area_px near_limit_fraction max_extent_px'.split())
    # Same late windows as the earlier check, with all retained frames from each polarity for context.
    for a,b in [(2,370),(375,1030),(385,715),(730,815),(890,980),(1004,1030)]:
        part=[r for r in good if a<=int(r['frame'])<=b]
        assert len(part)==b-a+1
        ratio=median(float(r['L50_major_px'])/float(r['L50_minor_px']) for r in part)
        line=[a,b,part[0]['polarity'],len(part),med(part,'L50_major_px'),med(part,'L50_minor_px'),
              round(ratio,4),med(part,'L50_area_px'),med(part,'clipped_fraction'),med(part,'L50_feret_px')]
        print(*line)
        w.writerow(line)
for nm in [6,8,30,32]:
    span=2*atan(5/(nm*1852))/(radians(.35)/428)
    print('10 m at',nm,'NM projects to',round(span,2),'display pixels')
