"""Measure corresponding cloud patches, with no camera or trajectory input."""

import cv2
import numpy as np
from scipy.optimize import least_squares


def preprocess(a, sigma=1.5):
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), sigma)


def subpixel(r, p):
    x, y = p
    dx = dy = 0.0
    if 0 < x < r.shape[1] - 1:
        den = r[y, x - 1] + r[y, x + 1] - 2 * r[y, x]
        if den < -1e-6:
            dx = float(np.clip(0.5 * (r[y, x - 1] - r[y, x + 1]) / den, -0.75, 0.75))
    if 0 < y < r.shape[0] - 1:
        den = r[y - 1, x] + r[y + 1, x] - 2 * r[y, x]
        if den < -1e-6:
            dy = float(np.clip(0.5 * (r[y - 1, x] - r[y + 1, x]) / den, -0.75, 0.75))
    return np.array([x + dx, y + dy])


def rigid(p, q):
    pc = p.mean(0)
    qc = q.mean(0)
    a = p - pc
    b = q - qc
    angle = np.arctan2(np.sum(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]), np.sum(a * b))
    c, s = np.cos(angle), np.sin(angle)
    R = np.array([[c, -s], [s, c]])
    tr = qc - R @ pc
    return np.r_[angle, tr]


def transform(par, p):
    a, x, y = par
    c, s = np.cos(a), np.sin(a)
    return p @ np.array([[c, s], [-s, c]]) + [x, y]


def fit_pair(pts):
    if len(pts) < 6:
        return None
    p, q = np.ascontiguousarray(pts[:, :2]), np.ascontiguousarray(pts[:, 2:4])
    aff, inside = cv2.estimateAffinePartial2D(
        p,
        q,
        method=cv2.RANSAC,
        ransacReprojThreshold=3,
        maxIters=1000,
        confidence=0.995,
    )
    if aff is None:
        return None
    sel = inside[:, 0].astype(bool)
    if sel.sum() < 6:
        return None
    par = rigid(p[sel], q[sel])
    par = least_squares(
        lambda z: (transform(z, p[sel]) - q[sel]).ravel(),
        par,
        loss="soft_l1",
        f_scale=1,
    ).x
    err = np.linalg.norm(transform(par, p) - q, axis=1)
    sel = err < 3.5
    if sel.sum() < 6:
        return None
    return {"transform": rigid(p[sel], q[sel]), "matches": pts[sel]}


def polarity(a):
    # The clear-sky level separates the two display modes. The target drifts late;
    # testing only its nominal centre can incorrectly switch polarity there.
    return 1 if np.median(a[90:125, 200:270]) < 40 else -1


def match(a, b, p, radius=110, size=(61, 41)):
    x, y = np.round(p).astype(int)
    w, h = size
    hx, hy = w // 2, h // 2
    if not (110 + hx <= x <= 468 - hx and 265 + hy <= y <= 408 - hy):
        return None
    tpl = a[y - hy : y + hy + 1, x - hx : x + hx + 1]
    x0 = max(110, x - radius - hx)
    x1 = min(468, x + radius + hx + 1)
    y0 = max(260, y - 65 - hy)
    y1 = min(410, y + 65 + hy + 1)
    r = cv2.matchTemplate(b[y0:y1, x0:x1], tpl, cv2.TM_CCOEFF_NORMED)
    _, v, _, pk = cv2.minMaxLoc(r)
    if pk[0] in [0, r.shape[1] - 1] or pk[1] in [0, r.shape[0] - 1]:
        return None
    q = subpixel(r, pk) + [x0 + hx, y0 + hy]
    # Distinctness from competing peaks outside an 8-pixel neighbourhood.
    rr = r.copy()
    xx, yy = pk
    rr[max(0, yy - 8) : yy + 9, max(0, xx - 8) : xx + 9] = -1
    return q, float(v), float(v - rr.max())


def correspond(a, b, dt):
    pts = []
    for y in [289, 321, 353, 385]:
        for x in range(145, 440, 42):
            p = np.array([x, y], float)
            m = match(a, b, p, radius=min(150, dt * 9 + 20))
            if m is None:
                continue
            q, ncc, gap = m
            if ncc < 0.82 or gap < 0.008 or np.linalg.norm(q - p) < 2:
                continue
            rev = match(b, a, q, radius=min(150, dt * 9 + 20))
            if rev is None:
                continue
            fb = np.linalg.norm(rev[0] - p)
            if fb > 2.5:
                continue
            pts.append([*p, *q, ncc, gap, fb])
    return np.asarray(pts).reshape(-1, 7)
