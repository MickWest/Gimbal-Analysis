**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/timing/docs/TwoStopsMethods.md.html)**

[Question and response](TwoStops.md) / [Review](../../../../verification/TwoStops.md)

# Testing two stops on one path

**Exploratory.** We knew the rotation times and had tried a nearby example before setting up this search. We test existence and sensitivity. We have no independent distribution of plausible tracks from which to estimate odds.

![The 27 paths selected by the first turn cluster near the start of the long turn.](../../figures/pair-selection.png)

*Each dot in the upper panel marks a modeled air reversal after selecting paths by the first ground reversal. Moving both timing windows changes the count below.*

## Repeat offline

From `Studies/Reconstruction` with Python 3.11.13, install the [pinned packages](../../requirements.txt) once in an isolated environment. The following commands then use only files in this repository.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python timing/scripts/paired.py --check
.venv/bin/python timing/scripts/plot_pair.py --out out/figures
```

Expect 19 paired reversals, five with one sign change each, and four plots. [The check](../scripts/paired.py) recalculates the outputs, checks the default against [model.csv](../results/model.csv) within 0.00001 in the listed units, rejects an artificial pair taken from two different paths and verifies that the straightened observer misses both reversals. Counts and integer labels must agree exactly. Floating values may differ by one unit at the sixth decimal place. Use `--out out/paired` instead of `--check` to save a separate calculation. [The plotter](../scripts/plot_pair.py) reads the bundled tables.

| File | What to check |
|---|---|
| [inputs.csv](../results/paired/inputs.csv) | 104 aircraft records, including 20 cloud bearing anchors. Empty cells require interpolation. |
| [grid.csv](../results/paired/grid.csv) | All 5,781 starting conditions and exclusions. For valid paths, read every crossing in order, then the boundary labels, minimum speeds and their times, and centers of minimum means. |
| [examples.csv](../results/paired/examples.csv) | Signed components, horizontal magnitudes and climb in knots by interval midpoint. Filter `example` to `paired` for the 6 NM graph. |
| [control.csv](../results/paired/control.csv) | Known source speeds and signed apparent velocities for each observer or test case. |
| [summary.json](../results/paired/summary.json) | All counts, windows, examples, continuous fits, shifted windows, other pairs and controls. Times in frame labels, ranges in NM, directions in degrees. |

To check the input reduction too, save the [authors’ original data file](https://raw.githubusercontent.com/ypeings/Gimbal-UAP/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov) without changing its bytes. Add `--input path/to/Data_Banking-Az-nFov` to `--check`. This verifies SHA-256 `f1f7e3365dbdf8281d9d9566f392aff5adcae460431b8357a81f8394e3822a55` and rebuilds the input rows. The [original program replay](Model.md) is a separate check.

## Which events count?

Use the [measured angles](../../data/axis.csv) of the patch in the [Navy video](../../../Katana/source/GIMBAL.wmv). Label WMV picture zero as 1. Following the [four-turn calculation](../../../../Claims/scripts/check.py), use 21-picture reference medians starting at each of the two labels below. Find the first centered five-picture median to reach 10%, 50% and 90% of the angular change between the two levels. Search from the end of the first reference through the start of the second.

| Turn | Reference starts | 10% | 50% | 90% |
|---|---|---:|---:|---:|
| First | 690, 731 | 718 | 722 | 724 |
| Second | 785, 835 | 813 | 818 | 825 |
| Long | 835, 950 | 868 | 891 | 925 |
| Last | 950, 1001 | 980 | 983 | 986 |

The main test requires at least one positive-to-negative ground crossing in 718–724 and one air crossing in 868–925, endpoints included, **on the same path**. We retain every switch. The stricter test requires just one in each reference frame over the whole track. Neither test fits the shape, duration or cause of the image rotation.

For the alternative bump test, take the first uninterrupted run over one pixel above the median of WMV pictures 695–714, starting the search at 715. Both [center measurements](../../../../Claims/data/straight-centroids.csv) give pictures 716–718, peaking at 717 by 3.02 and 3.09 pixels. Add one to get labels 717–719. The [pixel cutoffs](../../../../Claims/scripts/straight_measure.py) differ. The one-pixel threshold is our descriptive choice. Changes in patch shape or camera pointing can move this center.

## Reconstruct the path

Use the [Peings and von Rennenkampff model](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L37-L161) with cloud correction. The model uses 30 frames/s and a flat local plane. The images have their own [clock uncertainty](../../docs/Verify.md#the-image-clock).

1. Convert indicated speeds 238 through 242 kt to 363, 364, 366, 367 and 369 kt. Turn at `1091 × tan(bank) / true speed` degrees/s. Use the previous turn rate to update heading, then the new heading and speed to advance the aircraft. Add steady wind drift. Wind direction is where the wind comes **from**, clockwise from the initial aircraft heading.
2. The correction cancels changes in aircraft heading and smoothed azimuth in the final horizontal bearing. Start at −53.6°, the negative mean of the first five azimuth readings. Subtract 0.35° times the change in the interpolated number of fields of view. The elevation at label `f` is `−2° + 0.05° × (f − 1) / 1040`. This prescribed trend matters for the inferred climb.
3. Place the first target point `X₀` at the chosen slant distance along the first ray. Require each later position to lie on a straight line in plan view through that point. For horizontal normal `n`, camera position `C` and the horizontal part `d` of a **three-dimensional unit ray**, the slant distance is `((X₀ − C) · n) / (d · n)`. The vertical component of the ray times that distance gives height relative to the aircraft.
4. Take the positive axis upwind. If the ground line makes angle `δ` with the upwind direction, the air component along the line is `v_ground + W cos δ`. The sideways airspeed is `W |sin δ|`. This follows by subtracting the wind vector from the ground velocity. With a steady nonzero wind, horizontal airspeed can reach zero on a fixed line only if the line is parallel to the wind. We therefore set `δ = 0` in the search. At 120 kt even a 5° misalignment leaves 10.5 kt sideways.
5. Use horizontal displacements over ten frames, starting with 11–21 as in the source. Put signed velocities at interval midpoints. For adjacent values `u` and `v` at `t` and `t + h` interpolate a sign change at `t + h × u / (u − v)`. In the 6 NM case +3.989 to −4.267 kt at 716 and 726 gives **720.83**. Through the air +8.359 to −1.516 kt at 866 and 876 gives **874.46**. The decimals describe the calculation. The observations do not resolve fractions of a frame.

The [source’s range search](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L214-L242) chooses a new distance in steps of 0.0001 NM. Repeating that search gives 720.82 and 874.40 in the 6 NM example. It strays up to 0.66 m from the line, so zero along the line need not mean zero sideways. The 8 NM default uses a 15° offset. Its minimum sampled horizontal airspeed is 30.87 kt. A perfectly straight line at that offset leaves at least 31.06 kt across it.

### Why does the original program print 731?

To check the 6 NM example with the authors’ own program, first follow the [verified setup](Model.md#reproduce-the-numbers) for the two original files. Review the code before running it. From `Studies/Reconstruction` run

```sh
.venv/bin/python timing/scripts/replay_pair.py --inputs out/inputs
```

[This optional check](../scripts/replay_pair.py) verifies both hashes, then sets `dist_init=6.`, `Wind_direction=-26` and `offset=0` in a temporary copy. It compares all 102 interval velocities against the `paired_search` rows of [examples.csv](../results/paired/examples.csv) to within 0.000001 kt. The [program prints the end of the first reversed ground interval](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L319-L326). Here that interval runs from 721 to 731. Its midpoint is 726. The previous interval centers on 716. Interpolating between +4.159 and −4.470 kt gives 720.82. The endpoint convention is separate from the 40-frame shift of averaged speeds.

## Can the zeros be exact?

Yes, in a continuously interpolated model. This is an additional calculation prompted by review. Smooth the bearing between the same anchors with a shape-preserving cubic (PCHIP). Linearly interpolate bank and true airspeed, integrate the observer’s heading and position with DOP853 in separate ten-frame spans ending at each bank reading, then differentiate the line intersection. In horizontal coordinates `X = C + ρ u` for horizontal distance `ρ` and unit bearing `u`. Since `n · X′ = 0`, the radial rate is `−n · (C′ + ρ u′) / (n · u)`. This gives instantaneous horizontal velocity and, using the elevation trend, climb.

We specified two times after examining the turns. We then solved two equations for two unknowns, starting range and wind direction, starting the solver at 6 NM and −26°. These are fitted examples. The calculation checks the sign on either side and samples the range every 0.1 frame.

| Times specified | Start NM | Wind from | Maximum NM | Range reduction | Climb at the two zeros, kt |
|---|---:|---:|---:|---:|---:|
| 721.5 and 871.5 | 6.445188 | −26.138360° | 6.835 | 15.87% | 9.31, 13.14 |
| 718.5 and 871.5 | 6.476287 | −25.781119° | 6.845 | 16.26% | 9.31, 13.14 |
| 722 and 891, both halfway points | 3.903565 | −18.673378° | 4.104 | 33.70% | 9.35, 12.82 |

All residuals are below 0.000001 kt using unrounded settings. The halfway fit falls outside the main search and closure band. This does not exclude other solutions. The `fit`, `fit_smooth` and `fit_middle` examples in the tables instead target zero average velocity over two one-frame intervals. A residual with absolute value below 0.0000001 kt counts as zero. We group zero with negative velocities, so a positive-to-negative switch uses the earlier boundary when an interval itself has zero velocity.

## How sensitive is the count?

The main grid uses 6–10 NM starts every 0.1 NM and winds from −70° through +70° every degree, at 120 kt. We selected these limits to explore nearby cases. [Graves’s account](../../../../Claims/Graves.md) connects proximity to the recording but supplies no exact first-frame range. We impose a maximum of 10 NM at **every sample**.

Reject in order any denominator within 10⁻⁹ of zero or changing sign (123), a nonpositive distance (481), a range over 10 NM allowing 10⁻⁹ NM for rounding (606), or a nonpositive starting velocity (93). This leaves 4,478 settings. The comparison from [Figure 5](https://arxiv.org/pdf/2306.08773v2#page=10) keeps 454 whose final ranges are 10–20% smaller than their starting ranges. The paper relates this to apparent size. Size can change for other reasons. This filter supplies no measured range.

| Change from the main test | Qualify | Match both | Match with just one switch each |
|---|---:|---:|---:|
| Main test | 454 | 19 | 5 |
| Require the upward patch movement instead of the first turn | 454 | 7 | 5 |
| Label the first picture 3 instead of 1 | 454 | 13 | 1 |
| Use 715–725 and 861–920 | 454 | 48 | 15 |
| Use the shared interval boundary instead of interpolation | 454 | 40 | 12 |
| Start at 6–8 NM | 190 | 19 | 5 |
| Drop the range reduction filter | 4,478 | 19 | 5 |
| Start at 1–10 NM | 640 | 28 | 12 |
| Start at 1–10 NM without the reduction filter | 8,807 | 98 | 82 |
| Halve both grid spacings | 1,831 | 73 | 20 |
| Recalculate every frame with linear bearings | 458 | 26 | 0 |
| Recalculate every frame with PCHIP bearings | 458 | 8 | 8 |
| Decrease the F/A-18 airspeed by 1% | 468 | 0 | 0 |
| Increase it by 1% | 455 | 40 | 7 |

- **Image choices.** The nine [pixel selections](../../../Rotation/docs/Method.md) give 19–32 matches. Shifting the same picture windows two labels later gives 10–23. The main windows become 720–726 and 870–927. Holding the *reference labels* fixed as in [the earlier comparison](../../../../Claims/Outcomes.md#reversal-and-rotation) gives 720–726 and 870–926, still 13 matches. We used the main pixel selection for that last check. Variant 7 never reaches 90% in the shifted first search interval. For [Figure 7](https://arxiv.org/pdf/2306.08773v2#page=14) we allowed half a model step either side of its first marker at 720 and used its full shaded band.
- **Sampling.** Eleven of the original 19 still match with one-frame linear bearings. None of those 19 match with one-frame PCHIP. Two settings on the finer grid match under all three calculations, 6.10 NM at −25.5° and 6.25 NM at −26°. The 6 NM example’s one-frame ground crossings are 723.46, 741.23 and 747.62. Its short return covers only 0.32 m. With PCHIP its sole ground crossing moves to 729.54 and misses. More samples do not add new measured bearings.
- **Wind and aircraft speed.** Winds of 100, 110, 120, 130 and 140 kt give 9, 20, 19, 9 and 0 pairs. In an aligned model changing wind speed translates the observer along the imposed line. The air motion stays the same. Scaling aircraft airspeed changes both the turn rate and distance traveled. The ±1% tests explore sensitivity without assuming a calibration error. The slower case still gives 12 matches among 637 settings starting at 1–10 NM.
- **Time controls.** Pair each earlier turn with each later one. Only turns one and three admit any matches on this grid. Independently translate both primary windows by the same number of frames from −100 through +100 in steps of ten. The best count is 48 at −20. These trials overlap. They illustrate selectivity without estimating a false-alarm rate.

## What if a minimum is enough?

The slowest sampled horizontal speeds on the 6 NM line are 0.824 kt at 746 and 1.516 kt at 876. No ten-frame interval has a midpoint in 718–724. The adjacent choices are 716 and 726. So a test requiring the slowest interval to be centered inside both turns must fail. Shifting the windows by two frames yields eight matches. At one-frame resolution there are 16 of 458 with linear bearings.

For the [Figure 7 averaging rule](Model.md), compare the centers of the lowest complete 100-frame means of horizontal speed magnitudes. **90 of 454** match both windows. None of those 90 are among the 19 crossing matches. A mean can be lowest well away from a sign change. For instance, keep the default 8 NM and −20° ground axis, change only the wind from −35° to −28°, and the means on an exact line move from 751 and 931 to 721 and 911. The corresponding minima are 11.87 and 21.78 kt. The sideways air component alone is 16.70 kt.

Can both minima shift by the full 40 frames? Yes. At 8 NM with wind from −25.9° and a ground line at −23°, the lowest centered means are 14.95 kt at 711 and 18.96 kt at 891, each 40 frames earlier than the default. This example (`shift_40`) closes by 16.15%. We selected it to reproduce that shift. Its first minimum precedes the first turn.

## What the control tests

We selected the `nominal` [synthetic source and observers](../../../../Claims/data/coryat-sources.csv) after looking for a case with the same timing. Use [the archived geometry](../../../../Claims/Coryat.md) at 30000/1001 frames/s. The source moves along a constant-altitude great-circle arc. Use horizontal components in the initial tangent plane. Compute a fresh unit ray from observer to source at every sample, including the first. Apply the same intersection rule to a 9 NM start on a −35° line with 120 kt wind from −35°. The apparent range peaks at 9.470 NM and ends at 8.065 NM, a 10.38% reduction. With the observer moving along the normalized chord instead, the minimum apparent speeds are 98.5 and 218.5 kt. A second trial chosen to check the earlier bump keeps the very same rays but assumes a 9.2 NM start. It closes by 10.56% and gives both timings. Its straightened control also misses both.

This is a test of timing specificity. The [nominal fit](../../../../Claims/data/straight-fit.json) misses horizontal and vertical cloud motion by 4.74 and 18.16 pixels RMS. During the long rotation it predicts 5.11 pixels down against 2.65 up measured. In the [better cloud fit](../../../../Claims/Straight.md) a 7.2 NM assumption gives crossings at 723.75 and 868.19 but closes by only 9.91%. At 7.3 NM closure reaches 10.03% but the air crossing at 867.62 falls just outside. Neither passes both strict cuts. The 0.38-frame difference at 7.3 NM is below the useful time resolution. [Two existing level flights](../../../../Claims/CloudStops.md) give the same timing to the nearest frame, including one that passes the strict cuts. The synthetic tests hold the image windows fixed. They do not generate the image rotation, recover a radar trajectory or rank the competing explanations.

[Return to the response](TwoStops.md) · [Reproduction and challenge](../../../../verification/TwoStops.md)
