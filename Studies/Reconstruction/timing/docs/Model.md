**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/timing/docs/Model.md.html)**

[Gimbal reconstruction](../../README.md) / Figure 7 timing

# How Figure 7 assigns speeds to frames

In the 8 nautical mile example in [Peings and von Rennenkampff, pp. 11–14](https://arxiv.org/pdf/2306.08773v2#page=11), the modeled object is moving slowly through the air during the long rotation. The lowest ten-frame horizontal airspeed with its midpoint inside the shaded band is 32.06 knots, just 1.19 knots above the minimum for the whole track. The model supports a broad overlap. The exact timing depends on how the graph assigns each speed to a frame.

![Figure 7 plots the slowest ground and air averages at 711 and 891. Their intervals center on 751 and 931.](../../../../images/speed-windows.svg)

*The two rows use the same scale and different starting frames. Each average covers ten consecutive speed intervals.*

| Horizontal speed | Minimum as plotted | Frames averaged | Center of average | Lowest individual interval |
|---|---|---|---|---|
| Ground | 12.47 kt at 711 | 701–801 | 751 | 3.33 kt over 761–771 |
| Air | 33.99 kt at 891 | 881–981 | 931 | 30.87 kt over 941–951 |

Figure 7 marks the first rotation at 720 and shades frames 861–920 for the long rotation. The ground minimum's center falls 31 frames after that first marker. The air minimum's center falls 11 frames after the shaded band. Both averages include some of the marked rotation. Their centers describe the averaging windows. Neither gives an exact time for a maneuver.

**[What happens if we change the path?](TwoStops.md)** Peings points out that other settings can put the speed minima inside both rotations. We test that proposal separately, including the stronger condition of zero horizontal speed.

## Why the difference is 40 frames

The [published program](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L304-L400) computes horizontal speed from positions ten frames apart. In the row for frame 891 the first speed uses frames 881 and 891. The program averages it with the next nine speeds, ending with the interval 971–981. The midpoint of 881–981 is 931.

For a full window labeled F, the first interval starts at F−10 and the last ends at F+90. Their combined span is 100 frames, or 3.33 seconds at the model's 30 frames per second. The center is F+40, or 1.33 seconds later than the label. This moves both minima equally and leaves their separation unchanged.

The rule holds for the ten-frame samples labeled 21 through 941. Labels 1 and 11 reuse copies of the first available interval. After 941 the windows shrink. For example, label 1031 represents just 1021–1031, centered at 1026. The calculation uses the mean of the contributing midpoints, counting any copies.

## How much of the slowdown overlaps the rotation?

The paper describes airspeed below 50 knots around frame 900. Here are the counts for horizontal airspeed within 861–920. Each row uses its own definition of time.

| Values selected | Below 50 kt | Range in kt |
|---|---|---|
| Averages by plotted frame | 6 of 6 | 33.99–38.98 |
| Averages by center | 4 of 6 | 36.43–55.43 |
| Ten-frame speeds by midpoint | 5 of 6 | 32.06–51.17 |
| Ten-frame speeds with both endpoints inside | 4 of 5 | 32.06–51.17 |

The interval 911–921 has its midpoint inside and its last frame outside. These counts describe the same track. Adjacent averages share nine of ten speeds. The individual intervals also depend on the model's interpolated cloud motion and assumed geometry.

## Direction and speed

The model assumes an initial range of 8 nautical miles, a 120 kt wind from −35° relative to the aircraft's initial heading, and a ground track along a line at −20°. A horizontal speed gives a magnitude. To test direction, project the velocity onto a specified axis and check the sign.

| Horizontal component | Shared frame of adjacent intervals | Before, kt | After, kt |
|---|---|---|---|
| Ground along the −20° axis | 771 | +3.32 | −3.89 |
| Air along the −20° axis | 941 | +4.83 | −1.81 |
| Air toward the wind source at −35° | 961 | +0.69 | −4.91 |

The original program reports frame 781, the end of the first reversed ground interval. The table gives the boundary between adjacent intervals of opposite sign. A reversal along one axis still allows motion across it. During 941–951, for instance, the model still has 30.87 kt of horizontal airspeed and climbs at 12.59 kt. These times belong to the specified model and the rotation markers supplied in the paper. No radar timestamps enter the calculation.

## Reproduce the numbers

The [verified setup](../../docs/Verify.md#rerun-the-published-model-and-vary-its-assumptions) uses Python 3.11 with NumPy, SciPy and Matplotlib. Place the unchanged [program](https://raw.githubusercontent.com/ypeings/Gimbal-UAP/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py) and [input table](https://raw.githubusercontent.com/ypeings/Gimbal-UAP/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov) together in `out/inputs/`. Run from the study folder with the [requirements](../../requirements.txt) installed.

```sh
python3 timing/scripts/model.py --inputs out/inputs --out out
```

[`scripts/model.py`](../scripts/model.py) verifies both SHA-256 hashes, runs the published code with its default settings in a temporary directory, calculates velocities independently from its positions and checks all 104 averages on each curve against the plotted arrays. It makes no network requests. The original plotting code uses Matplotlib's noninteractive Agg backend for this run.

[`results/model.json`](../results/model.json) contains the summary. [`results/model.csv`](../results/model.csv) contains all 104 rows. Speeds use knots. Times use the input table's frame numbers. The first modeled target position is at frame 11, so the first speed covers 11–21. The individual velocities in the first two rows are blank.

| Columns | Meaning |
|---|---|
| `label` | Frame printed on the horizontal axis for the mean |
| `start`, `end`, `midpoint` | Times of an individual ten-frame interval |
| `ground_kt`, `air_kt` | Horizontal speed magnitudes |
| `ground_along_kt`, `air_along_kt` | Signed components toward −20° |
| `air_upwind_kt`, `vertical_kt` | Signed air component toward −35° and climb rate, positive upward |
| `mean_start`, `mean_end`, `mean_center` | Time span and mean midpoint of contributing intervals |
| `mean_ground_kt`, `mean_air_kt` | Means of horizontal speed magnitudes |
