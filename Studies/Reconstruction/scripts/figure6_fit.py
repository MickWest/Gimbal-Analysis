"""Fit the camera to the two panels on arXiv 2306.08773v2 p.13.

Run scripts/figure6_movie.py --preview first. Use original
1792 by 1801 embedded image from
pdfimages -f 13 -l 13 -png paper_2306.08773v2.pdf out/fig6/ref
Each fit varies only two view angles, focal length, scale and screen offset.
"""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

here = Path(__file__).resolve().parents[1] / "out" / "fig6"
s = np.load(here / "s.npz")
f, l, g = [s[k] for k in "flg"]
assert np.all(f[:, 2] == 0)
ratio = s["box"] / np.ptp(s["lim"], axis=1)
center = s["lim"].mean(axis=1)
im = np.asarray(Image.open(here / "ref-000.png").convert("RGB"), dtype=np.int16)
assert im.shape == (1801, 1792, 3)
r, gc, b = im.transpose(2, 0, 1)
black = r + gc + b < 100
pink = (r > 232) & (b > 154) & (b < 209) & (gc > 80) & (gc < 142)
color = np.ptp(im, axis=2) > 80


def project(points, params):
    """Matplotlib perspective after aspect normalization, in PDF image pixels."""
    azim, elev, scale, offset_x, offset_y, focal_length = params
    a, e = np.deg2rad([azim, elev])
    ca, ce = np.cos([a, e])
    sa, se = np.sin([a, e])
    # Camera basis rows are right, down, toward the eye.
    V = np.array([[-sa, ca, 0], [se * ca, se * sa, -ce], [ca * ce, sa * ce, se]])
    xyz = ((points - center) * ratio) @ V.T
    return [offset_x, offset_y] + scale * xyz[:, :2] / (10 - xyz[:, 2:] / focal_length)


def biggest(mask, bbox):
    x0, y0, x1, y1 = bbox
    ids, _ = ndimage.label(mask[y0:y1, x0:x1], structure=np.ones((3, 3)))
    m = np.zeros_like(mask)
    m[y0:y1, x0:x1] = ids == (1 + np.bincount(ids.flatten())[1:].argmax())
    return m


def get_top():
    jm = biggest(black, (1312, 935, 1504, 1250))
    pm = biggest(pink, (440, 314, 534, 527))
    fj = np.arange(970, 1242)
    gj = np.arange(344, 510)
    fx = np.array([np.flatnonzero(jm[y]).mean() for y in fj])
    gx = np.array([np.flatnonzero(pm[y]).mean() for y in gj])
    rayy = np.arange(585, 870, 2)

    # Strongest solid red and blue represent latest and earliest rays.
    def rayx(y, color):
        return np.flatnonzero(np.max(abs(im[y] - color), axis=1) < 2).mean()

    first = np.array([rayx(y, [0, 0, 127]) for y in rayy])
    last = np.array([rayx(y, [127, 0, 0]) for y in rayy])

    def err(p):
        F, L, G = [project(v, p) for v in (f, l, g)]

        def at(row):
            u = F[row]
            slope = (L[row, 0] - u[0]) / (L[row, 1] - u[1])
            return u[0] + slope * (rayy - u[1])

        return [
            np.interp(fj, F[::-1, 1], F[::-1, 0]) - fx,
            np.interp(gj, G[77:0:-1, 1], G[77:0:-1, 0]) - gx,
            np.r_[at(1) - first, at(-1) - last],
            np.r_[
                F[0] - [1482, 1242],
                F[-1] - [1331, 946],
                G[1] - [516, 515],
                L[1] - [280, 337],
                L[-1] - [86, 117],
                G[77] - [454, 337],
            ],
        ]

    return err, [-89.7, 87.7, 10830, 784, 675, 0.475]


def get_side():
    jm = biggest(black, (0, 1500, 1650, 1780))
    pm = biggest(pink, (778, 1396, 1323, 1464))

    def centers(mask, start, end):
        # Lower branch extends over the whole track, upper over the hook only.
        lower = []
        upper = []
        for x in range(start, end, 5):
            y = np.flatnonzero(mask[:, x])
            segs = np.split(y, np.where(np.diff(y) > 1)[0] + 1)
            lower.append([x, segs[-1].mean()])
            if len(segs) > 1:
                upper.append([x, segs[0].mean()])
        return np.array(lower), np.array(upper)

    fp = centers(jm, 10, 1630)
    gp = centers(pm, 815, 1285)
    # Leftmost 49 individual early rays remain separated in these 21 scanlines.
    ys = np.arange(1459, 1561, 5)
    observed = []
    for y in ys:
        x = np.flatnonzero(color[y] & ~pink[y])
        xs = np.split(x, np.where(np.diff(x) > 1)[0] + 1)
        observed.append([seg.mean() for seg in xs[:49]])
    ends = np.array(
        [
            [7.5, 1762],
            [1478.5, 1593.7],
            [1640.5, 1636.5],
            [811.5, 1451.9],
            [1213.5, 1413.7],
            [1296.5, 1418.5],
        ]
    )

    def line(path, points):
        k = path[:, 0].argmax()
        vals = []
        for subset, ref in [
            (path[: k + 1], points[0]),
            (path[: k - 1 : -1], points[1]),
        ]:
            vals.extend(ref[:, 1] - np.interp(ref[:, 0], subset[:, 0], subset[:, 1]))
        return np.array(vals)

    def err(p):
        F, L, G = [project(v, p) for v in (f, l, g[1:])]
        u = F[1:50]
        d = L[1:50] - u
        pred = u[:, 0] + (ys[:, None] - u[:, 1]) * d[:, 0] / d[:, 1]
        corners = [F[0], F[-1], F[F[:, 0].argmax()], G[0], G[-1], G[G[:, 0].argmax()]]
        return [
            line(F, fp),
            line(G, gp),
            (pred - observed).ravel(),
            (corners - ends).ravel(),
        ]

    return err, [-33.34, 2.87, 58000, 874, 1513, 0.172]


def fit(generator):
    err, p = generator()
    fit = optimize.least_squares(lambda x: np.concatenate(err(x)), p)
    print(generator.__name__, fit.x)
    for key, res in zip(
        ("Jet", "Target", "Rays", "Endpoints"), err(fit.x), strict=True
    ):
        print(key, "points", len(res), "RMS", np.mean(res**2) ** 0.5, "px")
    print("Jet max X frame", 1 + 10 * project(f, fit.x)[:, 0].argmax())
    return fit.x


if __name__ == "__main__":
    print("limits", s["lim"], "box", s["box"])
    for gen in (get_top, get_side):
        fit(gen)
