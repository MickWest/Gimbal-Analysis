"""Level the Katana from single-frame cloud texture and test two predicted axes.

All directions in streaks.csv are clockwise from image right (degrees, y down).
Each *_drop is cumulative apparent down in degrees after refitting translations.
Each *_diff_N is the mean absolute brightness difference at separation N pixels.
"""

import argparse
import csv
import json

import cv2
import numpy as np
import orientation
from analyze import read_pairs
from extract import ROOT, decode
from geometry import offset_y
from sensitivity_checks import FAST, agreement, compare_json
from scipy.ndimage import gaussian_filter1d

REFERENCE = ROOT / "results"
MODELS = ("additive", "projected")
SPACINGS = (8, 16, 24)


def sin_cos_slope(bank, azimuth):
    """Older reduced-bank approximation expressed as raw clockwise slope."""
    a = np.deg2rad(azimuth)
    pitch = 3.6 / np.cos(np.deg2rad(bank))
    return -(bank * np.cos(a) + pitch * np.sin(a))


def brightness_pairs(image, directions):
    """Use identical centers for all six tests, including the longest baseline."""
    raw = image.astype(np.float32)
    symbols = np.uint8(raw - cv2.medianBlur(image, 9) > 25)
    # The texture mask has an 8 px guard. Add the maximum half-spacing so
    # both endpoints stay inside the same cloud region and clear of symbols.
    pad = max(SPACINGS) // 2
    size = 17 + 2 * pad
    excluded = cv2.dilate(symbols, np.ones((size, size), np.uint8))
    x0, y0 = 125 + pad, 282 + pad
    y, x = np.where(excluded[y0 : 390 - pad, x0 : 446 - pad] == 0)
    if len(x) <= 1000:
        raise ValueError("Too few cloud pixels for brightness pairs")
    x, y = (x + x0)[:, None], (y + y0)[:, None]
    smooth = cv2.GaussianBlur(raw, (0, 0), 1.5)

    def samples(dx, dy):
        return cv2.remap(
            smooth, np.float32(x + dx), np.float32(y + dy), cv2.INTER_LINEAR
        )

    result = {}
    for model, radians in directions.items():
        for spacing in SPACINGS:
            dx = spacing / 2 * np.cos(radians)
            dy = spacing / 2 * np.sin(radians)
            difference = samples(dx, dy) - samples(-dx, -dy)
            result[f"{model}_diff_{spacing}"] = float(np.mean(np.abs(difference)))
    return result


def window(columns, select):
    """Descriptive comparisons. Adjacent frames share cloud features."""
    data = {key: values[select] for key, values in columns.items()}
    a, p = (data[f"{m}_residual"] for m in MODELS)
    stats = {
        "n": len(a),
        "last_frame": int(data["frame"][-1]),
        "additive_rms": float(np.sqrt(np.mean(a**2))),
        "projected_rms": float(np.sqrt(np.mean(p**2))),
        "projected_closer": int(np.count_nonzero(abs(p) < abs(a))),
        "share_of_final_gap_at_end": data["gap_fraction"][-1],
    }
    for spacing in SPACINGS:
        a, p = (data[f"{m}_diff_{spacing}"] for m in MODELS)
        stats[f"distance_{spacing}"] = {
            "additive_absdiff": a.mean(),
            "projected_absdiff": p.mean(),
            "projected_lower": int(np.count_nonzero(p < a)),
        }
    return stats


