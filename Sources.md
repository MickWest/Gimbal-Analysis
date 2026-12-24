**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Sources.md.html)**

[Gimbal](README.md) / Sources

# Where the evidence comes from

The [Navy listing](https://www.dvidshub.net/video/956955/gimbal-uap) identifies the recording. The [source record](Studies/Katana/PROVENANCE.md#s1--the-recording) identifies the WMV used for measurement. The [date investigation](Date.md) explains why a release or upload date cannot establish when the crew recorded it.

![Opening Navy image with the bright infrared patch between the gates and the viewing direction marked 54° left.](images/frame-0.png)

*First picture of the [WMV used for measurement](Studies/Katana/source/GIMBAL.wmv), courtesy of Naval Air Systems Command. The display shows a viewing direction and a counter, with no calendar date.*

The [claim index](Claims/Claims.md) paraphrases [Marik von Rennenkampff’s presentation](https://www.youtube.com/watch?v=hk_cuDp3pY4). The [timestamp index](Claims/Passages.md) and [cue index](Claims/source/coverage.csv) help locate each argument. Verify wording, speaker and context against the recording.

[Peings and von Rennenkampff’s paper](https://arxiv.org/abs/2306.08773v2) and its [source revision](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f) support a separate [reconstruction test](Studies/Reconstruction/README.md). The [survey](Studies/Reconstruction/survey/SOURCES.md) records its own inputs. The [IB6830 project](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) examines a separate recording of an identified airliner.

[Yannick Peings (@The_Cholla)](https://www.metabunk.org/posts/267727/) discussed [changing the settings](https://x.com/The_Cholla/status/2135476107541438935), [the timing of minima](https://x.com/The_Cholla/status/2135486261804638695) and [two zero speeds](https://x.com/The_Cholla/status/2135507451994640516) on 22 December 2026. The [response](Studies/Reconstruction/timing/docs/TwoStops.md) quotes the third post for analysis. We derived the [aircraft and bearing table](Studies/Reconstruction/timing/results/paired/inputs.csv) from [Peings and von Rennenkampff’s data](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov). The [derivation and plots](Studies/Reconstruction/timing/docs/TwoStopsMethods.md) are by Gimbal Analysis.

## Images used for measurements

These excerpts let readers check the positions, display readings and timing discussed in the analysis. We use them for criticism and analysis under fair use. The source recordings and edits retain their original credits. The project does not grant a license to reuse third-party material.

### Red-line edit

The [U.S. Navy recording](https://www.dvidshub.net/video/956955/gimbal-uap) is the underlying footage. [Marik von Rennenkampff posted the edit on X](https://x.com/MvonRen/status/2135258537400189165) on 22 December 2026 UTC. The clip itself credits [@ZaineMichael1](https://x.com/ZaineMichael1). The [file fingerprint](Claims/source/red-line.sha256) identifies the 1152 × 720 copy measured here. Edit frames start at zero. The labels printed inside the moving tile follow a different count.

| Where the excerpt appears | Frames from the edit | Work by Gimbal Analysis |
|---|---|---|
| [Five crops](Claims/RedLine.md#five-moments-in-the-edit) and [interactive comparison](Claims/RedLine.html) | 65, 162, 185, 220, 237 | Cropped the moving tile and measured the arm and patch positions. |
| [Frame 900 comparison](Claims/BlackLine.md#is-900-the-onset) | 162, 175, 185, 194, 220 | Aligned five crops with the measurements and model. A separate [still](Claims/Reproduce.md#from-the-recordings-and-authors-code) checks the stripe position. |
| [Panorama](Claims/PanoramaRise.md) | 125, with 831 visible in the center tile | Added the dashed cyan reference, labels and plots. The red guide is in the edit. |

### Hornet comparison

The [calibration study](Claims/F18D.md) uses the 14.014-second file `random ATFLIR footage - F-A-18D_export.mp4`. Its name matches [*random ATFLIR footage - F/A-18D* uploaded by mimim](https://www.youtube.com/watch?v=2_UxcSpAt1w). The uploader says the original source is unknown. We have not matched the export frame by frame to the longer upload. The camera operator, recording date and aircraft variant remain unverified.

The [comparison](Claims/data/F18D.pdf), [bar measurements](Claims/data/F18DFrames.pdf) and [altitude readings](Claims/data/F18DReadings.pdf) use red-channel crops from that [exact export](Claims/source/f18d-input.sha256). Gimbal Analysis selected the frames, marked the display features, transcribed the digits and plotted the results. Frame 1 is the first picture of the export.

## Scope and reuse

The [Katana license](Studies/Katana/LICENSE) applies to that study’s original contributions. See the [survey’s source statement](Studies/Reconstruction/survey/SOURCES.md) for its scope. No project-wide license has been chosen. For third-party recordings, weather data, figures and program outputs, consult the original source and its terms before reuse. The [Navy listing](https://www.dvidshub.net/video/956955/gimbal-uap) gives the usage information for the recording.

The [file inventory](Files.sha256) covers the files in this repository. [Shared.json](Shared.json) lists copies of identical inputs and results.
