**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/BankRise.md.html)**

# Why the aircraft symbol rises at fixed camera elevation

[A fixed elevation comparison](../Media/README.md#a-fixed-elevation-comparison) · [Bank and the apparent rise of the aircraft symbol](../Media/README.md#bank-and-the-apparent-rise-of-the-aircraft-symbol) · [Cloud parallax](../Media/README.md#the-effect-of-cloud-parallax) · [Per-frame calculations](data/bank-rise.csv) · [Red-line montage](PanoramaRise.md)

https://github.com/user-attachments/assets/d6931f12-a2f5-446a-ab43-ce7626e4917c

https://github.com/user-attachments/assets/994a58a4-3a1c-47df-90f0-4ef2e0b37c7d

https://github.com/user-attachments/assets/b8da05e7-2e31-4f41-a364-3fd969ed90c0

**From frame 868 to 925, leveling alone lifts the aircraft symbol by 4.43 original pixels. After removing that effect, the image center still rises about 3 pixels relative to the clouds.** The exact result depends on the chosen reference for level. Both calculations below use the same video without fitting any target trajectory.

![Bank-only control with the image center fixed](data/FixedElevation.png)

## What the symbols mean

The small circle with wings and a tail is the **aircraft symbol** in this demonstration. The *F/A-18C/D ATFLIR Principles of Operation* (A1-F18AC-746-100, work package 005 00, Table 8, page 10) uses “velocity vector” in a description of C/D symbology. We could not establish that this term applies to the particular F/A-18F display mode in GIMBAL. The circle’s nearly constant pixel location makes it a useful geometric reference. This calculation makes no assumption that it indicates the aircraft’s direction of motion.

The measurements follow the center of the little circle. The two long bars serve as the bank reference. The two brackets around the dark shape are the tracking gate. Colored marks, the red line and the diagram are analysis overlays.

## The fixed-elevation control

Frame 1 is the first decoded WMV image. The animation opens by leveling a single picture, frame 868. This introductory motion illustrates the coordinate change. The actual comparison then uses all 58 pictures from 868 through 925, the 10% to 90% points of the long rotation.

1. Read the left and right horizon arm directions from the [original measurement table](data/display.csv). Average the two, apply the study's centered five-frame median and centered 31-frame quadratic Savitzky–Golay filter, and check the result against the stored bank series. This gives 38.926° to 31.452° of left bank. These are estimates from the display. Using the unsmoothed arm averages at the two endpoints instead gives 4.38 pixels of rotation-induced rise.
2. Rotate each frame by its estimated bank about the same image pivot (317.5, 241.5). The aircraft symbol's center is at (317.5, 182.5). Its offset in the original clip is fixed to whole-pixel precision in the [template check](RedLine.md#repeat-from-the-original).
3. Give the pivot zero translation, simulating fixed elevation for the symbol. The original video crop preserves the actual changes in the dark shape and background. The right diagram isolates the symbol's motion with both axes enlarged equally. The analysis guide passes through the symbol center at frame 868. Its height is independent of the line drawn on Marik's edited montage.
4. For a left bank of magnitude θ, the ring lies 59 sin(θ) pixels left and 59 cos(θ) pixels above the pivot after leveling. Its height changes from 45.90 to 50.33 pixels. The resulting 4.43-pixel rise requires no upward tilt.

## Restore the measured vertical displacement

![Observed and rotation-only movement, with the remaining cloud-relative rise](data/BankRise.png)

After 16 seconds the longer movie replays the interval with the cloud-relative vertical motion restored. Horizontal panning is suppressed so the small vertical displacement stays easy to see. The second pass uses the same bank angles as the first.

| Native pixels above the position at frame 868 | Display bank only | [Projected leveling](README.md#terms-in-the-tests) |
|---|---:|---:|
| Aircraft symbol at frame 925 against clouds | +7.83 | +7.52 |
| Contribution from rotating its offset | +4.43 | +4.53 |
| **Remaining image-center rise** | **+3.40** | **+2.99** |
| Black [centroid](README.md#terms-in-the-tests) against clouds | +3.05 | +2.64 |
| Contribution from rotating its starting offset | +0.12 | +0.12 |
| **Remaining black centroid rise** | **+2.93** | **+2.52** |

For each convention, fix all leveling angles first. Solve only for image translations using the [8,179 cloud matches](data/matches.csv) at five-frame anchors, with a robust loss at a scale of 1.5 pixels. Interpolate those translations to the intervening frames. The [projected convention](Methods.md#pan) includes viewing direction and the assumed aircraft pitch. The new solver recovers the previous projected positions to within 0.001 pixel. Each subtraction uses the same leveling rule for both terms.

For the black shape, subtract the movement that a point fixed at its frame 868 detector location would undergo from rotation. The remaining movement combines the cloud-relative center displacement with the change in centroid within the display, projected on the final axes. Using the initial axes for that latter change instead gives 2.72 and 2.31 pixels respectively. The center of a changing silhouette can shift independently of its source.

The residual is an image displacement. A common error in the direction of level, motion of the clouds and parallax can all affect its interpretation. The [cloud check](PanoramaRise.md) and [level-flight example](JetTest.md) explain why this alone cannot establish a rise in physical altitude or an upward tilt relative to the Earth.

## Add cloud parallax with the assumed camera settings held fixed

[Third pass alone](../Media/README.md#the-effect-of-cloud-parallax) · [All three passes](../Media/README.md#bank-and-the-apparent-rise-of-the-aircraft-symbol) · [Final comparison](data/CloudResult.png) · [58 frames under each leveling rule](data/cloud-parallax.csv) · [Cloud controls](data/cloud-parallax-checks.csv)

![Two sightlines falling at different rates and the measured and predicted rise](data/CloudParallax.png)

From frames 868 to 925, the bank-only movie measures **+3.395 px** of image-center rise against the clouds after subtracting the 4.432 px swing of the aircraft symbol. A distant level jet in the [previous example](JetTest.md) gains **2.547 px** against its cloud reference. With perfect centering that would account for **75%** of this displacement, leaving **0.848 px**. These are endpoint ratios. They do not estimate a probability or the percentage of variation explained across frames.

1. Freeze the [earlier 350 kt example](data/jet-levels.csv), including its −65.609519° air heading relative to the observer's initial heading. The earlier heading was set by horizontal travel with projected leveling. The speed was chosen after viewing a sweep. There is no new fit to either axis. This example tests 1.9019 seconds of the recording.
2. Keep 0.35° over 428 pixels, −2° initial target elevation, the same pivot, bank history and heading reference, a spherical Earth of radius 6,371 km and the [paper's reconstructed observer path](data/figure6-tracks.csv) at 25,000 ft. No focal length, pitch, roll, timing, drift or calibration parameter is tuned. Assume 120 kt wind from −35° for the aircraft and 17 kt from −65° for the cloud layer.
3. Start the model jet 30 [NM](README.md#terms-in-the-tests) away at constant spherical altitude, about 19,432 ft. Intersect the ray through the center of the earlier 150 × 75 pixel cloud template with the assumed 15,000 ft layer, about 59.5 NM away. Advance both under the stated winds and project the cloud into a camera pointed at the jet. The earlier 8,179-match panorama provides the observed displacement. The highlighted template identifies the modeled cloud ray.
4. The observer closes about 21 m on the jet and 266 m on the cloud. The jet's direction falls 0.686 px relative to local level. The cloud reference falls 3.233 px in equivalent image coordinates, including small perspective terms. Subtracting the signed changes gives **−0.686 − (−3.233) = +2.547 px**. Direct calculation of cloud elevation gives −3.232 px. A stationary layer gives +2.347 px of relative rise, so the modeled wind adds 0.200 px.
5. Compare all 58 positions, with positive values upward from frame 868. The maximum center discrepancy is 1.38 px at frame 881. At frame 900 the center is up 2.65 px versus 1.43 predicted. The [rms](README.md#terms-in-the-tests) discrepancy is 0.89 px for the center and 0.44 px for the black centroid. These comparisons use the earlier five-frame translation anchors and linear interpolation. They share information between neighboring frames.

**The dark shape gives a different comparison.** Its actual leveled centroid gains 3.047 px against the clouds, 0.348 px less than the pivot. The model falls short by 0.499 px, accounting for 84% of the endpoint change. The 2.93 px in the fixed-elevation example subtracts a further 0.115 px for rotation of the initial detector offset. A projected moving source is compared to the measured centroid before that optional subtraction. Horizontal travel is 99.71 px left, compared with 99.39 px in this model. The centroid’s horizontal RMS difference across all 58 pictures is 2.66 px, much larger than the 0.32 px endpoint difference. The [adjacent-window test](Rise.md) shows where this same model misses on both axes.

Holding even the jet heading fixed, moving the assumed cloud layer to 14,000 or 16,000 ft changes the prediction to +1.71 or +3.53 px. These are examples of sensitivity. The measured clouds supply no unique height here. The [four-panorama comparison](Pivot.md) also shows how the choice of vertical and the use of direct intermediate matches affect the measured rise. A cloud-relative rise alone cannot determine the jet's identity, distance or altitude change.

## Reproduce

With the [local media and dependencies](Reproduce.md), run the following from the Claims folder.

```sh
python3 scripts/bank_movie.py
python3 scripts/check_bank_movie.py out
```

The [bank calculation](scripts/bank_rise.py) and [level-jet projection](scripts/cloud_parallax.py) also run separately, using the saved data tables. The [renderer](scripts/bank_movie.py) writes three silent 1920 × 1080 movies, four stills and the tables to `out/`. The three passes start at 0, 16.05 and 26.63 seconds. The control and parallax passes play at quarter speed and the cloud comparison at one-third speed, with reading holds. The [playback check](scripts/check_bank_movie.py) decodes the movies and verifies the ring, red guide, jet and cloud indicators, model trace and conclusion. This tests rendering accuracy separately from measurement uncertainty.
