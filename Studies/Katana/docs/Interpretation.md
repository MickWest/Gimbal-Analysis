**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/docs/Interpretation.md.html)**

[Gimbal Katana](../README.md) / Interpretation

# Which way is down?

When a cloud rises in the picture, how far has the camera tilted down? Two things matter. Which way is up in the picture? And how did the direction to the cloud change as the aircraft flew?

The examples below test the argument based on the **0.361°** drop from bank plus pitch. A [second way to level each frame](Rotation.md) gives **0.035°** with the same matches. Both values describe motion relative to the clouds.

![At frame 600 the center has dropped 432 pixels with bank plus pitch and 50 pixels with projected aircraft up.](../../../Claims/data/TiltPanorama.png)

*Read both strips from right to left. The orange and turquoise lines trace the centers of the frames. The dashed lines mark their starting heights. [Check the timing](../../../Claims/Tilt.md).*

## Two operations anyone can compare

**Turn the finished panorama.** The clouds still line up. Each frame center stays the same distance from the line joining the two ends. But the strip is over 4,000 pixels long. Even a small tilt can move the far end up or down by tens of pixels.

Take the [bank plus pitch result](../results/summary.json), `pitch3.6`. The end is 4,158.561 pixels left and 441.702 pixels down from the start. Write those numbers as `x = −4158.561` and `y = 441.702`. After a clockwise rotation through angle δ, the new vertical displacement is

```text
y′ = x sin(δ) + y cos(δ)
apparent downward movement in degrees = y′ × 0.35 / 428
```

| Extra rotation | Largest signed bend | Apparent downward movement |
|---|---:|---:|
| −0.5° | −115.83 px | 0.391° |
| 0° | −115.83 px | 0.361° |
| +0.5° | −115.83 px | 0.332° |

The end stays below the start in all three cases. I chose half a degree to illustrate the effect. The instrument’s actual error is unknown. [Check the arithmetic](../scripts/check.py).

**How much turn would make the endpoints level?** Set `y′ = 0`. For the values above, `δ = atan(441.702 / 4158.561) = 6.063°` clockwise. Substitute the x and y for frame 435 into the same equation. That point remains 115.83 pixels below the now-horizontal line, equivalent to about 0.095° at the chosen scale. Equal endpoints and an entirely horizontal path are two different predictions. [Calculation](../scripts/geometry.py) · [output](../results/geometry.json).

**Change the rotation frame by frame.** We can instead use the bank line visible on the display, or add a pitch correction that changes as the camera looks in different directions. Refit the translations using exactly the same cloud pairs. Now even the bend changes. These are the three curves in the [left plot](../figures/katana.png). They are alternative ways to align one recording. Their differences need explaining, and they cannot be counted as independent measurements.

## Even a perfectly level image leaves a question

Suppose the picture has been leveled correctly. In a small field of view, let `q` be a cloud feature's angle above the picture center, `β` its elevation as seen from the moving aircraft, and `e` the elevation of the camera's line of sight. Use upward-positive angles here.

```text
q ≈ β − e
change in camera elevation ≈ change in cloud bearing − change in image angle
```

If the cloud's bearing stays fixed, a rise of the cloud in the picture means a matching downward movement of the camera. This is the case for the proposed interpretation in its simplest form.

**Check with a calculator in degree mode.** Suppose a feature is 1 km below the observer. Ignore curvature over this example. At horizontal distance `d` km its elevation is `atan(−1/d)`. At 25 km this is −2.29061°. Move 100 m toward the feature, holding both heights fixed, and at 24.9 km it is −2.29980°. Its bearing changed by −0.00919° even with no camera rotation. Moving away reverses the sign.

If the feature rose by 0.010° in the image during that interval, the camera elevation change would be −0.010° for a fixed bearing or about −0.01919° in the approaching example. The **same image shift** admits both answers under different geometric assumptions. These illustrative distances are not measurements of the Gimbal clouds. They give no estimate of the size or sign of the correction over the recording.

Our [matches](../results/matches.csv) span 5, 10 or 15 frames at a time. A panorama passes from one set of clouds to the next. Applying the example to the whole clip would require the changing direction and depth of the matched features along the observer’s path. K2 assumes a uniform local angular scale. This study does not bound the combined error from perspective, parallax, optical distortion, cloud evolution and orientation.

## Which sign applies here?

The [display readings](../results/display.csv) run from 54° left to 7° right. In a simple model take these as horizontal angles A from the nose, with the clouds close to that direction. Suppose the aircraft flies level along its nose at speed V relative to stationary cloud features below it. Treat the local surface as flat. Let h be the positive height difference and d the horizontal separation.

```text
cloud elevation β = −atan(h/d)
rate of change of d = −V cos(A)
rate of change of β = −h V cos(A) / (d² + h²)     [radians per unit time]
```

