"""Re-fit cloud translations and test the effect of leveling, scale and parallax.

Use the Katana environment. All inputs are saved measurement tables.
A positive imaginary coordinate in a fitted translation points down.
"""

from pathlib import Path
import json
import sys
import numpy as np
from numpy import arctan, arctan2, cos, sin, tan, deg2rad as rad, rad2deg as deg
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve

RESULTS = Path(__file__).resolve().parents[1] / "Studies/Katana/results"
SCALE = 0.35 / 428
DT = 1001 / 30000
EARTH = 6371e3 + 7620
G = 9.80665


def table(name):
    return np.loadtxt(RESULTS / (name + ".csv"), delimiter=",", skiprows=1).T


def angles(roll, azimuth, pitch0=3.6, elevation=-2):
    # In the right/forward/up basis, U is the unit vector normal to the wings.
    b, a, e = rad(roll), rad(azimuth), rad(elevation)
    p = rad(pitch0) / cos(b)
    bank_pitch = b + arctan(tan(p) * sin(a))
    u_right = sin(b) * cos(a) + cos(b) * sin(p) * sin(a)
    u_up = -sin(e) * (sin(b) * sin(a) - cos(b) * sin(p) * cos(a)) + cos(e) * cos(b) * cos(p)
    return dict(additive=bank_pitch, projected=arctan2(u_right, u_up))


def fit(matches, theta, *, lens=False):
    # Rotation as complex multiplication. Each edge observes t[j]-t[i].
    f1, f2, x1, y1, x2, y2 = matches[:6]
    i, j = (f1 / 5).astype(int), (f2 / 5).astype(int)
    n = i.size
    if not (np.all(f1 == 5 * i) and np.all(f2 == 5 * j)):
        raise ValueError("Unexpected frame sampling")
    turn = np.exp(1j * theta)

    def position(x, y, frame):
        z = turn[frame] * (x - 317.5 + 1j * (y - 241.5))
        if lens:
            # Angular offsets (right and down) of rays about the center, in nominal pixels.
            focal = 214 / tan(rad(0.175))
            z = (
                np.arctan(z.real / focal) + 1j * np.arctan(z.imag / np.hypot(focal, z.real))
            ) / rad(SCALE)
        return z

    b = position(x1, y1, i) - position(x2, y2, j)
    row = np.arange(n)
    d = csr_matrix(
        (np.r_[-np.ones(n), np.ones(n)], (np.r_[row, row], np.r_[i, j])), shape=(n, len(theta))
    )[:, 1:]  # t[0]=0
    w = np.ones(n)
    old = np.zeros(len(theta) - 1, complex)
    for it in range(100):
        dt = d.T.multiply(w).tocsr()
        t = spsolve(dt @ d, dt @ b)
        err = d @ t - b
        if np.max(abs(t - old)) < 1e-7:
            break
        old = t
        w = 1 / np.sqrt(1 + (abs(err) / 1.5) ** 2)
    else:
        raise RuntimeError("IRLS convergence failed")
    return np.r_[0j, t], np.sqrt(np.mean(abs(err) ** 2)), it + 1


