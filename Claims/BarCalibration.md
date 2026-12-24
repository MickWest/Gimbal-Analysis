**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/BarCalibration.md.html)**

# Can the altitude digits calibrate the horizon bars?

[Explore the scale and zero](BarCalibration.html) · [Comparison graph](data/BarCalibration.png) · [PDF](data/BarCalibration.pdf) · [All 2,062 frames](data/cal-integrals.csv) · [31 digit changes](data/cal-changes.csv) · [What the symbols mean](HorizonBars.md)

**Neither recording yields a unique conversion into feet per second or degrees.** Go Fast has the right broad trend for a climb. Gimbal’s altitude readout moves up several times while its inferred path is still descending. The two displays sometimes disagree about direction. They do not supply two independent measurements of a target’s altitude.

The earlier [three-foot example](BarEffect.md) remains a sensitivity test. In particular, the blue line passing through the circle near frame 918 is a measured event on the Gimbal display. Treating it as the instant of a physical pull-out requires assumptions about zero, timing and the relationship between two instruments.

![The observed horizon gap, its signed time integral and the two altitude digits](data/BarCalibration.png)

## Start with the simplest test

The red line in Zaine’s original graph measures bank. [Compare the digitized points](data/BarOffset.png). The blue line is the gap perpendicular to the bar, positive when the bar is above the circle. If the circle is the zero for level flight, an aircraft descending has a positive gap. We changed the sign so the integral increases for a climb, then integrated the [independent WMV measurements](data/arms-video.csv) by trapezoids at 30,000/1,001 fps. Frames here start at 1. Zaine’s horizontal frame axis starts at 0.

| Measurement | Gimbal | Go Fast |
|---|---:|---:|
| Time integral of the WMV trace | −25.654 px·s | +33.955 px·s |
| Time integral digitized from Zaine’s graph | −26.018 px·s | +34.500 px·s |
| Altitude at start → end | 25,010 → 25,010 ft | 25,000 → 25,010 ft |
| Clean switches | 14 | 17 |
| Fitted slope if displayed levels are treated as exact heights | −0.051 ft/s per px | +0.244 ft/s per px |

The tempting calibration is 10 ÷ 33.955 = **0.2945 ft/s per pixel**, or **17.67 ft/min per pixel**. It forces Go Fast’s two endpoints to represent a ten-foot climb. Applied to Gimbal it gives a **7.56 ft descent**. That endpoint result alone is possible within a single ten-foot interval. The sequence between the endpoints is a stronger test.

**Both clips only show adjacent readings.** At a hypothetical rounding boundary of 25,005 ft, a change from 25,004.9 to 25,005.1 ft moves the display by ten feet. The same display change could represent a much larger physical displacement. With an unknown starting height per clip, neither crossing supplies a ruler. If truncation replaces rounding, the common boundary moves but the ordering test is unchanged.

- **Gimbal** reads 25,000 ft at frame 207 and 25,010 at 915. The signed integral falls from −6.53 to −27.72 px·s. Any positive scale with the nominal zero puts the later sample lower. The readout puts it higher.
- **Go Fast** reads 25,010 ft at frame 636 and 25,000 at 732. The integral rises from +32.21 to +35.33 px·s. Its broad tendency agrees with a climb but the switches around that trend do not all agree.

These pairs were selected to show the largest contradiction within each clip. The [ordered-pair test](data/cal-fits.csv) compares every high reading with every low at the refresh cadence. About 63% of such pairs in Gimbal and 11% in Go Fast have the wrong ordering for the nominal integral. These are dependent observations.

## How hard did we try to make it work?

**Refresh and fields.** We reread the tens digit from separate even and odd rows of the actual WMVs using manually identified templates. All 14 Gimbal changes occur in both sets of rows on the same frame. All 17 Go Fast changes have one mixed picture with the odd rows changing first. The table dates each switch to the first unmixed frame. Clean changes share a six-frame cadence in each recording. We used one sample per complete cycle, 171 per clip. That avoids counting six copies of each digit as six independent measurements. It does not guarantee independent errors.

