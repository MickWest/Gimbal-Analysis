"""Check the last digit against earlier examples and repeat the old endpoint fit."""

import json

import cv2
import numpy as np
from analyze import ROOT, read_pairs, solve
from extract import decode


def digit(image):
    # Compare the numeral, leaving out the L/R suffix and most of the degree sign.
    f = image.astype(np.float32)
    patch = (f - cv2.GaussianBlur(f, (0, 0), 2))[45:60, 310:328]
    patch -= patch.mean()
    return patch.ravel() / np.linalg.norm(patch)


def main():
    frames = decode()
    # The independent example of the digit 7 is from 7 degrees LEFT.
    templates = np.stack([digit(frames[f]) for f in (830, 818, 806)])
    print("Frame      6 L      7 L      8 L   (digit correlation)")
    for f in range(1026, 1031):
        scores = templates @ digit(frames[f])
        print(f"{f:5d}", *(f"{score:8.3f}" for score in scores))
        if f >= 1029 and np.argmax(scores) != 1:
            raise ValueError(f"Check the final digit at frame {f}")

    folder = ROOT / "results"
    rows = np.genfromtxt(folder / "display.csv", names=True, delimiter=",")
    if not np.array_equal(rows["frame"][rows["azimuth_deg"] == 7], [1029, 1030]):
        raise ValueError("Check the transition to 7 degrees right")
    edges = read_pairs(folder / "matches.csv")
    bank = np.deg2rad(rows["bank_deg"][::5])
    pitch = np.deg2rad(3.6) / np.cos(bank)
    expected = json.loads((folder / "summary.json").read_text())["fits"]["pitch3.6"]
    for limit in (6, 7):
        az = np.deg2rad(np.minimum(rows["azimuth_deg"][::5], limit))
        angles = bank + np.arctan(np.tan(pitch) * np.sin(az))
        fit, _ = solve(edges, angles)
        drop = fit["dy_px"]
        print(
            f"End at {limit} R: {drop:.5f} px down, {drop * 0.35 / 428:.8f} deg, "
            f"bend {fit['bow_px']:.5f} px"
        )
        if limit == 7 and abs(drop - expected["dy_px"]) > 1e-6:
            raise ValueError("Current fit differs from the reference")


if __name__ == "__main__":
    main()
