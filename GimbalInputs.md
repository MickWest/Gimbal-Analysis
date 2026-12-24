**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/GimbalInputs.md.html)**

# Gimbal in 3D · What we know about the inputs and their errors

[Watch the flyout](Gimbal3D.md) · [What the recording establishes](Studies/Reconstruction/survey/OBSERVATIONS.md) · [Repeat the calculations](#repeat-the-checks)

**How much adjustment is reasonable?** We know how far two displayed numbers are apart. We have much less information about how far either is from the true direction of the camera. For example, a one-degree step gives a half-degree rounding interval if the display rounds to the nearest degree. Timing, alignment and the reference for that angle can add error. We tried an extra tenth of a degree. We have no calibration that sets that tolerance.

The distinction changes the answer. At ±0.5° the released flight misses 13 of 172 azimuth samples with the camera held 2.45° down. At ±0.6° it passes all 172. The flyout, which follows the target and replays measured offsets, misses 14 at ±0.5° and also passes all 172 at ±0.6°. That is a conditional fit. There is no verified error budget covering all of these instruments together.

## Which numbers on the screen agree?

The table is for **50 NM steady turn, Track + bumps**, the thermal movie. We computed what Sitrec 2.227.0 draws from the released flight at the corresponding frame. We read the video separately. Frames use the [Navy WMV clock](Evidence.md#one-recording), 0–1030.

| Field | Agreement | Why it agrees or differs |
|---|---:|---|
| Calibrated speed | 1,031 / 1,031 | We used the preferred readings, 238–242 knots, to compute true speed. The overlay converts back. In 74 pictures the extraction retained alternative digits. |
| Elevation | −2° throughout | The modeled depression ranges from 2.442° to 2.454°. All round to −2°. The Navy glyph stays consistent with −2°. |
| Mach | 995 / 1,031 | The model derives Mach from true speed and the trial temperature. The recording switches between 0.58 and 0.59. |
| Altitude | 947 / 1,031 | The video shows 25,010 ft in 947 pictures and 25,000 ft in 84. The simulated jet stays at 25,000 ft. The released overlay adds 10 ft to that value. |
| Azimuth | 158 / 172 | Fourteen rounded numbers differ by one degree. The largest unrounded difference from the printed integer is 0.563°. |
| All five together | 139 / 172 | We compare numerical values on the sampled pictures. We count either side of zero as 0°. For example, frame 915 shows 0° L and the flyout model gives 0° R. |

**The 10 ft is a display offset.** The recorded 25,010 ft selected the 375.845 hPa pressure level for the air-data calculation. The release adds ten feet even at other trial heights. Its agreement with 25,010 ft carries no weight as a height test. The clock origin, polarity and mode labels are presentation choices. The simulation omits some side legends. The five-field count excludes these, the timer, letter suffixes at zero and the bars.

[Readings and all misses](Claims/data/gimbal-lab/display.json) · [Calculation](Claims/data/gimbal-lab/display.mjs) · [Airspeed, Mach and altitude extractions](Studies/Reconstruction/survey/code/data/control_validation/airdata_hud_verified.json) · [Release overlay](https://github.com/MickWest/Sitrec2/blob/2.227.0/src/gimbalLab/CloudLab.js#L621-L653) · [Drawing and rounding](https://github.com/MickWest/Sitrec2/blob/2.227.0/src/nodes/CNodeATFLIRUI.js)

[Inspect the Navy digits](Claims/data/gimbal-lab/labels.png). We used one reading per six frames, starting at frame 3. Some transitions have mixed digits. Amber marks the 14 flyout disagreements. To check one by eye, find frame 15 in the third tile. The video reads 54° left. The computed 53.469° left rounds to 53°. The bottom rows show the 12 weakest elevation matches to a median template. Across all 1,031 pictures the lowest high-pass correlation is 0.957. This checks consistency of the mark. It cannot calibrate the sensor.

**Near zero.** For the fixed sweep, three updates displaying zero give −0.408°, −0.089° and +0.216° in the model. At frame 885, −1° on the video corresponds to −1.557° in the model. That is also the largest discrepancy of that run. There are too few zero readings here to characterize a special mechanical error. Shifting the model clock by three frames either way changes the count within ±0.5° from 159 to 142 or 141. We keep the original times.

## Where the inputs come from

| Input | Evidence and assumption | What we varied or could not calibrate |
|---|---|---|
| Observer bank | [Fitted slopes of the two display arms](Studies/Katana/results/display.csv), smoothed with a 15-picture quadratic filter. | Compare a separate [bar extraction](Claims/data/arms-video.csv). A ±0.1° bias is a sensitivity test. The true roll calibration and latency are unknown. A bias can persist across many pictures. |
| Azimuth and elevation | Whole-degree indications. We compare the bearing to the modeled nose and take −2° as a depression relative to local horizontal. | Nearest-degree rounding would admit 1.5° to 2.5° down, apart from tie rules. Exact rounding, body versus level reference, flex, alignment and timing are uncertain. Azimuth gives no absolute heading. |
| Speed and altitude | Treat speed as calibrated knots, altitude as pressure altitude for the weather sample, and 25,000 ft as geometric height in the scene. | Under nearest rounding the last digit implies ±0.5 kt, ±0.005 Mach or ±5 ft of pressure altitude. True height also depends on the atmosphere. Try ±1 kt true speed and ±100 ft geometric height separately. |
| Pitch and forces | Use a 2.5° reference angle of attack, scaled by (240 / calibrated speed)² and divided by the cosine of bank. The resulting nose pitch spans 2.46–2.54°. | Try ±0.5° pitch. The clip supplies no throttle, thrust, sideslip or full attitude record. We assume level flight. No recorded throttle changes enter the turn calculation. |
| Field and centering | [Nominal 0.35° over 428 square pixels](Studies/Reconstruction/survey/OBSERVATIONS.md), center (317.5, 241.5) in the WMV. | One pixel is about 0.000818°. A 1% change in angular scale corresponds to 2.14 pixels at the edge and about 0.034° over the 3.44° stitched sweep. For example, a 1% difference between horizontal and vertical pixel scales would change a 30° line angle by about 0.25° through the change in slope. The two axes may differ. No measured 1% bound is available. |
| Wind | Three different constant winds, one each at the observer, chosen target and cloud layer. [Weather sample](Claims/data/gimbal-lab/weather.csv). | Vary each of the observer and cloud speeds by 5 kt and let the observer wind increase gradually. Real winds can vary with height, position and time. Shared changes partly cancel in relative motion. |
| Refraction | A 7/6 effective Earth radius. | Compare geometric rays and two approximate refractive profiles below. |
| Target and cloud heights | The starting range and ray set target height. The cloud height helped select the weather trial and constrained the volume. | Try different ranges, height laws and cloud layers. The moving texture and the visible edge can occur at different depths. |

### What happened to the horizon bars?

The flyout’s **bar angle agrees to 0.135° RMS** over 1,030 accepted pictures in the second extraction. Both estimates use the same display. The arms in the simulation rotate about a fixed circle. In the Navy recording the line moves **2.20 pixels down relative to the circle** from frame 867 to 924. The simulated change is zero. [Plot of both measurements](Claims/data/gimbal-lab/gaps.png) · [Symbol meaning and original one-based labels](Claims/HorizonBars.md) · [Limits on a conversion to descent](Claims/BarCalibration.md).

That difference matters because a descending observer could change the relative positions of nearer and farther objects. The arms indicate aircraft attitude and flight path. The image rotation uses projected aircraft up. Neither the bar gap nor its pixel scale directly measures pod elevation.

## How errors accumulate

Keep the horizontal sweep, target path, clouds and other choices fixed. Perturb one input. Compare the new observer position to the original at the end of the clip and the predicted target center to the measured center over all frames. These runs use **Cloud sweep and the steady turn**. No target offsets are replayed and nothing is refitted. RMS means root mean square.

| Change | Final heading change | Final horizontal displacement | Target center RMS |
|---|---:|---:|---:|
| Released flight | 0° | 0 m | 4.83 px |
| Add 0.1° to signed bank for first 5 seconds | +0.029° | 2.75 m | 4.88 px |
| Add 0.1° for whole flight | +0.256° | 12.51 m | 6.13 px |
| Add 1 kt true speed | +0.180° | 20.56 m | 8.43 px |
| Add 0.5° pitch | −0.086° | 21.76 m | 8.99 px |
| Add 100 ft geometric height | 0° | 0 m | 23.86 px |
| Increase observer wind gradually from +0 to +5 kt | 0° | 44.20 m | 15.08 px |
| Add 5 kt observer wind throughout | 0° | 88.40 m | 37.17 px |

These changes are examples at fixed settings, with no probability assigned. They cannot be added as independent errors. Raising the entire flight changes the height offset. It does not test a descent during the recording.

**Why an early bank error matters.** At five seconds the two jets in the first bank test are just 19 cm apart. Their headings already differ by 0.029°. Even after the bank error ends, they continue in slightly different directions. By the end they are 2.75 m apart. A steady bias accumulates differently from frame-to-frame scatter.

Changing cloud wind alone by −5 or +5 kt leaves the aircraft untouched. The local cloud motion error moves from 2.110 pixels to 2.092 or 2.152. The slower wind scores slightly better. The selected weather value has no claim to be optimal. [All perturbations, counts and ray coverage](Claims/data/gimbal-lab/sensitivity.json).

## How small a correction works?

For a simple coordinated turn we would use only gravity, speed and bank. The air-relative turn rate in radians per second is **g × (tan B + q / cos B) / V**, with signed bank B, true speed V in m/s and q the extra sideways force divided by weight. Integrate that rate, resolve the velocity into east and north, add the wind, then integrate again for position. This is a simplified force balance.

| Side force rule on the fixed sweep | Inside ±0.5° | Inside ±0.6° | Worst error | Target RMS | Cloud motion RMS |
|---|---:|---:|---:|---:|---:|
| None | 79 | 91 | 1.992° | 18.71 px | 2.052 px |
| Best constant for worst azimuth error, 1.049% | 155 | 164 | 0.694° | 5.47 px | 2.101 px |
| Smallest peak linear correction for ±0.6°, 0.618 to 1.621% | 159 | 172 | 0.600° | 4.71 px | 2.103 px |
| Released linear correction, 0.382 to 2.122% | 159 | 172 | 0.557° | 4.83 px | 2.110 px |
| Optional curve with 16 control values | 172 | 172 | 0.498° | 4.98 px | 2.111 px |

**More adjustments buy closer digit agreement without improving the cloud score.** The released two-endpoint ramp minimized the worst azimuth discrepancy under the earlier timing checks. Here we also ask for the smallest peak magnitude that keeps every current sample inside a specified band. Each reading limits the two endpoint forces to a strip. We intersect all 172 strips and shrink the maximum allowed force until the intersection disappears. The [calculation](Claims/data/gimbal-lab/sensitivity.mjs) replays the result through the release model.

For ±0.5° no such linear ramp works within ±3% of weight. For ±0.6° one exists but uses the full tolerance. At ±0.8° a constant 0.963% suffices. For the released ramp just 32 samples lie within 0.1° of the printed integer. An **extra** 0.1° beyond the rounding interval is a different test. None of these limits is a sensor specification. These are controlled limits on the correction, conditional on the particular sweep and observer inputs. We have minimized one adjustment in one family with other inputs frozen. We have yet to find the least adjustment across all plausible models.

### What did we search before fitting the target?

We tested 10,689 weather rows with two bank series, four reference angles of attack and two image rotation rules, giving 171,024 combinations per initial pointing method. A second screen kept the bank measured from the image and projected up. It varied the attack angle from 1.5° to 4° and constant q from −0.5% to +3% across strong-wind cases. Of 78,120 trials, 3,495 met the initial azimuth transition cutoff of 0.25° RMS. We selected on short cloud motion, refined the force, checked the digits and replaced the constant with the ramp. These counts describe an uneven search, with extra sampling around promising weather. They give no probabilities.

The sweep calculation used the horizontal component of selected [cloud matches](Studies/Katana/results/matches.csv). We chose motion from the upper two starting rows outside frames 400–500 and 850–930. The volume fit used pictures inside those periods. The 182 pictures omitted from target fitting therefore test only part of the reconstruction. The density fit uses a grid with 12.45 million cells before refinement, including empty space. Smoothing, masking and a preference for clustered density tie those cells together. Treating the whole scene as a seven-parameter fit would grossly understate its flexibility. The lab holds the original rotation series for the baseline and applies changes in projected up when the trial changes. [Flight and projection code](https://github.com/MickWest/Sitrec2/blob/2.227.0/src/gimbalLab/Flight.js).

## Why this bank, on this side of the jet?

![GOES-13 infrared comparisons off Florida on January 20, 21 and 24. The wind-selected points are concentrated in the north of the box on the 24th.](Claims/data/gimbal-lab/evenings.png)

*GOES-13, 10.7 µm, nominal 7:15 p.m. Florida time. Lighter areas have lower brightness temperature. The crosses show trial sites, the orange dots show modeled strong winds. [NOAA GridSat-CONUS](https://www.ncei.noaa.gov/products/satellite/gridded-goes-conus) · [January files](https://www.ncei.noaa.gov/data/gridsat-goes/access/conus/2015/01/) · [Date evidence and ERA5 sources](Date.md#can-the-weather-date-the-flight).*

**Time and place.** The cockpit reference to 120 knots from the west suggested a test. Over 28–32° N and 76–80° W, the highest ERA5 flight-level winds sampled at hourly intervals from 6 to 9 p.m. on January 20, 21 and 24 were 69, 75 and 123 knots. The lab tries January 24, 2015 at 7 p.m. EST (January 25 at 00 UTC), starting at 31.75° N, 77° W. A Navy spokesman gave January 21. The display clock supplies no verified absolute time, and the wind remark may refer to another altitude. The satellite shows bands and gaps. We have no way to identify a particular patch in both pictures.

**Height.** At 7 p.m., 12 of the 14 grid columns with more than 120 knots had a modeled cloud fraction of at least 30% below 3 km. Across the evening the qualifying low samples under the strong winds fell near 0.94–1.19 km. The camera looks far beyond those columns. We checked the weather again along candidate sightlines. **3,100 ft (945 m)** was the lowest reference height in the finer search and part of a good trial. The sampled layers motivated the search. The video and the satellite do not measure a cloud top at 3,100 ft.

**Direction.** The trial jet starts near 240° true with the sensor 54° left. That puts the first ray near **186° true**, just west of south. During the turn the jet’s nose moves to about 175° while the view moves to 7° right. The last ray is near 182°. We centered the long grid axis at 184.2°. An azimuth relative to the nose cannot tell us the true heading by itself.

**Where in the picture?** At 231 km along the ground a 3,100 ft patch is about 0.094° below the 2.45° center in the 7/6 model. The lab uses 7/6 as an approximation. A 2.45° center could read −2° with nearest-degree rounding. Half the field extends another 0.175° below center in a level square image. This lets lower pixels see the layer. It does not change how the axis rounds.

**Wind.** The [selected weather sample](Claims/data/gimbal-lab/weather.csv) uses 120.1 kt from 254° true at the jet. For the bank we sampled [GFS](data/gofast/gfs/manifest.json) near 29.58° N, 77.26° W at the reference height. The volume moves together at **28.72 kt from 293.89° true**, about **508 m east-southeast** in 34.37 seconds. There is no internal wind shear, growth or dissipation. At the sample point the ERA5 fraction is 0.43. Across the earlier modeled footprints the median is 0.34, falling to 0.14 an hour later. That is a loose weather constraint. Weather tables and plots contain modified Copernicus Climate Change Service information from 2026 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Neither the European Commission nor ECMWF is responsible for this use of the information.


### How much does refraction matter?

For fixed endpoints, the [profile calculation](Claims/data/gimbal-lab/bending.csv) gives these angles below local horizontal. The first row is a representative variable-turn height and ground distance. The second is one possible low cloud.

| Ground distance and height | Straight rays | 7/6 Earth | Jacksonville profile | Profile difference from 7/6 |
|---|---:|---:|---:|---:|
| 92.56 km, 13,918 ft | 2.504° | 2.445° | 2.464° | 23 px |
| 231 km, 3,100 ft | 2.693° | 2.544° | 2.572° | 34 px |

These are changes in absolute position. The difference in motion over 34 seconds can be much smaller. The [Jacksonville sounding](Claims/data/gimbal-lab/USM00072206_2015-01-25_00Z.csv) is a NOAA IGRA sample from about 470 km away, taken at 00 UTC on January 25. [Station and file provenance](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/76bb29eabd12e5280a06a05fe5c4fece05cb7b5a/PROVENANCE.md) · [Repeat the ray calculation](Claims/data/gimbal-lab/refraction.py). We approximated bending in horizontal layers with refractivity proportional to dry air density. The lab uses different effective radii for the higher target and the lower bank in profile mode. With all flights frozen, the Jacksonville option changes the steady target RMS from 4.83 to 23.74 pixels and local cloud error from 2.110 to 2.181. Straight rays leave only 4,525 of 8,179 cloud samples with a usable comparison. For these two particular rays the change in their angular separation under the sounding is equivalent to roughly 11 pixels. The cloud edge could be at a different distance and has a diffuse outline.

**Would the display change?** In the steady-turn movie setup, re-aim at exactly the same flight with each refraction choice. The 7/6 model gives 2.442–2.454° down and the sounding gives 2.461–2.473°. Both round to −2°. With straight rays the result is 2.501–2.513° down, just across the threshold. All 1,031 pictures now read −3° under that rounding rule. [Check all four settings](Claims/data/gimbal-lab/display.json).

**Can a change of height compensate?** Go back to **Cloud sweep**, **50 NM · steady turn** and **Heights and refraction → Jacksonville proxy → Try height offsets**. This raises the target by 30.66 m and changes the cloud reference from 3,100 to 3,471 ft. The target error drops back to 4.80 pixels and the motion error to 2.112 over all 8,179 samples. For straight rays the corresponding offsets are +96.14 m and a cloud setting of 5,063 ft. Errors are then 4.79 and 2.132 pixels. [How the offsets are calculated](https://github.com/MickWest/Sitrec2/blob/2.227.0/src/gimbalLab/CloudLab.js#L1879-L1883).

Refraction matters to the inferred heights. Changing those heights can recover a similar score, with the same horizontal paths. We have no independent evidence that the actual clouds or aircraft were at any of those heights.

https://github.com/user-attachments/assets/5748c8ad-cf27-40f7-91fc-f5c4ae83c48c

[Compare a straight approach with a turn](Media/README.md#approaching-a-cloud-bank-in-a-straight-line-and-a-turn) · This separate illustration uses two flights with the same endpoints. Approaching a level edge below you makes it sink in a fixed view. Looking sideways delays that effect. A target can still be getting farther away as you close on the bank. An oblique edge can also look tilted at constant height. We don’t know how far the real clouds extended, how high they were at each point or where contrast disappeared.


## Check the finished movie

[Measure the two panes](Claims/data/gimbal-lab/panes.py) in the [thermal flyout](Gimbal3D.md) (`WorldThermal.mp4`) after scaling each to 428 pixels. These are screen tests. Compression and contrast can move the apparent boundary.

* **Edge.** Every fifth picture, take two 11-pixel-wide vertical strips 36 pixels either side of the target center. Smooth vertically and locate the first crossing of 80% of the change from a sky patch to a lower cloud area. Average their heights and subtract the target row. The target reference is the measured center in the video and its median-subtracted position in the simulation. An inclined or irregular bank can make this interpolation misleading. [All six tests](Claims/data/gimbal-lab/gaps.csv) use offsets of 36 or 48 pixels and thresholds of 70%, 80% or 90%. We tried lower thresholds first. Faint shading or the bars could already exceed them at the start of the search. At a 70% threshold and 48 pixels the median absolute disagreement reaches 6.71 pixels. At 70% and 36 pixels one pane already exceeded the threshold at the start in frame 0, leaving 206 pairs. The other five tests have 207. For the local change fit a line to the gap at frames 870, 875, …, 920 and multiply its slope by 50. These are the available samples in the previously studied bar interval. The trend depends on the chosen interval. The visible edge has no unique definition.
* **Motion.** At five-frame intervals, match eight 51 × 35 patches to the picture ten frames later in each pane, skipping the polarity change. Of 1,624 possible pairs, 1,478 had interior correlation peaks at least 0.80 in both panes. Some matched another band hundreds of pixels away. We tightened the threshold after inspecting those failures. The median vector difference at cutoffs 0.80, 0.90 and 0.95 is 2.17, 1.88 and 1.53 pixels. The last retains only 294 pairs across 156 starting pictures. [Accepted shifts at 0.80 and above](Claims/data/gimbal-lab/shifts.csv). This measures local motion at the same screen locations, separately from the model’s density-weighted ray score.
* **Crossings.** We tested 76 starts on each finished pane in [the same movie](Claims/data/gimbal-lab/pane_arcs.py). The same measured bank series stabilizes both panes while tracking. We then restore image rotation. Of 54 successful Navy tracks and 64 simulated tracks, 49 starts succeeded in both. We compare the medians for matching starts. A 31-pixel patch must reach the far side of a 144-pixel span. We measure bow by fitting a parabola to perpendicular distances from the line joining the endpoints. Upward is positive. Only nine starts survived in both at 54° left, four at 53° and three at 46°.

These measurements use the decoded brightness plane directly. The macOS and Linux runs agree on the gap table and the main motion results to the precision reported. Some individual correlation peaks in repetitive texture differ by platform.

## Repeat the checks

Use the [Sitrec 2.227.0 sources](https://github.com/MickWest/Sitrec2/tree/2.227.0/src/gimbalLab) and this repository. In the commands below replace the example path with the unpacked Sitrec directory. Use Node 24 and Python 3.11. Install [the Python dependencies](Claims/data/gimbal-lab/requirements.txt) in a fresh virtual environment. Run on a copy because the last five scripts regenerate tables or images.

From the repository root, restore the exact thermal flyout for the pane measurements. The first command checks its size and SHA-256 before installing it.

```sh
python3 tools/media.py restore --github gimbal-in-3d-thermal-flyout
cd Claims/data/gimbal-lab
python3 -m pip install -r requirements.txt
node check.mjs /path/to/Sitrec2-2.227.0
node display.mjs /path/to/Sitrec2-2.227.0
node sensitivity.mjs /path/to/Sitrec2-2.227.0
python3 refit.py /path/to/Sitrec2-2.227.0
python3 refraction.py
python3 labels.py
python3 panes.py
python3 pane_arcs.py
python3 gap_plot.py
python3 plot.py
```

[Release hashes](Claims/data/gimbal-lab/inputs.json) · [Scores](Claims/data/gimbal-lab/scores.json) · [Recalculate scores from the release](Claims/data/gimbal-lab/check.mjs). The scripts recompute the flight checks, refit the two target models, measure the finished movie and plot stored tables. They start with the released density and pointing. The original weather search, density optimization, old replay and fixed-sweep track fits, and panorama registrations are summarized here as prior work. These scripts do not recreate those searches from the raw WMV.

*December 24, 2026 · Internally checked with AI assistance. [Back to the reconstruction](Gimbal3D.md) · [Report a correction](Verification.md#report-a-correction).*
