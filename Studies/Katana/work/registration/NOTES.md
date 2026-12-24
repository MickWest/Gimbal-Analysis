**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/work/registration/NOTES.md.html)**

[Gimbal Katana](../../README.md) / Experiment record

# What changes the result?

Exploratory comparison, 19 December 2026. The question and earlier estimates were known. These tests describe sensitivity to particular choices. They were not registered in advance. [Recipe](../../docs/METHOD.md) · [Numbers](../../results/summary.json) · [All positions](../../results/paths.csv).

![Comparison of the rotations and center paths obtained by changing the fit and the selected cloud patches.](../../figures/diagnostics.png)

*The upper plot tracks the turn applied to each picture. The lower plot compares the apparent drop from frame 500 onward when we change the cloud patches used for alignment. All five curves there use bank plus pitch.*

## Sampling the video

The WMV video stream begins about 0.066 s into the file. Converting to a timeline starting at zero can add copies of the first picture. We use one output frame per decoded picture, sampling every fifth frame from 0 through 1030 inclusive. The `padded` run prepends two copies of the first picture, then takes the first 1,031 entries and repeats the extraction. Its frame 5 is WMV frame 3. The sample has changed throughout the recording.

| Run | Observation selection | Matches | Signed bow in px | RMS in px |
|---|---|---:|---:|---:|
| images | All accepted pairs | 8,179 | +141.93 | 1.377 |
| padded | Two extra opening copies | 8,120 | +136.26 | 1.384 |
| short | Five frames apart | 2,879 | +144.56 | 1.270 |
| long | Ten or fifteen frames apart | 5,300 | +140.69 | 1.373 |
| upper | Starting y below 337 numerically, upper part of crop | 4,788 | +131.98 | 1.398 |
| lower | Starting y ≥ 337 | 3,391 | +142.93 | 1.213 |

All six give the same direction of bend. The variation shows why matching the name of the video alone is insufficient. The residuals refer to different subsets, so a lower entry doesn't by itself select a better method. The observations overlap in space and time.

## Changing the assumed pitch

Hold the accepted matches fixed. Let the baseline pitch in [the correction formula](../../docs/METHOD.md) vary by half a degree either side of 3.6°. Refit the positions in each case.

| Baseline | End below start | Conditional angle | Signed bow |
|---|---:|---:|---:|
| Bank alone | 280.23 px | 0.229° | −89.32 px |
| 3.1° | 419.31 px | 0.343° | −112.16 px |
| 3.6° | 441.70 px | 0.361° | −115.83 px |
| 4.1° | 464.08 px | 0.380° | −119.50 px |

The corrected path doesn't keep descending uniformly. In the 3.6° run, sort `y_px` for `pitch3.6` in the path table. The largest downward displacement is 447.57 pixels at frame 775. It finishes 5.87 pixels above that point. This describes the registered path. The small late difference may be sensitive to tracking and orientation errors.

The [axis test](../../docs/Interpretation.md) rotates a finished path by a constant amount. It tests a different assumption from changing the baseline pitch.

## What remains open

The picture has a limited angular field, compressed imagery, a display polarity change, overlapping features and an imperfectly known relation between its graphics and the optics. The matcher favors visible patches that can be fitted approximately by a rigid motion. No atmospheric model, independently known camera roll or cloud distance enters the fit. There is no validated conversion of the residuals into a probability for a target path.

A useful next experiment would replace the entire patch selection and matching step, keep the same frame convention and publish every accepted pair. A useful physical test would predict patch locations on withheld frames with independent orientation constraints.
