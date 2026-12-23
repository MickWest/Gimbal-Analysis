# Does the Gimbal panorama show a 0.4° camera tilt?

## Question

> Assuming a 0.35° AN/ASQ-228 ATFLIR field of view (i.e., “NAR” FOV with 2X zoom), calculate the approximate downward tilt of the camera (to tenths of a degree) as the F/A-18 closes on the object below it (2° ATFLIR angle of depression) in the 6-8 nautical mile flight path described in the attached AIAA/arXiv paper. Due to uncertainty about the cloud line, ignore the paper’s assumptions.

Prompt shown in the two screenshots accompanying [Marik von Rennenkampff’s post, 22 December 2026](https://x.com/MvonRen/status/2135522588554383781). [Shared ChatGPT exchange](https://chatgpt.com/share/6b2b0a4d-3e78-83ea-9903-aeb2ff348811?ogimg=plain) · [Paper](https://arxiv.org/pdf/2306.08773v2#page=11)

Marik wrote

> Two separate AI models find that the camera would tilt down ~0.4° in the anomalous 6-8 nautical mile path observed on radar by aircrew and found in 3D recreations.
>
> A ~0.4° downward tilt is what we found in the stitched panorama.

**Our follow-up question.** Does that apparent agreement establish the camera’s physical tilt or rule out a distant, straight flight? The [argument about a distant aircraft](../Studies/Katana/PROVENANCE.md#s3--the-statements-tested) also appears in the earlier presentation.

## Answer

**The distances alone give no unique tilt.** If the target stays the same height below the fighter as the range falls from 8 to 6.8 nautical miles (NM), the sightline moves down **0.353°**, or **0.4°** to the requested precision. The calculation adds a fixed height difference. The paper’s example includes a climb.

**The panorama measures something different.** With bank plus pitch, our stitch shows **0.353° down at 20 seconds** and **0.361° at the end**. With the aircraft’s up direction projected into the camera view, the same cloud matches give **0.041° and 0.035°**. The early cloud streaks favor the second rule if they trace horizontal. Neither result establishes the actual change in camera elevation.

## Where is the frame at 20 seconds?

![Two actual cloud panoramas read right to left. Picture 600 is 432.2 pixels below the first center using bank plus pitch and 50.4 pixels below it using projected aircraft up.](data/TiltPanorama.png)

[Full-size panoramas](data/TiltPanorama.png) · [All 207 positions](data/orientation_paths.csv) · [Original Navy recording](../Studies/Katana/source/GIMBAL.wmv)

Read from **right to left**. The dashed line runs through the center of picture 0. Picture 600 is 20.02 seconds into the WMV. The arrow measures the drop to its center. The remaining 14.35 seconds add just 9.5 pixels of net drop in the upper stitch. The lower stitch finishes 8.2 pixels **above** its 20-second position.

Both panels use the same 8,179 matches, the same assumed field of 0.35° across 428 pixels and the same scale on both axes. Only the leveling rule changes before the positions are refitted. The cloud strip combines contrast-adjusted pixels from the recording. Three actual frames are superimposed at their registered positions. This is our reconstruction of the two methods. We don’t have frame-by-frame coordinates from Marik’s own panorama.

**Does the answer depend on later pictures?** Keeping the display readings fixed, we repeated the registration with just the 4,626 matches ending at or before picture 600. The two drops still round to 0.353° and 0.041°.

**Which way is level?** Early in the clip the camera looks far to the side. Applying the full bank rotates the first frame about 9° farther than [projecting aircraft up](../Studies/Katana/docs/Rotation.md). That sends part of the large sideways sweep into the vertical direction.

The [cloud streaks in individual frames](../Studies/Katana/docs/CloudStreaks.md#what-is-a-cloud-streak) are closer to projected up in **89 of the first 100 samples**, when 89% of the final difference develops. In the remaining 107 samples, projected up is closer in only 35. The two rules have similar average errors in that later interval. Leveling directly on the streaks gives [0.070° at 20 seconds and 0.069° at the end](../Studies/Katana/results/streaks.csv). Streaks can slope and blur can affect their direction. The recording gives us a useful check, without a calibrated horizon.

## Compare the two animations

Pause either movie at **26.53 seconds**. The movies hold several pictures for comparison, so this is **picture 600 at 20.02 seconds in the recording**. The gold trace follows the frame center against the clouds. The overhead view uses the horizontal positions from Figure 6. The green trace shows what the sightline would do if the height difference stayed fixed. The paper allows that difference to change.

[Bank plus pitch](../Media/README.md#panorama-drop-and-range-with-bank-plus-pitch) gives **0.353° down** by picture 600. The modeled range is still 8.05 NM, slightly farther than at the start. With the height difference held fixed, the sightline would move **0.013° up**.

https://github.com/user-attachments/assets/9e876a5d-4221-429f-9b4e-ab4b98c41214

[Projected aircraft up (Jet Up)](../Media/README.md#panorama-drop-and-range-with-projected-aircraft-up) gives **0.041° down** at the same picture. Only the leveling rule changes between the movies. Both use the same model track, cloud matches and plot scales.

https://github.com/user-attachments/assets/db14158b-ecd2-4399-938d-ca53fef34e43

## Which other assumptions matter?

| Assumption | What the earlier work shows |
|---|---|
| Clouds provide a fixed reference. | [Moving toward lower clouds](../Studies/Katana/docs/Interpretation.md#which-sign-applies-here) can require **more** camera depression to produce the same shift. Distance, wind and observer motion matter. The real correction need not have the sign or size of the example above. |
| The display fixes the geometry. | The [−2° reading is rounded](https://arxiv.org/pdf/2306.08773v2#page=8). The [little aircraft and bars](HorizonBars.md) indicate observer motion and bank. Their separation lacks a [confirmed vertical speed calibration](BarCalibration.md). |
| Radar gives 8 and 6.8 NM at the ends of the clip. | The [crew account](Graves.md) supports taking proximity seriously. The paper gives [6–8 NM via Graves](https://arxiv.org/pdf/2306.08773v2#page=9). Its [two endpoints](https://arxiv.org/pdf/2306.08773v2#page=11) belong to an example reconstruction. We have no radar series tying them to those pictures. |

## Can a distant flight give the same apparent drop?

**Yes, even with almost no change in sightline elevation.** In a [previously fitted straight, level flight](Straight.md#how-much-does-calibration-matter) starting at 24.71 NM, the camera ends up pointing **0.0007° higher**. Bank plus pitch gives **0.366° down** in the model panorama. Projected up gives **0.039° down**.

![Using bank plus pitch, a straight flight gives a very similar panorama drop with almost no actual tilt.](data/TiltJet.png)

Hold the [saved model settings](data/straight-fit.json) fixed. Center the target in every picture. At the start of each short cloud match, take the measured pixel and predict where that cloud point goes as both aircraft and the cloud layer move. Replace the second pixel with this prediction. Then stitch all the predicted pairs using the same bank plus pitch rule as for the video. The table compares 207 frame centers under bank plus pitch. The [straight-flight errors](Straight.md#how-much-does-calibration-matter) use 1,031 measured patch positions under projected up. No flight or camera parameters were refitted for this comparison.

| Earlier straight flight | Sightline change | Bank plus pitch, 20 s → end | Projected up, 20 s → end | Bank plus pitch vertical RMS |
|---|---:|---:|---:|---:|
| Video | Unknown | 0.353° → 0.361° | 0.041° → 0.035° | Reference |
| 23.51 NM, original camera settings | 0.095° down | 0.332° → 0.377° | 0.020° → 0.051° | 18.34 px |
| 24.71 NM, one pitch and one roll offset | 0.0007° up | 0.349° → 0.366° | 0.036° → 0.039° | 3.91 px |
| 24.33 NM, six fitted roll corrections | 0.033° down | 0.354° → 0.361° | 0.042° → 0.034° | 0.93 px |
| Same 24.33 NM flight, corrections removed | 0.033° down | 0.301° → 0.321° | −0.011° → −0.006° | 48.80 px |

Positive panorama values mean down from the start. Even the first model rounds to 0.4° under bank plus pitch with camera settings fixed. It misses the shape of the curve and reaches the search’s 180 kt lower speed limit. The plotted 24.71 NM example uses 312 kt, a pitch parameter at its 2° lower limit and a 0.42° roll offset. It fits about 70% of the sampled azimuth display bins.

**The final two rows isolate the cost of fitting roll.** Removing the corrections changes the panorama substantially while leaving the modeled sightline identical. The earlier fits used this video, so the close agreement cannot independently confirm any of these flights. The errors here compare frame centers at 207 times. [Tracking the patch instead](Straight.md) gives different errors.

## What did the two AI answers calculate?

Both screenshots ask the same question and set aside the cloud constraint. The [full ChatGPT answer](https://chatgpt.com/share/6b2b0a4d-3e78-83ea-9903-aeb2ff348811?ogimg=plain) explicitly excludes the [paper’s proposed climb](https://arxiv.org/pdf/2306.08773v2#page=12). The second screenshot gives the same rounded answer with too little detail to check its intermediate steps.

**At a fixed height difference the arithmetic works.** Treat the distances as horizontal in a flat local frame.

```text
height difference = 8 × 6076.12 × tan(2°) = 1,697 ft
change = atan((8 / 6.8) × tan(2°)) − 2° = 0.3526° down
```

ChatGPT prints 4,249 ft, which would give 5.87° final depression. Correcting the height gives 2.353°, so the rounded result survives. Slant distances give 0.3531° of change. The field of view only converts angles to picture heights here.

Only the distance ratio enters that calculation. Keep the endpoints but let the target gain 250 ft relative to the fighter and the drop falls to 0.006°. Setting aside the paper’s cloud constraint leaves the height change open.

## When does the nearby path close?

**This timing test temporarily accepts both bank plus pitch and a direct conversion from cloud displacement to camera depression.** At 20 seconds that stitch shows 0.353° down. Projected up gives only 0.041°, so the large discrepancy below depends on which assumption we grant. In the [released program](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L161) the object is still slightly farther away, 8.05 NM versus 8.00. A fixed height difference gives **0.013° up**. The program ends at 6.93 NM, giving 0.307° down at fixed height difference. Its original elevation assumption instead moves the sightline about 0.05° up.

![The bank plus pitch panorama shows nearly the entire drop before the default path closes. The orange band covers 74 fixed-height alternatives selected to end near 0.4° down.](data/Tilt.png)

The [earlier search](../Studies/Reconstruction/timing/docs/TwoStopsMethods.md) also tested straight ground tracks parallel to the wind. Of the [saved paths](../Studies/Reconstruction/timing/results/paired/grid.csv), 190 pass the original validity checks, start at 6–8 NM and close by 10–20%. Keep each horizontal track and hold the height difference fixed from an initial 2° depression. The 74 that end with a drop rounding to 0.4° range from 0.100° up to 0.036° down at 20 seconds.

These selected paths leave other nearby possibilities open. For example, taking the blue curve literally with the default horizontal ranges would require a [change in relative height](Crosschecks.md#how-much-does-the-upturn-add) of about 313 ft down by 20 seconds, then a recovery to about 40 ft below the starting value. A fair comparison of specific near and far flights would project both through a camera and cloud model with independent calibration.

## Repeat the check

From the repository root, with FFmpeg and the [Claims packages](requirements.txt) installed, run

```sh
(cd Claims && python3 -B scripts/tilt_jet.py --plot out/TiltJet.png)
(cd Claims && python3 -B scripts/tilt_panorama.py out/TiltPanorama.png)
python3 -B Claims/scripts/tilt.py --plot Tilt.png
python3 -B -m unittest discover -s tests -p test_tilt.py
```

The [panorama script](scripts/tilt_panorama.py) checks the recording hash, decodes the WMV and repeats the two registrations from saved cloud matches and display readings. It checks the positions before plotting. The [distant calculation](scripts/tilt_jet.py) checks [207 samples](data/tilt-jet.csv) from [matches](data/matches.csv), [saved flights](data/straight-fit.json) and [leveling angles](data/orientation_paths.csv) using the [cloud projector](scripts/straight.py) and [registration](../Studies/Katana/scripts/registration.py). The [nearby calculation](scripts/tilt.py) checks [104 samples](data/tilt.csv) using [horizontal distances](data/figure6-height.csv). A [separate check](../tests/test_tilt.py) uses the [coordinates](data/figure6-tracks.csv).

Picture 600 is 20.02 seconds into the WMV at 30000/1001 pictures per second. Pair model label L with zero-based WMV picture L−1 provisionally. The nearby model uses 30 pictures per second and starts at the declared 8 NM because label 1 lacks a target point. All panorama drops use 0.35° per 428 pixels.

To make the two movies, run the [renderer](scripts/tilt_movie.py) with FFmpeg built with libx264. It writes the movies, stills and picture timelines to `Claims/out/tilt/`. It uses Avenir Next when available. Add `--dejavu` to use the fallback font. Font and encoder versions can change the movie bytes.

```sh
python3 -B Claims/scripts/tilt_movie.py --render
python3 -B Claims/scripts/tilt_movie.py --render --jet-up
```

## Outcome

**22 December 2026 · Draft.** The fixed-height calculation stands. The panorama alone leaves tilt and distance open. Independent attitude calibration and synchronized range and height data could settle the comparison. The [earlier leveling study](../Studies/Katana/docs/Interpretation.md#what-would-rule-out-a-distant-jet) now links to the distant-flight test. Mick West directed the investigation. AI assisted with analysis, code and writing. [Checks](../Verification.md) · [Questions and responses](../Responses.md)
