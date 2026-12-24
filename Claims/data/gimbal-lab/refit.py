"""Refit two level flights using the released observer inputs and fixed sweep.
python refit.py /path/to/Sitrec2-2.227.0
"""

import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

here = Path(__file__).resolve().parent
buf = (Path(sys.argv[1]) / "src/gimbalLab/data/Scene.bin").read_bytes()
assert (
    hashlib.sha256(buf).hexdigest()
    == json.loads((here / "inputs.json").read_text())["data/Scene.bin"]
)
d = json.loads(gzip.decompress(buf))
t, tas, bank, alpha, q, h, dep, roll = np.array(d["frame"]).T[:8]
speed = tas * 1852 / 3600
bank, alpha, h, dep, roll = np.deg2rad([bank, alpha, h, dep, roll])


def integral(y):
    return cumulative_trapezoid(y, t, axis=0, initial=0)


def normalize(x):
    return x / np.linalg.norm(x)


def orient(e, n, r):
    return Rotation.from_rotvec(np.column_stack((-n, e, np.zeros_like(e))) / r)


# Bank drives curvature. The nose and the air velocity differ in a bank.
psi = np.deg2rad(d["heading"]) - np.arctan2(np.sin(bank[0]) * np.sin(alpha[0]), np.cos(alpha[0]))
psi += integral(9.80665 * (np.tan(bank) + q / np.cos(bank)) / speed)
wind, frm = d["jet"]
e = integral(speed * np.sin(psi) - wind * np.sin(np.deg2rad(frm)) * 1852 / 3600)
n = integral(speed * np.cos(psi) - wind * np.cos(np.deg2rad(frm)) * 1852 / 3600)
g = orient(e, n, d["C"])
z = np.array([0.0, 0.0, 1.0])
origin = g.apply(z * d["C"])
ray = np.column_stack((np.sin(h) * np.cos(dep), np.cos(h) * np.cos(dep), -np.sin(dep)))
right = np.column_stack((np.cos(h), -np.sin(h), np.zeros_like(h)))
right = Rotation.from_rotvec(roll[:, None] * ray).apply(right)
axes = np.stack([g.apply(a) for a in (right, np.cross(ray, right), ray)], axis=1)
focus = 214 / np.tan(np.deg2rad(0.175))
xy = np.loadtxt(
    here.parent / "straight-centroids.csv", delimiter=",", skiprows=1, usecols=(1, 2)
) - [317.5, 241.5]
assert np.allclose(xy, np.array(d["frame"])[:, 8:10], atol=1e-7)
k = np.arange(len(t))
fit = ~(((k >= 400) & (k <= 500)) | ((k >= 850) & (k <= 930)))
wind_grid = np.genfromtxt(here / "winds.csv", delimiter=",", names=True)
basis = np.polynomial.legendre.legvander(2 * t / t[-1] - 1, 3)


def solve(nm, degree):
    w = np.array(
        [np.interp(nm, wind_grid["nm"], wind_grid[key]) for key in ("east_kt", "north_kt")]
    )

    def run(p):
        start = origin[0] + 1852 * nm * normalize(axes[0, 2] + (p[:2] / focus) @ axes[0, :2])
        axis = np.cross(z, normalize(start))
        turn = Rotation.from_rotvec(normalize(axis) * np.arcsin(np.linalg.norm(axis)))
        theta = np.deg2rad(basis[:, : degree + 1] @ p[3:])
        en = integral((w + p[2] * np.column_stack((np.sin(theta), np.cos(theta)))) * 1852 / 3600)
        r = np.linalg.norm(start)
        path = r * turn.apply(orient(en[:, 0], en[:, 1], r).apply(z))
        local = np.einsum("nij,nj->ni", axes, path - origin)
        return focus * local[:, :2] / local[:, 2:] - xy

    lo = [-100, -100, 90, -540] + [-50] * degree
    hi = [100, 100, 650, 540] + [50] * degree
    # A fresh starting point, independent of the stored solution.
    sol = least_squares(
        lambda p: run(p)[fit].ravel(),
        [0, 0, 350, 140] + [0] * degree,
        x_scale="jac",
        bounds=(lo, hi),
        ftol=1e-10,
        max_nfev=300,
    )
    assert sol.success
    err = np.linalg.norm(run(sol.x), axis=1)
    rms = lambda x: np.sqrt(np.mean(x * x))
    print(nm, degree, sol.x.round(4), np.round([rms(err[fit]), rms(err[~fit]), rms(err)], 3))
    if nm == 50:
        assert abs(rms(err) - {1: 4.825, 3: 2.85}[degree]) < 0.01


for order in (1, 3):
    for distance in (30, 49, 50, 55):
        solve(distance, order)
