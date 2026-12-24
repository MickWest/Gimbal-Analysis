**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Reproduce.md.html)**

# Reproduction guide

[Reader](Reader.html) · [Methods](Methods.md) · [Follow-up measurements](Crosschecks.md) · [Evidence index](Claims.md)

## Three quick checks without installing anything

![In the reconstructed side view the black hook traces the observing F/A-18. The pink line traces the modeled target.](../Studies/Reconstruction/figures/figure6-side.png)

*Follow the black line to the F/A-18 label. This is a [side view of Figure 6](../Studies/Reconstruction/docs/Figure6.md).*

1. Compare [08:16](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=496s) and [09:25](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=565s). Use the first figure’s legend to identify the black and pink lines before interpreting the oval.
2. Find label 891 in [the speed table](data/model.csv). Read the three columns beginning with `mean_start`. The middle of 881 and 981 is 931. Compare rows with `paper_label` 891 and 931 in [the angle table](data/axis.csv).
3. Read both the highlighted words and the sentences immediately following them on the [derotation](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=861s) and [patent](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1104s) slides. The omitted context changes which hypothesis each test can exclude.

## From saved measurements

Work in `Claims/` with Python 3.11 and assertions enabled. Both commands use only the standard library and the files in this repository.

```sh
python3 scripts/test.py
python3 scripts/build.py
```

The first checks the listed files, recomputes ten outputs under `out/` and compares them byte for byte. It also checks the two figure measurements below. Missing demonstration videos are reported separately. Each available video must match the catalog. The second checks the text index, reader, passage index and cue mapping against the source records.

- [Claim records](source/claims.psv) use a pipe delimiter. Cue ranges include both ends and can overlap. The `stills` column lists slide times in seconds. Consult the [passage index](Passages.md) for speaker notes.
- [Results](data/checks.json) use [the main script](scripts/check.py). [Timeline](data/timeline.svg) uses [the drawing program](scripts/timeline.py). The individual tests in [Crosschecks](Crosschecks.md) link to their own tables and code. Decimal output retains more precision than the physical measurements justify so that independent calculations can be compared.
- The 103 finite samples in the curved example begin at model label 11. `figure6-height.csv` also supplies the intended initial horizontal distance at label 1. For mapping across sources, keep seconds of Marik’s film, zero-based WMV pictures, model labels and controller-specific field measurements separate.
- Verify quotations and speaker identity against the source recording. A statement of range does not establish that a synchronized measurement is available.

## Compare growth within each polarity

From `Claims/`, run the following with Python 3.11. The [program](scripts/growth.py) needs only the standard library. It prints the [matched area changes](data/growth.csv) and checks both the table and [chart](data/growth.svg) without changing files.

```sh
python3 scripts/growth.py --check
```

