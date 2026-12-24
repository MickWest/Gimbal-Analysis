**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Rotation/docs/Checks.md.html)**

[Gimbal rotation](../README.md) / Checks

# What has been checked?

The [second implementation](../checks/README.md) uses the same recording. The first program and its results were available when the alternative measures were chosen. Agreement checks the method on this recording. It cannot show what turned inside the camera.

![The midpoint of the long rotation falls at 891 for the main measurement and at 892 for both alternatives.](../../../images/rotation-checks.svg)

*All three methods use the same footage. Their agreement tests how sensitive the timing is to the choice of pixels.*

| Check | Result | Limit |
|---|---|---|
| [Primary measurement](Method.md#repeat) on macOS and Linux | The grayscale crop hashes and frame tables matched exactly. The largest absolute difference in the summary was below 10⁻¹². | Same algorithm. FFmpeg 7.1.1 on macOS and 9.0.2 on Linux, Python 3.11 and [pinned packages](../requirements.txt). The processor of the Linux computer was not recorded. |
| [Separate implementation](../checks/README.md#repeat-the-checks) | All 9,270 angle values agree to the precision of the table. | Same thresholds and pictures. The transition frame is omitted. |
| [Edge ellipse and contrast weighting](../checks/README.md) | Both put the midpoint of the third turn at frame 892. Their early estimates are +3.56° and +3.94°. | Short rotations were less stable. Two settings missed a 90% crossing. |
| [Direct check of the results](../scripts/check.py) | A run in a fresh local environment passed. The checker compares the CSV byte for byte and allows an absolute difference of 10⁻⁹ for decimal values in the summary. | The tolerance measures numerical agreement only. |
| Outside human replication, measurement of pod roll and a test on another camera | Open | No claim of optical calibration or source identification. |

If you find a discrepancy, give the recording hash, frame convention, angle definition, pixels selected, and before and after times. A still or a written objection is enough to start. For an alternative optical mechanism, specify the optical stage and an observable prediction that differs from the other explanations. Include the settings that failed as well as those that succeeded.

[Code and repeat instructions](../checks/README.md) · [All measured values](../results/axis.csv)

## Check the plot

Recalculate the centered five-picture medians from [axis.csv](../results/axis.csv) using
[the plotting script](../scripts/figure.py). Picture 372 mixes polarities and has no
individual angle. The chart contains 1,022 smoothed values. The early windows give
47.11° and 50.57°. The four halfway crossings occur at pictures 722, 818, 891 and 983.
Use the table for exact values where the individual gray readings are hard to distinguish.
