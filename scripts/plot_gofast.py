"""Regenerate images/gofast-winds.svg from the local archive with Python 3.10+."""
import hashlib
import json
from xml.etree import ElementTree as ET

from gofast import AARO, DATA, HEIGHTS, ROOT, polar, read_rows
from gofast_weather import EXTRA, at, decode


OUTPUT = ROOT / 'images' / 'gofast-winds.svg'
GFS = DATA / 'gfs' / 'gfs_20150125_00z_f00.ascii'
LOCATION = (30.5, -78.0)
PRESSURES = (1000, 850, 700, 500, 250)
INK, MUTED, GRID = '#142838', '#485e6c', '#dce4e8'
MODEL, REPORT, LEVEL = '#005f91', '#bb410a', '#007655'
TOP, BOTTOM, WIDTH = 197, 628, 459


def inputs():
    metadata = json.loads((GFS.parent / 'manifest.json').read_text())[GFS.name]
    if hashlib.sha256(GFS.read_bytes()).hexdigest() != metadata['sha256']:
        raise ValueError('GFS source has changed')
    [(valid, lead, column)] = [(t, f, c) for t, f, lat, lon, c in decode(GFS)
                               if (lat, lon) == LOCATION]
    if lead or valid.strftime('%Y%m%d%H') != '2015012500':
        raise ValueError('Expected the January 25 00 UTC analysis')
    figure = {int(h): (float(s), float(d))
              for h, _, _, _, s, d in read_rows('figure12.csv')}
    if tuple(figure) != EXTRA:
        raise ValueError('Expected eight Figure 12 readings')
    return column, figure


def pressure_altitude(hpa):
    """Invert the standard atmosphere used by gofast_weather.at in pressure mode."""
    return (1 - (hpa / 1013.25)**(1 / 5.25588)) / (2.25577e-5 * .3048)


