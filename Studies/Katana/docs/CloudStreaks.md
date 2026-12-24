**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/docs/CloudStreaks.md.html)**

[Gimbal Katana](../README.md) / [How to repeat the tests](VERIFY.md#cloud-streaks-and-motion)

# Why does the Katana appear to drop?

**Watch the first few seconds.** In all three panels the same cloud patches slide past the target. The left panel turns each picture about 9° farther than the middle one at the start. That puts some of the sideways travel into the vertical direction. By frame 495, **89% of the eventual difference** between those two paths is already there.

[![Three equal-scale panoramas with the start at right. The left path ends substantially lower than the other two.](../figures/three-methods.png)](../../../Media/README.md#three-ways-to-level-the-panorama)

[Three ways to level the panorama](../../../Media/README.md#three-ways-to-level-the-panorama). The solid line shows the measured direction of the cloud bands after turning each picture. The dashed line is horizontal. The dots below trace **frame centers** from right to left. The movie uses every fifth frame at twice normal speed, with increased contrast. Both panorama axes use the same scale.

https://github.com/user-attachments/assets/4a42d924-1ca8-4ece-9df6-f648a9c153eb

[The formulas](#which-formula-is-which) · [Original pixels](#what-is-a-cloud-streak) · [Tracked motion](#which-way-do-the-patches-move) · [Rotation](#is-there-a-rotation-component) · [Late rise](#what-about-the-upturn-at-the-end)

I kept [8,179 cloud matches](../results/matches.csv) across 207 frames and changed the rule for turning each picture before refitting its position.

| What defines horizontal? | End below start | Apparent drop | RMS mismatch between patches |
|---|---:|---:|---:|
| Bank plus pitch, following Zaine M.’s proposal | 441.70 px | **0.361°** | 1.48 px |
| Projected aircraft up, Logicbear’s Human Horizon | 42.20 px | **0.035°** | 1.46 px |
| The cloud streaks in that picture | 84.49 px | **0.069°** | 2.59 px |

These are [first-to-last changes](../results/streaks.json) relative to the registered clouds, using an [assumed scale](../PROVENANCE.md#s3--the-statements-tested) of 0.35° across 428 pixels. The [bend away from a straight line between the endpoints](../README.md#k1--how-much-does-the-path-bend) is a separate measurement.

For example, from frame 0 to 5 the middle panorama steps **33.33 pixels left and 0.72 down**. Turning that step by the additional angle used on the left adds about **5.35 pixels down**. The actual left-hand step goes 6.06 pixels down. Over the full recording this [sideways contribution](Rotation.md#why-the-downward-movement-changes-so-much) accounts for 400.09 pixels of the 399.50-pixel difference. That explains why the large drop appears. To decide which way was really level, we need another reference.

## Which formula is which?

[Zaine M. questioned](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/#post-358429) how elevation enters the correction and whether it also works on GoFast. That’s a useful test of any proposed display rule. My implementation of [his procedure](../PROVENANCE.md#s3--the-statements-tested) takes the full bank B and adds a pitch term, `B + atan(tan P × sin A)`, where A is azimuth and P is assumed pitch.

Try looking horizontally out the side of an aircraft with zero pitch. A roll about its nose then turns the aircraft’s up direction partly *along* your line of sight. In a view aligned to the projected aircraft vertical, it produces zero image roll at 90° off the nose. The additive rule still gives the full bank. **That’s the geometric disagreement.** A display could impose its own rotation, so the geometry alone cannot tell us which image the crew saw.

[Logicbear described the pilot’s view in August 2022](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276183). Turn left or right in the wing plane, then look up or down without tilting your head sideways. The resulting vertical is [aircraft up projected perpendicular to the sightline](../work/rotation/NOTES.md#the-two-predictions). The [short vector version appeared in the same discussion](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276445). Projected up here implements that earlier geometry. The older [“Sin Cos” approximation](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/#post-358424), `B cos A + P sin A`, is a separate formula. It omits the explicit elevation term.

**Which simple formula gives the large drop?** Keeping the full bank gives 0.361°. With the same assumed pitch, [Sin Cos gives just 0.027°](../results/streaks.json). Its predicted direction differs from projected up by only 0.17° RMS here. Testing an approximation on GoFast, with a different look angle, would not by itself establish which rule the display uses in Gimbal.

This also matters when modeling the derotation of the Gimbal image. The desired orientation of the displayed horizon is an input to that model. These panoramas cannot identify the pod’s mechanical rotation or explain the rotating target shape on their own.

## What is a cloud streak?

It’s an elongated light or dark band visible in **one frame**. You can see it without stacking frames. Its appearance may include real cloud structure, perspective, motion blur and image processing.

![Two frames showing the 321 by 108 pixel region used for the streak measurement](../figures/cloud-window.png)

![Frame 50 enlarged four times, first unmarked and then with arrows pointing to two dark cloud bands](../figures/cloud-50.png)

[See frame 500 after the polarity change, with and without pointers](../figures/cloud-500.png). Each 4 × 4 block is one decoded pixel. I picked the arrows by eye. The [calculation](../work/rotation/NOTES.md#measure-streaks-in-one-frame-at-a-time) estimates the direction along the bands, perpendicular to the strongest pattern of brightness change across the masked region. It never sees the arrows or a neighboring frame.

At frame 0 the streaks slope **15.50°** clockwise from image right. The predicted slopes are **25.67°** for bank plus pitch and **16.51°** for projected up. If the bands tend to run parallel to the horizon in the image, the second prediction is much closer here.

| Sampled frames | Streak vs. bank plus pitch, RMS | Streak vs. projected up, RMS | Projected up closer |
|---|---:|---:|---:|
| 0–495 | 7.44° | 2.45° | 89 of 100 |
| 500–1030 | 1.97° | 2.04° | 35 of 107 |

A simpler [pixel test](../results/streaks.csv) checks whether two points 16 pixels apart have more similar brightness along one proposed direction. Projected up wins in 91 of the first 100 pictures. Later, the mean absolute differences are almost identical, 5.21 versus 5.22 gray levels. Adjacent pictures share much of the same scene. These counts describe the video and cannot be treated as independent observations.

Leveling directly on the streaks makes their average direction horizontal by construction. It also passes the fluctuations in texture into the panorama. Changing the spatial smoothing gives drops of **0.040° to 0.103°**. Smoothing the directions over time gives **0.071°** and brings the patch mismatch down to 1.54 pixels. [All these fits](../results/streaks.json) are sensitivity checks.

## Which way do the patches move?

Now follow individual features through time. In each of the 1,031 frames I selected patches, found them up to five frames earlier and five later, then tracked back to check each match. This gives a short arrow for each feature, usually spanning a third of a second. I fitted translation and rotation together and evaluated the resulting motion at the center of the cloud region.

[![Frame 50 with small turquoise motion arrows and the three predicted horizons over the measured streak direction](../figures/cloud-tracking.png)](../../../Media/README.md#tracking-the-clouds)

[Tracking the clouds](../../../Media/README.md#tracking-the-clouds) ([YouTube](https://www.youtube.com/watch?v=FvfvN18iMfc)). Turquoise arrows show local motion over the listed frames. The yellow dots show the streak direction in the current picture. Orange marks bank plus pitch, violet dashes mark projected up and pink diamonds mark Sin Cos. The guides share an arbitrary pivot so you can compare slopes. Look for the early disagreement at **0:03**, the different directions across the picture at **0:37** and the brief reversal at **0:48**. The time at the top of the video is the original recording time.

<details>
<summary>How the arrows were made and how to reproduce the video</summary>

The video shows a 3.5× enlargement of the original frames with contrast increased. To keep the arrows easy to follow, I linked patches five frames apart and interpolated the marker positions between links. For each displayed arrow I tracked the patch at that position directly to both ends of the time window, applying the same return and median checks as in the [motion analysis](../work/cloud-motion/NOTES.md#measuring-each-frame). I drew up to 18 arrows per frame and omitted displacements below one pixel. Arrow length is fixed. The angle is an average over the window and can differ from the next frame’s motion, especially at the reversal.

The readout uses the separate fit to **all** retained patches. Its speed and direction refer to the center of the cloud region. Positive turn is clockwise. After [setup](VERIFY.md#from-the-video), run `python3 scripts/feature_movie.py` from the study folder with FFmpeg and libx264. Use `--fresh` to read the rebuilt tracking tables in `out/` after [the motion analysis](VERIFY.md#cloud-streaks-and-motion). The [script](../scripts/feature_movie.py) writes the movie, still and [arrow coordinates](../results/feature-arrows.csv) to `out/`.

</details>

### How horizontal are the clouds after leveling?

[![The same patches in frame 50 after two different rotations. The streaks and motion arrows come closer to horizontal on the right.](../figures/leveled-clouds.png)](../../../Media/README.md#two-views-of-the-leveled-clouds)

[Two views of the leveled clouds](../../../Media/README.md#two-views-of-the-leveled-clouds) ([YouTube](https://www.youtube.com/watch?v=C92mGCOja7I)). The white dashes mark horizontal in each view. The yellow dots show the direction of the cloud bands. The turquoise arrows follow the same patches on both sides. At **frame 50** the motion slopes up to the right by **10.6°** with bank plus pitch and **1.0°** with projected up. By frame 920 the two views look much alike.

Over the first 500 frames the RMS angles from horizontal are **7.42° vs. 2.49°** for the streaks and **8.24° vs. 1.01°** for the fitted motion. This comparison uses every frame. The opening streak table above uses every fifth frame. The clouds give us a way to compare the two rotations without establishing where the true horizon lies.

<details>
<summary>Why turning a motion arrow can give a different answer</summary>

The movie rotates each image about the same point at (317.5, 241.5) in the original pixels, then enlarges both views 2.54× with the same contrast. I rotated each end of each track by the correction for **that endpoint’s frame**, then took the difference. That includes the motion due to the changing rotation itself. Both panels omit an arrow if its displacement in either view is under one native pixel. The motion readout uses a separate fit to all the accepted tracks, evaluated at the transformed center of the cloud region.

For example, at frame 920 simply turning the original motion vector would give +0.03° on the left. The patch positions in the leveled images give +2.52° over frames 915–925. The [per-frame table](../results/leveled-motion.csv) gives both calculations. The streak is measured within one frame, so rotating that line directly is sufficient. Positive angles run clockwise from the right. Arrow lengths are fixed.

After [setup](VERIFY.md#from-the-video), run `python3 scripts/leveled_movie.py` with FFmpeg and libx264. The [script](../scripts/leveled_movie.py) uses the saved measurements by default. For a full rebuild, use `--fresh` after running the motion analysis and `python3 scripts/feature_movie.py --fresh`. Outputs go to `out/`.

</details>

### How do the directions compare in the original frames?

![Motion and streaks compared with both leveling rules, with fitted turn and horizontal and vertical velocity below](../figures/cloud-motion.png)

At **frame 50**, the streaks run at **16.97°** and the patches move at **18.21°**. Projected up predicts a horizontal line at **19.21°** in the raw image. Bank plus pitch predicts **28.88°**. Here is the comparison over the recording.

| Central frames | Median absolute angle between motion and bank plus pitch | Motion and projected up | Motion and streaks |
|---|---:|---:|---:|
| 0–499 | 8.08° | 0.85° | 1.47° |
| 500–1030 | 2.07° | 1.03° | 1.59° |
| Last 131 only, 900–1030 | 2.35° | 2.49° | 3.12° |
| All 1,031 | 4.96° | 0.89° | 1.55° |

The graph preserves the direction of travel. The table measures the smaller angle to a line, so left or right along the same line counts as parallel. In the first 500 frames the corresponding RMS differences are **8.24°, 0.99° and 2.79°**. The early preference also holds when [fitting each side separately](../results/spatial_check.json) and when [reusing two earlier trackers](../results/motion_check.json).

The older Sin Cos rule is competitive here too. Its [median absolute difference from the tracked motion](../results/local_motion.json) is 0.74°, compared with 0.89° for projected up. Against [single-frame streaks](../results/streaks.json) the RMS errors are 2.27° and 2.25° respectively. The data favor a reduced bank contribution early. They do little to distinguish these two versions.

**The short reversal is real in the image.** All 610 retained tracks in the overlapping windows centered on frames 998–1005 move left. Even before the final screening, [757 of 775 candidates](../results/local_tracks.csv) move left in those windows. At frame 1000 the ten-frame displacement is only 7.98 pixels. Its direction is 164° with this window and 104° with a fourteen-frame window. The direction becomes sensitive to timing as the motion slows and changes sign. This is a reversal of background motion on the display. It cannot establish a reversal of the target in space.

[Per-frame directions and velocities](../results/local_motion.csv) · [Individual track coordinates](../results/local_tracks.csv) · [Summaries](../results/local_motion.json) · [How to reproduce the fits](../work/cloud-motion/NOTES.md)

### Is there a rotation component?

![Cloud vectors and vertical displacements at frames 840 and 920, with and without screening](../figures/local-tracks.png)

At **840** a cluster on the right barely moves while most patches travel about 22 pixels. Including that cluster changes the fitted turn from **+0.49° to −2.87°**. At **920** the patches on the left move farther down than those on the right even after screening. The fit gives **−1.80°** over ten frames. Positive is clockwise.

Allowing a turn improves the prediction of nearby tracks, reducing the RMS error from **2.05 to 1.87 pixels**. But fit one side of the image and predict the other, and the error goes from **2.71 to 2.73 pixels**. [Test results](../results/spatial_check.json). Local differences in speed or shear can imitate a turn. The fitted turn describes the moving texture. Several combinations of camera roll and scene motion could produce it.

**Why stop at three panoramas?** The motion comes from the same moving background used to build the panorama. If I define horizontal by that motion, I remove much of its vertical component by construction. A nearly level result would tell us very little about camera tilt.

## How much weight can we put on the agreement?

- **Pitch and angle of attack differ.** The original fit takes `3.6° / cos B` as the elevation of the nose. Holding pitch at 3.6° gives 0.0195° down. Treating the expression as angle of attack instead and changing the bank and azimuth conventions gives [−0.0009° to +0.0473°](../work/cloud-motion/Pitch.md). A common 0.574° clockwise turn also levels the projected endpoints. These examples show why the small residual is hard to distinguish from zero. They give no statistical error bar.
- **Motion blur can pull the streaks toward the motion.** In the opening sample I turned each recorded texture to that frame’s bank-plus-pitch prediction (28.49° on average), then added up to 12.6 pixels of blur along the measured motion. The mean still read 27.16°, far from the observed 17.28°. [Weaker synthetic texture moved farther](../work/cloud-motion/Texture.md). We don’t know the unblurred scene.
- **The clouds could slope.** Allowing their apparent slope to vary linearly with azimuth narrows the RMS difference between the two fits to [0.22°](../work/cloud-motion/Texture.md#what-if-the-clouds-slope). Bank plus pitch then needs about 11° of change across the sweep. An independent horizon in the same display mode during an off-axis banked sweep would be far more decisive.

## What about the upturn at the end?

A mark drawn above the clouds, the dark target patch and the frame center can all move differently. I measured the centroid of the dark patch against the registered cloud texture, using [three brightness thresholds](Sensitivity.md#center-or-target). This avoids picking a faint edge by eye.

From **frame 820 to 940**, the patch rises **4.33–4.63 pixels** against the clouds with the two aircraft rules. The frame center rises 4.33–4.41 pixels. There is a small relative rise in that interval. From **frame 975 to 995**, the center drops **5.27–5.41 pixels** while the patch drops only **0.21–0.43 pixel**. [All three paths and thresholds](../results/streaks.json) are under `late_down_px`. The centroid can shift as the shape changes. A line drawn along the visible cloud tops can also sample different clouds as the view sweeps.

So the downward sweep in [Marik’s argument](../PROVENANCE.md#s3--the-statements-tested) has a concrete explanation. Most of its size depends on the assumed rotation early in the video, where both the observed bands and the tracked motion line up better with projected up. The small late rise against the clouds survives both aircraft rules. Neither observation fixes the change in elevation relative to Earth. [Approaching lower clouds can change their own elevation](Interpretation.md#which-sign-applies-here). The panorama alone cannot select a 6–8 nautical mile path or exclude a distant jet.
