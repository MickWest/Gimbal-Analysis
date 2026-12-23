"""Two rotations and two reconstructed stops. Python 3.11 and Reconstruction requirements.

Use --check to recompute offline. With --input also verify the derived aircraft and
bearing table against the pinned upstream data. Never executes external source code.
"""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import root

HERE = Path(__file__).resolve().parents[1]
STUDY = HERE.parent
CLAIMS = STUDY.parents[1] / "Claims/data"
SAVED = HERE / "results/paired"
D = 3.14159 / 180  # match the original program
RATE = 30.0
MARKS = [(690, 731), (785, 835), (835, 950), (950, 1001)]
BASE = np.arange(1, 1032, 10)
TABLE_HASH = "f1f7e3365dbdf8281d9d9566f392aff5adcae460431b8357a81f8394e3822a55"


def require(ok, name):
    if not ok:
        raise ValueError(name)


def csv_text(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def derive(path):
    """Convert the upstream table to the inputs for the corrected-bearing model."""
    require(sha256(path.read_bytes()).hexdigest() == TABLE_HASH, "Wrong input table")
    frame, bank, az, count, ias = np.loadtxt(path, skiprows=1).T
    require(np.array_equal(frame, BASE), "Sample clock")
    tas = np.interp(ias, [238, 239, 240, 241, 242], [363, 364, 366, 367, 369])
    # With cloud correction the smoothed azimuth and heading changes cancel.
    bearing = -np.mean(az[:5]) - 0.35 * (count - count[0])
    return csv_text(
        [
            dict(
                frame=int(f),
                bank_deg=b,
                true_kt=int(v),
                bearing_anchor_deg="" if np.isnan(a) else round(a, 8),
            )
            for f, b, v, a in zip(frame, bank, tas, bearing)
        ]
    )


def measurements(shift=0):
    """Repeat the four image windows. For shifted fixed references use the main selection."""
    rows = np.genfromtxt(STUDY / "data/axis.csv", names=True, delimiter=",")
    out = []
    keys = ["angle_deg"] if shift else [k for k in rows.dtype.names if k.startswith("angle_deg")]
    for key in keys:
        a = rows[key]
        med = np.median(np.lib.stride_tricks.sliding_window_view(a, 5), axis=1)
        turns = []
        for lo, hi in MARKS:
            before, after = [np.median(a[i - 1 - shift : i + 20 - shift]) for i in (lo, hi)]
            labels = np.arange(lo + 20, hi + 1)
            progress = (med[labels - 3 - shift] - before) / (after - before)
            turns.append([int(labels[np.flatnonzero(progress >= u)[0]]) for u in (0.1, 0.5, 0.9)])
        out.append(turns)
    previous = json.loads((CLAIMS / "checks.json").read_text())["Axis"]["late"]
    require(
        len(out) == (1 if shift else 9) and (shift or out[0] == [x["crossings"] for x in previous]),
        "Image timings",
    )
    return out


def unit(deg):
    return np.stack((np.sin(deg * D), np.cos(deg * D)), axis=-1)


def paper(step=10, curved=False, scale=1.0):
    """Aircraft before wind drift and 3D unit vectors. Distances in NM."""
    samples = np.genfromtxt(SAVED / "inputs.csv", delimiter=",", names=True)
    f = np.arange(1, 1032, step)
    bank = np.interp(f, BASE, samples["bank_deg"])
    speed = np.interp(f, BASE, samples["true_kt"]) * scale
    yaw = np.cumsum(1091 * np.tan(bank[:-1] * D) / speed[:-1] * step / RATE)
    xy = np.cumsum(unit(yaw) * speed[1:, None] * step / (3600 * RATE), axis=0)
    aircraft = np.vstack(([0.0, 0.0], xy))
    bearing = samples["bearing_anchor_deg"]
    valid = np.isfinite(bearing)
    anchors = (BASE[valid], bearing[valid])
    az = PchipInterpolator(*anchors)(f) if curved else np.interp(f, *anchors)
    el = (-2 + 0.05 * (f - 1) / 1040) * D
    return f, aircraft, np.c_[unit(az) * np.cos(el[:, None]), np.sin(el)]


def solve(scene, starts, wind, offset=0, knots=120.0):
    """Solve all positions on one fixed line for each starting range."""
    f, aircraft, ray = scene
    up = unit(wind)
    ground_cam = aircraft - (f - 1)[:, None] * knots * up / (RATE * 3600)
    along = unit(wind + offset)
    normal = np.array([along[1], -along[0]])
    denominator = ray[:, :2] @ normal
    if np.min(abs(denominator)) < 1e-9 or np.any(denominator * denominator[0] <= 0):
        return None
    distance = (
        np.asarray(starts)[:, None] * (ray[0, :2] @ normal) - ground_cam @ normal
    ) / denominator
    position = ground_cam @ along + distance * (ray[:, :2] @ along)
    height = distance * ray[:, 2]
    return distance, position, height


def velocity(values, step):
    # The published program has no frame 1 target point in its speed calculation.
    return np.diff(values[:, 1 if step == 10 else 0 :], axis=1) * (3600 * RATE / step)


def crossings(v, step):
    """Linear zero of signed interval speeds at their midpoints. Retain all switches."""
    # A fitted zero may round to either side of zero across solvers. Assign it to the first nonpositive sample.
    v = np.where(abs(v) < 1e-7, 0.0, v)
    i = np.flatnonzero((v[:-1] > 0) != (v[1:] > 0))
    shared = (i + (2 if step == 10 else 1)) * step + 1
    interpolated = shared - step / 2 + step * v[i] / (v[i] - v[i + 1])
    return shared, interpolated


def events(scene, starts, wind, knots=120.0):
    step = scene[0][1] - 1
    result = solve(scene, starts, wind, knots=knots)
    if result is None:
        return [dict(start_nm=float(s), wind_deg=float(wind), status="parallel") for s in starts]
    distance, along, _ = result
    g = velocity(along, step)
    a = g + knots
    rows = []
    for i, s in enumerate(starts):
        r = distance[i]
        reason = (
            "behind"
            if r.min() <= 0
            else "beyond"
            if r.max() > 10 + 1e-9
            else "direction"
            if g[i, 0] <= 0
            else "ok"
        )
        row = dict(start_nm=float(s), wind_deg=float(wind), status=reason)
        if reason == "ok":
            row.update(max_nm=float(r.max()), close_pct=float(100 * (1 - r[-1] / s)))
            for name, v in [("ground", g[i]), ("air", a[i])]:
                if step == 10:
                    avg = np.convolve(abs(v), np.full(10, 0.1), mode="valid")
                    row[name + "_mean"] = int(np.argmin(avg) * 10 + 61)
                shared, x = crossings(v, step)
                row[name] = x.tolist()
                row[name + "_boundary"] = shared.tolist()
                j = int(np.argmin(abs(v)))
                row[name + "_min"] = float((1.5 if step == 10 else 0.5) * step + 1 + step * j)
                row[name + "_kt"] = float(abs(v[j]))
        rows.append(row)
    return rows


def grid(scene, low=6.0, ds=0.1, da=1.0, knots=120.0):
    starts = np.round(np.arange(low, 10 + ds / 2, ds), 6)
    return [r for w in np.arange(-70, 70 + da / 2, da) for r in events(scene, starts, w, knots)]


def closure(r):
    return r["status"] == "ok" and 10 <= r["close_pct"] <= 20


def hit(r, which, span, key=""):
    if r["status"] != "ok":
        return False
    v = r[which + key]
    # Initial velocities are positive, so crossings 0, 2, ... are positive to negative.
    values = [v] if key in ("_min", "_mean") else v[::2]
    return any(span[0] <= f <= span[-1] for f in values)


def score(rows, pair, key=""):
    first, third = pair
    g = [r for r in rows if hit(r, "ground", first, key)]
    a = [r for r in rows if hit(r, "air", third, key)]
    both = [r for r in g if hit(r, "air", third, key)]
    clean = [r for r in both if len(r["ground"]) == len(r["air"]) == 1]
    return dict(paths=len(rows), ground=len(g), air=len(a), both=len(both), single=len(clean))


def pair(windows, shift=0):
    return [[t + shift for t in windows[i]] for i in (0, 2)]


def track(scene, start, wind, offset=0.0, knots=120.0, search=False):
    """Follow one example. Optionally check the original 0.0001 NM angular search."""
    f, aircraft, rays = scene
    h = f[1] - 1
    up = unit(wind)
    aim = unit(wind + offset)
    normal = np.array([aim[1], -aim[0]])
    cam = aircraft - (f - 1)[:, None] * (knots / (RATE * 3600)) * up
    r = solve(scene, [start], wind, offset, knots)[0][0]
    xy = cam + r[:, None] * rays[:, :2]
    require(np.max(abs((xy - xy[0]) @ normal)) < 1e-9, "Departed from the ground line")
    if search:
        require(h == 10, "Search step")
        r[0] = start
        for i in range(1, len(f)):
            candidates = np.arange(r[i - 1] - 0.05, r[i - 1] + 0.05, 0.0001)
            pts = cam[i] + candidates[:, None] * rays[i, :2]
            x, y = (pts - xy[i - 1]).T
            delta = abs(np.arctan(x / y) / D - (wind + offset))
            j = int(delta.argmin())
            require(0 < j < len(delta) - 1, "Angular search boundary")
            xy[i], r[i] = pts[j], candidates[j]
    require(np.min(r) > 0, "Behind observer")
    xyz = np.c_[xy, r * rays[:, 2]]
    g = velocity(xyz[None, :, :], h)[0]
    air = g[:, :2] + knots * up
    line = (xy - xy[0]) @ aim
    k = 1 if h == 10 else 0
    times = f[k:-1] + h / 2
    gs = g[:, :2] @ aim
    av = air @ aim
    points = np.c_[
        times, gs, av, np.linalg.norm(g[:, :2], axis=1), np.linalg.norm(air, axis=1), g[:, 2]
    ]

    def details(v, magnitude):
        shared, zero = crossings(v, h)
        j = int(magnitude.argmin())
        return dict(
            boundaries=shared.tolist(),
            crossings=zero.tolist(),
            vertical_at_crossing_kt=np.interp(zero, times, g[:, 2]).tolist(),
            min_kt=magnitude[j],
            min_frame=times[j],
            min_3d_kt=float(np.min(np.hypot(magnitude, g[:, 2]))),
        )

    report = dict(
        start_nm=start,
        wind_from_deg=wind,
        offset_deg=offset,
        wind_kt=knots,
        min_nm=r.min(),
        max_nm=r.max(),
        end_nm=r[-1],
        close_pct=100 * (1 - r[-1] / start),
        max_step_nm=max(abs(np.diff(r))),
        max_off_line_m=np.max(abs((xy - xy[0]) @ normal)) * 1852,
        ground=details(gs, points[:, 3]),
        air=details(av, points[:, 4]),
    )
    if h in (1, 10):
        for key, i in [("ground", 3), ("air", 4)]:
            mean = np.convolve(points[:, i], np.full(100 // h, h / 100), mode="valid")
            report[key]["lowest_100_frame_mean_kt"] = mean.min()
            report[key]["mean_center"] = int(mean.argmin()) * h + int(f[k]) + 50
    if h == 1:
        report["small_returns_m"] = [
            float((line[b - 1] - line[a - 1]) * 1852)
            for a, b in zip(
                report["ground"]["boundaries"][1::2], report["ground"]["boundaries"][2::2]
            )
        ]
    return report, points


def fit_zeros(curved, target):
    """Fit two free inputs to zeros over two one-frame intervals, after seeing the events."""
    scene = paper(1, curved)

    def residual(q):
        distance, angle = q
        _, x, _ = solve(scene, [distance], angle)
        g = velocity(x, 1)[0]
        return np.array([g[720], g[target - 1] + 120])

    fit = root(residual, [6, -26])
    require(fit.success and max(abs(fit.fun)) < 1e-6, "Two constraints not met")
    return tuple(fit.x)


def control(straight, case, start):
    """Reconstruct one of the archived synthetic level sources in the initial local frame."""
    table = np.genfromtxt(
        CLAIMS / "coryat-sources.csv", names=True, delimiter=",", dtype=None, encoding="utf8"
    )
    group = table[table["case"] == case]
    require(np.array_equal(group["wmv"] + 1, BASE), "Control labels")

    def xyz(key):
        return np.column_stack([group[key + "_" + c + "_m"] for c in "xyz"])

    cam = xyz("control" if straight else "camera")
    far = xyz("far")
    require(np.ptp(np.linalg.norm(far, axis=1)) < 1e-4, "Far altitude")
    rays = (far - cam) / np.linalg.norm(far - cam, axis=1)[:, None]
    up = unit(-35)
    normal = np.array([up[1], -up[0]])
    observer = (cam - cam[0]) / 1852
    denom = rays[:, :2] @ normal
    require(min(abs(denom)) > 1e-3 and (denom * denom[0] > 0).all(), "Bad control sightline")
    distance = ((start * rays[0, :2] - observer[:, :2]) @ normal) / denom
    require(np.min(distance) > 0 and np.max(distance) < 10, "Control range")
    apparent = observer + distance[:, None] * rays
    require(np.max(abs((apparent[:, :2] - apparent[0, :2]) @ normal)) < 1e-9, "Control line")
    factor = (30000 / 1001) * 3600 / 10
    truth = np.diff(far[:, :2], axis=0) / 1852 * factor
    real = np.linalg.norm(truth, axis=1)
    real_air = np.linalg.norm(truth + 120 * up, axis=1)
    require(np.min(real) > 0 and np.min(real_air) > 0, "Source stopped")
    g = np.diff(apparent[:, :2] @ up) * factor
    times = BASE[:-1] + 5

    # This synthetic series has a real first sample at label 1.
    def switches(v):
        i = np.flatnonzero((v[:-1] > 0) != (v[1:] > 0))
        return (times[i] + 10 * v[i] / (v[i] - v[i + 1])).tolist()

    return (
        dict(
            ground=switches(g),
            air=switches(g + 120),
            min_ground_kt=min(abs(g)),
            min_air_kt=min(abs(g + 120)),
            start_nm=distance[0],
            end_nm=distance[-1],
            max_nm=max(distance),
            close_pct=100 * (1 - distance[-1] / distance[0]),
            real_min_ground_kt=min(real),
            real_min_air_kt=min(real_air),
        ),
        np.c_[times, g, g + 120, real, real_air],
    )


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [rounded(x) for x in value]
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return round(float(value), 6)
    return value


def bump():
    """First upward excursion relative to the preceding 20 WMV pictures, positive y down."""
    table = np.genfromtxt(CLAIMS / "straight-centroids.csv", delimiter=",", names=True)
    require(np.array_equal(table["wmv"], np.arange(1031)), "Centroid clock")
    out = []
    for key in ("y", "y_alternate"):
        y = table[key]
        displacement = np.median(y[695:715]) - y
        start = 715 + np.flatnonzero(displacement[715:724] > 1)[0]
        end = start + np.flatnonzero(displacement[start:] <= 1)[0] - 1
        peak = start + np.argmax(displacement[start : end + 1])
        out.append(dict(wmv=[start, peak, end], up_pixels=displacement[peak]))
    return out


def continuous():
    """Differentiate a continuously interpolated reconstruction. No interval averages."""
    samples = np.genfromtxt(SAVED / "inputs.csv", delimiter=",", names=True)

    def tas(t):
        return np.interp(t, BASE, samples["true_kt"])

    def rates(t, state):
        bank = np.interp(t, BASE, samples["bank_deg"])
        speed = tas(t)
        return np.r_[1091 * np.tan(bank * D) / speed / RATE, unit(state[0]) * speed / (3600 * RATE)]

    # End each integration at a bank/speed observation. Derivatives of those
    # interpolants can jump at knots, making a single adaptive solve less stable.
    pieces = []
    initial = np.zeros(3)
    for t0, t1 in zip(BASE, BASE[1:]):
        solution = solve_ivp(
            rates,
            (t0, t1),
            initial,
            method="DOP853",
            max_step=1,
            rtol=1e-11,
            atol=1e-12,
            dense_output=True,
        )
        require(solution.success, "Observer integration")
        pieces.append(solution.sol)
        initial = solution.y[:, -1]

    bearing = samples["bearing_anchor_deg"]
    ok = np.isfinite(bearing)
    az = PchipInterpolator(BASE[ok], bearing[ok])

    def motion(t, start, angle):
        up = unit(angle)
        n = np.array([up[1], -up[0]])
        state = np.empty((3, len(t)))
        interval = np.searchsorted(BASE[1:], t)
        for i in np.unique(interval):
            select = interval == i
            state[:, select] = pieces[i](t[select])
        cam = state[1:].T - (t - 1)[:, None] * 120 * up / (3600 * RATE)
        observer_v = unit(state[0]) * tas(t)[:, None] - 120 * up
        ray = unit(az(t))
        # Horizontal unit direction and its derivative per hour.
        dray = np.column_stack((ray[:, 1], -ray[:, 0])) * (az(t, 1) * D * 3600 * RATE)[:, None]
        el = D * (-2 + 0.05 * (t - 1) / 1040)
        den = ray @ n
        require(min(abs(den)) > 1e-9 and (den * den[0] > 0).all(), "Continuous intersection")
        rho = (start * np.cos(-2 * D) * (unit(az(1)) @ n) - cam @ n) / den
        # Normal velocity vanishes everywhere on the specified line.
        fixed = observer_v + rho[:, None] * dray
        radial = -(fixed @ n) / den
        ground = (fixed + radial[:, None] * ray) @ up
        climb = radial * np.tan(el) + rho * D * 0.05 * 3600 * RATE / 1040 / np.cos(el) ** 2
        return rho / np.cos(el), ground, ground + 120, climb

    results = []
    for target in [np.array([721.5, 871.5]), np.array([718.5, 871.5]), np.array([722.0, 891.0])]:

        def residual(q):
            _, g, a, _ = motion(target, *q)
            return [g[0], a[1]]

        fit = root(residual, [6, -26], tol=1e-10)
        require(fit.success and max(abs(fit.fun)) < 1e-6, "Continuous residual")
        start, angle = fit.x
        r, g, a, _ = motion(np.linspace(1, 1031, 10301), *fit.x)
        _, left_g, left_a, _ = motion(target - 0.1, *fit.x)
        _, right_g, right_a, _ = motion(target + 0.1, *fit.x)
        require(left_g[0] > 0 > right_g[0] and left_a[1] > 0 > right_a[1], "No reversal")
        results.append(
            dict(
                labels=target.tolist(),
                start_nm=start,
                wind_deg=angle,
                min_nm=r.min(),
                max_nm=r.max(),
                close_pct=100 * (1 - r[-1] / start),
                switches=[np.count_nonzero(np.diff(v > 0)) for v in (g, a)],
                residual_kt=fit.fun.tolist(),
                climb_kt=motion(target, *fit.x)[3].tolist(),
            )
        )
    return results


def matches(rows, spans, key=""):
    return {
        (r["start_nm"], r["wind_deg"])
        for r in rows
        if closure(r) and hit(r, "ground", spans[0], key) and hit(r, "air", spans[1], key)
    }


def run():
    scene = paper()
    measurements_all = measurements()
    main = measurements_all[0]
    spans = pair(main)
    all_rows = grid(scene)
    usable = [r for r in all_rows if r["status"] == "ok"]
    subset = list(filter(closure, all_rows))
    counts = {
        s: sum(row["status"] == s for row in all_rows)
        for s in sorted({r["status"] for r in all_rows})
    }
    tests = {}
    for key in ("", "_boundary", "_min", "_mean"):
        tests[key or "crossing"] = score(subset, spans, key)
    tests["all_valid"] = score(usable, spans)
    tests["paper_markers"] = score(subset, [[715, 725], [861, 920]])
    tests["other_alignment"] = score(subset, pair(main, 2))
    refixed = pair(measurements(2)[0])
    tests["fixed_reference"] = dict(windows=refixed, **score(subset, refixed))
    tests["6_to_8"] = score([r for r in subset if r["start_nm"] <= 8], spans)
    broad = grid(scene, low=1)
    tests["unrestricted_closure_1_to_10"] = score([r for r in broad if r["status"] == "ok"], spans)
    tests["1_to_10"] = score(list(filter(closure, broad)), spans)
    main_pairs = matches(subset, spans)
    overlap = {"with_mean": len(main_pairs & matches(subset, spans, "_mean"))}
    for label, ds, da in [("main", 0.1, 1.0), ("fine", 0.05, 0.5)]:

        def scan(name, model):
            selected = list(filter(closure, grid(model, ds=ds, da=da)))
            tests[name] = score(selected, spans)
            tests[name + "_min"] = score(selected, spans, "_min")
            return matches(selected, spans)

        original = main_pairs if label == "main" else scan("fine", scene)
        common = original
        for style, curved in [("linear", False), ("smooth", True)]:
            name = ("fine_" if label == "fine" else "") + (
                "smooth_bearing" if curved else "one_frame"
            )
            current = scan(name, paper(1, curved))
            overlap[label + "_" + style] = len(original & current)
            common = common & current
        overlap[label + "_common"] = sorted(common)
    centroids = bump()
    for shift in [0, 2]:
        first = [v + shift + 1 for v in centroids[0]["wmv"]]
        tests["upward_" + str(shift + 1)] = score(subset, [first, pair(main, shift)[1]])
        tests["interval_min_" + str(shift + 1)] = score(subset, pair(main, shift), "_min")
    tests["slower_1_to_10"] = score(list(filter(closure, grid(paper(scale=0.99), low=1))), spans)
    for scale in [0.99, 1.01]:
        tests["observer_" + str(scale)] = score(
            list(filter(closure, grid(paper(scale=scale)))), spans
        )
    for speed in (100, 110, 130, 140):
        tests["wind_" + str(speed)] = score(list(filter(closure, grid(scene, knots=speed))), spans)
    air_after = [r["air"][0] for r in subset if hit(r, "ground", spans[0]) and r["air"]]
    rotations = [
        dict(run=i + 1, offset=shift + 1, windows=pair(m, shift), **score(subset, pair(m, shift)))
        for i, m in enumerate(measurements_all)
        for shift in (0, 2)
    ]
    shifts = [dict(shift=d, **score(subset, pair(main, d))) for d in range(-100, 101, 10)]
    combinations = [
        dict(first=i + 1, second=j + 1, **score(subset, [main[i], main[j]]))
        for i in range(4)
        for j in range(i + 1, 4)
    ]
    tracks = {}
    timeseries = []
    for name, source, tune, offset, search in [
        ("paper_default", scene, (8, -35), 15, True),
        ("default_line", scene, (8, -35), 15, False),
        ("wind_change", scene, (8, -28), 8, False),
        ("shift_40", scene, (8, -25.9), 2.9, False),
        ("paired", scene, (6, -26), 0, False),
        ("paired_search", scene, (6, -26), 0, True),
        ("paired_fine", paper(1), (6, -26), 0, False),
        ("paired_smooth", paper(1, True), (6, -26), 0, False),
        ("fit", paper(1), fit_zeros(False, 875), 0, False),
        ("fit_smooth", paper(1, True), fit_zeros(True, 871), 0, False),
        ("fit_middle", paper(1), fit_zeros(False, 890), 0, False),
    ]:
        result, points = track(source, *tune, offset=offset, search=search)
        tracks[name] = result
        if name == "paper_default":
            model = np.genfromtxt(HERE / "results/model.csv", names=True, delimiter=",")[2:]
            for n, key in enumerate(
                [
                    "midpoint",
                    "ground_along_kt",
                    "air_along_kt",
                    "ground_kt",
                    "air_kt",
                    "vertical_kt",
                ]
            ):
                np.testing.assert_allclose(points[:, n], model[key], atol=0.00001, rtol=0)
        for v in points:
            timeseries.append(
                dict(
                    example=name,
                    midpoint=v[0],
                    ground_along_kt=v[1],
                    air_along_kt=v[2],
                    ground_kt=v[3],
                    air_kt=v[4],
                    vertical_kt=v[5],
                )
            )
    controls = {}
    control_rows = []
    for name, straight, case, start in [
        ("turn", False, "nominal", 9),
        ("chord", True, "nominal", 9),
        ("turn_9.2", False, "nominal", 9.2),
        ("chord_9.2", True, "nominal", 9.2),
        ("smooth_7.2", False, "smooth", 7.2),
        ("smooth_7.3", False, "smooth", 7.3),
    ]:
        controls[name], points = control(straight, case, start)
        for v in points:
            control_rows.append(
                dict(
                    observer=name,
                    midpoint=v[0],
                    apparent_ground_along_kt=v[1],
                    apparent_air_along_kt=v[2],
                    true_ground_kt=v[3],
                    true_air_kt=v[4],
                )
            )
    # Known failures. The default has crosswind. Stop times must occur on the same path.
    require(
        tracks["default_line"]["air"]["min_kt"] >= 120 * abs(np.sin(15 * D)) - 1e-8,
        "Lost crosswind",
    )
    require(
        score(
            [
                dict(status="ok", ground=[720], air=[950]),
                dict(status="ok", ground=[760], air=[900]),
            ],
            spans,
        )["both"]
        == 0,
        "Combined two different paths",
    )
    require(not controls["chord"]["ground"] and not controls["chord"]["air"], "Chord should miss")
    for name in ("fit", "fit_smooth", "fit_middle"):
        for key in ("ground", "air"):
            require(tracks[name][key]["min_kt"] < 1e-6, "Fitted horizontal residual")
    report = dict(
        exclusions=counts,
        windows=main,
        tests=tests,
        centroids=centroids,
        overlap=overlap,
        continuous=continuous(),
        air_after_first=[len(air_after), min(air_after), max(air_after)],
        rotations=rotations,
        shifts=shifts,
        combinations=combinations,
        examples=tracks,
        controls=controls,
    )
    columns = [
        "start_nm",
        "wind_deg",
        "status",
        "max_nm",
        "close_pct",
        "ground",
        "air",
        "ground_boundary",
        "air_boundary",
        "ground_min",
        "air_min",
        "ground_kt",
        "air_kt",
        "ground_mean",
        "air_mean",
    ]
    grid_rows = []
    for record in all_rows:
        row = rounded(record)
        grid_rows.append(
            {
                k: " ".join(map(str, row[k])) if isinstance(row.get(k), list) else row.get(k, "")
                for k in columns
            }
        )
    return {
        "summary.json": json.dumps(rounded(report), indent=2, allow_nan=False) + "\n",
        "grid.csv": csv_text(grid_rows),
        "examples.csv": csv_text(rounded(timeseries)),
        "control.csv": csv_text(rounded(control_rows)),
    }


def compare(x, y, path):
    """Allow last-place numerical variation. Counts, keys, labels and array shapes stay exact."""
    if type(x) is not type(y):
        raise ValueError(path)
    if isinstance(x, dict):
        require(x.keys() == y.keys(), path)
        for k in x:
            compare(x[k], y[k], path + "." + k)
    elif isinstance(x, list):
        require(len(x) == len(y), path)
        for i, (a, b) in enumerate(zip(x, y)):
            compare(a, b, path + f"[{i}]")
    elif isinstance(x, float):
        require(abs(x - y) <= 1.01e-6, path)
    else:
        require(x == y, path)


def verify(name, data):
    saved = (SAVED / name).read_text()
    if saved == data:
        return
    if name.endswith(".json"):
        compare(json.loads(saved), json.loads(data), name)
    else:

        def cells(text):
            for row in csv.reader(io.StringIO(text)):
                values = []
                for cell in row:
                    try:
                        values.append([float(x) for x in cell.split()] if "." in cell else cell)
                    except ValueError:
                        values.append(cell)
                yield values

        compare(list(cells(saved)), list(cells(data)), name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Pinned Data_Banking-Az-nFov file")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.input:
        require(derive(args.input) == (SAVED / "inputs.csv").read_text(), "Derived inputs changed")
    output = run()
    if args.check:
        for name, data in output.items():
            verify(name, data)
        print(
            "All joint timing results and controls agree within one unit in the last decimal place."
        )
    else:
        args.out.mkdir(parents=True, exist_ok=True)
        for name, data in output.items():
            (args.out / name).write_text(data)
        print("Wrote", ", ".join(output))


if __name__ == "__main__":
    main()
