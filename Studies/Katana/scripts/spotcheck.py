"""Second implementation of five forward cloud matches, using SciPy instead of OpenCV."""

import csv
import subprocess
from pathlib import Path

import numpy as np
from extract import FFMPEG
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [(0, 5), (370, 385), (395, 405), (435, 450), (1025, 1030)]


def images():
    wanted = {n for pair in PAIRS for n in pair}
    result = {}
    cmd = [
        *FFMPEG,
        "-v",
        "error",
        "-nostdin",
        "-i",
        str(ROOT / "source" / "GIMBAL.wmv"),
        "-map",
        "0:v:0",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n in range(1031):
            raw = proc.stdout.read(640 * 480 * 3)
            if n in wanted:
                rgb = np.frombuffer(raw, dtype=np.uint8).reshape(480, 640, 3)
                gray = np.floor((rgb @ np.array([9797.0, 19234.0, 3737.0])) / 32768)
                sign = 1 if np.median(gray[90:125, 200:270]) < 40 else -1
                result[n] = sign * gaussian_filter(gray, 1.5, mode="mirror")
        if proc.stdout.read() or proc.wait():
            raise ValueError("Unexpected video length or decoder error")
    return result


def peak(a, b, lag):
    # Same first candidate in the cloud grid. Its top-left pixel is (115,269).
    template = a[269:310, 115:176]
    centered = template - template.mean()
    target = b[260:375, 110 : 176 + min(150, 9 * lag + 20)]
    box = np.ones_like(template)
    numerator = fftconvolve(target, centered[::-1, ::-1], mode="valid")
    sums = fftconvolve(target, box, mode="valid")
    sums2 = fftconvolve(target**2, box, mode="valid")
    denominator = np.sqrt(
        np.maximum(sums2 - sums**2 / template.size, 1e-18)
    ) * np.linalg.norm(centered)
    corr = numerator / denominator
    y, x = np.unravel_index(corr.argmax(), corr.shape)

    def adjust(v):
        left, mid, right = v
        curvature = 2 * mid - left - right
        return (
            0
            if curvature <= 1e-6
            else np.clip((right - left) / (2 * curvature), -0.75, 0.75)
        )

    return (
        x + 140 + adjust(corr[y, x - 1 : x + 2]),
        y + 280 + adjust(corr[y - 1 : y + 2, x]),
        corr[y, x],
    )


def main():
    frames = images()
    with (ROOT / "results" / "matches.csv").open() as f:
        rows = {
            (int(r["f0"]), int(r["f1"])): r
            for r in csv.DictReader(f)
            if float(r["x0"]) == 145 and float(r["y0"]) == 289
        }
    for a, b in PAIRS:
        measured = peak(frames[a], frames[b], b - a)
        target = [float(rows[a, b][k]) for k in ("x1", "y1", "correlation")]
        dx, dy, dc = np.abs(np.array(measured) - target)
        print(f"{a} -> {b}: |dx| {dx:.7f} px, |dy| {dy:.7f} px, |dr| {dc:.8f}")
        if not (max(dx, dy) < 0.01 and dc < 0.0001):
            raise SystemExit("FAIL: check frame numbering, decoder and normalization")
    print("PASS: five forward matches only")


if __name__ == "__main__":
    main()
