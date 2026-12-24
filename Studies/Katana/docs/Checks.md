**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/docs/Checks.md.html)**

[Katana](../README.md) / [Rerun instructions](VERIFY.md)

# Checks on the panorama

The checks use a single infrared recording. Comparing programs can reveal an arithmetic error or a dependence on the tracker. It cannot determine the actual camera orientation, cloud depth or target distance. The tests were developed with the results available. They do not constitute a blind replication by an outside team.

![The apparent drop ranges from 0.035° with projected aircraft up to 0.361° with bank plus pitch.](../../../images/panorama-drops.svg)

*The cloud matches stay fixed. The [choice of vertical](Rotation.md) changes how much of the motion counts as downward.*

## What can be checked separately?

| Question | Evidence |
|---|---|
| Do the saved placements give the reported bend? | A [second geometry implementation](../verification/geometry/README.md) reads the point pairs and placements without using the reported summary. The [table check](../scripts/check.py) also covers all ten original fits. |
| Do the image matches repeat? | The [SciPy spot check](../scripts/spotcheck.py) recomputes the patch at (145,289) in frame pairs 0→5, 370→385, 395→405, 435→450 and 1025→1030. The [maximum differences](../verification/spotcheck.txt) were below 0.000032 px per coordinate and 0.000001 in correlation. These five points were known in advance. This does not test the selection rule. |
| Does approaching the clouds affect the sign? | The [forward projection](Interpretation.md#which-sign-applies-here) has a minimum cosine of 0.588. Both corrections give upward median cloud shifts in all 103 early intervals under the stated conventions. |
| Does constant altitude imply a level track? | With a fixed height difference and an initial depression of 2°, the 0.361° drop requires about [15.3% horizontal closure](Interpretation.md#constant-altitude-and-constant-elevation) if the cloud directions are fixed. |
| Does leveling the endpoints remove the bend? | A [6.063° turn](Interpretation.md#two-operations-anyone-can-compare) makes the endpoints equal. Frame 435 remains 115.83 px below their chord. |
| How sensitive is the fit to the imposed rotation? | The [two rules](Rotation.md) give 0.361° and 0.035° down for the same matches. A different tracker gives 0.363° and 0.036°. The [signed residuals](Sensitivity.md#rotation-and-residuals) vary across the columns. |
| How firmly is the bend constrained? | An [18° gradual change](Sensitivity.md#how-well-do-the-clouds-constrain-the-bend) with refitted translations changes the absolute bend from 141.93 to 7.09 px while RMS rises from 1.377 to 1.398 px. Fitting two restricted column groups separately increases the error in the unused columns. |
| How stable is the lowest point? | It moves from frame 725 to 995 [across the selections](Sensitivity.md#when-does-the-path-level-off). |
| Which point is being measured? | From 975 to 995 the [frame center drops 5.27 px](Sensitivity.md#center-or-target) while the dark centroid drops 0.21–0.35 px. |

The [cloud tests](CloudStreaks.md#how-much-weight-can-we-put-on-the-agreement) vary the pitch convention, consider motion blur and compare predictions on other parts of the image. The [run record](../verification/STATUS.md) separates these calculations from the earlier geometry checks.

## The last azimuth reading

The [last picture](../figures/frame-1030.png) reads 7° right. Limiting the possible readings to 6° right excludes the observed value before the comparison starts.

Including frame 1030 in the [examples](../source/azimuth.csv) changed the readings at frames 1029 and 1030. Only 1030 enters the five-frame sample. To avoid matching the new example to itself, the [digit check](../scripts/endpoint.py) compares both frames with earlier left readings of 6, 7 and 8. For both frames, 7 matches best. [Inspect the crops](../figures/labels.png).

| K2 with 3.6° baseline pitch | End below start | Apparent drop | Signed bend |
|---|---:|---:|---:|
| Limit of 6° right | 441.68442 px | 0.36119053° | −115.85278 px |
| Corrected to 7° right | 441.70173 px | 0.36120468° | −115.83281 px |

After [setup](VERIFY.md#from-the-video), run `.venv/bin/python scripts/endpoint.py`. It decodes the WMV, compares brightness-adjusted digits in rows 45–59 and columns 310–327, and refits both alternatives with the saved matches and bank readings. The extra digits show the effect of the correction. The cloud-only and bank-only fits do not use azimuth.

A different change to the inputs affects frame selection. Prepending two copies of the first image changes the fitted bend from 141.93 to 136.26 px. [Compare the sampling conventions](../work/registration/NOTES.md).
