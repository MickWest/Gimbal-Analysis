**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/docs/METHOD.md.html)**

[Gimbal Katana](../README.md) / Method

# From video frames to a numerical test

This is a recipe for a second implementation. The panorama is a way of displaying the measurements. No points are read off the finished illustration. For a check without the published answer, start with [the inputs](../source/) and this page. Save your own results before opening the comparison tables.

![Last decoded grayscale picture with dark borders, display symbols and slanting cloud bands.](../figures/frame-1030.png)

*At frame 1030 the display lettering stays upright while the cloud bands slope across the lower part of the picture. The symbols and the clouds need separate treatment.*

## 1. Decode the video

Use the WMV in [the source record](../PROVENANCE.md). Decode the video stream in presentation order, without seeking, rescaling, deinterlacing or duplicating frames. For example, from the study folder, use the following command in a program and read its standard output as bytes.

```sh
ffmpeg -v error -nostdin -i source/GIMBAL.wmv -map 0:v:0 -fps_mode passthrough -pix_fmt bgr24 -f rawvideo pipe:1
```

Each frame has 480 rows of 640 triples (blue, green, red). Use integer arithmetic wide enough for the sum. Convert to gray by rounding down `(9797 R + 19234 G + 3737 B) / 32768`. Keep the 1,031 frames numbered 0–1030. Pixel centers start at (0,0) at upper left. x increases right, y down. Positive image rotation is clockwise. Ranges written `a:b` include a and exclude b. The analysis uses whole recorded frames, so any motion between fields is a limitation.

## 2. Match patches on the clouds

Use every fifth frame. Pair it with each frame 5, 10 and 15 later within the clip. Work on float32 images with Gaussian blur σ = 1.5 pixels. If the median of the original sky sample `y=90:125, x=200:270` is at least 40, negate the blurred image to compensate for the display's polarity switch.

For each pair, start a 61 × 41 pixel template on each combination of x = 145, 187, 229, 271, 313, 355, 397, 439 and y = 289, 321, 353, 385. Require the rounded template center to be within x = 140…438 and y = 285…388, inclusive. Thus the last proposed column, 439, drops out. Use the same bounds on the return search.

1. Around (x,y) search the second image within ±min(150, 9 × frame gap + 20) pixels horizontally and ±65 vertically. Clip the search rectangle, including the template half-width and height, to `x=110:468` and `y=260:410`. Only consider complete templates.
2. Find the highest normalized correlation after subtracting the mean of each patch. Reject a peak at the search boundary. For each axis let L, M, R be adjacent scores centered on the peak. Add `(R−L) / (2(2M−L−R))` pixels, clipped to ±0.75. Use zero when `2M−L−R ≤ 0.000001`.
3. Require a peak of at least 0.82, a margin of at least 0.008 over the best peak outside the centered 17 × 17 square, and travel of at least 2 pixels. Search back from the rounded destination. Require an interior return peak within 2.5 pixels of the original center. These choices suppress weak and stationary patterns and can also discard genuine slow motion.
4. Require at least six points. Use OpenCV `estimateAffinePartial2D` with RANSAC, threshold 3 px, maximum 1,000 trials and confidence 0.995 for provisional inliers. Use one OpenCV thread, seed zero, increasing frame, gap, y then x. Refit **rotation and translation only** on at least six inliers. Start with the least-squares rigid alignment of the centered point sets. Refine with SciPy `least_squares`, soft L1 loss on each coordinate with scale 1 px. Reconsider all passing patches, keeping Euclidean error below 3.5 px. Require at least six survivors again.
5. Export a row for each accepted pair of points, including frame numbers, both locations, forward score, margin and reverse distance. Alternative filters should retain their own exports.

[Matcher](../scripts/clouds.py) · [Frame loop and CSV writer](../scripts/extract.py) · [Second forward matcher](../scripts/spotcheck.py)

## 3. Read the display for the fixed-orientation tests

The free-rotation panorama needs no display readings. For the other tests, measure on all decoded frames before taking every fifth reading.

**Azimuth.** The editable [template list](../source/azimuth.csv) identifies one frame per whole degree. To make your own, read the digits at the top center. Choose a clear frame inside each steady reading. Inspect the first and last few frames individually for brief readings. Record the frame and signed integer (left negative). Inspect the enlarged crop `y=42:62, x=297:352` for each. Keep a separate list of ambiguous readings. Compare to the [label sheet](../figures/labels.png) only after recording your own.

