**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/RiseMeasurements.md.html)**

[Gimbal](../README.md) / [Claims](README.md)

# How far does the dark patch rise?

**About 2.6 pixels relative to the clouds during the main rotation**, using the aircraft’s projected up direction to level the picture. The direct cloud match gives 2.55 pixels. Three panorama calculations using that same definition of up give 2.59 to 2.65 pixels. The values come from one recording. They share inputs, so their spread is not an uncertainty interval.

![The measured patch rises overall during frames 867–924, with small fluctuations around the selected level flight.](data/JetTest.png)

*The light blue line follows one cloud sample. The dark blue line uses the panorama and ends at +2.64 pixels. The smooth prediction comes from a [level jet chosen to fit this interval](JetTest.md). The frame numbers here start at zero.*

**The level is the main uncertainty.** The patch moves about 100 pixels sideways in this interval, so each degree of tilt changes the rise by about 1.75 pixels. An error of 1.5° would cancel it. The [best straight, level path](Straight.md) applies fitted corrections of 1.4° to 1.8° here. That path rises 1.7 pixels with its corrections and falls 0.9 without them.

Each row tracks the center of the dark patch (its centroid). Positive numbers mean upward motion in pixels of the original WMV. To compare methods, first hold the interval and the definition of up fixed.

| WMV frames, starting at 0 | How the clouds were aligned | Leveling rule | Rise in pixels |
|---|---|---|---:|
| 867–924 | [Match one 150 × 75 cloud patch directly](data/jet-video.csv) | Projected up | 2.55 |
| 867–924 | [Panorama with motion measured between anchor frames](data/pivot-intervals.csv) | Projected up | 2.59 |
| 867–924 | [Interpolate positions between anchors five frames apart](data/red-native.csv) | Projected up | 2.64 |
| 867–924 | [Measure translations frame by frame](data/straight-paths.csv) | Projected up | 2.65 |
| 867–924 | [Measure motion between anchors](data/pivot-intervals.csv) | Bank plus pitch | 2.76 |
| 867–924 | [Interpolate positions between anchors](data/red-native.csv) | Bank plus pitch | 2.80 |
| 867–924 | [Measure motion between anchors](data/pivot-intervals.csv) | Bank only | 3.00 |
| 867–924 | [Measure motion between anchors](data/pivot-intervals.csv) | Cloud streaks | 6.61 |
| 818–938 | [Match the three Figure 9 panels to the WMV](../Studies/Reconstruction/cloud-test/results/figure9.csv) | Projected up | 4.56 |

**Leveling** sets the vertical direction. “Projected up” calculates how the aircraft’s up direction appears in the camera view. “Bank plus pitch” adds a correction for nose angle to the wing tilt. Bank alone omits that correction. Leveling by cloud streaks assumes the streaks are horizontal. Inclined cloud bands can bias that result. [Compare the four panoramas](Pivot.md).

**What else rises?** In the [interpolated comparison](RedLine.md), the image center rises 2.99 pixels and the aircraft symbol’s ring rises 7.52 pixels. Part of the ring’s movement comes from rotating each picture around a point below it. In [Figure 9](../Studies/Reconstruction/cloud-test/Gimbal-Figure9.md), the distance from a drawn guide changes by 6.71 pixels. Those are different measurements. None by itself gives a climb rate.

## Frame numbers

The archived WMV has 1,031 pictures. Subtract one from a **one-based WMV** number to get the **zero-based WMV** index used here.

| Event | WMV index | WMV counted from 1 |
|---|---:|---:|
| First picture | 0 | 1 |
| 10% through the long rotation | 867 | 868 |
| 50% | 890 | 891 |
| 90% | 924 | 925 |
| Last picture | 1030 | 1031 |

**Paper labels need a separate check.** The paper describes 1,034 pictures. Matching the images in its Figure 9 puts labels 821, 881 and 941 at WMV indices 818, 878 and 938. The [timing comparison](FrameTiming.md) tests two possible alignments of the paper’s speed curve. Never apply the one-frame conversion to a model label without stating how the two recordings were aligned. [Recording and clocks](../Evidence.md#one-recording)

## Check a row

In `red-native.csv`, filter `method` to `projected`. Subtract `patch_up` at `wmv_zero` 867 from its value at 924. The difference is −39.50247 − (−42.14154) = 2.63907 pixels. In `pivot-intervals.csv` use `first` 868 and `last` 925 and read `object_up`. The [comparison tests](../tests/test_measurements.py) repeat each row from the saved files.
