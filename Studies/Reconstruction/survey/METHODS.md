**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/METHODS.md.html)**

# How the reconstruction works

This page gives the numerical method behind the [reader report](report.md). The calculation asks whether a proposed three-dimensional scene can produce the measured movements in the Gimbal images. It does not begin with a measured target distance.

![Changing the locations sampled in a single model changes the bend of the registered path.](figures/SamplingDependence.png)

*Blue uses locations selected in the recording. Orange uses locations selected in the rendered images. Both use the same simulated flight and cloud layer.*

## 1. What the measurements contain

The analyzed clip has 1,031 frames at a nominal 30,000/1,001 frames per second. Its first three frames are identical. The model assigns exposure time `max(frame − 2, 0) / fps`. Each frame is 640 × 480 pixels; the sensor image occupies only part of that rectangle.

A cloud match consists of a position in one frame and the corresponding position in a later frame. There are 8,120 accepted matches in 615 overlapping frame pairs, separated by 5, 10 or 15 frames. Many matches share images and cloud features. They cannot be treated as 8,120 independent experiments.

Other inputs include the target's image center, the aircraft-bank indication, display azimuth readings and air-data readings. These are measurements extracted from displayed pixels. They are not the original aircraft telemetry. The exported tables retain their provenance and the documented correction to automatic azimuth readings at frames 662–664.

## 2. Turning a proposed scene into predicted cloud motion

The camera is attached to an aircraft following a coordinated, level turn. Its speed is calculated from the displayed Mach readings and an assumed atmospheric temperature. Bank comes from the reviewed bank history, with a fitted constant offset. Geometric aircraft altitude is fixed at 7,620 metres. Treating a pressure-altitude display as a true geometric height is an approximation, not an independent height measurement.

For each target path, the camera points toward the target while placing its projection at the observed image center. Consequently, a centered target is guaranteed by construction. It is not a separate successful prediction.

The cloud motion model uses a spherical cloud surface below the aircraft. For a measured cloud-patch position, the program casts a ray from the camera through that pixel and intersects the surface. That gives a proposed cloud location in three dimensions. The cloud location moves with the chosen cloud wind. At the later exposure, it is projected through the new camera position and orientation. Its predicted pixel position is compared with the measured endpoint.

Earth curvature is included. A numerical intersection used while searching can be unphysical, so final acceptance requires every measured start and endpoint ray to intersect the cloud surface physically. The target must also remain above the model Earth, and the finite camera-to-target line segment must not pass through Earth, at every analyzed frame. These checks establish geometric admissibility. They do not establish aerodynamic feasibility, a correct atmosphere, or a correct camera model. Atmospheric refraction is not modeled.

## 3. What was varied

The broad survey has **450 configurations**, with two initial guesses for each numerical fit:

| Choice | Values or alternatives |
|---|---|
| Initial camera-to-target distance | 2, 4, 6, 8, 12, 20, 32, 50, 80 and 120 nautical miles |
| Target motion | Constant airspeed/heading at constant spherical altitude; constant airspeed with a smooth heading change at constant altitude; horizontal stop/reversal with a smooth late climb |
| Camera output orientation | Vector construction; bank-plus-pitch construction; vector construction plus six fitted smooth roll corrections |
| Shared environmental/calibration setting | Nominal setting; three matched Latin-hypercube settings; explicit zero-wind setting |

This is an exploratory search developed after earlier reconstruction work, not a preregistered statistical experiment. Historical protocol files preserve how the grid expanded. The target-above-Earth and unobstructed-sightline gate was added while the broad run was underway; early completed starts were checked retrospectively by the independent auditor. Original records remain unchanged, and the independent geometry table identifies which cells predate that gate.

One nautical mile is 1.852 kilometres. The quoted range is the initial slant distance, not necessarily the closest approach. All three motion families are tried at every distance. The stopping family is one restricted parameterization, not every possible nearby trajectory or a complete reproduction of the published nearby-path proposal.

The vector construction projects aircraft-up into the plane perpendicular to the sightline. The bank-plus-pitch alternative calculates output roll from aircraft bank plus `atan(tan(pitch) × sin(azimuth))`. The third construction adds a natural cubic spline through six roll coefficients. Extra freedom can improve a fit, so scores from models with different numbers of parameters are not an equal-complexity contest. The added roll is an empirical correction; it is not a demonstrated pod mechanism.

The nominal setting uses a 0.35° field of view, aircraft/cloud/target winds of 120/17/65 knots from 270°/240°/274°, a 340-knot target airspeed in the constant and turning families, temperature 238.61009 K and aircraft pitch 3.6°. These are declared assumptions.

The three other nonzero-wind settings jointly vary field of view from 0.26° to 0.44°, aircraft wind from 60 to 160 knots, cloud wind from 0 to 45 knots, target wind from 0 to 120 knots, target airspeed from 180 to 500 knots, temperature from 223 to 253 K, pitch from 2° to 6°, wind headings and the time of the climb. A seeded Latin-hypercube design spreads these three joint settings across the specified intervals. Three points in this many dimensions are sparse. They neither cover every plausible combination nor define a probability distribution. The same settings are applied to every range, motion family and camera branch, allowing matched comparisons. Some settings affect only particular families: prescribed target airspeed controls the two level-flight families, the climb midpoint controls the stopping family, and target wind changes the stopping family's airspeed diagnostic rather than its ground trajectory. The zero-wind setting changes all three wind speeds to zero while retaining the other nominal settings.

The [complete protocol](results/survey/ProtocolFull.json) records the actual values, bounds and initialization rules. Bounds matter: cloud depth, camera timing and the target-dynamics coefficients can hit their allowed limits. Every result preserves those contacts and the optimizer's termination status.

