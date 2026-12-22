"""Compare the two display timers and screen Jacksonville soundings against AARO's two winds."""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/gofast'
SOURCES = json.loads((ROOT/'data/dates/sources.json').read_text())
# Speeds in knots, direction FROM in degrees true, in ascending order of height.
AARO = ((60.,265.), (101.,255.))
HEIGHTS = (13000,25000)
EST = dt.timezone(dt.timedelta(hours=-5))


def uv(speed, direction):
    angle = math.radians(direction)
    return -speed*math.sin(angle), -speed*math.cos(angle)


def polar(pair):
    u,v = pair
    return math.hypot(u,v), math.degrees(math.atan2(-u,-v))%360


def score(pair):
    """Root mean square vector difference (kt) across the two heights at one place/time."""
    return math.sqrt(sum(math.dist(v,uv(*obs))**2 for v,obs in zip(pair,AARO))/2)


def mix(a,b,w):
    if not 0 <= w <= 1:
        raise ValueError('Extrapolation outside sampled levels')
    return tuple(x+(y-x)*w for x,y in zip(a,b))


def measure_counter(path):
    """Locate one change between each pair of manually read 30-picture anchors."""
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SOURCES[path.name]['sha256']:
        raise ValueError('Expected the exact release WMV')
    video = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:v:0',
              '-vf','crop=96:28:272:428,format=gray','-fps_mode','passthrough','-f','rawvideo','-'])
    stride = 96*28
    if len(video)!=1031*stride:
        raise ValueError('Unexpected number of pictures')
    def patch(frame, left, right):
        at = frame*stride
        return b''.join(video[at+y*96+left:at+y*96+right] for y in range(10,26))
    def change(start, left, right):
        images = [patch(i,left,right) for i in range(start,start+31)]
        def d(a,b):
            return sum((x-y)**2 for x,y in zip(a,b))
        # Squared pixel difference to the old and new anchor. Try every possible switch.
        costs = [d(r,images[0])-d(r,images[-1]) for r in images]
        return start+min(range(1,31),key=lambda k:sum(costs[:k]))
    return [(path.stem,k,change(k*30,35,62),change(k*30,28,65),change(k*30,46,62))
            for k in range(34)]


def station(path):
    """NOAA IGRA 2.2, January 2015 EST, both nominal soundings, including next-day 00Z."""
    rows = []
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        current = None
        for line in f:
            if line.startswith(b'#'):
                stamp = line[13:26]
                if stamp>b'2015 02 01 00':
                    break
                current = None
                if stamp>=b'2015 01 01 12' and stamp[-2:] in (b'00',b'12'):
                    date = dt.datetime.strptime(stamp.decode(),'%Y %m %d %H')
                    current = (date.strftime('%Y-%m-%dT%HZ'),line[27:31].decode())
            elif current:
                p,h,d,s = [int(line[i:j]) for i,j in [(9,15),(16,21),(40,45),(46,51)]]
                if 25000<=p<=80000 and min(h,d,s)>=0:
                    rows.append((*current,p,h,d,s))
    return rows


def wind_at(profile, feet, mode='height'):
    """Use IGRA geopotential height (m) or log pressure (Pa) for interpolation."""
    if mode=='height':
        target=feet*.3048
        coordinate=lambda r:r[1]
    else:
        target=math.log(101325*(1-2.25577e-5*feet*.3048)**5.25588)
        coordinate=lambda r:math.log(r[0])
    levels=sorted((coordinate(r),uv(r[3]*.1*3600/1852,r[2])) for r in profile)
    if not levels or not levels[0][0]<=target<=levels[-1][0]:
        return None
    a,va=max(r for r in levels if r[0]<=target)
    b,vb=min(r for r in levels if r[0]>=target)
    return mix(va,vb,0 if a==b else (target-a)/(b-a))


def reduce_station(rows):
    groups={}
    for stamp,release,*r in rows:
        groups.setdefault((stamp,release),[]).append(list(map(int,r)))
    output=[]
    for (stamp,release),profile in sorted(groups.items()):
        time=dt.datetime.strptime(stamp,'%Y-%m-%dT%HZ').replace(tzinfo=dt.timezone.utc)
        values=[]
        for mode in ('height','pressure'):
            v=[wind_at(profile,h,mode) for h in HEIGHTS]
            if None in v:
                values.extend(['']*5)
            else:
                values.extend([*(round(x,3) for pair in v for x in polar(pair)),round(score(v),3)])
        output.append((stamp,time.astimezone(EST).strftime('%Y-%m-%d %H:%M'),release,*values))
    return output


def read_rows(name):
    with (DATA/name).open() as f:
        return list(csv.reader(f))[1:]


def compare(filename, header, rows, out):
    buf=io.StringIO()
    writer=csv.writer(buf,lineterminator='\n')
    writer.writerow(header.split())
    writer.writerows(rows)
    data=buf.getvalue().encode()
    if out:
        out.mkdir(parents=True,exist_ok=True)
        (out/filename).write_bytes(data)
    if (DATA/filename).read_bytes()!=data:
        raise ValueError(f'Check {filename} for changes')


def summarize(rows, ticks):
    for clip in ('GOFAST','GIMBAL'):
        matches=[list(map(int,row[1:])) for row in ticks if row[0]==clip]
        if [r[0] for r in matches]!=list(range(34)):
            raise ValueError('Missing or duplicate counter transitions')
        print(clip,'switch frames relative to each 30-picture anchor, main / wide / narrow:',
              [(min(idx),max(idx)) for idx in [[r[k]-30*r[0] for r in matches] for k in (1,2,3)]])
    print('Seconds to the next hour if the digits show clock minutes:',
          [3600-(42*60+s) for s in (20,54)])
    print('Jacksonville nominal profiles',len(rows))
    for r in rows:
        if r[1] in ['2015-01-20 19:00','2015-01-21 19:00','2015-01-24 19:00','2015-01-21 07:00']:
            print(r[1], 'EST',r[0], 'speed/from at 13k and 25k, RMS kt:',r[3:8], 'pressure comparison:',r[8:])
    for idx,method in ((7,'height'),(12,'pressure')):
        valid=[r for r in rows if r[idx]!='']
        print(method,'valid pairs',len(valid),'lowest station RMS:',min((r[idx],r[1]) for r in valid))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,help='Folder with both WMVs and the NOAA station ZIP from date_sources.py')
    parser.add_argument('--out',type=Path,default=ROOT/'out/gofast')
    args=parser.parse_args()
    if args.raw:
        obs=station(args.raw/'USM00072206-data.txt.zip')
        ticks=[r for name in ('GOFAST.wmv','GIMBAL.wmv') for r in measure_counter(args.raw/name)]
        compare('counter.csv','clip anchor_index switch_main switch_wide switch_narrow',ticks,args.out)
        compare('levels.csv','nominal_utc launch_hhmm_utc pressure_pa height_gpm from_deg tenths_ms',obs,args.out)
    else:
        obs=read_rows('levels.csv')
        ticks=read_rows('counter.csv')
    rows=reduce_station(obs)
    compare('jacksonville.csv','nominal_utc nominal_est launch_hhmm_utc kt13 deg13 kt25 deg25 rms_kt isa_kt13 isa_deg13 isa_kt25 isa_deg25 isa_rms_kt',rows,args.out if args.raw else None)
    summarize(rows,ticks)


if __name__=='__main__':
    main()
