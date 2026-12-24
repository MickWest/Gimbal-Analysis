**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Findings.md.html)**

# What the checks establish

[Claim index](Claims.md) · [Calculation guide](Reproduce.md)

![The apparent drop ranges from 0.035° with projected aircraft up to 0.361° with bank plus pitch.](../images/panorama-drops.svg)

*One example of why the last column matters. The [leveling rule](Leveling.md) changes the apparent drop even when the cloud matches stay the same.*

| Question | Observation or calculation | Limit |
|---|---|---|
| [Why do the clouds arch more in Sitrec?](CloudArc.md) | The [new 3D replay](../Gimbal3D.md) reduces median absolute direction error from 1.09° to 0.38° across nine starting angles. Fixed depression misses 6.04 pixels at frame 600. | Image texture, pointing and flight use the same sequence. The first two groups still bend too much. [Check the inputs](../GimbalInputs.md). |
| [Does a 0.4° panorama drop require proximity?](Tilt.md) | The [actual panoramas](Tilt.md#where-is-the-frame-at-20-seconds) show 0.353° down after 20 seconds with bank plus pitch and 0.041° with projected aircraft up. A fitted 24.71 NM flight gives similar drops under both rules. | If horizontal, streaks favor projection in 89/100 early samples and 35/107 later ones. Physical tilt and distance remain open. |
| When was the illustrated sighting? | [Matching the clouds](Graves.md#repeat-the-frame-match) places the picture on slide 10 near WMV frame 514, about 17.15 seconds into the clip. The slide describes an observation within ten nautical miles. | An illustration cannot time a radar range reading or establish closest approach. [Compare the accounts](GravesSources.md). |
| When does the modeled target turn? | In the 8 [NM](README.md#terms-in-the-tests) example the ground component reverses near label 771. The horizontal airspeed average plotted at 891 covers 881–981 and centers on 931. [Compare image and model clocks](FrameTiming.md). | Ground reversal, minimum airspeed and change of altitude describe different events. Agreement in time depends on the path and on which event is compared. [Change the assumptions](Rise.md). |
| Does the patch rise? | With the calculated level, the patch moves up about 2.6 pixels relative to the clouds while it moves about 100 pixels sideways. A level error of 1.5° would cancel the rise. [Compare the symbol, patch and cloud features](PanoramaRise.md). | The inferred height change depends on the line of sight, cloud distance and range. [Check one path across three intervals](ThreeIntervals.md). |
| Does the measured area grow as predicted? | [Over matched pictures](Range.md#how-do-the-area-changes-compare) the patch grows 8.85% in white-hot and 4.02% in black-hot. Four modeled disks all fall short in white-hot and span the black-hot result. | The model assumes a resolved disk of fixed size. Glare and image processing can affect the patch area. |
| Is the shape simply turning in place? | The [axis ratio](Glare.md) changes and the ends become unequal. A rigid rotation of a fixed outline misses both. | This tests a particular image model. The [optical calculations](Shape.md) use assumed camera properties and cannot identify the source. |

The tests reuse one video. A second calculation on its pixels can expose a processing error. It supplies no independent range measurement.
