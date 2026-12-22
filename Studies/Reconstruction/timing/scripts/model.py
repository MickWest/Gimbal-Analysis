"""Check the time labels on the default horizontal speeds in arXiv:2306.08773v2.

Run only after obtaining the two files named in INPUTS. No network requests.
The upstream program runs with its defaults in a temporary working directory.
"""
import argparse
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
import json
import math
import os
from pathlib import Path
import runpy
from statistics import fmean
import tempfile
import warnings

import numpy as np


COMMIT = "0ed79b37dafc5f263ee24102ba7cc41310e5180f"
URL = f"https://raw.githubusercontent.com/ypeings/Gimbal-UAP/{COMMIT}/"
PROGRAM = "Gimbal_LoS_main.py"
INPUTS = {
    PROGRAM: "e12144b322cf2916be2b8f69995fefdb282679a35f3f7350cc8abea8391cf29f",
    "Data_Banking-Az-nFov": "f1f7e3365dbdf8281d9d9566f392aff5adcae460431b8357a81f8394e3822a55",
}
BAND = (861, 920)
STEP = 720


def run_original(source):
    """Copy the exact bytes checked, so later edits cannot swap the program."""
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder).resolve()
        for name, expected in INPUTS.items():
            path = source / name
            if not path.is_file():
                raise SystemExit(f"Missing {name}. Obtain it from {URL}{name}")
            content = path.read_bytes()
            if sha256(content).hexdigest() != expected:
                raise SystemExit(f"SHA-256 mismatch for {name}. Stopped before running the source.")
            (work / name).write_bytes(content)
        (work / "Figures").mkdir()
        os.environ.update(MPLBACKEND="Agg", MPLCONFIGDIR=str(work), XDG_CACHE_HOME=str(work))
        before = Path.cwd()
        try:
            os.chdir(work)
            with redirect_stdout(io.StringIO()), warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="FigureCanvasAgg is non-interactive")
                state = runpy.run_path(PROGRAM)
            if not Path("Figures/Fig_speed.pdf").is_file():
                raise RuntimeError("Missing speed plot from upstream run")
        finally:
            os.chdir(before)
        return state


def calculate(state):
    """Rebuild each interval from the positions. Match the published angular constant."""
    frame = state["frame"]
    np.testing.assert_array_equal(frame, np.arange(1, 1032, 10))

    def unit(degrees):
        radians = degrees * 3.14159 / 180
        return np.array([math.sin(radians), math.cos(radians)])

    upwind = unit(state["Wind_direction"])
    along = unit(state["head_object"])
    # The source fills positions 1..103. Position 0 is a placeholder.
    pos = np.column_stack([state[key][1:] for key in ("Gx", "Gy", "Gz")])
    velocity = np.diff(pos, axis=0) * 3600 / (state["dt"] * np.diff(frame[1:])[:, None])
    ground = velocity[:, :2]
    air = ground + state["Wind_speed"] * upwind
    raw = {
        "ground_kt": np.linalg.norm(ground, axis=1),
        "air_kt": np.linalg.norm(air, axis=1),
        "ground_along_kt": ground @ along,
        "air_along_kt": air @ along,
        "air_upwind_kt": air @ upwind,
        "vertical_kt": velocity[:, 2],
    }
    records = []
    for i, label in enumerate(frame.astype(int).tolist()):
        # The first two entries for each plotted speed duplicate entry 2. Past
        # the last full window, slicing stops at the end with no extra padding.
        j = [max(2, k) for k in range(i, min(i+10, len(frame)))]
        records.append({
            "label": label,
            "start": label-10 if i >= 2 else None,
            "end": label if i >= 2 else None,
            "midpoint": label-5 if i >= 2 else None,
            **{key: float(series[i-2]) if i >= 2 else None for key, series in raw.items()},
            "mean_start": int(frame[j[0]-1]),
            "mean_end": int(frame[j[-1]]),
            "mean_center": fmean(frame[k]-5 for k in j),
            "mean_ground_kt": fmean(raw["ground_kt"][k-2] for k in j),
            "mean_air_kt": fmean(raw["air_kt"][k-2] for k in j),
        })
    # Test every plotted point against the source, including copies and short windows.
    for label, key in [("mean_ground_kt", "v2d"), ("mean_air_kt", "V2d")]:
        np.testing.assert_allclose([r[label] for r in records], state[key], rtol=0, atol=1e-8)
    np.testing.assert_allclose([r["mean_center"] - r["label"] for r in records[2:-9]], 40)
    return records


