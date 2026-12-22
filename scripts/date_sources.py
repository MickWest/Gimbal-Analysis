"""Replay the source reductions for Date.md. Python 3.10+, FFmpeg on PATH."""
import argparse
import collections
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/dates'
SOURCES = json.loads((DATA / 'sources.json').read_text())
SITES = {'J100': (30.3, -79.75), 'J200': (30.3, -78.1),
         'J300': (30.3, -76.45), 'C150': (28.5, -78.0), 'P31': (31, -76)}
# NAVAIR, plus the alternative copy posted by a forum participant.
FILES = ['GOFAST.wmv', 'GIMBAL.wmv', 'alternate.wmv']


def acquire(folder, download):
    folder.mkdir(parents=True, exist_ok=True)
    for name, source in SOURCES.items():
        path = ROOT / source['local'] if 'local' in source else folder / name
        if not path.exists() and download and 'local' not in source:
            req = urllib.request.Request(source['url'], headers={'User-Agent': 'Gimbal-study-verification'})
            with urllib.request.urlopen(req, timeout=240) as response:
                buf = response.read()
            # The NOAA period-of-record zip is updated. Compare the actual lines used below.
            if not name.endswith('.zip') and hashlib.sha256(buf).hexdigest() != source['sha256']:
                raise ValueError(f'{name} changed at source')
            with path.open('xb') as out:
                out.write(buf)
        if hashlib.sha256(path.read_bytes()).hexdigest() != source['sha256']:
            if not name.endswith('.zip'):
                raise ValueError(f'{name} differs from the captured file')
            print('Station archive changed. Checking the selected records against the saved inputs.')


def video(path, out):
    start = path.read_bytes()[:86]
    # ASF Header Object, first child File Properties, 64-bit little-endian FILETIME.
    if start[:16].hex() != '3026b2758e66cf11a6d900aa0062ce6c' or start[30:46].hex() != 'a1dcab8c47a9cf118ee400c00c205365':
        raise ValueError('Unexpected ASF layout')
    result = {'first_86_bytes_hex': start.hex()}
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path)]
    for kind in ['video', 'audio']:
        h = subprocess.check_output(cmd + ['-map', '0:'+kind[0]+':0', '-c', 'copy', '-f',
                                           'hash', '-hash', 'sha256', '-'], text=True)
        result[kind+'_payload_sha256'] = h.strip().split('=')[1]
    if path.name != 'alternate.wmv':
        # 35 samples, read left to right. Confirm MM:SS and the rollover visually.
        vf = r'crop=96:28:272:428,select=not(mod(n\,30)),tile=5x7:padding=2:margin=2:color=gray,scale=iw*2:ih*2:flags=neighbor'
        subprocess.run(cmd + ['-vf', vf, '-frames:v', '1', '-y', str(out/(path.stem+'.png'))], check=True)
    return result


def station(path):
    # IGRA 2.2 fixed columns. January local evenings correspond to Jan 2–Feb 1 nominal 00 UTC.
    result = {}
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as obs:
        chosen = None
        for line in obs:
            if line.startswith(b'#'):
                stamp = line[13:26]
                chosen = None
                if stamp > b'2015 02 01 00':
                    break
                if stamp >= b'2015 01 02 00' and stamp.endswith(b' 00'):
                    chosen = stamp.decode().replace(' ', '-')[:10]
                    result[chosen] = {'header': line.decode().rstrip(), 'levels': []}
            elif chosen:
                p, direction, speed = (int(line[i:j]) for i, j in [(9,15), (40,45), (46,51)])
                if 25000 <= p <= 65000 and min(direction, speed) >= 0:
                    result[chosen]['levels'].append([p, direction, speed])
    if len(result) != 31:
        raise ValueError('Expected 31 Jacksonville soundings')
    return result


