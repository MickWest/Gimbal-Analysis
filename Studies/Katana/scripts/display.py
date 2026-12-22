"""Read the bank line and match display digits to labeled examples."""

import cv2
import numpy as np
from scipy.ndimage import map_coordinates


def feature(raw):
    f = raw.astype(np.float32)
    hp = np.maximum(f - cv2.GaussianBlur(f, (0, 0), 2), 0)
    crop = hp[44:60, 299:352].copy()
    crop -= crop.mean()
    return crop / (np.linalg.norm(crop) + 1e-10)


def attitude(raw):
    f = raw.astype(np.float32)
    hp = f - cv2.GaussianBlur(f, (0, 0), 2)
    # Both long arms; avoid the centre reticle, end hooks and target brackets.
    aa = np.deg2rad(np.arange(5, 60.01, 0.25))
    rr = np.r_[np.arange(-73, -21), np.arange(22, 74)]
    dx = np.cos(aa)[:, None] * rr
    dy = np.sin(aa)[:, None] * rr
    candidates = []
    for offset in np.arange(-1.5, 1.51, 0.5):
        x = 318 + dx - np.sin(aa)[:, None] * offset
        y = 182 + dy + np.cos(aa)[:, None] * offset
        z = map_coordinates(hp, [y.ravel(), x.ravel()], order=1).reshape(x.shape)
        # Trimming prevents a few coincident bright cloud pixels winning.
        score = np.sort(z, axis=1)[:, 10:-10].mean(1)
        k = np.argmax(score)
        candidates.append((score[k], aa[k], offset))
    score, a, off = max(candidates)
    return {
        "bank_deg": -float(np.rad2deg(a)),
        "line_score": float(score),
        "normal_offset_px": float(off),
    }


def arm_angles(raw, seed):
    # Independent line directions with free centroids, avoiding a shared
    # assumed reticle centre bias. Threshold sensitivity is retained.
    yy, xx = np.mgrid[90:275, 225:412]
    xy = np.stack([xx, yy], -1)
    a = -np.deg2rad(seed["bank_deg"])
    hp = raw.astype("float32") - cv2.GaussianBlur(raw.astype("float32"), (0, 0), 2)
    hp = hp[90:275, 225:412]
    along = (xx - 318) * np.cos(a) + (yy - 182) * np.sin(a)
    normal = -(xx - 318) * np.sin(a) + (yy - 182) * np.cos(a)
    values = []
    for threshold in [10, 15, 20]:
        sides = []
        for lo, hi in [(-83, -25), (26, 83)]:
            mask = (
                (along > lo)
                & (along < hi)
                & (abs(normal - seed["normal_offset_px"]) < 4)
            )
            p = xy[mask]
            w = np.maximum(hp[mask] - threshold, 0) ** 2
            mean = np.sum(p * w[:, None], axis=0) / w.sum()
            dp = p - mean
            _, v = np.linalg.eigh((dp * w[:, None]).T @ dp / w.sum())
            vec = v[:, -1]
            sides.append(-float(np.rad2deg(np.arctan2(vec[1], vec[0])) % 180))
        values.append(sides)
    return {
        "arm_bank_deg": values[1],
        "arm_threshold_sensitivity_deg": values,
        "bank_pixel_deg": float(np.mean(values[1])),
        "bank_uncertainty_floor_deg": max(0.5, float(np.ptp(values)) / 2),
    }