1. Rank [the initial survey fits](data/survey.csv) by local cloud error across all matches. Keep the lowest nominal fit and every fit with a smaller error. Check the four included scene files against the byte counts and SHA-256 hashes in the [original survey inventory](../Studies/Reconstruction/survey/results/survey/RecordManifest.json). No survey archives are needed for this calculation.
2. Use the saved target positions. Integrate the observer motion from airspeed, bank and wind using the [survey equations](../Studies/Reconstruction/survey/code/engine/joint_validation.py). Keep the initial repeated pictures on the survey clock. Check all 207 saved observer positions for each path to within one micrometre.
3. For each of the 1,031 pictures use the [same disk model as the endpoint test](scripts/aspect.py). Divide the cosine of the viewing angle by squared range. The constant area factor cancels in the ratio.
4. Use the first and last 30 successful [half-contrast areas](data/gimbal_blob.csv) in each polarity. On these same zero-based WMV frames calculate 100 × (last median / first median − 1) for the patch and each disk. [Compare the results and limitations](Range.md#how-do-the-area-changes-compare).

To regenerate the outputs, redirect `python3 scripts/growth.py` to a new CSV file or `python3 scripts/growth.py --svg` to a new SVG file. The calculation uses the saved tracks and patch measurements. It does not repeat the cloud fits or decode the WMV.

## Check the two figure measurements

The tables below are inputs to the analysis. They let you check the arithmetic without obtaining two exact screenshots. They cannot establish whether the screenshots accurately represent the original scenes.

- The [frame 900 still](BlackLine.md) has 2,048 × 1,164 pixels. The [80 row averages](data/stripe-rows.csv) give red minus green for columns 120–1949, plus the brightness of the left and right arms in rows 115–164. Weight the rows above 80% of the peak redness by their red minus green values. The stripe center is row 146.06. The two brightness maxima are rows 132 and 133.
- [Zaine’s chart](HorizonBars.md) has 1,820 × 1,170 pixels. The [column measurements](data/chart-columns.csv) give color weights and weighted row sums for both curves in each panel. Divide the sum by the weight for each column with weight above 50. The [bar script](scripts/arms.py) interpolates these centers at the frame numbers and converts them using the graph ticks. Its measurement of the display symbols uses the video independently.

From `Claims/`, run `python3 scripts/figure_samples.py` to check the row positions and chart coverage. With the [packages](requirements.txt), `python3 scripts/frame900.py --tables` recomputes both frame 900 tables from the included inputs. Compare `out/frame900-edit.csv` and `out/frame900-native.csv` with their counterparts in `data/`. Rendering the composite additionally requires the red-line clip.

The [extraction code](scripts/figure_samples.py) also accepts `--still FILE` and `--graph FILE`. These optional checks require your own copies. They print each image’s SHA-256 and compare the extracted numbers with the bundled tables. The [source fingerprints](source/figure-inputs.csv) identify the copies used here.

## From the recordings and authors’ code

The [presentation](https://www.youtube.com/watch?v=hk_cuDp3pY4) and the supporting images are linked or identified by hash. The public claim reader uses timestamps and paraphrases. It runs without the recordings. The optional `--media` run needs the eight [demonstration videos](../Media/README.md) from this chapter in `Claims/data/` and the following additional inputs in `Claims/local/`. Some source encodes and caption files may no longer be obtainable. Run the saved-data checks above if you lack exact copies.

- Copy the [included Navy recording](../Studies/Katana/source/GIMBAL.wmv) to `GIMBAL.wmv`. See the [two WMV hashes](source/arms-inputs.sha256) for `GOFAST.wmv`.
- The [main input list](source/inputs.sha256) identifies both presentation recordings, both subtitle files, reference documents and two model files. The [red-line clip](source/red-line.sha256) is separate.
- The [two figure measurements](#check-the-two-figure-measurements) use the included tables. The original stills are optional.
- See the [Graves archive](data/graves-archive.csv) for the additional material needed for the frame match. The [study inventory](source/files.sha256) identifies the saved tables and presentation timing data.

The reference run used Python 3.11.13, FFmpeg and FFprobe 7.1.1 including AV1 decoding and the [pinned packages](requirements.txt). If needed, use a fresh virtual environment. No browser, server or network is required for the measurement tests after dependencies and files are present.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/test.py --media
```

To rerun the seven study tables separately, place the two [model files](../Studies/Reconstruction/docs/Verify.md) in `Claims/local/`. They must match the [input hashes](source/inputs.sha256). Get [the matching IB6830 study](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) at commit `207ec50b37659af2457e29f902be7fdbdc65c71e`. Set `IB6830_ROOT` to the root of that checkout or extracted archive. The runner checks the [IB6830 programs](source/ib-files.sha256) before using them. It uses this repository’s Katana, Rotation and Reconstruction programs and the included WMV. No presentation download is necessary for this step.

```sh
IB6830_ROOT=/path/to/Gimbal-IB6830-Attenuation python3 scripts/replicate.py
```

The [media checks](scripts/media.py) compare recordings and normalize SRT timing for comparison only. For complete decoding and screen extraction see [Record](Methods.md#record). The [extraction script](scripts/stills.py) creates missing files in `local/stills/` and checks the [three frame hashes](source/slide-inputs.sha256). Use a working copy for decoder experiments. FFmpeg versions can change reconstructed pixels or PNG bytes. So can the processor, because FFmpeg’s fast code rounds differently on ARM and x86. The programs that measure the WMV through FFmpeg turn that code off with `-cpuflags 0`, which left every table checked unchanged. The seven-table run includes Katana’s cloud matches and streaks, which can match exactly [only on ARM](../Studies/Katana/docs/VERIFY.md#from-the-video). Programs that read the video through OpenCV, such as [graves_frame.py](scripts/graves_frame.py), can still differ. The [four-study runner](scripts/replicate.py) verifies its inputs, copies programs to a fresh temporary folder and checks byte equality for seven numerical tables. The [run record](data/replication.json) lists their hashes. The wrapper does not execute code from the network.

| Input source | Local material used | What this repeat covers |
|---|---|---|
| [Presentation](https://www.youtube.com/watch?v=hk_cuDp3pY4) | 1080p and 720p video copies with caption files | 515 cues, separately sampled slides, matched audio and edited geometry |
| [Navy footage](https://www.dvidshub.net/video/956955/gimbal-uap) | [Specific WMV encode](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/) used by the studies | 1,031 pictures. Preserve native timing and polarity. The DVIDS encode is a separate distribution |
| [Katana](../Studies/Katana/README.md) | `scripts/*.py`, `source/azimuth.csv` and the WMV | Display, matches, orientation paths and streaks. Leveled flow is a separate saved input |
| [Rotation](../Studies/Rotation/README.md) | `scripts/measure.py` and WMV | Nine angle choices, axes and areas in axis.csv |
| [Reconstruction](../Studies/Reconstruction/README.md) | `timing/scripts/model.py` with [Peings’s program and input table](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f) | Re-executes default path and speed calculation. Figure 6 positions, Figure 9, survey fits and testimony timeline are saved inputs |
| [IB6830 comparison](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) | Crop and blob scripts, common helpers, tools and WMV | Gimbal display profile measurements only. No inference about range from the comparison camera |

The [Katana](../Studies/Katana/README.md), [Rotation](../Studies/Rotation/README.md) and [Reconstruction](../Studies/Reconstruction/README.md) studies are included here. The [replication record](data/replication.json) identifies the seven tables checked against those studies and IB6830. The display-clock contact sheets come from the [date investigation](../Date.md). The three core study tables from the [cloud test](../Studies/Reconstruction/cloud-test/Gimbal-Figure9.md) and [survey](../Studies/Reconstruction/survey/README.md) are `cloud-test/results/figure9.csv`, `cloud-test/results/tracks.csv` and `survey/results/survey/Results.csv`. The last is named `survey.csv` here. The [controller records](data/controller/) contain an earlier fit and the above-threshold GoFast detections inside three predicted windows. From the repository root, run `python3 -m unittest discover -s tests -p test_measurements.py` to check angular differences against the 30° tolerance. This repeats the comparison only. It does not detect shifts from video or refit the model. Navy servo telemetry is unavailable.

To re-extract [the 15 turn histories](data/positions.json) using the five restored survey archives, pass the survey results folder as the only argument.

```sh
python3 scripts/survey.py ../Studies/Reconstruction/survey/results/survey
cmp out/positions.json data/positions.json
cmp out/turns.csv data/turns.csv
```

Some historical links in the [witness register](GravesSources.md) may be unavailable.

## Evidence reader

Open [Reader.html](Reader.html) with this directory intact. The summaries, tests and passage times work offline.

The optional [navigation test](scripts/dom.cjs) checks the controls with `node scripts/dom.cjs` and jsdom installed. It does not test video decoding.

## Integrate the horizon bar and test both altitude readouts

See [the calibration study](BarCalibration.md) for the order and model assumptions. The standard media test repeats the field checks and integration, then checks the noise and trajectory calculations. With the [Python packages](requirements.txt) installed, run `python3 scripts/test.py --calibration-sources` from `Claims/` to rebuild the geometry and replay 18,021 water matches per scene from the [included Go Fast inputs](BarCalibration.md#go-fast-replay-inputs). This check needs no video. Rebuild the [interactive calibration](BarCalibration.html) with `python3 scripts/calibration_reader.py`.

## Reproduce Zaine’s bar plots and the three-interval fit

Use the same local inputs as the earlier rise studies. Add the [Go Fast WMV](https://www.metabunk.org/attachments/3-gofast-wmv.40583/) as `local/GOFAST.wmv`. Check both [WMV hashes](source/arms-inputs.sha256) and use the [included chart samples](#check-the-two-figure-measurements). Run from the Claims folder.

```sh
shasum -a 256 -c source/arms-inputs.sha256
python3 scripts/arms.py
python3 scripts/arms_plot.py
python3 scripts/three_fit.py
python3 scripts/three_plot.py
python3 scripts/test.py --media
```

The plots use the checked tables in data/. The numerical scripts write new tables under out/. The last command compares the numerical tables. [Horizon bar method](HorizonBars.md) · [Jet and near trajectory method](ThreeIntervals.md)

## Recompute the one-frame timeline

Run `python3 scripts/pivot_plot.py` and `python3 scripts/pivot_movie.py` to render the [four Katana panoramas and pivot traces](Pivot.md). Run `python3 scripts/check_pivot_movie.py out` to check the decoded positions, cutouts and duration. For the tables alone, run `python3 scripts/pivot.py`.

Run `python3 scripts/bank_movie.py` to render the [aircraft symbol and cloud parallax demonstrations](BankRise.md). Check all three encodes with `python3 scripts/check_bank_movie.py out`. Run `python3 scripts/bank_rise.py` and `python3 scripts/cloud_parallax.py` for the displacement and projection tables alone.

Run `python3 scripts/panorama_plot.py` for [Panorama comparison](PanoramaRise.md), the moving aircraft symbol, black shape and direct cloud comparison. It reads both local clips, regenerates seven CSV files and renders both plots in PNG and PDF. For measurements alone run `python3 scripts/panorama_rise.py`.

Run `python3 scripts/timing_plot.py` to make the [graph](data/GimbalTiming.png), PDF and three tables in `out/`. [Timing check](FrameTiming.md#reproduction-and-limits) describes input sampling, the one-frame integration, and the original smoothing window.

## Check the circled path, label 900 and the Coryat curve

See the [frame 900 and Figure 6 checks](BlackLine.md#reproduction) and the [observer-turn test](Coryat.md#reproduction). The media test compares the two label tables and seven geometry tables. The two video renderers run separately. Both create silent 1920 × 1080 MP4 files at 24 frames per second.

## Compare the rise, patch angle and nearby direction of travel

Run `python3 scripts/threeway.py` using the archived measurements. [Three-way comparison](ThreeWay.md#reproduction) explains the projection, time alignment, windows and correlation checks. The media test compares the three numerical tables.

## Fit the entire cloud-relative track

Follow the [level-jet procedure](Straight.md#reproduction) to reproduce the full-clip measurements, ten fits and video. The media test compares the six numerical files. The [plot](data/Straight.png) and [synchronized movie](../Media/README.md#a-straight-level-flight-across-the-clip) ([YouTube](https://www.youtube.com/watch?v=FVHFk8zBqSg)) are rendered separately.

## Test a level or climbing jet

The [late-rise procedure](JetTest.md#reproduction) compares all 58 frames with predicted cloud-relative motion and checks the prediction from earlier frames. The media test verifies all eleven numerical outputs. Run `python3 scripts/jetplot.py` separately for the [frame comparison](data/JetTest.png).

## Rebuild the red-line comparison

See the [red-line comparison](RedLine.md#reproduction) for the additional MP4, commands and measurement choices. The media test checks the [clip hash](source/red-line.sha256) and all four numerical outputs. The separate render command produces the [half-speed replay](RedLine.html) and five comparison stills.

## Check the shape

Run `python3 scripts/shape.py` and `cmp out/shape.csv data/shape.csv` on the saved per-frame measurements. With the local WMV and media dependencies, run `python3 scripts/asymmetry.py` and `cmp out/asymmetry.csv data/asymmetry.csv`. These are also part of the basic and media tests respectively. See [Glare and the outline](Glare.md) for thresholds, limitations and simulation inputs.

The [additional optical measurements](Shape.md#reproduction) include the commands, assumptions, outcomes and limits.

## Repeat the Graves frame comparison

The [register](GravesSources.md) links each passage to its source.

The [source table](data/graves-archive.csv) lists public URLs, optional filenames, byte counts and hashes. The dates and passage times are in the [register](GravesSources.md). These hashes identify particular copies, including downloads whose online content can change. You can check the frame match without collecting every page or transcript.

Use [the AIAA presentation at 18:34](https://www.youtube.com/watch?v=8R34a9_sRKQ&t=1114s) in the same 1280 × 720 framing and the [released WMV](../Studies/Katana/source/GIMBAL.wmv). Copy the WMV to `local/GIMBAL.wmv`. Save a permitted copy of the interval 18:34–18:58 as `AIAA-clip.mp4` in a new `graves` folder under `local`. The script reads the slide 15 seconds into that clip, at 18:49 in the talk. Stream choice and rounding at keyframes can affect the exact scores.

```sh
python3 scripts/graves_frame.py
cmp out/graves-frame.csv data/graves-frame.csv
```

Compare the best score and nearest alternatives in the [measurement notes](Graves.md#repeat-the-frame-match). The script reads the videos directly.

The full `--media` check also compares the archive fingerprints. Only if you have the specific copies listed in the table, place them in the same `graves` folder using the `cache_name` column and run the following commands.

```sh
python3 scripts/graves_sources.py
cmp out/graves-archive.csv data/graves-archive.csv
```
