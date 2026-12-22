"""Project a common cloud layer for two published reconstructions and sensitivity runs.
No network, video or upstream code needed once the frozen input tables exist."""

import argparse
import csv
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "katana"))
from registration import CENTER, fit_poses

S = ROOT / "input"
F = 428 / (2 * np.tan(np.deg2rad(0.35) / 2))
GRID = np.arange(0, 1031, 5)
MODEL = GRID + 1
START, END = 164, 188
WINDOW = slice(START, END + 1)
NM = 1852.0
FT = 0.3048
R = 6371000.0
O = R + 25000 * FT


def load(name):
    return np.genfromtxt(S / (name + ".csv"), delimiter=",", names=True)


def write(path, table):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(table)
        w.writerows(zip(*table.values(), strict=True))


def norm(a):
    return np.linalg.norm(a, axis=-1)


def rms(a):
    return np.sqrt(np.mean(np.square(a)))


def unit(a):
    return a / norm(a)[:, None]


def angles(d):
    return np.arctan2(d[:, 0], d[:, 1]), np.arctan2(d[:, 2], norm(d[:, :2]))


def ray(y, e):
    return np.column_stack([np.cos(e) * np.sin(y), np.cos(e) * np.cos(y), np.sin(e)])


def interp(a):
    return np.column_stack([np.interp(GRID, GRID[::2], x) for x in a.T])


def horizontal(a):
    return np.array([np.sin(a), np.cos(a)])


def change(a):
    return a[END] - a[START]


def models(t):
    c = np.column_stack([t[k] for k in ("x", "y", "z")])
    assert np.array_equal(t["frame"], MODEL[::2])
    y = (t["heading_angle"] + t["Az_smth"] + t["LoS_smth"]) * 3.14159 / 180
    e = t["El"] * 3.14159 / 180
    dirs = {}
    details = {}
    for key in ["near", "far"]:
        g = np.column_stack([t[key + "_" + a] for a in "xyz"])
        g[0] = c[0] + t[key + "_nm"][0] * ray(y, e)[0]
        d = unit(g - c)
        np.testing.assert_allclose(d, ray(y, e), rtol=0, atol=2e-14)
        dirs[key] = ray(*[np.interp(GRID, GRID[::2], a) for a in angles(d)])
        details[key] = {
            "range_nm_821_941": norm(g - c)[[82, 94]].tolist(),
            "gain_ft": (g[94, 2] - g[82, 2]) * 6076.12,
            "horizontal_nm_821_941": norm((g - c)[:, :2])[[82, 94]].tolist(),
        }
        if key == "near":
            hd = norm((g - c)[:, :2])
            details["gain_if_fixed_elevation_ft"] = (
                (hd[94] - hd[82]) * np.tan(e[82]) * 6076.12
            )
    details["max_cross_product"] = np.max(
        norm(np.cross(dirs["near"][::2][1:], dirs["far"][::2][1:]))
    )
    # Illustrative level jets with constant air velocity. Only heading is fitted, to the horizontal bearings.
    airframe = np.column_stack([t["x2"], t["y2"]])
    for kt in [300, 340, 375, 450]:

        def separation(heading, kt=kt):
            a = np.tile(30 * dirs["near"][0], (len(c), 1))
            a[:, :2] += horizontal(heading) * (kt * GRID[::2, None] / 108000) - airframe
            return a

        def cost(heading):
            return np.mean((angles(separation(heading))[0] - y) ** 2)

        fit = minimize_scalar(
            cost,
            bounds=(y[0] - np.pi / 4, y[0] + np.pi / 4),
            method="bounded",
            options={"xatol": 1e-12},
        )
        assert fit.success
        key = "jet" + str(kt)
        dirs[key] = unit(interp(separation(fit.x)))
        details[key] = {
            "air_heading_deg": np.rad2deg(fit.x),
            "azimuth_rms_deg": np.rad2deg(np.sqrt(fit.fun)),
            "end_nm": norm(separation(fit.x))[-1],
        }
    return interp(c) * NM, dirs, details


def rotate(xy, theta):
    x, y = (xy - CENTER).T
    co, si = np.cos(theta), np.sin(theta)
    return np.column_stack([co * x - si * y, si * x + co * y])


