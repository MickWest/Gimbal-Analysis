"""Hold the Figure 6 plan view fixed. Change only the object's height.

Run after figure6_movie.py --preview, or use the saved coordinates. Local
Cartesian model, fixed observer altitude and no correction for curvature.
The input omits a target at the initial sample, so we start at the
nominal 8 NM and -2 degrees as in the paper, before using the plotted data.
"""

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
data = np.genfromtxt(ROOT / "results/figure6-tracks.csv", delimiter=",", names=True)
frame = data["frame"]
np.testing.assert_array_equal(frame, np.arange(1, 1032, 10))
assert np.ptp(data["jet_z_nm"]) == 0
d = np.hypot(
    data["object_x_nm"] - data["jet_x_nm"], data["object_y_nm"] - data["jet_y_nm"]
)
z = data["object_z_nm"].copy()
assert np.isnan(d[0]) and np.isnan(z[0])
d[0] = 8 * np.cos(-2 * 3.14159 / 180)
z[0] = 8 * np.sin(-2 * 3.14159 / 180)
el = np.rad2deg(np.arctan2(z, d))
level_el = np.rad2deg(np.arctan2(z[0], d))
height = (z - z[0]) * 6076.12
np.testing.assert_allclose(el, (-2 + np.arange(104) * 0.05 / 104), atol=3e-6, rtol=0)
np.testing.assert_allclose(d * np.tan(np.deg2rad(level_el)), z[0], atol=1e-8)
assert np.all(np.rint(level_el) == -2)
print(
    "Default model: height change in ft, elevation change in degrees",
    height[-1],
    el[-1] - el[0],
)
print(
    "Fixed altitude: elevation extrema, change in degrees",
    level_el.min(),
    level_el.max(),
    level_el[-1] - level_el[0],
)
for a, b in [(1, 1031), (821, 941)]:
    i, j = (a - 1) // 10, (b - 1) // 10
    print(
        a,
        b,
        "paper height change",
        height[j] - height[i],
        "paper angle change",
        el[j] - el[i],
        "level angle change",
        level_el[j] - level_el[i],
    )
out = ROOT / "out/fig6"
out.mkdir(parents=True, exist_ok=True)
np.savetxt(
    out / "figure6-height.csv",
    np.c_[frame, d, el, height, level_el],
    fmt=["%d"] + ["%.8f"] * 4,
    delimiter=",",
    comments="",
    header="frame,horizontal_nm,model_elevation_deg,model_gain_ft,constant_height_elevation_deg",
)
