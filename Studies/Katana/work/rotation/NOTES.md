**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/work/rotation/NOTES.md.html)**

[Katana](../../README.md) / [Results in plain language](../../docs/Rotation.md) / [Rerun](../../docs/VERIFY.md#rotation-study)

# A check on the orientation of the Gimbal panorama

We knew the disputed measurements and the possibility that projecting the aircraft’s up direction would give a smaller drop. The following checks are diagnostics on the same video. They were not preregistered.

![Reading right to left, the frame center drops 0.72 px with projected aircraft up and 6.06 px with bank plus pitch.](../../../../images/leveling-step.svg)

*The first [five-frame step](../../results/orientation_paths.csv) shows why the choice of up matters. Read the motion from right to left.*

## The two predictions

Use `bank_deg` and `azimuth_deg` every fifth row starting at frame zero from [display.csv](../../results/display.csv). Let B be signed bank (left negative), A the displayed azimuth (right positive), P the assumed pitch `3.6° / cos B`, and E a nominal elevation of −2° suggested by the [left display readout](../../figures/frame-0.png). Treat A as a horizontal bearing relative to the nose. Treat E as fixed **for calculating roll only**. Neither the exact sub-degree elevation nor the pitch is being read from the recording. Convert angles to radians before trigonometry.

**Additive rule.** The existing implementation of the [proposal](../../PROVENANCE.md#s3--the-statements-tested) applies `B + atan(tan P × sin A)`. Keep that calculation intact.

**Projected up.** Define axes pointing right, forward along the horizontal heading, and up. After pitch and bank, the aircraft up vector U has components in these axes. Define horizontal right R and local vertical V in the plane perpendicular to the line of sight.

```text
U = (sin B, −cos B sin P, cos B cos P)
R = (cos A, −sin A, 0)
V = (−sin A sin E, −cos A sin E, cos E)
turn applied to the image = atan2(U · R, U · V)
```

Dot products remove the part of U along the sightline. This model assumes the displayed vertical tracks the projected aircraft up direction. On a view horizontally forward with zero pitch this gives B. Looking horizontally 90° to the side, still with zero pitch, it gives zero for the banks here. With bank zero and pitch 4°, the left and right side views give −4° and +4°. [Program and controls](../../scripts/orientation.py). Actual stabilization or display logic could follow a different rule.

Apply each angle series to the same accepted matches and [refit positions](../../docs/METHOD.md#4-align-the-frames-jointly). Use the same adopted center, sign and angular scale. [Every placement](../../results/orientation_paths.csv) · [Fit statistics](../../results/orientation.json).

## Turn each step

For consecutive sampled frames use **projected** center differences dx and dy. Let δ be the average of the two values of `additive_deg − projected_deg` at the ends of that step. The changed y component is `dx sin δ + dy (cos δ − 1)`. Sum the two terms separately, then compare with the difference in fitted y displacements. Read `mix_x_px`, `mix_y_px` and `difference_px` at frame 1030 in [orientation.csv](../../results/orientation.csv). This midpoint approximation uses the already fitted path. The 0.20 px remainder measures agreement with that approximation, not accuracy against a true horizon.

## How close to zero?

Recompute the projected rule one change at a time, always refitting all positions. These are sensitivity choices, not a distribution of possible errors.

| Change to projected rule | Apparent drop |
|---|---:|
| None | 0.03451° |
| Constant 3.6° pitch instead of dividing by cosine of bank | 0.01946° |
| Pitch baseline 2.6° or 4.6° | 0.00186° or 0.06747° |
| Assumed elevation −1.5° or −2.5° | 0.03686° or 0.03228° |
| Bank reading offset −0.5° or +0.5° | 0.05999° or 0.00909° |

A **common turn of the finished panorama** is a different experiment. Put the [projected fit’s](../../results/orientation.json) `x = −4208.994` and `y = 42.200` in [the endpoint equation](../../docs/Interpretation.md#two-operations-anyone-can-compare). Setting y′ to zero gives `atan(42.200 / 4208.994) = +0.5744°` clockwise, versus +6.063° for the additive result. This makes no claim about the probability of such offsets.

## Measure streaks in one frame at a time

Use all 207 [decoded](../../docs/METHOD.md#1-decode-the-video) grayscale pictures selected for registration. In each, subtract a 9 × 9 median from the original. Exclude pixels more than 25 levels above that median and their eight-pixel neighborhoods (17 × 17 square). Blur the original at σ = 2.5 px and calculate centered derivatives on the full grid. Use the unmasked pixels in `x = 125:446` and `y = 282:390` with upper bounds excluded. With x right and y down, for each pixel form `z = gradient_y − i gradient_x`.

```text
orientation statistic = sum(z²) / sum(|z|²)
streak angle = half the argument of the statistic
```

A horizontal stripe has horizontal orientation 0° and a vertical intensity gradient. Squaring makes the result insensitive to contrast polarity. The statistic’s magnitude, exported as `texture_coherence`, measures directional concentration. Use equal weights for frames, wrap angular differences into [−90°, 90°) and report RMS of streak angle plus the applied turn. No orientation or cloud motion enters the estimator. For a relative comparison, subtract each model’s doubled-angle circular mean residual before RMS. The JSON field `best_offset_deg` is the **residual to subtract**.

| Grayscale treatment | RMS with additive rule | RMS with projected up |
|---|---:|---:|
| Full frames, σ = 2.5 | 5.36° | 2.25° |
| σ = 1.5 | 4.96° | 2.55° |
| σ = 4 | 5.79° | 2.16° |
| Even rows only, interpolate odd | 5.22° | 2.38° |
| Odd rows only, interpolate even | 5.39° | 2.25° |

The even and odd tests use the full-frame symbol mask and interpolate each missing row from adjacent retained rows before smoothing. These are neither new observations nor proof of field timing. Synthetic sinusoidal stripes at −30°, 0°, +20° and +40° check the sign and recover their orientations within 0.08°. [Controls, RMS and relative residuals](../../results/orientation.json) · [Measurements](../../results/orientation.csv). Real streaks could be slanted. Cloud evolution, motion blur and sampling may bias both this statistic and patch tracking.

## Measure the local turn

[Program](../../scripts/flow_gradients.py) · [All pairs](../../results/flow_gradients.csv) · [Summary](../../results/flow_gradients.json). Rotate each endpoint by the appropriate correction, then center the two point sets independently for each pair. Let X and Y contain the earlier and later coordinates, one point per row. Fit `Y ≈ X Mᵀ` by ordinary least squares. Reject rank-deficient layouts and reflections. For `M = [[a,b],[c,d]]` the horizontal and vertical turns are `atan2(c,a)` and `atan2(−b,d)`. If this were just rotation and uniform scaling we would have `b + c = 0`.

For the best rigid angle, use `atan2(H21 − H12, H11 + H22)` where `H = Yᵀ X`. This weights each measured point equally within its frame pair. Substituting M for H gives the turn of the closest rotation to M with equal weight on both axes. The results can differ because the cloud patches cover a wide, shallow region. Average over pairs with equal weight, separately by gap. Clockwise **forward** motion has positive sign. Registration applies its inverse.

| Additive rule | Pairs | Mean turn of horizontal | Mean turn of vertical | Mean rigid turn | Negative b + c |
|---|---:|---:|---:|---:|---:|
| 5 frames | 206 | 0.103° | 0.160° | 0.121° | 106 |
| 10 frames | 205 | 0.186° | 0.525° | 0.263° | 139 |
| 15 frames | 202 | 0.280° | 0.890° | 0.402° | 144 |

For 15-frame gaps after projection, the mean turns are 0.123° and 0.772° with a 0.263° rigid turn. The disagreement between axes grows with gap and persists under both choices. A common scale alone cannot cause it. Tracking and acceptance filters vary with gap. The counts are descriptive, not independent trials.

The five-frame chain is a useful arithmetic cross-check. The measured inverses sum to −24.93° after additive leveling and −15.62° after projection. Add each rule’s own change and both give −29.27°. **They must agree** because the imposed rotations of shared intermediate frames cancel. This cannot choose a leveling rule. The difference from the global free fit of −29.94° is expected because that fit includes longer gaps and a robust loss.

## Plant a known rotation

[Program](../../scripts/shear_control.py) · [Measurements and controls](../../results/shear_control.json). This test begins after feature selection. Preserve the measured first points, chosen frame pairs and the projected-up fit’s positions t and angles θ. With c the adopted center and R the planar rotation, make exact matching patches, then perturb the second point in leveled coordinates.

```text
u  = R(θi)(p − c)
v₀ = u + ti − tj
z  = (u + v₀) / 2
v  = v₀ + k Δt cos E [sin A (zy, 0) − sin E cos A (zx, 2zy)]
q  = c + R(−θj)v
```

A is the pair’s mean displayed azimuth, Δt is its gap in frames × 1001 / 30000 seconds. The first term imposes horizontal shear. The optional second term adds expansion. The signs and scale come from the first-order local motion of a flat layer below a level observer. For a feature a small angle lower in the view, inverse depth increases by about `cos E / h` per radian, with h the height difference. Multiplying by lateral speed gives the shear factor. k has units of inverse seconds and represents speed divided by height difference in that illustration. These are perturbations to point pairs. They do not simulate a complete scene, pass through tracking or identify h.

Refit all 207 free poses. At k = 0 the test must recover the planted relative rotations to 1e−6°. For context, subtract the pair means of `v − u` and `(u + v)/2`. Regress the first on the second multiplied by Δt. Pool points by starting frame before and from 515. The sum of the two off-diagonal slopes cancels a rigid turn. Units are per second.

| k | Turn recovered, shear only | With expansion | Shear-only early slope sum | Late |
|---|---:|---:|---:|---:|
| 0 | −13.65° | −13.65° | 0 | 0 |
| 0.025 | −17.89° | −17.52° | −0.0165 | −0.0044 |
| 0.05 | −22.04° | −21.29° | −0.0330 | −0.0088 |
| 0.10 | −29.89° | −28.39° | −0.0660 | −0.0177 |
| Observed matches | −29.94° free | — | −0.0336 | −0.0058 |

The k = 0.05 example is interesting because one statistic resembles the early measured value. This is an after-the-fact comparison, not a measured speed or height. Late five-frame matches even give a **positive** sum of +0.0201/s, while longer lags are negative. k = 0.10 comes close to the total turn but overshoots both pooled sums. The mismatch is evidence against treating this particular shear alone as a full explanation.

## Repeat with a different tracker

[Code](../../scripts/track_check.py) · [Summary](../../results/track_check.json) · Matches for [31](../../results/lk_31.csv), [41](../../results/lk_41.csv) and [51](../../results/lk_51.csv) pixel windows.

For each fifth frame take `x = 110:468, y = 268:400`. Correct the display polarity. Subtract a 10 px Gaussian blur from a 1.5 px blur, multiply by five, add 128 and clip to bytes. Initialize shifts by whole-crop correlation between consecutive samples. Sum those shifts to seed 10- and 15-frame pairs. Find up to 80 Shi–Tomasi corners per starting crop (quality 0.01, minimum distance 15 px, block 9). Use OpenCV `calcOpticalFlowPyrLK` with window widths of 31, 41 and 51 px, `maxLevel=1`, `minEigThreshold=1e−5` and `OPTFLOW_USE_INITIAL_FLOW`. Add the seed to the starting point for the forward pass. Subtract it from the forward result for the reverse pass. Check the reverse track.

Require both points inside the crop margin of `floor(width/2) + 3` pixels, successful tracks both ways, return error ≤1 px, seed disagreement ≤10 px, displacement ≥2 px, forward error ≤22, then deviation from median displacement <4 px. Require six survivors per pair. Pass their coordinates through the same pose solver. No original point coordinates or fit results guide selection. The same video, grayscale conversion, instrument readings and final fit are shared. Motion filters may suppress real deformation. Different windows reuse features.

[How to check the results](../../docs/VERIFY.md#rotation-study)
