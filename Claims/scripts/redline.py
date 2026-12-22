"""S01. Re-measure the Navy source and the red-line overlay separately, at Claims/."""
import csv
import json
from pathlib import Path
import subprocess as sp
import sys

import cv2 as cv
import numpy as np

cv.setNumThreads(1)
out = Path("out")
out.mkdir(exist_ok=True)
clip = "local/Marik-red-line.mp4"
wmv = "local/GIMBAL.wmv"
start, stop = 867, 924   # zero-based, third turn in data/checks.json
center = np.array([317.5, 241.5])
ring = np.array([317.5, 182.5])


def read(name):
    with open("data/" + name + ".csv") as f:
        return list(csv.DictReader(f))


def save(name, records):
    with (out / (name + ".csv")).open("w") as f:
        w = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        w.writeheader()
        for row in records:
            w.writerow({k: round(float(v), 5) if isinstance(v, (float, np.floating)) else v
                        for k, v in row.items()})


def centroid(a, threshold):
    n, labels, stats, means = cv.connectedComponentsWithStats((a <= threshold).astype(np.uint8))
    assert n >= 2
    j = 1 + stats[1:, 4].argmax()
    y, x = np.nonzero(labels == j)
    v = np.linalg.eigh(np.cov([x, y]))[1][:, -1]
    angle = (np.degrees(np.arctan2(v[1], v[0])) + 90) % 180 - 90
    return means[j], angle, len(x)