def draw(column, figure):
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width='1160', height='758',
                      viewBox='0 0 1160 758', role='img',
                      **{'aria-labelledby': 'title description', 'font-family': 'Arial, Helvetica, sans-serif'})
    ET.SubElement(root, 'title', id='title').text = 'GoFast wind speed and direction by altitude'
    ET.SubElement(root, 'desc', id='description').text = (
        'One candidate GFS profile at 30.5 degrees north, 78 degrees west on January 25, 2015 at 00 UTC. '
        'The line follows modeled heights. Green rings mark five winds assigned standard pressure '
        'altitudes. Orange dots approximate Figure 12. Orange diamonds mark the two winds AARO reports. '
        'This comparison cannot establish the recording date or location.')

    def add(tag, **attrs):
        return ET.SubElement(root, tag, {k.replace('_', '-'): f'{v:.2f}' if isinstance(v, float)
                                        else str(v) for k, v in attrs.items()})

    def label(x, y, text, size=16, color=INK, bold=False, anchor='start'):
        add('text', x=x, y=y, font_size=size, text_anchor=anchor, fill=color,
            font_weight='bold' if bold else 'normal').text = text

    def line(x, y, x2, y2, color=GRID, width=1, **attrs):
        add('line', x1=x, y1=y, x2=x2, y2=y2, stroke=color, stroke_width=width, **attrs)

    def marker(kind, x, y):
        if kind == 'level':
            add('circle', cx=x, cy=y, r=9, stroke=LEVEL, stroke_width=2.5, fill='none')
        elif kind == 'figure':
            add('circle', cx=x, cy=y, r=5, fill=REPORT, stroke='white', stroke_width=1.5)
        else:
            add('path', d=f'M{x:.2f} {y-8:.2f} l8 8 -8 8 -8 -8 Z', fill=REPORT,
                stroke='white', stroke_width=1.5)

    add('rect', x=0, y=0, width=1160, height=758, fill='white')
    label(32, 43, 'GoFast winds at one candidate time and place', 31, bold=True)
    label(33, 74, '25 January 2015 at 00 UTC   ·   30.5° N, 78° W   ·   The recording time and position remain uncertain.', 18, MUTED)
    line(33, 111, 66, 111, MODEL, 3.5)
    label(76, 117, 'GFS at modeled heights')
    marker('level', 302, 111)
    label(322, 117, 'GFS at standard pressure altitudes')
    marker('figure', 632, 111)
    label(646, 117, 'AARO Figure 12 estimates')
    marker('report', 895, 111)
    label(911, 117, 'AARO reported winds', bold=True)
    line(32, 139, 1128, 139)

    def y(feet):
        return BOTTOM - feet * (BOTTOM - TOP) / 35000

    # Include every native height to preserve bends. Interpolate u and v first and then
    # convert to polar coordinates. The model line stops at the ends of the archived profile.
    heights = {h / .3048 for h, _, _ in column} | set(HEIGHTS) | set(EXTRA)
    heights.update(range(500, 34501, 250))
    native = {h / .3048: wind for h, _, wind in column}
    profile = {h: polar(native[h] if h in native else at(column, h)) for h in sorted(heights)}
    levels = {p / 100: polar(wind) for _, p, wind in column}
    panels = [
        ('Wind speed in knots', 103, 20, 130, range(20, 121, 20)),
        ('Wind direction from true north', 661, 245, 305, range(250, 301, 10)),
    ]
    for i, (title, left, lo, hi, ticks) in enumerate(panels):
        def x(value):
            return left + WIDTH * (value - lo) / (hi - lo)

        label(left, 174, title, 20, bold=True)
        for tick in ticks:
            line(x(tick), TOP, x(tick), BOTTOM)
            label(x(tick), BOTTOM+26, str(tick) + ('°' if i else ''), 16, MUTED, anchor='middle')
        for h in sorted(set(range(0, 35001, 5000)) | set(HEIGHTS)):
            highlight = h in HEIGHTS
            if highlight:
                line(left, y(h), left+WIDTH, y(h), '#cd9178', 1.4, stroke_dasharray='5 5')
            else:
                line(left, y(h), left+WIDTH, y(h))
            label(left-15, y(h)+5, f'{h:,}', 15, REPORT if highlight else MUTED, highlight, 'end')
        points = ' '.join(f'{x(pair[i]):.2f},{y(h):.2f}' for h, pair in profile.items())
        add('polyline', points=points, fill='none', stroke=MODEL, stroke_width=3.5,
            stroke_linejoin='round', stroke_linecap='round')
        for p in PRESSURES:
            px, py = x(levels[p][i]), y(pressure_altitude(p))
            marker('level', px, py)
            if i == 0:
                sign = -1 if p == 250 else 1
                label(px+sign*18, py+5, f'{p} hPa', 14, LEVEL, anchor='end' if sign < 0 else 'start')
        for h, pair in figure.items():
            marker('figure', x(pair[i]), y(h))
        for h, pair in zip(HEIGHTS, AARO):
            marker('report', x(pair[i]), y(h))

    label(88, 174, 'Feet', 15, MUTED, True, 'end')
    label(646, 174, 'Feet', 15, MUTED, True, 'end')
    add('rect', x=32, y=679, width=1096, height=58, fill='#eef4f6', rx=5)
    line(580, 690, 580, 726, '#c1d0d7')
    for left, h, report in zip((52, 605), HEIGHTS, AARO):
        label(left, 714, f'{h:,} ft', 18, bold=True)
        for offset, series, pair, color in [(106, 'AARO', report, REPORT), (314, 'GFS', profile[h], MODEL)]:
            label(left+offset, 714, f'{series}  {pair[0]:.0f} kt from {pair[1]:.0f}°', 16, color, True)
    ET.indent(root)
    return ET.tostring(root, encoding='unicode') + '\n'


if __name__ == '__main__':
    OUTPUT.write_text(draw(*inputs()), encoding='utf-8')