def compare():
    display = table("display")
    main = table("matches")
    bank, az = display[3:5, ::5]
    if main.shape[1] != 8179 or not np.array_equal(display[0], np.arange(1031)):
        raise ValueError("Unexpected input length")
    base = angles(bank, az)
    # Reference positions and RMS errors are used only for comparison after each fit.
    refs = json.loads((RESULTS / "streaks.json").read_text())
    bank_ref = json.loads((RESULTS / "summary.json").read_text())["fits"]["bank"]
    refs["bank"] = {"end_px": bank_ref["dy_px"], "rms_px": bank_ref["rms_px"]}
    gaps = []
    paths = {}

    def solve(name, pairs, rules, lens=False):
        drops = {}
        for label, rotation in rules.items():
            path, rms, _ = fit(pairs, rotation, lens=lens)
            drops[label] = path[-1].imag * SCALE
            if name == "baseline":
                paths[label] = path
                delta_y = abs(path[-1].imag - refs[label]["end_px"])
                delta_rms = abs(rms - refs[label]["rms_px"])
                print(f"{label} absolute differences: y {delta_y:.8f} px, RMS {delta_rms:.8f} px")
                if not (delta_y < 1 and delta_rms < 0.01):
                    raise ValueError(f"Recheck {label} endpoint and RMS")
                print(
                    f"{label} y {path[-1].imag:.6f} px, RMS {rms:.6f} px, "
                    f"rotation to zero {deg(arctan2(path[-1].imag, -path[-1].real)):.5f} deg"
                )
        a, p = drops["additive"], drops["projected"]
        print(f"{name}: {a:.7f} / {p:.7f} deg, gap {a - p:.7f}")
        gaps.append(a - p)

    solve("baseline", main, base | {"bank": rad(bank), "streak": -rad(table("streaks")[4])})
    solve("pinhole", main, base, True)
    for source in ("padded_matches", "lk_31", "lk_41", "lk_51"):
        solve(source, table(source), base)
    for label, mask in [
        ("upper", main[3] < 337),
        ("lower", main[3] >= 337),
        ("5 frames", main[1] - main[0] == 5),
        ("10–15 frames", main[1] - main[0] > 5),
    ]:
        solve(label, main[:, mask], base)
    for pitch in (2.6, 3.6, 4.6):
        for offset in (-0.5, 0, 0.5):
            if (pitch, offset) != (3.6, 0):
                solve(f"pitch {pitch} bank offset {offset}", main, angles(bank + offset, az, pitch))
    for offset in (-1, -0.5, 0.5, 1):
        solve(f"common roll {offset}", main, {k: v + rad(offset) for k, v in base.items()})
    print(f"Nominal-scale gap {min(gaps):.6f} to {max(gaps):.6f} deg")
    dy = (paths["additive"] - paths["projected"]).imag
    print(f"Fraction of final gap at frame 495: {dy[99] / dy[-1]:.6f}")
    for fov, width in [(0.30, 428), (0.35, 428), (0.40, 428), (0.35, 640)]:
        gap = dy[-1] * fov / width
        print(f"{fov} deg / {width} px, baseline gap {gap:.7f} deg")
        gaps.append(gap)
    if min(gaps) <= 0.2:
        raise ValueError("A tested gap fell to 0.20 degrees or less")
    parallax(display, paths)


def parallax(display, paths):
    """Integrate local rates for a succession of patches at the same effective range."""
    bank, az = rad(display[3:5])
    forward = np.trapezoid(cos(az), dx=DT)
    transverse = np.trapezoid(sin(az), dx=DT)
    bank_sum = G * np.trapezoid(tan(bank), dx=DT)
    e = rad(2.1)
    for name, inv_r in [("flat", 0), ("sphere", 1 / EARTH)]:
        for speed in (160, 170, 180, 190, 200):
            turn = bank_sum / speed + az[-1] - az[0]
            for km in (25, 50, 100, 150):
                d = 1000 * km
                down = deg(speed * forward * (sin(e) * cos(e) / d - inv_r))
                right = deg(speed * transverse * (1 / d - tan(e) * inv_r))
                print(name, speed, km, f"cloud down {down:.5f} right {right:.5f} deg")
                for label in ("additive", "projected"):
                    end = paths[label][-1] * SCALE
                    error = end.real / cos(rad(2)) + right - deg(turn)
                    print(
                        f"  {label} camera down {end.imag + down:.6f}, azimuth error {error:.6f} deg"
                    )


def active_width():
    """Check for dark margins using the same decoder as the measurement pipeline."""
    sys.path.insert(0, str(RESULTS.parent / "scripts"))
    from extract import decode

    sampled = np.stack([frame[40:440:4, :] for frame in decode()])
    brightness = np.percentile(sampled, 95, axis=(0, 1))
    for cutoff in (10, 20, 30, 50):
        cols = np.flatnonzero(brightness >= cutoff)
        print(f"Threshold {cutoff}: columns {cols[0]}–{cols[-1]}, span {cols[-1] - cols[0] + 1}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--width"]:
        active_width()
    elif len(sys.argv) == 1:
        compare()
    else:
        sys.exit("Usage: python3 verification/leveling.py [--width]")
