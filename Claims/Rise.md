**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Rise.md.html)**

# Does one flight path also fit the adjoining intervals?

[Direct measurements and predictions](data/rise-control.csv) · [Calculation](scripts/rise_control.py) · [Jet example](BankRise.md) · [Four panoramas](Pivot.md)

We extended the [same level jet](BankRise.md#add-cloud-parallax-with-the-assumed-camera-settings-held-fixed) through two adjacent windows of equal duration without changing its starting point at frame 868, speed, heading, camera parameters, wind or cloud altitude. The observer follows the same trajectory. The jet remains at constant spherical altitude. Each period starts with a fresh cloud patch. The prediction uses the ray through that patch on the same 15,000 ft moving layer. This is a test of one example after examining the clip. It is neither a blind validation nor a search over all level jets.

![The modeled jet rises about 2.55 px in all three intervals. The direct cloud match gives 5.88, 2.55 and 1.26 px.](../images/rise-windows.svg)

*Read across each row. The middle interval is the one used to choose the flight. The first two columns use different ways of aligning the same footage.*

## Where the fit holds

Projected aircraft up, per-window travel in native pixels. All measured values below refer to the dark [centroid](README.md#terms-in-the-tests). The direct column uses the [late-rise test’s 150 × 75 template](JetTest.md). The panorama combines many cloud matches. The two trackers need not follow the same feature.

| Frames | Left, direct | Left, jet | Up, direct | Up, panorama | Up, jet |
|---|---:|---:|---:|---:|---:|
| 811–868 | 122.96 | 117.20 | 5.88 | 2.26 | 2.53 |
| 868–925 | 101.95 | 99.39 | 2.55 | 2.59 | 2.55 |
| 925–982 | 78.32 | 84.81 | 1.26 | −0.20 | 2.56 |

**The local match does not carry over.** During the main rotation, the central template's vertical agreement is unusually close. Sideways travel still differs by 2.57 px. On either side the predicted rise stays near 2.55 px while measured travel depends on the window and tracker. In the following window all six projected crops show less rise and less leftward travel than the predictions. Their vertical shortfalls span 1.20–2.54 px and their horizontal shortfalls span 6.48–9.86 px. These crops overlap. They are sensitivity tests, not six independent replications.

The direct tracker is a single translation of cloud texture. A change in feature depth, shear, roll error, or a changing patch can matter. The first large template comes close to display lettering at its destination. Repeating with the upper 150 × 43 portion gives +5.57, +2.99, +0.43 px against +2.41, +2.43, +2.45 px. The full table retains all six [original rectangles](data/jet-crops.csv) in file order and all four orientation rules. Comparisons using a particular rule assume it gives the local vertical. No roll adjustment was fitted.

## Is the rotation window special?

For each placement compare rise during the middle 57 intervals with the preceding 57. The values below are differences of changes in centroid height, in pixels. The starting and ending frames move together.

| Middle window | Projected panorama | Bank plus pitch panorama | Projected direct template |
|---|---:|---:|---:|
| 863–920 | +1.30 | +1.98 | −0.27 |
| 868–925 | +0.33 | +0.93 | −3.33 |
| 873–930 | −0.01 | +0.53 | −2.51 |

A positive displacement within the turn survives. An extra burst of rise relative to the preceding interval is sensitive to the reference and boundaries. The following period includes a further image turn around 983 at its edge. Shifting the following window five frames earlier to 920–977 still gives a shortfall in all six projected direct crops. This does not diagnose the cause of that shortfall.

## What the percentages measure

In the [original bank-only comparison](data/cloud-parallax.csv), the model jet sightline falls 0.686 px and the cloud reference falls 3.233 px. The **net** predicted rise is 2.547 px. Relative to the pivot's 3.395 px this gives 75%. Relative to the centroid's 3.047 px it gives 84%. The pivot is a tracking proxy. Over all 58 positions the centroid differs from this jet by 2.66 px horizontally and 0.44 px vertically [RMS](README.md#terms-in-the-tests). The [30 NM fit to earlier frames](data/jet-forecast.csv) is a different test. It predicts a similar height change but overshoots local leftward movement by about 15 px.

**Reproduce.** Run `python3 scripts/rise_control.py` from the Claims folder with the [local files](Reproduce.md). The script checks the middle projected window against the [late-rise calculation](JetTest.md), then writes 216 rows to `out/rise-control.csv`. Positions are numbered from 1. Nominal windows have 57 frame intervals each. Nearby repeats shift all endpoints by five frames either way.

## Sensitivity to measurement choices

![Difference between measured and modeled displacement lengths before, during and after the rotation](data/RiseControl.png)

**Total displacement in the image.** For each crop, calculate the distance between its two centroid positions with the Pythagorean theorem and subtract the length of the model's displacement. This includes sideways travel, which dominates here. In the [length comparison](data/rise-lengths.csv), all 72 earlier combinations travel 1.33–10.95 pixels farther than the model, and all 72 later combinations travel 0.97–10.10 pixels less. Each set combines six overlapping crops, four choices of level and three placements of the same window. They share the same video and model. Rotating an entire displacement preserves its length. Changes to the rotation of each frame and to the matched cloud patch can still matter.

**Extrapolate the same jet backward.** It underpredicts leftward motion in all [five short intervals](data/rise-backward.csv) from frame 706 to 851 by 4.41–12.54 pixels. Fitting instead to those earlier intervals and forecasting the turn, the existing 30 [NM](README.md#terms-in-the-tests) run misses the direct measurements by 6.12 px horizontally and 0.50 px vertically RMS across the 58 pictures. The corresponding 25 NM run gives 2.66 and 0.68 px. These are conditional results for alternative fits.

**A different definition of extra rise.** Fit a line through the preceding 57 intervals of the [panorama centroid height](PanoramaRise.md) against lateral travel. Extend that slope over the travel during the next 57 intervals. With [projected leveling](README.md#terms-in-the-tests) the [height above that continuation](data/rise-excess.csv) changes from +0.48 to +1.02 to −0.35 px as the common boundary moves from 863 to 868 to 873. The displacement remains positive in all three windows. This differs from differencing successive equal-time rises above.

**Separate closure from angular motion.** In the nominal one-frame reconstruction, keep the starting elevation fixed and change only slant range from its modeled value at 868 to its value at 925. This gives +36.31 ft. Then change the elevation at the final range to get another +2.12 ft, for +38.43 ft in all. This is a decomposition of an assumed trajectory. It supplies no independent height or distance reading.

**The near path also needs an image test.** Treat the reconstruction's prescribed viewing directions as local angles in the spherical cloud model. At 15,000 ft the [hybrid check](data/rise-ramp.csv) gives 6.23 px up and 114.33 px left versus the direct 2.55 up and 101.95 left. Forcing the cloud feature to rise 6.006 m matches the vertical travel by construction and leaves the horizontal miss. This combines assumptions from two models. It can count cloud motion twice because the original angles already use cloud observations. It tests those directions, shared by the paper’s near and far constructions, and cannot choose a range.

### Can the reconstructed crossing be made to match the rotation?

The [crossing table](data/rise-crossings.csv) includes changes deliberately chosen to test sensitivity. None is an independent determination of wind or heading.

- Turn the assumed line through the 8 NM starting point from −20° to −27.9°. It gives a sign change in the along-line air component at **891**, followed by two more at 911 and 914. The last ground sign change is 771.
- Change the wind from 120 to 100 kt and recompute both aircraft paths. The air component changes sign at 910, 911 and 936. Replacing linear interpolation with a shape-preserving cubic leaves only 927.
- Repeat the linear run at 100.2 kt. Only 936 remains. A tiny negative component for one interval is weak evidence of an actual maneuver.

Run `python3 scripts/rise_stress.py` to reproduce these five tables and the earlier-fit errors. Run `python3 scripts/rise_plot.py` to draw the chart. [Code for the checks](scripts/rise_stress.py) · [Figure code](scripts/rise_plot.py).
