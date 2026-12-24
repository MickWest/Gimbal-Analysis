**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/verification/FullReview.md.html)**

[Gimbal](../README.md) / Full review

# Does the whole study hold up?

**Draft · Internal review, 22 December 2026.** Three AI reviewers raised 25 findings. The coordinator responded to all 25. The reviewers reproduced several measurements and challenged conclusions that went beyond them. There is no record of the original reviewers checking the revisions or signing off on them.

- **Tested version:** [4a668e4](https://github.com/MickWest/Gimbal-Analysis/commit/4a668e419e855e07790601bff547695c495e30dd). This version had 17 demonstration videos, as stated in the replication assignment. The [current catalog](../Media/README.md) has 19. The reviewers did not check the demonstration videos.
- **Who:** Mick West, the author, arranged the review. The reviewers were three separate agents running Claude Opus 5.6 at its extra-high effort setting, started from one Claude Code session on his computer. A fourth agent, which ran that session, wrote the assignments, checked each finding and made the changes. No human other than the author took part.
- **Independence:** Each reviewer had a clean copy, wrote down its criteria before testing and could not see the other reports. They share one model and one author, who favors a distant aircraft with rotating glare. The assignments told them to test that side at least as hard. Treat this as an internal check. It does not replace outside human replication.

| Reviewer | Question | Exact assignment |
|---|---|---|
| Replication | Can a stranger reproduce this, and does the code compute what the text says? | [Assignment](assignments/replication.md) |
| Referee | Are the numbers right, and does each conclusion follow from them? | [Assignment](assignments/referee.md) |
| Reader | Would a careful reader, including one who thinks a nearby object is likely, get a true and clear picture? | [Assignment](assignments/reader.md) |

Each agent received its assignment as a file. The message that started it gave the folder location and said “Read report/assignment.md there and carry it out in full. Work only in that workspace and a temporary folder. Do not start other agents. Finish only when report/README.md is written.”

## What changed

The numbers follow each reviewer’s order. Some findings overlap. The [coordinator’s response](https://github.com/MickWest/Gimbal-Analysis/commit/e0cf75d21ceee64dd0fa62f5280358b958c1a9ee) records the original changes. The tables below link to the current evidence and include later clarifications. This page summarizes the findings. The individual reports and the criteria each reviewer wrote before testing are not included.

### Replication

| Finding | Response and evidence |
|---|---|
| **Replication 1.** The ranking of 45 pairs depends on a limit in the reversal model. | [Allowing a negative cubic coefficient](../Studies/Reconstruction/README.md#how-much-does-the-speed-rule-matter) leaves 40 of 45 comparisons favoring the turn on both measures. In 22 of 45 refits the solver did not report success. |
| **Replication 2.** The video checks failed on x86 processors. | The [decoder tests](#the-processor-problem) traced the discrepancy to rounding and checked the changes on x86 and ARM. |
| **Replication 3.** Several deliberately wrong headline values passed the checks. | [Headline tests](../tests/test_headlines.py) compare reported values with the tables. The [verification guide](../Verification.md#run-the-short-checks) explains what these checks can detect. |
| **Replication 4.** The survey rerun still said “Not run.” | The [run record](../Studies/Reconstruction/docs/Verify.md#audit-the-450-fits-and-18-refinements) now gives the platform and comparison for all 450 fits. |
| **Replication 5.** Saved scenes state incorrect limits for stop time. | [The program and results](../Studies/Reconstruction/docs/Verify.md#relax-the-speed-limit) use 15–34 seconds. The archived note still says 20–32 seconds. |
| **Replication 6.** The purpose of one checksum list was unclear. | The [Katana file guide](../Studies/Katana/verification/STATUS.md) explains that the list identifies 30 files cited by Open Source Analysis. It records no additional test. |

### Referee

| Finding | Response and evidence |
|---|---|
| **Referee 1.** Cloud scores alone cannot rank distance. | A [control at 8 nautical miles](../Studies/Reconstruction/README.md#the-scores-cannot-rank-distance) reproduces the 32 nautical mile turn’s 1.683 px error using the same viewing directions. |
| **Referee 2.** The overview omitted problems with the distant aircraft explanation. | The [overview](../README.md#competing-explanations) now points readers to the limits of that explanation. |
| **Referee 3.** The IB6830 comparison omitted path lengths and heights. | [IB6830](../IB6830.md) describes the airliner’s longer, lower viewing paths and the effect on infrared transmission. |
| **Referee 4.** The 2.6 px rise omitted the uncertainty in leveling. | A [level error of 1.5°](../Claims/RiseMeasurements.md) would cancel the rise. |
| **Referee 5.** The GoFast comparison covered only three evenings. | [Comparing January 1 to 30](../GoFast.md#what-was-the-weather) put January 7 first and January 24 second for wind agreement. The carrier reportedly sailed on January 8. |
| **Referee 6.** The third turn lacked a range across pixel selections. | The [summary](../README.md#four-questions-to-check) gives 64.4°–66.5° for nine ways of selecting pixels. |
| **Referee 7.** The timing summary missed the shallow speed minimum. | [Averages centered at 921, 931 and 941](../README.md#how-the-answers-fit-together) lie within one knot of the minimum. |

### Reader

| Finding | Response and evidence |
|---|---|
| **Reader 1.** The timing answer omitted the paper’s distinct claim. | [Outcomes](../Claims/Outcomes.md#reversal-and-rotation) separates the paper from the talk. In [15 of 32 settings](../Studies/Reconstruction/timing/docs/Sensitivity.md#what-the-other-cases-show) the air-relative component along the prescribed track changes sign at least once during labels 861–920. Only six of those runs have just one such change over the whole track. |
| **Reader 2.** The 45 pairs vary distance and type of motion together. | [Holding the type of motion fixed](../Claims/Crosschecks.md#same-motion-at-different-distances) compares turns at 32 and 8 nautical miles. The farther turn has lower errors on both measures in 14 of 15 pairs. |
| **Reader 3.** The author’s position was missing. | The [opening](../README.md) states Mick West’s prior view and confidence in the distant aircraft and glare explanations. |
| **Reader 4.** The nearby model’s climb conflicts with an assumed camera drop. | [Using the same ranges](../Claims/Outcomes.md#downward-pan), changing from a 0.05° rise to a 0.36° drop changes the predicted net gain of 263 feet to a loss of 40 feet. |
| **Reader 5.** The talk’s cloud rotation argument needed a direct answer. | [The cloud bands and the patch](../Claims/Outcomes.md#rotating-glare) turn by different amounts. One rotation applied equally to both cannot explain this. |
| **Reader 6.** The distant explanation received less scrutiny in the summary. | [Outcomes](../Claims/Outcomes.md#what-a-distant-aircraft-with-rotating-glare-still-has-to-explain) lists problems with the distant interpretation alongside those of the nearby model. |
| **Reader 7.** Two Graves accounts omitted important qualifications. | [X04](../Claims/GravesSources.md#x04) gives his uncertainty about rotation. [X05](../Claims/GravesSources.md#x05) gives his objection about pilot testimony. |
| **Reader 8.** The fixed-angle prediction lacked attribution. | [The rotation answer](../Claims/Outcomes.md#rotating-glare) identifies West as the source of the failed prediction. |
| **Reader 9.** The index gave no indication of coverage. | The [presentation index](../Claims/Claims.md) identifies 13 entries discussed in Outcomes. Inclusion in the index alone gives no verdict. |
| **Reader 10.** The introduction attributed the paper’s wording to the presentation. | The [introduction](../README.md#competing-explanations) describes the talk’s claim of a climb and reversal separately from the paper’s reconstruction. |
| **Reader 11.** New readers encountered media instructions before the answers. | The [three introductory questions](../README.md#testing-the-case-for-a-nearby-maneuver) now have short answers before the media note. |
| **Reader 12.** Two paraphrases changed the force of the narration. | [C10](../Claims/Claims.md#c10) includes the stated absence of doubt. [C29](../Claims/Claims.md#c29) no longer describes the panorama as independent confirmation. |

## The processor problem

The replication reviewer ran the video checks in an x86 Linux container, emulated on an Apple computer. The headline results agreed. The strict checks failed, and 47 of the 9,270 rotation angles changed, by up to 0.78°.

**Cause.** FFmpeg has separate fast code for each type of processor, and the versions round differently. In the small area measured for the rotation, 344 of 7.5 million pixels changed, by one or two brightness levels out of 255. The measurement uses fixed brightness cutoffs. A pixel that moves from 14 to 15 can enter or leave the patch, and a few such pixels tilt its long axis.

**Fix.** The Rotation programs now turn the fast code off. They give the published table exactly on both kinds of processor. Katana’s published tables depend on the ARM version, so its programs keep that version on ARM and turn the fast code off elsewhere. On x86 they then check the summaries [within stated limits](../Studies/Katana/docs/VERIFY.md#what-should-agree). No published number changed.

**Test.** The coordinator ran Katana and Rotation in a separate test copy on x86 and ARM Linux computers with FFmpeg 6.1.1. With the fast code on, the x86 computer gave the same 47 changed angles as the emulation. With the fix, every step passed on both, and all 9,270 angles matched. The first attempt failed on ARM Linux because OpenCV’s optical flow rounds differently there than on Apple silicon, by up to 0.0004 in one table. Those tables are now compared exactly only on Apple silicon. See [Verification](../Verification.md#run-the-short-checks) for instructions to check the current version.

## What held up

- **Reproduction.** On an ARM Mac, all 35 Katana result files, the nine rotation measurements, the Figure 7 model with its 48 settings, and the seven-table comparison matched the published files exactly. A fresh run of all 450 survey fits gave the same scores, solver flags and limit contacts.
- **Separate code.** The replication reviewer’s own cloud matcher gave drops of 0.357° and 0.032°, against the published 0.361° and 0.035°. Its own rotation code gave −65.22° with crossings at 868, 891 and 925.
- **Figure 7.** All three reviewers placed the center of the lowest average airspeed at 931.
- **Sources.** All 515 cue times matched the published captions. Six posts and three interviews by Graves matched the entries, apart from the omissions now corrected.

## What this review did not cover

Nobody checked the slides that appear only on screen in the talk, Windows, the demonstration videos, or the weather record against independent flight data. The AARO imagery page refused the reviewer’s script. About 130 decimals in the text matched no table by program and were not checked by hand. The camera orientation, the distance and the identity of the object remain open.

## Follow-up audit by Muse

Muse read the text and checked numbers against saved tables at [bc5506d](https://github.com/MickWest/Gimbal-Analysis/commit/bc5506d928ff4643293fe24a1f2e2f1eb5c77e67). Muse ran no code or tests. This later audit raised questions about which comparisons the summaries support and how much of the earlier review a reader can trace. Its findings are separate from the 25 above.

The follow-up [compares predicted and measured area changes over the same pictures](../Claims/Range.md#how-do-the-area-changes-compare), distinguishes the [different timing counts](../Studies/Reconstruction/timing/docs/Sensitivity.md#what-the-other-cases-show) and reports [how often the solver stopped without success](../Studies/Reconstruction/README.md#how-much-does-the-speed-rule-matter). This page now lists the earlier responses individually. The [new regression tests](../tests/test_public_results.py) check growth and headline values. They use the same observations and fitted paths, so they supply no independent measurement of distance.

[First review, Katana endpoints](STATUS.md) · [Repeat the checks](../Verification.md)
