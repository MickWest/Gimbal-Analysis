"""Separate changing range from changing angle. Endpoints are conditional model values."""
import csv,math
from pathlib import Path
def read(name):return list(csv.DictReader(open('data/'+name+'.csv')))
height={int(r['frame'])-1:r for r in read('figure6-height')}
tab=read('orientation_paths')
def point(d,el):return 6076.12*d*math.tan(math.radians(el))
Path('out').mkdir(exist_ok=True)
with open('out/windows.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('start_zero end_zero law start_horizontal_nm end_horizontal_nm delta_el_deg gain_ft locked_angle_gain_ft angle_contribution_ft paper_gain_ft'.split())
    for a,b in ((0,1030),(820,940),(860,920),(920,1030),(860,1030)):
        for law in ('additive','projected'):
            angle={int(r['frame']):-2-.35/428*float(r['y_px']) for r in tab if r['method']==law}
            x,y=[float(height[i]['horizontal_nm']) for i in (a,b)]
            start=point(x,angle[a])
            change=point(y,angle[b])-start
            locked=point(y,angle[a])-start
            paper=float(height[b]['model_gain_ft'])-float(height[a]['model_gain_ft'])
            w.writerow([a,b,law,*[round(v,7) for v in (x,y,angle[b]-angle[a],change,locked,change-locked,paper)]])
