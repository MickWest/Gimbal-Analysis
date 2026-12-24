**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/docs/VERIFY.md.html)**

[Gimbal Katana](../README.md) / Verification

# Three starting points

- **Check the arithmetic** in the ten original fits with [the saved tables](#check-the-tables-only). This takes only Python 3.11.
- **Repeat the measurements** [from the video](#from-the-video). This includes the [rotation study](#rotation-study). Run the [cloud motion extension](#cloud-streaks-and-motion) separately for the third panorama and movies.
- **Write your own code** using the [method](METHOD.md) and [source files](../source/). Record your choices and results before reading the comparison below.

Run commands from the folder containing the project’s `README.md`. If you use Git, record `git rev-parse HEAD`. If you use **Code → Download ZIP** on GitHub, save the version link and extract the archive first. Keep the reference files unchanged.

## Check the tables only

With Python 3.11 and no additional packages, run

```sh
python3 scripts/check.py
```

This [second calculation](../scripts/check.py) uses complex numbers to rotate coordinates. It rebuilds the cloud errors from the matched points and saved placements, checks all ten paths, and turns and translates each path as a control. It also prints the [axis test](Interpretation.md). Expect `PASS` and an explicit `NOT RUN` for the video and refit.

## Checking the README

Use this as an index to the [opening and results](../README.md). A citation checks what someone said. A calculation checks a number. Where the README draws an inference, the links give the assumptions and a way to challenge it.

| Statement | How to check it |
|---|---|
| Which recording, aircraft and dates? | [Source S1](../PROVENANCE.md#s1--the-recording) links the Navy listing for the month and 34-second duration, AARO for the F/A-18, and the Defense Department statement for the release date. Compare the WMV hash with S1. The command below counts the decoded frames. |
| What is visible? | Watch the [WMV](../source/GIMBAL.wmv) and compare [first](../figures/frame-0.png) and [last](../figures/frame-1030.png) frames with the display rows. [Check the change to 7°](Checks.md#the-last-azimuth-reading). Inspect [the input list](../source/) to see what data are available here. |
| Who proposed the pan, angle and interpretation? | [S3](../PROVENANCE.md#s3--the-statements-tested) gives two video timestamps, the forum posts and the assumed angular scale. Compare the proposal with [our implementation](METHOD.md#4-align-the-frames-jointly). |
| What went into the panorama and table? | [Frame selection](METHOD.md#2-match-patches-on-the-clouds) gives 1030 ÷ 5 + 1 = 207. Count 8,179 data rows in [matches](../results/matches.csv). Check `images`, `bank` and `pitch3.6` in [the summary](../results/summary.json) and rerun the RMS calculation. The [plotting code](../scripts/figures.py) uses a subset for the mosaic and all 207 placements for the curves. |
| K1 · chord, bend and sign | In [paths.csv](../results/paths.csv), `images` frames 395 and 1030 are lines 81 and 208 including the header. Compare `pitch3.6` frame 435 on line 710. [Calculate the signed distance](METHOD.md#5-measure-the-two-quantities-separately) and [rotate the axes](Interpretation.md#two-operations-anyone-can-compare). |
| K2 · net drop and timing | Compare `y_px` on lines 415, 623, 778 and 829 of the same file. Sort all `pitch3.6` rows by `y_px`. The largest is at frame 775. Recalculate both endpoint angles using 0.35 ÷ 428. [Vary the pitch](../work/registration/NOTES.md#changing-the-assumed-pitch). |
| Three panoramas, streaks and per-frame motion | [Rebuild the comparisons](#cloud-streaks-and-motion) and check [the cloud-derived rotations and late target offsets](../results/streaks.json) separately from [the local tracking results](../results/local_motion.json). |
| K1 and K2 · stability | [Rotation and residuals](Sensitivity.md#rotation-and-residuals), [rotation drift](Sensitivity.md#how-well-do-the-clouds-constrain-the-bend), [timing](Sensitivity.md#when-does-the-path-level-off) and [local shifts](Sensitivity.md#a-different-way-to-add-the-shifts) give the tests, units and source rows. Compare [the centroid with the frame center](Sensitivity.md#center-or-target). |
| K1 and K2 · 26° difference and alternative leveling | Compare first and last turns in [orientation.csv](../results/orientation.csv), the [projected fit](../results/orientation.json) and [other tracker](../results/track_check.json). Sum the [local inverse turns](../work/rotation/NOTES.md#measure-the-local-turn) and [rotate the steps](../work/rotation/NOTES.md#turn-each-step). [Check streak directions](../work/rotation/NOTES.md#measure-streaks-in-one-frame-at-a-time) against both predictions. |
| K3 · limits of the inference | [Work through the cloud example](Interpretation.md#even-a-perfectly-level-image-leaves-a-question) and [sign test](Interpretation.md#which-sign-applies-here). Recompute the [closure fraction](Interpretation.md#constant-altitude-and-constant-elevation). Inspect [the fit](../scripts/analyze.py). [Here is the missing prediction and the test that could resolve it](Interpretation.md#what-would-rule-out-a-distant-jet). No jet trajectory was evaluated. |
| What was checked? | [Verification status and reports](../verification/STATUS.md). The workflow file describes what GitHub can run. Its existence is no evidence that it ran. |

From the study folder with FFmpeg installed, this counts decoded pictures. Expect 640 × 480, rate 30000/1001 and 1031 frames.

```sh
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames source/GIMBAL.wmv
```

## From the video

Check `python3 --version`, `ffmpeg -version` and `ffprobe -version`. The reference runs used Python 3.11 and FFmpeg 7.1. On macOS or Linux, run these commands one at a time in a fresh copy.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/reproduce.py
```

**Which processor?** FFmpeg has separate fast code for ARM and x86 processors, and the two round some brightness values differently. The published tables come from ARM computers (Apple silicon and ARM Linux). There the programs use FFmpeg’s normal settings and decode the same pictures. OpenCV’s optical flow rounds slightly differently on the two, so its tables are compared row by row only on Apple silicon. On Intel and AMD computers the programs add `-cpuflags 0`, which turns the fast code off. That gave the same pictures on every processor tested. They differ from the published decode in 0.06% of pixels, by one or two brightness levels out of 255. The checks then use [wider limits](#what-should-agree).

For Windows, use `py -3.11 -m venv .venv` and replace `.venv/bin/python` with `.venv\Scripts\python.exe` in the last two commands. The Windows route is untested. Allow several minutes and a few GB of available memory. Installation needs network access. After setup the calculation runs offline on a CPU. [Packages](../requirements.txt) · [Reference versions and input hashes](../results/run.json).

The [main command](../scripts/reproduce.py) replaces previous results in `out/`. Save any experiments elsewhere. It checks both inputs, decodes the WMV, exports the first and last frames and measures the display. It matches the clouds twice, once for each frame numbering convention, then fits the paths and draws the figures.

Check the exit status. A successful run finishes with `See out/summary.json and out/katana.png` after the numerical comparisons, including the sensitivity and rotation tests. A failed run can leave files from earlier attempts.

**On GitHub.** The [workflow](../../../.github/workflows/verify.yml) runs the core checks on pushes and pull requests. To repeat the full Katana measurements, enable **Actions** in your fork and choose **Verify Gimbal → Run workflow**. It runs on an x86 and an ARM computer. Check which commit ran and download the results for each. [GitHub instructions](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow). [The same steps passed](../../../verification/FullReview.md#the-processor-problem) on both in a private test copy. This repository has not run them on GitHub yet.

## Refit or check a few patches

After installing the packages, run either command separately.

```sh
.venv/bin/python scripts/analyze.py
.venv/bin/python scripts/spotcheck.py
```

The first uses the three published measurement tables to fit the paths again in `out/refit/`. The second independently decodes the WMV and checks five forward patch locations with SciPy convolution in place of OpenCV. This is a separate implementation of one step with known coordinates. It doesn't redo point selection or rejection. Expect agreement within 0.01 pixel per coordinate and 0.0001 in correlation.

## Sensitivity tests

The [full run](../scripts/reproduce.py) passes the **newly generated** matches and placements into [the sensitivity tests](../scripts/sensitivity_checks.py). To check the sensitivity results separately after setup, run `.venv/bin/python scripts/sensitivity_checks.py`. This shorter route uses **published** tables and decodes the recording for the centroid check. It writes into `out/`. Use different copies for comparisons.

- [geometry.py](../scripts/geometry.py) writes `geometry.json`, `centroids.csv` and `five_frame_shifts.csv`. [Interpretation](Interpretation.md) explains the assumptions.
- [diagnostics.py](../scripts/diagnostics.py) writes `diagnostics.csv`, `residuals.csv`, `columns.csv` and `diagnostics.png`. [conditioning.py](../scripts/conditioning.py) writes `conditioning.csv`. [Sensitivity](Sensitivity.md) explains the selections and the second solver.
- Compare the six tables and JSON with [the references](../results/). On ARM the automatic comparison requires the same rows and labels and absolute numeric agreement within 1e−5 in the reported units. This strict software check includes counts and iteration numbers. A different decoder, match list or optimizer can trip it even when the headline values pass the looser comparison below. On other processors it checks the JSON summary with [wider limits](#what-should-agree) and leaves out the six tables. Inspect the first mismatch. The check does not compare image bytes.
- The [separate geometry implementation](../verification/geometry/README.md), [endpoint comparison](Checks.md#the-last-azimuth-reading) and [five-patch spot check](../scripts/spotcheck.py) are separate commands. Read the [run record](../verification/STATUS.md) for coverage.

## Rotation study

The full run above includes [the investigation of the 26° difference](Rotation.md) using newly extracted data. To run just that study after setup, use

```sh
.venv/bin/python scripts/rotation_study.py
```

This [shorter route](../scripts/rotation_study.py) reads the published `display.csv`, `matches.csv` and `paths.csv`, and decodes the WMV for the cloud streaks and a second tracker. It replaces the study files in `out/`. Look for `PASS: orientation, patch gradients, planted shear and three tracking windows`. To implement the tests yourself, use [the equations, controls and selection rules](../work/rotation/NOTES.md).

| Check | What to inspect |
|---|---|
| Level and move the frames | [orientation.csv](../results/orientation.csv), [paths](../results/orientation_paths.csv) and [summary](../results/orientation.json). The projected path ends 42.20 px down. Compare the last `mix_x_px` with `difference_px`. |
| Measure turning and shear | [Per-pair fits](../results/flow_gradients.csv), [averages](../results/flow_gradients.json) and [known input control](../results/shear_control.json). Look for −24.93° after bank plus pitch across 206 short intervals. |
| Check a different tracker | [Summary](../results/track_check.json) and accepted points for [31](../results/lk_31.csv), [41](../results/lk_41.csv) and [51](../results/lk_51.csv) pixel windows. Compare each rule across windows. |
| Check the figure | Compare `out/rotation.png` with [the reference](../figures/rotation.png) and the columns used in [the plotting script](../scripts/rotation_figure.py). |

On ARM the study compares the first three CSV tables and their orientation, gradient and shear JSON results to 1e−5 absolute in the reported units. Other processors use [wider limits](#what-should-agree) for the JSON results and leave out the tables. For optical flow, small implementation differences can move points across the filters. The automatic check compares summary values within 500 points, 3° of turn, 25 px of bend, 0.10 px RMS and 0.005° of apparent drop where applicable. It skips individual optical-flow coordinates and image bytes. These limits check software output. They do not bound the physical error.

## Cloud streaks and motion

Start with [the environment and WMV rebuild](#from-the-video). The following extension uses the new tables from that run in `out/`. The scripts compare the new numbers to the files in `results/`. To use the supplied inputs and skip the main rebuild, omit `--fresh` everywhere. All commands run from the study folder.

```sh
.venv/bin/python scripts/streaks.py --fresh
.venv/bin/python scripts/pitch_inputs.py --fresh
.venv/bin/python scripts/texture_controls.py --fresh
.venv/bin/python scripts/motion_check.py --fresh
.venv/bin/python scripts/local_motion.py --fresh
.venv/bin/python scripts/spatial_check.py --fresh
.venv/bin/python scripts/motion_figure.py --fresh
.venv/bin/python scripts/cloud_pixels.py
.venv/bin/python scripts/three_methods.py --fresh
```

The last three make the [plots](../scripts/motion_figure.py), [pixel illustrations](../scripts/cloud_pixels.py) and [silent movie](../scripts/three_methods.py) in `out/`. The movie needs an FFmpeg build with libx264 and checks the three input paths before encoding. Its 207 sampled frames play at 12000/1001 fps, followed by 36 extra copies of the final picture. The panorama uses bilinear resampling, a common scale and normalized polarity. Only the unmarked pixel crops preserve the decoded values exactly. Encoded media and fonts can differ between systems.

**Two additional movies.** To see the tracked patches and the two leveled views in [the cloud study](CloudStreaks.md), continue with the commands below in order. The second program reads the first program’s output. The hosted workflow ends with the three panoramas.

```sh
.venv/bin/python scripts/feature_movie.py --fresh
.venv/bin/python scripts/leveled_movie.py --fresh
```

- [Three panorama fits](../results/streaks.json) give 0.361205°, 0.034509° and 0.069094°. Look under `windows` for the early and late brightness tests and under `late_down_px` for [target motion](CloudStreaks.md#what-about-the-upturn-at-the-end). [Pitch conventions](../work/cloud-motion/Pitch.md) · [Blur and streak slope](../work/cloud-motion/Texture.md).
- [Every central frame](../results/local_motion.csv) has a signed direction and a fitted turn. [Track coordinates](../results/local_tracks.csv) include rejected candidates. The [recipe and field definitions](../work/cloud-motion/NOTES.md) explain the missing estimate at frame 641 for the shortest interval, the independent matrix calculation and the two previous trackers.
- [Restore the videos](../../../Verification.md#restore-the-media-for-full-checks) before comparing the [cloud motion files](../verification/cloud-motion.sha256). The [run record](../verification/STATUS.md) gives the verification commands and limitations.

## What should agree?

| Claim or step | What to compare | Reference |
|---|---|---|
| Input | [WMV and annotation hashes](../PROVENANCE.md) | Exact bytes |
| Matching | [Point pairs](../results/matches.csv) and [display readings](../results/display.csv) | 613 frame pairs, 8,179 points, 1,031 display rows |
| K1 | [Frame centers](../results/paths.csv), `images` | 207 placements, peak at frame 395, +141.93 px, chord 4,230.01 px |
| K2 | [Summary](../results/summary.json), `pitch3.6` | 441.70 px down, 0.36120° conditional, bend −115.83 px |
| K2 with projected up | [New fits](../results/orientation.json) and [leveling assumptions](../work/rotation/NOTES.md#the-two-predictions) | 42.20 px down, 0.03451° conditional, bend −19.21 px |
| Sensitivity | [Alternative sample](../results/padded_matches.csv) and [notes](../work/registration/NOTES.md) | 8,120 points, +136.26 px |
| K3 | [Which physical assumptions have independent support?](Interpretation.md) | Open. No computer check of target identity or range |

The table-only checks use an absolute tolerance of 1e−7 for internal arithmetic. For a fresh extraction the [comparison](../scripts/check.py) flags a difference above 5 frame pairs, 100 points, 10 px bow, 15 px chord, 0.05 px RMS, 20 px horizontal travel, 40 px vertical travel or 0.01° conditional movement, wherever applicable. These are author-selected troubleshooting thresholds to catch changes in the answer despite numerical variation. They aren't confidence intervals. Peak frame, optimizer iteration count and image bytes can vary and aren't compared across systems. Inspect the tables even after a pass.

**On Intel and AMD computers** the pictures differ slightly from the published decode, so a few cloud matches cross a rejection limit. The summaries must agree within 0.002° for apparent drops, and within 0.3 or 2% of the published value, whichever is larger, for everything else. Row by row tables aren’t compared. Optical flow results use the same limits on ARM Linux, where the largest summary difference was 0.00004°. We set the limits after seeing one x86 and one ARM run on GitHub with the fast code off. The results from x86 with the fast code on fail them.

If results differ, compare `run.json` first, then the earliest differing measurement, then the paths. A changed decode can move a match across a rejection threshold. Record changes before revising a limit. [Report what you checked](../CONTRIBUTING.md).
