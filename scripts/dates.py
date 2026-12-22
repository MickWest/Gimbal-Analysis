"""Recompute the comparisons in Date.md from the compact inputs. No network or packages."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import math

DATA = Path(__file__).resolve().parents[1] / 'data/dates'
EST = timezone(timedelta(hours=-5))
UTC = timezone.utc
PRESSURE = 1013.25 * (1 - 2.25577e-5 * 25010 * .3048)**5.25588
SITES = ('J100', 'J200', 'J300', 'C150')


def read(name):
    return json.loads((DATA / (name+'.json')).read_text())


def creation(entry):
    hdr = bytes.fromhex(entry['first_86_bytes_hex'])
    if len(hdr) != 86 or hdr[30:46].hex() != 'a1dcab8c47a9cf118ee400c00c205365':
        raise ValueError('File Properties object missing')
    ticks = int.from_bytes(hdr[78:86], 'little')
    return datetime(1601, 1, 1, tzinfo=UTC) + timedelta(microseconds=ticks//10)


def mmss(digits):
    m, s = divmod(digits, 100)
    if not 0 <= m < 60 or s >= 60:
        raise ValueError('Invalid minute or second')
    return 60*m+s


def clocks():
    data = read('files')
    stamps = {n: creation(entry) for n, entry in data.items()}
    for n, t in stamps.items():
        print(n, t.isoformat(timespec='milliseconds'),
              t.astimezone(EST).isoformat(timespec='milliseconds') if t.year==2015 else '(UTC only)')
    for stream in ('audio', 'video'):
        key = stream+'_payload_sha256'
        if data['GIMBAL.wmv'][key] != data['alternate.wmv'][key]:
            raise ValueError(f'Different {stream} streams')
    print('Both Gimbal payload hashes agree. File time delta from GoFast (s):',
          (stamps['GIMBAL.wmv']-stamps['GOFAST.wmv']).total_seconds())
    # Manual readings from GOFAST.png and GIMBAL.png. No assumption of a shared clock in the data.
    print('MM:SS comparison in seconds, forward / reverse modulo hour / from last GoFast sample:',
          mmss(5245)-mmss(4220), (mmss(4220)-mmss(5245))%3600, mmss(5245)-mmss(4254))


def interpolate(low, high, target):
    """Rows contain hPa, u and v (m/s). Return knots and direction from true north."""
    f = 0 if low[0] == high[0] else math.log(target/low[0])/math.log(high[0]/low[0])
    if not 0 <= f <= 1:
        raise ValueError('Pressure outside measured levels')
    u, v = [a+(b-a)*f for a, b in zip(low[1:], high[1:])]
    return math.hypot(u, v)*3600/1852, math.degrees(math.atan2(-u,-v))%360


def sounding(profile, target):
    # IGRA input in Pa, degrees from true north and tenths of m/s.
    rows = [(p/100, -s/10*math.sin(math.radians(d)), -s/10*math.cos(math.radians(d)))
            for p, d, s in profile['levels']]
    return interpolate(max(r for r in rows if r[0]<=target), min(r for r in rows if r[0]>=target), target)


def wind(record, site, target=PRESSURE):
    return interpolate(*zip([350,400], record['u'][site], record['v'][site]), target)


def local(key):
    return datetime.strptime(key, '%Y-%m-%dT%HZ').replace(tzinfo=UTC).astimezone(EST)


def window(key, day):
    return local(key).day == day and 18 <= local(key).hour <= 21


def weather():
    station, winds, clouds = read('station'), read('winds'), read('cloud')
    print('Jacksonville two strongest January evening 00Z profiles, kt and local day:',
          sorted([(round(sounding(r, PRESSURE)[0], 2), local(d+'T00Z').day)
                  for d,r in station.items()], reverse=True)[:2])
    print('At 25,010 ft assumed pressure altitude (hPa):', PRESSURE)
    for day in (20, 21, 24):
        profile = station[f'2015-01-{day+1}']
        print('Jan', day, 'EST. Jacksonville 00Z, released', profile['header'][27:31],
              'UTC. kt at 400 hPa / display level:', *(round(sounding(profile,p)[0],2) for p in (400, PRESSURE)))
        times = sorted(t for t in winds['hours'] if window(t,day))
        if len(times)!=4:
            raise ValueError('Expected 4 hourly samples')
        for site in (*SITES, 'P31'):
            w = [wind(winds['hours'][t], site)[0] for t in times]
            print(' ', site, 'kt', *(round(v,4) for v in w))
        for p in (400, PRESSURE, 350):
            rows = [winds['area'][t]['display' if p == PRESSURE else str(p)] for t in times]
            print(' ', round(p,3), 'hPa. Box peak (kt, from, lat, lon):',
                  max(r['max_kt_from_deg_lat_lon'] for r in rows),
                  'counts >110, >120:', sum(r['gt110'] for r in rows), sum(r['gt120'] for r in rows))
            az = [a for r in rows for a in r['gt120_from_deg']]
            if az:
                print('  >120 kt from', min(az), 'to', max(az), 'degrees true')
        rays = [r for r in clouds if r['time'][1:3]==str(day) and r['time'][-3:] in ('00Z','01Z','02Z')]
        if len({(r['time'],r['site'],r['bearing']) for r in rays})!=24 or len(rays)!=24:
            raise ValueError('Incomplete common cloud sample')
        print('  Rays reaching modeled cloud fraction 0.30 at 00/01/02 UTC:',
              sum(r['cc_max'] >= .30 for r in rays), '/', len(rays))
    print('Alternative Jan 21 08Z peak:', winds['area']['2015-01-21T08Z']['display']['max_kt_from_deg_lat_lon'])


def forum():
    rows = read('screen')
    dates = sorted(set(local(t).day for t in rows))
    print('Forum table by local day (assuming UTC input):',
          {d:sum(r['cells'] for t,r in rows.items() if local(t).day==d) for d in dates})
    print('Rows:', sum(r['cells'] for r in rows.values()), 'printed >110:', sum(r['printed_gt110'] for r in rows.values()))
    chosen = [r for t,r in rows.items() if local(t).day==24 and 16<=local(t).hour<=20]
    ranges = [(min(r['ranges'][i][0] for r in chosen), max(r['ranges'][i][1] for r in chosen))
              for i in range(2,6)]
    print('Jan 24 16–20 EST rows, ranges (kt, from, ft, miles):', sum(r['cells'] for r in chosen), ranges)


if __name__ == '__main__':
    clocks()
    forum()
    weather()