def describe(records, state):
    raw = records[2:]
    fps = 1 / state["dt"]

    def minima(key):
        mean = min(records, key=lambda r: r["mean_" + key])
        segment = min(raw, key=lambda r: r[key])
        return {
            "plotted_label": mean["label"],
            "mean_kt": mean["mean_" + key],
            "mean_start": mean["mean_start"],
            "mean_end": mean["mean_end"],
            "mean_center": mean["mean_center"],
            "interval_kt": segment[key],
            "interval_start": segment["start"],
            "interval_end": segment["end"],
            "interval_midpoint": segment["midpoint"],
            "vertical_kt_at_interval": segment["vertical_kt"],
        }

    def flips(component):
        return [{"shared_frame": a["end"], "before_kt": a[component], "after_kt": b[component]}
                for a, b in zip(raw, raw[1:]) if (a[component] >= 0) != (b[component] >= 0)]

    def below(rows, time, key):
        return {
            "times": [r[time] for r in rows],
            "count": len(rows),
            "under_50_count": sum(r[key] < 50 for r in rows),
            "under_50_times": [r[time] for r in rows if r[key] < 50],
            "min_kt": min(r[key] for r in rows),
            "max_kt": max(r[key] for r in rows),
        }

    def inside(time):
        return [r for r in raw if BAND[0] <= r[time] <= BAND[1]]

    full = [r for r in raw if BAND[0] <= r["start"] and r["end"] <= BAND[1]]
    covering = next(r for r in raw if r["start"] < STEP <= r["end"])
    return {
        "source_commit": COMMIT,
        "fps": fps,
        "first_marker": STEP,
        "ground_at_first_marker_kt": covering["ground_kt"],
        "shaded_band": list(BAND),
        "full_window_labels": [records[2]["label"], records[-10]["label"]],
        "full_window_center_minus_label_frames": 40,
        "full_window_center_minus_label_seconds": 40/fps,
        "ground_minimum": minima("ground_kt"),
        "air_minimum": minima("air_kt"),
        "component_sign_changes": {key: flips(key) for key in
                                   ("ground_along_kt", "air_along_kt", "air_upwind_kt")},
        "first_reversed_interval_end_printed_by_source": int(state["revf"]),
        "air_speed_in_shaded_band": {
            "mean_by_plotted_label": below(inside("label"), "label", "mean_air_kt"),
            "mean_by_center": below(inside("mean_center"), "mean_center", "mean_air_kt"),
            "interval_by_midpoint": below(inside("midpoint"), "midpoint", "air_kt"),
            "interval_entirely_inside_by_midpoint": below(full, "midpoint", "air_kt"),
        },
    }


def rounded(x):
    if isinstance(x, dict):
        return {key: rounded(value) for key, value in x.items()}
    if isinstance(x, list):
        return [rounded(value) for value in x]
    return round(x, 6) if isinstance(x, float) else x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="Directory with both source files")
    parser.add_argument("--out", type=Path, required=True, help="Directory for model.csv and model.json")
    args = parser.parse_args()
    state = run_original(args.inputs)
    records = calculate(state)
    summary = describe(records, state)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "model.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rounded(records))
    (args.out / "model.json").write_text(
        json.dumps(rounded(summary), indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
