# Gimbal’s “Katana” — can a cloud panorama rule out a distant jet?

[Gimbal](../../README.md) · [Claims](../../Claims/Claims.md) · [Media](../../Media/README.md)

In the [34-second Gimbal video](../../Media/README.md#the-analyzed-recording-without-sound), the infrared camera on a U.S. Navy F/A-18 tracks an object against a bank of clouds. The object stays near the center of the picture while the clouds slide past. At times the cloud pattern also rotates in the frame.

We can stitch the overlapping views of the clouds into one long picture, a **panorama**. Its shape depends on how we rotate each frame to make it level. One method gives the strip the distinctive curve of a Japanese sword, earning it the nickname **“Katana.”** Another produces a nearly flat strip from the same pictures.

[![Two panoramas of the same clouds. The frame centers curve down to the left with bank plus pitch and follow a much flatter path with projected aircraft up.](../../Claims/data/TiltPanorama.png)](../../Claims/Tilt.md#where-is-the-frame-at-20-seconds)

*Read from right to left. The colored lines trace the center of the camera’s view. The dashed lines mark its starting height. The two panoramas differ in how much we turn each frame before lining up the clouds.*

## What claim does this test?

Imagine closing on another aircraft flying below you. If you both maintain altitude, you have to look farther down as you get closer. Could the downward sweep in the top panorama tell us how close the Gimbal object was?

[Marik von Rennenkampff argues](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=288s) that the camera tilted down about 0.4°. He [connects that figure to a path 6–8 nautical miles away](../../Claims/Tilt.md#question) and [argues that a distant jet would have left a level track](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1229s).

**I favor the nearly flat panorama.** In that view the long bands in the clouds and the motion of individual cloud patches both stay much closer to horizontal early in the video. We can’t see a clear natural horizon to check against. And even a correctly leveled panorama shows where the camera pointed **relative to the clouds**, which also shift as the F/A-18 flies.

**The shape alone leaves the distance open.** A [model of a distant jet flying straight and level](../../Claims/Tilt.md#can-a-distant-flight-give-the-same-apparent-drop) reproduces the apparent drop in both panoramas. In a separate test, [a distant turn fit the cloud motion better than the nearby reversals tested](#which-paths-could-produce-the-motion). The assumed maneuver matters as well as the distance.

## From the video to the panorama

The [Navy recording](https://www.dvidshub.net/video/956955/gimbal-uap) dates from January 2015. Here are the first and last pictures from the [video file used in this study](source/GIMBAL.wmv). We number its [1,031 frames](docs/VERIFY.md#checking-the-readme) starting at zero.

| First frame · 0 | Last frame · 1030 |
|---|---|
| ![The target appears bright between two vertical marks above a layer of clouds](figures/frame-0.png) | ![The target appears dark after the display changes polarity. Clouds are still visible below it.](figures/frame-1030.png) |

The numbers at the top tell us which way the camera is looking relative to the nose of the [F/A-18](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/). The view starts **54° to the left** and ends **7° to the right**. The object appears bright in the first frame and dark in the last because the display switches from showing hotter areas in white to showing them in black. [Enlarged readings](figures/labels.png) · [Check the last digit](docs/Checks.md#the-last-azimuth-reading)

## Why stitching Gimbal is difficult

For a landscape panorama you can stand in one spot and keep the camera level as you turn. Here the F/A-18 is flying through a turn while its camera follows the object. Nearby clouds can shift faster across the picture than distant ones. Even a small error in how much we rotate neighboring pictures can [build into a large bend](#k1--how-much-does-the-path-bend).

1. **Find the overlap.** Pick a patch of cloud, find it a few frames later, then track back to check the match. Using every fifth frame gives [8,179 matches across 207 pictures](docs/METHOD.md#2-match-patches-on-the-clouds).
2. **Level each picture.** Turn each frame according to one of the four rules below. Then slide the frames horizontally and vertically to line up the same cloud patches. The two panoramas above [match the patches almost equally well](#how-much-does-the-choice-of-level-matter), with typical errors of 1.48 and 1.46 pixels.
3. **Trace the center of the view.** Mark the center of each picture on the panorama. As the clouds move right on the display, these marks run to the left. The **drop** is how far the last mark lies below the first. The **bend** is how far the path strays from a straight line joining them. The jagged outer edges come from cropping the pictures.

Why not simply turn the pictures until the clouds move horizontally? That would remove much of the vertical movement we want to measure. We can instead predict level from the aircraft and check the result against the clouds.

## Four ways to choose level

The aircraft’s **bank** is the tilt of its wings. Its **pitch** is how far its nose points up or down. The artificial horizon bars on the display show bank. The key question is how much of that bank should appear in a camera view looking off to one side. The bottom panorama uses **projected aircraft up**, or **Jet Up**, to account for that viewing direction.

| Rule | How to turn each picture | Apparent drop |
|---|---|---:|
| Artificial horizon alone | Rotate until the two bars showing aircraft bank are horizontal. | 0.229° |
| [Bank plus pitch](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-9#post-360465) | Keep the full bank correction and add a term for nose pitch and viewing direction. | 0.361° |
| [Projected aircraft up](docs/Rotation.md#why-the-two-leveling-rules-differ) | Project the jet’s up direction and local vertical into the picture. Turn through the angle between them. | 0.035° |
| [Cloud streaks](docs/CloudStreaks.md#what-is-a-cloud-streak) | Turn the long light and dark bands in each picture until their average direction is horizontal. This uses their shape within one picture, without tracking their movement. | 0.069° |

The angles assume [a field of view of 0.35° across 428 pixels](PROVENANCE.md#s3--the-statements-tested). Bank plus pitch and Jet Up use the [same pitch estimate](work/rotation/NOTES.md#the-two-predictions). The first gives **0.361°**, close to [Zaine M.’s 0.37°](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-3#post-358921). Jet Up gives **0.035°**, about a tenth as much.

## Why I favor Logicbear’s explanation

[In the original simulator](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/#post-277457) I used the jet’s bank angle for the horizon in the camera view. The artificial horizon bars tell us how the jet is banked. But when the camera looked far to the left, the cloud features moved along a much shallower diagonal than the bars.

[Logicbear’s 2022 explanation](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276183) starts with the pilot’s view. Turn left or right in the plane of the wings, then look up or down at the target without tipping your head sideways. This is the idea behind the “Human Horizon.”

Imagine looking horizontally 90° to the side as the jet banks, with the nose level. The wing rises or falls relative to the horizon. In this side view the horizon stays horizontal. Looking forward, you see the full bank. [Projecting aircraft up](work/rotation/NOTES.md#the-two-predictions) gives the intermediate angles.

The best place to test this idea is the beginning of the video. Looking 54° left, bank plus pitch turns the first picture **9.16° farther** than Jet Up. By the end, looking almost straight ahead, the two corrections differ by just **0.15°**.

From [frame 0 to frame 5](docs/CloudStreaks.md) the center steps 33.33 pixels left and 0.72 pixels down with Jet Up. With bank plus pitch it goes **6.06 pixels down**. The [extra turn](docs/Rotation.md#why-the-downward-movement-changes-so-much) counts some of that large sideways step as downward travel.

### What can we check in the video?

We can measure the direction of the light and dark bands, or **streaks**, in a single picture. We can also follow individual cloud features across several pictures to see which way they move. Here is one example.

[![Frame 50 turned two ways. The yellow cloud bands and turquoise motion arrows slope up to the right with bank plus pitch and lie nearly flat with projected up.](figures/leveled-clouds.png)](../../Media/README.md#two-views-of-the-leveled-clouds)

*Frame 50 at 1.67 seconds. Yellow follows the cloud bands. Turquoise follows individual features from frame 45 to 55. Relative to the white dashes, the motion slopes up to the right by 10.6° on the left and 1.0° on the right.* [Watch both views](../../Media/README.md#two-views-of-the-leveled-clouds) · [Watch the feature tracking](../../Media/README.md#tracking-the-clouds)

The first 500 frames account for [89% of the difference in drop](docs/CloudStreaks.md). The table summarizes how far the streaks and the motion depart from horizontal over those frames, using the root mean square (RMS) angle.

| Correction | Cloud streaks, RMS angle | Tracked motion, RMS angle |
|---|---:|---:|
| Artificial horizon alone | 4.97° | 5.52° |
| Bank plus pitch | 7.42° | 8.24° |
| Projected aircraft up | **2.49°** | **1.01°** |

Smaller angles mean closer to horizontal. Leveling by the streaks would make their angle zero by construction. [Tracking details](docs/CloudStreaks.md#how-horizontal-are-the-clouds-after-leveling) · [Repeat the comparison](../../tests/test_stitching.py)

**Was Logicbear right?** Yes, for the pilot’s view described above. If the bands and their motion are generally close to horizontal, both tests favor reducing the effect of bank when looking sideways. The [earlier Sin Cos approximation](docs/CloudStreaks.md#which-formula-is-which) does that too. It gives 2.53° for streaks and 0.86° for motion, slightly closer on motion than Jet Up. I use Jet Up because it follows directly from the viewing geometry.

### Do the clouds move along the streaks?

Usually, to within a few degrees. Start at the right. With bank plus pitch the streaks rise **11.2°** to the right and the tracked patches move **10.5°** above horizontal. With Jet Up those same measurements are **1.7°** and **1.0°**.

[![Yellow streak directions and turquoise motion arrows in nine sections of both panoramas. They rise together at the right with bank plus pitch and stay close to horizontal with projected aircraft up. The plots show more scatter toward the end.](figures/motion-panorama.png)](figures/motion-panorama.png)

*Yellow lines show the average streak angle. Turquoise arrows show the direction of the average tracked velocity in each section. Dashes mark horizontal. The clouds generally move right in the video as the camera sweeps left across the panorama.* [Full size](figures/motion-panorama.png) · [How to draw the arrows](work/cloud-motion/Texture.md#tracked-motion-on-the-panoramas)

Across 207 sampled pictures the median angle between motion and streaks is **1.6° with bank plus pitch** and **1.7° with Jet Up**. Both corrections turn the streaks and the tracks together. Their close agreement tells us little about which way is level. What distinguishes the two views is how close **both** measurements stay to horizontal early on.

The leftmost arrow averages over a [brief reversal](docs/CloudStreaks.md#how-do-the-directions-compare-in-the-original-frames). In the plots below the strips, the two steepest turquoise readings come from frames 1000 and 1005, when the patches actually move down and left. The plots compare the slope of the motion with the slope of a line, so opposite directions along that line count as parallel.

### Could the clouds themselves slope?

Yes. The next figure isolates the streaks. The plots now use viewing angle along the horizontal axis, from 54° left to 7° right.

[![The orange streaks tilt progressively upward toward the right. The turquoise streaks stay close to horizontal. The plots show all 207 streak measurements and their fitted lines.](figures/streak-panorama.png)](figures/streak-panorama.png)

*Each short line shows the average streak direction in that section. Each straight line in the plots fits all 207 individual angles.* [Full size](figures/streak-panorama.png) · [How to draw the lines](work/cloud-motion/Texture.md#directions-on-the-panoramas)

The fitted streak angle changes by about **11° with bank plus pitch** and **0.1° with Jet Up** across the sweep. Individual pictures scatter by several degrees in both views. [Allowing the bands to change slope](work/cloud-motion/Texture.md#what-if-the-clouds-slope) brings the two fits close together. I favor Jet Up because it accounts for the streaks without requiring that systematic change. These angles describe the orientation of the cloud bands. They tell us nothing directly about how far the camera tilted down.

Later, the rules are [harder to distinguish](docs/CloudStreaks.md#how-do-the-directions-compare-in-the-original-frames). The camera can also tilt as it follows the target. To identify the display’s exact rotation rule we would need a separate reference, such as a visible horizon in the same display mode.

[Compare three panoramas side by side](docs/CloudStreaks.md) · [20-second video](../../Media/README.md#three-ways-to-level-the-panorama)

https://github.com/user-attachments/assets/4a42d924-1ca8-4ece-9df6-f648a9c153eb

## What if we let the clouds determine the rotation?

The top strip below shows the **free cloud fit**. The program can turn and slide each frame to match the clouds. Here the line between the first and last centers is horizontal by choice. The [dark shape can move within the frame](docs/Sensitivity.md#center-or-target).

![Clouds aligned along the frame-center path, followed by plots of signed bend and vertical travel](figures/katana.png)

*Top, read from right to left. The gold line connects frame centers. The white line joins the first and last. The jagged edges show where the cropped frames end. Below, time runs left to right. The left plot measures the bend from each path's own endpoint line, positive toward the top of the strip. The right plot measures movement down from the start in two proposed coordinate systems. [Full-size cloud strip](figures/clouds.png) · [Plotted data](results/paths.csv)*

## How much does the choice of level matter?

The free fit and the four leveling rules share [the same matches](results/matches.csv). Each row has its own [fit to the frame positions](docs/METHOD.md#4-align-the-frames-jointly). In the bend column, positive means above the line joining the ends of the path. The last two columns measure how far the last center sits below the first.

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

As the F/A-18 approaches a stationary cloud below it, that cloud appears lower. If the cloud rises in a correctly leveled picture, the camera must have [panned down farther than the apparent drop](docs/Interpretation.md#which-sign-applies-here). How much farther depends on the cloud’s distance and height. A distant jet below the observer can also appear lower as the distance closes, [even if both aircraft maintain altitude](docs/Interpretation.md#constant-altitude-and-constant-elevation).

We can test the claim directly by [putting a previously fitted straight, level flight through the same stitching process](../../Claims/Tilt.md#can-a-distant-flight-give-the-same-apparent-drop). The modeled jet starts 24.71 nautical miles away. The camera ends up pointing just **0.0007° higher**, yet the model panorama drops **0.366° with bank plus pitch** and **0.039° with Jet Up**. Both are close to what we measure in the video.

## Which paths could produce the motion?

A stronger test asks how well each flight reproduces the movement of the clouds throughout the clip. In a [separate survey](../Reconstruction/README.md#2-which-flight-paths-fit-the-clouds), a turning jet starting 32 nautical miles away fit the local cloud motion and the full panorama better than the tested reversals starting at 4, 6 or 8 nautical miles. At the **same** starting distance of 8 nautical miles, a turn also beat a reversal in 12 of 15 settings. The choice of maneuver matters.

That survey used an earlier set of 8,120 cloud matches and its own camera assumptions. It tests particular flights using the same footage. It cannot establish the target’s distance or calibrate the horizon in this study.

[How the target image rotates](../Rotation/README.md) · [How much infrared energy reaches the camera](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md)

## Repeat or extend this

**Draft.** The [endpoint review](../../verification/STATUS.md) reproduced both drops from the recording. The smaller drop can change sign when the assumed pitch and bank change. The [available evidence](PROVENANCE.md#s1--the-recording) lacks the original sensor data and an independent camera calibration. [Checks and limitations](docs/Checks.md) · [Check any statement](docs/VERIFY.md#checking-the-readme) · [Challenge a result](CONTRIBUTING.md)

- **Check the saved tables.** From the study folder, run `python3 scripts/check.py` with Python 3.11. This checks the geometry of the ten original fits. It skips the video and the later leveling tests.
- **Check the leveling comparison.** Run `python3 ../../tests/test_stitching.py` here. It uses the [recorded feature tracks](results/local_tracks.csv) to check the angles above, including the bank-only comparison. It also compares both components of motion in every frame with the [two-panel movie data](results/leveled-motion.csv).
- **Remeasure from the WMV.** After [setup on macOS or Linux](docs/VERIFY.md#from-the-video), run `.venv/bin/python scripts/reproduce.py`. It extracts new measurements, refits the paths, redraws the figures and compares the results, including projected up.
- **On GitHub**, review the [verification workflow](docs/VERIFY.md#from-the-video) and run it in your fork. [The same steps passed](../../verification/FullReview.md#the-processor-problem) on x86 and ARM in a private test copy. This repository has not run them on GitHub yet.
- **Cloud motion and the movie** — [run the additional checks](docs/VERIFY.md#cloud-streaks-and-motion) for each frame’s direction, the three panoramas, pitch conventions, motion blur and spatial tests.
- **Use your own code** — start with the [source record](PROVENANCE.md) and [recipe](docs/METHOD.md). Try a different tracker or supply evidence for the orientation correction. Please share differences as well as agreements.

[Verification status](verification/STATUS.md) · [Report a discrepancy](CONTRIBUTING.md)

Run this study’s commands from `Studies/Katana/`. [Set up the files and verify this edition](../../Verification.md).
