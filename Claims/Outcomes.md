**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Outcomes.md.html)**

# Did the object reverse, was it close, and what rotated?

[Claim index](Claims.md) · [Claim wording and passage times](source/claims.psv) · [Repeat the numerical checks](../tests/test_outcomes.py)

The [combined argument](Claims.md#c60) draws on the same recording for all three tests. The image turns while one nearby model is moving slowly. The timing, cloud motion and changing outline leave **the actual path and the cause of the rotation undetermined**. Each result below applies to the specific prediction tested.

![The patch turns in the video while a modeled ground reversal and a modeled air reversal fall on either side of the long turn.](data/timeline.svg)

*Compare the angle measured in the recording with the velocity components of the default 8 NM reconstruction. Only the angle comes directly from the pictures.*

## Reversal and rotation

**[C38](Claims.md#c38) predicts an exact match. The default reconstruction starting at 8 nautical miles (NM) contradicts that prediction for a ground reversal.** Even allowing the whole interval from 10% to 90% of the third image turn, the [ground velocity along the track](data/model.csv) changes sign too early, at model frame 771. The air-relative component changes sign later, at 941.

| First WMV picture on the model clock | Third turn, 10% to 90% | Rotation at 891 | Rotation at 931 |
|---|---:|---:|---:|
| 1, matching first pictures | 868–925 | 50% | 97% |
| 3, applying the [Figure 9 alignment](../Studies/Reconstruction/docs/Verify.md#the-image-clock) | 870–926 | 46% | 98% |

The table uses the [main axis measurement](Methods.md#axis). The lowest average horizontal airspeed in [Figure 7](FrameTiming.md) covers frames 881–981. That window overlaps the turn. Centering it moves the marker from 891 to 931 without changing the speed. Neither velocity reversal falls inside the turn under [nine ways of measuring the patch](data/axis.csv) on either clock.

**The [paper, pages 11 and 12](https://arxiv.org/pdf/2306.08773v2#page=11), makes a different claim from the presentation.** It puts the stop over the ground near the first rotation step, around frame 720, and the reversal through the air near 900, during the long turn. In the default run the motion against the wind ends at 961, about two seconds later than that. The object does move slowly through the air during the long turn. Its [lowest speed there](../Studies/Reconstruction/timing/docs/Model.md) is 32.06 knots, 1.19 knots above the minimum for the whole path.

**What if the starting conditions change?** In [32 of 48 modeled settings](../Studies/Reconstruction/timing/docs/Sensitivity.md#what-the-other-cases-show) the range decreases by 10–20%. During the paper’s shaded interval, labels 861–920, the air-relative velocity component along the prescribed ground track changes sign at least once in 15 of 32 settings. Only six of those runs have a single such change over the whole track. The ground-relative component changes sign in none of the 32 during that interval.

Counting changes in the upwind component gives 12 of 32. Counting the midpoint of the slowest ten-frame airspeed interval gives 13 of 32. [These counts](../Studies/Reconstruction/timing/results/sensitivity.json) measure different events. A component can reverse while the object continues moving sideways or climbing. The grid gives no probability of a chance match.

**[Peings’s two-stop proposal](../Studies/Reconstruction/timing/docs/TwoStops.md) works for some other settings.** One path reverses horizontally over the ground at the first turn and through the air during the long turn. Both timings also appear when we impose a nearby path on synthetic directions to a moving, level source.

**The [radar path](Claims.md#c27) and the radar timing in C38 remain undetermined.** The [reported reversal](../Studies/Reconstruction/docs/Graves.md) lacks a synchronized sequence of radar positions for comparison.

## Downward pan

**[C18](Claims.md#c18) gets conditional support for an apparent drop of about 0.4°.** Using [the same cloud matches](../Studies/Katana/README.md), multiply each [frame center’s downward displacement](data/orientation_paths.csv) by the assumed scale of 0.35° per 428 pixels.

| Leveling rule | Deepest drop | Drop at the end |
|---|---:|---:|
| Bank plus pitch | 0.366° | 0.361° |
| Projected aircraft up | 0.042° | 0.035° |

The physical pan remains undetermined. Neither rule has an independent calibration, and the moving observer sees clouds at finite distances.

**[Can a distant flight give the same apparent drop?](Tilt.md)** Yes. Stitching predicted cloud positions for a fitted straight, level flight starting at 24.71 NM gives 0.366° down with bank plus pitch and 0.039° with projected aircraft up. The sightline ends slightly higher.

**A real drop of 0.36° would remove the net climb from the nearby model.** The [published path](https://arxiv.org/pdf/2306.08773v2#page=8) assumes that the camera moves *up* by 0.05° and gains about 263 ft. With the same ranges and the bank plus pitch angles, the [net change is −40 ft](Crosschecks.md#how-much-does-the-upturn-add). The reversal over the ground and the rise during the long turn remain. Peings [made the same point](https://www.metabunk.org/posts/358630/) in December 2025.

**The clouds do not establish proximity as [C19](Claims.md#c19) claims. They do not establish distance either.** The predicted cloud motion depends on the directions to the object. Its distance along each line of sight drops out. An object starting at 8 NM on the lines of sight of a 32 NM turn [gets the same score](../Studies/Reconstruction/README.md#the-scores-cannot-rank-distance), even if it stops and reverses over the ground.

The survey tests motion rules as well as distances. A 32 NM turn fits both local cloud motion and the panorama better than the survey’s 4, 6 and 8 NM reversals in [45 of 45 pairs](data/pairs.csv). Both solvers reported success in 32 pairs. Every reversal hit a parameter limit. None is the paper’s Figure 6 path. [Allowing a negative cubic term in the speed rule](../Studies/Reconstruction/README.md#how-much-does-the-speed-rule-matter) leaves 40 of 45 pairs favoring the turn on both measures. In 22 refits the solver reported no convergence.

Comparing [level turns at both distances](Crosschecks.md#same-motion-at-different-distances) instead gives 32 NM lower errors than 8 NM on both measures in 14 of 15 pairs. The advantage holds in 9 of 10 pairs with two successful fits and 1 of 2 with both successful fits away from parameter limits.

After [joint refinement](../Studies/Reconstruction/survey/report.md#fitting-local-motion-and-the-katana-together), the 12, 20 and 32 NM turns have similar local errors. All use six fitted roll corrections. The 12 NM turn uses different winds and a different field of view from the other two. The 20 and 32 NM fits both reached their evaluation limit.

**[C29](Claims.md#c29) says the panorama shows the predicted climb.** In [Figure 9](../Studies/Reconstruction/cloud-test/Gimbal-Figure9.md), the 8 NM path climbs and the 30 NM path stays level. Both give the same viewing directions. Against a fixed background, their predicted displacements agree within a millionth of a pixel at [all 25 samples](data/figure9.csv). The observed rise cannot distinguish them. The 30 NM path has a cost of its own. The [paper, page 16](https://arxiv.org/pdf/2306.08773v2#page=16), finds that it must speed up from 300 to 450 knots to stay level on those directions.

## Rotating glare

**The patch did not stay at a fixed angle to the frame.** [Mick West had said](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=755s) that it was fixed for the first 20 seconds ([C40](Claims.md#c40)). The measured axis drifts 3.46° clockwise in that time. All nine [pixel selections](../Studies/Rotation/README.md) give clockwise changes, from 2.32° to 4.98°. The [edited border comparison](Crosschecks.md#measure-the-edit-itself) also supports [C42](Claims.md#c42) and the narrow interpretation of [C43](Claims.md#c43). The angle between patch and border changes.

**The outline also changed shape as it turned.** Rotation alone preserves proportions. Comparing [black-hot frames 385–715 and 890–980](data/shape.csv), counted from zero, the median long-to-short axis ratio falls from 2.22 to 1.83. Both intervals have a median area of 214 pixels.

**The tests cannot tell whether glare, physical rotation or both caused the turn** ([C04](Claims.md#c04), [C49](Claims.md#c49), [C50](Claims.md#c50)). Glare formed before the optics rotate the image could turn relative to the displayed border. [Point-source simulations](Shape.md) reproduce some asymmetry but miss other changes. Testing the mechanism requires independent pod angles and measurements of a known source through the same optics.

**The clouds and the patch turn by different amounts.** The presentation’s [cloud comparison](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=887s) is visible in the pixels. Compare medians over zero-based WMV pictures 0–29 and 570–599. The [cloud bands](data/streaks.csv) turn 18.62° clockwise and the [patch](data/axis.csv) turns 3.46°, a difference of 15.16°. One rotation applied equally to both cannot do that. Glare could still turn differently if the pod rolled relative to the clouds, and no pod angle is available to check.

**Whether timing alone weighs against glare ([C39](Claims.md#c39)) remains untested.** First predict the turn times under each explanation without fitting them to the [four observed turns](../Studies/Rotation/README.md).

## What a distant aircraft with rotating glare still has to explain

- **The cloud path.** With projected up fixed, the best straight, level flight in this search misses the vertical patch track by [15.9 pixels RMS](Straight.md#how-much-does-calibration-matter). A separate fit with six roll corrections of up to 2.6° gives 0.6 pixels RMS. The corrections have no independent calibration.
- **The size.** A 10 m span covers about 13 pixels at 30 NM. The black patch is [about 24 pixels long](Crosschecks.md#does-size-track-the-predicted-distance), so the glare would have to extend well beyond such an aircraft. No measurement here shows that this camera does that.
- **The growth.** Over [the same pictures within each polarity](Range.md#how-do-the-area-changes-compare), the nominal 32 NM turn predicts a fixed disk’s area would change by −1.07% in white-hot and +1.15% in black-hot. The patch grows +8.85% and +4.02%. Three other turns with slightly lower cloud errors also underpredict white-hot growth. A disk cannot predict how glare and processing change the measured patch.
- **The turn itself.** The [controller model](Crosschecks.md#could-seven-fields-be-a-reasonable-scale) fitted to this clip turns at 19.5° per second where the video shows 24.4°. It misses two of three windows in GoFast.
- **One aircraft for the whole clip.** The [straight-flight fit](Straight.md) flies at 259 knots, the [late-rise test](JetTest.md) at 350 and the [three-interval fit](ThreeIntervals.md) at 375. These are three different model aircraft.

Run `python3 -m unittest discover -s tests` from the repository root for the [outcome checks](../tests/test_outcomes.py), [area and rotation tests](../tests/test_public_results.py) and [reconstruction counts](../tests/test_reconstruction_counts.py).
