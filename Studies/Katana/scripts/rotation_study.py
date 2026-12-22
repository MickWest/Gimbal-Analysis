"""Recompute the orientation study, including the alternative feature tracker."""

import csv
import json
import math
from itertools import zip_longest
from pathlib import Path

import cv2
import flow_gradients
import numpy as np
import orientation
import rotation_figure
import shear_control
import track_check
from sensitivity_checks import FAST, agreement, compare_json, same

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "results"


def compare_tracks(new, saved):
    # Different builds of optical flow can move borderline corners across the filters.
    limits = {
        "points": 500,
        "turn_deg": 3,
        "bow_px": 25,
        "rms_px": 0.10,
        "conditional_down_deg": 0.005,
    }
    for window in ("31", "41", "51"):
        for method in ("images", "bank", "pitch3.6", "projected"):
            row = new["windows"][window][method]
            expected = saved["windows"][window][method]
            for name, limit in limits.items():
                if name not in expected:
                    continue
                if not math.isclose(
                    row[name], expected[name], rel_tol=0, abs_tol=limit
                ):
                    raise ValueError(
                        f"Check optical flow {window} {method} {name}: "
                        f"{row[name]} vs {expected[name]}"
                    )


def compare(out):
    for name in ("orientation", "flow_gradients", "shear_control", "track_check"):
        expected = json.loads((REFERENCE / f"{name}.json").read_text())
        actual = json.loads((out / f"{name}.json").read_text())
        if name == "track_check":
            compare_tracks(actual, expected)
        else:
            compare_json(expected, actual, name)
    tables = ("orientation.csv", "orientation_paths.csv", "flow_gradients.csv")
    for name in tables if FAST else ():
        with (REFERENCE / name).open() as a, (out / name).open() as b:
            for i, (saved, new) in enumerate(
                zip_longest(csv.reader(a), csv.reader(b)), 1
            ):
                if (
                    saved is None
                    or new is None
                    or not all(same(x, y) for x, y in zip_longest(saved, new))
                ):
                    raise ValueError(f"Check {name} line {i}")
    print(
        "PASS: orientation, patch gradients, planted shear and three tracking windows"
    )
    print("Orientation, gradients and shear agree", agreement())


def run(source, out, frames):
    out.mkdir(exist_ok=True, parents=True)
    cv2.setNumThreads(1)
    orientation.run(source, out, frames)
    flow = flow_gradients.run(source, out)
    print(
        "Five-frame extra turns (deg):",
        *(round(x["extra_alignment_deg"], 4) for x in flow.values()),
    )
    shear_control.run(source, out)
    rotation_figure.draw(out)
    hud = np.genfromtxt(source / "display.csv", names=True, delimiter=",")
    tracks = track_check.run(frames, hud["bank_deg"], hud["azimuth_deg"], out)
    (out / "track_check.json").write_text(
        json.dumps(tracks, indent=2, allow_nan=False) + "\n"
    )
    for window, row in tracks["windows"].items():
        print(
            f"LK {window}: {row['images']['points']} tracks, "
            f"free {row['images']['turn_deg']:.3f} deg, "
            f"additive {row['pitch3.6']['conditional_down_deg']:.6f} deg, "
            f"projected {row['projected']['conditional_down_deg']:.6f} deg"
        )
    compare(out)


if __name__ == "__main__":
    from extract import decode

    run(REFERENCE, ROOT / "out", decode())
    print(
        "Used published display, original matches and poses. Decoded the WMV for new texture and tracks."
    )
