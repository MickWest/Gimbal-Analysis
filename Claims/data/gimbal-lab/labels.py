"""Repeat the elevation check and inspect the azimuth readings used by the lab.
Run beside display.json with NumPy and OpenCV. Coordinates refer to the Navy WMV.
"""

from pathlib import Path
import cv2
import numpy as np
import json

here = Path(__file__).resolve().parent
cap = cv2.VideoCapture(str(here / "../../../Studies/Katana/source/GIMBAL.wmv"))
elevation, az = [], []
while True:
    ok, f = cap.read()
    if not ok:
        break
    gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    elevation.append(gray[217:240, 132:174])
    if (len(elevation) - 1) % 6 == 3:
        az.append(gray[42:63, 298:360])
assert len(elevation) == 1031 and len(az) == 172


# Compare each glyph with the median glyph under high pass filtering.
def similarities(a):
    band = np.array([t - cv2.GaussianBlur(t, (0, 0), 3) for t in a.astype("f")])
    x = band.reshape(len(a), -1)
    ref = np.median(x, axis=0)
    return x @ ref / (np.linalg.norm(x, axis=1) * np.linalg.norm(ref))


e = np.array(elevation)
for roi in [e, e[:, :, 23:35], e[:, :, 3:18]]:
    score = similarities(roi)
    print(
        "min, median, weakest frames",
        np.round([min(score), np.median(score)], 4),
        score.argsort()[:5],
    )
# All azimuth samples, with the frame number and rounded flyout mismatches in amber.
# Include the 12 lowest correlations on the entire elevation label.
weak = similarities(e).argsort()[:12]
mismatch = {r["frame"] for r in json.loads((here / "display.json").read_text())[0]["azMismatches"]}
out = np.full((26 * 52, 8 * 167, 3), (40, 25, 12), np.uint8)
for n, img in enumerate(az + [e[i] for i in weak]):
    y = 52 * (n // 8 + 1)
    if n == 0 or n == 172:
        cv2.putText(
            out,
            "AZIMUTH   /   Frame and Navy display"
            if not n
            else "ELEVATION   /   Lowest correlations first",
            (10, y - 18 if not n else y + 86),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.74,
            (230, 240, 235),
            1,
            cv2.LINE_AA,
        )
    i = 3 + n * 6 if n < 172 else int(weak[n - 172])
    if n >= 172:
        y, x = 52 * (24 + (n - 172) // 8), 167 * ((n - 172) % 8)
    else:
        x = 167 * (n % 8)
    cv2.putText(
        out,
        str(i),
        (x + 4, y + 29),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.53,
        (80, 182, 255) if n < 172 and i in mismatch else (192, 191, 155),
        1,
        cv2.LINE_AA,
    )
    block = cv2.resize(img, None, fx=1.8, fy=1.8, interpolation=cv2.INTER_CUBIC)
    out[y : y + len(block), x + 49 : x + 49 + block.shape[1]] = block[:, :, None]
cv2.imwrite(str(here / "labels.png"), out)
