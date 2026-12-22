"""Execute the two published branches from verified upstream files. No downloads."""

import argparse
import contextlib
import csv
import hashlib
import io
import os
import runpy
import tempfile
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
PROG = "Gimbal_LoS_main.py"
HASHES = {
    PROG: "e12144b322cf2916be2b8f69995fefdb282679a35f3f7350cc8abea8391cf29f",
    "Data_Banking-Az-nFov": "f1f7e3365dbdf8281d9d9566f392aff5adcae460431b8357a81f8394e3822a55",
}


def run(files, far):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        for name, content in files.items():
            if far and name == PROG:
                assert content.count(b'path_type="const_head"') == 1
                content = content.replace(
                    b'path_type="const_head"', b'path_type="const_alt"'
                )
            (tmp / name).write_bytes(content)
        (tmp / "Figures").mkdir()
        start = Path.cwd()
        try:
            os.chdir(tmp)
            with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
                warnings.filterwarnings(
                    "ignore", message="FigureCanvasAgg is non-interactive"
                )
                r = runpy.run_path(PROG)
            assert Path("Figures/Fig_speed.pdf").exists()
        finally:
            os.chdir(start)
    return r


def main(src, out):
    files = {k: (src / k).read_bytes() for k in HASHES}
    for k, b in files.items():
        if hashlib.sha256(b).hexdigest() != HASHES[k]:
            raise RuntimeError(f"Hash differs for {k}")
    with tempfile.TemporaryDirectory() as cache:
        os.environ.update(MPLBACKEND="Agg", MPLCONFIGDIR=cache, XDG_CACHE_HOME=cache)
        near = run(files, False)
        far = run(files, True)
    for key in [
        "x",
        "y",
        "z",
        "frame",
        "El",
        "LoS_smth",
        "Az_smth",
        "heading_angle",
        "x2",
        "y2",
    ]:
        np.testing.assert_array_equal(near[key], far[key])
    assert (
        near["path_type"] == "const_head"
        and far["path_type"] == "const_alt"
        and far["Alt_object"] == 18700
    )
    table = {"frame": near["frame"].astype(int)}
    for key in [
        "x",
        "y",
        "z",
        "x2",
        "y2",
        "heading_angle",
        "Az_smth",
        "LoS_smth",
        "El",
    ]:
        table[key] = near[key]
    for key, r in [("near", near), ("far", far)]:
        for axis in "xyz":
            col = np.array(r["G" + axis], float)
            col[0] = np.nan  # program uses a dummy 0,0,0 here
            table[key + "_" + axis] = col
        table[key + "_nm"] = [r["dist_init"], *r["distG2"][1:]]
        table[key + "_smooth_kt"] = r["V2d"]
    positions = np.stack([near["G" + a][1:] for a in "xyz"], axis=1)
    platform = np.stack([near[a][1:] for a in "xyz"], axis=1)
    vel = np.diff(positions, axis=0) * 10800
    vec = lambda degrees: np.array(
        [np.sin(degrees * 3.14159 / 180), np.cos(degrees * 3.14159 / 180)]
    )
    wind = near["Wind_direction"]
    av = vel[:, :2] + near["Wind_speed"] * vec(wind)
    axis = vec(wind + near["offset"])
    table["ground_along_kt"] = np.r_[np.nan, np.nan, vel[:, :2] @ axis]
    table["air_along_kt"] = np.r_[np.nan, np.nan, av @ axis]
    table["air_upwind_kt"] = np.r_[np.nan, np.nan, av @ vec(wind)]
    table["climb_kt"] = np.r_[np.nan, np.nan, vel[:, 2]]
    table["horiz_air_kt"] = np.r_[np.nan, np.nan, np.linalg.norm(av, axis=1)]
    table["air_3d_kt"] = np.r_[
        np.nan, np.nan, np.hypot(np.linalg.norm(av, axis=1), vel[:, 2])
    ]
    np.testing.assert_allclose(
        np.linalg.norm(positions - platform, axis=1), table["near_nm"][1:], atol=1e-11
    )
    out.mkdir(parents=True, exist_ok=True)
    with (out / "tracks.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(table)
        w.writerows(zip(*table.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "regenerated")
    args = p.parse_args()
    main(args.directory, args.out)