The [smallest cosine](../results/geometry.json) is about 0.588. The feature’s elevation decreases. If the camera stayed level, the cloud would move **down** in the leveled image. Instead the [early cloud shifts](Sensitivity.md#a-different-way-to-add-the-shifts) are upward under the bank-only and bank-plus-pitch corrections. **With these assumptions and correct leveling, approaching clouds mean the camera has to pan down farther than the fixed-bearing estimate.** The sign calculation supplies no numerical bound on the extra amount and cannot validate either orientation rule.

If the actual motion relative to a cloud takes the aircraft away from it, or the height difference decreases sufficiently, the sign can change. The display gives a look direction. It does not supply a three-dimensional velocity relative to each patch. Orientation errors can also mix horizontal and vertical image motion. [The two alignment methods disagree about rotation](Sensitivity.md#rotation-and-residuals).

**Can the same clouds also account for the sideways motion?** In the [endpoint review](../../../verification/STATUS.md#can-the-clouds-explain-both-directions-of-motion), one trial geometry added 0.174° of camera depression and changed the cloud bearing by nearly 3° horizontally. A separate model with all clouds at one altitude matched the first and last azimuths but missed intermediate readings. Both tests depend on assumed cloud distances and aircraft motion.

## Constant altitude and constant elevation

Even at constant relative altitude, a target below an approaching observer can move down in elevation. How much closure would the measured angle imply **if** it were entirely the change in target depression?

Assume a flat local plane, a centered target, fixed relative height, stationary cloud bearings, exact leveling and a 2° initial depression for illustration. Write D for horizontal target distance. The height difference is `D × tan(depression)`. Holding it constant gives

```text
D_end / D_start = tan(2°) / tan(2° + 0.361205°)
fraction closed = 1 − D_end / D_start ≈ 0.1531
elapsed time = 1030 × 1001 / 30000 ≈ 34.37 s
```

| Assumed initial horizontal distance | Required mean radial closure |
|---|---:|
| 10 nautical miles | 160 knots |
| 30 nautical miles | 481 knots |
| 50 km | 223 m/s |

These are [illustrations](../results/geometry.json), using `distance × fraction / time`. The extra digits let you check the arithmetic. The rate at which the distance closes depends on **both** aircraft. The table gives no estimate of the target’s airspeed. These examples do not use the possible additional depression from the previous section and do not establish that a flight path fits the observed azimuth, time history, cloud motion or tracking offset. For instance, the [center and dark patch](Sensitivity.md#center-or-target) can move differently.

## What would rule out a distant jet?

The [presentation](../PROVENANCE.md#s3--the-statements-tested) argues that a distant jet would give a horizontal track. A test needs a prediction for the same points in the same coordinates, including the middle of the path. Constant altitude alone does not predict a horizontal track.

1. **What we measured.** [The fit](../scripts/analyze.py) takes cloud matches, display readings and a choice of rotation. Search for `solve` and `conditional_down_deg`. No target range, altitude, speed or predicted jet path enters the calculation. [The rotation comparison](#two-operations-anyone-can-compare) shows how the vertical measurement changes. The cloud example above concerns its physical interpretation.
2. **What a zero prediction would mean.** If a specified path predicts zero apparent drop *in these coordinates*, the difference from the bank-plus-pitch fit with 3.6° baseline pitch is 0.361°. If the combined error bound were smaller than that difference, the model would fail this test. The 1.483 px fit residual measures disagreement between aligned patches. It gives no bound on a common leveling error. The 0.01° software comparison tolerance is also not such a bound.
3. **What is missing.** A [follow-up with specific distant flights](../../../Claims/Tilt.md) now repeats the stitch on predicted cloud positions. A fitted 24.71 NM flight gives 0.366° apparent drop. The error bound and an independently calibrated comparison with a nearby path remain open. See the [verification record](../verification/STATUS.md).

## A test that could change the conclusion

1. **Define the distant path under test.** Give the initial range, allowed heading changes, altitude, airspeed and wind. Do the same for a proposed near path. State which measurements constrain those choices independently of the panorama.
2. **Specify the camera and cloud model.** Include the observer's motion, orientation of the recorded image, angular scale and possible depths of the matched features. Calibrate on known motion or show how the data constrain these parameters. Check that the procedure can distinguish examples with known answers.
3. **Freeze the choices.** Use part of the observations to fit allowed parameters. Reserve other times or image regions for testing. Exclude overlapping pairs that leak test observations back into the fit. Set comparison limits before seeing the new results.
4. **Predict the observables.** Predict where the same patches will be, with uncertainties, and compare with their observed locations. Include display rounding and other independent constraints. A new free rotation chosen on every test frame would absorb part of the very effect at issue.
5. **Publish the failure as well as the success.** If all allowed versions of a specified path fail a test with adequate sensitivity, that weighs against that path. If both families pass, the test leaves range open. If neither passes, revisit their common assumptions.

A model that has already used the cloud motion to set its camera rotations can demonstrate consistency. The stronger check is predicting a measurement it did not use. [Submit a proposed test](../CONTRIBUTING.md).