def grid(path):
    # Read the NCAR OPeNDAP ASCII response. Indices printed at left are subset indices.
    raw = path.read_text().split('---------------------------------------------')[1].strip()
    blocks = re.split(r'\n\s*\n', raw)
    fields = {block.split('[')[0]: block.splitlines()[1:] for block in blocks}
    var = path.name[0].upper()
    def axis(name):
        return [float(x) for x in fields[name][0].split(',')]
    lat, lon, times = axis('latitude'), axis('longitude'), axis('time')
    if axis('level') != [350, 400] or lat != [35-i/4 for i in range(37)] or lon != [278+i/4 for i in range(33)]:
        raise ValueError('Unexpected grid')
    rows = {}
    for line in fields[var+'.'+var]:
        label, *values = line.split(',')
        index = tuple(map(int, re.findall(r'\d+', label)))
        rows[index] = [float(x) for x in values]
        if len(values) != len(lon) or any(abs(x) > 200 for x in rows[index]):
            raise ValueError('Invalid wind row')
    if len(rows) != len(times)*2*len(lat):
        raise ValueError('Incomplete data')
    result = {}
    for t, hour in enumerate(times):
        utc = dt.datetime(1900, 1, 1) + dt.timedelta(hours=hour)
        samples = {}
        for site, (y, x) in SITES.items():
            i, j = (35-y)*4, (x+82)*4
            a, b = math.floor(i), math.floor(j)
            def interp(k):
                return sum(rows[t,k,ii][jj]*(1-abs(i-ii))*(1-abs(j-jj))
                           for ii in [a, a+1] for jj in [b, b+1])
            samples[site] = [round(interp(k), 6) for k in (0, 1)]
        box = [[rows[t,k,i][j] for k in (0,1)] for i in range(12,29) for j in range(8,25)]
        result[utc.strftime('%Y-%m-%dT%HZ')] = (samples, box)
    return result


def region(pair):
    """Maxima and counts over an explicitly bounded comparison area (28–32 N, 80–76 W)."""
    def measure(p):
        f = math.log(p/350)/math.log(400/350)
        points = []
        for idx, (u, v) in enumerate(zip(pair['u'], pair['v'])):
            x = u[0] + (u[1]-u[0])*f
            y = v[0] + (v[1]-v[0])*f
            speed = math.hypot(x, y)*3600/1852
            direction = math.degrees(math.atan2(-x,-y))%360
            points.append((speed, direction, 32-(idx//17)/4, -80+(idx%17)/4))
        return {'max_kt_from_deg_lat_lon': [round(x, 4) for x in max(points)],
                'gt110': sum(r[0]>110 for r in points), 'gt120': sum(r[0]>120 for r in points),
                'gt120_from_deg': [round(v, 2) for v in sorted(r[1] for r in points if r[0]>120)]}
    display = 1013.25*(1-2.25577e-5*25010*.3048)**5.25588
    return {'350': measure(350), 'display': measure(display), '400': measure(400)}


def screen(path):
    # The posted table has a comma header but whitespace-delimited values. Count printed values as-is.
    hours = collections.defaultdict(list)
    for row in path.read_text().splitlines()[1:]:
        if row.strip():
            date, time, lat, lon, speed, direction, height, miles = row.split()
            hours[date+'T'+time[:2]+'Z'].append(list(map(float, [lat, lon, speed, direction, height, miles])))
    return {t: {'cells': len(rows), 'printed_gt110': sum(r[2]>110 for r in rows),
                'box_cells': sum(28<=r[0]<=32 and -80<=r[1]<=-76 for r in rows),
                'ranges': [[min(c), max(c)] for c in zip(*rows)]} for t, rows in sorted(hours.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw', type=Path, help='Folder containing files named as in sources.json')
    parser.add_argument('--fetch', action='store_true', help='Download missing inputs into that folder')
    parser.add_argument('--out', type=Path, default=ROOT/'out/dates')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    acquire(args.raw, args.fetch)
    winds, grids = {}, {}
    for name in SOURCES:
        if name.endswith('.ascii'):
            for t, (cells, box) in grid(args.raw/name).items():
                grids.setdefault(t, {})[name[0]] = box
                winds.setdefault(t, {})[name[0]] = cells
    cloud = json.loads((ROOT / SOURCES['clouds_contrails.json']['local']).read_text())['gimbal_background_cloud']
    tables = {'files': {n: video(args.raw/n, args.out) for n in FILES},
              'station': station(args.raw/'USM00072206-data.txt.zip'),
              'winds': {'sites': SITES, 'hours': winds, 'area': {t: region(pair) for t, pair in grids.items()}},
              'cloud': [{k: r[k] for k in ['time','site','bearing','cc_max','box_exit_km']} for r in cloud],
              'screen': screen(args.raw/'screen.csv')}
    for name, table in tables.items():
        file = name+'.json'
        text = json.dumps(table, sort_keys=True, indent=1, allow_nan=False)+'\n'
        (args.out/file).write_text(text)
        if (DATA/file).exists() and (DATA/file).read_text() != text:
            raise ValueError(f'{file} differs. Inspect the new copy in {args.out}')
    print('Rebuilt five input tables. Inspect the two counter images in', args.out)


if __name__ == '__main__':
    main()
