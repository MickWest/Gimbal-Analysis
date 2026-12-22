"""Check AARO's GoFast wind pair at a single place and hour. Python 3.10+, standard library."""
import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import median
import subprocess
import tempfile

from gofast import AARO, DATA, HEIGHTS, EST, compare, polar, read_rows, score, uv, mix

KEYS = ('Geopotential_height_isobaric','u-component_of_wind_isobaric','v-component_of_wind_isobaric')
# Supplementary readings clear of the two vertical reference lines in the plot.
EXTRA = (3000,5000,8000,10000,15000,20000,30000,33500)


# Hypothesis suggested by the levels on the Earth map linked in the report.
PRESSURES = (1000,850,700,500,250)
STANDARD = tuple(round((1-(p/1013.25)**(1/5.25588))/2.25577e-5/.3048) for p in PRESSURES)
FIGURE_COLUMNS='height_ft x_px speed_y_px direction_y_px speed_kt from_deg'


def digitize(report,heights=EXTRA):
    """Read the red and black curves on the original Figure 12 pixel grid."""
    meta=json.loads((DATA/'records.json').read_text())['GoFast-archive.pdf']
    if hashlib.sha256(report.read_bytes()).hexdigest()!=meta['sha256']:
        raise ValueError('Figure calibration is for the specified AARO PDF')
    with tempfile.TemporaryDirectory() as folder:
        prefix=Path(folder)/'chart'
        subprocess.run(['pdfimages','-f','18','-l','18',str(report),str(prefix)],check=True)
        image=(Path(folder)/'chart-000.ppm').read_bytes()
    header=b'P6\n990 451\n255\n'
    if not image.startswith(header) or len(image)-len(header)!=990*451*3:
        raise ValueError('Unexpected Figure 12 image')
    pixels=image[len(header):]
    rows=[]
    for height in heights:
        x=round(87+609*height/35000)
        red,black=[],[]
        for y in range(17,382):
            if 325<=x<=505 and y<76:  # legend
                continue
            i=3*(990*y+x)
            r,g,b=pixels[i:i+3]
            if r-max(g,b)>130:
                red.append(y)
            elif max(r,g,b)<80:
                black.append(y)
        if not all(1<=len(group)<=10 and max(group)-min(group)<=9 for group in (red,black)):
            raise ValueError(f'Ambiguous curve at {height}')
        ys,yd=median(red),median(black)
        rows.append([height,x,float(ys),float(yd),round((382-ys)*140/366,2),round(245+(382-yd)*55/366,2)])
    return rows


def decode(path):
    """Parse the saved NOAA THREDDS ASCII subsets. Check coordinates, units by field, and forecast lead."""
    raw=path.read_text()
    day,hr,lead=re.fullmatch(r'gfs_(\d{8})_(\d\d)z_f(\d\d).ascii',path.name).groups()
    if f'gfsanl_4_{day}_{hr}00_0{lead}.grb2' not in raw:
        raise ValueError('Wrong source file')
    valid=dt.datetime.strptime(day+hr,'%Y%m%d%H').replace(tzinfo=dt.timezone.utc)+dt.timedelta(hours=int(lead))
    fields={}
    for block in re.split(r'\n\s*\n',raw.split('---------------------------------------------')[1].strip()):
        name,*lines=block.splitlines()
        fields[name.split('[')[0]]=lines
    def axis(key):
        return [float(v) for v in fields[key][0].split(',')]
    lat,lon,press=axis('lat'),axis('lon'),axis('isobaric2')
    if (lat!=[32-i/2 for i in range(9)] or lon!=[280+i/2 for i in range(9)]
        or axis('time')!=[float(lead)] or press!=list(range(25000,90001,5000))+[92500,95000,97500,100000]):
        raise ValueError('Unexpected grid or time')
    matrices=[]
    for key in KEYS:
        values={}
        for row in fields[f'{key}.{key}']:
            indices,*cells=row.split(',')
            t,k,i=map(int,re.findall(r'\d+',indices))
            if t or len(cells)!=9 or (k,i) in values:
                raise ValueError('Invalid GFS row')
            values[k,i]=list(map(float,cells))
        if len(values)!=len(press)*9:
            raise ValueError('Incomplete GFS slice')
        matrices.append(values)
    for i,y in enumerate(lat):
        for j,x in enumerate(lon):
            column=[]
            for k,p in enumerate(press):
                h,u,v=[a[k,i][j] for a in matrices]
                if not (-500<h<14000 and abs(u)<200 and abs(v)<200):
                    raise ValueError('Missing or invalid GFS data')
                column.append((h,p,(u*3600/1852,v*3600/1852)))
            yield valid, int(lead), y, x-360, column


