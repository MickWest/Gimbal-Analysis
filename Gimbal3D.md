**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Gimbal3D.md.html)**

# A new 3D reconstruction of the Gimbal encounter

The [Navy’s Gimbal recording](Studies/Katana/PROVENANCE.md) shows a bright shape against clouds as an F/A-18 turns. Could a camera following a distant aircraft produce the cloud motion we see? We built a new version of the scene to try it.

**Watch the two pictures on the right.** The Navy video is above, the simulation below. On the left the camera pulls back from the simulated view to reveal the two flight paths and the moving cloud bank.

<video controls playsinline preload="none" poster="Claims/data/gimbal-lab/WorldThermal.jpg" src="Claims/data/gimbal-lab/WorldThermal.mp4" aria-label="Thermal flyout from the look camera to both flight paths"></video>

[Watch the 34-second flyout](Claims/data/gimbal-lab/WorldThermal.mp4) · Blue marks the observing F/A-18, pink the trial target and gold the camera’s field of view. South is up in the flight insets. The jet symbol is enlarged.

**We rebuilt the flight and the graphics.** Instead of setting the F/A-18’s turn rate to match the clouds, we calculated its turn from the bank and speed readings and adjusted it against the azimuth display. We fitted two possible target flights. A new renderer looks through the same 3D clouds from the jet and from outside. The flyout follows a level right turn starting 50 nautical miles away along the line of sight.

**What matches perfectly?** The computed airspeed display matches our preferred reading in all 1,031 frames. The elevation reads −2° throughout both views. The speed digits were an input and the angle rounds to a whole degree.

