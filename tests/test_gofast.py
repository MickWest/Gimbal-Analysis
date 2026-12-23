"""Recheck the comparison without original video, report downloads or a network."""
import csv
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import dates
import gofast as g
import gofast_weather as model
import gofast_distance as travel
import plot_gofast as plot


class GoFast(unittest.TestCase):
    def test_clock_assumptions(self):
        self.assertEqual(travel.GAP,625)
        self.assertEqual([3600-dates.mmss(x) for x in (4220,4254)],[1060,1026])
        ticks=g.read_rows('counter.csv')
        self.assertEqual(len(ticks),68)
        for clip,expected in [('GOFAST',[(22,23)]*3),('GIMBAL',[(20,20),(20,23),(20,21)])]:
            rows=[list(map(int,r[1:])) for r in ticks if r[0]==clip]
            self.assertEqual([r[0] for r in rows],list(range(34)))
            for k,bounds in enumerate(expected,1):
                offsets=[r[k]-30*r[0] for r in rows]
                self.assertEqual((min(offsets),max(offsets)),bounds)

    def test_distinct_dates(self):
        with (g.DATA/'chronology.csv').open() as f:
            table=list(csv.DictReader(f))
        self.assertTrue(all(r['source_url'].startswith('https://') for r in table))
        with (dates.DATA/'chronology.csv').open() as f:
            other=list(csv.DictReader(f))
        for row in table:
            if row['role']=='file creation':
                self.assertIn(row,other)
            if row['role']=='reported sighting':
                self.assertFalse(row['time_zone'] or row['time_or_window'])
        self.assertEqual([r['date_or_partial_date'] for r in table if r['role']=='catalog'],['2016-11-01'])

    def test_station(self):
        obs=g.reduce_station(g.read_rows('levels.csv'))
        self.assertEqual(len(obs),61)
        self.assertEqual([list(map(str,x)) for x in obs],g.read_rows('jacksonville.csv'))
        self.assertEqual(min(obs,key=lambda r:r[7])[1],'2015-01-25 19:00')
        self.assertEqual([round(r[7],1) for r in obs if r[1][-5:]=='19:00'
                          and int(r[1][8:10]) in (20,21,24)],[43.1,40.7,27.3])

    def test_same_sounding_at_two_levels(self):
        # January 21 at 7 p.m. EST is nominally January 22, 00 UTC.
        levels = [tuple(map(int, r[2:])) for r in g.read_rows('levels.csv')
                  if r[0] == '2015-01-22T00Z']
        height_wind = g.polar(g.wind_at(levels, 25000))[0]
        pressure_wind = g.polar(g.wind_at(levels, 25010, 'pressure'))[0]
        self.assertEqual((round(height_wind, 3), round(pressure_wind, 3)), (61.409, 67.434))
        sounding = dates.read('station')['2015-01-22']
        self.assertAlmostEqual(dates.sounding(sounding, dates.PRESSURE)[0], pressure_wind)
        target_pa = 100 * dates.PRESSURE
        p1, h1, *_ = max(row for row in levels if row[0] <= target_pa)
        p2, h2, *_ = min(row for row in levels if row[0] >= target_pa)
        fraction = math.log(target_pa / p1) / math.log(p2 / p1)
        self.assertEqual(round(h1 + fraction * (h2 - h1)), 7865)

    def test_vectors(self):
        self.assertAlmostEqual(g.uv(10,270)[0],10)
        self.assertAlmostEqual(g.uv(10,0)[1],-10)
        self.assertAlmostEqual(g.score([g.uv(*v) for v in g.AARO]),0)
        self.assertAlmostEqual(g.score([g.uv(60,85),g.uv(101,255)]),120/2**.5)
        with self.assertRaises(ValueError):
            g.mix((0,0),(1,1),2)

    def test_model(self):
        cells=model.calculations()
        self.assertEqual(len(cells),2268)
        hours=model.summarize(cells)
        self.assertEqual([list(map(str,r)) for r in hours],g.read_rows('hours.csv'))
        evening=[r for r in hours if r[0] in ('2015-01-21T00Z','2015-01-22T00Z',travel.AFTER)]
        self.assertEqual([round(r[11],1) for r in evening],[44.0,39.3,9.3])
        self.assertTrue(all(r[20]==0 and r[2]==0 for r in evening))
        self.assertEqual(min(hours,key=lambda r:r[11])[:3],('2015-01-24T21Z','2015-01-24 16:00',3))
        best=min(hours,key=lambda r:r[22])
        self.assertEqual(best[0],travel.AFTER)
        self.assertEqual(best[23:25],plot.LOCATION)
        self.assertEqual(best[16:18],plot.LOCATION)
        self.assertEqual([round(best[i],1) for i in (15,22,25)],[5.6,1.8,12.7])
        [point]=[row for row in cells if row[0]==travel.AFTER and row[3:5]==plot.LOCATION]
        self.assertEqual(round(point[15],1),3.6)
        self.assertEqual(plot.draw(*plot.inputs()),plot.OUTPUT.read_text())

    def test_january_evenings(self):
        rows=list(model.evenings())
        self.assertEqual([list(map(str,r)) for r in rows],g.read_rows('evenings.csv'))
        self.assertEqual([int(r[0][8:10]) for r in rows],list(range(1,31)))
        best=sorted(rows,key=lambda r:r[10])
        self.assertEqual([(r[0][5:10],round(r[10],1)) for r in best[:3]],[('01-07',6.3),('01-24',9.3),('01-25',12.5)])
        # Between the ship's reported departure on January 8 and the file stamp, the next best is January 18.
        window=sorted((r for r in rows if '2015-01-08'<=r[0][:10]<='2015-01-24'),key=lambda r:r[10])
        self.assertEqual([(r[0][5:10],round(r[10],1)) for r in window[:2]],[('01-24',9.3),('01-18',16.6)])
        # Date.md compares the maximum speed in the region, not the best wind pair.
        earlier = max(rows[:23], key=lambda r: r[11])
        self.assertEqual((earlier[0], earlier[11]), ('2015-01-07 19:00', 99.4402))
        self.assertEqual((rows[23][0], rows[23][11]), ('2015-01-24 19:00', 117.1803))
        date_page = (g.DATA.parents[1] / 'Date.md').read_text()
        for row in (earlier, rows[23]):
            self.assertIn(f"{row[11]:.1f} kt on January {int(row[0][8:10])}", date_page)

    def test_horizontal_resolution(self):
        rows=list(model.mesh())
        self.assertEqual([list(map(str,r)) for r in rows],g.read_rows('mesh.csv'))
        self.assertEqual([r[7] for r in rows],[0,0,2])
        self.assertEqual(rows[2][9:11],(31.2,-76.5))
        self.assertEqual(round(rows[2][2],1),9.1)

    def test_reach(self):
        rows=travel.evaluate(g.read_rows('era5.csv'))
        self.assertEqual([list(map(str,r)) for r in rows],g.read_rows('distance.csv'))
        self.assertEqual([r[10] for r in rows[:3]],[0,2,8])
        self.assertEqual([round(r[8],1) for r in rows[:3]],[118.6,120.3,120.6])
        self.assertEqual(round(rows[0][11],1),61.4)
        self.assertAlmostEqual(travel.distance((0,0),(1,0)),60,delta=.1)
        self.assertEqual(rows[-1][11],0)


if __name__=='__main__':
    unittest.main()