def at(column, feet, mode='height'):
    if mode=='height':
        # Direct comparison in geopotential meters, as an approximation to the plotted heights.
        target=feet*.3048
        values=[(h,v) for h,p,v in reversed(column)]
    else:
        target=math.log(101325*(1-2.25577e-5*feet*.3048)**5.25588)
        values=[(math.log(p),v) for h,p,v in column]
    for (a,va),(b,vb) in zip(values,values[1:]):
        if a<=target<=b:
            return mix(va,vb,(target-a)/(b-a))
    raise ValueError(f'{feet} ft outside sampled profile')


def evaluate(path,extra,anchors):
    # Each comparison uses a single column without selecting different points by altitude.
    for valid,lead,lat,lon,column in decode(path):
        winds=[at(column,h) for h in HEIGHTS]
        alt=[at(column,h,'pressure') for h in HEIGHTS]
        typo=[at(column,3692/.3048),winds[1]]
        distances=[math.dist(v,uv(*b)) for v,b in zip(winds,AARO)]
        shape=math.sqrt(sum(math.dist(at(column,h),v)**2 for h,v in extra.items())/len(extra))
        sparse=[level for level in column if level[1] in (25000,50000,70000)]
        subset=score([at(sparse,h) for h in HEIGHTS])
        by_pressure={p/100:v for _,p,v in column}
        anchor_fit=math.sqrt(sum(math.dist(by_pressure[p],v)**2 for p,v in anchors.items())/len(anchors))
        yield (valid.strftime('%Y-%m-%dT%HZ'),valid.astimezone(EST).strftime('%Y-%m-%d %H:%M'),lead,lat,lon,
               *[round(n,4) for n in [*(x for v in winds for x in polar(v)),*distances,
                                      score(winds),score(alt),score(typo),shape,subset,anchor_fit]])


def summarize(rows):
    """Per-time minima can occur at different nodes for each method. Also retain the co-located chart error."""
    output=[]
    for t in sorted({r[0] for r in rows}):
        group=[r for r in rows if r[0]==t]
        if len({r[3:5] for r in group})!=81 or len(group)!=81:
            raise ValueError('Expected one 9 by 9 grid for each valid hour')
        best=min(group,key=lambda r:r[11])
        chart=min(group,key=lambda r:r[14])
        anchor=min(group,key=lambda r:r[16])
        output.append((*best[:12],best[14],min(r[12] for r in group),min(r[13] for r in group),
                       chart[14],chart[3],chart[4],chart[11],max(r[7] for r in group),
                       sum(max(r[9],r[10])<=10 for r in group),min(r[15] for r in group),
                       anchor[16],anchor[3],anchor[4],anchor[11],anchor[14]))
    return output


def saved(folder):
    """Paths of the saved NOAA files, after a check of each hash."""
    root=DATA/folder
    for file,meta in sorted(json.loads((root/'manifest.json').read_text()).items()):
        if hashlib.sha256((root/file).read_bytes()).hexdigest()!=meta['sha256']:
            raise ValueError(f'{file} has changed')
        yield root/file


def calculations():
    def targets(name,heights):
        rows=read_rows(name)
        if tuple(int(r[0]) for r in rows)!=heights:
            raise ValueError('Unexpected chart heights')
        return [uv(float(s),float(d)) for _,_,_,_,s,d in rows]
    extra=dict(zip(EXTRA,targets('figure12.csv',EXTRA)))
    anchors=dict(zip(PRESSURES,targets('pressure_points.csv',STANDARD)))
    return [row for path in saved('gfs') for row in evaluate(path,extra,anchors)]