**What differs?** At 172 sampled times the [five numerical readouts](GimbalInputs.md#which-numbers-on-the-screen-agree) agree together 139 times. Azimuth misses 14 times. Mach differs in 36 of 1,031 frames and altitude in 84, even with a 10 ft display offset. The horizon bars turn closely together, but only the Navy bars move vertically relative to the circle. The cloud panoramas end within a fraction of a pixel horizontally yet separate by 34 pixels partway through.

**Why it looks so close.** Cloud drift guided the pan. We fitted cloud density to 53 pictures. The flyout replays the measured motion of the target relative to its usual position and draws an ellipse based on its recorded shape. The result demonstrates a possible geometry. It cannot determine distance, identify the object or explain its rotation.

[What we changed](#what-changed-in-sitrec) · [How much we fitted](#five-or-seven-numbers) · [Measure the difference](#does-the-cloud-motion-match) · [Inputs and error tests](GimbalInputs.md) · [Reply to Yannick Peings](Claims/CloudArc.md)

## What changed in Sitrec?

There are two earlier comparisons. A [saved Sitrec Far setup](Claims/data/gimbal-lab/legacy.json) tells us which settings changed. [Mick West’s posted replay](https://www.metabunk.org/posts/360670/) supplies the old cloud pictures used below. We cannot establish that every setting in that movie was identical to the saved setup.

| | Earlier Far setup | Gimbal Lab in Sitrec 2.227.0 |
|---|---|---|
| F/A-18 | 351 kt true airspeed, starting heading 315° true. The “Match Clouds” option set turn rate. | 352–358 kt true. Start near 240° true and turn left to 175°. Integrate the bank-derived turn with a fitted sideways force. |
| Wind at the jet | 120 kt from 270° | 120.1 kt from 253.9° |
| Target | Start at 32 nautical miles (NM), follow the sightlines at 340 kt through the air. | Fit the target center to a level right turn. The movie uses 50 NM and 364 kt. The alternative uses 50 NM and 379 kt. |
| Camera | Smoothed azimuth series. Elevation rose from −2.010° to −1.985°. | Use horizontal cloud drift at fixed −2.45°, or derive both angles from the target. Use projected aircraft up for image orientation. |
| Clouds | Decorative sprites with tops set at 11,740 ft. The wind setting was 17 kt from 240°. | One volume of varying density, grouped around a 3,100 ft reference layer, moving at 28.72 kt from 293.89°. |

**How the observer turns.** The horizon arms give a bank estimate. At a given speed a steeper bank normally gives a faster turn. We smoothed the readings over 15 frames and integrated the rate, adding the wind to get motion over the ground. A tilted wing and positive angle of attack put the nose slightly off the direction of flight through the air. We account for that when converting the line of sight to azimuth relative to the nose. The modeled jet travels about 1.04 km west and 4.51 km south between the endpoints, at a fixed 25,000 ft.

Bank and speed alone gave a poor match to the azimuth readings at the chosen wind and heading. We allowed a small sideways force increasing from **0.38% to 2.12% of aircraft weight**. Without it, 79 of 172 readings fall inside a half degree. With it, 159 do in the fixed-depression test. All 172 fall within ±0.6°, a trial tolerance. A [smaller adjustment also works at ±0.6°](GimbalInputs.md#how-small-a-correction-works). We have no record of the actual control inputs.

**What the camera does.** The displayed azimuth sweeps from 54° left to 7° right as the jet turns. In the fixed-depression trial the view in the world changes from about 186° to 182° true. Most of that apparent 61° sweep is the nose turning beneath the sightline. The initial heading is a choice, so the bank’s position south of the jet is conditional.

The field stays 0.35° across. We project the aircraft’s up direction onto the image to set its rotation. Looking far off the nose makes this different from bank. At the start the bank is about −22.7° and image roll about −15.6°. We used no fitted roll corrections or changing zoom here. [A different leveling rule](Claims/Tilt.md#where-is-the-frame-at-20-seconds) changes the inferred panorama drop by nearly a factor of nine.

### Three ways to aim the same camera

1. **Cloud sweep** is the starting experiment. We inferred changes in bearing from horizontal cloud shifts at 166 five-frame intervals and interpolated the other 40 rates. We held depression at 2.45°. The target can wander relative to the center. This is the mode used to fit both candidate flights.
2. **Track target center** makes the camera look directly at the chosen aircraft. Its path now determines both bearing and depression. This removes real tracking offsets along with any measurement noise.
3. **Track + bumps**, used in the movies, adjusts the aim so the aircraft follows the target’s observed displacement from its median screen position in every frame. That puts the late jerk back into the whole picture. Subtracting the median offsets of −0.49 and −3.77 pixels leaves the mark about 3.81 pixels from the measured center. A change of shape can move the measured center. We cannot establish that the tracker lost lock.

## Five or seven numbers?

**Five or seven numbers describe the target flight at a specified starting range.** They are fitted across the clip. There are no seven waypoints. The observer, winds, field of view, orientation and cloud-derived camera sweep were held fixed in this step. Those choices and the cloud fit give the reconstruction much more freedom than the target count alone suggests.

| | Steady right turn in the movie | Variable right turn |
|---|---:|---:|
| Fitted numbers | 5 | 7 |
| Starting offsets from image center, right and down in pixels | +7.10, −7.36 | −5.02, −5.32 |
| Constant true airspeed | 364.45 kt | 378.59 kt |
| Air heading, first to last | 114.76° to 168.10° | 123.95° to 167.72° |
| Turn rate | 1.552°/s | 0.401–1.573°/s |
| Groundspeed, first to last | 418 to 370 kt | 426 to 384 kt |
| Bank implied by a coordinated turn | 27.38° | 8.06–28.60° |
| Level altitude calculated from the opening ray and range | 13,940 ft | 13,917 ft |
| Center error on 849 fitted pictures | 4.77 px | 2.31 px |
| Center error on 182 omitted pictures | 5.09 px | 4.58 px |
| Center error over all 1,031 pictures | 4.83 px | 2.85 px |

Errors here are root mean square distances in the 428-pixel image. The five numbers are the two initial offsets, speed, initial heading and turn rate. For the seven we replace heading and rate with the four coefficients of a cubic heading curve. Both flights use a constant [target wind](Claims/data/gimbal-lab/winds.csv) of about 65.5 kt from 257.4° at 50 NM. We minimized the squared error between projected and measured centers. Frames 400–500 and 850–930 were omitted from that step. These check interpolation within familiar footage.

**Why 50 NM?** We tried a range of initial distances along the sightline. At 49 and 50 NM the variable turn gives almost the same overall error, 2.84 and 2.85 pixels. For the steady turn 55 NM improves the overall error to 3.82 pixels but increases the error on the omitted pictures to 5.87. At 32 NM and 340 kt a height change of about 25 m allows a 3.14 pixel fit, versus 8.64 when level. Which distance works best depends on what motion we allow.

**A serious objection to this distance.** [Ryan Graves’s slide](Claims/Graves.md) places the observation within 10 NM beside a still matching frame 514. If that distance refers to this contact at that time, both 50 NM flights fail. We have no synchronized radar range tied to the filmed contact. The 8 NM level turn in the [alternatives table](Claims/data/gimbal-lab/targets.csv) tests a different flight from the [nearby climbing reversal](Claims/Tilt.md).

There is also an [appearance test](Claims/Range.md). For the steady turn, the difference in plan view between the air heading and the camera bearing changes from about 71° to 14°. If the nose follows the air velocity, that brings us much closer to looking straight at the exhaust. The recorded ellipse bypasses that physical question.

[Target parameters and alternatives](Claims/data/gimbal-lab/targets.csv) · [Refit both turns from a fresh start](Claims/data/gimbal-lab/refit.py) · [Target center measurements](Claims/data/straight-centroids.csv)

## How the clouds were made

<video controls playsinline preload="none" poster="Claims/data/gimbal-lab/WorldIDs.jpg" src="Claims/data/gimbal-lab/WorldIDs.mp4" aria-label="Same flyout with colored cloud regions"></video>

[Follow the colors](Claims/data/gimbal-lab/WorldIDs.mp4) · Pause as the camera lifts. Each color follows a modeled density region. Eight colors repeat across 371 regions. Regions that dominate no visible Look pixel contribute just 10% of their normal opacity in the inspection view. The bank gets an overhead contrast boost and the jet symbol is enlarged.

For each pixel the renderer traces a ray through 3D space and sums the cloud density along it. This optical depth sets the contrast of the pixel. It is a simplified infrared brightness model with no temperature calibration. Pulling back reveals the same bank in 3D. The two views use different contrast so you can see it from overhead. The colored regions are a way to follow the model through the turn. They tell us nothing about the identities of real clouds.

**What we fitted.** We used every twentieth picture through 1020, plus frame 1030. We masked the central object and instruments, smoothed across missing areas and downweighted the borders. Over 22 iterations we adjusted nonnegative densities on a 1,024 × 152 × 80 grid, with a preference for clumps in a low layer. We split each 650 m depth interval into five with assumed fine structure. The camera looks through 760 depth slices of the same field, spanning approximately 192–290 km downrange and 420–1,526 m in altitude. Those grid limits give the renderer room to work. No individual cloud distance was measured.

The gold rectangle at 235 km is a viewing aid. We use a 7/6 effective Earth radius to approximate atmospheric refraction. [Changing refraction and compensating with height](GimbalInputs.md#how-much-does-refraction-matter) gives a similar fit. The bank moves about 508 m east-southeast during the clip. It has no internal shear, growth or dissipation. The [weather search](GimbalInputs.md#why-this-bank-on-this-side-of-the-jet) motivated the trial height and wind. Multiple distributions of density can produce much the same view from a moving jet.

**What we drew over it.** We use each picture’s polarity, sky level and cloud contrast. The ellipse uses measured angle, area and aspect ratio, smoothed over five pictures for angle and 37 for size and shape. Turn it off to test the background. An early version also picked up the dark image border as cloud at successive bearings. [Masking the border](Claims/data/gimbal-lab/frame-1030.png) removed repeated stripes without changing the flights.

## Does the cloud motion match?

**It is close enough to look convincing in motion. The tracks still separate when measured.** All pixels below refer to the 428-pixel square crop. Frame 0 is the first Navy WMV picture, at 30,000/1,001 frames per second.

* **Across the whole picture.** The stitched Navy view travels 4,209.0 pixels horizontally. The steady turn with bumps gives 4,209.1. At frame 515 the difference reaches 34.0 pixels. Matching the endpoints hides that timing error. [Every fifth frame](Claims/data/gimbal-lab/travel.csv).
* **Over ten frames.** We tracked patches at the same starting screen positions in the two finished movie panes. In the 294 pairs with correlations of at least 0.95 in both panes, the median difference between displacement vectors was 1.53 pixels. These are overlapping samples with similar local texture, and a patch need not represent the same material in each pane. [Selection and failed matches](GimbalInputs.md#check-the-finished-movie).
* **Up and down.** At 20 seconds the simulated panorama falls 2.62 pixels farther than the video in the movie setup. Fixed depression falls 6.04 pixels short. The table below compares all three ways to aim.

### Does the cloud edge rise behind the object?

A cloud top has no sharp outline here. We measured the vertical gap from the target center to a brightness boundary interpolated from two strips beside it. We used 80% of the change from sky brightness to typical lower-cloud brightness in each pane.

![Gap to a visible cloud boundary and the changing offset of the Navy horizon bars](Claims/data/gimbal-lab/gaps.png)

**In the flyout setup the apparent boundary stays below the target center in all 207 samples in both panes.** The closest approaches are 11.5 pixels in the Navy view and 8.6 in the model. The lower edge of the shape can reach the boundary sooner. Median gaps are 29.2 pixels in the recording and 28.0 in the flyout. The median absolute difference between paired gaps is 2.35 pixels.

Two comparisons show where the agreement breaks down.

* **They sometimes move in opposite directions.** Over the eleven samples from frame 870 to 920 a fitted line through the Navy gaps falls by 9.3 pixels. The simulated gap grows by 1.9. All six definitions of the edge give opposite trends in this interval. This is a local check during the horizon-bar change. It does not establish a trend for the whole clip.
* **The edge depends on visibility.** With a fainter threshold and wider spacing the boundary reaches or passes the center 25 times in the Navy pane and twice in the model. Faint shading and display marks can affect that result. The actual cloud tops and the far edge of the bank remain unknown. [How we measured the gap](GimbalInputs.md#check-the-finished-movie).

**The lower plot shows a separate mismatch.** The modeled bars turn with the estimated bank, within 0.135° RMS of a second measurement. The video line also moves 2.20 pixels down relative to the circle from frame 867 to 924, marked by the dots. The modeled line stays centered. [What that could mean for the observer](GimbalInputs.md#what-happened-to-the-horizon-bars).

### Follow one cloud

Imagine drawing a line between the ends of a cloud track. Its angle gives the **direction**. How far the track bows away from that line measures **curvature**. Rotating a whole picture changes the first without changing the second. A change in where the camera points can affect both.

We followed 31-pixel patches across a 144-pixel span in a rescaled, bank-stabilized crop, then restored the image rotation for the measurements. We tried 76 starts at 19 times and four heights. The Navy image gave 49 usable tracks. We grouped them by the displayed starting azimuth. The earlier comparison uses [West’s posted simulation](https://www.metabunk.org/posts/360670/), which has skipped pictures. We compared by starting azimuth because the frame numbers differ. The new one uses the fixed-depression cloud sweep. Values below are group medians of the fitted upward bow per 100 pixels of travel.

| Starting left | Navy video | Earlier simulation | 3D bank |
|---|---:|---:|---:|
| 54° | 0.24 | 0.62 | 0.59 |
| 53° | 0.34 | 0.78 | 0.54 |
| 52° | 0.83 | 0.47 | 0.41 |
| 51° | 0.51 | 0.10 | 0.18 |

Across [all nine groups from 54° to 46° left](Claims/data/gimbal-lab/opening-groups.csv), the median absolute direction difference falls from **1.09° to 0.38°**. Using only the 49 common starts for the new comparison gives 0.39°. Bow error falls from 0.29 to 0.20 pixels per 100. At 50° and 47° left only one Navy track survived in each group. These small, overlapping samples are sensitive to which textures the tracker can follow. A degree of track direction on the screen is a different quantity from a degree of camera elevation.

**Can turning the image or pointing lower help?** Rotating the old picture 1° counterclockwise brings the typical direction error down to 0.20° while leaving the bow unchanged. We chose that angle after seeing the discrepancy. The old replay is also closer in curvature than the new one in four of nine groups. This angle test alone cannot distinguish rotation from a change in elevation.

Pointing down lifts clouds in the frame. If most of the lift comes late, the line joining the endpoints moves closer to the arch in the middle. In a [test on the old 54° group](Claims/data/gimbal-lab/tilt.csv) we added about 0.0025° down per crossing. Equal progress through the crossing gave a bow of 0.63. Concentrating the movement late gave 0.19 and early gave 1.07. We rotated already tracked rays using a representative 20° screen orientation. The test restarts for each crossing. It illustrates timing, without specifying one continuous camera path.

**What about the same movie as the gap test?** We repeated the tracking on both panes of the steady-turn flyout. At 54° left the medians are close, 0.46 for the Navy pane and 0.49 for the model. At 53° they are 0.25 and 0.53. At 46° they even bend in opposite directions, −0.33 and +0.22. The movie is a rescaled, compressed copy. Changing which starts survive also changes the medians, including the Navy result. These small bends are sensitive to measurement choices. [All 76 starts](Claims/data/gimbal-lab/pane-arcs.csv) · [Tracking code](Claims/data/gimbal-lab/pane_arcs.py).

A **panorama** asks where successive frame centers land after aligning cloud texture. If a cloud moves down in the picture, you slide that picture **up** to put the cloud back. The signs matter. So does the choice of up. [At the very same frame 600](Claims/Tilt.md#where-is-the-frame-at-20-seconds), adding bank and pitch gives a drop of 0.353°. Projecting aircraft up into the image gives 0.041°. We use the latter in this comparison. [How to test that choice](Claims/Leveling.md).

## What changes when the camera follows the plane?

![Two charts of frame center drop. The steady turn passes below the recording and ends too low. The variable turn misses some of the middle dip.](Claims/data/gimbal-lab/drops.png)

*We rendered the cloud field again for each pointing rule, matched cloud patches between pictures 5, 10 and 15 frames apart and rebuilt each panorama with the same leveling rule. The vertical scale is enlarged. [All 207 samples](Claims/data/gimbal-lab/drops.csv) · [Plot script](Claims/data/gimbal-lab/plot.py) · [Original measurements](Claims/data/orientation_paths.csv).*

| Pointing and candidate | Drop at frame 600 | Drop at frame 1030 | Panorama error over the clip | Local motion error |
|---|---:|---:|---:|---:|
| Navy recording | 50.35 | 42.20 | — | — |
| Cloud sweep, fixed 2.45° | 44.32 | 41.04 | 3.38 | 2.11 |
| Track center, steady turn | 52.30 | 49.20 | 5.62 | 2.77 |
| Track + bumps, steady turn | 52.98 | 49.82 | 6.34 | 1.82 |
| Track center, variable turn | 45.67 | 40.06 | 2.91 | 2.79 |
| Track + bumps, variable turn | 46.63 | 40.85 | 2.65 | 1.81 |

All figures are pixels at the 428-pixel crop scale. Differences in the text use the unrounded measurements. Errors are root mean square. The panorama column compares accumulated vertical displacement against the Navy panorama. The last column compares the predicted two-dimensional motion of cloud material along 8,179 matched rays with short shifts in the recording. A small persistent error can accumulate even when the short shifts agree well.

**Following the variable turn** changes depression from 2.44691° to 2.44799° by frame 600. That tiny increase helps. The shortfall falls from 6.04 to 4.69 pixels. The steady turn initially closes faster, passes the recording by 1.95 pixels at frame 600 and ends 7.00 pixels too low.

**Both exact tracks miss a reversal.** From frame 995 to 1005 the [signed horizontal travel in the leveled panorama](Claims/data/gimbal-lab/travel.csv) changes by −4.80 pixels in the video. Exact tracking gives +9.27 for the steady turn and +9.74 for the variable turn. Replaying measured target offsets gives −6.34 and −6.00 respectively. The [measured target center](Claims/data/straight-centroids.csv) moves 16.24 pixels left in this interval. Feeding that motion back into where the camera looks restores the reversal. Its cause is still open.

**Does the wind help?** In the steady turn with bumps, setting only cloud wind to zero raises the local error from 1.80 to 2.25 pixels on the 8,011 patches scored in both runs. This small test holds the fitted density and the flight fixed. A different bank could favor a different wind.

## Try the comparison

In a custom [Sitrec](https://www.metabunk.org/sitrec/) scene, save any open work, then choose **Physics → Scenarios → Gimbal Analysis → Open Gimbal Lab**. [Sitrec 2.227.0 and its controls](https://github.com/MickWest/Sitrec2/tree/2.227.0/src/gimbalLab) are the reference for this page.

1. Start with **Video**, **3D volume**, **Cloud sweep** and **Clouds only** for the target mark. Turn off ATFLIR. Watch the first few crossings. Pause near frame 600.
2. Keep the clouds fixed and switch the target between the two 50 NM turns. Compare **Track target center** with **Track + bumps**. Scrub through the last second.
3. Select **50 NM · steady turn** and **Track + bumps** for the wind test. Under **Wind · from true north**, set **Cloud wind · kt** to zero. Watch the patch count. The live score uses all available patches in each run. [The check script](Claims/data/gimbal-lab/check.mjs) limits both to their common set.
4. To reproduce the movie, **Reset** first. This restores the variable turn and cloud sweep. Now select **50 NM · steady turn**, **Track + bumps**, **Recorded ellipse**, **ATFLIR On**, **3D volume** and **World → Play flyout**. Toggle **Cloud IDs** to follow the regions.

[What the display gets right and wrong](GimbalInputs.md) · [Repeat the measurements](GimbalInputs.md#repeat-the-checks) · [Yannick Peings’s objection](Claims/CloudArc.md) · [Marik von Rennenkampff’s panorama argument](Claims/Tilt.md)

**What would make this a stronger test?** Use independent calibration of display timing and image rotation. Omit whole intervals from both pointing and density fitting. Give fixed and changing depression the same opportunity to fit the bank elsewhere. Compare the early bend, patch rotation, middle dip, late reversal and edge together on the omitted frames, with target offsets disabled. The pictures alone have yet to select a unique solution.

*December 24, 2026 · Sitrec 2.227.0 · Internal checks and AI-assisted review. No independent human replication. [Sources and review](Verification.md).*
