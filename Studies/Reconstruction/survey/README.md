**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/)**

# Gimbal: what paths can fit the video?

**Several different target paths can reproduce important parts of the Gimbal video. The current analysis does not establish one distance, one trajectory or one physical explanation.**

This survey is part of the [Gimbal reconstruction](../README.md). It compares flight paths using an earlier set of cloud measurements. The [timing comparison](../README.md#1-when-does-the-turn-happen) asks a separate question about when the modeled target slows.

**Start with the [illustrated report](report.md)** — or open [the offline reading page](report.html) locally. No software installation is needed to read it.

![The source video at several times](figures/SourceContactSheet.png)

[The analyzed recording without sound](../../../Media/README.md#the-analyzed-recording-without-sound) ([YouTube](https://www.youtube.com/watch?v=RLeNXzluE8M)) · [The conditional flight paths](../../../Media/README.md#the-conditional-flight-paths)

https://github.com/user-attachments/assets/e3323f63-1202-4126-88c2-d7dadc9d5e21

## What we tested

We tested **450 configurations**, using distances from 2 to 120 nautical miles, three kinds of target motion, three camera models and five shared sets of environmental/calibration assumptions. We then refined **18 cases** to fit cloud motion and the curved cloud panorama—the “Katana”—together.

The wider search finds good cloud-motion and Katana matches for several level-flight paths, including a straight path starting at 20 nautical miles and turning paths at 12, 20 and 32 nautical miles, under different assumptions. The 6–8-nautical-mile stopping examples have larger errors and push their stopping time to the search boundary. This is a comparison of tested models, not a statistical rejection of every nearby trajectory.

| Example from the joint fits | Local cloud-motion error | Whole Katana-path error |
|---|---:|---:|
| Straight, initially 20 NM | 1.69 pixels | 7.97 pixels |
| Turning, initially 12 NM | 1.79 pixels | 4.03 pixels |
| Turning, initially 32 NM | 1.68 pixels | 4.51 pixels |
| Stop/reversal with climb, initially 8 NM | 2.98 pixels | 26.56 pixels |

Lower error is better. The turning examples use different winds and fields of view and each fits six roll corrections. The 32 NM turning fit reached its evaluation limit. A nautical mile is 1.852 kilometres. The distances in this table are initial ranges.

## Which comparisons depend on the speed rule?

In the initial survey, **level turns** at 32 NM had lower local and panorama errors than level turns at 8 NM in 14 of 15 settings. Only two pairs had two successful fits clear of parameter limits. The 32 NM turn won on both measures in one of them.

Against **nearby reversals**, the 32 NM turns had lower errors on both measures in 45 of 45 comparisons. The survey required a nonnegative cubic term in the reversal speed. Allowing negative values left 40 of 45. The solver reported no convergence in 22 refits. [Compare the motion rules and solver results](report.md#what-changes-when-the-speed-rule-changes).

## Why the Katana does not settle the question by itself

The Katana is made by lining up the clouds in overlapping frames. Rotating the entire finished curve cannot remove its bend. Changing the selected cloud features or applying different corrections to individual frames changes the calculation. The same physical cloud motion can then produce a different best-fitting curve.

The panorama is useful, but it is derived from the same cloud observations as the local-motion scores. It is not a second independent measurement of distance or tilt.

## What is still missing?

The models do not yet jointly predict the target's apparent rotation, size, brightness and shape, or explain the timing of the late image jolts. Camera calibration, winds, true aircraft motion and numerical radar data remain uncertain or unavailable. Some display-angle disagreements remain even in the better cloud fits.

The statistical analysis reports comparisons, sensitivity and time-block resampling. It does not assign probabilities to target distances or claim a blind validation test. The [32-channel observation audit](OBSERVATIONS.md) explains what is measured, assumed, fitted and still missing.

## Read or check the work

- [Full report with figures and video links](report.md)
- [Methods and statistical limitations](METHODS.md)
- [Observation audit](OBSERVATIONS.md)
- [Sources and reuse status](SOURCES.md)
- [Complete broad-search scores](results/survey/Results.csv) and [joint-refinement scores](results/joint/Results.csv)
- [Reproduce the calculations](REPRODUCE.md)

Five [separate archives](../../../Media/README.md) hold detailed records for the 450 broad fits. The complete score tables and all 18 refined scenes are included here. The [input guide](Inputs.md) links the measurements, models and file checks.
