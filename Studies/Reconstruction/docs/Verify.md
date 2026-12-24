**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/docs/Verify.md.html)**

[Gimbal reconstruction](../README.md) / Verification

# What can I check?

Checks on Figure 7 include a rerun of the source program, digitizing the printed graph, recovering the averaging weights and reconstructing the track from the input table using separate geometry. The calculations agree on the default minimum and three sign changes. The possible timing discrepancy was known before these checks. They do not supply a synchronized radar time or an independent observation.

![Estimated rotation of the patch above the horizontal airspeed of the default 8 NM model.](../figures/timing.png)

*The shaded band marks the third rotation in Figure 7. The two circles mark the same 33.99 kt average, first at the published frame label and then at the center of its time window.*

## Without installing packages

Open [the speed table](../timing/results/model.csv). The ten `air_kt` entries from labels 891 through 981 average 33.99 kt. Their ten `midpoint` entries average 931. Check `mean_start`, `mean_end` and `mean_center` in the row labeled 891. Repeat for `ground_kt` at labels 711 through 801. [Why the end windows are different](../timing/docs/Model.md).

Run these commands from `Studies/Reconstruction/` with Python 3.11. The comparison checks the 343 bundled [survey files](../survey/PublicationManifest.json) and any separately distributed survey files present. It then recalculates the matched comparisons and image fractions from the saved tables. You can do this offline with the repository alone.

```sh
python3 scripts/compare.py
cmp out/pairs.csv results/pairs.csv
cmp out/comparison.json results/comparison.json
```

The two `cmp` commands produce no output when the files match. The JSON records the count of bundled files. The terminal also reports how many of the five videos and five fit archives it checked. Run `python3 scripts/compare.py --full` to require all 353 entries, including those [separate files](../../../Media/README.md).

The [45 pairs](../results/pairs.csv) match each reversal to a 32 NM turn with the same camera and environmental settings. The combined flag `both_success` is true only when both fits report success. Find the `reversal` and `turn` names in the `cell` column of the [450-fit table](../survey/results/survey/Results.csv) to check each fit’s `solver_success` and `bound_contacts`. The separate flag `turn_lower_both` means the turn had lower error on both measures.

These are exploratory comparisons. Each 32 NM turn appears in three pairs. The reversal model has two more adjustable parameters than the turn. We have no independent calibration that selects one camera model.

## Check the timing chart

For the first [angle series](../data/axis.csv), compare the two holds in [the calculated results](../results/comparison.json).
Their difference is −65.2235°. Using picture one as model frame one, the five-frame median gives 50.077% at 891 and 96.969% at 931.
The shading from 861 to 920 in [the chart](../figures/timing.png) shows the paper’s interval.
The measured 10% and 90% crossings are 868 and 925.

The ten [speeds](../timing/results/model.csv) covering frames 881–981 average 33.992184 kt and have midpoint 931.
The single interval with the lowest airspeed is 941–951. [Plotting code](../scripts/figure.py).

## The image clock