def edited():
    # Time stamps of decoded pictures, including the irregular end of the edit.
    times = json.loads(sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", clip]))["frames"]
    assert len(times) == 350
    v = cv.VideoCapture(clip)
    records = []
    for i in range(266):
        ok, f = v.read()
        assert ok and f.shape == (720, 1152, 3)
        if i < 60:
            continue
        # Follow the raised corner of the moving tile. Earlier copies are frozen.
        y, x = np.where(f[130:240, :, 1] > 72)
        apex = round(np.median(x[y < y.min() + 3]))
        g = cv.cvtColor(f, cv.COLOR_BGR2GRAY)
        roi = g[330:370, apex - 55:apex + 20]
        (px, py), axis, area = centroid(roi, 38)
        assert 30 < area < 200 and 3 < px < 72
        px, py = px + apex - 55, py + 330
        # Red chroma in a clear zone of the line, then two arm stripes.
        red = (f[310:330, 216:365, 2].astype(float) - f[310:330, 216:365, 1]).mean(1)
        line = np.mean(np.flatnonzero(red > .8 * red.max())) + 310
        a = dict(edit_zero=i, seconds=float(times[i]["best_effort_timestamp_time"]),
                 red_peak_y=line, patch_x=px, patch_y=py, area=area, angle_deg=axis)
        for threshold in (26, 50):
            p, angle, _ = centroid(roi, threshold)
            a["patch_y_" + str(threshold)] = p[1] + 330
            a["angle_" + str(threshold)] = angle
        for channel, gray in (("luma", g), ("green", f[:, :, 1])):
            # Same-row background removes most of the translucent red overlay.
            # Use the bright ridge, local three-row center of light.
            for side, sign in (("left", -1), ("right", 1)):
                cx = round(px - 22)
                band = gray[310:330, cx + sign * np.arange(21, 43)].mean(1)
                bg = gray[310:330, cx + sign * np.arange(56, 76)].mean(1)
                h = band - bg
                peak = 1 + h[1:-1].argmax()
                rows = np.arange(peak - 1, peak + 2)
                val = np.maximum(0, h[rows] - np.median(h))
                a[side + "_" + channel] = 310 + np.average(rows, weights=val)
            a["arms_" + channel] = (a["left_" + channel] + a["right_" + channel]) / 2
        a["gap"] = py - a["arms_luma"]
        records.append(a)
    v.release()
    save("red-edit", records)
    return records


def decode():
    raw = sp.check_output(["ffmpeg", "-cpuflags", "0", "-v", "error", "-i", wmv, "-map", "0:v:0",
        "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "-"])
    return np.frombuffer(raw, np.uint8).reshape(1031, 480, 640)


def poses(law):
    rows = [r for r in read("orientation_paths") if r["method"] == law]
    assert [int(r["frame"]) for r in rows] == list(range(0, 1031, 5))
    return np.column_stack([np.interp(np.arange(1031), np.arange(0, 1031, 5),
            [float(r[k]) for r in rows]) for k in ("x_px", "y_px", "rotation_deg")])


def highpass(f):
    p = f[104:262, 231:405].astype(np.float32)
    return p - cv.GaussianBlur(p, (0, 0), 2)


def source():
    frames = decode()
    endpoint_matches(frames)
    hp = np.array([highpass(f) for f in frames])
    tpl = np.median(hp[:, 66:92, 72:102], axis=0)
    for f in hp:
        response = cv.matchTemplate(f[61:97, 67:107], tpl, cv.TM_CCOEFF_NORMED)
        assert cv.minMaxLoc(response)[3] == (5, 5)
    axis, hud = read("axis"), read("display")
    y, x = np.mgrid[104:262, 231:405]
    dx, dy = x - ring[0], y - ring[1]
    data = []
    for i in range(705, 1016):
        c, s = np.cos(np.deg2rad(-float(hud[i]["bank_deg"]))), np.sin(np.deg2rad(-float(hud[i]["bank_deg"])))
        t, d = c*dx + s*dy, -s*dx + c*dy
        points = dict(center=center, ring=ring)
        for threshold in (10, 15, 20):
            arms = []
            for sign in (-1, 1):
                inside = (np.abs(d) < 6) & (sign*t > 29) & (sign*t < 73)
                w = np.maximum(hp[i][inside].astype(float) - threshold, 0)**2
                arms.append(np.average(np.c_[x[inside], y[inside]], weights=w, axis=0))
            points["arms" if threshold == 15 else "arms_" + str(threshold)] = np.mean(arms, axis=0)
            if threshold == 15:
                points["left"], points["right"] = arms
        for threshold in (10, 20, 30):
            p, _, area = centroid(frames[i, 216:261, 299:337], threshold)
            assert 65 < area < 400
            points["patch" if threshold == 20 else "patch_" + str(threshold)] = p + [299,216]
        data.append((i, points))
    rows = []
    for law in ("additive", "projected"):
        pose = poses(law)
        for i, points in data:
            x0, y0, angle = pose[i]
            # Native array coordinates increase down. Report registered heights up.
            c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
            r = dict(wmv_zero=i, method=law, label=i+1, seconds=i*1001/30000,
                     roll_ccw=-angle, axis_cw=float(axis[i]["angle_deg"]), center_x=x0)
            for name, point in points.items():
                xp, yp = point - center
                r[name + "_up"] = -y0 - s*xp - c*yp
                if name in ("arms", "patch"):
                    r[name + "_x"] = x0 + c*xp - s*yp
                    r[name + "_native_x"], r[name + "_native_y"] = point
            r["gap"] = r["arms_up"] - r["patch_up"]
            r["arms_relative_center"] = r["arms_up"] - r["center_up"]
            rows.append(r)
    save("red-native", rows)
    return rows


def endpoint_matches(frames):
    """Align cloud crops directly over the 57-frame gap without using any path translations."""
    results = []
    for law in ("projected", "additive"):
        pose = poses(law)
        def level(i):
            m = cv.getRotationMatrix2D(tuple(center), -pose[i, 2], 1)
            m[:, 2] += np.array([280, 180]) - center
            return cv.warpAffine(frames[i], m, (560, 460)).astype(np.float32)
        a, b = level(start), level(stop)
        for x, y, w, h in [(175,237,150,75), (175,237,150,43), (175,280,150,32),
                           (175,235,72,60), (250,235,72,60), (150,275,145,51)]:
            scores = cv.matchTemplate(b[y-12:y+h+12,x+75:x+w+120], a[y:y+h,x:x+w], cv.TM_CCOEFF_NORMED)
            _, peak, _, (p,q) = cv.minMaxLoc(scores)
            assert 0 < q < scores.shape[0]-1 and 0 < p < scores.shape[1]-1
            l, k, r = scores[q-1:q+2, p]
            dy = q - 12 + .5 * (l-r)/(l-2*k+r)
            results.append(dict(law=law, x=x, y=y, width=w, height=h, corr=peak, right=p+75, down=dy))
    save("red-direct", results)


def turn(v, a, b):
    lo, hi = np.median(v[a:a+21]), np.median(v[b:b+21])
    return [next(i for i in range(a+20,b+1) if
                 (np.median(v[i-2:i+3])-lo)/(hi-lo) >= q) for q in (.1, .5, .9)]


def summary(edit, native):
    def col(data, name):
        return np.array([float(r[name]) for r in data])

    report = {}
    t = col(edit, "edit_zero").astype(int)
    report["edit_turn_zero"] = {key: [int(t[i]) for i in turn(col(edit,key),70,185)]
                                for key in ("angle_deg","angle_26","angle_50")}
    report["edit_medians"] = {i: {k: float(np.median(col(edit,k)[abs(t-i)<=3]))
        for k in ("seconds","red_peak_y","patch_y","patch_y_26","patch_y_50","left_luma",
                  "right_luma","arms_luma","arms_green","gap")}
        for i in (130,150,160,162,185,217,220,237)}
    h = read("figure6-height")
    labels = col(h,"frame")
    def ends(v):
        return np.interp([start+1,stop+1], labels, v)
    def diff(v):
        return float(v[-1] - v[0])
    d = col(h,"horizontal_nm")
    el = np.deg2rad(ends(col(h,"model_elevation_deg")))
    height = col(h,"model_gain_ft")
    low = height.argmin()
    assert np.all(np.diff(height[low:])>0)
    report["paper"] = dict(low_label=int(labels[low]),gain_ft=diff(ends(height)),
        fixed_el_gain_ft=6076.12*diff(ends(d))*np.tan(el[0]))
    # Same azimuths and endpoint depths as check.py, replacing only the intervening range law.
    tr = read("figure6-tracks")[1:]
    obs, target = [np.column_stack([col(tr,p+"_"+k+"_nm") for k in ("x","y")]) for p in ("jet","object")]
    linear = np.linspace(d[1],d[-1],len(obs))
    rays = target - obs
    alt = obs + (linear/np.linalg.norm(rays,axis=1))[:,None]*rays
    np.testing.assert_allclose(alt[[0,-1]], target[[0,-1]], atol=1e-6)
    along = np.diff(alt,axis=0)*10800 @ [np.sin(np.deg2rad(-20)),np.cos(np.deg2rad(-20))]
    alt_d = np.interp([start+1,stop+1],labels[1:],linear)
    report["linear_depth"] = dict(min_ground_along_kt=along.min(),
        min_air_along_kt=along.min()+120*np.cos(np.deg2rad(15)),gain_ft=6076.12*diff(alt_d*np.tan(el)))
    for law in ("projected","additive"):
        data = [r for r in native if r["method"]==law]
        i = col(data,"wmv_zero").astype(int)
        def pair(name):
            return col(data, name)[np.isin(i,[start,stop])]
        axis = col(data,"axis_cw")
        assert list(i[turn(axis,834-i[0],949-i[0])]) == [start,890,stop]
        level = axis - col(data,"roll_ccw")
        res = {"leveled_turn_zero": [int(f) for f in i[turn(level,834-i[0],949-i[0])]]}
        for k in data[0]:
            if k.endswith("_up") or k in ("gap","arms_relative_center","patch_x"):
                res[k] = diff(pair(k))
        angles = np.deg2rad(-2+.35/428*pair("center_up"))
        gain = 6076.12*diff(ends(d)*np.tan(angles))
        fixed = 6076.12*diff(ends(d))*np.tan(angles[0])
        res.update(gain_ft=gain, fixed_el_ft=fixed, angle_ft=gain-fixed,
                   linear_gain_ft=6076.12*diff(alt_d*np.tan(angles)),
                   level_opening_m=1852*ends(d)[0]*(np.tan(angles[0])/np.tan(angles[1])-1),
                   tilt_to_flatten_patch_deg=np.degrees(np.arctan2(res["patch_up"],-res["patch_x"])))
        report[law] = res
    cleaned = json.loads(json.dumps(report), parse_float=lambda x: round(float(x),5))
    (out/"red-summary.json").write_text(json.dumps(cleaned,indent=2)+"\n")



if __name__ == "__main__":
    native = source()
    if "--wmv-only" not in sys.argv:
        summary(edited(), native)
