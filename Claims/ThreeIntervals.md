**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/ThreeIntervals.md.html)**

# One track across three intervals

[Graph](data/ThreeIntervals.png) · [Printable graph](data/ThreeIntervals.pdf) · [Predictions and errors](data/three-endpoints.csv) · [Parameters](data/three-fits.csv) · [What the bars measure](HorizonBars.md)

**A straight level jet comes within 2.59 pixels of each measured displacement.** Allowing a shallow rise and return reduces that worst miss to **1.85 pixels or less**. A refitted near path gets closer to the three endpoints, while the nearly level jet tracks the intervening frames more closely. All examples use fixed camera calibration. The tests cover 5.706 seconds around the main rotation. [The full clip](Straight.md) is a separate test.

![Measured and predicted leftward and upward motion with leftward residuals, before, during and after the main image rotation](data/ThreeIntervals.png)

## What fits

Each entry is a pair of **leftward, upward** displacements of the dark center against cloud texture in native WMV pixels. All three windows have 57 frame intervals. The first decoded frame is 1. The same trajectory continues through all three windows. Each window starts with a fresh patch from the same modeled cloud layer.

| Frames | Video | Level jet | Jet with 5.6 ft rise and return | Refitted near | Published rays |
|---|---:|---:|---:|---:|---:|
| 811–868 | 122.96, 5.88 | 123.82, 3.44 | 124.71, 5.31 | 123.03, 7.45 | 116.26, 6.25 |
| 868–925 | 101.95, 2.55 | 99.53, 3.46 | 100.18, 3.05 | 101.97, 3.18 | 114.33, 6.23 |
| 925–982 | 78.32, 1.26 | 79.66, 3.47 | 80.11, 0.79 | 78.26, −0.32 | 89.87, 6.19 |

The main fits minimize the largest Euclidean error among the three pairs, with one pixel weighted equally in either direction. These are numerical solutions found within the stated families. An exact match was not found. No measurement error threshold is assumed. The next table scores precisely those paths both at the endpoints and at all 171 non-origin positions.

