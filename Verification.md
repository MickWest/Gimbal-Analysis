[Gimbal](README.md) / Verification

# Check a result or challenge a claim

Start with a sentence you can test. Record the Git commit or save the exact page with its date. A video time, a picture number and a model label can refer to different instants. Include the convention you used. [How the clocks differ](Evidence.md#one-recording)

The [full review](verification/FullReview.md) lists 25 problems found in this repository and how each was answered. The [Katana endpoint review](verification/STATUS.md) includes the reproduction from the recording, a challenge to the leveling rules and a cloud model that failed between the endpoints.

The [two-stop review](verification/TwoStops.md) tests Peings’s proposed sequence on a different path. The short checks [recount the matches](tests/test_paired.py). For a full recalculation, use `python3 timing/scripts/paired.py --check` in `Studies/Reconstruction` with the [study environment](Studies/Reconstruction/timing/docs/TwoStopsMethods.md#repeat-offline).

## Check Figure 7 by hand

Open the [modeled speeds](Studies/Reconstruction/timing/results/model.csv). The point labeled 891 averages ten speeds. The first covers 881–891 and the last covers 971–981. The center of the full window is (881 + 981) / 2 = **931**. Compare both labels with the [measured image angle](Studies/Rotation/results/axis.csv). Changing the timestamp leaves the speeds themselves unchanged. The window overlaps the rotation. Identifying a reversal on radar would require a synchronized track.

## Run the short checks

From this repository’s root, use Python 3.11 and Git. Read the [checker](tools/verify.py) first. The commands below work without a network connection or additional Python packages.

```sh
python3 tools/verify.py --recompute
python3 -m unittest discover -s tests
python3 Studies/Katana/scripts/check.py
python3 Studies/Reconstruction/scripts/check_alignment.py
```

The first command recalculates the 45 path comparisons and ten claim results in the studies’ `out/` folders using only the bundled files. It checks the reader links, the files listed in [studies.json](studies.json), shared measurements, the media inventory and the numerical checksums. The [comparison tests](tests/test_measurements.py) recompute the Figure 7 window, the slide 10 frame match from the saved scores and the IB6830 transmission ranges without importing the study programs. This can catch an error in a summary. The tests share the original measurements. Other tests cover the [date](Date.md#reproduce-the-checks) and [GoFast](GoFast.md#reproduce-the-checks) comparisons. The last two commands check the saved geometry and two registrations of the video against the paper’s frame numbers. These checks cannot establish range or identify the source.

[The GitHub workflow](.github/workflows/verify.yml) runs the short checks, tests the reader and builds the site on pushes and pull requests. Starting it manually also repeats the Katana and Rotation measurements from the WMV on an x86 and an ARM computer. Look for a completed run at the revision you are checking.

## Repeat the measurements

Each study has its own Python environment. Change to the folder in the table **before** following its commands. Run executable code only after review, preferably in a disposable copy.

| Question | Working directory | Instructions |
|---|---|---|
| Which way is level? | `Studies/Katana` | [Decode the recording and fit the panorama](Studies/Katana/docs/VERIFY.md) |
| How does the image turn? | `Studies/Rotation` | [Measure it nine ways](Studies/Rotation/docs/Method.md#repeat) |
| Does the timing agree? | `Studies/Reconstruction` | [Run the model, compare the clocks and check the survey](Studies/Reconstruction/docs/Verify.md) |
| What supports a nearby maneuver? | `Claims` | [Test the saved measurements and verify the reader](Claims/Reproduce.md) |

## Restore the media for full checks

**Watch all 19 demonstration videos** (11 on GitHub and 8 on YouTube). The Navy WMV is included here. Original files are not yet available through GitHub Releases. The five survey archives are still pending.

To check the [viewing links](Media/README.md) without signing in, run `python3 tools/media.py check --viewing`. It compares each GitHub attachment with its saved byte count and SHA-256 hash. For YouTube it checks the video ID and title through oEmbed. This does not test playback or compare the encoded frames.

**The short checks above work with the repository alone.** The steps below require all 19 demonstration videos and five survey archives. Check [file availability](Media/README.md) first. Run the restore command only if you have the original files. A viewing copy can have different frames or timing.

```sh
python3 tools/media.py check
python3 tools/media.py restore --cache /path/to/assets
python3 tools/verify.py --full
```

The restore command checks the files against their hashes and places them where the studies expect them. The full check runs the same calculations as `--recompute` and requires all 24 media files to match their recorded hashes. It does not remeasure third-party recordings.

The [seven-table comparison](Claims/Reproduce.md#from-the-recordings-and-authors-code) uses the included WMV, two external model files and the linked IB6830 code. You can run it without restoring any media. Repeating the presentation measurements requires additional recordings.

## Check the saved study files

From `Claims/`, run `python3 scripts/test.py` to repeat the ten saved calculations and check the [figure samples](Claims/Reproduce.md#check-the-two-figure-measurements). With the [study packages](Claims/requirements.txt) installed, add `--calibration-sources` to rerun the [GoFast comparison](Claims/BarCalibration.md#go-fast-replay-inputs) from the included geometry and water matches. These checks need no downloads after setup.

From `Studies/Reconstruction/`, run `python3 scripts/compare.py` to check the 343 bundled survey files and score all 45 pairs. Use `--full` to require all five survey videos and five archives too. The [survey guide](Studies/Reconstruction/survey/REPRODUCE.md) separates checks of the saved scores and refined scenes from checks of the archived records.

The [Katana file checks](Studies/Katana/verification/STATUS.md) cover four lists. Only the cloud motion list requires restored videos. A hash match identifies the input. An independent check also tests the calculation or repeats the measurement.

## Report a correction

Start with your question or objection in plain language. A proposed solution is optional. Keep private information out of public issues. When issues are unavailable, use the contact details on [Mick West’s website](https://mickwest.com/). See the [challenges and answers](README.md#challenges-and-answers) and the [response procedure](Responses.md).

Open one issue in this repository for a result that affects several studies. Give the [claim or passage](README.md), version, affected rows or frames, expected result, observed result and a way to repeat your test. Link the other affected studies in the same issue. A challenge can be a question in plain language. An error in another project’s code also belongs with its authors, as in the [Figure 7 report](https://github.com/ypeings/Gimbal-UAP/issues/1).

[Challenge a claim](.github/ISSUE_TEMPLATE/challenge.md) · [Report a replication](.github/ISSUE_TEMPLATE/replication.md) · [Propose a test](.github/ISSUE_TEMPLATE/improvement.md)