**Flight-path angle.** The *F/A-18C/D ATFLIR Principles of Operation* (A1-F18AC-746-100, work package 005 00, Table 8, page 10) supports interpreting the pair as a flight-path and roll indicator. For a flight-path angle, integrate against horizontal distance. If b is the gap, z its reading in level flight and g the gain in degrees per pixel, the small-angle height change is approximately the sum of (z − b) × g × π/180 × horizontal step in feet. The time-only model instead uses elapsed seconds and a gain in ft/s per pixel. All results assume the instrument tracks the relevant direction of travel.

We used the [Gimbal observer reconstruction](data/figure6-tracks.csv) and [two Go Fast reconstructions](data/cal-gofast.csv) to test ground-speed dependence. Go Fast’s 0.527° example uses a fast observer track with zero wind at the aircraft. The 0.700° example has a slower ground track and 108.8 kt of wind at the aircraft. Their labels are the *imaging* fields of view used to identify the two fits. Neither is used to convert the bar pixels to angles. If one forces Go Fast’s ten-foot endpoint difference, these histories give **0.0272° or 0.0386° per pixel** and imply Gimbal descents of 5.25 or 7.45 ft. Both fail the same ordering test.

**Unknown bar zero and timing.** An up-switch requires the assumed zero to exceed the mean gap between adjacent updates. A down-switch requires it to be lower. For Gimbal, the increase at 363 requires a zero above +0.682 px, while the decrease at 225 requires one below +0.162 px. For Go Fast, frames 768 and 654 require above +0.258 px and below −1.753 px. No constant zero works even separately. The [timing sweep](data/cal-clock.csv) repeats this for every integer lag from −30 to +30 frames. At every lag and for all three integration models the inequalities remain incompatible. The [variants](data/cal-variants.csv) also test the digitized screenshot, centered and raw WMV samples, nominal and tracked circle centers. No exact positive gain survived the tested nominal-zero variants. The test allows one constant delay, not arbitrary dynamic filtering.

**Different vertical references.** A flashing B is visible beside the altitude. The *F/A-18E/F flight manual* (HUD items 3 and 10, pages I-2-138 to I-2-142) describes barometric altitude and an inertial velocity vector, with GPS correction under some conditions. The HUD reference supports a reason for caution. It does not specify the exact ATFLIR recording software, pixel gain, filters or navigation source for either clip. Pressure changes, inertial errors, display timing and digit noise are possible contributors. We have no measurement separating them. A failed exact fit does not show that the bars are meaningless or that the aircraft was perfectly level.

## What can be estimated conditionally?

For an integrated trace X, scale g and free initial height H, each readout d permits H within d − gX ± 5 ft for ideal rounding. Widen both sides by an additional tolerance e. The intervals have a common point exactly when the range of d − gX is at most 10 + 2e. With two adjacent bins, arbitrarily small positive gains can fit once e is positive. A zero-gain path on the common boundary is a mathematical limit and cannot generate actual switches with deterministic rounding.

| Extra allowance beyond a bin on either side | Maximum common angle gain at zero bias | Maximum common time gain at zero bias |
|---|---:|---:|
| 0 ft | No positive gain | No positive gain |
| 0.5 ft | 0.00634°/px | 0.0472 ft/s per px |
| 1 ft | 0.01268°/px | 0.0944 ft/s per px |
| 2 ft | 0.02535°/px | 0.1887 ft/s per px |

Gimbal supplies the tighter bounds here. These are limits **given** the stated allowance, not estimates of actual instrument errors. See [bounded fits](data/cal-bounds.csv) for free-zero and ±0.25 px alternatives. The time-only Go Fast endpoint scale needs at least 3.12 ft of extra tolerance in Gimbal, even with its best starting height.

As a second test, assume Gaussian scatter before rounding, one unknown starting altitude per movie, zero nominal bar bias and a shared gain. The [interval likelihood](scripts/bar_noise.py) integrates the assumed error density over the full ten-foot bin. The fitted gains depend on the **assumed** scatter.

| Assumed scatter, one standard deviation | Common angle gain with 0.527° example | With 0.700° example |
|---|---:|---:|
| 0.25 ft | 0.00199°/px | 0.00220°/px |
| 0.50 ft | 0.00397°/px | 0.00441°/px |
| 1 ft | 0.00795°/px | 0.00882°/px |
| 2 ft | 0.01543°/px | 0.01743°/px |

