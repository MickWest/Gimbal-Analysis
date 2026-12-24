**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/REPRODUCE.md.html)**

# Reproduce the calculations

Work from `Studies/Reconstruction/survey/`. Start with `python3 scripts/check_files.py` to check the bundled files offline. The repository includes the [report](report.md), all 450 scores and all 18 refined scenes.

You can [evaluate a saved scene](#evaluate-one-saved-model), [run the search](#repeat-the-broad-search) or [render a cloud example](#render-a-three-dimensional-cloud-example) with the supplied data. The detailed records of the original 450 fits are in five [separate archives](../../../Media/README.md). Check their availability before attempting the archive steps below.

![The recorded frame next to three earlier renderings with different target paths.](figures/CloudExamples.png)

*Example output from the earlier three-scene comparison. Only the first panel is the recorded scene. The cloud generator illustrates the motion without reproducing each cloud.*

## Requirements

Use Python 3.11 with NumPy, SciPy, OpenCV and Matplotlib. Video generation also requires `ffmpeg`. Package installation needs access to your package source. The calculations run offline.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r code/requirements.txt
```

The files in `code/data/` are the numerical observations and declared historical settings used by the model. Their logical source names and source hashes are in `code/data/provenance.json`; the publication manifest hashes the exact exported bytes. The source viewing video is a compressed presentation copy, not the input for fitting these supplied measurements. Re-running the original feature extractor from original recording bytes is outside this package's current scope.

## Inspect the complete records

The main scores are directly readable as [CSV](results/survey/Results.csv) or [JSON](results/survey/Results.json). All 450 configurations, including poor or unfinished fits, are retained. Five archives hold their individual parameters, both starts, projected endpoints and derived paths. Only run the next three commands if you have restored all five ZIPs to `results/survey/`. The videos are optional.

```sh
python3 scripts/unpack_records.py
python3 code/audit_survey.py --survey results/survey --out generated/audit
python3 code/joint_audit.py --survey results/survey --joint results/joint --code code --out generated/joint-audit
```

The unpacker checks each archive member against `results/survey/RecordManifest.json`, rejects unexpected paths and refuses to overwrite different existing records. The auditor independently reconstructs tracks and projections, checks geometric admissibility and selection, and recalculates descriptive statistics. The extracted `results/survey/cells/` directory is reproducible from the archives and is not an extra publication input.

## Evaluate one saved model

This recomputes its camera, aircraft path, target path and cloud endpoint error. It compares those arrays with the saved arrays. This evaluates the result; it does not rerun the historical optimization.

```sh
python3 code/fit_scene.py \
  --evaluate-scene results/joint/cells/joint_r32_turn/Scene.json \
  --out generated/evaluation
```

The evaluation should reproduce the saved arrays to numerical precision. Small differences can depend on numerical-library versions. A model that evaluates reproducibly can still be physically wrong; the [observation audit](OBSERVATIONS.md) explains the missing constraints.

## Repeat the broad search

Use a separate output directory so that the supplied results remain untouched. The complete protocol has 450 configurations and two starts per configuration. A full run can take substantial CPU time.

```sh
export GIMBAL_SURVEY_OUTPUT="$PWD/generated/survey"
python3 code/fit_survey.py --make-protocol --starts 2 --iterations 60 --nuisance-settings 3
python3 code/fit_survey.py --run --stage nominal_full_factorial --workers 4
python3 code/fit_survey.py --run --stage nuisance_latin_hypercube --workers 4
python3 code/fit_survey.py --run --stage zero_wind_matched --workers 4
python3 code/fit_survey.py --summarize
```

Each worker is a separate process because optical calibration is loaded when numerical modules are imported. The code rejects changing field of view inside an already initialized process. The documented random seed controls the environmental settings. The two starts are deterministic. Optimizer stopping can vary with library versions and platform arithmetic; the saved run is the record for the published numbers.

For a short plumbing check, create a separate protocol with `--starts 1 --iterations 2 --nuisance-settings 0` and run one `--cell nominal_r8_turn_vector`. Such a deliberately truncated result checks execution only. It is not a scientific fit.

## Repeat the joint refinement

For the original search, unpack the five archives before running this command. For a fresh search use `--survey generated/survey` after the broad search finishes.

```sh
python3 code/joint_refinement.py \
  --survey results/survey --out generated/joint \
  --select --run --workers 4
```

This selects the declared 18 seeds from the exact 450-cell protocol, then performs three passes with a 100-evaluation budget per pass. The selection file records the source cell and seed hash. Every pass, surrogate target and exact full-graph score is preserved. All cloud data enter this refinement; there is no held-out cloud validation.

## Regenerate result figures

The command below uses the records from the five archives. For your own search, replace `results/survey/` with `generated/survey/` in both input paths.

```sh
python3 code/build_assets.py --results results/survey/Results.csv \
  --cells results/survey/cells --source-katana code/data/source_katana.json \
  --matches code/data/cloud_matches.json --out generated/figures --expected 450 --video
```

This regenerates the broad-survey plots and nominal path animation from the supplied records. The image examples and earlier cloud videos are separately identified illustrations with their own source hashes.

## Render a three-dimensional cloud example

The earlier illustration scenes each have a shared physical cloud field. The default renderer shows model cloud radiance; it does not copy the target's measured silhouette or HUD.

```sh
python3 code/render_scene.py \
  --scene results/illustrations/turning/Scene.json \
  --cloud-field results/illustrations/turning/cloud_field.json \
  --out generated/render --stride 5
```

Omit `--stride 5` for all exposures. `--target-marker` adds a geometric marker, not a predicted thermal signature. The earlier comparison videos also include source panels and empirical target/display overlays, so their displayed pixels are not the default renderer output. All such differences are identified in the report.

## Which files belong to the survey?

[The input guide](Inputs.md) identifies the measurements and archives. [The manifest](PublicationManifest.json) gives their sizes and SHA-256 hashes. The [comparison check](../docs/Verify.md) verifies all 343 bundled entries before scoring the pairs. With `--full` it also requires all ten separate files.
