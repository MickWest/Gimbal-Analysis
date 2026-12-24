**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/ThreeWay.md.html)**

# Does the rise coincide with a turn and a change in the patch angle?

[Final 5.44 seconds](data/ThreeWay.png) · [Exactly five seconds, separate scales](data/ThreeWayFive.png) · [Earlier reversal](data/ThreeWayContext.png) · [Every frame](data/threeway.csv) · [Interval changes](data/threeway-changes.csv) · [Correlations](data/threeway-correlation.csv)

**There is a close match in total angle change during the long rotation. The timing is looser.** From 28.93 to 30.83 seconds the patch rises 2.65 native pixels against the clouds. Its long axis turns 44.2° in the leveled view. Projecting the nearby model’s air-relative velocity into that same view gives a 45.9° turn. Its projected ground velocity turns just 3.1°. The model reverses over the ground around 25.69 seconds.

![Three changes since the start of the main rotation](data/ThreeWay.png)

All three curves start at zero by subtraction. The right scale shows pixels. The left scale shows degrees. **The line heights and intersections depend on these scales.** Compare times and angular changes. No camera corrections, angle multipliers or delays were fitted to bring the curves together. Both image measurements use the existing [projected leveling](README.md#terms-in-the-tests).

## How close is the match?

| Part of the clip | Patch rise | Axis turn | Air direction turn | Ground direction turn |
|---|---:|---:|---:|---:|
| Two seconds around ground reversal, 740–800 | +1.58 px | +1.9° | +9.4° | +87.3° |
| Preceding 1.90 s, 810–867 | +2.14 px | +23.9° | +69.5° | +14.8° |
| **Long rotation, 867–924** | **+2.65 px** | **+44.2°** | **+45.9°** | **+3.1°** |
| Following 1.90 s, 924–981 | −0.22 px | +17.2° | +17.8° | +2.2° |
| Fourth rotation, 979–985 | −1.53 px | +18.9° | +1.0° | +0.2° |

Frame indices start at zero. The last two rows overlap briefly. All angles in the table are changes projected into the leveled image. The model's horizontal heading through the air changes 31.1° during the long rotation. Projection gives a larger change because of the viewing geometry and the vertical component of velocity.

- **During the long turn** the two angle changes end within 1.7° of each other. By frame 890 the air vector has already turned 36.9°, the patch 24.7° and the patch has risen 1.18 px. The projected air vector then briefly turns back in the ten-frame estimates while the patch continues. Averaging velocity over 30 frames gives 46.4° overall and 36.7° by frame 890. The temporary kink is sensitive to sampling.
- **The angles themselves differ.** The leveled patch axis runs from 22.1° to 66.3°. The air vector runs from 97.8° to 143.7°. Their separation is 75.7° at the start, 87.8° at frame 890 and 77.4° at the end. An approximately transverse axis during this interval is interesting. The gap is only about 21° at the ground reversal. No physical rule in this comparison ties the axis of an object or glare to its velocity.
- **During the fourth rotation** the image dips and recovers. The small angular change of the projected air vector misses the abrupt turn. A change in the shape of the patch can move its [centroid](README.md#terms-in-the-tests). This dip alone does not establish a descent.

![The final five seconds of the WMV with no angle offsets](data/ThreeWayFive.png)

## Do the changes track one another?

Pearson correlations use just the model's ten-frame midpoints. Columns compare pairs of the three plotted quantities. The difference rows compare their changes over each successive third of a second. These are descriptive checks on the chosen windows. The short series, common trends, shared imagery and overlapping measurement errors preclude treating them as independent confirmations.

| Window and quantity | Samples | Rise vs. axis | Rise vs. projected air direction | Axis vs. projected air direction |
|---|---:|---:|---:|---:|
| Long rotation, values | 5 | +0.95 | +0.88 | +0.82 |
| Long rotation, changes | 4 | +0.03 | +0.29 | +0.32 |
| Final five seconds, values | 15 | +0.45 | +0.59 | +0.92 |
| Final five seconds, changes | 14 | −0.68 | +0.13 | +0.14 |

The main rotation alone gives too few differences for a reliable rate test. The fourth turn has a particularly large effect. Stopping the five-second comparison at frame 975, just before that turn, changes the rise versus axis difference correlation from −0.68 to +0.47. The graph and the [other windows](data/threeway-correlation.csv) show why one coefficient can be misleading.

## Which event does the rise time?

![Earlier ground reversal and gradual rise](data/ThreeWayContext.png)

In the 8 [NM](README.md#terms-in-the-tests) example the object moves along a prescribed horizontal line and climbs through a reversal. The sign of its ground velocity along that line changes about 3.24 seconds before the long rotation begins. Wind shifts the air-relative crossing to about 31.36 seconds, 0.53 seconds after the main rotation interval ends. The object still has about 31 kt across that line in the air frame. Neither crossing is a timestamped radar measurement.

The patch has already risen 6.05 px from the five-frame median low at 21.79 seconds by the start of the long rotation. The model's own altitude starts increasing around 9.34 seconds. Its gain of 38.6 ft during the rotation includes 36.5 ft that would remain if viewing elevation were held fixed while closing. [Red-line comparison](RedLine.md) separates those quantities and shows why the horizon arms rise about twice as far as the patch. The three-way timing supports a local overlap. It cannot identify the source, prove a climb or distinguish body rotation from glare.

## Reproduction

Run `python3 scripts/threeway.py` from the Claims folder with the [media dependencies](Reproduce.md). The [script](scripts/threeway.py) writes three figures and three CSVs to `out/`. The archived numeric inputs suffice. To start from the WMV, see [the measurement procedure](Straight.md#reproduction) and [the image angle and path methods](Methods.md#track).

1. Take only the observed frame and up columns of [level-jet positions](data/straight-paths.csv). Use the dark patch centroid relative to registered clouds. The [red-line comparison](RedLine.md) used interpolated translations and gave 2.64 px. The [level-jet test](Straight.md) measures intervening translations too and gives 2.65 px. Apply a centered five-frame median with replicated ends. Subtract the minimum for the wide view.
2. Reverse the clockwise sign of the [image axis](data/axis.csv) and add the counterclockwise correction from the [projected leveling](data/orientation_paths.csv), linearly interpolated between five-frame anchors. Apply the same median. The original [turn definitions](scripts/check.py) give 10–90% crossings at 867 and 924 on the screen, a 51.8° change inside a 65.2° plateau-to-plateau turn. Use those same two frames for all three curves.
3. Use the [Figure 6 positions](data/figure6-tracks.csv) and [recorded model conventions](Methods.md#track). Difference consecutive finite positions and multiply by 10,800 to convert nautical miles per ten model frames to knots. Subtract the wind blowing from −35° at 120 kt. Check both horizontal speeds and along-line components against [the original table](data/model.csv).
4. Normalize the midpoint sightline from observer to source. Take image right along the sightline crossed with world up, normalize, then take image up along right crossed with the sightline. For each velocity compute the unwrapped angle atan2 of its up and right components. This asks how an axis parallel to travel would look. Apparent motion across the field would require a separate relative-velocity calculation.
5. Align model label 1 with WMV 0 provisionally. The paper describes 1,034 frames and the WMV has 1,031. Use 1001/30000 s per WMV interval. Interpolate directions between velocity midpoints for endpoints and plotting only. Blanks outside the midpoints prevent extrapolation. The exact five-second graph counts back from the final frame timestamp. Frame 880 is the nearest frame to its start. No radar synchronization is implied.