def late_offsets(frames, path):
    """Repeat the published centroid test on two intervals and three paths."""
    values = {}
    for start, end in [(820, 940), (975, 995)]:
        segment = path[start // 5 : end // 5 + 1]
        result = {"center": float(segment[-1, 2] - segment[0, 2])}
        for cutoff in (10, 20, 30):
            registered = []
            for frame, _, y, rot, *_ in segment:
                mask = (frames[int(frame)][210:264, 280:360] < cutoff).astype(np.uint8)
                n, _, areas, centers = cv2.connectedComponentsWithStats(
                    mask, connectivity=8
                )
                if n < 2:
                    raise ValueError(f"No dark patch at {frame}")
                k = 1 + np.argmax(areas[1:, cv2.CC_STAT_AREA])
                x0, y0 = centers[k] + [280, 210]
                registered.append(y + offset_y({"rotation_deg": rot}, x0, y0))
            result[str(cutoff)] = float(registered[-1] - registered[0])
        values[f"{start}_to_{end}"] = result
    return values


def run(source, out, frames):
    table = np.genfromtxt(source / "orientation.csv", names=True, delimiter=",")
    edges = read_pairs(source / "matches.csv")
    frame = np.arange(0, len(frames), 5)
    np.testing.assert_array_equal(frame, table["frame"])
    _, texture = orientation.texture_checks(frames, {})
    for key, values in texture.items():
        np.testing.assert_allclose(values, table["texture_" + key], rtol=0, atol=1e-5)

    # The predicted raw-image slope has the opposite sign to the leveling turn.
    models = {m: -table[m + "_deg"] for m in MODELS}
    streak = texture["base"]
    sin_cos = sin_cos_slope(table["bank_deg"], table["azimuth_deg"])
    directions = {
        **models,
        "streak": streak,
        "sin_cos": sin_cos,
        **{k: texture[k] for k in ("fine", "coarse", "even", "odd")},
        # Six sampled steps give a Gaussian time sigma of about one second.
        "smoothed": gaussian_filter1d(streak, 6),
    }
    stats, drop = {}, {}
    for name, slope in directions.items():
        fit, path = orientation.fit(edges, -np.deg2rad(slope))
        np.testing.assert_array_equal(path[:, 0], frame)
        drop[name] = path[:, 2] * orientation.SCALE
        stats[name] = {
            "drop_deg": fit["down_deg"],
            "rms_px": fit["rms_px"],
            "end_px": fit["dy_px"],
            "bend_px": fit["bow_px"],
        }
        if name in (*MODELS, "streak"):
            stats[name]["late_down_px"] = late_offsets(frames, path)
        if name in MODELS:
            np.testing.assert_allclose(
                drop[name], table[name + "_drop_deg"], rtol=0, atol=1e-8
            )

    gap = drop["additive"] - drop["projected"]
    columns = {
        "frame": frame,
        "seconds": frame * 1001 / 30000,
        "az": table["azimuth_deg"],
        "sin_cos": sin_cos,
        "streak": streak,
        **models,
        **{m + "_residual": orientation.axial(streak - models[m]) for m in MODELS},
        "gap_fraction": gap / gap[-1],
        **{k + "_drop": v for k, v in drop.items()},
    }
    pairs = [
        brightness_pairs(frames[f], {m: np.deg2rad(models[m][i]) for m in MODELS})
        for i, f in enumerate(frame)
    ]
    for key in pairs[0]:
        columns[key] = np.array([row[key] for row in pairs])

    stats["sin_cos"]["streak_rms_deg"] = float(
        np.sqrt(np.mean(orientation.axial(streak - sin_cos) ** 2))
    )
    stats["sin_cos"]["projected_rms_deg"] = float(
        np.sqrt(np.mean(orientation.axial(models["projected"] - sin_cos) ** 2))
    )
    stats["gap_deg"] = gap[-1]
    stats["reduction_pct"] = 100 * gap[-1] / drop["additive"][-1]
    stats["opening_step"] = {
        "x_px": table["projected_x_px"][1],
        "additive_y_px": table["additive_y_px"][1],
        "projected_y_px": table["projected_y_px"][1],
        "extra_px_from_x": table["mix_x_px"][1],
    }
    stats["whole"] = {
        "extra_px_from_x": table["mix_x_px"][-1],
        "actual_extra_px": table["difference_px"][-1],
    }
    stats["windows"] = {
        "early": window(columns, frame < 500),
        "late": window(columns, frame >= 500),
        "all": window(columns, slice(None)),
    }
    out.mkdir(exist_ok=True, parents=True)
    with (out / "streaks.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(zip(*columns.values(), strict=True))
    (out / "streaks.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )
    return stats


def compare(out):
    def read(folder):
        return np.genfromtxt(folder / "streaks.csv", names=True, delimiter=",")

    expected, actual = read(REFERENCE), read(out)
    if actual.dtype.names != expected.dtype.names:
        raise ValueError("Check streaks.csv header")
    for field in expected.dtype.names if FAST else ():
        np.testing.assert_allclose(
            actual[field],
            expected[field],
            rtol=0,
            atol=1e-5,
            equal_nan=False,
            err_msg=field,
        )
    compare_json(
        json.loads((REFERENCE / "streaks.json").read_text()),
        json.loads((out / "streaks.json").read_text()),
        "streaks",
    )
    print("PASS: streaks.csv and streaks.json agree", agreement())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Use matches.csv and orientation.csv in out/ after scripts/reproduce.py",
    )
    args = parser.parse_args()
    cv2.setNumThreads(1)
    out = ROOT / "out"
    result = run(out if args.fresh else REFERENCE, out, decode())
    for method in (
        *MODELS,
        "streak",
        "sin_cos",
        "fine",
        "coarse",
        "even",
        "odd",
        "smoothed",
    ):
        print(f"{method:10} {result[method]['drop_deg']:.6f} degrees down")
    compare(out)
