"""Compare leveling models, image texture and the effect of turning the axes."""

import csv
import json
from pathlib import Path

import cv2
import numpy as np
from analyze import read_pairs, solve

ROOT = Path(__file__).resolve().parents[1]
SCALE = 0.35 / 428


def projection(b, a, p, e):
    # Components in local horizontal right, forward, up coordinates.
    up = np.stack([np.sin(b), -np.cos(b) * np.sin(p), np.cos(b) * np.cos(p)], axis=-1)
    level_right = np.stack([np.cos(a), -np.sin(a), np.zeros_like(a)], axis=-1)
    level_up = np.stack(
        [-np.sin(a) * np.sin(e), -np.cos(a) * np.sin(e), np.cos(e) * np.ones_like(a)],
        axis=-1,
    )
    return np.arctan2((up * level_right).sum(-1), (up * level_up).sum(-1))


def angles(bank, azimuth, pitch=3.6, elevation=-2, constant=False):
    b, a = np.deg2rad([bank, azimuth])
    p = np.deg2rad(pitch) / (1 if constant else np.cos(b))
    return b + np.arctan(np.tan(p) * np.sin(a)), projection(
        b, a, p, np.deg2rad(elevation)
    )


def texture(image, sigma=2.5, parity=None):
    # The same direction survives contrast reversal. Mask bright display symbols.
    raw = image.astype(np.float32)
    hide = (raw - cv2.medianBlur(image, 9) > 25).astype(np.uint8)
    valid = cv2.dilate(hide, np.ones((17, 17), np.uint8))[282:390, 125:446] == 0
    if parity is not None:
        idx = np.arange(1 - parity, len(raw), 2)
        low = np.maximum(idx - 1, parity)
        high = np.minimum(idx + 1, 478 + parity)
        raw[idx] = 0.5 * (raw[low] + raw[high])
    dy, dx = np.gradient(cv2.GaussianBlur(raw, (0, 0), sigma))
    z = (dy[282:390, 125:446] - 1j * dx[282:390, 125:446])[valid].astype(complex)
    if not z.size or not np.sum(abs(z) ** 2):
        raise ValueError("No texture signal")
    axis = np.sum(z**2) / np.sum(abs(z) ** 2)
    return np.angle(axis) / 2, abs(axis)


def controls():
    # Straight ahead, side-on bank, and a pitched aircraft looking left.
    cases = np.deg2rad([[-30, 0, 0], [-30, 90, 0], [0, -90, 4], [0, 90, 4]])
    actual = np.degrees(projection(*cases.T, 0))
    if not np.allclose(actual, [-30, 0, -4, 4], atol=1e-10):
        raise ValueError("Bad projected-up convention")
    y, x = np.mgrid[:480, :640]
    checks = {}
    for deg in (-30, 0, 20, 40):
        a = np.deg2rad(deg)
        img = np.uint8(
            100 + 45 * np.cos((y * np.cos(a) - x * np.sin(a)) * 2 * np.pi / 36)
        )
        found = float(np.degrees(texture(img)[0]))
        if abs(found - deg) > 0.15:
            raise ValueError("Bad streak-angle sign or scale")
        checks[str(deg)] = found
    return checks


def axial(deg):
    return (deg + 90) % 180 - 90


def texture_checks(frames, models):
    metrics = {}
    measurements = {}
    for name, s, parity in (
        ("base", 2.5, None),
        ("fine", 1.5, None),
        ("coarse", 4, None),
        ("even", 2.5, 0),
        ("odd", 2.5, 1),
    ):
        raw = np.array([texture(f, s, parity) for f in frames[::5]])
        angle = np.degrees(raw[:, 0])
        measurements[name] = angle
        if name == "base":
            measurements["coherence"] = raw[:, 1]
        metrics[name] = {}
        for model, turns in models.items():
            diff = axial(angle + np.degrees(turns))
            # Remove one offset for every model when comparing relative shape.
            offset = float(
                np.degrees(np.angle(np.mean(np.exp(2j * np.deg2rad(diff))))) / 2
            )
            residual = axial(diff - offset)
            row = {
                "best_offset_deg": offset,
                "demeaned_rms_deg": float(np.sqrt(np.mean(residual**2))),
            }
            if model != "images":
                row.update(
                    rms_deg=float(np.sqrt(np.mean(diff**2))),
                    first_half_mean_deg=float(np.mean(diff[:103])),
                    last_half_mean_deg=float(np.mean(diff[103:])),
                )
            metrics[name][model] = row
    return metrics, measurements


