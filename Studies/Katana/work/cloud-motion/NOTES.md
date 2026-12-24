**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/work/cloud-motion/NOTES.md.html)**

[Katana](../../README.md) / [Results](../../docs/CloudStreaks.md) / [Run the tests](../../docs/VERIFY.md#cloud-streaks-and-motion)

# Measuring motion in the cloud region

A feature has a velocity in the image. A streak has an axis. The assumed horizon has another axis. Even a perfectly level camera can record clouds moving obliquely. The comparisons below quantify how well the axes line up with the motion. We never use an assumed horizontal direction to choose matches.

[![Cloud motion arrows in frame 50 and lines marking the streak direction and proposed horizons.](../../figures/cloud-tracking.png)](../../../../Media/README.md#tracking-the-clouds)

*Follow the turquoise arrows as the cloud features move. Compare their directions with the slopes estimated from individual frames.* [Watch on YouTube](https://www.youtube.com/watch?v=FvfvN18iMfc)

## Single pictures and the third panorama

[streaks.py](../../scripts/streaks.py) checks all 207 sampled orientations from [the gradient estimator](../rotation/NOTES.md#measure-streaks-in-one-frame-at-a-time). It applies the negative of each observed slope and fits translations to the original 8,179 matches. This differs from free registration, where rotations and translations are both fitted to the matches. All treatments keep the original center, scale, solver and weights. The streak test assumes the bands themselves are level and therefore has no independent horizontal reference.

In [streaks.csv](../../results/streaks.csv), raw-image slopes are clockwise from right in degrees. The signs of the two aircraft angles are opposite to the leveling rotations in [orientation.csv](../../results/orientation.csv). The `sin_cos` check uses the negative of `B cos A + P sin A` as the raw slope with the same assumed pitch and signed angles as projected up. Each `*_drop` is the center’s vertical change from the start in degrees, positive down. `gap_fraction` divides the additive minus projected drop so far by the final difference. Fine and coarse use Gaussian σ of 1.5 and 4 pixels instead of 2.5. Even and odd interpolate the missing rows of one parity. The smoothed variant uses a Gaussian with σ of six sampled intervals, about one second, applied to the baseline angles.

For the brightness check, mask symbols by the same threshold and allow another 12 pixels of clearance from symbols and edges. Smooth at σ = 1.5 px. At each surviving center compare two bilinearly sampled intensities at equal distances on either side along the proposed direction. Report the mean absolute difference at full spacings of 8, 16 and 24 pixels. Both directions use identical centers. This check and the gradient estimator use much of the same image information.

[streaks.json](../../results/streaks.json) also gives late changes in pixels for the frame center and the centroid of the largest dark patch using the [earlier definition](../../scripts/geometry.py). For each threshold, rotate the centroid offset from the adopted center by the frame’s leveling angle, add the fitted translation and subtract the first registered y from the last. The selected intervals illustrate a late rise and a short tracking offset. They were chosen after inspecting the recording.

## Measuring each frame

[local_motion.py](../../scripts/local_motion.py) decodes the [source WMV](../../PROVENANCE.md#s1--the-recording) and uses all 1,031 frames, numbered from zero. For each central frame i, take endpoints max(0,i−5) and min(1030,i+5). Ten intervals at 30000/1001 frames per second span 0.334 s. The first and last five windows are shorter and asymmetric. Each row measures an average over a short time around the named frame. There is no interpolation between estimates.

1. Crop x = 110–467, y = 268–399 inclusive. Use the [same contrast preparation](../../scripts/track_check.py) as the earlier optical-flow check. Normalize display polarity and subtract Gaussian blurs of σ = 1.5 and 10 px, multiply by five, add 128 and clip to 8-bit.
2. Find up to 160 Shi–Tomasi corners in the central image. Use a 23 px border, quality 0.01, minimum spacing 10 px and a 9 px block. This denser spacing helps at the polarity transition near frame 371. The patch centers are in the streak region, but their support can extend outside it.
3. Initialize each endpoint independently by whole-crop cross-correlation. Use pyramidal Lucas–Kanade with 41 × 41 windows and one coarser level. Track each endpoint back to the central image. Require success both ways, endpoint inside the margin, return error ≤ 1 px, forward error ≤ 22 intensity levels and displacement within 10 px of the correlation seed. Keep the intersection for both endpoints. If an endpoint is the frame itself, use its original coordinates.
4. For each endpoint find the componentwise median displacement of the candidates. Keep a track if both displacements are within 4 px of their respective medians. That screen follows the earlier tracker. It can remove genuine shear as well as mismatches. I examined the unscreened fit first and retained both results after finding near-stationary clusters late in the recording. There is no minimum speed cut.
5. Require at least eight retained tracks. All 1,031 main windows pass, with 14 to 122 retained tracks per frame and a median of 53. [The point table](../../results/local_tracks.csv) contains all 62,765 candidates and a `kept` flag for the 55,547 retained. The six positions are central, earlier and later x and y in native pixels. The two velocity components are endpoint displacement divided by the number of frame intervals. `deviation_px` is the larger of the two distances to the medians. For the illustrations, arrows connect the two endpoints over the central image, so a point can lie slightly off its arrow.

## A translation and a turn

Let p be the coordinates of a feature on the central frame and a, b its earlier and later positions. Fit each endpoint q separately by least squares. Subtract the respective means to give centered vectors u and v, then use

```text
θq = atan2(Σ(ux vy − uy vx), Σ(ux vx + uy vy))
Rq = [[cos θq, −sin θq], [sin θq, cos θq]]
D(c) = mean(b − a) + (Rb − Ra) (c − mean(p))
```

D(c) is the predicted displacement from first to last at a specified location c on the central frame. The fitted turn is θb − θa. Positive is clockwise because y increases downwards. A separate [singular value decomposition](../../scripts/spatial_check.py) verifies the angles from the rounded coordinates.

In [local_motion.csv](../../results/local_motion.csv) use `cloud_vx`, `cloud_vy` and `cloud_deg` for the components in pixels per frame and the angle atan2(Dy,Dx) in degrees. `cloud_px` is the displacement magnitude over the entire interval. `turn_deg` covers that same interval. The per-frame rate divides by its actual span.

| Field prefix | Evaluation point and model |
|---|---|
| raw | Mean observed displacement of retained points, equivalent to translation alone |
| cloud | Rigid fit at (285, 335.5), the middle of the streak window, inside the convex hull of retained points in every frame |
| center | Rigid fit extrapolated to the registration center at (317.5, 241.5), above the cloud patch |
| cloud_affine, center_affine | A general linear gradient of displacement plus translation at those positions, allowing shear and scale |
| uncut | Rigid fit before the 4 px screen |
| short, long | Repeat with endpoints three or seven frames away |
| additive, projected, streak, sin_cos | Comparison axes brought in after the motion fit |

The [summary](../../results/local_motion.json) gives equal weight to each window. Compare a direction and an axis modulo 180°, wrapping their difference into [−90°, 90°). The signed direction in the CSV preserves reversals. Cross-axis RMS uses the displacement normal to the proposed axis, so a short displacement with a poorly defined angle has less effect. The all-frame cross-axis RMS values are 5.89, 1.06 and 2.12 px for additive, projected and streak. From frame 900 on they are 2.01, 2.03 and 2.11 px.

## What changes with the fit?

Allowing shear and scale changes the median absolute direction by 0.11° at the cloud location and 0.71° at the picture center. The corresponding RMS changes are 0.57° and 9.31°. Extrapolation and slow motion make some individual estimates unreliable. The mean motion without rotation differs from the rigid cloud estimate by 0.23° in median absolute angle. The middle 90% of fitted turns span −1.18° to +1.05° per window. The apparent turns of horizontal and vertical axes under a general affine fit differ by a median 0.75°. A rigid camera roll alone would give equal turns.

To test prediction, split **after** screening. Fit one subset and predict the endpoint displacement of the other, then swap. Pool squared Euclidean errors within each window, average equally over windows and take the square root. Spatial splits require at least eight points on each side.

| Split | Windows | Translation | Translation and turn | Full affine |
|---|---:|---:|---:|---:|
| Alternate surviving detector ranks | 1,031 | 2.05 px | 1.87 px | 1.77 px |
| Above and below y = 335.5 | 1,025 | 2.18 px | 2.02 px | 2.35 px |
| Left and right of x = 285 | 970 | 2.71 px | 2.73 px | 3.84 px |
| x < 263 versus x > 307 | 844 | 2.97 px | 3.34 px | 5.33 px |

[Spatial checks](../../results/spatial_check.json). The central positions, correlation seed and median screening use shared data. Nearby patches overlap. Only 94 main windows can be taken without reusing any frame, and successive windows can still show the same clouds. These are descriptive tests of prediction within the recording.

Shortening or lengthening the interval changes the median absolute axis direction by 0.62° or 0.34°. The six-frame version has too few consistent points at 641, shown as a blank in `short_deg`. It also gives an isolated leftward result at 632. The sustained leftward interval is 998–1004 for six frames, 998–1005 for ten and 996–1007 for fourteen. Timing and angles close to a reversal deserve particular caution.

## A different calculation from the earlier trackers

[motion_check.py](../../scripts/motion_check.py) reuses template matches and the earlier 41-pixel optical-flow tracks. It fits endpoint displacement against the **midpoint** of each pair with one common translation and a term k times the midpoint offset rotated through 90°. For a rigid turn θ, k = 2 tan(θ/2). This also permits a comparison with an affine fit. At lag 10 the midpoint coincides with a measured orientation every five frames. Lags 5 and 15 interpolate comparison axes between samples.

Across 205 ten-frame pairs the median absolute direction differences at the cloud center are 4.85°, 0.86°, 1.56° for template matches and 5.10°, 0.91°, 1.57° for optical flow, in additive, projected and streak order. [Pairs](../../results/motion_check.csv) · [All windows and lags](../../results/motion_check.json). Agreement checks dependence on implementation. All these tests reuse the same footage.

[Pitch and azimuth conventions](Pitch.md) · [Motion blur and sloping clouds](Texture.md) · [Return to the comparison](../../docs/CloudStreaks.md)