At 1 ft scatter, Gimbal alone prefers the zero boundary and Go Fast prefers 0.02216°/px in the faster scene. The [joint results](data/cal-noise.csv) change almost in proportion to the assumed scatter at the low end. This is the expected behavior when the data mainly locate one crossing threshold. We cannot distinguish a small signal close to the threshold from a larger signal with proportionally more scatter. The refreshes are correlated. These are sensitivity calculations, with no probability ranking of targets.

## Consequences for Gimbal

We held the camera calibration and the compared trajectories fixed in each replay. The following are **changes to predictions** conditional on the one-foot scatter example, using both Go Fast speed histories for the common scale. The [endpoint-forced examples](data/cal-gimbal.csv) are larger stress tests.

- **The red-line panorama.** The measured display shift, the off-center circle’s movement under leveling and the dark center’s 2.64 px rise relative to registered clouds remain as measured. The blue curve is a separation between two overlaid symbols. Directly subtracting its 2.20 px change from the tracked object would mix coordinate systems. The [independent direct patch](ThreeIntervals.md) gives 2.55 px.
- **Near versus far.** In frames 868–925 the modeled observer descends about 0.11–0.12 ft with the illustrative common gains. This adds **0.028–0.031 px** to the 25.45 [NM](README.md#terms-in-the-tests) level jet and **0.15–0.17 px** to the fixed 7.48 NM trajectory relative to the moving clouds. Even the trial gains that force Go Fast to gain ten feet add only 0.10–0.14 px and 0.51–0.73 px respectively. These examples leave most of the apparent rise to other geometry or motion. The uncalibrated bars alone establish no range preference.
- **Changing observer versus changing target.** Holding the reconstructed local sightlines fixed instead of the target’s physical path changes the predicted rise by about **−0.02 px** in the one-foot examples, since the target follows the moved observer and only the cloud projection changes. The paper’s near and far constructions share rays. A reconstruction must propagate the same change through both sides before making a range claim. A small vertical correction does not independently establish a horizontal reversal or remove the [Coryat ambiguity](Coryat.md).
- **Full 34 seconds.** We reprojected the original matched cloud features from the moving observer and checked the level limit against the previous [whole-clip jet solution](Straight.md). In the nominal fixed-camera case the vertical [RMS](README.md#terms-in-the-tests) moves from **18.16 to 18.27–18.29 px**. The previously fitted six-point roll correction goes from **0.59 to 0.64–0.66 px** when held fixed. Forcing the Go Fast ten-foot change takes that second RMS to 1.05–1.37 px. The bar correction cannot replace the roll correction in these tests. For the prior few-foot rise-and-return jet, no calibrated height history follows from these bars.
- **Bank, pitch and rotation.** A bar offset along its normal can change with almost identical bank. Angle extraction should allow a free intercept. Flight-path angle alone does not give the aircraft’s nose pitch, angle of attack, pod pointing, image roll or derotation. The observed rotation timing and shape measurements are unchanged. Any physical glare or body-rotation model must test those separately. The bar crossing near 918 is neither an independently timed target turn nor a way to correct the speed-averaging offset.
- **Radar and witnesses.** The bar test supplies no slant range, track association or synchronization to a reported closest approach. It leaves those lines of evidence unchanged.

## Consequences for Go Fast

- **The ocean test.** We replayed all 18,021 post-lock point correspondences in each saved scene. The camera follows the new height, with the smallest rigid rotation that preserves the target pixel and with no separate roll or wind refit. Each starting ray intersects the sea ellipsoid and is projected to the later frame. The [pair errors](data/cal-pairs.csv) are about **1.407 px RMS** with or without the one-foot-scatter case. Even the endpoint-forced example changes modeled local displacements by just **0.022–0.029 px RMS**. The total RMS error changes by less than 0.001 px. Small coherent errors can accumulate, so this does not validate the scale.
- **Why this matters to a panorama.** The [instantaneous geometry check](data/cal-ocean.csv) holds a target point and a sea reference at their prior positions at each time. Observer displacement since lock produces up to **0.99–1.68 px** of differential shift for the one-foot examples or **4.32–5.74 px** for the forced endpoint cases. These comparisons span seconds. The sea pairs span only 1–5 frames. A small error in one-step motion and a visible drift over the whole clip can coexist.
- **Height, speed, wind and identification.** With slant range and elevation fixed, inferred object height follows the observer’s change almost one for one. Even the forced trials move the observer by about 6.2 ft after lock, with a maximum vertical velocity contribution around 0.58 kt. This is small compared with the roughly 13,000 ft modeled target height and the differences between wind and field-of-view solutions. The parallax explanation of fast apparent travel survives this check. It cannot identify the source or settle the wind, exact speed, passive drift or propulsion. We did not re-fit those quantities.
- **An important audit detail.** The existing Go Fast scenes keep the fitted pressure-altitude history within about 0.00012 ft of 25,005 ft. This is a permitted way to satisfy adjacent digit bins in a feasibility model. It illustrates how little actual vertical motion digit agreement requires. Treating the fitted altitudes as a measured validation of the blue line would be circular.

## Reproduce and improve the test

To [replay the water comparison](#go-fast-replay-inputs), use the included tables. To check the displayed digits against the recordings, use the [two verified WMVs](source/arms-inputs.sha256), the stored [bar measurements](data/arms-video.csv) and the reduced [Go Fast geometry](data/cal-gofast.csv). The two Go Fast model exports use cropped video frames 2–1032 for WMV frames 1–1031. Sixteen of 17 clean readout transitions agree at that offset. The remaining transition differs by one frame. This mapping is only used for the reconstructed speed and geometry. The observed digit and bar tests use the same native frames. The early Go Fast model is an extension before fitted frame 370. No early target positions enter the water comparison.

Run these from `Claims/` after [setting up the recordings and model inputs](Reproduce.md#from-the-recordings-and-authors-code). The trajectory calculation uses `local/Data_Banking-Az-nFov`. The scripts write to `out/` and the plots read the checked files in `data/`.

```sh
python3 scripts/bar_calibration.py
python3 scripts/bar_noise.py
python3 scripts/bar_consequences.py
python3 scripts/calibration_plot.py
python3 scripts/calibration_reader.py
```

The [full-track script](scripts/bar_consequences.py) uses the original Gimbal observer trajectory for the gain calculation, then applies those height changes to the frozen horizontal paths in each comparison. The [full numerical results](data/cal-full.csv) separate the nominal and previously roll-corrected models.

## Go Fast replay inputs

From `Claims/`, install the [Python packages](requirements.txt) and run `python3 scripts/test.py --calibration-sources`. This checks the [input hashes](source/calibration-gofast.sha256), rebuilds the [geometry table](data/cal-gofast.csv) and compares the [water errors](data/cal-pairs.csv) with the saved results. No video is required.

Gimbal Analysis measured a 426 × 426 crop of the [U.S. Navy Go Fast recording](../GoFast.md). The crop has 1,033 frames numbered from zero. Its SHA-256 is `3e95602f82ca552e9ab55c4730e0352f3a41ff5b40e9a53a14bae00b8bcb526b`.

- The [0.527°](data/gofast/scene527.json) and [0.700°](data/gofast/scene700.json) fits give camera orientations, projected target pixels and modeled positions for the observer, target and intersection with the sea. The positions use Earth-centered, Earth-fixed coordinates in meters. The geographic anchor is assumed.
- The [altitude readings](data/gofast/altitude.csv) are displayed feet by crop frame. The first frame is black. The [water matches](data/gofast/water.csv) give the two frame numbers and corresponding pixel positions measured from the top left.

The [projection test](scripts/bar_ocean.py) uses the saved matches and camera fits. It tests the effect of changing the observer height. It does not extract new matches or refit either scene. Overlapping patches and shared frames make the errors correlated.

A decisive calibration would use synchronized independent geometric height or inertial vertical velocity, plus this exact display’s gain, time filtering and mode. A longer, clearly resolved climb and descent through several altitude steps in the same display mode could estimate scale, zero and lag separately. Test it on a withheld maneuver before applying it to either encounter.
