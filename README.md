**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/)**

# Gimbal · What can one infrared video tell us?

**[Challenges and answers](#challenges-and-answers) · [Site map](#site-map) · [Watch the videos](Media/README.md) · [Raise a challenge](Verification.md#report-a-correction)**

The [U.S. Navy’s Gimbal video](https://www.dvidshub.net/video/956955/gimbal-uap) shows 34 seconds of infrared footage recorded in January 2015. The [All-domain Anomaly Resolution Office](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/) identifies the recording aircraft as a Navy F/A-18.

Watch the bright shape near the center of the picture as the clouds move behind it. When the display switches from white-hot to black-hot, the shape becomes dark. In the last few seconds, it appears to rotate.

**Did the object rotate, did the camera produce the rotation, or did both contribute?**

| First picture | Last picture |
|---|---|
| ![A bright shape above the clouds, with 54 degrees left displayed at the top](images/frame-0.png) | ![A dark shape at a different angle, with 7 degrees right displayed at the top](images/frame-1030.png) |

*The angle at the top changes from 54° left to 7° right. It tells us where the camera was pointing relative to the aircraft. How far along that line was the source? [Recording and frame conventions](Evidence.md#one-recording)*

**Draft.** Mick West directed this investigation. He has [argued since 2017](https://arxiv.org/pdf/2306.08773v2#page=17) for one of the explanations tested here, a distant aircraft with rotating glare. He is very confident about the glare and moderately confident about the distant jet. Those are his personal judgments. The tests here establish neither. AI tools helped write the code and run [local checks](Verification.md) on the measurements, timing and model comparisons. No independent human replication is documented.

**Our standard.** We adopt [Open Source Analysis (OSA) 0.1 draft](https://github.com/MickWest/Open-Source-Analysis/blob/82eef1deaf8ef6a5d503844e28bd5c5b26ddc9db/docs/Standard.md) for this investigation. Every response must open with the question or objection and give the answer, evidence and outcome together. [How we respond](Responses.md)

Run `python3 tools/verify.py --recompute` from this folder with Python 3.11 to check the [saved results](Verification.md#run-the-short-checks) offline. The [Navy recording](Studies/Katana/source/GIMBAL.wmv), measurements and code are included. [Remeasuring other recordings](Claims/Reproduce.md#from-the-recordings-and-authors-code) takes additional inputs.

**[When was Gimbal recorded?](Date.md)** A Navy report points to a night flight. A spokesman gave January 21. The strongest wind match among three tested evenings falls on January 24. The file dates and the counters visible on screen measure different things.

**[Was GoFast recorded on the same flight?](GoFast.md)** Ryan Graves puts GoFast first. The displays allow a gap of about ten minutes. Can the wind profile AARO used for GoFast help date both recordings?

## A new 3D reconstruction

**[Watch the camera pull back from the cloud bank](Gimbal3D.md)** and follow the observing jet, a possible target and the clouds in the same scene. The two panoramas finish within a pixel horizontally, despite a 34-pixel difference partway through. The [display and motion checks](GimbalInputs.md) separate what we measured from what we supplied to the simulation. The movie illustrates a possible flight. The actual range remains open.

## Competing explanations

[Yannick Peings and Marik von Rennenkampff](https://arxiv.org/pdf/2306.08773v2#page=11) reconstruct a nearby flight path in which the object slows, climbs and reverses direction. They draw on aircrew accounts of a radar contact slowing and reversing. [Von Rennenkampff argues](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1222s) that the rotation coincides with a climb and a reversal of direction, that the camera pans down and that stabilization rules out rotating glare.

The competing explanation that West favors is that the camera tracked a distant aircraft and glare from its engines rotated in the camera’s optics. Several flight paths reproduce features of the cloud motion. This explanation has [problems of its own](Claims/Outcomes.md#what-a-distant-aircraft-with-rotating-glare-still-has-to-explain). The studies here have no time-stamped radar track that can be matched to the infrared source. **The source’s distance, identity and physical rotation remain unresolved.**

## Testing the case for a nearby maneuver

[The case for a nearby object](Claims/README.md) draws on crew accounts, image measurements and a proposed flight path. The [94 presentation entries](Claims/Claims.md) cover 65 claims from Marik von Rennenkampff’s talk, 19 slide or quotation details, 9 items of cited evidence and 1 qualification. Each entry suggests a check. [What the tests establish](Claims/Findings.md) · [Interactive reader](Claims/Reader.html)

See [what the evidence settles about reversal, downward pan and rotating glare](Claims/Outcomes.md).

- [Did the rotation coincide with a reversal?](Claims/Outcomes.md#reversal-and-rotation) In the published example the ground track reverses about three seconds before the long turn. The air-relative component along the track reverses about half a second after the turn ends. [One graph](Claims/FrameTiming.md) shows both.
- [Can a different path put two stops in two turns?](Studies/Reconstruction/timing/docs/TwoStops.md) Yes. Peings’s proposed sequence works for horizontal motion. A [simulated source](Studies/Reconstruction/timing/docs/TwoStops.md#can-the-match-occur-when-the-source-never-stops) that keeps moving also gives both apparent stops.
- [What rises relative to the clouds?](Claims/RiseMeasurements.md) The dark patch rises about 2.6 pixels in the main comparison. An error of 1.5° in the level would cancel that. The aircraft symbol moves farther.
- [Does the panorama show 0.4° of camera tilt?](Claims/Tilt.md) At 20 seconds the [same cloud matches](Claims/Tilt.md#where-is-the-frame-at-20-seconds) give 0.353° down with bank plus pitch and 0.041° with projected aircraft up. If the cloud streaks are horizontal, projected up fits their direction better in [89 of the first 100 samples and 35 of the remaining 107](Studies/Katana/docs/CloudStreaks.md).
- [Does the modeled area grow like the patch?](Claims/Range.md#how-do-the-area-changes-compare) The patch grows 8.85% in white-hot. Four turns with similar cloud errors predict −1.07% to +2.03% for a fixed disk. In black-hot the measured 4.02% falls within the predicted range of 1.15% to 5.26%. Glare can change the apparent area.
- [Does glare survive the shape tests?](Claims/Glare.md) A fixed outline turning in place fails. Other optical models reproduce some of the changes and miss others.

Watch all 22 demonstration videos in the [media catalog](Media/README.md). The five survey archives are still pending.

## Four questions to check

Start with the question that interests you. Each study has its own inputs, tests and limitations. The [evidence guide](Evidence.md) explains how they connect. The [comparison with IB6830](IB6830.md) uses a separate recording of an identified aircraft.

| Study | Question | Result so far |
|---|---|---|
| [Katana](Studies/Katana/README.md) | Does the cloud panorama require a downward pan? | The same cloud matches give a drop of 0.361° or 0.035° depending on how the images are leveled. |
| [Reconstruction](Studies/Reconstruction/README.md) | Does the long rotation coincide with a vertical U-turn? | A nearby model slows during the rotation. The clouds alone cannot determine range. A 32 NM turn fits local cloud motion and the panorama better than nearby reversals in all 45 comparisons under the survey’s speed rule. Allowing a negative cubic term leaves 40 of 45, with 22 refits reporting no convergence. |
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

## Site map

[Challenges and answers](#challenges-and-answers) · [Videos and survey archives](Media/README.md) · [How to read the site offline](Reading.md)

### Recording and witnesses

- **The recording** · [Evidence and frame numbers](Evidence.md) · [Date, time and winds](Date.md) · [GoFast and the possible shared flight](GoFast.md) · [Sources and credits](Sources.md)
- **Ryan Graves’s account** · [What the range estimates refer to](Claims/Graves.md) · [Other possible encounter times](Claims/Range.md) · [When the climb entered the account](Studies/Reconstruction/docs/Graves.md) · [Statements and sources](Claims/GravesSources.md)
- **The case for a nearby maneuver** · [Overview](Claims/README.md) · [94 presentation entries](Claims/Claims.md) · [Passages by timestamp](Claims/Passages.md) · [Interactive reader](Claims/Reader.html) · [Findings](Claims/Findings.md) · [Which explanations survive?](Claims/Outcomes.md)

### Camera tilt and the cloud panorama

- **Gimbal Lab** · [New 3D reconstruction and flyouts](Gimbal3D.md) · [Inputs, uncertainties and sensitivity](GimbalInputs.md)

- **Katana** · [How the panorama works](Studies/Katana/README.md) · [How much the image drops](Studies/Katana/docs/CloudStreaks.md) · [Why the rotations differ](Studies/Katana/docs/Rotation.md) · [What the drop means](Studies/Katana/docs/Interpretation.md) · [What changes the result](Studies/Katana/docs/Sensitivity.md)
- **Leveling the view** · [Elevation versus image rotation](Claims/Leveling.md) · [The 0.4° calculation and two animations](Claims/Tilt.md) · [Where the image center goes](Claims/Pivot.md)
- **Measurements** · [From frames to a panorama](Studies/Katana/docs/METHOD.md) · [Matching cloud patches](Studies/Katana/work/registration/NOTES.md) · [Measuring cloud motion](Studies/Katana/work/cloud-motion/NOTES.md) · [Pitch and azimuth](Studies/Katana/work/cloud-motion/Pitch.md) · [Streaks and blur](Studies/Katana/work/cloud-motion/Texture.md) · [Orientation equations](Studies/Katana/work/rotation/NOTES.md)

### The horizon bars and the apparent climb

- **The red line** · [What rises in the edited clip](Claims/PanoramaRise.md) · [Horizon arms versus dark patch](Claims/RedLine.md) · [Five moments side by side](Claims/RedLine.html) · [Measuring the patch](Claims/RiseMeasurements.md) · [Holding camera elevation fixed](Claims/BankRise.md)
- **The filming aircraft** · [Zaine’s charts](Claims/HorizonBars.md) · [How observer motion affects the rise](Claims/BarEffect.md) · [Calibration with altitude digits](Claims/BarCalibration.md) · [Interactive comparison](Claims/BarCalibration.html) · [Other Hornet recordings](Claims/F18D.md)
- **A level jet** · [During the rotation](Claims/JetTest.md) · [Same flight before and after](Claims/Rise.md) · [Fits across three intervals](Claims/ThreeIntervals.md) · [Across the whole clip](Claims/Straight.md) · [Cross-checks on height and distance](Claims/Crosschecks.md)

### Flight paths and timing

- **The proposed U-turn** · [Reconstruction overview](Studies/Reconstruction/README.md) · [Figure 6 tracks](Studies/Reconstruction/docs/Figure6.md) · [The circled black line](Claims/BlackLine.md) · [How the observer’s turn can create a hook](Claims/Coryat.md) · [The rise in Figure 9](Studies/Reconstruction/cloud-test/Gimbal-Figure9.md)
- **Figure 7** · [How speeds are dated](Studies/Reconstruction/timing/docs/Model.md) · [The 40-frame offset](Studies/Reconstruction/docs/Figure7-issue.md) · [Sensitivity to averaging](Studies/Reconstruction/timing/docs/Sensitivity.md) · [Timing on one graph](Claims/FrameTiming.md) · [Rise, turn and image angle](Claims/ThreeWay.md)
- **Two apparent stops** · [Nearby path](Studies/Reconstruction/timing/docs/TwoStops.md) · [Calculation and controls](Studies/Reconstruction/timing/docs/TwoStopsMethods.md) · [Distant level jet and fitted camera roll](Claims/CloudStops.md)
- **Path survey** · [Which paths fit?](Studies/Reconstruction/survey/README.md) · [Observed and inferred quantities](Studies/Reconstruction/survey/OBSERVATIONS.md) · [Inputs](Studies/Reconstruction/survey/Inputs.md) · [Sources](Studies/Reconstruction/survey/SOURCES.md) · [How the fit works](Studies/Reconstruction/survey/METHODS.md) · [Results](Studies/Reconstruction/survey/report.md) · [Offline report](Studies/Reconstruction/survey/report.html) · [Statistical checks](Studies/Reconstruction/survey/results/statistics/AuditMethods.md)

### Rotation and infrared visibility

- **Image rotation** · [What turns](Studies/Rotation/README.md) · [Measuring the angle](Studies/Rotation/docs/Method.md) · [Changing the pixel selection](Studies/Rotation/checks/README.md) · [Checks and limits](Studies/Rotation/docs/Checks.md)
- **Optics** · [Could the shape be glare?](Claims/Glare.md) · [Tests of a changing image](Claims/Shape.md) · [IB6830 and infrared transmission](IB6830.md)

### Reproduction and review

- **Repeat the analysis** · [Start with the short checks](Verification.md) · [Claim tests](Claims/Methods.md) · [From the recordings](Claims/Reproduce.md) · [Reconstruction](Studies/Reconstruction/docs/Verify.md) · [Path survey](Studies/Reconstruction/survey/REPRODUCE.md) · [Numerical code](Studies/Reconstruction/survey/code/README.md)
- **Check the Katana** · [Inputs](Studies/Katana/PROVENANCE.md) · [Rerun instructions](Studies/Katana/docs/VERIFY.md) · [Checks by question](Studies/Katana/docs/Checks.md) · [Geometry calculation](Studies/Katana/verification/geometry/README.md) · [Results reproduced so far](Studies/Katana/verification/STATUS.md) · [Suggest a test](Studies/Katana/CONTRIBUTING.md)
- **Reviews** · [Katana](verification/STATUS.md) · [Two stops and cloud fit](verification/TwoStops.md) · [Whole study](verification/FullReview.md) · [Reader assignment](verification/assignments/reader.md) · [Scientific review assignment](verification/assignments/referee.md) · [Replication assignment](verification/assignments/replication.md)

## Challenges and answers

Find the person who raised a point. **Select a question for our answer** or a name for the source. The questions below summarize the exchanges. Where someone made a claim, we’ve phrased the test as a question. These are draft responses. Inclusion here does not imply the contributor has seen or accepted an answer.

| Raised by | Question and answer | What we found |
|---|---|---|
| [Yannick Peings](https://www.metabunk.org/posts/359627/) | [Does the cloud arc show that the camera tilted down?](Claims/CloudArc.md) | We improved the direction of travel at fixed depression. The first two groups still arch too much. |
| [Marik von Rennenkampff](https://x.com/MvonRen/status/2135522588554383781) | [Does the 0.4° panorama drop confirm the nearby path?](Claims/Tilt.md) | The calculation assumes a fixed height difference. Changing the leveling rule changes the apparent drop by a factor of ten. |
| [Marik von Rennenkampff](https://x.com/MvonRen/status/2135258537400189165) | [Does the rise above the red line show the object climbing?](Claims/RedLine.md) | The arms rise even when we hold the patch still. [Compare the montage with the original frames.](Claims/PanoramaRise.md) |
| [Marik von Rennenkampff](https://x.com/MvonRen/status/1757793359052329071) | [Was IB6830 visible only because the air was unusually dry?](IB6830.md#clear-air) | The longer, lower airliner paths transmitted less infrared than the tested 32 NM Gimbal paths. The camera’s detection threshold remains unknown. |
| [Zaine M.](https://www.metabunk.org/posts/358736/) | [How can we tell a change in pod elevation from an error in image rotation?](Claims/Leveling.md) | Early cloud streaks favor projected aircraft up if they trace horizontal. The panorama alone cannot settle it. |
| [Zaine M.](https://www.metabunk.org/posts/358429/) | [Why should elevation matter, and does the same correction work for GoFast?](Studies/Katana/docs/CloudStreaks.md#which-formula-is-which) | The two formulas treat elevation differently. Applying the same display rule to both recordings remains an open test. |
| [Zaine M.](https://www.metabunk.org/posts/358797/) | [Where did Graves say he learned about the climb from a reconstruction?](Studies/Reconstruction/docs/Graves.md#10-mar-2023--he-did-not-see-a-climb-at-the-time) | In a March 2023 interview he described learning of it later. The specific model is uncertain. |
| [Yannick Peings](https://x.com/The_Cholla/status/2135507451994640516) | [How remarkable is a ground stop at the first bump and an air stop during the long turn?](Studies/Reconstruction/timing/docs/TwoStops.md) | A nearby path can give both horizontal stops while climbing. The timing does not identify a real reversal. |
| [Yannick Peings](https://www.metabunk.org/posts/358630/) | [Would a real 0.35° downward pan remove the need for a climb?](Claims/Crosschecks.md#how-much-does-the-upturn-add) | It could remove the net gain at the assumed ranges. A late rise remains in both examples. |
| [Ryan Graves](Claims/GravesSources.md#g25) | [How could a distant jet fit the reported approach to within 6–8 nautical miles?](Claims/Range.md#three-possible-histories) | The [crew account](Claims/Graves.md) weighs against a distant source. We lack a synchronized radar track linking the range to the image. |

**Our follow-up to Peings** · [Can a straight, level jet give both apparent stops and match the observed cloud motion?](Claims/CloudStops.md) We chose the example and nearby range after examining the timing. The apparent stops persist with fixed leveling. The close cloud fit used six roll corrections fitted to the motion being tested.

[Raise a challenge](Verification.md#report-a-correction) · [How we respond](Responses.md) · [All 94 presentation entries](Claims/Claims.md) · [Back to the site map](#site-map)
