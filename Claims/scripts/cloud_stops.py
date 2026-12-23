"""Check near reversals on sightlines from the saved straight level cloud fits. Run in Claims/."""

import argparse
import csv
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import straight as s
from jet import D, FPS, KNOT, NM, Z, bearing, norm, unit

ORIGINAL = s.VEL.copy()
MODELS = json.loads(Path("data/straight-fit.json").read_text())["models"]
TIMING = Path("../Studies/Reconstruction/timing/results/paired")
WINDOWS = json.loads((TIMING / "summary.json").read_text())["windows"]
AXIS = [WINDOWS[i][::2] for i in (0, 2)]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def switches(v, t):
    i = np.flatnonzero((v[1:] > 0) != (v[:-1] > 0))
    return t[i] + (t[i + 1] - t[i]) * v[i] / (v[i] - v[i + 1])


def near(camera, target, start, direction, labels):
    """Intersect the exact synthetic rays with a vertical plane parallel to the wind."""
    cam = (camera - camera[0]) / NM
    rays = unit(target - camera)
    along = bearing(direction)
    normal = bearing(direction + 90)
    den = rays @ normal
    require(np.all(den * den[0] > 0) and min(abs(den)) > 1e-3, "Ill-conditioned projection")
    r = ((start * rays[0] - cam) @ normal) / den
    require(min(r) > 0 and max(r) <= 10, "Outside 10 NM")
    points = cam + r[:, None] * rays
    require(max(abs((points - points[0]) @ normal)) < 1e-9, "Not on line")
    v = np.diff(points, axis=0) * (3600 * FPS / np.diff(labels))[:, None]
    ground = v @ along
    radius_nm = norm(camera[0] + NM * points) / NM
    climb = np.diff(radius_nm) * 3600 * FPS / np.diff(labels)
    t = (labels[1:] + labels[:-1]) / 2
    require(ground[0] > 0, "Wrong initial direction")
    g, a = switches(ground, t), switches(ground + 120, t)
    stats = dict(
        ground=g.tolist(),
        air=a.tolist(),
        closure=100 * (1 - r[-1] / start),
        max_nm=max(r),
        end_nm=r[-1],
        climb_kt=np.interp(np.r_[g, a], t, climb).tolist(),
        min_ground=min(abs(ground)),
        min_air=min(abs(ground + 120)),
    )
    return stats, np.c_[t, ground, ground + 120]


def aircraft(links, x, wind):
    """Recreate the two spherical tracks at the original five-picture cloud anchors."""
    ratio = x[11]
    angle = links.yaw / ratio
    tas = links.tas[:, None] * ratio
    air = tas * np.c_[np.sin(angle), np.cos(angle), np.zeros_like(angle)]
    steps = np.cumsum((air + wind) * (10 / FPS), axis=0)
    pos = np.column_stack([np.interp(s.F, s.F[::2], np.r_[0, p]) for p in steps.T])
    camera = s.track(s.O * Z, pos)
    start = s.O * Z + x[0] * NM * (np.cos(x[3] * D) * bearing(x[7]) + np.sin(x[3] * D) * Z)
    velocity = x[1] * KNOT * bearing(x[2]) + wind
    target = s.track(start, s.T[:, None] * velocity)
    require(np.ptp(norm(target)) < 1e-5, "Change of altitude")
    return camera, target


