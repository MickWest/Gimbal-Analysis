# Gimbal · What can one infrared video tell us?

The [U.S. Navy’s Gimbal video](https://www.dvidshub.net/video/956955/gimbal-uap) shows 34 seconds of infrared footage recorded in January 2015. The [All-domain Anomaly Resolution Office](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/) identifies the recording aircraft as a Navy F/A-18.

**Draft.** Mick West directed this investigation. He has [argued since 2017](https://arxiv.org/pdf/2306.08773v2#page=17) for one of the explanations tested here, a distant aircraft with rotating glare. He is very confident about the glare and moderately confident about the distant jet. Those are his personal judgments. The tests here establish neither. AI tools helped write the code and run [local checks](Verification.md) on the measurements, timing and model comparisons. No independent human replication is documented.

**Our standard.** We adopt Open Source Analysis (OSA) 0.1 draft for this investigation. Every response must open with the question or objection and give the answer, evidence and outcome together. [Read the responses](Responses.md) · [Ask a question](Verification.md#report-a-correction)

Run `python3 tools/verify.py --recompute` from this folder with Python 3.11 to check the [saved results](Verification.md#run-the-short-checks) offline. The [Navy recording](Studies/Katana/source/GIMBAL.wmv), measurements and code are included. [Remeasuring other recordings](Claims/Reproduce.md#from-the-recordings-and-authors-code) takes additional inputs.

Watch the bright shape near the center of the picture as the clouds move behind it. When the display switches from white-hot to black-hot, the shape becomes dark. In the last few seconds, it appears to rotate.

**Did the object rotate, did the camera produce the rotation, or did both contribute?**

| First picture | Last picture |
|---|---|
| ![A bright shape above the clouds, with 54 degrees left displayed at the top](images/frame-0.png) | ![A dark shape at a different angle, with 7 degrees right displayed at the top](images/frame-1030.png) |

*The angle at the top changes from 54° left to 7° right. It tells us where the camera was pointing relative to the aircraft. How far along that line was the source? [Recording and frame conventions](Evidence.md#one-recording)*

**[When was Gimbal recorded?](Date.md)** A Navy report points to a night flight. A spokesman gave January 21. The strongest wind match among three tested evenings falls on January 24. The file dates and the counters visible on screen measure different things.

**[Was GoFast recorded on the same flight?](GoFast.md)** Ryan Graves puts GoFast first. The displays allow a gap of about ten minutes. Can the wind profile AARO used for GoFast help date both recordings?

## Competing explanations

[Yannick Peings and Marik von Rennenkampff](https://arxiv.org/pdf/2306.08773v2#page=11) reconstruct a nearby flight path in which the object slows, climbs and reverses direction. They draw on aircrew accounts of a radar contact slowing and reversing. [Von Rennenkampff argues](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1222s) that the rotation coincides with a climb and a reversal of direction, that the camera pans down and that stabilization rules out rotating glare.

The competing explanation that West favors is that the camera tracked a distant aircraft and glare from its engines rotated in the camera’s optics. Several flight paths reproduce features of the cloud motion. This explanation has [problems of its own](Claims/Outcomes.md#what-a-distant-aircraft-with-rotating-glare-still-has-to-explain). The studies here have no time-stamped radar track that can be matched to the infrared source. **The source’s distance, identity and physical rotation remain unresolved.**

## Testing the case for a nearby maneuver

[The case for a nearby object](Claims/README.md) draws on crew accounts, image measurements and a proposed flight path. The [94 claims](Claims/Claims.md) follow Marik von Rennenkampff’s presentation. Each entry gives a way to check the argument. [What the tests establish](Claims/Findings.md) · [Interactive reader](Claims/Reader.html)

See [what the evidence settles about reversal, downward pan and rotating glare](Claims/Outcomes.md).

- [Did the rotation coincide with a reversal?](Claims/Outcomes.md#reversal-and-rotation) In the published example the ground track reverses about three seconds before the long turn. The motion through the air reverses about half a second after it. [One graph](Claims/FrameTiming.md) shows both.
- [Can a different path put two stops in two turns?](Studies/Reconstruction/timing/docs/TwoStops.md) Yes. Peings’s proposed sequence works for horizontal motion. A [simulated source](Studies/Reconstruction/timing/docs/TwoStops.md#can-the-match-occur-when-the-source-never-stops) that keeps moving also gives both apparent stops.
- [What rises relative to the clouds?](Claims/RiseMeasurements.md) The dark patch rises about 2.6 pixels in the main comparison. An error of 1.5° in the level would cancel that. The aircraft symbol moves farther.
- [Does the panorama show 0.4° of camera tilt?](Claims/Tilt.md) At 20 seconds the [same cloud matches](Claims/Tilt.md#where-is-the-frame-at-20-seconds) give 0.353° down with bank plus pitch and 0.041° with projected aircraft up. Early cloud streaks favor projected up if they trace horizontal.
- [Does glare survive the shape tests?](Claims/Glare.md) A fixed outline turning in place fails. Other optical models reproduce some of the changes and miss others.

The [media catalog](Media/README.md) has stills and file details only. The 17 demonstration videos and five survey archives are unavailable for download.

## Four questions to check

Start with the question that interests you. Each study has its own inputs, tests and limitations. The [evidence guide](Evidence.md) explains how they connect. The [comparison with IB6830](IB6830.md) uses a separate recording of an identified aircraft.

| Study | Question | Result so far |
|---|---|---|
| [Katana](Studies/Katana/README.md) | Does the cloud panorama require a downward pan? | The same cloud matches give a drop of 0.361° or 0.035° depending on how the images are leveled. |
| [Reconstruction](Studies/Reconstruction/README.md) | Does the long rotation coincide with a vertical U-turn? | A nearby model slows during the rotation. The timing depends on how speed is averaged. The clouds alone cannot rank near against far, because objects at any distance on the same lines of sight give the same cloud motion. A turn starting at 32 nautical miles fits better than the survey’s own nearby reversals in all 45 comparisons. Those reversals followed a restrictive speed rule, and relaxing one limit leaves 40. |
| [Rotation](Studies/Rotation/README.md) | Do the pixels rule out rotating glare? | The long axis turns about 65° in the third change (64.4° to 66.5° across nine ways of selecting pixels). The measured angle alone cannot distinguish a rotating source from an optical effect. |
| [IB6830 comparison](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) | Was the air unusually favorable to seeing the known airliner? | Not overall, in this model. Clear air passed 15–23% of the signal on the airliner’s paths of 38–90 nautical miles and 39–51% on Gimbal paths of 32 nautical miles. The airliner’s paths were longer and lower. On equal paths, the air near the Chilean camera was slightly clearer than the Gimbal air tested. |

## How the answers fit together

[Compare three panoramas made from the same frames](Studies/Katana/docs/CloudStreaks.md). Follow the center of each image as the choice of level changes.

**From clouds to flight paths.** The Katana is a curved panorama made by lining up the clouds. Each image has to be rotated before its position can be compared with the others. The choice of level changes the inferred drop by about a factor of ten. [The reconstruction study](Studies/Reconstruction/README.md#2-which-flight-paths-fit-the-clouds) goes on to ask which paths predict the observed motion. Its survey belongs with that question because it tests competing paths. The two studies share the same cloud scene. Counting both as independent evidence would exaggerate the case.

**From a turn on a graph to a turn on screen.** [The rotation study](Studies/Rotation/README.md) measures the angle of the patch. [The reconstruction study](Studies/Reconstruction/README.md#1-when-does-the-turn-happen) compares it with a calculated speed. Try one calculation yourself. The lowest average airspeed in [Figure 7](https://arxiv.org/pdf/2306.08773v2#page=14) is plotted at 891. The [program](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L318-L400) averages speeds spanning 881 through 981. Halfway between those endpoints is **931**. The minimum is shallow. Averages centered from 921 to 941 lie within 1 knot of it. If we [align the first picture with paper frame 1](Evidence.md#one-recording), the image is roughly halfway through the rotation at 891 and nearly finished at 931. The slowdown still overlaps the rotation. [Which event counts as a reversal?](Evidence.md#what-counts-as-a-turn) · [Figure 7 issue and any replies](https://github.com/ypeings/Gimbal-UAP/issues/1)

**From a visible heat source to a rotating image.** A known airliner in another recording, [IB6830](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md#short-answer), provides a comparison for how much infrared energy can reach a camera. Even perfect knowledge of atmospheric transmission would leave the optical behavior of the Gimbal camera to be established. A test of the camera would still leave the identity of the source open.

## What would change the answer?

- A synchronized radar track with uncertainties and evidence linking the contact to the infrared source could test range, height and timing together.
- A calibrated horizon or independent attitude record could distinguish the leveling rules and let us test a specific distant flight path.
- A known source recorded with the same optical setup, including pod and de-rotator angles, could test whether the optics predict the measured steps.

[Follow the evidence](Evidence.md) · [Run the checks or challenge a result](Verification.md) · [Read offline](Reading.md) · [Sources and reuse](Sources.md)
