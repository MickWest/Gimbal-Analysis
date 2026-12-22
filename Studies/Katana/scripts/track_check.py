"""A second cloud tracker. Run python scripts/track_check.py from the project.

Shares decoding, instrument readings and the pose solver. Tracks new features
without using that solver, its matches or the instrument readings.
The displacement and median filters can reject real motion or shear. Tracks
share pixels and frames, and the sensitivity runs reuse the same recording.
"""

import csv
import itertools
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np
from analyze import solve
from clouds import polarity, rigid
from extract import decode, measure_display
from scipy.signal import correlate

ORIGIN = np.array([110, 268])


def prepare(frame):
    a = frame[268:400, 110:468].astype(np.float32) * polarity(frame)
    band = cv2.GaussianBlur(a, (0, 0), 1.5) - cv2.GaussianBlur(a, (0, 0), 10)
    return np.clip(128 + 5 * band, 0, 255).astype(np.uint8)


def shift(a, b):
    # Whole-crop correlation initializes translation only.
    r = correlate(np.float32(b) - 128, np.float32(a) - 128, mode="same")
    y, x = np.unravel_index(np.argmax(r), r.shape)
    return np.float32([x - a.shape[1] // 2, y - a.shape[0] // 2])


def track(a, b, seed, width):
    margin = width // 2 + 3
    mask = np.zeros_like(a)
    mask[margin:-margin, margin:-margin] = 255
    p = cv2.goodFeaturesToTrack(a, 80, 0.01, 15, mask=mask, blockSize=9)
    if p is None:
        return None
    p = p.reshape(-1, 2)
    opts = {
        "winSize": (width, width),
        "maxLevel": 1,
        "flags": cv2.OPTFLOW_USE_INITIAL_FLOW,
        "minEigThreshold": 1e-5,
    }
    q, ok, error = cv2.calcOpticalFlowPyrLK(a, b, p, p + seed, **opts)
    back, rev, _ = cv2.calcOpticalFlowPyrLK(b, a, q, q - seed, **opts)
    good = (ok & rev).ravel().astype(bool)
    good &= (q >= margin).all(1) & (q < np.array(a.shape[::-1]) - margin).all(1)
    good &= np.linalg.norm(back - p, axis=1) <= 1
    good &= np.linalg.norm(q - p - seed, axis=1) <= 10
    good &= np.linalg.norm(q - p, axis=1) >= 2
    good &= error.ravel() <= 22
    if good.sum() < 6:
        return None
    med = np.median(q[good] - p[good], axis=0)
    good &= np.linalg.norm(q - p - med, axis=1) < 4
    if good.sum() < 6:
        return None
    return np.column_stack([p[good] + ORIGIN, q[good] + ORIGIN])


def run(frames, bank, azimuth, out=None):
    b, az = np.deg2rad([bank[::5], azimuth[::5]])
    theta = b + np.arctan(np.tan(np.deg2rad(3.6) / np.cos(b)) * np.sin(az))
    elev = np.deg2rad(-2)
    pitch = np.deg2rad(3.6) / np.cos(b)
    projected = np.arctan2(
        np.tan(b) * np.cos(az) + np.sin(pitch) * np.sin(az),
        np.cos(pitch) * np.cos(elev)
        + (np.sin(pitch) * np.cos(az) - np.tan(b) * np.sin(az)) * np.sin(elev),
    )
    images = [prepare(f) for f in frames[::5]]
    steps = np.array([shift(a, z) for a, z in itertools.pairwise(images)])
    results = {"opencv": cv2.__version__, "windows": {}}
    for width in (31, 41, 51):
        edges = []
        for i, a in enumerate(images[:-1]):
            for j in range(i + 1, min(i + 4, len(images))):
                seed = steps[i:j].sum(axis=0)
                match = track(a, images[j], seed, width)
                if match is not None:
                    edges.append(
                        {
                            "f0": i * 5,
                            "f1": j * 5,
                            "matches": match,
                            "transform": rigid(match[:, :2], match[:, 2:]),
                        }
                    )
        row = {"pairs": len(edges)}
        if out is not None:
            with (out / f"lk_{width}.csv").open("w", newline="") as stream:
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow(["f0", "f1", "x0", "y0", "x1", "y1"])
                for edge in edges:
                    for point in edge["matches"]:
                        writer.writerow([edge["f0"], edge["f1"], *point])
        for name, angles in [
            ("images", None),
            ("bank", b),
            ("pitch3.6", theta),
            ("projected", projected),
        ]:
            fit, path = solve(edges, angles)
            if fit["iterations"] >= 40:
                raise ValueError("Check convergence")
            fit["turn_deg"] = float(path[-1, 3] - path[0, 3])
            if angles is not None:
                fit["conditional_down_deg"] = fit["dy_px"] * 0.35 / 428
                fit["lowest_frame"] = int(path[np.argmax(path[:, 2]), 0])
            row[name] = fit
        results["windows"][str(width)] = row
    return results


if __name__ == "__main__":
    cv2.setNumThreads(1)
    frames = decode()
    with TemporaryDirectory() as tmp:
        bank, azimuth = measure_display(frames, Path(tmp))
    out = Path(__file__).resolve().parents[1] / "out"
    out.mkdir(exist_ok=True)
    result = json.dumps(run(frames, bank, azimuth, out), allow_nan=False, indent=2)
    (out / "track_check.json").write_text(result + "\n")
    print(result)
