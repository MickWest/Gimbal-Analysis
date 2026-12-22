"""Measure the video from scratch. No saved measurements are read."""

import csv
import json
import platform
import subprocess
from hashlib import sha256
from pathlib import Path

import cv2
import numpy as np
import scipy
from clouds import correspond, fit_pair, polarity, preprocess
from display import arm_angles, attitude, feature
from scipy.ndimage import median_filter
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
VIDEO = SOURCE / "GIMBAL.wmv"
DIGEST = "78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd"
# FFmpeg has separate fast code for each type of processor, and it rounds differently.
# The published tables used the ARM version. Other computers use the plain code, which
# gives the same pictures on every processor tested. See docs/VERIFY.md.
FAST = platform.machine().lower() in ("arm64", "aarch64")
FFMPEG = ["ffmpeg"] if FAST else ["ffmpeg", "-cpuflags", "0"]


def decode():
    if sha256(VIDEO.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong WMV. See PROVENANCE.md.")
    command = [
        *FFMPEG,
        "-v",
        "error",
        "-nostdin",
        "-i",
        str(VIDEO),
        "-map",
        "0:v:0",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "bgr24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    frames = []
    with subprocess.Popen(command, stdout=subprocess.PIPE) as proc:
        for _ in range(1031):
            buf = proc.stdout.read(640 * 480 * 3)
            if len(buf) != 640 * 480 * 3:
                raise ValueError("Incomplete video")
            b, g, r = (
                np.frombuffer(buf, np.uint8)
                .reshape(480, 640, 3)
                .astype(np.int32)
                .transpose(2, 0, 1)
            )
            frames.append(((9797 * r + 19234 * g + 3737 * b) >> 15).astype(np.uint8))
        if proc.stdout.read() or proc.wait():
            raise ValueError("Extra frames or failed video decode")
    return frames


def match_clouds(frames, out, prefix=""):
    images = {f: preprocess(frames[f]) * polarity(frames[f]) for f in range(0, 1031, 5)}
    edges = []
    with (out / (prefix + "matches.csv")).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "f0",
                "f1",
                "x0",
                "y0",
                "x1",
                "y1",
                "correlation",
                "gap",
                "reverse_error_px",
            ]
        )
        for f, image in images.items():
            for lag in (5, 10, 15):
                if f + lag not in images:
                    continue
                pair = fit_pair(correspond(image, images[f + lag], lag))
                if pair:
                    edges.append({"f0": f, "f1": f + lag, **pair})
                    for row in pair["matches"]:
                        writer.writerow([f, f + lag, *row])
    print(prefix + "cloud pairs", len(edges), flush=True)
    return edges


def measure_display(frames, out):
    samples = np.loadtxt(SOURCE / "azimuth.csv", delimiter=",", skiprows=1, dtype=int)
    if not np.array_equal(samples[:, 1], np.arange(-54, 8)):
        raise ValueError("Check the azimuth labels")
    glyphs = np.stack([feature(a).ravel() for a in frames])
    scores = glyphs @ glyphs[samples[:, 0]].T
    # Ordered labels. Each step either holds the value or advances one degree.
    best = np.full(scores.shape[1], -np.inf)
    best[0] = scores[0, 0]
    advance = np.zeros_like(scores, dtype=bool)
    for f in range(1, len(frames)):
        move = np.r_[-np.inf, best[:-1]]
        advance[f] = move > best
        best = np.maximum(move, best) + scores[f]
    chosen = np.zeros(len(frames), dtype=int)
    chosen[-1] = len(samples) - 1
    for f in range(len(frames) - 1, 0, -1):
        chosen[f - 1] = chosen[f] - int(advance[f, chosen[f]])
    az = samples[chosen, 1]
    sheet = np.full((11 * 74, 6 * 180), 24, np.uint8)
    for i, (frame, deg) in enumerate(samples):
        x, y = 180 * (i % 6), 74 * (i // 6)
        patch = frames[frame][42:62, 297:352]
        sheet[y + 22 : y + 62, x + 4 : x + 114] = cv2.resize(
            patch, (110, 40), interpolation=cv2.INTER_NEAREST
        )
        cv2.putText(
            sheet,
            f"f{frame}   {deg:+d} deg",
            (x + 4, y + 16),
            0,
            0.47,
            240,
            1,
            cv2.LINE_AA,
        )
    if not cv2.imwrite(str(out / "labels.png"), sheet):
        raise OSError("Cannot write label sheet")
    arms = []
    for im in frames:
        arms.append(arm_angles(im, attitude(im))["arm_bank_deg"])
    bank = savgol_filter(median_filter(np.mean(arms, axis=1), size=5), 31, 2)
    with (out / "display.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "frame",
                "left_arm_deg",
                "right_arm_deg",
                "bank_deg",
                "azimuth_deg",
                "template_score",
            ]
        )
        for f in range(len(frames)):
            writer.writerow([f, *arms[f], bank[f], az[f], scores[f, chosen[f]]])
    return bank, az


def extract(out):
    cv2.setNumThreads(1)
    cv2.setRNGSeed(0)
    frames = decode()
    version = (
        subprocess.check_output(["ffmpeg", "-version"], text=True)
        .splitlines()[0]
        .split()[2]
    )
    info = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "opencv": cv2.__version__,
        "ffmpeg": version,
        "video_sha256": DIGEST,
        "azimuth_sha256": sha256((SOURCE / "azimuth.csv").read_bytes()).hexdigest(),
        "decoded_gray_sha256": sha256(b"".join(frames)).hexdigest(),
    }
    (out / "run.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info, flush=True)
    if (
        info["azimuth_sha256"]
        != "e6bda216614f36daa5efdaebaba97f53832a8f890c5c2bee3144122d6772fa2c"
    ):
        raise ValueError("Azimuth examples differ from the reference input")
    for f in (0, len(frames) - 1):
        if not cv2.imwrite(str(out / f"frame-{f}.png"), frames[f]):
            raise OSError(f"Cannot write frame {f}")
    edges = match_clouds(frames, out)
    bank, az = measure_display(frames, out)
    return frames, edges, bank, az