def fit(edges, theta):
    metrics, path = solve(edges, theta)
    if metrics["iterations"] >= 40:
        raise ValueError("Inspect orientation fit convergence")
    metrics.update(
        down_deg=float(path[-1, 2] * SCALE),
        first_angle_deg=float(path[0, 3]),
        last_angle_deg=float(path[-1, 3]),
        turn_deg=float(path[-1, 3] - path[0, 3]),
    )
    return metrics, path


def run(source, out, frames):
    edges = read_pairs(source / "matches.csv")
    hud = np.genfromtxt(source / "display.csv", names=True, delimiter=",")
    bank = hud["bank_deg"][::5]
    azimuth = hud["azimuth_deg"][::5]
    additive, projected = angles(bank, azimuth)
    with (source / "paths.csv").open() as stream:
        free = np.array(
            [
                float(r["rotation_deg"])
                for r in csv.DictReader(stream)
                if r["method"] == "images"
            ]
        )
    models = {"images": np.radians(free), "additive": additive, "projected": projected}
    metrics, streaks = texture_checks(frames, models)
    stats = {"stripe_controls_deg": controls(), "texture": metrics, "fits": {}}
    paths = {}
    for name, theta in (
        ("additive", additive),
        ("projected", projected),
        ("constant_pitch", angles(bank, azimuth, constant=True)[1]),
        ("pitch2.6", angles(bank, azimuth, pitch=2.6)[1]),
        ("pitch4.6", angles(bank, azimuth, pitch=4.6)[1]),
        ("elevation-1.5", angles(bank, azimuth, elevation=-1.5)[1]),
        ("elevation-2.5", angles(bank, azimuth, elevation=-2.5)[1]),
        ("bank-0.5", angles(bank - 0.5, azimuth)[1]),
        ("bank+0.5", angles(bank + 0.5, azimuth)[1]),
    ):
        info, paths[name] = fit(edges, theta)
        stats["fits"][name] = info
    # Mix the projected local increments into the additive axes.
    delta = additive - projected
    mid = (delta[1:] + delta[:-1]) / 2
    x, y = np.diff(paths["projected"][:, 1:3], axis=0).T
    leakage = np.r_[0, np.cumsum(x * np.sin(mid))]
    compression = np.r_[0, np.cumsum(y * (np.cos(mid) - 1))]
    diff = paths["additive"][:, 2] - paths["projected"][:, 2]
    stats["difference"] = {
        "refitted_px": float(diff[-1]),
        "mix_from_x_px": float(leakage[-1]),
        "change_in_y_factor_px": float(compression[-1]),
        "unexplained_by_reprojection_px": float(
            diff[-1] - leakage[-1] - compression[-1]
        ),
        "first_half_mix_px": float(leakage[103]),
    }
    with (out / "orientation.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "frame",
                "bank_deg",
                "azimuth_deg",
                "free_change_deg",
                "additive_deg",
                "projected_deg",
                "additive_y_px",
                "projected_x_px",
                "projected_y_px",
                "additive_drop_deg",
                "projected_drop_deg",
                "difference_px",
                "mix_x_px",
                "mix_y_px",
                *["texture_" + k for k in streaks],
            ]
        )
        for i in range(len(bank)):
            ya = paths["additive"][i, 2]
            xp, yp = paths["projected"][i, 1:3]
            writer.writerow(
                [
                    5 * i,
                    bank[i],
                    azimuth[i],
                    free[i] - free[0],
                    np.degrees(additive[i]),
                    np.degrees(projected[i]),
                    ya,
                    xp,
                    yp,
                    ya * SCALE,
                    yp * SCALE,
                    diff[i],
                    leakage[i],
                    compression[i],
                    *[arr[i] for arr in streaks.values()],
                ]
            )
    with (out / "orientation_paths.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["method", "frame", "x_px", "y_px", "rotation_deg", "along_px", "bow_px"]
        )
        for name, path in paths.items():
            for frame, *values in path:
                writer.writerow([name, int(frame), *values])
    (out / "orientation.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )
    print(
        "Apparent down, additive / projected (degrees):",
        *(round(stats["fits"][m]["down_deg"], 6) for m in ("additive", "projected")),
    )
    return paths["projected"]


if __name__ == "__main__":
    from extract import decode

    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    run(ROOT / "results", out, decode())
