"""Can the two candidate wind locations be linked in the short clock scenario?"""
import argparse
import csv
import hashlib
import math
from pathlib import Path

from date_sources import grid
from dates import PRESSURE, interpolate, mmss
from gofast import DATA, SOURCES, compare, mix, read_rows

BEFORE, AFTER = '2015-01-24T23Z', '2015-01-25T00Z'
GAP = mmss(5245)-mmss(4220)
POINT_NAMES = 'latitude longitude u23_350 u23_400 v23_350 v23_400 u00_350 u00_400 v00_350 v00_400'
RANGE_NAMES = ('selection latitude longitude ground_kt radius_nm origin_wind_kt origin_from_deg '
               'tested_nodes peak_kt peak_from_deg above_120 nearest_above_nm nearest_lat nearest_lon')


def extract(raw):
    fields={}
    for day in ['24_h22-23','25_h00-06']:
        for component in 'uv':
            name=f'{component}_201501{day}.ascii'
            path=raw/name
            if hashlib.sha256(path.read_bytes()).hexdigest()!=SOURCES[name]['sha256']:
                raise ValueError('Unexpected input '+name)
            for hour,(_,box) in grid(path).items():
                fields[hour,component]=box
    return [(32-(idx//17)/4,-80+(idx%17)/4,
             *(x for t in (BEFORE,AFTER) for v in 'uv' for x in fields[t,v][idx])) for idx in range(289)]


def distance(a,b):
    lat,lon=map(math.radians,a)
    y,x=map(math.radians,b)
    f=math.sin((y-lat)/2)**2+math.cos(lat)*math.cos(y)*math.sin((x-lon)/2)**2
    return 2*6371008.8/1852*math.asin(math.sqrt(f))


def evaluate(points):
    winds={}
    for row in points:
        lat,lon,*values=map(float,row)
        u1,u2,v1,v2=mix(values[:4],values[4:],mmss(5245)/3600)
        winds[lat,lon]=interpolate((350,u1,v1),(400,u2,v2),PRESSURE)
    if len(points)!=289 or len(winds)!=289:
        raise ValueError('Expected a complete 17 by 17 grid')
    with (DATA/'hours.csv').open() as f:
        [hour]=[row for row in csv.DictReader(f) if row['utc']==AFTER]
    rows=[]
    for name,a,b in [('five_levels','anchor_lat','anchor_lon'),('wind_pair','latitude','longitude')]:
        start=float(hour[a]),float(hour[b])
        table=sorted((distance(start,p),*p,*w) for p,w in winds.items())
        nearest=next(r[:3] for r in table if r[3]>120)
        for speed in (300,400,500):
            radius=speed*GAP/3600
            nearby=[r[3:] for r in table if r[0]<=radius]
            values=(radius,*winds[start],len(nearby),*max(nearby),sum(s>120 for s,d in nearby),*nearest)
            rows.append((name,*start,speed,*(round(n,4) for n in values)))
    return rows


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,help='Local source directory used with date_sources.py')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.raw:
        points=extract(args.raw)
        compare('era5.csv',POINT_NAMES,points,args.out)
    else:
        points=read_rows('era5.csv')
    results=evaluate(points)
    compare('distance.csv',RANGE_NAMES,results,args.out)
    print(RANGE_NAMES)
    for r in results:
        print(*r)