def rolls(display):
    b = np.deg2rad(display["bank_deg"])
    a = np.deg2rad(display["azimuth_deg"])
    p = np.deg2rad(3.6) / np.cos(b)
    e = np.deg2rad(-2.0)
    up = np.column_stack([np.sin(b), -np.cos(b) * np.sin(p), np.cos(b) * np.cos(p)])
    right = np.column_stack([np.cos(a), -np.sin(a), np.zeros_like(a)])
    top = np.column_stack(
        [-np.sin(a) * np.sin(e), -np.cos(a) * np.sin(e), np.full_like(a, np.cos(e))]
    )
    return {
        "projected": np.arctan2(np.sum(up * right, axis=1), np.sum(up * top, axis=1)),
        "additive": b + np.arctan(np.tan(p) * np.sin(a)),
    }


def camera(d, offset):
    # Roll has been undone. Aim the camera so the measured centroid lies exactly on the target ray.
    y, e = angles(d)
    a, b = offset.T / F
    pitch = np.arctan(b) + np.arcsin(
        np.sin(e) * np.sqrt((1 + a * a + b * b) / (1 + b * b))
    )
    heading = y - np.arctan2(a, np.cos(pitch) + b * np.sin(pitch))
    look = ray(heading, pitch)
    right = np.column_stack([np.cos(heading), -np.sin(heading), np.zeros_like(e)])
    B = np.stack([right, np.cross(look, right), look], axis=2)
    np.testing.assert_allclose(
        unit(look + B[:, :, 0] * a[:, None] + B[:, :, 1] * b[:, None]),
        d,
        rtol=0,
        atol=2e-14,
    )
    return B


def fit(p, q, frames0, frames1, offset):
    # Equivariant to first rotating each image by its prescribed angle.
    pairs = np.column_stack([p + CENTER, q + CENTER])
    bounds = np.r_[
        0, np.flatnonzero((np.diff(frames0) != 0) | (np.diff(frames1) != 0)) + 1, len(p)
    ]
    edges = [
        {"f0": frames0[a], "f1": frames1[a], "matches": pairs[a:b]}
        for a, b in itertools.pairwise(bounds)
    ]
    z, stat, _ = fit_poses(
        edges,
        initial=np.zeros((len(GRID), 3)),
        fixed_angles=np.zeros(len(GRID)),
        max_iterations=65,
    )
    assert stat["iterations"] < 65
    centers = z[:, 1:]
    position = (centers + offset) * [1, -1]
    return position - position[0], centers[:, 1] * -1


def inputs(grid, rule, cut=15):
    f = np.maximum(0, GRID - (2 if grid == "panels" else 0))
    m = load(("padded_" if grid == "panels" else "") + "matches")
    t = load("target")
    t = t[np.searchsorted(t["frame"], f)]
    assert np.array_equal(t["frame"], f)
    theta = rolls(load("display"))[rule][f]
    xy = np.column_stack([t["x_" + str(cut)], t["y_" + str(cut)]])
    offset = rotate(xy, theta)
    a, b = m["f0"].astype(int), m["f1"].astype(int)
    i, j = a // 5, b // 5
    p = rotate(np.column_stack([m["x0"], m["y0"]]), theta[i])
    q = rotate(np.column_stack([m["x1"], m["y1"]]), theta[j])
    motion, center = fit(p, q, a, b, offset)
    return {
        "f": f,
        "a": a,
        "b": b,
        "i": i,
        "j": j,
        "p": p,
        "q": q,
        "offset": offset,
        "obs": motion,
        "center": center,
        "theta": theta,
    }