EVENING_COLUMNS='est utc latitude longitude kt13 deg13 kt25 deg25 err13 err25 pair_rms max_kt25 both_within_10kt'


def evenings():
    """Best grid point for the wind pair at 7 p.m. EST on every evening from January 1 to 30."""
    paths=[p for folder in ('gfs','evenings') for p in saved(folder) if p.name.endswith('_00z_f00.ascii')]
    for path in sorted(paths,key=lambda p:p.name):
        # The chart and pressure-level comparisons are not needed here.
        rows=list(evaluate(path,{13000:uv(*AARO[0])},{700:uv(*AARO[0])}))
        [r]=summarize(rows)
        yield (r[1],r[0],*r[3:12],r[19],r[20])


MESH_COLUMNS = ('utc nodes min_pair_rms latitude longitude err13 err25 both_within_10kt '
                'min_worst_kt worst_lat worst_lon worst_err13 worst_err25')


def mesh():
    """Check the sampling effect of a 0.05° mesh within the same 0.5° analyses."""
    for day in (21,22,25):
        path=DATA/'gfs'/f'gfs_201501{day}_00z_f00.ascii'
        # Interpolate components vertically at each corner first.
        grid={(int((y-28)*2),int((x+80)*2)):tuple(c for h in HEIGHTS for c in at(col,h))
              for _,_,y,x,col in decode(path)}
        points=[]
        for iy in range(81):
            i=min(iy//10,7)
            for ix in range(81):
                j=min(ix//10,7)
                low,high=[mix(grid[k,j],grid[k,j+1],(ix-10*j)/10) for k in (i,i+1)]
                winds=mix(low,high,(iy-10*i)/10)
                pair=(winds[:2],winds[2:])
                errors=[math.dist(v,uv(*w)) for v,w in zip(pair,AARO)]
                points.append((score(pair),max(errors),28+iy/20,-80+ix/20,*errors))
        rms=min(points)
        worst=min(points,key=lambda r:r[1])
        values=(rms[0],*rms[2:],sum(r[1]<=10 for r in points),*worst[1:])
        yield (f'2015-01-{day}T00Z',len(points),*(round(v,4) for v in values))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path,help='Repeat the curve extraction from the report with Poppler')
    parser.add_argument('--out',type=Path,help='Optional directory to save recomputed CSVs')
    args=parser.parse_args()
    if args.report:
        for name,heights in [('figure12.csv',EXTRA),('pressure_points.csv',STANDARD)]:
            compare(name,FIGURE_COLUMNS,digitize(args.report,heights),args.out)
    rows=calculations()
    compare('mesh.csv',MESH_COLUMNS,mesh(),args.out)
    compare('evenings.csv',EVENING_COLUMNS,evenings(),args.out)
    cols='utc est lead_h latitude longitude kt13 deg13 kt25 deg25 err13 err25 pair_rms'
    table=summarize(rows)
    compare('hours.csv',cols+' chart_rms_here min_isa_rms min_3692m_rms min_chart_rms chart_lat chart_lon pair_at_chart_rms max_kt25 both_within_10kt min_sparse_rms min_anchor_rms anchor_lat anchor_lon pair_at_anchor_rms chart_at_anchor_rms',table,args.out)
    if args.out:
        with (args.out/'cells.csv').open('w',newline='') as f:
            import csv
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow((cols+' isa_rms rms_3692m chart_rms sparse_rms anchor_rms').split())
            writer.writerows(rows)
    print('GFS fields:',len(table),'grid points and times:',len(rows))
    for r in table:
        if r[0].endswith('T00Z'):
            print(r[0], 'best pair rms / chart here / best chart (kt)',r[11],r[12],r[15], 'position',r[3:5],
                  'speed and direction:',r[5:9], 'both within 10 kt:',r[20], 'best pressure points and position',r[22:25])


if __name__=='__main__':
    main()
