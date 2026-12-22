"""Offline checks of the timing and weather comparisons. No original videos required."""
import csv
import sys
from datetime import datetime
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import dates


class Dates(unittest.TestCase):
    def test_files_and_timezone(self):
        files = dates.read('files')
        gimbal = dates.creation(files['GIMBAL.wmv'])
        gofast = dates.creation(files['GOFAST.wmv'])
        alternate = dates.creation(files['alternate.wmv'])
        self.assertEqual(gimbal.isoformat(), '2015-01-25T02:29:16.197000+00:00')
        self.assertEqual(gimbal.astimezone(dates.EST).date().isoformat(), '2015-01-24')
        self.assertEqual(alternate.isoformat(), '2020-04-27T16:19:42.972000+00:00')
        self.assertEqual((gimbal-gofast).total_seconds(), 130.769)
        for stream in ('video', 'audio'):
            field = stream+'_payload_sha256'
            self.assertEqual(files['GIMBAL.wmv'][field], files['alternate.wmv'][field])
            self.assertNotEqual(files['GIMBAL.wmv'][field], files['GOFAST.wmv'][field])
        self.assertEqual(dates.local('2015-01-21T00Z'), datetime(2015,1,20,19,tzinfo=dates.EST))
        self.assertEqual(dates.local('2015-01-21T05Z').day, 21)

    def test_chronology_preserves_unknown_times(self):
        with (dates.DATA/'chronology.csv').open() as f:
            rows = list(csv.DictReader(f))
        sources, files = dates.read('sources'), dates.read('files')
        for r in rows:
            if r['role'] == 'file creation':
                name, = [n for n in files if sources[n]['url'] == r['source_url']]
                utc = dates.creation(files[name])
                self.assertEqual(r['time_zone'], 'UTC')
                self.assertEqual(r['date_or_partial_date']+'T'+r['time_or_window'],
                                 utc.replace(tzinfo=None).isoformat(timespec='milliseconds'))
            if r['role'] == 'reported sighting':
                self.assertEqual((r['time_or_window'],r['time_zone']), ('',''))
        self.assertEqual(sum(r['role']=='file creation' for r in rows),3)
        self.assertEqual(sum(r['role']=='reported sighting' for r in rows),2)

    def test_counter_rollover(self):
        self.assertEqual(dates.mmss(5300)-dates.mmss(5259), 1)
        self.assertEqual(dates.mmss(5245)-dates.mmss(4220), 625)
        self.assertEqual(dates.mmss(5245)-dates.mmss(4254), 591)
        with self.assertRaises(ValueError):
            dates.mmss(5260)

    def test_winds(self):
        self.assertAlmostEqual(dates.PRESSURE, 375.844756, places=5)
        w, obs = dates.read('winds'), dates.read('station')
        self.assertEqual(len(obs),31)
        self.assertEqual(len(w['hours']),42)
        for d, station, low, high, box in [(20,60.4,42.0,66.4,69.3), (21,67.4,59.3,68.1,75.4),
                                             (24,111.1,74.1,110.6,122.7)]:
            r = obs[f'2015-01-{d+1}']
            self.assertEqual(round(dates.sounding(r, dates.PRESSURE)[0], 1), station)
            ts = [t for t in w['hours'] if dates.window(t, d)]
            values = [dates.wind(w['hours'][t], site)[0] for t in ts for site in dates.SITES]
            self.assertEqual(len(values), 16)
            self.assertEqual((round(min(values),1),round(max(values),1)), (low,high))
            peak = max(w['area'][t]['display']['max_kt_from_deg_lat_lon'][0] for t in ts)
            self.assertEqual(round(peak,1),box)
            exceed = [sum(w['area'][t][p]['gt120'] for t in ts) for p in ('400','display','350')]
            self.assertEqual(exceed, [0,47,267] if d==24 else [0,0,0])

    def test_weather_selection(self):
        table = dates.read('screen')
        self.assertEqual(sum(r['cells'] for r in table.values()),2449)
        self.assertEqual(sum(r['cells']-r['printed_gt110'] for r in table.values()),135)
        for day, count in [(20,7), (21,0), (24,0)]:
            rays = [r for r in dates.read('cloud') if dates.local(r['time'][4:]).day==day
                    and 19<=dates.local(r['time'][4:]).hour<=21]
            self.assertEqual(len(rays),24)
            self.assertEqual(sum(r['cc_max']>=.3 for r in rays), count)


if __name__ == '__main__':
    unittest.main()
