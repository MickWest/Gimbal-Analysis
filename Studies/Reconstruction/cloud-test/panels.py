"""Verify local Figure 9 panel alignment. Requires pdfimages and FFmpeg."""

import argparse
import csv
import hashlib
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np


def verify(pdf, video, out):
    assert (
        hashlib.sha256(pdf.read_bytes()).hexdigest()
        == "da146310ca274893aaa63ba92c573cec6498ef251c68c78002342af1af412121"
    )
    assert (
        hashlib.sha256(video.read_bytes()).hexdigest()
        == "78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd"
    )
    with tempfile.TemporaryDirectory() as d:
        prefix = str(Path(d) / "page")
        subprocess.run(
            ["pdfimages", "-f", "15", "-l", "15", "-png", str(pdf), prefix], check=True
        )
        panel = cv2.imread(prefix + "-000.png")
    assert panel.shape == (1096, 1696, 3)
    rows = np.flatnonzero(
        ((panel[..., 1].astype(int) - panel[..., 2]) > 24).sum(axis=1) > 500
    )
    assert list(rows) == [616, 617, 618]
    guide = rows.mean()
    gray = cv2.cvtColor(panel, cv2.COLOR_BGR2GRAY)
    bgr = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video),
            "-vf",
            "select=between(n,800,960)".replace(",", chr(92) + ","),
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "pipe:1",
        ]
    )
    wm = np.frombuffer(bgr, np.uint8).reshape((-1, 480, 640, 3))
    imgs = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in wm]

    def high(a):
        a = a.astype(np.float32)
        return a - cv2.GaussianBlur(a, (0, 0), 2)

    def corr(a, b, m):
        return np.corrcoef(a[m], b[m])[0, 1]

    data = []
    for label, u, v, angle, left, right in [
        (821, 1077, 473, 39, 269, 463),
        (881, 811, 461, 39, 276, 365),
        (941, 608, 457, 30, 152, 340),
    ]:
        # Rough alignment found by inspecting the printed panel centers and rolls.
        yy, xx = np.mgrid[64:409, left:right]
        xy = np.stack((xx, yy), axis=-1).astype(np.float32)
        aff = cv2.getRotationMatrix2D((317.5, 239), angle, 2.045)
        aff[:, 2] += [u - 317.5, v - 239]
        position = cv2.transform(xy, aff)
        template = cv2.remap(gray, position, None, cv2.INTER_LINEAR)
        ok = np.logical_and.reduce(
            [abs(position[..., 1] - h) > 9 for h in [238, 377, 470, 617]]
        )
        ok &= (abs(xx - 318) > 36) | (abs(yy - 239) > 35)
        scores = []
        for frame in range(label - 16, label + 15):
            orig = imgs[frame - 800]
            roi = orig[64:409, left:right]
            _, warp = cv2.findTransformECC(
                roi,
                template,
                np.eye(2, 3, dtype="f"),
                cv2.MOTION_AFFINE,
                (3, 100, 1e-6),
                ok.astype("uint8") * 255,
                3,
            )
            warp[:, 2] += (np.eye(2) - warp[:, :2]) @ [left, 64]
            fit = aff @ np.vstack((warp, [0, 0, 1]))
            xy1 = cv2.transform(xy, fit)
            model = cv2.remap(gray, xy1, None, cv2.INTER_LINEAR)
            rel = xy1[..., 1] - (fit @ [317.5, 241.5, 1])[1]
            valid = ok & (model > 10) & (model < 135)
            sky = corr(
                high(roi),
                high(model),
                valid & (rel < -150) & (abs(xy1[..., 1] - 238) > 20),
            )
            texture = corr(roi, model, valid & (rel > 175) & (rel < 310) & (model < 90))
            _, _, s, c = cv2.connectedComponentsWithStats(
                (orig[202:278, 272:368] < 15).astype("uint8"), connectivity=8
            )
            center = c[1 + np.argmax(s[1:, 4])] + [272, 202]
            gap = (guide - fit[1] @ np.r_[center, 1]) / np.linalg.norm(fit[1, :2])
            scores.append((label, frame, sky, texture, gap))
        for col in [2, 3]:
            best = sorted(scores, key=lambda r: -r[col])[:2]
            print(label, col, [(k[1], round(k[col], 4), round(k[4], 2)) for k in best])
            assert best[0][1] == label - 3
        data += scores
    out.mkdir(exist_ok=True, parents=True)
    with (out / "panels.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["label", "source", "sky_corr", "cloud_corr", "gap_px"])
        w.writerows(data)


if __name__ == "__main__":
    cv2.setNumThreads(1)
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("video", type=Path)
    p.add_argument("--out", type=Path, default=Path("regenerated"))
    args = p.parse_args()
    verify(args.pdf, args.video, args.out)
