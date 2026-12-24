**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Shape.md.html)**

# Tests of a changing optical image

[Measured outline](Glare.md) · [Measurement code](scripts/outline5.py) · [Optical code](scripts/phase5.py)

**Rotating and stretching a fixed outline leaves part of the changing shape unexplained.** A simulated point of light can produce a similar asymmetry, but the same settings miss the observed area and proportions. These tests constrain specific optical models. The cause of the rotation remains open.

![Nine enlarged crops of the Gimbal display from frame 100 to 1020](data/shape-examples.png)

*Follow the protrusion along the lower edge in frames 800, 880 and 960. The crops are enlarged seven times and brightened 1.6× for viewing.*

These tests reuse the same recording. We chose the settings after seeing the images. Comparing fits can identify failures of a specified model. It cannot establish the optical design of the camera.

## Can the same outline just rotate and stretch?

Suppose a final binary outline can be translated, rotated, sheared and stretched by any nonsingular linear map. Grant a different map at every frame. A single shape subjected to those changes has a useful invariant. Center its pixels and transform them to have unit covariance by dividing the projections on each principal axis by their standard deviations. After this step two affine copies can differ only by an orthogonal map. Their third moments can turn, but the combined magnitude below stays fixed. This applies in the continuum for a resolved contour. A change in a brightness threshold, blur, processing or the source can move the actual contour.

With standardized coordinates u and v, let mᵢⱼ be the mean of uⁱvʲ. The magnitude is √(m₃₀² + 3m₂₁² + 3m₁₂² + m₀₃²). The factors of three count the permutations of each mixed term. This statistic includes asymmetry along and across the patch. It cannot by itself identify a particular protrusion. We also measure skewness along the shorter axis, with positive direction toward the lower half of the screen.

| Black-hot frames | Short-axis skew at cutoff 30 | Combined magnitude at 15 | At 30 | At 47 |
|---|---:|---:|---:|---:|
| 385–450 | 0.010 | 0.171 | 0.147 | 0.113 |
| 600–715 | 0.143 | 0.162 | 0.186 | 0.219 |
| 730–815 | 0.241 | 0.276 | 0.299 | 0.324 |
| 835–855 | 0.299 | 0.299 | 0.355 | 0.450 |
| 890–980 | 0.251 | 0.313 | 0.316 | 0.348 |
| 1004–1030 | 0.184 | 0.237 | 0.216 | 0.247 |

[Group medians](data/outline5.csv) · [Resampling test](data/resample5.csv)

**A check on pixel sampling.** Pair 15 evenly spaced frames per interval, match their covariance matrices, transform the earlier binary silhouette, and average 4 × 4 samples at each destination pixel before a 50% cut. Try nine subpixel placements. At cutoff 30, going from 385–450 to 730–815 changes the selected early median from 0.154 to 0.154. The corresponding real later subset is 0.288. The middle 80% of simulated values spans 0.075–0.232. In reverse the transformed median is 0.275 against an early 0.154. These are descriptive ranges over related trials, with no statistical independence implied. The control uses one particular mapping of principal axes and binary pixel footprints. It does not simulate reimaging a continuous intensity pattern.

**Implication.** Resizing the original shape is a poor account of the *growth* of the protrusion. From 730–815 to 890–980 the magnitudes are much closer despite a large ratio change. This leaves room for stretching as a partial account of that later change. A successful glare model would need a second effect to change the intensity distribution. The same problem faces a rigid physical silhouette in the image plane. A 3D object changing aspect could alter the visible outline.

## Can a point source make an uneven image?

As an example, apply coma to a point source with a tapered pupil. Coma changes the phase of light passing through different parts of the aperture. Here it acts along the short axis. In a rotating optical assembly the imbalance could turn with the rest of the image. This calculation works in the local axes of that assembly. It supplies no history of pod rotation or coma.

