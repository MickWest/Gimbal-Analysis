**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/verification/geometry/)**

# G1 · Separate calculation from two exports

19 December 2026 · K1 and K2 · Agreement for the arithmetic on the three main paths · [Inputs, code and output fingerprints](files.sha256)

## Scope and independence

The [second implementation](recheck.py) uses the matched points and placements from two CSVs. It computes chord length, maximum absolute distance to the chord and its frame, net vertical displacement, conditional angle and RMS point separation. The coordinate convention, center and angular scale are shared inputs.

![The three paths have different distances from the line joining their ends and different vertical displacements.](../../figures/katana.png)

*The left plot measures the bend relative to the line joining each path’s endpoints. The right plot shows the two paths with an assumed vertical, measured from their starting heights. The two quantities can change independently.*

Inspect `read_paths` to see which columns enter the calculation. It uses only the method, frame, center and rotation from the path table and never reads `summary.json`. Derived columns were present alongside the input data. This checks the arithmetic with an alternative implementation and does not establish that the inputs are correct.

## Repeat

From the study folder, on macOS arm64 with CPython 3.11.13, standard library only. This repeat used the paths below.

```sh
python3 verification/snapshot.py check verification/geometry/files.sha256
python3 verification/geometry/recheck.py results/paths.csv results/matches.csv
```

Compare the [saved output](output.txt) with [the reference](../../results/summary.json). For each path use the absolute value of `bow_px`. The sign convention is outside this test. The comparison uses the table check’s 1e−7 absolute arithmetic tolerance. The program prints the values for comparison.

| Path | Chord px | Maximum distance px | Frame | End y px | RMS px |
|---|---:|---:|---:|---:|---:|
| images | 4230.009659 | 141.933436 | 395 | −648.960740 | 1.377336 |
| bank | 4193.218442 | 89.318244 | 435 | +280.232291 | 1.471653 |
| pitch3.6 | 4181.953047 | 115.832805 | 435 | +441.701728 | 1.482806 |

The full-precision results agree. A 3–4–5 chord and a 90° turn with known residuals exercised the distance and rotation code. The two corrected angles were 0.229162° and 0.361205° to six decimals. No conversion to a vertical angle applies to the cloud-only fit.

The check inherits all 8,179 correspondences and the published placements. It cannot test the image choices, leveling, fitted poses, calibration, camera elevation or distance. [Current coverage](../STATUS.md).
