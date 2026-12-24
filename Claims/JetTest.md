**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/JetTest.md.html)**

# Could a level jet produce the late rise?

[Frame comparison](data/JetTest.png) · [All 58 frames](data/jet-timeline.csv) · [Replay](RedLine.html) · [How the patch was tracked](RedLine.md) · [Findings](Findings.md)

**A selected level flight can reproduce the local rise.** At 30 [NM](README.md#terms-in-the-tests) we chose 350 kt after inspecting several speeds and solved for heading using the panorama’s sideways motion. The model predicts **+2.55 pixels** vertically. The [panorama measurement](data/jet-timeline.csv) is +2.64 pixels. The separate direct cloud match also rounds to +2.55 pixels.

![Measured cloud-relative track and endpoint positions for three modeled flight paths](data/JetTest.png)

The image is the leveled WMV frame at the end of the interval. The model rings use the measured horizontal displacement. Ring sizes are for visibility. The plot shows vertical displacement throughout the interval, including the small fluctuations that smooth motion misses. This is a follow-up on [C23](Reader.html#C23), [C29](Reader.html#C29), [V18](Reader.html#V18) and [C60](Reader.html#C60).

The predicted rise varies from +1.70 to +4.75 pixels when the assumed cloud height changes from 14,000 to 17,000 ft and we solve again for heading. In the 15,000 ft example the jet’s sightline falls by 0.69 pixel. The cloud reference falls farther, contributing 3.23 pixels of relative rise. No climb is required in this example.

**A sustained steep climb is a poor fit.** At the same speed and distance, a 10° flight path up would give +77 pixels and 20° would give +150. This tests a possible aircraft as the tracked source. It cannot identify a particular aircraft, determine the cause of the image rotation or infer the pitch of the airframe.

## What the video measures

For zero-based WMV 867–924, 1.9019 seconds, take the center of the dark region at gray ≤20, using [projected leveling](README.md#terms-in-the-tests) throughout. Measure from the patch, independently of the artificial horizon arms.

| Measurement | Left | Up |
|---|---:|---:|
| [Registered panorama](data/red-native.csv) | 99.39 px | 2.64 px |
| [Direct texture match to frame 867](data/jet-video.csv) | 101.95 px | 2.55 px |
| [Six overlapping crops](data/jet-crops.csv) | 100.57–102.56 px | 2.12–3.27 px |

The direct test decodes the WMV and uses only the rotation part of the pose table. In the leveled frame the selected cloud texture moved 100.82 pixels right and 2.90 pixels down. The dark [centroid](README.md#terms-in-the-tests) moved 1.14 left and 0.35 down. Subtracting the cloud motion gives the second row. Its 150 × 75 template has endpoint correlation 0.812. The six crops reuse pixels and share the leveling. Their spread is a sensitivity check. A change of 1° in the common vertical mixes about 1.7 pixels of this horizontal displacement into the rise. The [second leveling in the red-line comparison](RedLine.md#repeat-from-the-original) gives 2.80 pixels.

## How much is parallax?

Use a 25,000 ft observer on the [paper’s F/A-18 track](data/figure6-tracks.csv), a −2° target ray, a spherical Earth of radius 6,371 km and a 0.35° field across 428 pixels. Assume 120 kt wind from −35° relative to initial heading for the aircraft and a 15,000 ft cloud surface moving at 17 kt from −65°. These follow the [cloud study’s illustrative choices](../Studies/Reconstruction/cloud-test/Gimbal-Figure9.md). The displayed observer altitude reads 25,010 at both endpoints. Constant height is an approximation. Neither the exact viewing angle nor cloud height and wind are known to this precision.

Start a level jet 30 NM slant range away at frame 867. It is about 19,432 ft high in this spherical model. The sightline through the cloud template center lies about 0.08° below the patch. It intersects the layer about 59.5 NM away. Keep the jet at constant spherical altitude with constant air velocity and uniform wind. For each chosen airspeed, solve for the rear-view heading giving the observed 99.39 pixels of leftward motion. Only the vertical displacement is predicted in this test.

| True airspeed | Air heading | Jet sightline | Cloud contribution | Predicted rise |
|---:|---:|---:|---:|---:|
| 300 kt | −67.1° | −2.33 | +3.23 | +0.90 px |
| 340 kt | −65.9° | −1.01 | +3.23 | +2.22 px |
| 350 kt | −65.6° | −0.69 | +3.23 | +2.55 px |
| 375 kt | −65.0° | +0.13 | +3.23 | +3.37 px |
| 450 kt | −63.6° | +2.57 | +3.23 | +5.81 px |

[Level runs](data/jet-levels.csv) · [Predictions at six crop centers](data/jet-crop-test.csv) · [Sensitivity runs](data/jet-sensitivity.csv)

The 350 kt example was selected after inspecting the speed series. It illustrates the mechanism. Its 0.09-pixel residual is too small to distinguish from the measurement variation. The cloud contribution includes the small projection terms from using the local vertical. At 350 kt the jet closes by about 21 m and the observer closes on the cloud by about 266 m. A first-order check gives −0.69 pixel for the jet and −3.22 for the cloud. For a level feature at range r and depression angle d, multiply its signed range change by approximately sin(d)/r − 1/(Earth radius + observer height), then multiply by focal length in pixels.

Holding 350 kt and refitting only heading, a 14,000 ft layer gives +1.70 pixels, 16,000 gives +3.54, and 17,000 gives +4.75. At 15,000 ft a stationary layer gives +2.34 and one moving with the aircraft wind gives +3.53. The flat-Earth control gives +7.22 because it puts the same layer much closer and changes the angular rate. An illustrative effective-radius correction k = 0.11 gives +3.14. Changing observer height by ±10 ft over the interval changes the prediction by roughly 1.9 pixels. No unique percentage can be assigned from the video alone.

## Can earlier frames predict the turn?

Fit speed and heading by least squares using both components of cloud-relative motion in [five earlier 29-frame intervals](data/jet-prior.csv) from WMV 705 through 850. Each pair gets a fresh tracked cloud patch. Propagate the same jet to 867, then predict the motion through 924 without refitting either velocity component. The model still uses the assumed observer path, leveling, the patch location at the start of the test and the same environmental inputs. The footage had already been examined. This is a temporal cross-check.

| Range at frame 705 | Earlier fit | Predicted left | Predicted up |
|---|---:|---:|---:|
| 20 NM | 331 kt | 78.11 px | 1.25 px |
| 25 NM | 339 kt | 99.92 px | 1.99 px |
| 30 NM | 353 kt | 114.40 px | 2.58 px |
| 32 NM | 359 kt | 118.91 px | 2.78 px |
| 24.34 NM, range also fitted | 338 kt | 97.54 px | 1.90 px |

[Forecasts and residuals](data/jet-forecast.csv) · [Whole-clip heading controls](data/jet-global.csv)

The 30 NM forecast reproduces the vertical rise closely but overshoots the leftward displacement by 12–15 pixels. The earlier-only free-range fit reduces the horizontal miss and undershoots the rise by about 0.6–0.7 pixel. The 30 NM fit, extended back to frame zero, misses the paper’s initial smoothed bearing by 0.88°. The free-range fit misses by 1.34°. These smoothed bearings already incorporate cloud observations.

For a different control, start each of the four level examples from section 5 of **frame zero**, with its published air heading and speed. Apply the spherical model here to the exact later interval. They predict roughly 36–38 pixels left against 99–102 measured. A locally successful heading cannot be silently substituted for those complete-track examples. The result is evidence against using the rise alone to require a climb. A consistent fit over the entire encounter remains a separate challenge.

## Could an F/A-18 be climbing steeply?

This is a kinematic test. A flight-path angle measures the direction of travel relative to the horizontal in the air mass. Bank, nose attitude and rotation of a thermal image measure different things. The [NAVAIR aircraft description](https://www.navair.navy.mil/product/FA-18EF-Super-Hornet) identifies the F/A-18E/F as a high-performance twin-engine aircraft. No specific load, thrust, maneuver limit or infrared signature is assumed.

Keep 350 kt total true airspeed and 30 NM initial range at frame 867. Resolve airspeed into horizontal and vertical components and refit heading to the horizontal displacement for every trial.

| Profile across the 1.90 s | Actual height gained | Predicted rise |
|---|---:|---:|
| Level | 0 ft | 2.55 px |
| 1° | 20 ft | 10.08 px |
| 5° | 98 ft | 40.14 px |
| 10° | 195 ft | 77.37 px |
| 20° | 384 ft | 149.62 px |
| 30° | 562 ft | 217.14 px |
| Increase steadily from level to 10° | 98 ft | 40.08 px |
| Increase from level to 10° only in the last half second | 26 ft | 12.41 px |

[Individual tests](data/jet-climbs.csv) · [630 geometry and speed cases](data/jet-stress.csv)

Also solve the approaching branch, where rapid closure partly cancels a climb. At 350 kt, 30 NM and 10° upward the approaching case still predicts 55.95 pixels. Across the grid, the smallest rise for a sustained 10° climb was **29.23 pixels approaching** or **38.23 pixels facing away**. The grid combines 20, 30, 32 and 40 NM, 250, 350 and 450 kt, initial elevations −1.8°, −2° and −2.2°, layers at 14,000, 15,000 and 17,000 ft and the three wind choices above. Omit geometries where the initial cloud ray misses the layer, the layer is in front, or the jet is at or below the chosen cloud altitude. The grid is a set of examples and carries no probabilities.

The disagreement concerns sustained vertical displacement. A banked turn, a shallow climb, an extremely short transient or a climb outside these frames requires its own test. These results assume the centroid tracks the source and the observer holds approximately level. They do not establish that the patch is an aircraft.

## Reproduction

With [the original inputs and dependencies](Reproduce.md), run from the Claims folder.

```sh
python3 scripts/redline.py --wmv-only
cmp out/red-native.csv data/red-native.csv
python3 scripts/jetvideo.py
for k in video crops prior
do
    cmp "out/jet-$k.csv" "data/jet-$k.csv"
done
python3 scripts/jet.py
for k in levels forecast global climbs crop-test sensitivity timeline stress
do
    cmp "out/jet-$k.csv" "data/jet-$k.csv"
done
python3 scripts/jetplot.py
```

- [Video measurements](scripts/jetvideo.py) level frames around (317.5, 241.5) and place the center at (280, 180). The main crop starts at (175, 237). Locate peak [normalized correlation](README.md#terms-in-the-tests) with a three-point quadratic refinement on both axes. Subtract each cloud shift from the measured dark centroid shift.
- [Projection and fitting](scripts/jet.py) use 30000/1001 fps and scale the authors’ 30 fps displacements by 1.001. The local bearing at 867 is −56.60°. Use focal length 428 / (2 tan(0.35°/2)). Construct the cloud ray through the template center relative to the measured patch, intersect the sphere, advect the point, and project it at each frame onto the tangent plane centered on the target with local up projected into that plane. The patch motion is the negative change of cloud position. Centering the small field on the patch approximates the tracked camera. The model predicts relative motion, without claiming a separate fit to pointing telemetry.
- The fixed headings for the whole-clip control come from [cloud-test/Gimbal-Figure9.md](../Studies/Reconstruction/cloud-test/Gimbal-Figure9.md), section 5. The program includes those headings. The original observer track and the alignment checks are documented in [Methods](Methods.md#pan).
- [Figure renderer](scripts/jetplot.py) writes `out/JetTest.png`. The numerical test compares all eleven CSVs. Presentation pixels can differ with fonts and graphics libraries.