[Naval Air Systems Command’s Gimbal listing](https://www.dvidshub.net/video/956955/gimbal-uap) gives the recording month and duration. The [Department of Defense authorized release on April 27, 2020](https://www.war.gov/News/Releases/release/article/2165713/statement-by-the-department-of-defense-on-the-release-of-historical-navy-videos/). DVIDS posted its copy on March 31, 2025. The [archived WMV](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/) used for the angle measurements has SHA-256 `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd`. Check that hash before remeasuring. Another encoding of the same footage may differ.

The [angle table](../data/axis.csv) is a frozen copy of [the measurements from the rotation study](../../Rotation/results/axis.csv). Its SHA-256 is `c05b835875d0bcf158612839f7383ca130ba1230733ba07a757c9e95f09fea8b`. This copy lets you check the comparison without remeasuring the video.

Decode to grayscale with FFmpeg, preserving display order. The first picture has index zero and is assigned paper label 1. The [paper’s rate-of-turn section](https://arxiv.org/pdf/2306.08773v2#page=6) describes 1,034 pictures. The [table](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Data_Banking-Az-nFov) ends at 1031 with azimuth 6° right. The WMV's last picture shows 7° right. The discrepancy alone cannot establish an offset.

For the long rotation, crop 96 × 76 pixels from column 272, row 202, counted from zero. Select the largest eight-connected region below gray level 15. The long axis points in the direction of greatest spread of the selected pixels. For pixel coordinates x right and y down, its clockwise angle is `atan2(2 cov(x,y), var(x) − var(y)) / 2`. Use the median of raw angles at 835–855 as zero progress, and the median at 950–970 as 100%. At each time compare a centered five-frame median with those two levels. Repeat using even or odd rows with their true spacing, then use thresholds of 30 and 5. This yields nine measurements of one event. [Calculated crossings](../results/comparison.json).

### What if the alignment differs by two frames?

[Matching Figure 9 to the WMV](../cloud-test/Gimbal-Figure9.md#2-what-moves-in-the-recording) puts labels 821, 881 and 941 at video indices 818, 878 and 938. Both sky detail and cloud brightness pick these frames from [31 candidates per panel](../cloud-test/input/panels.csv). To test whether the timing comparison depends on this offset, apply it to Figure 7 as well. Keep the reference windows fixed in paper labels, so the video frames used to estimate both steady angles also change.

| Zero-based WMV index for label L | Rotation at 891 | Rotation at 931 | First halfway crossing across nine pixel selections |
|---|---:|---:|---:|
| L − 1, as plotted here | 50.08% | 96.97% | 891–895 |
| L − 3, if the Figure 9 offset applies | 45.71% | 97.77% | 893–897 |

The percentages use the first pixel selection. Both alignments put label 891 near halfway and 931 near the end. The panel matches establish the offset only at those three pictures in Figure 9. The 40-frame averaging difference comes entirely from the model.

Run [the alignment check](../scripts/check_alignment.py) with Python 3.11 and the supplied tables. It checks the panel matches and repeats the angle comparison for both offsets.

```sh
python3 scripts/check_alignment.py
```

## Rerun the published model and vary its assumptions

The two downloads below are the authors' Python program and data at a fixed revision. Inspect the [third-party code](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py) before running it. The [wrapper](../timing/scripts/model.py) checks both hashes before executing the original in a temporary folder. The Python environment isolates packages. It does not sandbox code.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
mkdir -p out/inputs
base=https://raw.githubusercontent.com/ypeings/Gimbal-UAP/0ed79b37dafc5f263ee24102ba7cc41310e5180f
curl -fsSL "$base/Gimbal_LoS_main.py" -o out/inputs/Gimbal_LoS_main.py
curl -fsSL "$base/Data_Banking-Az-nFov" -o out/inputs/Data_Banking-Az-nFov
python3 timing/scripts/model.py --inputs out/inputs --out out
python3 timing/scripts/sensitivity.py --inputs out/inputs --out out
cmp out/model.csv timing/results/model.csv
cmp out/model.json timing/results/model.json
cmp out/sensitivity.json timing/results/sensitivity.json
python3 scripts/compare.py --model out/model.json
python3 scripts/figure.py
```

The figure program draws from the distributed tables. Compare [the expected plot](../figures/timing.png) with `out/timing.png`. Fonts can differ. The [sensitivity table](../timing/results/sensitivity.json) retains all 48 combinations, including multiple sign changes. Read the [assumptions and limitations](../timing/docs/Sensitivity.md) before interpreting a match.

## Check the other figures

- [Figure 6](Figure6.md#run-it-locally) uses the same model inputs. Rotate the plot to identify each track and [compare two altitude histories](Graves.md#a-check-holding-the-entire-overhead-track-fixed).
- [Figure 9](../cloud-test/Gimbal-Figure9.md#reproduction) has separate instructions and dependencies for the cloud measurements, panel matches and near and far path predictions.

## Audit the 450 fits and 18 refinements

Follow [the survey’s reproduction instructions](../survey/REPRODUCE.md) from the [survey directory](../survey/README.md), using its own environment. Its [measurements](../survey/SOURCES.md) predate the Katana analysis. The repository includes the measurements and the 18 refined scenes. Auditing all 450 stored fits requires the five separate archives. The example videos are for viewing only.

See [observation 24](../survey/OBSERVATIONS.md) for the recording and [the survey inventory](../survey/Inputs.md) for input and result checks.

| What ran | Result |
|---|---|
| Fresh Python 3.11 environment on macOS with [these requirements](../requirements.txt) | Default model, sensitivity table and both comparison files reproduced. |
| Linux amd64 container, Python 3.11, inputs mounted read-only and network disabled during calculations | Default model, all 48 sensitivity cases and both comparison tables reproduced byte for byte. |
| Survey archive and geometry audits on both platforms | 3,150 files restored, 450 configurations and 18 refinements checked, no audit failures. The saved 32 NM turn reproduced 1.6829085 px local error on macOS and 1.6829084 px on Linux. |
| Fresh optimization of all 450 fits | Run once by an [AI reviewer](../../../verification/FullReview.md) on macOS (ARM) with [the survey packages](../survey/code/requirements.txt). All 450 scores, flags and parameter contacts matched the saved table exactly. |

For a correction, give the file version, table row or frame, and the first place the results disagree. For a timing claim specify the reference frame, event and allowable error. A challenge to the interpretation needs no code.

## Relax the speed limit

The survey keeps the cubic term of the reversal’s speed at zero or above. To repeat the [45 refits](../results/relaxed_reversals.csv) without that rule, work in a copy of the `survey` folder with its own environment. In `code/survey_api.py` set the lower limits of the four reversal parameters to `[.05, 15, -.025, 0]`. Follow the [survey instructions](../survey/REPRODUCE.md) to prepare a protocol in a new output folder, then run `code/fit_survey.py --cell NAME` for each name in the `reversal` column. An AI reviewer and the coordinating agent ran this separately and got identical scores. Neither run changes the published survey.

To check the saved comparison without fitting, run these two commands from the repository root with Python 3.11.

```sh
python3 -m unittest discover -s tests -p test_reconstruction_counts.py
python3 -m unittest discover -s tests -p test_headlines.py
```

To check a fresh fit, open `cells/NAME/Result.json` in your new output directory. For the matching `reversal` in the [refit table](../results/relaxed_reversals.csv), compare the following fields. The solver tries two starting guesses. The table records the selected result.

| Field in Result.json | Column in refit table |
|---|---|
| `all_local_rms_px` | `refit_reversal_local_px` |
| `geometry_path_rms_px` | `refit_reversal_path_px` |
| `solver_success` | `refit_solver_success` |
| `nfev` | `refit_nfev` |
| `objective` | `refit_objective` |

For `refit_cubic_mps4`, find `cubic_speed_coefficient_mps4` in `Scene.json` under `fit_parameter_names` and use the same position in `fit_parameters`. The [solver](../survey/code/engine/joint_validation.py) counts evaluations in `nfev`. Check the success flag separately. One refit met a stopping condition at evaluation 60. Another 22 reached 60 without meeting one.

**Did a larger search space give a better fit?** Match the original [survey table](../survey/results/survey/Results.csv) by `cell` and compare `refit_objective` with `objective`. Lower is better. The [objective](../survey/code/engine/near_problem.py) combines several terms including training cloud errors and display residuals. The panorama error is scored separately. The original parameters remain feasible, yet three selected objectives increased by 10.55%, 10.80% and 48.94%. The last solver reported success. Two other increases were below one part per million.

Keeping the lower objective in each pair of original and relaxed fits still gives 40 of 45 wins for the turn on both errors. This selection check uses existing rows. A stronger search would keep the original solution as a candidate, add a run starting there, increase the evaluation limit and check whether the comparison changes.

The survey allows stops from **15 to 34 seconds**. A note saved inside its scene files says 20–32 seconds. The [program](../survey/code/survey_api.py) and the [saved results](../survey/results/survey/Results.csv) use the wider range.
