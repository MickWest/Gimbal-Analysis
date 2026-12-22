# Did the object reverse, was it close, and what rotated?

[Claim index](Claims.md) · [Claim wording and passage times](source/claims.psv) · [Repeat the numerical checks](../tests/test_outcomes.py)

The [combined argument](Claims.md#c60) draws on the same recording for all three tests. The image turns while one nearby model is moving slowly. The timing, cloud motion and changing outline leave **the actual path and the cause of the rotation undetermined**. Each result below applies to the specific prediction tested.

## Reversal and rotation

**[C38](Claims.md#c38) predicts an exact match. The default reconstruction starting at 8 nautical miles (NM) contradicts that prediction for a ground reversal.** Even allowing the whole interval from 10% to 90% of the third image turn, the [ground velocity along the track](data/model.csv) changes sign too early, at model frame 771. The air-relative component changes sign later, at 941.

| First WMV picture on the model clock | Third turn, 10% to 90% | Rotation at 891 | Rotation at 931 |
|---|---:|---:|---:|
| 1, matching first pictures | 868–925 | 50% | 97% |
| 3, applying the [Figure 9 alignment](../Studies/Reconstruction/docs/Verify.md#the-image-clock) | 870–926 | 46% | 98% |

The table uses the [main axis measurement](Methods.md#axis). The lowest average horizontal airspeed in [Figure 7](FrameTiming.md) covers frames 881–981. That window overlaps the turn. Centering it moves the marker from 891 to 931 without changing the speed. Neither velocity reversal falls inside the turn under [nine ways of measuring the patch](data/axis.csv) on either clock. [Other model settings](../Studies/Reconstruction/timing/docs/Sensitivity.md) change the timing.

**The [radar path](Claims.md#c27) and the radar timing in C38 remain undetermined.** The [reported reversal](../Studies/Reconstruction/docs/Graves.md) lacks a synchronized sequence of radar positions for comparison.

## Downward pan

**[C18](Claims.md#c18) gets conditional support for an apparent drop of about 0.4°.** Using [the same cloud matches](../Studies/Katana/README.md), multiply each [frame center’s downward displacement](data/orientation_paths.csv) by the assumed scale of 0.35° per 428 pixels.

| Leveling rule | Deepest drop | Drop at the end |
|---|---:|---:|
| Bank plus pitch | 0.366° | 0.361° |
| Projected aircraft up | 0.042° | 0.035° |

The physical pan remains undetermined. Neither rule has an independent calibration, and the moving observer sees clouds at finite distances.

**The cloud measurements do not establish proximity as [C19](Claims.md#c19) claims.** A turn starting at 32 NM fits local motion and the panorama better than the prescribed 4, 6 and 8 NM reversals in [45 of 45 comparisons](data/pairs.csv). The solver reported success for both fits in 32 pairs. [Every reversal fit reached a parameter limit](../Studies/Reconstruction/README.md), so the ranking leaves other nearby paths open.

**[C29](Claims.md#c29) also predicts independent confirmation of a climb.** In [Figure 9](../Studies/Reconstruction/cloud-test/Gimbal-Figure9.md), the 8 NM path climbs and the 30 NM path stays level. Both give the same viewing directions. Against a fixed background, their predicted displacements agree within a millionth of a pixel at [all 25 samples](data/figure9.csv). The observed rise cannot distinguish them.

## Rotating glare

**The patch did not stay at a fixed angle to the frame.** The measured axis drifts 3.46° clockwise in the first 20 seconds ([C40](Claims.md#c40)). All nine [pixel selections](../Studies/Rotation/README.md) give clockwise changes, from 2.32° to 4.98°. The [edited border comparison](Crosschecks.md#measure-the-edit-itself) also supports [C42](Claims.md#c42) and the narrow interpretation of [C43](Claims.md#c43). The angle between patch and border changes.

**The outline also changed shape as it turned.** Rotation alone preserves proportions. Comparing [black-hot frames 385–715 and 890–980](data/shape.csv), counted from zero, the median long-to-short axis ratio falls from 2.22 to 1.83. Both intervals have a median area of 214 pixels.

**The tests cannot tell whether glare, physical rotation or both caused the turn** ([C04](Claims.md#c04), [C49](Claims.md#c49), [C50](Claims.md#c50)). Glare formed before the optics rotate the image could turn relative to the displayed border. [Point-source simulations](Shape.md) reproduce some asymmetry but miss other changes. Testing the mechanism requires independent pod angles and measurements of a known source through the same optics.

**Whether timing alone weighs against glare ([C39](Claims.md#c39)) remains untested.** First predict the turn times under each explanation without fitting them to the [four observed turns](../Studies/Rotation/README.md).

Run `python3 -m unittest discover -s tests -p test_outcomes.py` from the repository root to check the comparisons against the saved tables.
