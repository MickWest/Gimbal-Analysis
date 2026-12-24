**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/Inputs.md.html)**

[Survey](README.md) / [Methods](METHODS.md) / [Reproduction](REPRODUCE.md)

# Which inputs go into the survey?

| To check | Use |
|---|---|
| What the video and instruments can show | [Observation audit](OBSERVATIONS.md) and [source descriptions](SOURCES.md) |
| Cloud matches, display readings and air data | [Numerical observations](code/data/) and [source hashes](code/data/provenance.json) |
| Camera and flight model | [Engine](code/engine/) and [fit configuration](code/fit_survey.py) |
| Grid and individual fits | [Survey outputs](results/survey/) including [all 450 rows](results/survey/Results.csv) |
| Full records, including poor fits | [Archive inventory](results/survey/RecordManifest.json) and [unpacker](scripts/unpack_records.py) |
| How to interpret the errors | [Statistical methods](results/statistics/AuditMethods.md) |

The [media catalog](../../../Media/README.md) identifies the five ZIPs and the viewing copies.
Paths in the [video checks](results/checks/MediaChecks.json) and
[cloud illustration records](results/checks/MediaProvenance.json) start in this survey folder.
The sampling control filenames and hashes identify upstream records that are outside this distribution.

From `Studies/Reconstruction/survey/`, run `python3 scripts/check_files.py` with Python 3.11. It checks the 343 bundled files against the [inventory](PublicationManifest.json) and verifies every separate file present. Add `--full` to require all 353 files. [Reproducing the fits](REPRODUCE.md) also tests the calculations.
