"""Deliberate sensitivity tests of the cloud-only fit. No error probabilities are implied.

The ramp is a change to each image rotation before refitting translations.
The two column tests refit rotations too. Their complements share pixels and
the initial full fit, so the complement errors are descriptive.
"""

import csv
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, diags, hstack
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

ROOT = Path(__file__).resolve().parents[1]


def refit(data, start, angles, use, free):
    # Complex numbers represent (x, y). Keep frame zero fixed.
    i, j, p, q = data
    z, a = start.copy(), angles.copy()
    left, right = i[use], j[use]
    n = len(left)
    graph = csr_matrix((np.ones(n), (left, right)), shape=(len(z), len(z)))
    if connected_components(graph, directed=False, return_labels=False) != 1:
        raise ValueError("Disconnected frame selection")

    def incidence(v, w):
        rows = np.arange(n).repeat(2)
        cols = np.column_stack((left, right)).ravel()
        values = np.column_stack((v, w)).ravel()
        return csr_matrix((values, (rows, cols)), shape=(n, len(z)))[:, 1:]

    translation = incidence(-np.ones(n), np.ones(n))
    for iterations in range(500):
        rot = np.exp(1j * a)
        u, v = rot[i] * p, rot[j] * q
        error = z[j] - z[i] + v - u
        r = error[use]
        # Reweighted Gauss-Newton for isotropic soft L1, scale 1.5 px.
        blocks = [translation, 1j * translation]
        if free:
            blocks.append(incidence(-1j * u[use], 1j * v[use]) / 300)
        jac = hstack(blocks, format="csr")
        adj = jac.conj().T @ diags(1 / np.sqrt(1 + abs(r) ** 2 / 2.25))
        normal = (adj @ jac).real.tocsc().copy()
        step = spsolve(normal, -(adj @ r).real)
        if not np.isfinite(step).all():
            raise ValueError("Singular fit")
        if np.max(abs(step)) < 1e-6:
            break
        changes = np.split(step, len(blocks))
        z[1:] += changes[0] + 1j * changes[1]
        if free:
            a[1:] += changes[2] / 300
    else:
        raise ValueError("Fit did not converge in 500 iterations")

    chord = z[-1] - z[0]
    bow = ((z - z[0]) * chord.conjugate()).imag / abs(chord)
    peak = np.argmax(abs(bow))
    cost = 4.5 * np.sum(np.sqrt(1 + abs(r) ** 2 / 2.25) - 1)

    def rms(e):
        return np.sqrt(np.mean(abs(e) ** 2)) if len(e) else ""

    return {
        "points": n,
        "bow_px": bow[peak],
        "peak_frame": 5 * peak,
        "cost": cost,
        "rms_px": rms(r),
        "complement_rms_px": rms(error[~use]),
        "iterations": iterations,
    }


def run(source, out):
    with (source / "paths.csv").open() as f:
        path = [r for r in csv.DictReader(f) if r["method"] == "images"]
    frames = np.array([int(r["frame"]) for r in path])
    if not np.array_equal(frames, np.arange(0, 1031, 5)):
        raise ValueError("Unexpected image path")
    z = np.array([complex(float(r["x_px"]), float(r["y_px"])) for r in path])
    a = np.radians([float(r["rotation_deg"]) for r in path])
    matches = np.loadtxt(source / "matches.csv", delimiter=",", skiprows=1)
    f0, f1, x, y, u, v = matches[:, :6].T
    i, j = np.searchsorted(frames, [f0, f1])
    if not (np.array_equal(frames[i], f0) and np.array_equal(frames[j], f1)):
        raise ValueError("Unexpected match frames")
    center = complex(317.5, 241.5)
    data = i, j, x + 1j * y - center, u + 1j * v - center

    rows = []
    for degrees in (0, 6, 12, 18):
        angles = a + np.radians(degrees) * frames / frames[-1]
        stats = refit(data, z, angles, np.ones(len(i), dtype=bool), free=False)
        rows.append(dict(test="rotation_ramp", ramp_deg=degrees, **stats))
    for name, use in [("x0_le_229", x <= 229), ("x0_ge_271", x >= 271)]:
        stats = refit(data, z, a, use, free=True)
        rows.append(dict(test=name, ramp_deg="", **stats))

    out.mkdir(parents=True, exist_ok=True)
    with (out / "conditioning.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print("Deliberate sensitivity tests saved to", out / "conditioning.csv")
    return rows


if __name__ == "__main__":
    run(ROOT / "results", ROOT / "out")