| Model | Fitted variables | Left [RMS](README.md#terms-in-the-tests) at ends | Up RMS at ends | Worst 2D end | 2D RMS over frames | Worst frame |
|---|---:|---:|---:|---:|---:|---:|
| [Earlier 30 NM example](Rise.md) | Frozen | 5.22 | 2.08 | 6.66 | 4.91 | 10.03 |
| Level jet | 3 | 1.67 | 1.97 | 2.59 | 2.73 | 5.43 |
| Jet with small rise and return | 4 | 1.77 | 0.51 | 1.84 | 2.46 | 5.47 |
| [Published viewing directions](FrameTiming.md) | Frozen | 10.51 | 3.56 | 12.91 | 8.18 | 15.14 |
| Near, constant horizontal acceleration and climb rate | 3 | 5.82 | 1.41 | 5.98 | 3.61 | 6.66 |
| Near, also varying climb rate | 4 | 5.85 | 0.54 | 5.87 | 3.41 | 6.77 |
| Near, varying horizontal acceleration and constant climb rate | 4 | 0.06 | 1.34 | 1.58 | 3.25 | 7.31 |

## How small is 5.6 feet?

The level solution has a frame 868 slant range of 25.45 [NM](README.md#terms-in-the-tests), airspeed 375.3 kt and heading −63.63° relative to the initial F/A-18 heading. It gives nearly the same rise three times. The video’s rise decreases.

The small-rise solution has a frame 868 slant range of 25.29 NM, horizontal airspeed 365.2 kt, heading −63.85° and altitude about 20,196 ft at both ends. It follows one horizontal great-circle path. Its vertical profile above the starting altitude is **4 H u (1 − u)** for H = 5.601 ft and u = (frame − 811) / 171. The endpoints are equal by assumption. The midpoint peak at 896.5 is built into this test. It is not evidence of timing coincidence with rotation. The modeled vertical rate changes smoothly from +236 to −236 ft/min.

At this range, 1 px subtends about 2.19 ft at the target. The entire peak is about 2.55 px. The jet gains 4.98 ft, then has zero net gain in the middle interval, then loses 4.98 ft. Holding range, speed and heading fixed at frame 868 and removing only the vertical term changes the predicted upward travel by approximately −2.29, 0.00 and +2.27 px respectively. The small rise contributes **none** of the net upward displacement during frames 868–925.

For a jet initially level, a quadratic climb from frame 925 fits best at zero extra climb. The [same least-squares test](data/three-onsets.csv) for eight starting frames from 811 to 940 also selects effectively zero upward gain. Allowing either sign after 925 gives a roughly 6 ft **descent** in the worst-error fit and a 2.26 px worst miss. This tests specific gentle profiles. It cannot rule out every maneuver.

## What the near comparison means

The published reconstruction starts at 8 NM, reaching 7.482 NM by frame 868. It gains about 114 ft over these three windows in the original flat reconstruction. Its prescribed azimuth and elevation directions are also used for a farther solution in the paper. Here those directions are applied as local angles to the same spherical projection and moving clouds used for the jet. This repeats the [earlier hybrid check](Rise.md). It can count cloud movement twice because the reconstructed angles already use cloud scans. The large errors belong to that choice of rays and cloud model. **They cannot by themselves select range.**

The near controls therefore permit new motion on the specified −20° ground line with the original position at 868. They fit initial signed speed along the line, acceleration and constant vertical rate. A fourth parameter either changes vertical rate or permits horizontal acceleration to vary linearly with time. The latter gives the best endpoints. Its signed speed changes from −38 to −129 kt, with acceleration from −11.34 to −4.98 m/s² and about 102 ft of climb. Its ground motion has the same sign throughout these windows. The fit does not impose a reversal here or recover the entire claimed encounter. Its after-rotation prediction is slightly downward even though the direct measurement is upward.

The two four-parameter alternatives use different constraints. Both fit six endpoint coordinates with four adjustable quantities. Equal parameter counts do not imply equal prior plausibility. Refitting to all 171 positions instead of endpoints gives 1.90 px 2D RMS for the jet with a 3.31 ft rise and return, 2.02 px for a level jet and 2.16 px for the near control with varying acceleration. Those tracks have different endpoint errors. All positions share templates, video and observer motion. They are correlated.

## Sensitivity checks

- **The trajectory stays continuous.** [Adding the three displacements](data/three-cumulative.csv) gives 303.23 left and 9.68 up observed. The strictly level jet gives 303.01 and 10.36. Its small total miss masks the visible interval errors. The nearly level jet gives 305.00 and 9.14.
- **The tracker matters.** The direct first rise changes from 2.58 at frame 863 to 5.88 at 868. The panorama gives only 2.26 across that whole first window. The template approaches display lettering. Fitting each of six overlapping direct crops by least squares gives [5.00–6.02 ft](data/three-patches.csv) for the peak. The panorama proxy gives 2.88 ft. Moving all three boundaries five frames earlier or later gives 2.49 or 8.04 ft for the primary patch with the same fixed peak time. A precise altitude claim would be unjustified.
- **Other crops.** Keeping the primary endpoint fits frozen, the near control with varying acceleration has smaller endpoint RMS on all six projected crops. The nearly level jet has smaller [all-frame RMS](data/three-film.csv) on all six. The [other leveling rules, crops and timing shifts](data/three-robust.csv) are sensitivity checks only. The aggregate panorama has no single cloud ray, so its comparison uses the primary patch center as a proxy.
- **The result is conditional on cloud distance.** With [assumed cloud heights](data/three-layers.csv) from 12,000 to 17,000 ft, the level-jet least-squares range changes from 30.38 to 21.99 NM while its 2D endpoint RMS stays near 2.6 px. For exactly 30 NM, level flight gives a 6.44 px worst miss with 15,000 ft clouds and 2.62 px with 12,000 ft clouds. At 12,000 ft, an 8.27 ft rise and return at 30 NM gives 1.91 px. The cloud heights are assumptions, independent of camera settings.
- **Forecasts are weaker.** Fit the three-parameter alternatives on two windows and [omit one](data/three-omitted.csv). The level jet misses the withheld windows by 8.81, 3.70 and 7.10 px. The constant-acceleration near control misses by 22.74, 11.74 and 24.57 px. The near anchor and observer path use existing inputs. This is an internal sensitivity test.
- **The observing jet was held level.** The [bar and circle measurements](HorizonBars.md) suggest testing small vertical changes in the observing aircraft. They do not supply a calibrated vertical speed. The 5.6 ft parameter is one way to absorb a few pixels of discrepancy.

## Method and files

The calculation uses the same image center (317.5, 241.5), 0.35° across 428 px, projected aircraft up, fixed orientation, WMV clock and observer motion as the previous test. The observer follows the tabulated F/A-18 displacements at 25,000 ft on a 6,371 km sphere. The far ray at 868 has azimuth −56.60° and elevation −2°. Substituting the published ray at −1.9583° as a fixed control changes level-jet least-squares endpoint RMS from 2.573 to 2.572 px. Wind is 120 kt from −35° for the jet and 17 kt from −65° for the 15,000 ft cloud layer. The fitted far search spans 20–40 NM, 150–800 kt and all headings. No parameter adjusts the image scale, principal point, calibration, bank correction or frame timing.

Each 150 × 75 patch is matched directly to each subsequent leveled image in its interval using [normalized correlation](README.md#terms-in-the-tests) and subpixel interpolation. Subtract the [centroid](README.md#terms-in-the-tests)’s image shift to recover left/up movement against the cloud. Project a ray through the initial patch center to the cloud layer, transport it by the wind, then project it from the later observer position relative to the candidate target. Detailed inputs and results are in [measurements](data/three-frames.csv), [all predictions](data/three-timeline.csv) and [paths](data/three-paths.csv). The omitted-window parameter columns are range, airspeed and heading for the jet, or signed speed in knots, acceleration in m/s² and vertical rate in ft/s for the near control.

Run [the solver](scripts/three_fit.py) with `python3 scripts/three_fit.py` from the Claims folder and [the chart](scripts/three_plot.py) with `python3 scripts/three_plot.py`. The solver checks the 216 earlier model predictions, the direct measurements, the published rays, altitude preservation and cloud ordering. See [Reproduce](Reproduce.md) for the media replay.
