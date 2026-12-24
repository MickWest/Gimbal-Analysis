**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/PanoramaRise.md.html)**

# What rises above the red line?

[Panorama and timing](data/PanoramaRise.png) · [PDF](data/PanoramaRise.pdf) · [Rotation and clouds](data/CloudCheck.png) · [PDF](data/CloudCheck.pdf) · [Combined model comparison](FrameTiming.md)

**Both features move up relative to the clouds in the leveled video. The aircraft symbol exaggerates the rise.** From frames 868 to 925, leveling accounts for about 60% of the ring's 7.52-pixel displacement. It would move a fixed point at the black shape's starting location only 0.12 pixel. The black center gains 2.64 pixels against the clouds. Its earlier path was already sloping up.

![The red guide, extended row of black shapes, image rotation and matched clouds](data/PanoramaRise.png)

*The edit in [Marik von Rennenkampff’s post](https://x.com/MvonRen/status/2135258537400189165) credits [@ZaineMichael1](https://x.com/ZaineMichael1). The underlying [Gimbal footage](https://www.dvidshub.net/video/956955/gimbal-uap) is from the U.S. Navy. The red line is in the edit. Gimbal Analysis added the dashed cyan reference, labels and plots. [Montage positions](data/panorama-copies.csv) · [Frame data](data/panorama-edit.csv).*

[A fixed elevation comparison](../Media/README.md#a-fixed-elevation-comparison) · [Compare with cloud-relative movement](../Media/README.md#bank-and-the-apparent-rise-of-the-aircraft-symbol) · [Calculation and terminology](BankRise.md)

https://github.com/user-attachments/assets/d6931f12-a2f5-446a-ab43-ce7626e4917c

https://github.com/user-attachments/assets/994a58a4-3a1c-47df-90f0-4ef2e0b37c7d

## What rises in the edit

In [the red-line comparison](RedLine.md), the artificial horizon rises above the guide. The black shape also sits higher toward the left. These are visible changes in a stitched image. The proposed interpretation adds two more steps, an upward change in viewing angle and a climb of the nearby source. Each needs its own evidence. The [speed averaging issue](FrameTiming.md#why-the-speed-plot-is-early) affects neither visible feature.

In the [measured edit](source/red-line.sha256), the foreground tile at 4.167 s, decoded picture 125 counted from zero, reads **831**. The stationary background runs from earlier frames at right to later frames at left. Some copies cover parts of others. Spatial spacing is uneven and does not measure elapsed time.

In this picture, the black centers at frames 765, 786 and 807 have a median row of 354.48 pixels. The two on the left, near 996 and 1017, sit [5.28 and 6.19 pixels above that row](data/panorama-copies.csv). Their matching foreground positions support those approximate frame assignments, as does the 21-frame spacing of the background sequence. The individual aircraft symbols overlap. In particular, the ring associated with the moving frame 996 is very close in x to the one at 1017. Pairing each visible ring with its nearest black shape in the still can mix times. The plotted trajectories follow the foreground through the edit.

| Frame | Ring center above red, edit px | Black center above early row, edit px | Rotation in original |
|---:|---:|---:|---|
| 831 | −1.70 | +0.81 | Before long rotation |
| 848 | −0.36 | +1.66 | Before long rotation |
| 868 | +0.08 | +2.83 | 10% crossing |
| 891 | +1.34 | +3.42 | 50% crossing |
| 900 | +2.75 | +3.93 | About 60% |
| 925 | +5.33 | +4.86 | 90% crossing |
| 941 | +6.60 | +5.65 | After long rotation |
| 996 | +4.53 | +5.65 | After another turn |
| 1017 | +8.36 | +6.27 | After another turn |

**Why frame 900 looks persuasive.** The ring center reaches the red stripe's midpoint near frame 867, one pixel above it around 886, and two pixels above it around 900. The black center clears its own reference by one pixel around 839–840 and two around 859–860. Thus the impression of separation around 900 makes sense. The first detectable motion occurs earlier. The upper edge of a symbol, its central hole and its horizontal arms cross the same guide at different times.

These are [thresholds](data/panorama-thresholds.csv) on the [moving tile](data/panorama-edit.csv). Each crossing requires seven consecutive centered seven-picture medians at or above the threshold. This rule illustrates sensitivity to the definition of a crossing. The stripe is several pixels thick and obscures part of the aircraft symbol. The edit skips and repeats pictures. The frame numbers are read at anchors and interpolated between them. One-frame onset precision would overstate the data. The edit and the original have different scales and stabilization, so only compare pixel values within the same source.

## How to tell whether rotation explains it

![Rotation about the center, cloud-only registration and continuation of the earlier slope](data/CloudCheck.png)

Use the [original video](../Studies/Katana/source/GIMBAL.wmv) with the first decoded picture numbered 1. Level each frame using the [previous projection of aircraft attitude](Methods.md#pan) and line up the clouds. This calculation uses no 3D source path, velocity averaging or roll adjustments from fitting a jet. It estimates image orientation. The video does not separately record all mechanical rotations of the aircraft, pod and optics.

| Native displacement from frame 868 to 925 | Ring center | Black center |
|---|---:|---:|
| Hold the screen position fixed and rotate about the image center | +4.53 | +0.12 |
| Image center relative to clouds | +2.99 | +2.99 |
| Change in position within the display, projected at the final angle | 0.00 | −0.47 |
| **Total rise relative to clouds** | **+7.52** | **+2.64** |

The [display check](RedLine.md#repeat-from-the-original) locates the central ring at the same whole-pixel coordinates across the native pictures. It sits 59 pixels above the registration pivot. Its vertical offset after leveling is 59 times the cosine of the correction angle, which changes from 39.19° to 31.59°. A shift of pivot changes how one allocates translation and rotation. The separation change between features survives a common translation. The [horizontal arms](data/red-native.csv) move differently again, rising 5.37 pixels. The previous timing graph tracked the arms. The updated graph adds the ring.

**Direct check without accumulated shifts.** Recenter frames 868 and 925 separately on the measured dark [centroid](README.md#terms-in-the-tests). Keep the leveling of 868 fixed. Search for the same cloud detail below it in 925. The main 150 × 75 cloud patch shifts about 102 pixels right and 2.58 down with the original relative rotation. That puts the black center 2.58 pixels higher against this texture. Six overlapping areas give 2.08 to 3.26 pixels. The earlier [frame-centered test](JetTest.md#what-the-video-measures) gives 2.55 pixels for a slightly different crop. The alternative attitude rule gives a 2.80-pixel rise in the registered panorama.

**Allow the relative rotation to vary.** For both fits search −12° through +12° in 0.1° steps and 75–125 pixels right. One fit allows ±20 pixels vertical shift. The other requires zero vertical shift, so sideways motion and rotation must account for everything. In the main crop the [best cloud correlations](data/panorama-clouds.csv) are 0.800 with about four pixels up and 0.753 with zero rise. The free fit has an extra parameter. To check it, fit the upper strip and score the lower strip without refitting, then reverse them. Repeat with left and right. The free fit scores better in [three of four comparisons](data/panorama-holdout.csv). The right-to-left check favors zero rise by 0.006. The estimated amount depends on the chosen texture and roll. These tests share footage and do not supply a statistical significance level.

**A common tilt is a separate uncertainty.** Matching clouds can constrain how much the image rotates between frames, while leaving the absolute direction of up uncertain. Turning the entire reference by 1.52° in the appropriate direction would convert 99.39 pixels sideways and 2.64 up to horizontal motion. This quantifies the error required. It does not establish that the leveling was wrong by that amount.

## Does the black shape bend upward at 900?

A horizontal line through the early copies and the continuation of a sloping path answer different questions. Fit the original black center's height against its lateral position over the preceding 57 intervals, frames 811–868. Extend that slope from frame 868 over the measured lateral travel to frame 925. It accounts for 1.62 of the 2.64 pixels. The excess is about **1.02 pixels**. Varying the starting frame from 771 to 831 and the two leveling rules gives a [range of excesses](data/panorama-trends.csv) of 0.17–1.74 pixels. This does not date an abrupt change at frame 900.

The cloud deck is a moving, finite-distance reference. The [level-flight example](JetTest.md#how-much-is-parallax) gives 2.55 pixels of relative rise even while the sightline falls 0.69 pixel. It uses a heading chosen from the lateral displacement and assumed cloud geometry. The [full-duration fit](Straight.md) is a harder test and has larger limitations. Neither example identifies the source. The 8 [NM](README.md#terms-in-the-tests) reconstruction [prescribes a smooth elevation ramp](scripts/frame_timing.py) throughout. It supplies no independently predicted onset of an upward camera tilt at frame 900.

## Reproduce

Run `python3 scripts/panorama_plot.py` from the Claims folder with the [two local media inputs and dependencies](Reproduce.md). The [measurement script](scripts/panorama_rise.py) can also run separately. Both write into `out/`. The [saved native table](data/panorama-native.csv) uses the wider original centroid window from the straight-flight check. It avoids clipping the shape during frames 995–1001. The old and new centroid windows agree throughout the main rotation. The level and motion controls use the original cloud registration at five-frame anchors, interpolated between them.

For the montage, locate the moving tile by its apex, measure the dark connected component at gray ≤38 and repeat at ≤26. Measure the stripe by red excess. Subtract each row's median brightness in the search region for the aircraft symbol, then correlate with a circular ridge and three short spokes. Repeat with radii of 4 and 4.5 pixels. The detector uses horizontal proximity to locate the symbol and measures its height separately. The first graph uses the radius-4 result and centered medians. Compression, the overlaid line, blending, shape changes and scale limit precision. Extra digits are included to support reproduction.
