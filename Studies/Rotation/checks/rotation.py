"""Verify the nine released axis series and repeat the measurement with two other estimators.

Run python3 checks/rotation.py. No imports from the original measurement.
"""

import hashlib
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
import scipy
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SHA = "78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd"
F = np.arange(1, 1032)
ROW = np.r_[np.arange(371), np.arange(372, 1031)]
EVENTS = ("first", "second", "third", "fourth")
# Compare one-based inclusive plateau medians, then vary them.
NORMAL = [(1, 30), (341, 370), (381, 410), (571, 600),
          (690, 710), (731, 751), (785, 805), (835, 855), (950, 970), (1001, 1021)]
WIDE = [(1, 90), (281, 370), (381, 470), (511, 600),
        (670, 710), (731, 771), (770, 810), (831, 861), (941, 971), (1001, 1031)]


def decode(video):
    if hashlib.sha256(video.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the GIMBAL.wmv recording identified in docs/Method.md.")
    # The plain code decodes the same pictures on ARM and x86.
    args = ["ffmpeg", "-cpuflags", "0", "-v", "error", "-nostdin", "-i", str(video), "-an", "-vf",
            "extractplanes=y,crop=96:76:272:202", "-fps_mode", "passthrough",
            "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    raw = subprocess.check_output(args)
    frames = np.frombuffer(raw, np.uint8).reshape((len(F), 76, 96))
    args = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
            "frame=pts_time", "-of", "csv=p=0", str(video)]
    pts = np.fromstring(subprocess.check_output(args, text=True), sep="\n")
    if len(pts) != len(F):
        raise ValueError("Expected exactly 1,031 presentation timestamps.")
    step = np.diff(np.rint(pts*1000)).astype(int)
    return frames, dict(video_sha256=SHA, raw_crop_sha256=hashlib.sha256(raw).hexdigest(),
                        frames=len(F), repeated_neighbors=int(np.all(frames[:-1] == frames[1:],
                                                                      axis=(1, 2)).sum()),
                        pts_seconds=[pts[0], pts[-1]], spacing_ms=np.unique(step).tolist(),
                        polarity_field_medians_y=[[float(np.median(a[s::2])) for s in [0, 1]]
                                                    for a in frames[370:373, 8:64, 18:74]])


def axes(crop, sign, cutoff, phase):
    """Select the peak-connected patch. Measure its weighted mass and its outline."""
    step = 1 if phase is None else 2
    img = crop[phase or 0::step].astype(float)
    signed = sign * (img-np.median(img))
    contrast = signed / np.percentile(signed, 99.)
    # The blurred peak provides a seed only. Every measurement uses the unblurred samples.
    peak = np.unravel_index(cv2.GaussianBlur(contrast, (0, 0), 2., sigmaY=2./step).argmax(), img.shape)
    mask = (contrast > cutoff).astype(np.uint8)
    assert mask[peak]
    cv2.floodFill(mask, None, peak[::-1], 2, flags=8)
    active = mask == 2
    y, x = np.where(active)
    assert x.min() > 0 and y.min() > 0 and x.max() < img.shape[1]-1 and y.max() < img.shape[0]-1
    w = contrast[active]-cutoff
    z = x+1j*y*step
    moment = np.average((z-np.average(z, weights=w))**2, weights=w)
    weighted = np.angle(moment, deg=True)/2

    # Interpolate the luminance crossing on each edge of the selected mask.
    points = []
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        edge = ~active[y+dy, x+dx]
        u, v = x[edge], y[edge]
        alpha = (contrast[v, u]-cutoff)/(contrast[v, u]-contrast[v+dy, u+dx])
        points.append(np.column_stack([u+alpha*dx, (v+alpha*dy)*step]))
    center, sizes, angle = cv2.fitEllipse(np.vstack(points).astype(np.float32))
    slope = angle if sizes[0] > sizes[1] else angle+90
    return (slope+90)%180-90, weighted, *center, max(sizes)/min(sizes)


def centered(a, width):
    # Avoid passing NaN to the sliding rank filter. Discard every window
    # containing a placeholder, including the five windows touching 372.
    valid = np.isfinite(a)
    result = ndimage.median_filter(np.where(valid, a, 0.), size=width)
    result[np.convolve(valid.astype(int), np.ones(width), mode="same") != width] = np.nan
    return result


def score(a, bands=NORMAL, width=5):
    med = np.array([np.median(a[(F >= l) & (F <= h)]) for l, h in bands])
    smooth = centered(a, width)
    out = dict(early_deg=med[0], at20_deg=med[3], early_change=med[3]-med[0],
               white_change=med[1]-med[0], black_change=med[3]-med[2])
    for name, i, j in zip(EVENTS, (4, 6, 7, 8), (5, 7, 8, 9)):
        f = (smooth-med[i])/(med[j]-med[i])
        valid = (F >= bands[i][1]) & (F <= bands[j][0])
        out[name] = dict(change_deg=med[j]-med[i])
        for p in (10, 50, 90):
            hits = F[valid & (f >= p/100)]
            out[name][f"f{p}"] = int(hits[0]) if hits.size else None
        if name == "third":
            out[name]["fraction"] = {str(k): f[k-1] for k in [861, 891, 920, 931, 941, 946]}
    return out


def audit_binary(root, y):
    """Match the supplied estimator independently via native luma and inertia eigenvectors."""
    gray = np.clip(np.rint((y.astype(float)-16)*255/219), 0, 255).astype(np.uint8)
    source = (root/"results/summary.json").read_bytes()
    csv = root/"results/axis.csv"
    supplied = json.loads(source)
    assert supplied["sha256"] == SHA
    gray_sha = hashlib.sha256(gray.tobytes()).hexdigest()
    assert supplied["gray_crop_sha256"] == gray_sha
    table = np.genfromtxt(csv, delimiter=",", skip_header=1)
    np.testing.assert_array_equal(table[:, 0], F-1)
    np.testing.assert_array_equal(table[:, 1], F)
    checks = []
    assert table.shape == (len(F), 14) and len(supplied["runs"]) == 9
    assert list(map(tuple, supplied["windows_one_based_inclusive"].values())) == NORMAL
    for run, ref in enumerate(supplied["runs"]):
        phase = ref["field"]
        step = 1 if phase is None else 2
        angles = np.full(len(F), np.nan)
        for j in ROW:
            g = gray[j, phase or 0::step]
            keep = g > ref["white_above"] if j < 371 else g < ref["black_below"]
            labels, n = ndimage.label(keep, np.ones((3, 3)))
            assert n
            area = np.bincount(labels.ravel())[1:]
            i = area.argmax()
            yy, xx = np.where(labels == i+1)
            xy = np.column_stack((xx, yy*step))
            d = xy - xy.mean(axis=0)
            eigenvalues, vec = np.linalg.eigh(d.T @ d)
            a = np.degrees(np.arctan2(vec[1, 1], vec[0, 1]))
            angles[j] = (a+90)%180-90
            if run == 0:
                assert area[i] == table[j, 5]
                assert abs(np.sqrt(eigenvalues[1]/eigenvalues[0])-table[j, 4]) < .00000051
        col = 2 if run == 0 else 5+run
        np.testing.assert_allclose(table[:, col], angles, rtol=0, atol=.00000051, equal_nan=True)
        if run == 0:
            smoothed = centered(angles, 5)
            np.testing.assert_allclose(table[:, 3], smoothed, rtol=0, atol=.00000051, equal_nan=True)
        check = score(angles)
        for event in EVENTS:
            for key in ["f10", "f50", "f90", "change_deg"]:
                assert abs(check[event][key]-ref[event][key]) < 1e-9
        for key in ["early_change", "white_change", "black_change"]:
            assert abs(check[key]-ref[key+"_deg"]) < 1e-9
        for key, value in check["third"]["fraction"].items():
            assert abs(value-ref["third"]["fraction"][key]) < 1e-9
        checks.append(float(np.nanmax(abs(angles-table[:, col]))))
    return dict(csv_sha256=hashlib.sha256(csv.read_bytes()).hexdigest(),
                summary_sha256=hashlib.sha256(source).hexdigest(),
                gray_sha256=gray_sha, max_csv_error_deg=checks, finite_axes=len(ROW)*len(checks))


def envelope(rows):
    def span(v):
        return [min(v), max(v)]
    summary = {k: span([r[k] for r in rows]) for k in ("early_change", "white_change", "black_change")}
    summary.update({k: span([r["third"][k] for r in rows]) for k in ("f10", "f50", "f90", "change_deg")})
    summary["fraction"] = {k: span([r["third"]["fraction"][k] for r in rows])
                           for k in rows[0]["third"]["fraction"]}
    return summary


def missing(rows, test):
    gaps = []
    for r in rows:
        for event in EVENTS:
            for pct in ("f10", "f50", "f90"):
                if r[event][pct] is None:
                    keys = ("method", "cutoff", "phase") if test == "contrast" else ("method", "width", "wide")
                    gaps.append(dict(test=test, event=event, crossing=pct, **{k: r[k] for k in keys}))
    return gaps


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so the verification assertions are enabled.")
    root = HERE.parent
    cv2.setNumThreads(1)
    frames, info = decode(root/"source/GIMBAL.wmv")
    binary = audit_binary(root, frames)
    variations, primary, wide = [], {}, []
    for cutoff in [.5, .35, .65, .8]:
        for phase in [None, 0, 1]:
            a = np.full((len(F), 5), np.nan)
            for i in ROW:
                a[i] = axes(frames[i, 8:64, 18:74], 1 if i < 371 else -1, cutoff, phase)
            for n, key in enumerate(["ellipse", "weighted"]):
                result = score(a[:, n])
                variations.append(dict(cutoff=cutoff, phase=phase, method=key,
                                       min_ellipse_ratio=np.nanmin(a[:, 4]), **result))
                if cutoff == .5 and phase is None:
                    primary[key] = result
                    for width in [1, 5, 11]:
                        for bands in [NORMAL, WIDE]:
                            wide.append(dict(method=key, width=width, wide=bands == WIDE,
                                             **score(a[:, n], bands, width)))
    gaps = missing(variations, "contrast") + missing(wide, "windows")
    summary = dict(binary=binary, decode=info, normal_bands=NORMAL, wide_bands=WIDE,
                   primary=primary, sensitivity=envelope(variations), windows=envelope(wide),
                   missing_crossings=gaps, variations=variations, window_checks=wide)
    out = HERE/"out"
    out.mkdir(exist_ok=True)
    (out/"results.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
    print("NumPy", np.__version__, "OpenCV", cv2.__version__, "SciPy", scipy.__version__)
    for app in ("ffmpeg", "ffprobe"):
        print(subprocess.check_output([app, "-version"], text=True).splitlines()[0])
    print(binary["finite_axes"], "tabulated angles agree to CSV precision.")
    for method, values in primary.items():
        print(method, "early change", round(values["early_change"], 3),
              "third halfway", values["third"]["f50"])
    print("Missing crossings", gaps)
    print("Saved checks/out/results.json")


if __name__ == "__main__":
    main()
