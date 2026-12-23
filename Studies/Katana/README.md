# Gimbal’s “Katana” — can a cloud panorama rule out a distant jet?

[Gimbal](../../README.md) · [Claims](../../Claims/Claims.md) · [Media](../../Media/README.md)

**The panorama alone cannot rule out a distant jet.** The same cloud matches give an apparent drop of **0.361°** or **0.035°**, depending on how we decide which way is level. To turn either number into a test of a flight path, we need to know how the camera oriented the picture and how the clouds appeared to move as the aircraft flew.

**The recording.** In January 2015, a [U.S. Navy F/A-18 crew](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/) recorded the [34-second infrared video known as Gimbal](https://www.dvidshub.net/video/956955/gimbal-uap). The [Department of Defense authorized its release in April 2020](https://www.war.gov/News/Releases/release/article/2165713/statement-by-the-department-of-defense-on-the-release-of-historical-navy-videos/). A target stays near the center while clouds move across the lower part of the picture. The [WMV analyzed here](source/GIMBAL.wmv) contains [1,031 frames](docs/VERIFY.md#checking-the-readme) with instrument markings. The [available evidence](PROVENANCE.md#s1--the-recording) lacks the original sensor data and an independent camera calibration.

**Why the clouds matter.** Line up the same clouds in overlapping frames and the pictures form a curved strip nicknamed the “Katana.” [Marik von Rennenkampff argues](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=288s) that the camera panned down about 0.4° and that a distant jet would have produced a level track. [He concludes this rules out a distant jet.](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1229s)

**What I tested.** I [rebuilt the panorama](docs/METHOD.md) and traced the center of every fifth frame. How far does the path bend away from a straight line between its ends? How far below the first center does the last one sit? The angle of the target shape within each frame is a separate question.

**Two ways to level the picture.** The [proposed bank and pitch correction](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-9#post-360465) adds a term for the aircraft’s nose angle (pitch) to the displayed tilt of its wings (bank). The resulting **0.361°** drop relative to the clouds is close to [Zaine M.’s 0.37°](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-3#post-358921). The smaller drop, **0.035°**, comes from [projecting the aircraft’s up direction into the camera view](docs/Rotation.md#why-the-two-leveling-rules-differ). When the camera looks far to one side, this rule gives less weight to bank. Neither rule has been calibrated for this display.

**[Compare the three panoramas side by side](docs/CloudStreaks.md)** · [20-second video](../../Media/README.md#three-ways-to-level-the-panorama). Leveling by the visible cloud bands gives **0.069°**. In the first 500 frames, the [motion of individual patches](docs/CloudStreaks.md#which-way-do-the-patches-move) follows the projected horizontal much more closely than the bank-plus-pitch prediction. Neither the streaks nor the motion supply a known horizon.

https://github.com/user-attachments/assets/4a42d924-1ca8-4ece-9df6-f648a9c153eb

**Draft.** The [endpoint review](../../verification/STATUS.md) reproduced both drops from the recording. The smaller drop can change sign when the assumed pitch and bank change. [Checks and limitations](docs/Checks.md)

[Check any statement](docs/VERIFY.md#checking-the-readme) · [Run the analysis](docs/VERIFY.md#from-the-video) · [Verification status](verification/STATUS.md) · [Challenge a result](CONTRIBUTING.md)

## From the video to the panorama

| First frame · 0 | Last frame · 1030 |
|---|---|
| ![The target appears bright between two vertical marks above a layer of clouds](figures/frame-0.png) | ![The target appears dark after the display changes polarity. Clouds are still visible below it.](figures/frame-1030.png) |

Look at the angle at the top of each frame. The display reads 54° left at the start and 7° right at the end. At the bottom, the display changes from WHT to BLK. [See the enlarged readings](figures/labels.png) and [how I checked the final digit](docs/Checks.md#the-last-azimuth-reading).

To connect these pictures, I [used every fifth frame and matched small patches of cloud](docs/METHOD.md#2-match-patches-on-the-clouds) in nearby pictures. Placing those pictures so the patches overlap gives a panorama. Mark the [same point near the center of each frame](docs/METHOD.md#4-align-the-frames-jointly) to trace the path of the camera’s view. The [dark shape can move within the frame](docs/Sensitivity.md#center-or-target).

![Clouds aligned along the frame-center path, followed by plots of signed bend and vertical travel](figures/katana.png)

*Top, read from right to left. The gold line connects frame centers. The white line joins the first and last. The jagged edges show where the cropped frames end. Below, time runs left to right. The left plot measures the bend from each path's own endpoint line, positive toward the top of the strip. The right plot measures movement down from the start in two proposed coordinate systems. [Full-size cloud strip](figures/clouds.png) · [Plotted data](results/paths.csv)*

## How much does the choice of level matter?

I used the same [8,179 pairs of cloud patches](results/matches.csv) from 207 frames in all five fits. I changed the rule for rotating the pictures and [let them slide](docs/METHOD.md#4-align-the-frames-jointly) to line up the clouds again. In the bend column, positive means above the line joining the ends of the path. The last two columns measure how far the last center sits below the first.

| Orientations used | Largest signed bend | Typical alignment error¹ | End below start | Apparent downward angle² |
|---|---:|---:|---:|---:|
| Rotations fitted freely to patch matches | +141.93 px | 1.377 px | No level reference | — |
| Bank indicated in the video | −89.32 px | 1.472 px | 280.23 px | 0.229° |
| Bank plus pitch correction | −115.83 px | 1.483 px | 441.70 px | 0.361° |
| [Projected aircraft up](docs/Rotation.md) | −19.21 px | 1.456 px | 42.20 px | 0.035° |
| [Cloud streaks in each frame](docs/CloudStreaks.md#what-is-a-cloud-streak) | −22.71 px | 2.592 px | 84.49 px | 0.069° |

¹ Root mean square distance between paired points after fitting. Overlapping patches share information. Allowing each frame to rotate freely gives the first fit more flexibility.

² All four angles use the [assumed scale of 0.35° across 428 pixels](PROVENANCE.md#s3--the-statements-tested). Interpreting any one as a camera tilt also assumes that correction gives a level picture and the clouds act as a fixed angular reference. [Original ten fits](results/summary.json) · [Projection tests](results/orientation.json) · [Pitch sensitivity](work/registration/NOTES.md#changing-the-assumed-pitch) · [Pitch versus angle of attack](work/cloud-motion/Pitch.md) · [Streak fits](results/streaks.json)

### K1 · How much does the path bend?

With rotations fitted to the clouds, the [first and last centers are 4,230 pixels apart](results/summary.json). At frame 395 the path is about 142 pixels off the straight line joining its ends. [Rotating the finished picture](docs/Interpretation.md#two-operations-anyone-can-compare) preserves that distance. Changing the rotation of *each frame* before fitting its position can even reverse the sign of the bend, as the table shows.

The free fit and the bank-plus-pitch fit give similar alignment errors for nearby cloud patches, about 1.4 and 1.5 pixels RMS. Yet the [total turns applied to the pictures](docs/Sensitivity.md#rotation-and-residuals) differ by about 26°. In a [deliberate test](docs/Sensitivity.md#how-well-do-the-clouds-constrain-the-bend), I added a gradual 18° turn to the free fit and refitted the positions. The bend changed from +142 to −7 pixels while the RMS error increased by just 0.021 pixels. The shape of the whole strip can change substantially even when nearby patches still line up closely.

In the [follow-up study](docs/Rotation.md#why-the-free-cloud-fit-turns-farther), the small remaining turns needed to align successive pictures after the bank and pitch correction add up to −24.93°. A controlled experiment shows how clouds moving at different speeds across the image can contribute to that turn. The physical cause of the full difference is still open.

### K2 · How much of the 0.36° depends on leveling?

Here's a check you can do with a calculator. In [the path table](results/paths.csv), look at `pitch3.6` and frames 0 and 1030. The center goes from 0 to 441.702 pixels down. Multiply **441.702 × 0.35 ÷ 428 ≈ 0.361°**. This uses the net drop from first to last frame. The 116-pixel bend is a different measurement.

Under the bank and pitch rule, most of the [drop occurs in the first half](docs/Sensitivity.md#a-different-way-to-add-the-shifts). Frame 775 is lowest in the original fit. Vary the cloud selection or the reading of the bank indicator and the [lowest point moves between frames 725 and 995](docs/Sensitivity.md#when-does-the-path-level-off). The net drop in those fits stays between 0.349° and 0.370°. That spread describes the choices tested.

Now use [projected up](work/rotation/NOTES.md#the-two-predictions). The end is only 42.20 pixels lower. Almost the entire **399.50-pixel difference** comes from [counting some sideways movement as vertical](docs/Rotation.md#why-the-downward-movement-changes-so-much). A [second tracking method](docs/Rotation.md#does-another-tracker-get-the-same-result) gives about 0.363° for bank plus pitch and 0.036° for projected up. The difference persists when we change trackers. Deciding which rule works better requires evidence about the image’s orientation.

[Compare the rotations, cloud streaks and apparent drop in one figure](figures/rotation.png) · [Repeat the tests](docs/VERIFY.md#rotation-study)

### K3 · Can this exclude a distant jet?

Suppose the aircraft flies level toward stationary clouds below it. The clouds would appear lower as the aircraft approaches. If they rise in a correctly leveled picture, the camera must have [panned down farther than the apparent drop](docs/Interpretation.md#which-sign-applies-here). How much farther depends on the cloud distances and heights.

A distant jet below the observer can also appear lower as the distance closes, [even if both aircraft maintain altitude](docs/Interpretation.md#constant-altitude-and-constant-elevation). This [calculation](scripts/analyze.py) fits cloud positions. To test a particular flight path, we would have to [predict the motion of the same features throughout the video](docs/Interpretation.md#what-would-rule-out-a-distant-jet) and account for the uncertainty in those predictions.

## Which paths could produce the motion?

[The reconstruction study](../Reconstruction/README.md) compares a near reversal with competing paths. Its path survey uses an earlier set of 8,120 cloud matches and its own camera assumptions. The 8,179 matches here are the basis for testing the effect of leveling. Both analyses use the same cloud scene. The survey cannot calibrate this panorama or supply an independent second observation of the target.

[The rotation study](../Rotation/README.md) measures the axis of the target image. [The IB6830 study](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) tests atmospheric transmission.

## Repeat or extend this

- **Check the saved tables.** From the study folder, run `python3 scripts/check.py` with Python 3.11. This checks the geometry of the ten original fits. It skips the video and the later leveling tests.
- **Remeasure from the WMV.** After [setup on macOS or Linux](docs/VERIFY.md#from-the-video), run `.venv/bin/python scripts/reproduce.py`. It extracts new measurements, refits the paths, redraws the figures and compares the results, including projected up.
- **On GitHub**, review the [verification workflow](docs/VERIFY.md#from-the-video) and run it in your fork. [The same steps passed](../../verification/FullReview.md#the-processor-problem) on x86 and ARM in a private test copy. This repository has not run them on GitHub yet.
- **Cloud motion and the movie** — [run the additional checks](docs/VERIFY.md#cloud-streaks-and-motion) for each frame’s direction, the three panoramas, pitch conventions, motion blur and spatial tests.
- **Use your own code** — start with the [source record](PROVENANCE.md) and [recipe](docs/METHOD.md). Try a different tracker or supply evidence for the orientation correction. Please share differences as well as agreements.

[Verification status](verification/STATUS.md) · [Report a discrepancy](CONTRIBUTING.md)

Run this study’s commands from `Studies/Katana/`. [Set up the files and verify this edition](../../Verification.md).
