**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/RedLine.md.html)**

# Do the horizon arms follow the patch?

[Compare five moments](RedLine.html) · [Half-speed movie](../Media/README.md#horizon-arms-and-the-dark-patch-at-half-speed) · [Red-line clip fingerprint](source/red-line.sha256) · [Measurement summary](data/red-summary.json)

https://github.com/user-attachments/assets/4439c5bf-adcc-4348-b93e-91c23503d614

**Yes, there is a visible overlap. The arms rise about twice as far as the dark patch.** With the patch held still the arms still rise by 2.7–2.8 native pixels. The apparent rise of the patch against the clouds is smaller and starts earlier. Neither the graphic nor the measured patch height supplies a range or a time for reversing direction.

## The claim about the red line

In [a post dated 22 December 2026 UTC](https://x.com/MvonRen/status/2135258537400189165), Marik von Rennenkampff points to the artificial horizon rising above a red line during the long rotation. He argues that the rise shows a climb and ties the rotation to the modeled reversal. The [file fingerprint](source/red-line.sha256) identifies the copy measured here.

The red guide makes the timing claim testable in a second edit. The main ideas were already in [C22](Reader.html#C22), [C23](Reader.html#C23), [C29](Reader.html#C29), [C37](Reader.html#C37), [C38](Reader.html#C38), [V18](Reader.html#V18) and [C60](Reader.html#C60). We test this edit separately from the 94 claims in the original presentation.

**Strongest interpretation.** Suppose the same lower source really was approaching at the rate in the nearby solution, with observer height constant. If the source held its height the sightline would steepen downward. A level or rising sightline while closing would imply a climb. Seeing an apparent rise during a prolonged change of orientation, near minimum calculated airspeed, is consistent with that sequence. The remaining questions are how closely the arms follow the source, what fixes closure, and which event is being timed.

![Reconstruction at WMV 924 showing a rising pair of arms with the patch fixed in the lower left](data/RedLine.png)

The replay is our reconstruction from the [released WMV](../Studies/Katana/source/GIMBAL.wmv). We added the leveling, alignment, guides, measurements and replay. The separate 3D example is from the [paper and its code](Methods.md#track). The replay uses no 3D target path. Its red and blue guides use the positions at WMV 867 so that their displacements are easy to compare. They do not copy the author’s choice of red-line height.

## Measure the red-line edit

[Edit measurements](data/red-edit.csv) · [Five comparable frames](RedLine.html)

Use the foreground moving tile. The other copies are fixed. Track the bright horizontal arms on either side of the central ring separately from the center of the dark patch. If the arms were a direct proxy for vertical displacement, the vertical gap would stay constant. That is a stronger condition than just following the same general trend.

| Edit time | Stage | Arm midpoint y | Patch y | Vertical gap |
|---|---|---:|---:|---:|
| 5.00 s | Before the main turn | 319.3 | 352.6 | 33.4 |
| 5.33 s | 10% in the edit | 319.4 | 351.7 | 32.3 |
| 6.17 s | Visible label 891 | 318.0 | 351.1 | 32.9 |
| 7.23 s | 90% in the edit | 315.0 | 349.6 | 34.6 |
| 7.90 s | Visible label 941 | 314.5 | 348.8 | 34.3 |

Rows count down from the top. Each measurement is the median of seven frames centered on the listed time. The gap is the median of the frame-by-frame differences. Subtracting the two median positions can give a different value. The strongest red is centered at y = 320.5 and the stripe extends into rows 322–323. The thin arms overlap the paint and compression spreads their edges. The ridge is already near the top of the stripe before the 10% point. The gap grows by about 2.3 edit pixels as the arms rise 4.4 and the patch 2.0. The gap need not change monotonically. We cannot date a unique onset from the first clear separation. Moving the guide would change the crossing time.

The edit has 350 frames, 1152 × 720. Its third turn, measured from the patch itself, crosses 10%, 50% and 90% at edit frames 160, 170 and 217. Using gray cutoffs 26, 38 and 50 gives crossings at 160–161, 170–173 and 217–218. The compressed edit and the original have different geometry and axis estimates. The original is the timing reference below. The foreground labels 771, 868, 891, 925 and 941 are visible at edit frames 65, 162, 185, 220 and 237. They are comparison points, not evidence of a common radar clock.

### Five moments in the edit

| 771 | 868 | 891 | 925 | 941 |
|---|---|---|---|---|
| ![Edit frame 65](data/red-65.png) | ![Edit frame 162](data/red-162.png) | ![Edit frame 185](data/red-185.png) | ![Edit frame 220](data/red-220.png) | ![Edit frame 237](data/red-237.png) |

The headings are the visible labels. Gimbal Analysis cropped the moving tile from frames 65, 162, 185, 220 and 237 of the edit, counting from zero. The edit in [Marik von Rennenkampff’s post](https://x.com/MvonRen/status/2135258537400189165) credits [@ZaineMichael1](https://x.com/ZaineMichael1). The underlying [Gimbal footage](https://www.dvidshub.net/video/956955/gimbal-uap) is from the U.S. Navy. [Compare the crops and measured rows](RedLine.html).

## Repeat from the original

[Per-frame results](data/red-native.csv) · [Angle series](data/axis.csv) · [Cloud matches](data/matches.csv) · [Poses](data/orientation_paths.csv) · [Direct endpoint test](data/red-direct.csv)

Use zero-based WMV frames 867–924, 28.93–30.83 seconds. These are the 10% and 90% points of the third [native image rotation](data/checks.json), about 1.90 seconds apart. The 50% point is 890. Repeating the test on the leveled axes gives 867, 888 and 926 under either rule. A change of image orientation is measurable regardless of what produced it.

| Rise, in native pixels | [Projected leveling](README.md#terms-in-the-tests) | Additive leveling |
|---|---:|---:|
| Frame center registered on clouds | 2.99 | 3.15 |
| Central ring | 7.52 | 7.76 |
| Midpoint of the two arms | 5.37 | 5.61 |
| Dark patch [centroid](README.md#terms-in-the-tests) | 2.64 | 2.80 |
| Arms relative to frame center | 2.38 | 2.46 |
| Arms relative to the patch | 2.73 | 2.81 |

**Why the gap changes.** The ring is 59 pixels above the registration center. Matching its high-pass template finds zero whole-pixel shift in the native display across all 1,031 frames. Leveling turns that offset closer to vertical as the correction falls from about 39° to 32°. Its upward component is 59 cos(angle). That alone adds 4.53–4.61 pixels relative to the frame center. The arms move down about 2.15 pixels relative to the ring, leaving 2.38–2.46 pixels of extra arm rise relative to the frame center. The patch also shifts slightly within the frame. Subtracting its position cancels the common translation, including any error in cloud translation. The rotation rule still matters.

**Threshold and cloud checks.** Each projected arm rises about 5.37 pixels on its own. Changing the arm weighting threshold from 10 through 20 changes the result by less than 0.01 pixel. Changing the patch cutoff from 10 through 30 gives 2.36–2.64 pixels under projected leveling and 2.52–2.80 under additive. The changing silhouette can shift a centroid relative to the emitting source. Extra digits aid reproduction and do not imply that accuracy in the sky.

For a second check, level only frames 867 and 924 and match a 150 × 75 cloud crop directly. The texture moves down 2.90 or 3.08 pixels in frame-centered coordinates, close to the inferred center rise. Six overlapping crops give 2.46–3.72 pixels across the two rules. They are sensitivity checks on the same pictures. The [other cloud measurement](data/figure9.csv) gives a patch rise of 2.56 pixels over its slightly shorter 871–921 label interval. The reference axes and cloud depths still matter. A fixed rotation of the panorama by about 1.5–1.6° in the appropriate direction would flatten the measured patch displacement over the roughly 99 pixels of lateral travel. This is the tilt required, not an estimate of the actual error.

## Does the source climb and reverse?

[Height inputs](data/figure6-height.csv) · [Ten-frame speeds](data/model.csv) · [Timing](data/timeline.svg) · [Counterexample](data/red-summary.json)

For comparison only, assign the first WMV picture label 1 in the model. The paper describes 1,034 pictures and the WMV contains 1,031. The following timings are approximate. Sign changes are boundaries between ten-frame averages.

| Model label | What happens |
|---|---|
| 281 | Modeled height bottoms out. Every subsequent sampled height increases. |
| 771 | Along-track ground velocity changes sign, about 3.24 s before the 10% point. |
| 868–925 | Main image turn. The 50% point is 891. |
| 901–911 | Modeled horizontal airspeed is 32.06 kt. |
| 941 | Along-track air velocity changes sign, about 0.53 s after the 90% point. |
| 941–951 | Minimum sampled horizontal airspeed is 30.87 kt. |

The modeled ground component crosses zero earlier than the main turn. The air-relative component crosses later. Neither requires all components to vanish. A speed average displayed at 891 spans 881–981 and is centered at 931. It cannot date an instantaneous stop. There is no independently timestamped radar reversal here.

**How much comes from the angular rise?** The nearby solution supplies the range history and a prescribed elevation ramp from roughly −2° toward −1.95°. Interpolating the published height series gives +38.58 ft through the main turn. Holding the initial model elevation fixed while keeping its closure gives +36.46 ft. Substituting the registered frame center as a viewing-angle estimate under the two leveling rules gives +39.83 or +46.03 ft. Of these, +37.94 or +44.03 ft remain with the respective starting angle fixed. About two feet come from the angular change. These are different conditional calculations, not altitude measurements or confidence bounds.

**Two controls.** At the same initial range, a level source receding 15–17 m in horizontal range over those 1.90 seconds satisfies the same two center angles in the flat, fixed-observer-height calculation. Separately, preserve the paper’s bearings and elevation sequence and vary horizontal distance linearly between the same first and last available depths over labels 11–1031. That alternative climbs 14.60 ft during the turn. Its ground and air components along the assumed −20° line stay positive throughout, with minima of 50.98 and 166.89 kt. These examples test what follows from the imagery. Neither purports to fit independent radar or establish the identity of the source.

## Reproduction

Run from the Claims folder with the [media dependencies](Reproduce.md) and the original WMV plus the red-line edit in `local/Marik-red-line.mp4`. Its [SHA-256](source/red-line.sha256) identifies the exact 660,987-byte file. The media test verifies both inputs and checks the tables byte for byte. The [replay renderer](scripts/redmovie.py) uses Pillow and FFmpeg with H.264. Font and codec versions can change the rendered bytes.

```sh
shasum -a 256 -c source/red-line.sha256
python3 scripts/replicate.py
python3 scripts/redline.py
for name in red-native.csv red-edit.csv red-direct.csv red-summary.json
do
    cmp "out/$name" "data/$name"
done
python3 scripts/redmovie.py
```

For an independent WMV replay without the separate edit, use `python3 scripts/redline.py --wmv-only` then `python3 scripts/redmovie.py --wmv-only`. The saved pose, axis and display tables are required. These commands regenerate the native and direct cloud tables, movie and poster only.

1. The [replication script](scripts/replicate.py) runs the [four-study comparison](Reproduce.md#from-the-recordings-and-authors-code). Verify the seven matches, especially the 8,179 cloud correspondences, pose table, axis series and model. The [measurement script](scripts/redline.py) uses the verified tables and decodes both videos independently.
2. In the edit follow the apex of the foreground tile and take the largest dark component nearby. Estimate the principal axis from its pixel covariance. Use 21-frame medians beginning at 130 and 245 and a centered five-frame median for crossing times. Measure the arm ridges using the excess brightness 21–42 pixels either side of the approximate ring over same-row background 56–75 pixels out. Take a three-row weighted center at the peak. Check green and grayscale separately. The guide interferes most near overlap.
3. In the WMV rotate around (317.5, 241.5) with the [two conventions](Methods.md#pan), interpolating five-frame poses. Find both arms separately within six pixels of the bank-directed line, 29–73 pixels along it from the ring at (317.5, 182.5). Use squared positive weights above the threshold after subtracting a Gaussian blur of sigma 2. Average both arm centroids. Track the largest dark component at gray ≤20 near the center. Transform all points through the same pose and subtract the values at frame 867. Heights increase upward. Absolute panorama origins differ.
4. For the direct test rotate about the same center, place it at (280, 180), and compare cloud patches by [normalized correlation](README.md#terms-in-the-tests) over 75–120 pixels right and ±12 vertically. Refine the peak vertically with a three-point parabola. No panorama translations enter this test.
5. Use relative height in feet equal to 6076.12 times horizontal [NM](README.md#terms-in-the-tests) times the tangent of elevation. The center-angle sensitivity uses −2° plus registered center height in pixels times 0.35°/428. For the alternative path, use [the same observer coordinates](data/figure6-tracks.csv), normalize each horizontal sightline and multiply it by the interpolated depth. Project successive velocities along −20° using the paper’s 30 fps model cadence and wind from −35° at 120 kt. The WMV replay uses its own 30000/1001 fps clock at half speed.