def project(C, d, inp, surface, alt, wind, from_deg):
    i, j, p = inp["i"], inp["j"], inp["p"]
    dt = (GRID[j] - GRID[i]) / 30
    B = camera(d, inp["offset"])
    if surface == "sphere":
        # Interpret the same sightline angles in each observer's local horizontal basis.
        turn = Rotation.from_rotvec(np.column_stack([-C[:, 1], C[:, 0], C[:, 2]]) / O)
        C = turn.apply([0.0, 0.0, O])
        B = turn.as_matrix() @ B
    u = np.einsum("nij,nj->ni", B[i], np.column_stack([p / F, np.ones(len(i))]))
    vel = -wind * NM / 3600 * horizontal(np.deg2rad(from_deg))
    if surface == "fixed":
        displacement = u
        r = None
    elif surface == "flat":
        depth = FT * (25000 - alt)
        factor = -depth / u[:, 2]
        assert np.all(factor > 0)
        r = factor * norm(u)
        displacement = factor[:, None] * u + (C[i] - C[j])
        displacement[:, :2] += dt[:, None] * vel
    elif surface == "sphere":
        radius = R + FT * alt
        aa = norm(u) ** 2
        bb = np.sum(C[i] * u, axis=1)
        cc = O**2 - radius**2
        disc = bb**2 - aa * cc
        assert np.all((disc > 0) & (bb < 0))
        factor = cc / (-bb + np.sqrt(disc))
        r = factor * norm(u)
        points = C[i] + factor[:, None] * u
        w = np.array([-vel[1], vel[0], 0]) / radius
        points = Rotation.from_rotvec(dt[:, None] * w).apply(points)
        np.testing.assert_allclose(norm(points), radius, rtol=0, atol=1e-6)
        assert np.all(np.sum(points * (C[j] - points), axis=1) > 0)
        displacement = points - C[j]
    else:
        raise ValueError(surface)
    v = np.einsum("nji,nj->ni", B[j], displacement)
    assert np.all(v[:, 2] > 0)
    pred = F * v[:, :2] / v[:, 2, None]
    track, _ = fit(p, pred, inp["a"], inp["b"], inp["offset"])
    return track, pred, r


def timing(t):
    low = int(np.argmin(t["near_smooth_kt"]))
    assert low == 89
    minimum = np.nanargmin(t["horiz_air_kt"])
    np.testing.assert_allclose(
        t["near_smooth_kt"][low], t["horiz_air_kt"][low : low + 10].mean()
    )
    values = {
        "label": t["frame"][low],
        "mean": t["near_smooth_kt"][low],
        "first": t["frame"][low - 1],
        "last": t["frame"][low + 9],
        "center": t["frame"][low + 4],
        "lowest_interval": [t["frame"][minimum - 1], t["frame"][minimum]],
        "lowest_horizontal": t["horiz_air_kt"][minimum],
        "lowest_3d": np.nanmin(t["air_3d_kt"]),
    }
    for key in ["ground_along_kt", "air_along_kt", "air_upwind_kt"]:
        a = t[key]
        values[key] = t["frame"][:-1][a[:-1] * a[1:] < 0].tolist()
    return values


