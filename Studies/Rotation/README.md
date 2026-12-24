**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Rotation/)**

# What rotates in the Gimbal video?

[Gimbal](../../README.md) · [Claims](../../Claims/Claims.md) · [Media](../../Media/README.md)

The [U.S. Navy’s 34-second Gimbal video](https://www.dvidshub.net/video/956955/gimbal-uap) was recorded in January 2015 by an [F/A-18 crew](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/). Watch the bright patch near the center of [the recording](source/GIMBAL.wmv). When the display switches from white-hot to black-hot, the patch becomes dark. Follow its long axis, the line running lengthwise through the patch.

![Nine enlarged crops of the Gimbal display from frame 100 to 1020](../../Claims/data/shape-examples.png)

*The first two crops show the patch in white-hot. Compare the tilt in frames 800, 880 and 960. The crops are enlarged seven times and brightened 1.6× for viewing.*

**The axis turns about 3.5° clockwise over the first 20 seconds. The largest of four later turns is about 65° counterclockwise.** Both angles describe the patch relative to the edges of the video. Its changing orientation alone cannot tell us whether the target itself rotated.

[Mick West describes the image as fixed early in the clip](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=755s). [Marik von Rennenkampff argues](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=764s) that the shape's behavior relative to the stabilized picture and the clouds rules out rotating glare. What would the measurements look like if the early image stayed fixed?

A fixed axis would give the same angle throughout, within measurement error. The early comparison spans the display change, which could affect which pixels we measure. But the axis also turns clockwise [before the change and again afterward](docs/Method.md#time-and-reference-angles). In [nine tests](results/summary.json) that vary the brightness cutoffs and the rows measured, the early change ranges from +2.32° to +4.98°. All nine use the same footage.

[Method](docs/Method.md) · [Independent calculations and limitations](docs/Checks.md)

![The image axis drifts slightly in the first 600 pictures and turns in four much larger steps later.](figures/axis.png)

*The upper panel shows all four late changes. The lower panel enlarges the first 600 pictures to show the early drift. Gray gives the individual readings behind the smoothed line. [Values](results/axis.csv) · [Check the plot](docs/Checks.md#check-the-plot)*

## A quick check

Open the [frame table](results/axis.csv). Use **`paper_label`, which starts at 1**, for every frame number below. The first column, `frame_zero`, starts at 0. The [flight-path paper](https://arxiv.org/pdf/2306.08773v2#page=14) describes 1,034 pictures and the WMV has 1,031. We provisionally align their first frames.

Read `angle_deg` as the tilt of a line. Horizontal is zero and clockwise is positive. A line has no arrowhead, so two angles 180° apart describe the same axis.

To check the third turn, take the median of `angle_deg` for frames 835–855 and again for 950–970. The change is −41.14° − 24.09° ≈ **−65.2°**. Halfway between those angles is about −8.52°. Starting at frame 855, look for the first five-frame median (`median5_deg`) to reach or pass that angle. It happens at frame 891. Across the nine tests the crossing ranges from frame 891 to 895.

| Late turn | Starting angle | Ending angle | First frame halfway through the angle change |
|---|---:|---:|---:|
| First | 50.22° | 40.83° | 722 |
| Second | 41.59° | 24.09° | 818 |
| Third | 24.09° | −41.14° | 891 |
| Fourth | −41.14° | −64.97° | 983 |

We chose the [before and after intervals](docs/Method.md#time-and-reference-angles) after watching the video. The patch can shift during the pauses, so one turn’s ending angle can differ from the next turn’s starting angle. The early comparison uses frames 1–30 and 571–600. Their medians are 47.11° and 50.57°.

## Can stabilization distinguish a rotating object from glare?

Suppose you rotate a frame by 10°. The displayed target, the border and each cloud feature all rotate by 10°. Subtracting the rotated border angle from the rotated target angle gives the same difference as before. This checks whether the patch is fixed **in the delivered picture**. It cannot tell us the angle of an optical component inside the pod.

Clouds raise a second issue. The direction a cloud travels across the picture can change as the aircraft turns and the camera tracks the target. A change in that direction alone need not be a rotation of the whole image. A cloud feature's orientation and its velocity are separate measurements.

A mark added to the final display would stay fixed on that display. A streak of glare formed earlier in the optics could turn when the system rotates the image. The outline of a moving body could also turn in the picture. The recording gives no independent reading of the pod’s roll, the optical derotator’s angle or the target’s orientation.

**What would help?** Measure an independent reference for optical rotation. Specify a rule for the whole clip, including the early drift, each step and the pauses. Test it on another recording with known camera behavior. A disagreement would count against that rule. This study has yet to validate a controller or an optical model.

## Where the result goes

[The reconstruction study](../Reconstruction/README.md) compares these measurements with a modeled turn. That comparison reuses this video. [The Katana study](../Katana/README.md) examines how to align the clouds. [The IB6830 comparison](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) asks how much radiation reaches a camera through the atmosphere. Transmission alone cannot explain the rotation.

[Run the measurement and compare the tables](docs/Method.md#repeat) · [Repeat the two other measurements](checks/README.md#repeat-the-checks) · [Check or challenge the result](docs/Checks.md)

Run this study’s commands from `Studies/Rotation/`. [Set up the files and verify this edition](../../Verification.md).
