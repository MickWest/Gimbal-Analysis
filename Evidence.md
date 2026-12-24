**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Evidence.md.html)**

[Gimbal overview](README.md) / Evidence guide

# How the studies use the evidence

## One recording

[Naval Air Systems Command](https://www.dvidshub.net/video/956955/gimbal-uap) is the source of the released footage. The [archived WMV](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/) has 1,031 pictures at about 30 per second. It is a recording of a processed display. The original camera calibration and detector data are unavailable here. A different encoding may have different pixel values or timing.

![Selected frames show the bright patch becoming dark as the camera sweeps across the cloud layer.](Studies/Reconstruction/survey/figures/SourceContactSheet.png)

*The [reconstruction survey](Studies/Reconstruction/survey/SOURCES.md) sampled these pictures from its copy of the display. Check each study’s frame numbering before comparing times.*

[When was Gimbal recorded?](Date.md) compares the Navy range fouler form and briefing, conflicting dates, the two video counters and the weather. An unknown clock time affects which wind profile to use. It has no effect on the number of pictures between two events in the same clip.

[The GoFast comparison](GoFast.md) asks whether the same crew made both recordings on the same flight. Its [wind and distance check](GoFast.md#could-the-aircraft-reach-the-stronger-wind) shows why the wind in one clip cannot simply be assigned to the other.

The [first](images/frame-0.png) and [last](images/frame-1030.png) pictures in this guide are the grayscale frames used in [the Katana study](Studies/Katana/PROVENANCE.md#s1--the-recording), from the WMV with SHA-256 `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd`. Courtesy of Naval Air Systems Command. [Usage information](https://www.dvidshub.net/about/copyright). No endorsement implied.

| If you want to check… | Start with | Evidence it uses | What it cannot supply by itself |
|---|---|---|---|
| How far the frame centers appear to drop | [Katana](Studies/Katana/README.md#how-much-does-the-choice-of-level-matter) | 8,179 cloud patch matches, display readings and two ways to level the image | A calibrated elevation angle or distance |
| Whether the modeled reversal coincides with the long rotation | [Reconstruction, timing](Studies/Reconstruction/README.md#1-when-does-the-turn-happen) | Published sight lines, wind, a chosen starting distance and the measured image angles | Synchronized radar positions |
| Which paths fit the cloud motion | [Reconstruction, survey](Studies/Reconstruction/survey/README.md) | A separate extraction of 8,120 matches, display constraints and flight models | A unique distance or a direct test of every published path |
| Whether the patch stays fixed on the screen | [Rotation](Studies/Rotation/results/axis.csv) | Shape and brightness in the released pictures | Physical orientation of the source or internal camera components |
| Whether the air could transmit a distant heat signal | [IB6830 comparison](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md#short-answer) | An identified airliner in a separate video, weather profiles and assumed infrared bands | Camera detection thresholds or a prediction of optical rotation |

[Compare the rise measurements on a single frame scale](Claims/RiseMeasurements.md#frame-numbers).

[Katana](Studies/Katana/docs/METHOD.md#1-decode-the-video) numbers the pictures **0–1030**. [Rotation](Studies/Rotation/results/axis.csv) gives both that index and **1–1031**. The timing comparison assigns picture zero to frame 1 of the [published input table](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov). The [paper’s discussion of aircraft rate of turn](https://arxiv.org/pdf/2306.08773v2) describes 1,034 frames and samples every tenth frame. The table ends at 1,031 with 6° right. The last archived picture shows 7° right. That discrepancy cannot by itself identify an offset. Aligning the first pictures is a working convention. The 40-frame averaging shift is internal to the code and holds regardless of the alignment. The survey uses an earlier measurement set, with its own source record. Compare the actual pictures before matching frame labels from other copies.

## What counts as a turn?

A driver reversing along a road has zero speed along the road at the turnaround. An aircraft flying into a headwind stronger than its airspeed can move backward over the ground while still making headway through the air. An airspeed minimum, a change in direction relative to the ground and a reversal along the wind are different events.

In the [8 nautical mile example](https://arxiv.org/pdf/2306.08773v2#page=11) the imposed horizontal ground path lies along a straight line. The sign of travel along that line changes at the boundary between two intervals at frame 771. The paper associates the earlier ground stop with the first rotation step. Its third, longer rotation is marked at 861–920. The direction of motion relative to the air along the chosen line changes sign at 941. The upwind component changes sign at 961. Those are properties of one reconstruction.

The [later presentation](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=673s) makes a stronger case for a match to the radar reversal. The account is relevant evidence. The missing link is a track with times, heights, distances and errors for the same source. A top-down display of a reversal cannot by itself establish a climb. The reconstruction assumes an elevation history. A side view that looks like a vertical U-turn can conceal sideways motion.

## What counts as independent support?

- A second cloud tracker tests the measurement method. It still sees the same moving clouds. A cloud panorama and a score for local cloud motion share observations.
- The timing comparison takes the rotation measurement as an input. The same angle table appears in Rotation, Reconstruction and [the timing analysis](Claims/FrameTiming.md). It counts as one measurement.
- An alternative flight path that fits some observations is useful evidence about those observations. It must also be tested against other constraints before it can identify a source.
- The Chilean recording supplies another camera and a known aircraft. Transferring its glare size to Gimbal would require source power, aspect, camera response and atmospheric loss for both systems.

The [study index](studies.json) identifies the files behind the guide. [How to challenge an inference](Verification.md).
