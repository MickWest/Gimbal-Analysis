**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/verification/STATUS.md.html)**

[Gimbal](../README.md) / [Katana](../Studies/Katana/README.md) / Review

# Katana · Does the measured drop establish a camera tilt?

**Draft · Both endpoint displacements reproduced.** The same 8,179 cloud matches give a difference of **399.50 pixels** between two ways of leveling the pictures. The smaller drop can even change sign under modest changes to the assumed angles. Neither result alone establishes a camera tilt or a target range.

![The two panorama constructions end 441.7 and 42.2 pixels below their respective starting levels.](../Claims/data/TiltPanorama.png)

*Read from right to left and compare the two endpoints. The extra marker at 20 seconds illustrates the [timing question](../Claims/Tilt.md). The review below covers the endpoint comparison.*

**22 December 2026 · Tested commit `f85c0d8c50b23296adef509cd5e144338e5b0096`.** Mick West arranged both checks. Two fresh OpenAI Codex agents (GPT-6) worked in separate clean checkouts without the earlier conversation or each other’s reports. Both saw the expected result and recorded criteria before testing. A third Codex agent coordinated and reran the checks. One human organizer, no human reviewers. The author’s own rerun remains undocumented. This status covers the endpoint comparison only.

## Reproduction from the recording

The reviewer verified the [WMV and annotation hashes](../Studies/Katana/PROVENANCE.md), then decoded 1,031 frames and reran the [pipeline](../Studies/Katana/docs/VERIFY.md#from-the-video). The decoded grayscale hash matched. So did the bytes of the display, match and placement tables. The pipeline found 613 distinct pairs of frames and fitted 207 centers from frame 0 through 1030.

The reviewer read the new [bank plus pitch](../Studies/Katana/results/paths.csv) and [projected](../Studies/Katana/results/orientation_paths.csv) coordinates directly. Subtract the first y from the last, positive down. Multiply by the assumed 0.35° per 428 pixels.

| Leveling rule | Drop in pixels | Conditional angle | Separate fit from matches |
|---|---:|---:|---:|
| Bank plus pitch | 441.701728 | 0.361205° | 441.701534 px |
| Projected aircraft up | 42.199973 | 0.034509° | 42.199890 px |

Both values agreed with the published table within the planned 0.005 px and 0.0005° rounding tolerances. Subtracting one pixel from the last projected position in a copy caused both checks on that position to fail as expected, with the summaries untouched.

The two reviewers separately refitted translations from the same [matches](../Studies/Katana/results/matches.csv) and [display readings](../Studies/Katana/results/display.csv). Each held the angles fixed and repeatedly reduced the weight of large residuals. The two refits agreed to the precision shown. They reused the same recording, annotations and feature selection. Neither provided an independent calibration.

## Challenge to the choice of level

The reviewer would flag a refit difference above 1 px in the endpoint or 0.01 px in the root mean square alignment error. The largest differences across four leveling rules, including bank alone and cloud streaks, were 0.0037 px and 0.000012 px. The reviewer also chose a 0.20° gap as a practical test of whether the choice matters. This threshold has no statistical interpretation.

- **Scale.** At 0.30°, 0.35° and 0.40° over 428 pixels, the gap is 0.280°, 0.327° and 0.373°. Even using the entire 640-pixel frame at 0.35° gives 0.218°. A check for dark margins found a span of 426–428 columns across four brightness thresholds. Its physical field of view remains unknown.
- **Level.** At the nominal scale the gap stayed between 0.318° and 0.335° across the tested patch sets, tracking methods, pitch, bank and common rotation changes. But the projected result alone ranged from −0.024° to +0.093° when varying baseline pitch from 2.6° to 4.6° in 1° steps and bank offset from −0.5° to +0.5° in 0.5° steps. Rotating the whole strip clockwise by 0.574° would erase the nominal projected drop without changing the quality of the alignment.
- **Response.** Retain both conditional numbers. The gap is more robust than the direction of the smaller displacement. The tested settings illustrate sensitivity. They give no probability distribution for the true angles.

## Can the clouds explain both directions of motion?

A cloud that shifts vertically as the aircraft approaches also changes bearing horizontally. The [sign of the vertical effect](../Studies/Katana/docs/Interpretation.md#which-sign-applies-here) alone cannot test a proposed correction. The challenge used the recorded azimuths to calculate both components.

Assume a level observer at 180 m/s along the nose, no wind, a spherical Earth with observer radius 6,378,620 m and successive stationary patches at 2.1° depression. Each patch has the same assumed horizontal distance during its short observation. Positive angles point down and to the right.

| Assumed cloud distance | Cloud shift down | Cloud shift right | Implied camera drop with bank plus pitch | With projected up |
|---|---:|---:|---:|---:|
| 25 km | 0.395° | −5.945° | 0.757° | 0.430° |
| 50 km | 0.174° | −2.972° | 0.535° | 0.208° |
| 100 km | 0.063° | −1.486° | 0.425° | 0.098° |
| 150 km | 0.026° | −0.990° | 0.388° | 0.061° |

At 50 km the vertical correction is about five times the projected drop. Using the displayed bank to predict a coordinated turn, the computed final azimuth differs from the display by 0.37° for projected up. At 25 km it misses by 3.34°. Distance and speed here are trial inputs. The test supplies no estimate of either.

### An exploratory model failed between the endpoints

The reviewer then put all the clouds at one altitude on a sphere. The model starts at 54° left and 2° depression. At each five-frame step it follows a fresh representative patch for that interval and solves for the camera direction that would produce its image motion. Observer speed is adjusted to finish at 7° right. Two leveling rules, four starting cloud distances and three patch offsets (0.05°, 0.10° and 0.15° below center) give 24 cases.

**All 24 fit the final azimuth by construction. All 24 missed intermediate readings.** Even after adding the best constant azimuth offset to each predicted curve, the smallest maximum error was 1.122°. That exceeds a hypothetical nearest-degree rounding allowance of ±0.5°. The offset test did not refit the endpoints. The display readings also enter the leveling rules, so this is a consistency check on reused data.

**Response.** That failure occurs before introducing a target. It challenges this combination of observer motion, display interpretation and cloud geometry. It cannot distinguish a nearby object from a distant jet. A [test of a particular flight path](../Studies/Katana/docs/Interpretation.md#what-would-rule-out-a-distant-jet) needs independent constraints on orientation, cloud depth, motion and timing, then predictions across the recording.

## Repeat the checks

From the repository root use Python 3.11 for the [endpoint and one-pixel tests](endpoints.py). For the [refits and parallax](leveling.py) and [exploratory layer](layer.py), use the [Katana environment](../Studies/Katana/docs/VERIFY.md#from-the-video). The review scripts use the saved numerical inputs and do not require the separate demonstration videos.

```sh
python3 verification/endpoints.py
python3 verification/leveling.py
python3 verification/layer.py
```

For the optional width check, run `python3 verification/leveling.py --width` with FFmpeg installed. On every fourth row from 40 through 436, the check samples all frames, then takes each column’s 95th percentile. At threshold 20, columns 104–531 span 428 pixels.

For the full measurement, run the [pipeline from the WMV](../Studies/Katana/docs/VERIFY.md#from-the-video) in a fresh checkout. Then from the repository root run `python3 verification/endpoints.py Studies/Katana/out`. Compare the two sets of tables before interpreting any difference.

The reruns used macOS arm64, Python 3.11.13, FFmpeg and ffprobe 7.1.1, NumPy 2.4.6, SciPy 1.16.0, opencv-python-headless 5.1.0.95 and Matplotlib 3.10.7. A package cache warning did not affect installation. [Other study checks and remaining uncertainties](../Studies/Katana/verification/STATUS.md)

## Exact task prompts

These are the two assignments as issued. The temporary folder names identify the separate checkouts used for the review. The commands above work from this repository.

<details>
<summary>Reproduction</summary>

> Reproduce the Katana endpoint displacement result at Gimbal-Analysis commit f85c0d8c50b23296adef509cd5e144338e5b0096. Work solely in osa-round1-b643/katana-repeat under the system temporary directory. The clean checkout is study/ and your deliverables belong in report/. Save this exact task message to report/prompt.txt. Use Studies/Katana and start with the included WMV and the published instructions. Check input hashes and versions. Rerun the measurement pipeline on the recording, then recompute both endpoint displacements from the new output without relying on its verdict. State your comparison criterion before testing. Preserve commands, concise numerical evidence, failures, limits and a rerunnable check in report/. Report the result and any discrepancies. Do not change tracked files, consult other reviews or agents, commit, publish or contact anyone.

</details>

<details>
<summary>Challenge</summary>

> Challenge the Katana interpretation at Gimbal-Analysis commit f85c0d8c50b23296adef509cd5e144338e5b0096. Work solely in osa-round1-b643/katana-challenge under the system temporary directory. The clean checkout is study/ and your deliverables belong in report/. Save this exact task message to report/prompt.txt. Start with Studies/Katana. Find the strongest plausible objection to the endpoint comparison or its physical interpretation. Test the angular scale, leveling choices and cloud parallax quantitatively. State what would change the conclusion before testing, distinguish exploratory tests and explain what can and cannot be inferred about camera tilt or range. Preserve a rerunnable calculation, commands, inputs, versions, results, failures and substantive objections in report/. Do not change tracked files, consult other reviews or agents, commit, publish or contact anyone.

</details>
