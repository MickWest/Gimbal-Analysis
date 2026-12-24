**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/verification/TwoStops.md.html)**

[Gimbal](../README.md) / [Two stops](../Studies/Reconstruction/timing/docs/TwoStops.md) / [Reproduction instructions](../Studies/Reconstruction/timing/docs/TwoStopsMethods.md)

# Review of the proposed two stops

**Draft · 22 December 2026.** Both horizontal reversals can fall in the proposed image turns. The timing does not establish a radar match. The calculations reproduced. A numerical convention changed after review. The author's personal rerun and an outside check remain open.

![A simulated source keeps moving while a nearby reconstruction gives two zero crossings. Straightening the observer’s route removes them.](../Studies/Reconstruction/figures/pair-control.png)

*This is a control with a known simulated flight. Compare its speed in the upper panel with the apparent reversals in the lower panel.*

The question comes from Peings’s [example](https://x.com/The_Cholla/status/2135476107541438935), [qualification about minima](https://x.com/The_Cholla/status/2135486261804638695) and [two-zero proposal](https://x.com/The_Cholla/status/2135507451994640516). The [response](../Studies/Reconstruction/timing/docs/TwoStops.md) preserves the last post and addresses all three. The [Figure 7 issue](https://github.com/ypeings/Gimbal-UAP/issues/1) concerns the labeling of means in the original example. It is separate from this test.

## Scope and responsibility

Mick West requested the investigation. One coordinating OpenAI Codex agent wrote and ran the calculation and arranged the checks. Two other agents assisted with source context and preliminary exploration. Two fresh Codex agents separately tried to reproduce the results and challenge the interpretation. All used GPT-6. One human organizer, five AI agents, no external reviewer. The two reviewers saw the expected results, stated criteria before testing and worked without each other’s reports. AI judgments supply no measurement.

The working copy started from commit `e0cf75d21ceee64dd0fa62f5280358b958c1a9ee`. The new calculation was outside that commit. SHA-256 of the [program](../Studies/Reconstruction/timing/scripts/paired.py) at first review was `21b183b857bfa80c153f913af8e934852fc7138993d3937848f43b9c5913366a`. The [inventory](../Files.sha256) identifies the current code, inputs, tables and figures. The [short tests](../tests/test_paired.py) recount the main results without importing that program.

## Reproduction

The reviewer verified the original data hash. A second implementation used complex coordinates in the wind frame, its own monotone interpolation and direct linear solves for the simulated rays. The criteria were exact counts and labels and agreement within 0.00001 in the reported units for numerical values. The original program’s geometry, the assumed elevation, the wind model and the video measurements are shared inputs.

- All 5,781 classifications agreed. The reviewer got 19 matches among 454 settings, five with a single reversal in each frame of reference. The 6 NM example gave 720.831458 and 874.464760. The largest discrepancy across the original grid, nine time series and controls was below 0.00000051.
- **Four boundary labels differed by one frame** in the extra one-frame fits. A residual below 0.0000000003 kt can put a fitted zero on either side of a sign test. The interpolated times agreed. The revised calculation treats a magnitude below 0.0000001 kt as zero for assigning the switch, with zero on the nonpositive side. No grid count changed.
- The simulated source maintained at least 101.09 kt over the ground and 179.99 kt through the air. Both apparent zeros reproduced. Neither remained with the observer’s turn removed.

## Challenge and response

The second reviewer tested alternative definitions of the bump and zero speed, changes in sampling and aircraft speed, and the limits of the synthetic comparison. We added the following checks to the [method and results](../Studies/Reconstruction/timing/docs/TwoStopsMethods.md).

| Objection | Outcome |
|---|---|
| An interval average crossing zero does not establish an instantaneous stop. | The reviewer differentiated a smooth reconstruction. Two specified horizontal zeros fit at 6.445188 NM and −26.138360°. Both have positive climb. |
| A bump could mean the patch jumps upward. | Two pixel cutoffs select the same three pictures. Seven main-grid settings match this earlier window and the long turn. |
| Minima, switches and centered means differ. | A ten-frame midpoint cannot hit the first angular window. Ninety pairs of minimum means and 19 pairs of switches have no settings in common. |
| Small changes could alter the count. | Scaling aircraft airspeed down or up by 1% gives zero or 40 matches on the main grid. Changing the bearing interpolation moves the successful settings. |
| A chosen simulated track may fit the data poorly. | We report the vertical error, distinguish simulated directions from observed ones, and show where the better cloud fit narrowly fails. |

The reviewers rechecked the revised calculations and text. We clarified that the object climbs at the two reversals and that the 9 NM control matches the angular turns. We then added the challenge reviewer’s 9.2 NM control for the earlier upward movement and a separate example shifting both speed minima by 40 frames. The reproduction reviewer found that changing the integration step could move a continuous fit by about four millionths of a percentage point in range reduction. Ending each integration span at the next bank observation brings it into agreement with the reviewer’s separate calculation. The coordinating agent reran the updated test. The revised reproduction covered all 11 example series and six controls. All four boundary labels now agree. The [direct replay](../Studies/Reconstruction/timing/docs/TwoStopsMethods.md#why-does-the-original-program-print-731) also agrees with the 6 NM angular search for all 102 velocities. These checks use the same observations and do not determine the identity or range of the actual source.

## Reviewer assignments

The first assignment was

> Reproduce the paired timing analysis in the working Gimbal-Analysis repository, starting at Studies/Reconstruction/timing/scripts/paired.py and results/paired. Read only. Independently use the archived positions and rays or original inputs to test at least the 6 NM −26° example, grid counts, and known straight source control. Check what zero means. Record your criteria before testing. Report commands, numerical differences, failures, and shared assumptions. Work in memory or in a temporary directory, never change the repository, publish, or consult other agents.

The second assignment was

> Challenge the paired timing analysis in the working Gimbal-Analysis repository, starting at Studies/Reconstruction/timing/scripts/paired.py and results/paired. Read only. Test whether the way the question, zero speeds, timing criteria, parameter search, or the straight-source control are defined could mislead a reader about Yannick Peings’s claim that one nearby path stops over ground at the first bump and in air during the long rotation. State your criteria before testing, quantify any consequential objection, and report the limits. Work in memory or in a temporary directory, never change the repository, publish, or consult other agents.

The respective follow-ups were

> Retest the revised paired.py and tables read-only against your independent calculations, especially the fitted boundary-label convention and means. Check the two new timing/docs/TwoStops*.md pages for numerical errors. Report what changed and any remaining misses. No edits to the repository or outreach.

> Read the new timing/docs/TwoStops*.md and revised calculation read-only. Check whether the response fairly answers the claim, your earlier objections, and your continuous test. Flag specific material errors, unsupported statements or missing caveats. No edits to the repository or outreach.

## Open questions

We used the Open Source Analysis 0.1 draft as a guide. This remains a draft under its review standard. [Reuse terms](../Sources.md#scope-and-reuse) remain unresolved for the project as a whole. Before publication, check for further settings or corrections from Peings and repeat affected tests. [Report a correction](../Verification.md#report-a-correction) with the event definition, settings, code or data that would change the result.

## Cloud fit follow-up

**Draft · 22 December 2026.** [The follow-up](../Claims/CloudStops.md) asks whether a level flight can fit the measured clouds and still produce both apparent stops when reconstructed nearby. The timing of the 7.30 NM example was previously described as a strict miss. The arithmetic stands. We now distinguish a numerical cutoff from a resolvable difference, following Mick West’s observation about fractional frames. The check applies rounding symmetrically across both windows.

West asked the question. One coordinating Codex agent wrote and ran the new test. Two other GPT-6 Codex agents worked separately on the timing and the cloud geometry. They checked the two existing fits and the common change in drift. Independent implementations used spherical rotations, a sparse solution for the measured cloud positions and a fresh intersection of each sightline with the nearby line. Both recovered the 6.50 and 6.60 NM examples to five decimal places in timing and full-clip RMS. One also verified the deliberately tuned pair. These are internal checks on shared measurements. The agents contributed examples during exploration. No separate outside review or author rerun of the final script is recorded.

The [new files](../Claims/CloudStops.md#repeat-the-check) are identified by [inventory](../Files.sha256) in the same draft. The comparison uses the existing measurements without a fresh video decode. When West questioned the fitted camera roll, we added a [direct comparison with the adjustments removed](../Claims/CloudStops.md#what-did-fitting-the-camera-change). The script checks that the viewing directions are identical with the flight held fixed. The figure now shows both vertical tracks. The earlier reproduction checks covered the fitted tracks. The coordinating agent checked the additional comparison.

The two initial assignments were

> Read only. In the local analysis/public/Gimbal-Analysis study, check whether a simulated straight level jet with a good fit to the actual cloud measurements can produce both apparent stops under the exact same 120 kt −35° wind as the flight model. Start with the existing saved coryat-sources.csv smooth, smooth_thirty etc and timing/docs/TwoStopsMethods.md. Recompute independently, try adjusting the far path minimally if useful. State your criteria before testing. Check for one reversal each, 10–20% closure, upward and angular first bump, clock offset and full video errors. Send early results when known. No repo edits, no publishing, use scratch directories only.

> Read only. Evaluate what would make the paired reversal demonstration convincing using the actual straight/level cloud fit in analysis/public/Gimbal-Analysis/Claims and Studies/Reconstruction/timing/docs/TwoStopsMethods.md. Independently check cloud and model conventions using the local scripts, watch for self-consistency of wind, timing and projection, numerical and evidentiary pitfalls. Test a useful alternative if appropriate. No repo edits, no publishing, only temporary files. Send early results when known.

The follow-ups were

> Using your independent calculation, please validate these specific cases and report to me. Keep existing smooth at 7.30 NM and smooth_hold at 7.35 NM unchanged. With original smooth aircraft air tracks, change wind from −35° to −32° (120 kt) and add that same vector difference to cloud drift. Reconstruct at 6.5 and 6.6 NM along the new wind. Check continuous fit to full cloud motion, late movement, clock, velocities and chord. Read only with scripts in temp as before.

> Please check the selected 6.5 and 6.6 NM at −32° with common drift shift, and intentionally tuned 6.425686 NM at −31.867851° matching the prior 6 NM crossing times, and give path to your temporary script. No repo edits.