## 4. The broad fit and its error measures

The broad fit uses 6,062 cloud matches. Another 1,586 are excluded from its motion objective in two historical time blocks, with 472 additional matches in guard regions. Those blocks have been examined repeatedly in previous work. Their measured endpoints also enter the final physical-admissibility check. They are **not blind validation data**.

The local error is the distance in pixels between a measured cloud endpoint and its predicted endpoint. Root-mean-square error, or RMS, squares those distances, averages them and takes the square root. It gives large misses more influence than a simple average. A two-pixel RMS is an image error, not a distance error in metres.

The optimizer uses a robust local-motion cost, display-angle penalties, mild parameter penalties and a cloud-clearance penalty. Robust means very large cloud mismatches grow less rapidly in the objective than a squared-error penalty would. The displayed azimuth is treated as a rounded integer angle, with a fitted display delay and a six-frame refresh cycle. The reported fraction inside display bins includes a 0.01° numerical tolerance. Elevation is penalized outside the assumed interval around the displayed −2°.

The local scale of 1.5 pixels, display scale of 0.03° and other penalty scales are **chosen weights**. They are not independently measured noise levels. Each broad fit has at most 60 function evaluations per start. The lowest training objective among geometrically admissible starts is selected. If neither start is admissible, the diagnostic result must remain marked inadmissible. A successful optimizer exit establishes a local stopping condition; a budget-limited exit establishes less. Neither proves that the best possible solution has been found.

## 5. What the Katana calculation measures

A panorama places overlapping frames so that the clouds line up. The frame centers then trace a curve. Its familiar bent appearance is called the Katana here. A rigid placement permits translation and rotation, but no resizing or arbitrary bending of a frame. The calculation uses 207 frame positions and all 615 accepted pair connections.

To compare two paths, each is translated to its starting point and rotated so that the line from its start to its end is horizontal. Neither is rescaled. **Path RMS** compares all 207 corresponding positions. **Bow** is the largest signed perpendicular departure from that endpoint line. Matching bow alone can hide errors elsewhere in the curve.

The reference path's bow is about 136.26 pixels and its endpoint distance is about 4,224.11 pixels. One global rotation cannot remove that bow from a fixed path. A changing rotation applied separately to different frames changes the registration problem, however. So can changing which cloud features are accepted. A rigid fit summarizes a flow field that can contain depth-dependent parallax; it need not give an identical answer when different parts of that flow receive different weights.

For the broad survey, the Katana is calculated **after** fitting local motion. The predicted endpoints are evaluated at exactly the source's accepted patch locations and then registered. It is a useful accumulated-motion check, but comes from the same clouds. It must not be counted as independent confirmation.

## 6. Joint motion-and-Katana refinement

A second step selects 18 seeds: each of the three motion families at initial ranges 6, 8, 12, 20, 32 and 50 nautical miles. Within each family/range pair, it selects the geometrically admissible broad-survey cell with the lowest training objective across camera and environmental settings. This is a declared selection rule, not a distance inference.

These fits use all 8,120 local cloud matches, the retained nontransition display rows and the full registered path. The bank, centroid and air-data interpolations also use the formerly excluded blocks in this step. Display diagnostics labeled “all” cover all 207 sampled frames, while the fit excludes transition-near azimuth samples. The added path cost divides each coordinate discrepancy by 3 pixels before squaring. Again, 3 pixels is an objective weight, not a measured uncertainty. Counting both motion and its accumulated path deliberately emphasizes coherent drift; it does not create new independent observations.

Directly optimizing the complete panorama at every step is expensive. Three outer passes instead calibrate a fast adjacent-frame chain against the full graph at the previous candidate, then allow up to 100 fit evaluations. After each pass, the full graph is recalculated. Only its exact joint score and the hard physical checks select the final candidate, including the original seed. The chain is an optimization surrogate. This procedure is local and approximate; it does not guarantee a full-graph optimum. The preserved pass records make regressions and retained seeds visible.

## 7. Descriptive statistical analysis

The tables report conditional error profiles, counts against several chosen benchmarks, parameter-bound contacts and a Pareto frontier. A Pareto-frontier point is one for which no tested admissible alternative is no worse on all three reported error measures and strictly better on at least one. It can still fit badly, use more adjustable parameters or rest on less justified assumptions.

A separate paired resampling calculation groups endpoint errors into two-second time blocks. It draws these observed blocks with replacement 2,000 times and compares the mean squared errors of fixed fitted scenes. Grouping preserves more temporal dependence than resampling individual matches. Sixteen training blocks and only six historical excluded blocks are available; correlations can cross their boundaries. Fits and selection are not repeated in each draw.

The resulting percentiles show how those fixed comparisons vary when observed portions of this clip receive different weights. They are not confidence intervals for distance, calibrated significance tests, model probabilities or an uncertainty bound that includes camera-model error. The [statistical notes](results/statistics/AuditMethods.md) give the exact comparisons and caveats.

## 8. What a cloud rendering adds

The physical renderer places positive, optically thin spherical emitters in a shared three-dimensional cloud field. Camera translation therefore produces depth-dependent motion. It is not a frame warp. The brightness weights can be fitted to many source pixels, making appearance flexible. The renderer currently lacks calibrated absorption, scattering, cloud evolution and camera optics.

A source target silhouette pasted onto a rendering, or a target marker placed at a fitted centroid, does not predict the target's infrared shape, apparent rotation, size or brightness. Earlier comparison videos explicitly use empirical target/display overlays. The standalone renderer defaults to model cloud radiance without them. These limitations are part of the result, not cosmetic details.
