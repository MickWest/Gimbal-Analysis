**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Rotation/checks/)**

[Gimbal rotation](../README.md) / [Method](../docs/Method.md) / Alternative measurements

# Does the rotation depend on which pixels we select?

Two alternative measurements use the [same recording](../source/GIMBAL.wmv). **Both new estimates place the midpoint of the third late rotation at frame 892.** The early change is smaller and depends more on how we measure the patch.

![The midpoint of the long rotation falls at 891 for the main measurement and at 892 for both alternatives.](../../../images/rotation-checks.svg)

*Changing the selected pixels shifts the halfway point by one frame. The end of the turn varies more.*

| Measurement | Early change | Bright only | Dark only, early | Third change | Third rotation at 10%, 50%, 90% |
|---|---:|---:|---:|---:|---:|
| Main result | +3.46° | +2.27° | +1.25° | −65.22° | 868, 891, 925 |
| Ellipse around the edge | +3.56° | +2.41° | +1.92° | −65.95° | 868, 892, 921 |
| Contrast-weighted axis | +3.94° | +2.63° | +1.17° | −64.80° | 868, 892, 926 |

Positive angles are clockwise. Picture labels start at 1. The table uses [the same time windows](../docs/Method.md#time-and-reference-angles) and a centered five-picture median for crossing times. The bright-only and dark-only windows omit the transition. Those changes need not add up to the full early change.

## Pixel selection

Decode the original brightness channel and use a 56 × 56 square beginning at column 290, row 210, counted from zero. Subtract the square’s median brightness, reverse the sign for a dark target and divide by the 99th percentile of that contrast. Keep the connected patch above half that level around the strongest peak. Blurring helps locate the peak. The measurements use the unblurred pixels.

The ellipse method interpolates the boundary between neighboring pixels. The weighted method gives each selected pixel a weight equal to its contrast above the cutoff. Both retain the original spacing of rows when measuring separate fields.

Across 24 combinations of method, cutoff (35%, 50%, 65%, 80%) and rows (all, even, odd), early change ranged from +2.99° to +5.98°. The third midpoint fell at 891–893. By 931, 94.9%–99.1% of the change had occurred. At half contrast using all rows, widening the reference windows and varying the median width between one, five and eleven pictures kept the third midpoint at 892.

Two short steps missed a 90% crossing by the start of their next reference window. The 80% ellipse using all rows missed the first step’s crossing by frame 731. The weighted method with wider windows and an eleven-picture median missed the second step’s crossing by frame 831. Both appear as `null` in [the results](results.json). Every third-rotation crossing was found.

These tests share the same footage and were chosen after inspection. They measure the displayed shape. They cannot establish the physical cause of its rotation.

## Repeat the checks

From the study folder with Python 3.11, FFmpeg and FFprobe on the path, use the [project environment](../docs/Method.md#repeat) or a fresh virtual environment. The [additional dependencies](requirements.txt) add SciPy to the main requirements. The reference run used FFmpeg and FFprobe 7.1.1.

```sh
python3 -m pip install -r checks/requirements.txt
python3 checks/rotation.py
python3 checks/check.py
```

[`rotation.py`](rotation.py) checks the video hash, independently converts brightness levels and uses a separate connected-component and eigenvector calculation to verify [the frame table](../results/axis.csv) and [event summary](../results/summary.json). All 9,270 angle entries agreed to CSV rounding. All reported event changes and crossing labels matched. Picture 372 mixes polarities and is excluded. No adjacent crops were identical.

The script also runs the two new measurements and writes `checks/out/results.json`. [`check.py`](check.py) compares it with [the saved run](results.json). Crossing labels, missing values and hashes must agree exactly. Floating-point values may differ by at most 0.0001 in their recorded units.
