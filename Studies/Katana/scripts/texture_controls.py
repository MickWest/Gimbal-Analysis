"""Sensitivity of the cloud direction test to added blur and a sloping layer.

Use the original recording and the saved tables, or --fresh after reproduce.py.
Positive angles are clockwise from image right. The test adds linear smear
on the decoded pixel grid. The camera exposure is unknown.
"""

import argparse
import json

import cv2
import numpy as np
from analyze import read_pairs
from extract import ROOT, decode
from motion_check import measure
from orientation import axial
from sensitivity_checks import SAME_FLOW, agreement, compare_json

REFERENCE = ROOT / "results"
LENGTHS = (0, 6, 12.6)
RULES = ("additive", "projected")


def rms(x):
    return np.sqrt(np.mean(x**2))


def drift(data):
    """Fit each rule with zero, one or two free cloud-slope parameters."""
    az = data["azimuth_deg"]
    design = np.column_stack((np.ones(len(az)), az))
    result = {}
    for method in RULES:
        change = data[method + "_deg"]
        result[method] = {}
        for region in ("base", "fine", "coarse", "even", "odd"):
            diff = axial(data["texture_" + region] + change)
            if np.ptp(diff) >= 90:
                raise ValueError("Check axial wrap before fitting the trend")
            coef = np.linalg.lstsq(design, diff, rcond=None)[0]
            result[method][region] = {
                "raw_rms_deg": rms(diff),
                "constant_offset_deg": diff.mean(),
                "constant_rms_deg": rms(diff - diff.mean()),
                "trend_intercept_deg": coef[0],
                "trend_deg_per_az_deg": coef[1],
                "trend_rms_deg": rms(diff - design @ coef),
            }
    return result


def tensor(a, mask):
    # Same scale and gradient tensor as orientation.texture. Use a transported
    # interior footprint so the turn cannot bring display symbols into the test.
    dy, dx = np.gradient(cv2.GaussianBlur(a, (0, 0), 2.5))
    z = (dy - 1j * dx)[mask].astype(complex)
    axis = np.sum(z**2) / np.sum(abs(z) ** 2)
    return np.degrees(np.angle(axis)) / 2, abs(axis)


def kernel(deg, length):
    # Uniform line exposure, with bilinear weights at 128 subpixel midpoints.
    a = np.deg2rad(deg)
    t = length * ((np.arange(128) + 0.5) / 128 - 0.5)
    v = np.arange(-7, 8)[:, None]
    x = np.maximum(0, 1 - abs(v - t * np.cos(a)))
    y = np.maximum(0, 1 - abs(v - t * np.sin(a)))
    weights = y @ x.T / len(t)
    np.testing.assert_allclose(weights.sum(), 1, atol=1e-12)
    return weights


def plant(a, mask, target, motion, recorded):
    # Synthetic fields have a known horizontal ensemble axis. A recorded
    # texture has no known true axis, so use its measured direction here.
    angle = tensor(a, mask)[0] if recorded else 0
    # The crop center is (160,53.5). Leave room for all four rotated corners.
    matrix = cv2.getRotationMatrix2D((160, 53.5), -float(axial(target - angle)), 1)
    matrix[:, 2] += [32, 138]
    turned = cv2.warpAffine(a, matrix, (384, 384))
    valid = cv2.warpAffine(
        mask.astype(np.uint8), matrix, (384, 384), flags=cv2.INTER_NEAREST
    ).astype(bool)
    output = []
    for length in LENGTHS:
        image = turned
        if length:
            image = cv2.filter2D(turned, -1, kernel(motion, length))
        output.append(tensor(image, valid))
    return output


def summarize(samples, motion, target, observed):
    found, strength = np.asarray(samples).transpose(2, 1, 0)
    result = {"planted_mean_deg": target.mean()}
    for k, length in enumerate(LENGTHS):
        bias = axial(found[k] - target)
        delta = axial(found[k] - found[0])
        result[str(length)] = {
            "recovered_mean_deg": target.mean() + bias.mean(),
            "bias_mean_deg": bias.mean(),
            "bias_rms_deg": rms(bias),
            "change_mean_deg": delta.mean(),
            "change_abs_p95_deg": np.percentile(abs(delta), 95),
            "coherence_mean": strength[k].mean(),
            "rms_to_observed_deg": rms(axial(found[k] - observed)),
            "rms_to_motion_deg": rms(axial(found[k] - motion)),
        }
    return result


def simulate(data, source, frames):
    motion = {}
    for pair in read_pairs(source / "matches.csv"):
        i, j = pair["f0"], pair["f1"]
        if j - i == 10 and i + 5 < 500:
            motion[i + 5] = measure(pair["matches"])
    selected = data[(data["frame"] > 0) & (data["frame"] < 500)]
    np.testing.assert_array_equal(sorted(motion), selected["frame"])
    direction = np.array([motion[f]["cloud_deg"] for f in sorted(motion)])
    speed = np.array(
        [
            np.hypot(m["cloud_dx_px"], m["cloud_dy_px"]) / 10
            for _, m in sorted(motion.items())
        ]
    )
    # A 26 px inset clears the gradient, Gaussian, rotation and smear supports.
    mask = np.zeros((108, 321), bool)
    mask[26:-26, 26:-26] = True
    generator = np.random.default_rng(427)
    rows = {}
    for f, motion_deg in zip(sorted(motion), direction):
        real = frames[f][282:390, 125:446].astype(np.float32)
        noise = generator.standard_normal(real.shape).astype(np.float32)
        textures = {
            "recorded": real,
            "elongated": cv2.GaussianBlur(noise, (0, 0), 8, sigmaY=2.5),
            "weak": cv2.GaussianBlur(noise, (0, 0), 5, sigmaY=3.5),
        }
        for model in RULES:
            target = -data[model + "_deg"][f // 5]
            for name, texture in textures.items():
                sample = plant(texture, mask, target, motion_deg, name == "recorded")
                rows.setdefault((model, name), []).append(sample)
    stats = {}
    for end in (100, 500):
        keep = selected["frame"] < end
        obs = selected["texture_base"][keep]
        summary = {
            "samples": len(obs),
            "motion_mean_deg": direction[keep].mean(),
            "speed_mean_px_per_frame": speed[keep].mean(),
            "observed_mean_deg": obs.mean(),
            "observed_coherence_mean": selected["texture_coherence"][keep].mean(),
        }
        for (model, name), samples in rows.items():
            target = -selected[model + "_deg"][keep]
            summary.setdefault(model, {})[name] = summarize(
                np.asarray(samples)[keep], direction[keep], target, obs
            )
        stats[f"5_to_{end - 5}"] = summary
    return stats


def run(source, out):
    data = np.genfromtxt(source / "orientation.csv", names=True, delimiter=",")
    np.testing.assert_array_equal(data["frame"], np.arange(0, 1031, 5))
    result = {"drift": drift(data), "blur": simulate(data, source, decode())}
    out.mkdir(exist_ok=True, parents=True)
    (out / "texture_controls.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", action="store_true", help="Read tables from out/")
    out = ROOT / "out"
    cv2.setNumThreads(1)
    result = run(out if parser.parse_args().fresh else REFERENCE, out)
    reference = json.loads((REFERENCE / "texture_controls.json").read_text())
    compare_json(reference, result, "texture_controls", SAME_FLOW)
    print("PASS: texture_controls.json values agree", agreement(SAME_FLOW))