| Coma coefficient, waves | Area, display px | Axis ratio | Short-axis skew | Signed difference of extents, px |
|---|---:|---:|---:|---:|
| 0 | 214.0 | 1.99 | 0.000 | 0.00 |
| −0.25 | 232.8 | 1.85 | 0.112 | 1.12 |
| −0.30 | 242.3 | 1.77 | 0.182 | 1.85 |
| −0.35 | 252.8 | 1.69 | 0.245 | 2.12 |
| −0.40 | 264.3 | 1.61 | 0.305 | 2.53 |

**What succeeded.** At −0.35 waves the skew is similar to the observed 0.241 and 0.251 in two late intervals. The difference of the distances to the two most extreme short-axis edges, measured from the [centroid](README.md#terms-in-the-tests), is about 2.1 pixels. This gives the right scale. It is a different estimator from the earlier local tip measurement. Reversing coma reverses the side. Rotation alone would preserve the strength of the distortion.

**What failed.** At the same setting, the modeled area increases **18%** and the ratio falls too far. The nominal zero-coma shape is already rounder than the early measured one. Forcing area back to 214 px at −0.35 waves requires raising the cutoff by 42%, and the ratio falls further to 1.55. That forced branch spends a free setting at every phase. It cannot serve as evidence of a camera gain rule. These tests show why an optical possibility and an adequate explanation of the whole sequence are different questions.

### Repeat the optical calculation

The model follows the [intensity formula for a point source](https://wp.optics.arizona.edu/visualopticslab/wp-content/uploads/sites/52/2016/08/Section1.5Notes.pdf#page=11) and uses the unnormalized [coma polynomial](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2013/Archive/EECS-2013-206.pdf#page=93) y(3r²−2) on a unit disk. The coefficient is in waves at 4.35 μm. It is not [RMS](README.md#terms-in-the-tests) wavefront error. For each wavelength multiply the pupil amplitude by the corresponding complex phase, square the Fourier magnitude, and sum intensities with the wavelength-dependent sampling correction. The scene is a single point of fixed total power.

We borrow design assumptions from the earlier local shape study. Use a 0.18 m circular pupil with a cosine-squared taper beyond 0.34 of the radius on the short axis, five equally weighted wavelength samples in 3.7–5.0 μm, 0.35° over 428 pixels, and Gaussian blur of 0.70 display pixels. These are illustrative assumptions. We fit the cutoff once at zero coma to give 214 px of area. The [full sweep](data/phase5.csv) includes 25 signed phase values and two other fixed cutoffs. The example was selected after looking at the results. The binary cut represents one contour of a bright image. It omits the real display chain, gain history, edge enhancement, interlacing and alternating polarity. No inferred pod state sets its phase.

### Changing the taper

Move the start of the taper from 0.34 to 0.21 of the radius. With the fixed cutoff again set at zero coma to give 214 pixels, the [alternative sweep](data/alternate5.csv) can closely match three observed axis ratios in sequence. This is a deliberately selected example after viewing the results. The phase values were assigned to those intervals. No measurements of the pod specify them.

| Frames for comparison | Phase in waves | Ratio, video / model | Area, video / model | Short skew, video / model |
|---|---:|---:|---:|---:|
| 730–815 | 0 | 2.23 / 2.23 | 216 / 214 | 0.241 / 0.000 |
| 890–980 | −0.35 | 1.83 / 1.84 | 214 / 250 | 0.251 / 0.298 |
| 1004–1030 | −0.25 | 2.03 / 2.03 | 220 / 232 | 0.184 / 0.155 |

Video ratio and area use [the half-contrast contour](data/shape.csv). Skew uses [cutoff 30](data/outline5.csv). The two contours are close in area here, but distinct. This point response could change proportions without stretching the cloud field geometrically. It misses the early imbalance and overpredicts later area. The attractive ratio fit is insufficient.

### A single interval at a fixed cutoff

For the same 0.21 taper, choose −0.30 waves of coma and a fixed cutoff of **1.25 times** the reference in [the sweep](data/alternate5.csv). We selected this row after seeing the results. Compare the [940–980 medians at cutoff 30](data/strip.csv). The simulation supplies one conditional image in the pattern’s own axes. The video row summarizes 41 adjacent frames.

| Measure | Video | Simulated point |
|---|---:|---:|
| Area in square display pixels | 215 | 215.19 |
| Axis ratio | 1.836 | 1.824 |
| Short skew | 0.249 | 0.267 |
| Difference of full short-axis extents, px | 1.83 | 1.97 |
| Mixed moment, mean of u²v | −0.102 | −0.171 |

Use the full short-axis extent here. In [tips5.py](scripts/tips5.py) take the median of max(v) + min(v) over frames 940–980 before selecting a central strip. For the mixed moment, use the same mean on standardized long and short coordinates in the simulated connected region and WMV mask. The match is close on four summary statistics but weaker on the distribution of pixels away from the tips. The same fixed cutoff at zero coma gives area 188.56 and no imbalance. A hand-selected point response offers a useful existence example. It does not predict the time sequence or prove that the target was a point.

### Point response at different angles

To test how the ratio can change at nearly constant area, set the taper start to 0.11 and combine it with an even phase error fixed relative to the display. In the pupil’s local coordinates the phase in reference waves is 0.25 × [r² + (x cos ψ + y sin ψ)²] with ψ = 66° minus the imposed pupil angle. Set the threshold to get 214 square pixels at pupil angle 46°. All these choices were made after examining this recording. There is no evidence for this specific prescription in the instrument.

The [simulated angular sweep](data/cylinder5.csv) gives ratios 2.288, 2.196, 2.017, 1.850 and 1.976 at input angles 46°, 36°, 18°, −37° and −59° with no coma. Area stays close to 214. The shape remains symmetric. **This is the strongest example here for the ratio by itself.**

For a direct check on the combination, add coma to this same example. At 36° and −0.30 waves, short skew reaches 0.239. The corresponding ratio falls to 1.928 and area rises to 239.5 px. The cutoff-30 measurements in 730–815 were 0.241, 2.241 and 211.5 px. Once again an encouraging match for one feature misses others. This is a small sweep, with no claim that all phase errors have been tested.

### Comparison on the same frames

The [calculation](scripts/ratio5.py) compares three ratio-only descriptions with cutoff-30 video measurements. The oblique stretch here has no tip transfer. For the even phase example, interpolate the simulated ratio at the observed output angle on the −70° to +60° pupil sweep in steps of 2°. Every measured angle falls within the sweep. Neither varying model predicts the angle or when the patch turns.

| Ratio RMS error | Constant | Oblique stretch | Even phase |
|---|---:|---:|---:|
| 535 frames in the four fit windows | 0.171 | 0.079 | 0.087 |
| 97 frames in gaps 816–889 and 981–1003 | 0.189 | 0.132 | 0.157 |

[Detailed scores](data/ratio5.csv). All frames were available during development. The gaps test interpolation within this recording.

## How precise is the 1.91-pixel match?

Estimate the length difference between tips by transferring some area from one end of the short axis to the other. At fixed black-hot cutoff 30 in frames 940–980 the transferred amount is about 4.57 square pixels. The same area added to a narrower tip makes a longer projection. The approximation divides twice that amount by the assumed width, then subtracts the effect of recentering. We varied both the width in the model and the width of the strip in which we measured the two ends.

| Width in pixels | Recorded difference | Calculated difference | Median absolute frame error |
|---:|---:|---:|---:|
| 2.6 | 1.91 | 2.89 | 0.88 |
| 3.6 | 1.91 | 1.91 | 0.33 |
| 4.6 | 1.83 | 1.36 | 0.52 |

The [independent calculation](scripts/tips5.py) reproduces all six pairs of medians in [the strip calculation](data/strip.csv) at width 3.6. The apparent exact match at 940–980 depends on the choice of width and on comparing medians. The [complete results](data/tips5.csv) include the error for each window. A test with a measured pupil should predict the width and the two-dimensional profile.

## Further controls

**Combining the two mechanisms.** The −0.35 wave point example has ratio 1.688. A linear stretch with principal multipliers 1.056 and 0.947 could raise it to at most 1.89, even if aligned favorably. The bound follows by multiplying the ratio by the largest divided by the smallest multiplier. At a similar skew in frames 730–815 the observed ratio at cutoff 30 is 2.24. An area-preserving stretch also keeps the excess area. The two calculations cannot just be chained together unchanged. Real and simulated cuts are not calibrated to the same radiance.

**The clouds as a control.** A uniform stretch that acts on the whole scene must also change the direction of cloud motion. Assume horizontal flow in the projected-up frame. Use frames 0–699 in the [leveled motion table](data/leveled-motion.csv). Relative to the stretch axis at 63.2684°, the new direction of a vector at x is atan2(exp(−2g) sin x, cos x), with g = 0.0548164. [Recomputing the error](data/flow5.csv) raises RMS from 0.922° to 3.618°. Remove the mean error separately for each model and the comparison is 0.673° to 0.780°. A global distortion is in tension with an independently fixed horizon and camera alignment. Fitting offsets of −0.630° and −3.533° weakens the test considerably. A bright-source-specific effect need not distort the whole scene.

**Finite tips.** The original signed transfer places area at mathematical points. A second calculation removes a strip just inside one end and adds it just beyond the other. With thickness δ = 4.57/(3.6 × 3.15) = 0.403 in short-axis standard deviations and centroid shift m = 0.10, the recentered variance is 1 + mδ − m² = 1.030. The point approximation gave 0.990. Holding long-axis variance fixed, the ratio multiplier is 1/√1.030 ≈ 0.985 rather than 1.005. The sign changes, yet the change stays small. A rectangular patch is still a geometric construction.

**Two passes through equal absolute azimuth.** At −6° and +6° the proposed ramp reaches the same maximum. Its modeled third-moment magnitude is 0.311 at both. The [measured cutoff-30 values](data/paired5.csv) are 0.311 and 0.191. At cutoffs 15, 30 and 47 respectively, the short-skew differences are 0.019, 0.082 and 0.119. The table includes all shared integer bins. The differences vary and occasionally reverse. The two 6° intervals contained only 13 and 17 frames. The displayed azimuth is rounded and the attitude and time have changed. This tests the particular ramp, with no assumption that the true pupil state was identical.

**Matching area across frames.** Choose the brightness level per frame giving the nearest area to 210 pixels. The [resulting short-axis skew](data/area5.csv) still rises from 0.018 to 0.136 to 0.240 in 385–450, 600–715 and 730–815. The nearest-215 check gives 0.017, 0.136 and 0.247. A shift of the threshold alone on one unchanged pattern struggles. The 210-pixel result just before the display change is −0.016. Afterward it is 0.032 at 385–410 or 0.018 over 385–450. The long axis has a different imbalance. A measurement of one axis cannot substitute for the complete outline.

## Reproduction

Run from the Claims folder using the [media environment](Reproduce.md). The optical simulation only needs NumPy and SciPy. The contour test and the strip calculation read the WMV.

```sh
python3 scripts/outline5.py
python3 scripts/phase5.py
python3 scripts/phase5.py --alternate
python3 scripts/phase5.py --cylinder
python3 scripts/ratio5.py
python3 scripts/strip.py > out/strip.csv
python3 scripts/tips5.py
python3 scripts/paired5.py
python3 scripts/controls5.py
for name in outline5 resample5 phase5 alternate5 cylinder5 ratio5 strip tips5 paired5 area5 flow5
do
    cmp "data/$name.csv" "out/$name.csv"
done
```