def main(out):
    out.mkdir(exist_ok=True, parents=True)
    t = load("tracks")
    c, dirs, run = models(t)
    run["timing"] = timing(t)
    panels = load("panels")
    gaps = []
    for l in [821, 881, 941]:
        r = panels[panels["label"] == l]
        for k in ["sky_corr", "cloud_corr"]:
            assert r["source"][np.argmax(r[k])] == l - 3
        gaps.append(r["gap_px"][r["source"] == l - 3].item())
    run["guide_px"] = gaps
    data = inputs("panels", "projected")
    obs = data["obs"]
    run["num_matches"] = len(data["i"])
    run["num_pairs"] = len(set(zip(data["i"], data["j"])))
    run["center_up"] = change(data["center"])
    run["panels_cut20_projected_px"] = change(
        inputs("panels", "projected", 20)["obs"][:, 1]
    )
    run["tracks_measured"] = {}
    tracks = {
        "label": MODEL,
        "wmv_panel_grid": data["f"],
        "original_wmv_grid": GRID,
        "observed_x": obs[:, 0],
        "observed_up": obs[:, 1],
        "center_up": data["center"],
    }
    for grid in ["panels", "original"]:
        for rule in ["projected", "additive"]:
            for cut in [10, 15, 30] if grid == "panels" else [10, 20, 30]:
                ser = inputs(grid, rule, cut)["obs"][:, 1]
                key = f"{grid}_{rule}_{cut}"
                tracks[key] = ser
                run["tracks_measured"][key] = change(ser)
    assert abs(change(obs[:, 1]) - 4.556) < 0.001
    assert abs(run["tracks_measured"]["original_projected_20"] - 4.3922) < 0.001
    t0 = MODEL[WINDOW] - 881
    yy = obs[WINDOW, 1] - obs[START, 1]
    run["shape"] = {}
    for name, x in [
        ("line", t0),
        ("step", t0 >= 0),
        ("line_plus_step", np.c_[t0, t0 >= 0]),
    ]:
        X = np.column_stack([np.ones(len(t0)), x])
        beta = np.linalg.lstsq(X, yy, rcond=None)[0]
        run["shape"][name] = {"coefficients": beta.tolist(), "rms": rms(yy - X @ beta)}
    configs = [("fixed", 0, 0, 0)]
    for surface in ["flat", "sphere"]:
        for alt in [14000, 15000, 16000, 17000]:
            for wind, az in [(0, 0), (17, -65), (120, -35)]:
                configs.append((surface, alt, wind, az))
    stats = []
    max_diff = 0.0
    for surface, alt, wind, az in configs:
        prefix = "fixed" if surface == "fixed" else f"{surface}_{alt}_{wind}"
        baseline = prefix in ["fixed", "flat_15000_17", "sphere_15000_17"]
        # All main paths are run separately. Controls are illustrative flat-Earth jets.
        for name, ds in dirs.items():
            if name.startswith("jet") and surface != "flat" and surface != "fixed":
                continue
            pred, q, r = project(c, ds, data, surface, alt, wind, az)
            if r is not None:
                assert np.min(r) > 31.5 * NM
            if name == "near":
                near = pred
            if name == "far":
                max_diff = max(max_diff, abs(near - pred).max())
                np.testing.assert_allclose(near, pred, atol=1e-6, rtol=0)
            if baseline:
                tracks[prefix + "_" + name + "_up"] = pred[:, 1]
                tracks[prefix + "_" + name + "_x"] = pred[:, 0]
            err = pred - obs
            loc = q - data["q"]
            inwindow = (data["a"] >= 820) & (data["b"] <= 940)
            stats.append(
                {
                    "key": prefix,
                    "path": name,
                    "surface": surface,
                    "cloud_alt_ft": alt or "",
                    "wind_kt": wind,
                    "wind_from_deg": az if wind else "",
                    "median_range_nm": np.median(r[inwindow]) / NM
                    if r is not None
                    else "",
                    "rise_px": change(pred[:, 1]),
                    "dx_px": change(pred[:, 0]),
                    "rise_error_px": change(err[:, 1]),
                    "rise_rms_px": rms(err[WINDOW, 1] - err[START, 1]),
                    "local_x_rms_px": rms(loc[inwindow, 0]),
                    "local_y_rms_px": rms(loc[inwindow, 1]),
                    "full_rise_px": pred[-1, 1],
                    "full_dx_px": pred[-1, 0],
                    "full_up_rms_px": rms(err[:, 1]),
                    "full_local_x_rms_px": rms(loc[:, 0]),
                    "full_local_y_rms_px": rms(loc[:, 1]),
                }
            )
    run["max_diff_both_axes_px"] = max_diff
    run["window_pairs"] = len(set(zip(data["a"][inwindow], data["b"][inwindow])))
    run["window_matches"] = int(inwindow.sum())
    run["fixed_simple_px"] = (t["El"][94] - t["El"][82]) * 428 / 0.35
    run["direct_change_xy"] = change(obs).tolist()
    run["full_change_xy"] = obs[-1].tolist()
    # Is the target on the original optical axis? Repeat without importing the measured centering offsets.
    run["centering_check"] = {}
    for cfg in [
        ("fixed", 0, 0, 0),
        ("flat", 15000, 17, -65),
        ("sphere", 15000, 17, -65),
    ]:
        pred, _, _ = project(
            c, dirs["near"], dict(data, offset=np.zeros_like(data["offset"])), *cfg
        )
        run["centering_check"][cfg[0]] = change(pred[:, 1])
    with (out / "sensitivity.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(stats[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(stats)
    write(out / "tracks.csv", tracks)
    relative = {
        k: v[WINDOW] - v[START]
        if k not in ["label", "wmv_panel_grid", "original_wmv_grid"]
        else v[WINDOW]
        for k, v in tracks.items()
    }
    write(out / "figure9.csv", relative)
    (out / "checks.json").write_text(json.dumps(run, indent=2, allow_nan=False) + "\n")
    print(
        "Measured, frame 821 to 941",
        run["direct_change_xy"],
        "max near vs far discrepancy",
        max_diff,
    )
    for r in stats:
        if r["key"] in ["fixed", "flat_15000_17", "sphere_15000_17"]:
            print(
                r["key"],
                r["path"],
                "rise, x, RMS vertical, full rise",
                *[
                    round(r[k], 3)
                    for k in ["rise_px", "dx_px", "rise_rms_px", "full_rise_px"]
                ],
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    main(parser.parse_args().out)
