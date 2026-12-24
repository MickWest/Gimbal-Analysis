"""Bending of fixed rays through a horizontally uniform Jacksonville profile.
Use the spherical ray invariant to integrate distance between the two heights.
The dry density law is an approximation. The balloon sampled a different place.
"""

from pathlib import Path
import csv
import numpy as np
from scipy.optimize import brentq
from numpy import sin, cos, arctan2, sqrt

here = Path(__file__).resolve().parent
R = 6371000.0
obs = 7620.0
deg = np.pi / 180


def geometric(s, h, factor):
    A = factor * R
    a = s / A
    return arctan2(A + obs - (A + h) * cos(a), (A + h) * sin(a)) / deg


def trace(z, p, T, s, h, coeff=267e-6, nodes=20):
    z = z / (1 - z / R)
    ok = np.isfinite(z + p + T) & (z < 11000)
    idx = np.argsort(z[ok])
    z = z[ok][idx]
    nr = 1 + coeff * (p[ok][idx] / 101325) * (293.15 / T[ok][idx])
    assert z[0] < h < obs < z[-1] and (np.diff(z) > 0).all()

    def invariant(x):
        return (R + x) * np.interp(x, z, nr)

    edges = np.r_[h, z[(z > h) & (z < obs)], obs]
    assert np.all(np.diff(invariant(edges)) > 0)
    xx, ww = np.polynomial.legendre.leggauss(nodes)
    half = np.diff(edges)[:, None] / 2
    # Square-root coordinate for the grazing end of the lowest interval.
    v = (xx + 1) / 2
    x = edges[:-1, None] + 2 * half * v**2
    weight = ww * 2 * half * v
    a = invariant(x)

    def distance(b):
        return np.sum(weight * R * b / ((R + x) * sqrt((a - b) * (a + b))))

    b = brentq(lambda b: distance(b) - s, 0, invariant(h))
    return np.arccos(b / invariant(obs)) / deg


def main():
    s = np.genfromtxt(here / "USM00072206_2015-01-25_00Z.csv", delimiter=",", names=True)
    profile = s["geopotential_height_m"], s["pressure_Pa"], s["temperature_C"] + 273.15
    with (here / "bending.csv").open() as f:
        data = [row for row in csv.DictReader(f) if row["profile"] == "JAX"]
    assert len(data) == 5
    for row in data:
        x = float(row["along_ground_m"])
        h = float(row["height_m"])
        vacuum, standard = geometric(x, h, 1), geometric(x, h, 7 / 6)
        d = trace(*profile, x, h)
        assert abs(trace(*profile, x, h, 0) - vacuum) < 1e-8
        assert abs(trace(*profile, x, h, nodes=32) - d) < 1e-8
        for name, value in [("vacuum", vacuum), ("seven_sixths", standard), ("profile_deg", d)]:
            assert abs(value - float(row[name])) < 1e-8
        print(row["point"], np.round([vacuum, standard, d, (d - standard) * 428 / 0.35], 5))


if __name__ == "__main__":
    main()