Subtract a Gaussian blur (σ = 2 px) from the gray frame. Retain positive values in `y=44:60, x=299:352`. Subtract the crop mean and divide by the Euclidean norm plus 1e−10. Score against each similarly normalized template by dot product. Maximize the total score across the recording by dynamic programming, beginning at −54°, ending at +7° and allowing only a hold or an increase of 1° each frame. Prefer a hold on ties. This monotonic sequence is a modeling choice. It suppresses possible reversals and the exact update frame may be ambiguous. The endpoint is imposed by the label list, so check it against the pictures separately.

**Bank.** Use the same high-pass image with both signs retained. Find the two bright arms of the attitude line around (318,182). Search angles 5°…60° in 0.25° increments and perpendicular offsets −1.5…+1.5 in half-pixel increments. Sample by bilinear interpolation at distances −73…−22 and +22…+73 along the line in unit steps. Drop the highest and lowest ten values and maximize the remaining mean.

For each arm take pixels within 4 px of the trial line and strictly inside distances (−83,−25) or (26,83) along it. Fit a line through their centroid using the principal axis of their covariance, weighting both centroid and covariance by `max(highpass−15,0)²`. Negate the angle taken modulo 180° to obtain the signed bank estimate. Average the two arms, apply a five-sample median filter, then a 31-frame quadratic Savitzky–Golay filter. Record both raw arm angles as well as the smoothed value. These are measurements of display graphics. Timing, rounding and their relation to the optical axes remain possible sources of error.

[Display measurement](../scripts/display.py) · [Template scoring and smoothing](../scripts/extract.py)

## 4. Align the frames jointly

For a patch at point p in frame i, define its panorama location as `R(θᵢ)(p − c) + tᵢ`, where c = (317.5, 241.5) is the adopted image center, R is the usual two-dimensional rotation matrix and t is the placed center. A correspondence gives two such locations. Their separation is d in pixels.

Start at frame zero with zero position and rotation. First estimate each pair's rigid transform from its accepted points using centered dot and cross products. Propagate inverse transforms from known frames to unknown ones, shortest frame gaps first. Require a connected graph. Then minimize over all matches together

```text
sum of 2 s² (sqrt(1 + d²/s²) − 1),  s = 1.5 pixels
```

Use an iteratively reweighted Gauss–Newton step. Multiply each residual coordinate and Jacobian row by `(1 + d²/s²)^(−1/4)`. Scale angle parameters by 300 per radian. Halve the step if needed to avoid increasing the objective (15 trials). Stop after 40 iterations, on no improvement, a maximum scaled step below 1e−5, or a cost decrease below `1e−8 × max(1, old cost)`. This is a local fit. Report the ordinary root mean square of the two-dimensional distances separately.

- `images` fits one angle and two translations per frame after the first. The initial axes are arbitrary.
- `bank` fixes each rotation to the measured bank B.
- `pitch3.6` fixes it to `B + atan(tan(P) sin(A))`, where A is signed azimuth and `P = (3.6° in radians) / cos(B)`. Use radians throughout the trigonometry. This is our implementation of the proposed leveling rule.
- For each fixed rule subtract its initial angle during fitting. **Rotate the fitted translations back by that initial angle** before measuring vertical travel. Refitting positions is essential. Use the same accepted matches in all three fits.
- See [experiment notes](../work/registration/NOTES.md) for the remaining selections. Subset fits start from the full set's pairwise initialization. Only selected matches contribute to the objective.

[Pose fit](../scripts/registration.py) · [Comparison code](../scripts/analyze.py)

## 5. Measure the two quantities separately

Let `D = last center − first center` and `v = current center − first center`. Compute

```text
along = (Dx vx + Dy vy) / length(D)
bow   = (Dx vy − Dy vx) / length(D)
```

Choose the first maximum absolute bow and keep its sign. One common rotation preserves both dot product and signed area. The endpoint displacement in the assumed vertical direction is instead `Dy`. Multiply by `0.35 / 428` to get the conditional angle in degrees downward. Never apply that scale to the maximum bow to infer the net pan.

**Drawing the strip.** Use the cloud-only fit, every twentieth frame and frame 1030. Use `x=112:467, y=265:408` except x = 281…355 above row 281. Level the chord with the end at left. Normalize contrast against the sky, suppress bright markings, feather the edges and bilinearly distribute each pixel into the mosaic. These display choices occur after measuring. [Figure source](../scripts/figures.py) gives all weights and mask settings.

## 6. Test the orientation assumption

Keep the accepted matches, project the aircraft’s up direction into the camera view and repeat steps 4 and 5. Change the tracker separately. The [follow-up recipe](../work/rotation/NOTES.md) specifies the projection, a check using streaks in individual pictures, a test with known rotation and shear, and the second tracking procedure. It includes the observed results.

[Reproduction and acceptance limits](VERIFY.md) · [Interpretation](Interpretation.md)
