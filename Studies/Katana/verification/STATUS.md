**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/verification/STATUS.md.html)**

[Gimbal Katana](../README.md) / Verification status

# What has been checked?

**Draft · Endpoint comparison.** Two AI reviewers reproduced both drops and tested how the interpretation depends on leveling and cloud motion. [Results, code and exact task prompts](../../../verification/STATUS.md)

![Cloud streaks and tracked motion in frame 50 after two different corrections for rotation.](../figures/leveled-clouds.png)

*Frame 50 from the [cloud motion check](../docs/CloudStreaks.md). The turquoise arrows follow tracked patches. Their agreement with the streaks can be checked separately from the endpoint arithmetic.*

On macOS and Linux, both on ARM processors, the [same cloud matches](../results/matches.csv) gave an apparent drop of **0.361°** with bank plus pitch and **0.035°** with projected up. A second tracker gave a similar difference. The [26° disagreement](../docs/Rotation.md) concerns how far the pictures turn during alignment. Its physical cause remains open. This study still needs an independent calibration, a flight-path test in these coordinates and outside human replication. [How to repeat](../docs/VERIFY.md) · [Report a check](../CONTRIBUTING.md).

**Cloud motion.** The [additional files](cloud-motion.sha256) cover the [three-way comparison](../docs/CloudStreaks.md), individual tracks, sensitivity checks and figures. The [Mac rerun](cloud-motion-macos.txt) passed. The two-system result above applies only to the earlier study. [Commands](../docs/VERIFY.md#cloud-streaks-and-motion).

**Check the saved files.** These commands compare the bytes in this edition with the [core list](calculation.sha256), [rotation list](rotation.sha256) and [cloud motion list](cloud-motion.sha256). A [fourth list](osa.sha256) covers the 30 files cited by the Open Source Analysis guide. It identifies files and records no extra test. For the cloud motion list, [restore the videos](../../../Verification.md#restore-the-media-for-full-checks) first. Run from `Studies/Katana` with Python 3.11.

```sh
python3 verification/snapshot.py check verification/calculation.sha256
python3 verification/snapshot.py check verification/rotation.sha256
python3 verification/snapshot.py check verification/cloud-motion.sha256
```

| Step | State | Evidence | What remains |
|---|---|---|---|
| Decode and extract from the WMV and 62 annotations | PASS | [Mac](rotation-macos.txt) and [Linux](rotation-linux.txt) generated the same grayscale hash and displayed fit values | Both reused the same display examples and method |
| K1, K2 · rerun and table check | PASS | Ten fits checked against published tolerances, [instructions](../docs/VERIFY.md#what-should-agree) | Independently read display labels |
| K1, K2 · separate implementation of geometry | PASS | [G1 report, code and command](geometry/README.md) using only the two CSVs | Same point pairs, placements and scale |
| Five forward point matches | PASS | [Independent SciPy calculation](../scripts/spotcheck.py) · [log](spotcheck.txt) | Selection and rejection rules were not independently tested |
| Last display reading | CORRECTED | [6° to 7° right, before and after](../docs/Checks.md#the-last-azimuth-reading) | This is a reading of the display |
| Sensitivity calculations | PASS | [Six tables and geometry examples](../docs/VERIFY.md#sensitivity-tests) repeated on both systems | Unstable timing remains [documented](../docs/Sensitivity.md) |
| K1, K2 · rotation study | PASS | [Mac](rotation-macos.txt) and [Linux](rotation-linux.txt) reproduced the [projection, streaks, local turns and control](../docs/VERIFY.md#rotation-study) | A planted shear can bias a rigid fit. The actual contribution is unknown. |
| K2 · remeasure motion with optical flow | PASS | [Three tracking windows](../results/track_check.json) give about 0.363° versus 0.036° | Different points and tracker. Same recording, display readings, orientation rules and final solver. |
| Individual streaks, local tracks and fitted turns | PASS on Mac | [55,547 retained tracks](../results/local_motion.json) and [a second fit using singular value decomposition](../results/spatial_check.json) | Rotation did not improve left-to-right prediction. The apparent turn can include shear. |
| K2 · which way is level? | OPEN | [Individual images](../docs/Rotation.md#is-there-a-check-that-does-not-use-the-motion) favor projected up if the streaks are level | Need an independent horizon or calibrated image orientation |
| Actual camera elevation and K3 · distant jet | OPEN | [Conditional sign and closure calculations](../docs/Interpretation.md#which-sign-applies-here) | Need independent attitude, cloud geometry and constrained trajectory predictions |
| x86 and ARM Linux computers on GitHub | PASS in a private test copy | [Full review](../../../verification/FullReview.md#the-processor-problem) · [Workflow](../../../.github/workflows/verify.yml) | x86 results are checked within [wider limits](../docs/VERIFY.md#what-should-agree). This repository’s own workflow has not run. |
| Windows run, external human replication | NOT RUN | [Submit an outside report](../../../.github/ISSUE_TEMPLATE/replication.md) | No results claimed |

## Recorded runs

- The [macOS](macos.txt) and [Linux](linux.txt) reruns used Python 3.11, the same [package versions](../requirements.txt), recording and reference values. The Linux run used a read-only project mount, an empty writable output directory and no network. The same holds for the [macOS](rotation-macos.txt) and [Linux](rotation-linux.txt) rotation checks. In the logs the six-table comparison is labeled “sensitivity” to match its current name. The recorded numbers are unchanged.
- The [cloud motion extension](cloud-motion-macos.txt) rebuilt the baseline measurements on macOS with Python 3.11.13 and FFmpeg 7.1.1. The three-panorama movie decoded to 243 frames at 1920 × 1080. The Linux result for the earlier calculation does not cover the extension.
- In disposable copies the [rotation checker](../scripts/rotation_study.py) rejected each of three changes tested separately. The first removed the last row of `orientation.csv`. The second added 0.007° to the projected drop for the 41-pixel tracker in `track_check.json`. The third added 1° to the zero-degree stripe result in `orientation.json`. These checks cover specific failure cases.
