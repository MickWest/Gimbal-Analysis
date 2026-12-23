"""Plot the frame centers over the actual clouds, using both Katana registrations.

Run python3 scripts/tilt_panorama.py out/TiltPanorama.png in Claims with FFmpeg
and the Claims packages. All positions are original WMV pixels at a common scale.
"""
import argparse
import csv
from functools import lru_cache
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

STUDY = Path(__file__).resolve().parents[2] / "Studies/Katana"
sys.path.insert(0, str(STUDY / "scripts"))
from analyze import read_pairs
from cloud_pixels import FONTS
from extract import decode
from orientation import angles, fit, SCALE
from registration import CENTER
from three_methods import cloud_layer, transform

BG, WHITE, PALE = (12, 24, 38), (245, 249, 253), (192, 211, 229)
W, X0, Y0 = 4980, 4580, 450
KEYS = (0, 600, 1030)


@lru_cache(None)
def font(size, bold):
    return ImageFont.truetype(str(FONTS / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def label(draw, xy, text, size, color=WHITE, anchor="lm", bold=True):
    draw.text(xy, text, font=font(size, bold), fill=color, anchor=anchor)


def through_600(theta):
    # Fix picture 0 at zero and solve for the other centers directly in x + iy.
    # Keep the same display readings but discard every link to a later frame.
    rows = np.loadtxt(STUDY / "results/matches.csv", delimiter=",", skiprows=1)
    m = rows[rows[:, 1] <= 600]
    i, j = m[:, :2].astype(int).T // 5
    k = np.arange(len(i))
    a = coo_matrix((np.r_[np.ones(len(i)), -np.ones(len(i))], (np.r_[k,k], np.r_[j,i])),
                   shape=(len(i), 121)).tocsr()[:, 1:]
    rot = np.exp(1j*theta[:121])
    first = rot[i] * (m[:, 2] - CENTER[0] + 1j*(m[:, 3] - CENTER[1]))
    last = rot[j] * (m[:, 4] - CENTER[0] + 1j*(m[:, 5] - CENTER[1]))
    weight = np.ones(len(i))
    for _ in range(80):
        left = a.T.multiply(weight).tocsr()
        pos = spsolve((left @ a).tocsc(), left @ (first - last))
        new = 1 / np.sqrt(1 + (abs(a @ pos - (first - last))/1.5)**2)
        if np.max(abs(weight-new)) < 1e-11:
            return len(i), pos[-1].imag
        weight = new
    raise ValueError("Short registration did not converge")


def registrations():
    data = STUDY / "results"
    edges = read_pairs(data / "matches.csv")
    readings = np.genfromtxt(data / "display.csv", names=True, delimiter=",")[::5]
    with (data / "orientation_paths.csv").open() as file:
        rows = list(csv.DictReader(file))
    with (Path(__file__).resolve().parents[1] / "data/tilt.csv").open() as file:
        table = list(csv.DictReader(file))
    turns = angles(readings["bank_deg"], readings["azimuth_deg"])
    for law, col, theta in zip(("additive", "projected"), ("bank_down", "projected_down"), turns):
        stats, path = fit(edges, theta)
        if stats["points"] != 8179:
            raise ValueError("Check cloud matches")
        ref = [[float(r[k]) for k in ("frame", "x_px", "y_px", "rotation_deg")]
               for r in rows if r["method"] == law]
        np.testing.assert_allclose(path[:, :4], ref, atol=1e-5, rtol=0)
        np.testing.assert_array_equal(path[:, 0], np.arange(0, 1031, 5))
        np.testing.assert_allclose(path[::2, 2]*SCALE, [float(r[col]) for r in table], atol=1e-7)
        count, y = through_600(theta)
        print(f"{law}, {count} matches through picture 600: {y:.4f} px, {y*SCALE:.6f} degrees")
        if count != 4626 or round(y*SCALE, 3) != round(path[120, 2]*SCALE, 3):
            raise ValueError("Check frame 600 without later matches")
        yield path


def panel(frames, path, title, color, height):
    # Use the Katana movie's polarity-normalized cloud support. Keep the original
    # orientation of the measured axes. Never rotate the finished strip to level its ends.
    total = np.zeros((height, W, 2), np.float32)
    points = path[:, 1:3] + (X0, Y0)
    for row, point in zip(path, points):
        raw = frames[int(row[0])]
        origin = np.rint(point).astype(int) - 340
        x, y = origin
        m = transform(-row[3], 1., point-origin)
        m[:, 2] += m[:, :2] @ (112, 265)
        total[y:y+680, x:x+680] += cv2.warpAffine(cloud_layer(raw), m, (680, 680))
    light, weight = total.transpose(2, 0, 1)
    pixels = np.clip(light/np.maximum(weight, 1e-5), 0, 255)[:, :, None]
    alpha = np.clip(weight*2, 0, 1)[:, :, None]
    chart = Image.fromarray(np.uint8(BG + alpha * (pixels - BG)))
    # Place the actual 428-pixel fields at their measured centers. Maintain
    # polarity in these three frames. A common gain makes the HUD easier to see.
    draw = ImageDraw.Draw(chart)
    for key in KEYS:
        idx = key//5
        point = points[idx]
        x, y = origin = np.rint(point).astype(int) - 320
        m = transform(-path[idx, 3], 1., point-origin)
        m[:, 2] += m[:, :2] @ (104, 28)
        raw = frames[key][28:456, 104:532]
        field = cv2.warpAffine(cv2.convertScaleAbs(raw, alpha=1.95), m, (640, 640))
        mask = cv2.warpAffine(np.full_like(raw, 255), m, (640, 640))
        chart.paste(Image.fromarray(field).convert("RGB"), (x, y), Image.fromarray(mask))
        corners = np.array([[-.5,-.5],[427.5,-.5],[427.5,427.5],[-.5,427.5],[-.5,-.5]])
        outline = corners @ m[:, :2].T + m[:, 2] + origin
        np.testing.assert_allclose(outline[:4].mean(0), point, atol=1e-7)
        draw.line([tuple(p) for p in outline], fill=PALE, width=5)
    for x in range(80, X0-22, 60):
        draw.line((x, Y0, x+32, Y0), fill=PALE, width=6)
    for ink, thickness in [(BG, 17), (color, 9)]:
        draw.line([tuple(p) for p in points], fill=ink, width=thickness, joint="curve")
    for key in KEYS:
        x, y = points[key//5]
        draw.ellipse((x-27,y-27,x+27,y+27),outline=BG,width=12)
        draw.ellipse((x-22,y-22,x+22,y+22),outline=color,width=9)
    xm, ym = points[120]
    xe, ye = points[-1]
    arrow = int(xm+380)
    for x in range(int(xm+34), arrow, 38):
        draw.line((x, ym, min(arrow, x+17), ym), fill=WHITE, width=4)
    for y, direction in [(Y0, 1), (ym, -1)]:
        tip = min(35, (ym-Y0)/3)
        draw.polygon([(arrow,y), (arrow-tip*.6,y+direction*tip),
                      (arrow+tip*.6,y+direction*tip)], fill=WHITE)
    draw.line((arrow,Y0,arrow,ym),fill=WHITE,width=6)
    label(draw,(92,107),title,91,color)
    label(draw,(2010,109),f"At 20.02 s     {ym-Y0:.1f} px   ×   0.35° / 428 px   =   {(ym-Y0)*SCALE:.3f}°",76)
    for x, y, when, key in [(xe,ye,"End",1030),(xm,ym,"20.02 s",600),(X0,Y0,"Start",0)]:
        tx = max(x, 405)
        label(draw,(tx,y+367),f"{when}  ·  #{key}",65,WHITE,"mm")
        label(draw,(tx,y+461),f"{(y-Y0):.1f} px   {(y-Y0)*SCALE:.3f}°",68,color,"mm")
    return chart


def main(dest):
    frames = decode()
    a,b = registrations()
    sheet = Image.new("RGB", (W, 3010), BG)
    draw = ImageDraw.Draw(sheet)
    label(draw,(90,126),"GIMBAL    /    How far down is the frame center at 20 seconds?",109)
    label(draw,(94,280),"Read right to left. The dashed line marks the starting height. Both views use the same cloud matches.",72,PALE,bold=False)
    sheet.paste(panel(frames,a,"Bank plus pitch",(255,186,89),1420),(0,380))
    draw.line((92,1808,W-92,1808),fill=(69,92,112),width=5)
    sheet.paste(panel(frames,b,"Projected aircraft up",(89,225,203),1050),(0,1820))
    label(draw,(94,2930),"Navy WMV   ·   207 pictures, every fifth frame   ·   Equal scale on both axes   ·   Apparent displacement against clouds",69,PALE,bold=False)
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    main(parser.parse_args().output)
