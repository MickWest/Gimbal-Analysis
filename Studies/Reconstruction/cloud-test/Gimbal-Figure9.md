**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/cloud-test/Gimbal-Figure9.md.html)**

# Does the rise in Gimbal Figure 9 identify a vertical U-turn?

This comparison uses the [Navy recording](https://www.dvidshub.net/video/956955/gimbal-uap) and the published program to test whether apparent vertical motion distinguishes two modeled paths.

## Short answer

**There is a real rise relative to the clouds during a period of low modeled airspeed. The timing supports a broad overlap. It does not establish a sudden climb at frame 880 or favor the 8 NM path over the paper’s 30 NM example.**

![Two plots of the measured rise against the two coincident predictions. Both tracks rise 7.05 pixels with fixed directions, or 23.79 pixels for one example of moving clouds.](figures/figure9.png)

*The orange dashes sit on the blue line. Both curves were computed separately. The left panel isolates the angular change in the model. The right adds a finite cloud layer and observer movement. The layer is an example, with no claim that it represents the weather that night. [Vector PDF](figures/figure9.pdf).*

There is a direct way to check the range claim. Run both paths from the paper, put the same clouds behind them, and ask how far the object should move above the clouds. The two predictions coincide. During the four seconds shown in Figure 9, the nearby object climbs **79 feet** in the model. The distant object stays at **18,700 feet**. Both occupy exactly the same viewing directions from the F/A-18.

In the recording, the center of the dark infrared patch rises **4.56 pixels** relative to matched cloud texture. Its separation from the green line drawn on Figure 9 increases by **6.71 pixels** in source-image units. Those two numbers measure different things. The second comes close to the **7.05 pixels** implied by the authors’ chosen viewing angles if cloud directions stay fixed. That agreement is equally available to both published paths.

[Figure 9 in the paper](https://arxiv.org/pdf/2306.08773v2#page=15) · [Original Python program](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py) · [25 comparison samples](results/figure9.csv) · [Numerical checks](results/checks.json) · [How to reproduce the analysis](#reproduction)

## What can the measurements establish?

| Proposed inference | What can be checked |
|---|---|
| The patch is higher relative to the clouds toward the end. | Supported for the three selected frames. The magnitude depends on the cloud reference. |
| There is an identifiable jump at about frame 880. | A rise extends across the interval. A straight trend describes the measured texture offsets better than a single abrupt step. A small additional transient is possible. |
| The modeled object slows below 50 knots during the long image rotation. | Supported for the default nearby path. Figure 7 plots the horizontal component of airspeed. |
| The object reverses at that exact instant. | The speed average, directional changes and visible rotation have different definitions and timings. No synchronized radar time is available in this comparison. |
| The rise directly demonstrates the nearby vertical maneuver and favors it over 30 NM. | The authors’ nearby and distant examples give the same angular track, including the rise. |
| An extraordinary propulsion system follows. | That inference requires independent evidence for the range, physical path, velocity and nature of the infrared image. The timing comparison supplies none of these by itself. |

The distinction is also present in the paper. [Pages 12–13](https://arxiv.org/pdf/2306.08773v2#page=12) describe the altitude change as uncertain and say that the visual effect “may be evidence” for the proposed maneuver. The [paper’s conclusion](https://arxiv.org/pdf/2306.08773v2#page=20) argues for anomalous motion on the basis of several considerations together. The test here addresses what the vertical image motion and its timing can establish.

## 1. What the authors’ program actually predicts

The camera records a direction to the infrared source. A position along that direction additionally requires a distance. For example, imagine placing two small lights on the same straight line out from the camera. If one is four times farther away, the two still occupy the same image position. Their physical heights may be very different.

For camera position **C**, a unit viewing direction **u** and range **r**, the target position is

```text
T = C + r u
u = (sin A cos E, cos A cos E, sin E)
```

Here A is bearing in the horizontal plane and E is elevation, positive upward. Normalizing the vector T − C returns u for any positive r. If the target stays on that ray, changing r also leaves the angle between the target and any particular cloud unchanged.

[Section III.B, page 8](https://arxiv.org/pdf/2306.08773v2#page=8) explains how the authors obtain these directions. They use the apparent horizontal cloud sweep to adjust azimuth. The displayed elevation remains at about −2° with insufficient precision to read a small change directly. They therefore use the apparent lowering of the cloud line to choose a gradual elevation increase of about 0.05° over the recording. The [program sets that trend](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L148-L162) before either target path is constructed.

```python
El = np.arange(-2., -1.95, 0.05/104)
```

The 104 entries run from −2.00000° to approximately −1.95048°. Every 120-frame interval in this sequence gains the same 0.005769°. There is no special change of angular rate at frame 880. Actual altitude can still have a changing rate because range changes too.

### The two runs

I ran the [original code and data](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f) with the default settings, then changed only `path_type` from `const_head` to `const_alt` in a temporary copy. Both use the same F/A-18 trajectory at 25,000 ft, 120 kt wind from 35° left of the initial heading, 0.35° field of view and cloud-adjusted horizontal directions.

- **Nearby path, [Figure 6](https://arxiv.org/pdf/2306.08773v2#page=13).** Start at 8 NM and find ranges that put the target on a straight ground line 15° off the wind axis. As the line of sight sweeps across this line, the modeled target slows, reverses and climbs.
- **Distant path, [Figure A7](https://arxiv.org/pdf/2306.08773v2#page=27).** Hold the altitude at 18,700 ft and find the corresponding distance on each ray. This gives about 29.71 NM initially. The authors describe its changing airspeed and direction on [page 16](https://arxiv.org/pdf/2306.08773v2#page=16). A separate test of straight, constant-speed jets appears below.

| Quantity | 8 NM example | Approximately 30 NM example |
|---|---:|---:|
| Slant range at 821 | 7.5987 NM | 30.3065 NM |
| Slant range at 941 | 7.2399 NM | 30.3965 NM |
| Height change, 821–941 | +79.01 ft | −0.12 ft from range rounding |
| Viewing elevation at 821 | −1.96058° | −1.96058° |
| Viewing elevation at 941 | −1.95481° | −1.95481° |
| Angular increase | +0.00577° | +0.00577° |
| Angular increase at 428 pixels per 0.35° | +7.05 px | +7.05 px |

The small distant height variation comes from searching a 0.001 NM range grid. It remains within 0.11 ft of the specified altitude at all plotted samples. The nearby run finishes at 6.93 NM, compared with 6.8 NM in the Figure 6 caption. The calculations use the actual program outputs.

As a check, I subtracted the aircraft position from each independently computed target position and normalized the two vectors. Their maximum cross-product magnitude was 2.8 × 10⁻¹⁶ over the 103 non-placeholder positions. The vectors also matched the same forward ray. After projecting and registering the clouds, the two predictions differed by less than 0.000001 pixel in either coordinate over all the shared tests. This is a geometric identity, independent of the particular cloud altitudes tested.

[Run both branches](authors.py) · [104 rows of positions and speeds](input/tracks.csv) · [Projection and checks](compare.py)

### Why a climb can take place with the camera angle held fixed

In the paper’s local flat geometry, let D be horizontal separation and h be target height relative to the fighter. Then h = D tan E. The fighter closes on a lower target. To remain at the same angle below the horizontal, that target has to climb.

```text
D at 821 = 7.59425 NM
D at 941 = 7.23569 NM
E at 821 = −1.960575°

Height change at fixed angle
= (7.23569 − 7.59425) × tan(−1.960575°) × 6076.12
= +74.58 ft

Height change with the programmed angle = +79.01 ft
Difference from changing the angle       =  +4.43 ft
```

Holding the horizontal coordinates fixed isolates the effect of the angle. About 94% of the modeled climb in these four seconds would still occur with a constant viewing elevation. This calculation does not assert that the target climbed or that the camera remained at a fixed angle. It explains why the amount of climb alone is a poor predictor of a visible upward movement.

## 2. What moves in the recording?

The infrared patch, the reticle, the corners of the rotated images, an edge in the cloud layer and individual patches of cloud texture are distinct reference points.

The upper edges of the stitched frames bend as a result of the image placements and rotations. They cannot independently establish the target’s height or identify the frames of a maneuver.

I compared the three printed panels of [Figure 9](https://arxiv.org/pdf/2306.08773v2#page=15) with the [archived Navy recording](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/). For each panel I tested 31 adjacent frames, allowing an affine alignment and masking the guide lines and target during fitting. Sky detail and cloud brightness picked the same frames. The results can be inspected in [all 93 panel comparisons](input/panels.csv).

| Paper label | WMV index, starting at zero | Patch rise relative to tracked texture | Gap to green guide in source pixels |
|---|---:|---:|---:|
| 821 | 818 | 0.00 px | 71.14 px |
| 881 | 878 | +2.85 px | 76.29 px |
| 941 | 938 | +4.56 px | 77.85 px |

The separation from the green guide increases by **6.71 pixels**. The graphic uses a line drawn across a finished montage. Its position depends on how the panels were placed. The **4.56 pixels** come from matching cloud texture from image to image. A cloud edge can also change shape as different clouds come into view. Treating the two measurements as interchangeable would obscure the main uncertainty.

The registered frame center rises 3.68 pixels. The patch moves another 0.88 pixel within the leveled pictures. Thus much of the apparent rise is shared by the whole frame. The same effect can be visible in the display markings. The infrared patch also changes shape, which can shift its measured center.

**Sensitivity to frame selection.** Using WMV frames 820, 880 and 940 gives +4.39 pixels at brightness threshold 20. The direct image matches for Figure 9 give +4.56 pixels at the same threshold. Using two leveling methods and three intensity thresholds on the matched frames gives +4.35 to +4.61 pixels. That spread describes method choices. It is not a confidence interval. The three matches do not prove an exact frame offset for every other figure, the radar display or the full model clock.

### Is there a jump at frame 880?

I measured the patch every five frames, giving 25 samples across the four seconds. I fitted three simple descriptions by ordinary least squares. The change point was fixed at the central panel, label 881, the closest sample to 880. I did not search for the time that gave the best step.

| Description | RMS residual | Interpretation |
|---|---:|---|
| One abrupt step with constant levels before and after | 0.67 px | The change is spread over time. |
| Straight trend | 0.24 px | A gradual rise describes most of the movement. |
| Straight trend plus a step | 0.18 px | The extra fitted step is +0.62 px. |

The data allow some local structure. The additional parameter improves the fit modestly. The samples overlap and share registration errors, and the interval was chosen because it was already of interest. These residuals do not supply a statistical significance or identify a physical event. A discrete jump of the entire observed amount at frame 880 is a poor description of the tracked texture result.

[Panel comparison algorithm](panels.py) · [Centroid extraction](measure.py) · [All measured positions and fits](results/figure9.csv) · [Trend coefficients](results/checks.json)

## 3. How much rise should we see against the clouds?

The [published program](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L137-L162) uses the cloud sweep to constrain the viewing angles. It supplies no three-dimensional coordinates, heights or wind history for the individual cloud features. A prediction for their image motion therefore needs extra assumptions. I used identical assumptions in both runs and varied them to see which conclusions depended on them.

A useful small-angle approximation is

```text
change of gap above the cloud ≈ change of target elevation − change of cloud elevation
```

For example, when the observer moves toward a lower cloud, its apparent direction will often move down. Even a target held at constant elevation can then appear to rise relative to that cloud. A cloud layer can be perfectly flat and still have this effect. The calculations below use the full camera projection.

### Two kinds of reference

**Fixed directions.** Keep the directions to background features constant as the observer moves. This isolates the angle imposed by the reconstruction and approximates a reference at effectively infinite distance. At the assumed scale, the calculation is 12 elevation increments × (0.05° / 104) × (428 px / 0.35°) = 7.055 px. The full projected and registered result is 7.054 px. A stationary cloud at a finite distance would still exhibit parallax.

**Moving cloud features.** Start at each real cloud match in the recording. Follow its viewing ray to a specified layer, move that point with a chosen wind and project it into the next camera view. Repeat the same registration used on the video. This predicts how far the target should move *relative to tracked cloud texture*, conditional on that layer, the camera assumptions and the modeled target ray.

The main finite example uses a 15,000 ft layer moving at 17 kt from 65° left of the initial aircraft heading. These are illustrative choices. The cloud wind is 30° left of the aircraft wind, a configuration inspired by the Gimbal simulator. In this example the clouds lie below both targets. Every cloud patch used in the projection is farther away than either target. There is no independent cloud-height measurement here. A curved layer calculation tests sensitivity to Earth curvature and the rotating local horizontal.

| Frames 821–941 | Near rise | Distant rise | Measured rise | RMS difference in vertical track |
|---|---:|---:|---:|---:|
| Fixed cloud directions | +7.05 px | +7.05 px | +4.56 px | 1.24 px |
| Curved 15,000 ft layer, 17 kt | +13.56 px | +13.56 px | +4.56 px | 5.01 px |
| Flat 15,000 ft layer, 17 kt | +23.79 px | +23.79 px | +4.56 px | 10.98 px |

The following samples show how the differences build up. Every prediction column applies to **both** published paths. All values are in pixels relative to the first panel.

| Paper frame | Video | Fixed directions | Curved layer | Flat layer |
|---|---:|---:|---:|---:|
| 821 | 0.00 | 0.00 | 0.00 | 0.00 |
| 841 | 0.83 | 1.18 | 2.25 | 3.96 |
| 861 | 1.42 | 2.35 | 4.51 | 7.93 |
| 881 | 2.85 | 3.53 | 6.77 | 11.89 |
| 901 | 3.80 | 4.70 | 9.04 | 15.87 |
| 921 | 4.29 | 5.88 | 11.30 | 19.84 |
| 941 | 4.56 | 7.05 | 13.56 | 23.79 |

The RMS column in the first table compares all 25 vertical positions after subtracting the value at frame 821 from each curve. No slope, amplitude or time offset was fitted. The same comparison in the horizontal direction gives −225.08 pixels measured, −191.99 with fixed directions, −235.71 with a curved layer and −249.81 with a flat layer. Negative means left.

The finite examples use median starting distances to matched patches of about 61 NM on the sphere and 46 NM on the plane during this interval. The difference in vertical motion is substantial because curvature changes both the distances to the clouds and the direction of the observer’s local horizontal.

### How robust is the comparison?

I tested cloud heights of 14,000, 15,000, 16,000 and 17,000 ft. At each height, the cloud wind was either zero, 17 kt from −65°, or 120 kt from −35° to move with the paper’s aircraft wind. Those 12 choices were repeated for flat and curved layers. They are sensitivity checks, with no probabilities assigned.

| Cloud geometry | Lowest rise tested | Highest rise tested | Difference between the two published paths |
|---|---:|---:|---:|
| Flat layers | +21.33 px | +35.27 px | Below 0.000001 px |
| Curved layers | +11.52 px | +21.90 px | Below 0.000001 px |

All of these examples predict more upward movement than measured. The range of predictions is wide because the geometry of the clouds matters. The position of the two published targets along a shared ray makes no difference. A different cloud scene, a different camera orientation or a different elevation history could change the fit. These cases do not exhaust the possibilities.

There is a second limitation. The model’s azimuth was already adjusted to follow the apparent cloud sweep. Treating that adjustment as a purely Earth-referenced angle and adding a finite layer can count part of the cloud motion twice. The physical projections are checks on an interpretation of the supplied angles. A new joint fit would have to estimate the viewing angles and the cloud geometry together from the original observations. The same caveat applies to both paths.

![Measured and predicted vertical movement throughout the recording. The shared model rises while the measured patch first drops and then recovers slightly.](figures/full.png)

*The full recording uses the Figure 9 alignment as a working assumption. [Full data](results/tracks.csv) · [Vector PDF](figures/full.pdf) · [All test settings](results/sensitivity.csv).*

Across the full span the projected-aircraft-up measurement ends about **41 pixels down**, while the angle-only model ends about **61 pixels up**. Bank plus pitch gives about **440 pixels down**. These are net patch displacements against texture on the frame grid used here. The early disagreement between the leveling rules is far larger than the late effect. The apparent drop across the panorama cannot be converted directly into an Earth-referenced camera tilt.

## 4. Does the timing establish an exact reversal?

A meaningful coincidence test needs a defined event. The paper distinguishes reversal over the ground from reversal through the air. A minimum in the magnitude of horizontal velocity is a third quantity. None of these by itself specifies an instant when an infrared shape should rotate.

![At left, modeled height change for both paths and an example with a fixed elevation. At right, horizontal airspeed with the averaging interval, plotted label and center.](figures/timing.png)

[Timing graphic as PDF](figures/timing.pdf) · [Speed intervals](input/speeds.csv) · [Code that computes and plots the averages](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L319-L400)

| Event in the default 8 NM calculation | Paper frame or interval |
|---|---:|
| Ground velocity changes sign along the chosen ground line | 771 |
| Three panels in Figure 9 | 821, 881, 941 |
| Long rotation marked by the program in Figure 7 | 861–920 |
| Lowest average horizontal airspeed as labeled | 891 |
| Interval contributing to that average | 881–981 |
| Center of the average | 931 |
| Air velocity along the ground line changes sign | 941 |
| Lowest ten-frame horizontal airspeed, 30.87 kt | 941–951 |
| Component toward the wind source changes sign | 961 |

The sign-change labels are shared boundaries between consecutive ten-frame intervals of opposite sign. They locate reversals of **components**. They do not imply a complete stop. A crosswind component remains. The program reports the end of the first reversed ground interval, 781, where the table uses its starting boundary, 771.

### Why the label and center differ

The speed stored at label 891 is originally calculated from positions at 881 and 891. The program averages that speed with the next nine ten-frame speeds. The last covers 971–981. The mean of the ten midpoints is 931. The 33.99 kt mean is plotted 40 frames, or 1.33 seconds, earlier than its center at the model’s 30 frames per second. This is a property of the averaging routine. It does not shift the reconstructed positions or any video frame.

The center at 931 is **inside the four-second Figure 9 interval** and **11 frames beyond the marked rotation band**. The lowest individual horizontal speed during the band, counting intervals by midpoint, is 32.06 kt. This is close to the 30.87 kt overall minimum. The lowest three-dimensional airspeed obtained by combining horizontal and vertical velocities is 33.34 kt. Thus the broad overlap with low speed is real in this calculation. The phrase “at this exact moment” assigns more precision than these data support.

The nearby model is already climbing long before frame 880. Its lowest altitude occurs at frame 281. Using the first plotted position at frame 11, the net gain by 1031 is around 265 ft. The paper’s approximate 250 ft describes the overall movement. Only about 79 ft occurs between the Figure 9 endpoints.

## 5. A separate test of straight, level jets

The published distant trajectory solves for a new range at every frame to maintain height on the supplied rays. A jet flying at one speed in a constant direction is a stricter hypothesis. To make that distinction testable, I added four examples that do not take the later viewing elevations from the paper.

Each jet starts 30 NM away on the initial −2° ray. Each holds its initial height in the authors’ local plane and flies in the same uniform wind as the F/A-18. I chose constant true airspeeds of 300, 340, 375 and 450 kt to explore the range of speeds discussed for the distant case. I fitted one air heading for each speed, within 45° of the outgoing initial ray, using only horizontal bearing error over the 104 times. I then calculated elevation from the resulting positions. No vertical measurements were used to select a heading.

![Additional straight and level jet controls showing differences in both vertical and horizontal motion in the same flat cloud example.](figures/jets.png)

*The 375 kt case is included in the table and CSV. [Plot as PDF](figures/jets.pdf).*

| Level jet | Fitted heading relative to initial F/A-18 heading | Rise with fixed cloud directions | Rise with flat 15,000 ft layer and 17 kt wind | Horizontal shift with that layer |
|---|---:|---:|---:|---:|
| 300 kt | −57.62° | −6.11 px | +11.36 px | −106.12 px |
| 340 kt | −57.47° | −2.43 px | +14.70 px | −104.58 px |
| 375 kt | −57.36° | +0.67 px | +17.50 px | −103.27 px |
| 450 kt | −57.18° | +6.94 px | +23.15 px | −100.53 px |
| **Measured** | — | **+4.56 px** | **+4.56 px** | **−225.08 px** |

The four constant-speed jets miss the full set of horizontal bearings by 0.077–0.084° RMS. They also miss much of the observed horizontal motion during Figure 9 in this finite-cloud example. A particular jet can get closer to the measured vertical displacement and still give a poor two-dimensional fit. These results supply no positive identification of a distant aircraft. They illustrate how a genuinely different motion assumption produces a testable difference.

## 6. What is independent evidence?

There are two separate questions about dependence.

**The video and model.** The overall cloud trend influenced the selected elevation history. The particular timing and amplitude of a localized departure from that trend were not imposed, so they could in principle provide an additional test. To discriminate between paths, however, the models must predict different localized departures. The two supplied trajectories use identical rays and have no distinct angular feature programmed around frame 880.

**The accounts and model.** Graves’s [early description of the pause](https://x.com/uncertainvector/status/1396844941381414924) and [subsequent movement](https://x.com/uncertainvector/status/1396844942224396289), together with his [confidence in the crew’s range estimate](https://x.com/uncertainvector/status/1508144005871153155), give reasons to investigate a nearby reversal. They do not give a timestamped altitude history. In [March 2022](https://x.com/uncertainvector/status/1504867262460801029) he explicitly qualified his endorsement of a reconstruction with “Can’t speak to the 500ft climb.” He later attributed the climb interpretation to [online research](https://www.youtube.com/watch?v=qLDp-aYnR1Y&t=6250s) and [a subsequent reconstruction](https://www.youtube.com/watch?v=zBjgALm1R8Y&t=1984s). Counting that later interpretation as independent radar confirmation of the climb would reuse the inference being tested.

The estimated range could be strong separate evidence if the reported contact and the infrared source are established to be the same object at the relevant times. An overhead reversal is also a meaningful constraint. A plan view alone leaves the vertical path unresolved. The authors acknowledge the lack of the underlying radar range data on [page 20](https://arxiv.org/pdf/2306.08773v2#page=20).

**What would discriminate between the hypotheses?** A synchronized range and altitude history for the identified infrared contact would provide a direct test. Alternatively, independently constrain the camera roll, elevation and cloud depth, specify the nearby and distant aircraft motions without fitting the late vertical offsets, and compare both horizontal and vertical predictions on held-out frames. In either case, assess maneuver performance only after establishing the physical path and the relationship between the infrared image and the object.

---

## Technical appendix

### A. Video measurements

1. **Source.** The [Navy recording](https://www.dvidshub.net/video/956955/gimbal-uap) is analyzed using the [640 × 480 WMV archive](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/). The WMV has 1,031 decoded pictures, indexed from zero, at nominal 30000/1001 fps. Decode with FFmpeg to BGR24 without inserting or dropping frames. Convert each pixel with `(9797 R + 19234 G + 3737 B) >> 15`. The model uses 30 fps.
2. **Panel identification.** [panels.py](panels.py) extracts the 1696 × 1096 native Figure 9 image from page 15 of [arXiv v2](https://arxiv.org/pdf/2306.08773v2). Starting from approximate positions and rolls, it aligns candidate frames using affine enhanced correlation coefficient optimization. It compares the high-frequency sky pattern and cloud luminance in separate masks. Both use the same fitted transform. For the green-guide check, transform the centroid into the montage, subtract its row from the mean green-guide row 617 and divide by the norm of the affine vertical row’s two spatial coefficients. This reports perpendicular distance in WMV pixels. The guide test does not use the cloud-match fit.
3. **Sampling.** For the main comparison, model label L maps to WMV index max(L − 3, 0). This aligns all three Figure 9 panels. Its full-clip extension is an assumption. The comparison grid is spaced five frames apart. The alternate grid uses L − 1. The camera track and model input labels stay unchanged. The alignment uncertainty is independent of the arithmetic of speed averaging.
4. **Patch center.** In columns 272–367 and rows 202–277, find the largest eight-connected region below gray level 15 after the polarity change. Use the mean coordinates of its pixels. Repeat at 10 and 30. For the early bright object use the analogous above-threshold masks at 110, 135 and 85. The original grid comparison uses 20 as its main late threshold. The central crop contains the component at every sampled time. Changes in infrared shape can move a centroid without moving a solid body.
5. **Cloud texture.** [Cloud matcher](katana/clouds.py) and [extraction code](katana/extract.py) compare 61 × 41 pixel patches in the lower part of the picture, 5, 10 and 15 frames apart. Blur with a 1.5-pixel Gaussian and account for polarity. Require normalized correlation ≥0.82, a margin ≥0.008 over a competing peak, at least two pixels of motion and a return error ≤2.5 pixels. Reject inconsistent patch displacements using a robust pair fit. The main grid contains 8,120 accepted matches across 615 pairs. Of these, 887 matches across 69 pairs are wholly within the Figure 9 interval. The original grid has 8,179 matches. Overlapping matches are correlated.
6. **Leveling.** Use the [display measurements](input/display.csv) of bank B and azimuth A. In a local right, forward, up frame, take pitch P = 3.6° / cos B and nominal sightline elevation E = −2°. These are orientation assumptions, separate from the more precise model elevation. The main correction is the direction of aircraft up projected into the image. The alternate is bank plus a pitch term. Convert to radians before evaluating the following expressions.

```text
aircraft up = (sin B, −cos B sin P, cos B cos P)
image right = (cos A, −sin A, 0)
image up    = (−sin A sin E, −cos A sin E, cos E)

projected rotation = atan2(aircraft up · image right, aircraft up · image up)
alternate rotation = B + atan(tan P sin A)
```

7. **Registration.** Rotate the measured cloud positions and patch centers around (317.5, 241.5). For each cloud point p in frame i matched to q in frame j, solve for frame translations t that minimize the robust loss below. Hold the first translation at zero. The [solver](katana/registration.py) uses iteratively reweighted least squares. Coordinates are rightward and downward until the final sign change.

```text
residual = p + t_i − q − t_j
loss     = sum over matches of 2 s² [sqrt(1 + |residual|² / s²) − 1]
s        = 1.5 pixels

patch in panorama = t_i + rotated offset of patch from image center
rise at i         = vertical coordinate at baseline − vertical coordinate at i
```

For the four-second plot the baseline is 821. For the full clip it is 1. No overall tilt is removed and no vertical scale is fitted. A cloud reference built from short overlapping tracks represents an accumulated displacement. The same individual cloud need not stay visible throughout the sweep.

### B. Projection algorithm

[compare.py](compare.py) reads the two sets of three-dimensional coordinates from [input/tracks.csv](input/tracks.csv). The original code starts storing target coordinates at frame 11. At frame 1 the script uses the nominal initial ranges and ray. It converts the aircraft trajectory to meters and interpolates aircraft position, target bearing and target elevation between ten-frame model samples to obtain the five-frame grid. For the constant-velocity controls it interpolates Cartesian relative positions.

Use a pinhole camera with focal length `f = 428 / [2 tan(0.35° / 2)]` in pixels. At each time solve for the two pointing angles that project the target ray onto the measured, leveled centroid offset (a, b). This accounts for imperfect centering. It uses the centroid within the image, without using the measured cloud endpoint or the accumulated vertical separation to aim the camera. The projected target location is therefore a constraint. The predicted motion of the background is the quantity being tested.

Let B be the camera matrix whose columns point right, down and forward in world coordinates. With centered, leveled pixel coordinates the projection is

```text
u_i = B_i (p_x / f, p_y / f, 1)
X_i = C_i + λ u_i
X_j = advance_cloud(X_i, time_j − time_i)
v   = transpose(B_j) (X_j − C_j)
q   = f (v_x / v_z, v_y / v_z)
```

For the plane, choose λ so X_i reaches the specified height and advance the point by the horizontal wind vector times elapsed time. For fixed directions, directly use `v = transpose(B_j) u_i`. For a spherical layer, use the nearer positive root of `|C_i + λ u_i|² = R_cloud²`. Earth radius is 6,371 km. Map the aircraft positions onto the 25,000 ft shell, rotating the observer’s local basis along with it. Interpret the published angles in that local basis. Transport cloud points by a rigid rotation of their shell with the specified local wind. This curvature test preserves viewing angles and changes the cloud geometry. It does not claim to reconstruct new constant-geodetic-altitude target trajectories.

Check every start ray intersects its proposed layer, that patches remain visible geometrically and that the next projection faces forward. Replace each observed endpoint q with its predicted value and repeat exactly the same registration. The finite model uses the start pixels of accepted matches. It does not simulate infrared radiance, occlusion by irregular cloud structures, refraction, cloud evolution, sensor processing or which patches an image matcher would select in a synthetic recording.

As a control, placing the target exactly at the image center instead of using the measured offsets gives +7.05, +13.51 and +23.75 pixels for fixed, curved and flat cases. The near/far equality survives. [verify.py](verify.py) also checks zero motion, the sign of parallax, the speed windows and agreement with an earlier velocity calculation.

### C. Speed and heading calculations

The paper samples every ten frames. Compute each component of ground velocity from the difference in target positions divided by 10/30 s. Subtract the horizontal wind vector to obtain air velocity. In the code, the bearing describes where the wind comes **from**, so the corresponding upwind vector is added. The horizontal norm is the quantity plotted. Include the vertical component in the norm to check total speed.

For the directed comparisons, dot horizontal velocity with the unit vector along the ground line at −20° or toward the wind source at −35°. Look for a change in sign between adjacent intervals. For a full ten-interval mean labeled L, the first interval begins at L − 10, the last ends at L + 90 and their center is L + 40. The original code pads the first two speeds and shortens the last windows. The provided [speed table](input/speeds.csv) records their actual centers.

For the additional level jets, define the relative position as

```text
T(t) − C(t) = 30 NM × u(0) + horizontal_jet_air_velocity × t − F18_air_displacement(t)
```

Wind cancels under the explicit shared-wind assumption. At each speed, minimize the mean squared difference from the paper’s horizontal bearings using a one-dimensional bounded search for heading. Elevation then follows from the relative position. Other speeds, turns, height changes or winds could give other results.

## Reproduction

From `Studies/Reconstruction/cloud-test/`, run `shasum -a 256 -c MANIFEST.sha256` to compare the files with the [published checksums](MANIFEST.sha256). On Linux you can also use `sha256sum -c MANIFEST.sha256`.

The [input tables](input/) allow the calculations and plots to be repeated without downloading video or third-party code. The numerical work was checked with Python 3.11, NumPy 2.4.6, SciPy 1.16.0, Matplotlib 3.10.7, OpenCV 5.1.0 and FFmpeg 7.1.1. The primary comparison requires NumPy, SciPy and Matplotlib. Run from this document’s directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -B compare.py --out regenerated/results
python3 -B verify.py --data regenerated/results
python3 -B plot.py --data regenerated/results --out regenerated/figures
```

To rebuild the source tables, first obtain [the original Python program](https://raw.githubusercontent.com/ypeings/Gimbal-UAP/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py) and [its numerical input](https://raw.githubusercontent.com/ypeings/Gimbal-UAP/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov) in a folder named `upstream`. Review the third-party program before execution. [authors.py](authors.py) checks both SHA-256 hashes before running a temporary copy. The default and distant model runs require no changes to local originals. For video and panel checks, install FFmpeg and Poppler’s `pdfimages` and supply the [archived WMV](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/) and [the v2 PDF](https://arxiv.org/pdf/2306.08773v2). The video SHA-256 is `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd`. The scripts validate the source versions.

```sh
python3 -B authors.py upstream
python3 -B measure.py GIMBAL.wmv
python3 -B panels.py paper.pdf GIMBAL.wmv
for name in tracks display target matches padded_matches panels; do
    cmp "input/$name.csv" "regenerated/$name.csv"
done
```

The source checks reproduced those six CSVs byte for byte in the test environment. Floating-point, OpenCV or decoder differences can affect exact reproduction on another system. The supplied `input/azimuth.csv` identifies reference glyphs in the WMV. The separate [speed audit](input/speeds.csv) is a cross-check. The new run derives velocities from the target coordinates.

### Data guide

| File | Contents |
|---|---|
| [Figure 9 comparison](results/figure9.csv) | The 25 samples, relative to 821. Positive vertical change is up, positive horizontal change is right. |
| [Full comparison](results/tracks.csv) | All 207 samples, relative to the first. The original and panel grids have separate source-index columns. |
| [Sensitivity table](results/sensitivity.csv) | Cloud parameters, motion, residuals and local patch errors for each tested path. `near` and `far` are the paper’s branches. `jet` rows are separate constant-speed examples. |
| [Checks](results/checks.json) | Ray equality, height decomposition, frame checks, sensitivity to centering, trend fits and velocity timing. |
| [Input coordinates](input/tracks.csv) | Published model coordinates in NM, angles in degrees and velocities in knots. The first target position is marked missing. |
| [Cloud matches](input/padded_matches.csv) · [Alternate grid](input/matches.csv) | Start and end pixels, match quality and forward-backward error. Frame numbers index the sampled sequence before the mapping to the WMV. |
| [Patch centers](input/target.csv) · [Display](input/display.csv) | Pixel positions, connected-component sizes and display readings. |
| [Panel tests](input/panels.csv) | All candidate image-frame correlations and guide separations. |

In the sensitivity table, `rise_rms_px` is the RMS of the cumulative vertical position errors relative to frame 821. `local_x_rms_px` and `local_y_rms_px` compare predicted and measured endpoints of short cloud matches wholly inside the interval, after leveling. The local and accumulated results share data. They are descriptive comparisons and do not supply independent probabilities for the two ranges.

*The figures, cloud projections and constant-speed controls are new analyses. The original study is by Yannick Peings and Marik von Rennenkampff. The video is credited to Naval Air Systems Command. The included Katana routines and measurements retain their [license](katana/LICENSE). No original radar telemetry was available for this check.*
