# Does the Gimbal rotation match a vertical U-turn?

[Gimbal](../../README.md) · [Claims](../../Claims/Claims.md) · [Media](../../Media/README.md)

In January 2015, a [U.S. Navy F/A-18 crew](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/) recorded [34 seconds of infrared video](https://www.dvidshub.net/video/956955/gimbal-uap) now known as Gimbal. A dark patch appears to turn against moving clouds. Did the object reverse direction as the image rotated?

**In the published reconstruction, a nearby object slows during the long rotation. The footage cannot establish an exact match between the rotation and a vertical U-turn.** Figure 7 places the lowest average horizontal airspeed 1.33 seconds before the middle of the interval it describes. Several paths fit parts of the cloud motion. No synchronized radar track is available here to tell us which path the object took.

[Yannick Peings and Marik von Rennenkampff](https://arxiv.org/pdf/2306.08773v2#page=11) describe a nearby path that reverses over the ground and climbs. They distinguish the earlier ground reversal from a later slowdown through the air. In a [later presentation](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=673s), von Rennenkampff argues that the long rotation precisely matches a reversal in the reconstruction and on radar.

The camera gives us a direction. We can move a target along that line of sight without changing where it appears. Three checks help separate what the footage shows from what the reconstruction assumes.

- [What did the aircrew report?](docs/Graves.md) Ryan Graves described a reversal seen from above. He later credited a reconstruction for the proposed climb.
- [Which track bends in Figure 6?](docs/Figure6.md) Rotate the plot to follow the black track of the observing jet and the pink track of the modeled target.
- [Does the rise against the clouds settle the range?](cloud-test/Gimbal-Figure9.md) The patch rises about 4.6 pixels relative to tracked cloud texture in Figure 9. The authors’ 8 and 30 nautical mile examples use the same viewing directions, so both predict the same apparent motion for a given cloud scene.

[Reproduce and challenge the results](docs/Verify.md)

## 1. When does the turn happen?

In the [code](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L318-L400) behind [Figure 7](https://arxiv.org/pdf/2306.08773v2#page=14), the lowest average horizontal airspeed is 33.99 knots at label **891**. Look up that row in [the speed table](timing/results/model.csv). The first of ten speeds covers frames 881–891 and the last covers 971–981. The midpoint of 881–981 is **931**, or **1.33 seconds later** at the model’s 30 frames per second.

**Matching the graph to the video.** The paper describes 1,034 pictures. The archived video has 1,031. The chart provisionally matches the first picture to paper frame 1. The estimated rotation percentages depend on that choice. The 40-frame difference between the plotted label and the midpoint follows from the averaging alone.

![The patch is about halfway through its rotation at frame 891 and almost finished at 931. The same airspeed average is shown at both times.](figures/timing.png)

*The top panel tracks how far the long axis of the infrared patch has turned between two relatively steady angles. The bottom panel shows modeled horizontal airspeed. The dashed curve uses the paper’s labels. The solid curve places each average at the mean time of its contributing speeds. Diamonds mark individual ten-frame speeds. [Image data](data/axis.csv) · [Speed data](timing/results/model.csv) · [Plot code](scripts/figure.py)*

**How much has the image rotated?** With the alignment shown, the long rotation is about 50% complete at 891 and 97% at 931. Across nine ways of selecting pixels, it reaches halfway at 891–895. If the [three Figure 9 panel matches](docs/Verify.md#the-image-clock) also apply to Figure 7, the corresponding estimates are 46%, 98% and 893–897.

**How slow is the modeled object during the rotation?** The lowest ten-frame horizontal airspeed with its midpoint in the shaded band is **32.06 knots**, close to the **30.87 knot** minimum for the entire track. Four of six centered averages in the band are below 50 knots, compared with all six as plotted. Each of these averages covers 3.33 seconds, too long to pinpoint an instant of reversal.

| In the 8 nautical mile example | Model frame or interval |
|---|---:|
| Paper's first rotation marker | 720 |
| Ground motion changes sign on the chosen line | 771 |
| Paper's long rotation band | 861–920 |
| Measured 10% to 90% of the rotation, with the chart’s alignment | 868–925 |
| Center of lowest average horizontal airspeed | 931 |
| Air-relative velocity changes sign along the ground track | 941 |
| Lowest individual horizontal airspeed | 941–951 |
| Motion through the air changes from upwind to downwind | 961 |

Wind can move an object over the ground even when it barely moves through the air. A change of direction along one axis still allows motion sideways or upward. During 941–951 the modeled object moves horizontally through the air at 30.87 knots and climbs at 12.59 knots.

Centering the lowest average **ground speed** moves its marker from 711 to 751. The first reversed ground interval starts at 771 and ends at 781. The program prints the end label.

**How much does the chosen path matter?** With a different wind direction and track angle, another 8 nautical mile path ends at nearly the same range but changes from upwind to downwind at 881. It also reverses three times over the ground. The [48 settings](timing/docs/Sensitivity.md) show how selecting a path after seeing the rotation could produce a timing match.

[How the averaging works](timing/docs/Model.md) · [How the rotation was measured](docs/Verify.md#the-image-clock) · [What changes with the assumptions](timing/docs/Sensitivity.md)

The [paper’s data statement](https://arxiv.org/pdf/2306.08773v2#page=30) points to the authors’ repository. The [timing question](https://github.com/ypeings/Gimbal-UAP/issues/1) asks how to compare the speed curves with the rotation markers. [Check the proposed centering](docs/Figure7-issue.md).

## 2. Which flight paths fit the clouds?

A [separate survey](survey/report.md) tests straight level flight, a level turn and a reversal with an optional climb. Its reversal follows different rules from the path in Figure 7. Ten starting ranges, three kinds of motion, three camera models and five sets of environmental assumptions give 450 configurations. The survey then refines 18 fits using both local cloud motion and the full panorama.

Within each of the 15 combinations of camera and environment, the turn starting at 32 nautical miles (NM) fits both local cloud motion and the panorama better than the reversals starting at 4, 6 or 8 NM. The result holds in **all 45 comparisons**, including the **32** in which the solver reported success for both fits.

| Starting distance and path | Median local error, pixels | Median panorama path error, pixels |
|---|---:|---:|
| 4 NM reversal | 9.31 | 368.47 |
| 6 NM reversal | 5.48 | 260.45 |
| 8 NM reversal | 3.63 | 180.08 |
| 8 NM turn | 2.90 | 63.76 |
| 20 NM turn | 2.12 | 33.47 |
| 32 NM turn | 1.96 | 33.81 |

Each error column gives the median of 15 root-mean-square errors per path, one per setting, before the [18 refinements](survey/results/joint/Results.csv). Smaller values mean a closer fit. All distances are initial ranges. One nautical mile is 1.852 km.

**The type of motion matters as well as distance.** At 8 NM the turn fits both measures better than the reversal in 12 of 15 settings. The median panorama error at 20 NM is slightly smaller than at 32 NM.

Each 32 NM turn appears in three comparisons. Both errors use the same clouds. [All 45 reversal fits](results/comparison.json) reach a parameter limit, including 11 at the limit for stop time. None of the 15 turns at 32 NM reach a parameter limit, but four run out of solver evaluations. These restrictions could affect the ranking. The scores give no odds for a distance and leave other nearby paths open.

[Matched pairs](results/pairs.csv) · [All fits](survey/results/survey/Results.csv) · [Methods](survey/METHODS.md) · [What each observation constrains](survey/OBSERVATIONS.md)

## What would decide it?

To test the radar claim, identify the contact that corresponds to the infrared source and synchronize its radar positions, altitude and uncertainties with the video. Define the reversal, reference frame and allowable timing error before fitting. To compare paths using the clouds, first constrain the camera orientation and cloud geometry independently. A bend in a stitched panorama alone cannot tell us the target’s altitude.

[The rotation study](../Rotation/results/axis.csv) supplies the measured angles. [The Katana study](../Katana/README.md) tests how to level the cloud panorama. The survey uses earlier cloud matches and its own camera models. The [IB6830 comparison](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) tests atmospheric transmission separately.

[Run the checks, inspect the source versions or suggest a correction](docs/Verify.md)

Run this study’s commands from `Studies/Reconstruction/`. [Set up the files and verify this edition](../../Verification.md).
