[Gimbal](../README.md) / Full review

# Does the whole study hold up?

**Draft · 25 problems found, 25 answered.** Three AI agents each checked one side of this repository on 22 December 2026. The measurements reproduced. Several conclusions said more than the measurements support, and those pages have changed.

- **Tested version:** commit `4a668e419e855e07790601bff547695c495e30dd`.
- **Who:** Mick West, the author, arranged the review. The reviewers were three separate agents running Claude Opus 5.6 at its extra-high effort setting, started from one Claude Code session on his computer. A fourth agent, which ran that session, wrote the assignments, checked each finding and made the changes. No human other than the author took part.
- **Independence:** Each reviewer had a clean copy, wrote down its criteria before testing and could not see the other reports. They share one model and one author, who favors a distant aircraft with rotating glare. The assignments told them to test that side at least as hard. Treat this as an internal check. It does not replace outside human replication.

| Reviewer | Question | Exact assignment |
|---|---|---|
| Replication | Can a stranger reproduce this, and does the code compute what the text says? | [Assignment](assignments/replication.md) |
| Referee | Are the numbers right, and does each conclusion follow from them? | [Assignment](assignments/referee.md) |
| Reader | Would a careful reader, including one who thinks a nearby object is likely, get a true and clear picture? | [Assignment](assignments/reader.md) |

Each agent received its assignment as a file. The message that started it gave the folder location and said “Read report/assignment.md there and carry it out in full. Work only in that workspace and a temporary folder. Do not start other agents. Finish only when report/README.md is written.”

## What changed

The numbers count each reviewer’s findings from most to least serious.

| Finding | Response |
|---|---|
| **Referee 1, Reader 2.** The cloud scores cannot rank a near object against a far one. An object at any distance on the same lines of sight gets the same score. The 45 comparisons also changed distance and type of motion together. | Agreed. [A separate test](../Studies/Reconstruction/README.md#the-scores-cannot-rank-distance) gives an object starting at 8 NM the same 1.683 px error as the 32 NM turn. Every page that used the 45 comparisons as evidence of distance now says this. |
| **Replication 1.** The count of 45 depends on one limit in the survey. | Agreed. The 45 refits were repeated and gave the same scores. Relaxing the limit leaves [40 of 45](../Studies/Reconstruction/README.md#the-scores-cannot-rank-distance). |
| **Reader 1.** The timing answer tested the talk’s wording and left out the paper’s different claim. | Agreed. [Outcomes](../Claims/Outcomes.md#reversal-and-rotation) now gives the paper’s version. In 15 of 32 settings in the paper’s closing range the reversal through the air falls inside the image turn. |
| **Replication 2.** The checks from the video failed on Intel and AMD computers. | Agreed and [fixed](#the-processor-problem). |
| **Referee 2, Reader 6.** The difficulties of the distant explanation appeared only on detailed pages. | Agreed. [Outcomes](../Claims/Outcomes.md#what-a-distant-aircraft-with-rotating-glare-still-has-to-explain) lists them. |
| **Reader 3.** The author’s own position was not disclosed. | Agreed. It is now in the [opening](../README.md). |
| **Referee 3.** The IB6830 answer left out the length and height of the paths. | Agreed. [The page](../IB6830.md) says that the airliner’s longer, lower paths explain most of the difference. |
| **Referee 4.** The 2.6 px rise left out the error in leveling. | Agreed. A leveling error of 1.5° would cancel it. |
| **Referee 5.** Only three evenings were compared with the GoFast winds. | Agreed. [All 30 evenings](../GoFast.md) from January 1 to 30 are now compared. January 7 fits best and January 24 second. The carrier reportedly sailed on January 8. |
| **Replication 3.** Wrong headline numbers passed every automatic check. | Agreed. [New tests](../tests/test_headlines.py) compare the headlines with their tables. |
| **Referee 6 and 7, Reader 4, 5 and 7 to 12, Replication 4 to 6.** Missing ranges, attributions, context and explanations. | Agreed. Corrected on the pages concerned, in some cases with narrower wording than the reviewer proposed. |

## The processor problem

The replication reviewer ran the video checks in an x86 Linux container, emulated on an Apple computer. The headline results agreed. The strict checks failed, and 47 of the 9,270 rotation angles changed, by up to 0.78°.

**Cause.** FFmpeg has separate fast code for each type of processor, and the versions round differently. In the small area measured for the rotation, 344 of 7.5 million pixels changed, by one or two brightness levels out of 255. The measurement uses fixed brightness cutoffs. A pixel that moves from 14 to 15 can enter or leave the patch, and a few such pixels tilt its long axis.

**Fix.** The Rotation programs now turn the fast code off. They give the published table exactly on both kinds of processor. Katana’s published tables depend on the ARM version, so its programs keep that version on ARM and turn the fast code off elsewhere. On x86 they then check the summaries [within stated limits](../Studies/Katana/docs/VERIFY.md#what-should-agree). No published number changed.

**Test.** The coordinating agent put Katana, Rotation and the workflow in a private GitHub repository and ran them on x86 and ARM Linux computers, with FFmpeg 6.1.1. With the fast code on, the x86 computer gave the same 47 changed angles as the emulation. With the fix, every step passed on both, and all 9,270 angles matched. The first attempt failed on ARM Linux because OpenCV’s optical flow rounds differently there than on Apple silicon, by up to 0.0004 in one table. Those tables are now compared exactly only on Apple silicon. This repository’s own workflow has not run on GitHub.

## What held up

- **Reproduction.** On an ARM Mac, all 35 Katana result files, the nine rotation measurements, the Figure 7 model with its 48 settings, and the seven-table comparison matched the published files exactly. A fresh run of all 450 survey fits gave the same scores, solver flags and limit contacts.
- **Separate code.** The replication reviewer’s own cloud matcher gave drops of 0.357° and 0.032°, against the published 0.361° and 0.035°. Its own rotation code gave −65.22° with crossings at 868, 891 and 925.
- **Figure 7.** All three reviewers placed the center of the lowest average airspeed at 931.
- **Sources.** All 515 cue times matched the published captions. Six posts and three interviews by Graves matched the entries, apart from the omissions now corrected.

## What this review did not cover

Nobody checked the slides that appear only on screen in the talk, Windows, the demonstration videos, or the weather record against independent flight data. The AARO imagery page refused the reviewer’s script. About 130 decimals in the text matched no table by program and were not checked by hand. The camera orientation, the distance and the identity of the object remain open.

[First review, Katana endpoints](STATUS.md) · [Repeat the checks](../Verification.md)