def measure(links, name, case, start, direction):
    model = MODELS[case]
    x = np.array([model["parameters"][key] for key in s.names])
    wind = -120 * KNOT * bearing(direction)
    drift = wind - ORIGINAL
    original = x.copy()
    cloud = -x[5] * KNOT * bearing(x[6]) + drift
    x[5] = norm(cloud) / KNOT
    x[6] = np.arctan2(-cloud[0], -cloud[1]) / D
    # The archive first needs its original wind subtracted. Only the forward
    # projection below gets a different wind. Restore it after each trial.
    with patch.object(s, "VEL", wind):
        d = links.simulate(x, True)
        fixed = links.simulate(original, True)
        uncorrected = links.simulate(x[:12], True)
    # Roll changes the cloud projection. Keeping both flights fixed must preserve the rays.
    np.testing.assert_array_equal(d["ray"], uncorrected["ray"])
    without_roll = s.interpolate(uncorrected["pos"])
    camera, target = aircraft(links, x, wind)
    require(np.max(norm(unit(target - camera) - d["ray"])) < 1e-10, "Different camera rays")
    require(
        min(d["discr"]) > 0
        and min(d["visible"]) > 0
        and min(d["clearance"]) > 199
        and np.all(d["distance"] > d["range"][links.i]),
        "Cloud visibility",
    )
    pred = s.interpolate(d["pos"])
    err = pred - links.all
    rms = s.rms(err)
    require(max(rms) < 1 and pred[924, 1] > pred[867, 1], "Cloud criterion failed")
    if direction == -35:
        np.testing.assert_allclose(rms, model["rms"], atol=1e-5, rtol=0)
    fractions = s.F[:, None] / s.F[-1]
    chord = s.O * unit(camera[0] + fractions * (camera[-1] - camera[0]))

    def sample(observer, step):
        return near(observer[::step], target[::step], start, direction, s.F[::step] + 1)

    rec, points = sample(camera, 2)
    control, cpoints = sample(chord, 2)
    finer, _ = sample(camera, 1)
    require(len(rec["ground"]) == len(rec["air"]) == 1, "Expected one pair")
    require(not control["ground"] and not control["air"], "Unexpected chord crossing")
    require(10 <= rec["closure"] <= 20, "Range reduction outside comparison band")
    times = [rec["ground"][0], rec["air"][0]]

    def hits(extra):
        return all(lo - extra <= t <= hi + extra for t, (lo, hi) in zip(times, AXIS))

    require(hits(0.5), "Miss after rounding to the nearest frame")
    stats = dict(
        model=case,
        near_start_nm=start,
        wind_from_deg=direction,
        cloud_kt=x[5],
        cloud_from_deg=x[6],
        added_drift_kt=norm(drift) / KNOT,
        far_start_nm=x[0],
        far_end_nm=d["range"][-1],
        alt_ft=d["alt"],
        ground_kt=norm(d["ground"]) / KNOT,
        air_kt=x[1],
        rms_px=rms.tolist(),
        max_px=np.max(abs(err), 0).tolist(),
        local_rms_px=s.rms(norm(d["local"])),
        display_fraction=np.mean(abs(d["hud"]) <= 0.5),
        long_turn_px=(pred[924] - pred[867]).tolist(),
        late_hold_rms_px=s.rms(err[815:951]).tolist(),
        original_cloud_rms_px=s.rms(s.interpolate(fixed["pos"]) - links.all).tolist(),
        without_roll_rms_px=s.rms(without_roll - links.all).tolist(),
        without_roll_long_turn_px=(without_roll[924] - without_roll[867]).tolist(),
        strict=hits(0),
        nearest_frame=hits(0.5),
        ten_frame=rec,
        five_frame=finer,
        chord=control,
    )
    rows = [
        dict(case=name, midpoint=t, ground_kt=g, air_kt=a, chord_ground_kt=cg, chord_air_kt=ca)
        for (t, g, a), (_, cg, ca) in zip(points, cpoints)
    ]
    return stats, rows, pred, without_roll


def recount():
    """Widen both ends of both primary windows symmetrically on the original grid."""
    with (TIMING / "grid.csv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["status"] == "ok" and 10 <= float(r["close_pct"]) <= 20
        ]
    require(len(rows) == 454, "Changed original comparison")

    def count(extra):
        def hit(row, field, window):
            lo, hi = window
            return any(lo - extra <= float(v) <= hi + extra for v in row[field].split()[::2])

        return sum(hit(r, "ground", AXIS[0]) and hit(r, "air", AXIS[1]) for r in rows)

    return [count(extra) for extra in (0, 0.5, 1)]


def compute():
    links = s.Links(group=False)
    require(len(links.i) == 8179 and len(links.all) == 1031, "Measurement count")
    cases = {}
    rows = []
    curves = []
    for name, case, start, az in [
        ("original", "smooth", 7.30, -35),
        ("omitted", "smooth_hold", 7.35, -35),
        ("drift", "smooth", 6.50, -32),
        ("upward", "smooth", 6.60, -32),
        ("tuned", "smooth", 6.425686, -31.867851),
    ]:
        stats, table, pred, without_roll = measure(links, name, case, start, az)
        cases[name] = stats
        rows.extend(table)
        if name in ("original", "omitted", "drift"):
            curves.append(pred)
        if name == "omitted":
            curves.append(without_roll)
    measured = links.all[924] - links.all[867]
    report = dict(turn_measured_px=measured.tolist(), grid_0_half_1_frame=recount(), cases=cases)
    # The last trial deliberately targets the two crossings of the earlier 6 NM example.
    target = json.loads((TIMING / "summary.json").read_text())["examples"]["paired"]
    for key in ["ground", "air"]:
        np.testing.assert_allclose(
            cases["tuned"]["ten_frame"][key], target[key]["crossings"], rtol=0, atol=0.001
        )
    tracks = [
        dict(
            zip(
                "label left up original_left original_up omitted_left omitted_up no_roll_adjustment_left no_roll_adjustment_up drift_left drift_up".split(),
                [i + 1, *v],
            )
        )
        for i, v in enumerate(np.column_stack([links.all, *curves]))
    ]
    return report, rows, tracks


def tidy(v):
    if isinstance(v, dict):
        return {k: tidy(a) for k, a in v.items()}
    if isinstance(v, list):
        return [tidy(a) for a in v]
    return round(float(v), 6) if isinstance(v, (float, np.floating)) else v


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report, rows, tracks = map(tidy, compute())
    folder = Path("out")
    folder.mkdir(exist_ok=True)
    (folder / "cloud-stops.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    for name, table in [("cloud-stops.csv", rows), ("cloud-stop-paths.csv", tracks)]:
        with (folder / name).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    if args.check:
        for name in ["cloud-stops.json", "cloud-stops.csv", "cloud-stop-paths.csv"]:
            require(
                (folder / name).read_bytes() == (Path("data") / name).read_bytes(),
                "Difference in " + name,
            )
        print("All three tables match.")
    for label, case in report["cases"].items():
        v = case["ten_frame"]
        print(
            label, "RMS", case["rms_px"], "labels", v["ground"], v["air"], "closure", v["closure"]
        )


if __name__ == "__main__":
    main()
