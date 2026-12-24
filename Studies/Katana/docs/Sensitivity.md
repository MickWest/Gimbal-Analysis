**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/docs/Sensitivity.md.html)**

[Gimbal Katana](../README.md) / [Checks on the panorama](Checks.md)

# How stable are the bend and the drop?

The **direction of the drop** survives the alternative selections below. The **time of greatest drop** moves by seconds. The **size of the bend** is sensitive to small differences in how successive frames are rotated. These are exploratory checks chosen after seeing the original result. They use the same recording and many of the same measured points.

These tests vary the measurements **within** the original leveling model. The [follow-up on the 26° discrepancy](Rotation.md) changes the model itself. That change moves the apparent drop from 0.361° to 0.035°, well outside the spread below.

![Cumulative rotation used by the alternatives and the later part of five bank plus pitch paths](../figures/diagnostics.png)

*Top, rotation applied to register each frame, measured from the first frame. Bottom, detail starting at frame 500. Each curve uses the 3.6° baseline pitch and shows the displacement from frame zero. The dots mark the maximum of each fitted series.* [Plot data](../results/diagnostics.csv) · [Code](../scripts/diagnostics.py)

## Rotation and residuals

Subtract each path’s frame-zero `rotation_deg` from its subsequent values. At frame 435, the cloud fit has turned −20.02° against −8.20° with bank and pitch. By the last frame, those changes are **−29.94° and −4.34°**. The cloud fits using only five-frame gaps or only longer gaps give −28.60° and −30.01°. A constant offset cancels in this subtraction. It cannot reconcile the trends. These are the rotations applied by the fits. Neither curve is an independent measurement of absolute camera roll.

How can the RMS errors be so similar? They measure the separation of matched points in *nearby* frames. Small local errors can accumulate. To look for a pattern, subtract the later registered y from the earlier one for each match, positive downward. For pairs 15 frames apart, compare starting columns 145 and 313 on the same starting row. Subtract the error at 313 from that at 145. Average over shared rows in each pair, then give each pair equal weight.

| Fit | Pairs with positive difference | Mean difference |
|---|---:|---:|
| Bank plus pitch | 101 of 147 | +0.387 px |
| Clouds alone | 50 of 147 | −0.226 px |

[Signed errors by place and time](../results/residuals.csv) · [Paired columns](../results/columns.csv). These observations overlap. The contrast could reflect biased patch selection, cloud deformation, perspective or orientation error. This test alone cannot select the cause. The cloud fit has more freedom to rotate.

## How well do the clouds constrain the bend?

Take the cloud-only rotations. Add `a × frame / 1030` degrees to each and refit translations. This deliberately alters **relative** rotations. It differs from [turning the finished picture](Interpretation.md#two-operations-anyone-can-compare). The final ramp was selected to make the curve nearly straight.

| Final added turn | Signed bend | RMS point error | Sum of robust losses |
|---|---:|---:|---:|
| 0° | +141.93 px | 1.377 px | 11,565 |
| 6° | +93.83 px | 1.380 px | 11,597 |
| 12° | +46.00 px | 1.387 px | 11,693 |
| 18° | −7.09 px | 1.398 px | 11,853 |

The free solution fits these points better. A selected drift of just under 0.09° per five-frame step nearly removes the bend for about 0.021 px more RMS error. This demonstrates sensitivity. It does not show that this drift occurred or that the difference in fit is statistically negligible.

**Use less horizontal coverage.** Allow the rotations to vary again. Select by the first point’s x coordinate, fit one group, then calculate the RMS for the other group with those same placements.

| Starting columns | Pairs | Bend | RMS used | RMS other | Iterations |
|---|---:|---:|---:|---:|---:|
| x ≤ 229 | 4,986 | +203.31 px | 1.235 px | 1.784 px | 70 |
| x ≥ 271 | 3,193 | +245.84 px | 1.375 px | 1.857 px | 191 |

Both fits connect all 207 frames. Both keep the sign but change the magnitude considerably. Narrow patch coverage reduces the distance over which a rotation can be distinguished from a translation. These groups share pixels and start from the full solution. The other columns are a diagnostic, not a blind test.

[Data](../results/conditioning.csv) · [Separate solver](../scripts/conditioning.py). Start at the fitted cloud path, fix the first pose and use the [same loss](METHOD.md#4-align-the-frames-jointly). This solver uses complex coordinates, full reweighted Gauss–Newton steps and 300 units per radian. Stop before applying a step below 1e−6 in every scaled component. Reject a disconnected selection or failure to converge in 500 iterations. The tighter stop and extra iterations matter for the column fits.

## When does the path level off?

Keep the same pitch formula. For the first two variations select by the first point’s y coordinate and refit positions. For the next two keep all points, estimate bank separately from each arm of the display line, and apply the [same filtering](METHOD.md#3-read-the-display-for-the-fixed-orientation-tests). Then recalculate orientations and refit positions.

| Selection | Net drop | Apparent angle | Frame of greatest drop |
|---|---:|---:|---:|
| All points, both arms | 441.70 px | 0.3612° | 775 |
| Upper, y < 337 | 451.85 px | 0.3695° | 815 |
| Lower, y ≥ 337 | 426.94 px | 0.3491° | 725 |
| Left arm | 433.07 px | 0.3541° | 775 |
| Right arm | 450.35 px | 0.3683° | 995 |

In the main fit frames 815 and 995 are just 0.135 and 0.509 px above the low point. Use the [last column of the data](../results/diagnostics.csv) to check. The maximum varies over about nine seconds across the alternatives. These fits give little support for dating a physical turn to one frame. The angle spread is a sensitivity test, not a confidence interval.

## A different way to add the shifts

Use [five-frame pairs](../results/five_frame_shifts.csv) only. Rotate each patch’s offset from the adopted center with the bank or bank-plus-pitch rule. Before applying any fitted translation, subtract the later vertical offset from the earlier one. Take the median rise over the matches in each interval. Sum those medians and multiply by 0.35 ÷ 428.

For each rule the median rise is positive in **all 103 intervals** from frame 0 to 515. Bank plus pitch gives 0.3352° in that half and 0.0256° in the rest. Only 68 of the final 103 intervals have a positive rise. Bank alone gives 0.2244° then 0.0043°, with 53 positive later intervals. Thus most of the net change occurs early. The method reuses the matched points and rotations and adjacent intervals share observations.

## Center or target?

For frames 975 to 995 the center drops **5.27 px** with bank plus pitch. Measure a different point. Take the largest eight-connected dark region in columns 280–359, rows 210–263, and apply the same fitted poses to its unweighted pixel centroid. With grayscale below 10, 20 and 30, the respective drops are **0.215, 0.345 and 0.205 px**. [Measurements](../results/centroids.csv) · [Code](../scripts/geometry.py).

This interval was chosen after inspecting the recording. The shape can change and the centroid need not correspond to a fixed physical point. It shows why a path of frame centers must be distinguished from the apparent motion of the target, particularly over short intervals.

## Repeat these checks

After [setup](VERIFY.md#from-the-video), run `.venv/bin/python scripts/sensitivity_checks.py` to use the saved matches and placements and decode the WMV for the centroid test. The full `scripts/reproduce.py` rebuilds the inputs to these checks too. [Numerical comparisons](../scripts/sensitivity_checks.py) and [geometric examples](../results/geometry.json) are included. [What these tests mean for distance](Interpretation.md#what-would-rule-out-a-distant-jet).
