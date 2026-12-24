**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/CloudStops.md.html)**

# Can a level jet fit the clouds and give both apparent stops?

## Question

**Follow-up, 22 December 2026, summarized.** Could a distant jet flying straight and level match the motion we see against the clouds, yet appear to stop twice when reconstructed on a nearby path? Does that result survive if we keep the original camera leveling?

This follows our [test of Yannick Peings’s proposal](../Studies/Reconstruction/timing/docs/TwoStops.md#question). [Peings](https://x.com/The_Cholla/status/2135507451994640516) describes zero ground speed at the first bump and zero airspeed during the long rotation. The distant-jet test is our follow-up.

## Answer

**A simulated level jet can give both apparent stops when projected onto a nearby line. We chose the example and nearby range after seeing the timing windows.** The close cloud match depends on six roll corrections fitted to the same motion.

![Original leveling predicts the wrong vertical trend. Fitting six roll values follows the measured curve. For the same flight, either calculation gives the same apparent horizontal reversals near 722 and 868.](data/CloudStops.png)

*The plots hold the simulated 24.34 NM flight fixed. Changing the roll correction changes the cloud fit above. Both versions give the same apparent reversals on the nearby path below.*

With the original camera leveling, the [straight-flight search](Straight.md#how-much-does-calibration-matter) missed the late rise. Under that leveling, the patch moved **2.65 pixels up** relative to the clouds during the long turn. The search kept the leveling fixed and adjusted the flight and scene. It found a jet starting 30.26 NM away that gave **5.34 pixels down**.

We can test the timing separately. Take a simulated jet starting 24.34 NM away and flying straight and level at 261 knots through the air. Keep its viewing directions but put the object at 7.35 NM on the first ray. Constrain the nearby horizontal path to a line parallel to the wind. The reconstructed object reverses over the ground near frame **722** and through the air near **868**, at the start of the long turn. Frame 722 falls in the [first angular turn](../Studies/Reconstruction/timing/docs/TwoStops.md#which-bump) (718–724), after the initial upward movement (717–719). The nearby path stays within 8 NM and finishes 10.03% closer than it began.

## What did fitting the camera change?

Camera roll determines how much of the large sideways motion appears vertical. We wanted to know whether uncertainty in that angle could account for the difference. The [original study](Straight.md#how-much-does-calibration-matter) fitted six roll values to the cloud motion along with the flight path. A smooth curve joins them. No independent calibration here establishes that the camera followed that curve.

| Calculation | Horizontal RMS | Vertical RMS | Motion during the long turn |
|---|---:|---:|---:|
| Original leveling, flight and scene refitted | 2.96 px | 15.87 px | 5.34 px down |
| Original leveling, 24.34 NM flight held fixed | 3.68 px | 50.32 px | 0.81 px down |
| Same 24.34 NM flight, six fitted roll values | 0.96 px | 0.68 px | 1.66 px up |

The first row gives the [saved search result](data/straight-fit.json) called `fixed_level`. The last two rows isolate the effect of roll on the same flight. Removing the six adjustments leaves every viewing direction unchanged, so the apparent stop times stay the same. The flight itself was selected with the adjustments in place. **The timing shows a geometric possibility. The small cloud error cannot independently confirm the jet’s path.**

The [saved flight](data/straight-fit.json) called `smooth_hold` predates this timing test. Its optimizer omitted WMV pictures 815–950 from the position and display penalties, including the long turn. The cloud measurements still connect positions across that interval, and the fit uses data on both sides. This limits the independence of the check. Within that interval the horizontal and vertical errors are 1.35 and 1.29 pixels RMS.

The explanation is geometric. The observer turns. At short assumed range, the intersection of the moving sightline with the chosen ground line can change direction even though the true source keeps moving. [Straighten the observer’s route](Coryat.md) between the same endpoints, keeping the source fixed on its level flight, and both apparent stops disappear. That control tests the mechanism. It changes the viewing directions.

## A fraction of a frame

The two original fits use a 120 kt wind from −35° relative to the observer’s initial heading. The cloud layer moves at 17 kt from −65°. Neither fit was adjusted for this comparison.

| Saved fit | Assumed near start | Ground crossing | Air crossing | Range reduction | Cloud error, horizontal and vertical |
|---|---:|---:|---:|---:|---:|
| Full clip (`smooth`) | 7.30 NM | 722.17 | 867.62 | 10.03% | 0.95 and 0.59 px |
| Omit WMV 815–950 (`smooth_hold`) | 7.35 NM | 722.48 | 868.24 | 10.03% | 0.96 and 0.68 px |

The long turn reaches 10% of its angular change at label 868 on the main clock. Both air crossings round to that picture. **We cannot distinguish 0.38 frame before from 0.24 frame after onset.** Those differences are about 13 and 8 milliseconds. The velocities span ten frames. Using the five-frame cloud anchors instead moves the air crossings to 869.35 and 869.65. The [clock alignment](../Studies/Reconstruction/docs/Verify.md#the-image-clock) also has a two-frame alternative. The decimals let readers check the arithmetic.

The [original search](../Studies/Reconstruction/timing/docs/TwoStopsMethods.md#how-sensitive-is-the-count) counted a crossing at 868.00 and rejected one at 867.99. On those same 454 settings, applying the same tolerance to both ends of both windows gives **19 matches** with the strict rule, **23** after rounding to the nearest frame and **30** with one extra frame on each side. These are sensitivity checks. They give no calibrated timing error or chance probability.

## Farther inside the turn

A second example keeps the original full-clip jet’s airspeed, heading, altitude, observer air motion and camera settings. Change the aircraft wind from −35° to −32° at 120 kt. Add the same change in velocity, a vector of magnitude 6.28 kt, to the clouds too. The cloud wind becomes 14.73 kt from −43.67°. This changes very little about the motion of the three bodies **relative to one another**. We recalculated the spherical geometry and the cloud projection. Leaving the clouds at their original wind while changing the aircraft wind would give a 38.37 pixel horizontal error.

| Near start | Ground crossing | Air crossing | Range reduction | What matches |
|---|---:|---:|---:|---|
| 6.50 NM | 720.31 | 874.00 | 13.59% | Both angular windows on either clock |
| 6.60 NM | 718.75 | 873.47 | 13.63% | First upward bump and first angular turn on the main clock, plus the long turn |

The full-clip errors remain **0.95 and 0.59 px**. The 6.60 NM upward match depends on sampling. With five-frame velocities the ground reversal moves to 719.91, beyond the upward window of 717–719. Neither trial represents measured winds.

We can even target the specific 720.83 and 874.46 crossings of the [6 NM example](../Studies/Reconstruction/timing/docs/TwoStops.md#one-path-two-reference-frames). Solving for starting distance and wind direction with the same shift applied to cloud motion gives 6.425686 NM and −31.867851°. Two free inputs were chosen to match two times. This demonstrates how closely a selected case can agree.

## What the fit leaves open

- **Camera calibration.** Both saved fits use six fitted roll corrections and an adjusted observer airspeed. Only about two thirds of the modeled azimuths fall in the displayed bins. An independent measure of roll, such as a visible horizon in a comparable recording with known attitude, would make a stronger test.
- **Local errors.** The 24.34 NM example predicts 97.22 pixels left and 1.66 up during the long turn. We measured 100.99 left and 2.65 up. Subpixel RMS over the clip does not mean every picture agrees to one pixel.
- **Range.** The 10–20% filter applies to the apparent nearby path. The simulated jet closes by only about 2%. Matching cloud motion does not show that a jet would match the change in infrared size or brightness.
- **Inference.** A good cloud fit and both timings can coexist without a real reversal. The test gives no radar range, identification or optical explanation. It does not test the likelihood of either trajectory.

## Repeat the check

From `Claims` with Python 3.11 and the [study packages](requirements.txt), run

```sh
python3 scripts/cloud_stops.py --check
python3 scripts/cloud_stops_plot.py
```

[The calculation](scripts/cloud_stops.py) uses the saved parameters, [8,179 match pairs](data/matches.csv), [centers](data/straight-centroids.csv) and [cloud placements](data/straight-flow.csv). It projects the cloud points through [the straight-flight model](scripts/straight.py) at 207 anchors, interpolates predicted positions and scores all 1,031 pictures. It verifies visibility and compares the modeled rays directly with those entering the nearby calculation. The [original study](Straight.md#reproduction) explains how to repeat the measurements and fit from source.

Use the [same intersection and crossing rules](../Studies/Reconstruction/timing/docs/TwoStopsMethods.md#what-the-control-tests) at 30000/1001 frames/s. Label WMV zero as 1. In plan view, the line passes through the initial near point and runs parallel to the wind. Compute signed horizontal velocities in that plane. Calculate climb separately from distance to Earth’s center. At each apparent horizontal reversal the reconstructed object is still climbing. Require exactly one reversal in each reference frame, positive distances within 10 NM, 10–20% reduction, a positive late rise and full-clip RMS below one pixel per axis. We chose these criteria to compare with the existing fits.

The check compares [all five trials and controls](data/cloud-stops.json), [interval velocities](data/cloud-stops.csv) and [every measured and modeled position](data/cloud-stop-paths.csv) with the saved results at six decimal places. [The plotter](scripts/cloud_stops_plot.py) writes `out/CloudStops.png`. We selected scenarios after seeing the timing windows. The original grid and its definition are unchanged.

**Draft · 22 December 2026.** [Checks and limitations](../verification/TwoStops.md#cloud-fit-follow-up) · [Report a problem](../Verification.md#report-a-correction)

## Outcome

**22 December 2026 · Draft.** The two apparent stops survive the fixed-leveling check. The close cloud fit depends on the fitted camera roll. Independent roll measurements could test it. Mick West requested this comparison. AI agents prepared the calculations, article and checks. [Review record](../verification/TwoStops.md#cloud-fit-follow-up) · [Questions and responses](../Responses.md)
