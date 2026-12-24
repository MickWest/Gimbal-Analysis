**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Pivot.md.html)**

# Where does the image pivot go in the Katana panoramas?

[The image pivot across four panoramas](../Media/README.md#the-image-pivot-across-four-panoramas) · [Compare the paths](data/KatanaPivots.png) · [Every frame](data/pivot.csv) · [Interval changes](data/pivot-intervals.csv) · [Cloud parallax](BankRise.md)

https://github.com/user-attachments/assets/cb86c52e-7899-4ceb-87e6-aacc5b50c515

**The cyan line traces the image pivot. The black cutouts show the actual dark shape.** The two paths separate near the left end. With projected aircraft up, the pivot falls 5.41 pixels between frames 976 and 996 while the dark [centroid](README.md#terms-in-the-tests) falls 0.37. From 996 to 1006 the pivot moves about 4.8 pixels back to the right while the centroid keeps going left.

![Projected-up panorama, aircraft symbol, measured image pivot, and time plot of all three motions](data/Pivot-projected.png)

The top strip reads **right to left**. It covers frames 717–1017, extending slightly earlier than the 723 visible near the right edge of the [red-line example](PanoramaRise.md). There are 31 original cutouts at frames 717, 727, …, 1017 and 301 pivot locations. Copies overlap as the apparent horizontal motion slows. The small white aircraft symbols are drawn at the transformed ring locations. The new red line goes through the ring center at frame 868. The lower chart reads **left to right** and magnifies height. Each series is set to zero at frame 868. All frame numbers here start at 1.

## How the panoramas differ

The Katana calculation changes the rotation applied to each picture and then aligns the clouds again. Rotating a finished panorama as one piece preserves the shape of its path. Changing the individual pictures can change both the bend and the end-to-end slope.

| Leveling choice | Full recording, net drop | Pivot rise 717–1017 | Pivot rise 868–925 | Black centroid rise 868–925 | Symbol rise 868–925 |
|---|---:|---:|---:|---:|---:|
| [Bank plus pitch](data/Pivot-additive.png) | 0.361° | 5.66 px | 3.10 px | 2.76 px | 7.71 px |
| [Projected aircraft up](data/Pivot-projected.png) | 0.035° | 9.41 px | 2.94 px | 2.59 px | 7.47 px |
| [Cloud streaks](data/Pivot-streak.png) | 0.069° | 7.58 px | 6.88 px | 6.61 px | 13.06 px |
| [Display bank only](data/Pivot-bank.png) | 0.229° | 10.66 px | 3.34 px | 3.00 px | 7.78 px |

![The four pivot traces compared on identical axes](data/KatanaPivots.png)

**The large disagreement is mostly earlier.** The bank-plus-pitch method retains the full bank contribution when looking to the side. Projecting aircraft up into the camera image reduces it. When the camera looks nearly ahead during frames 868–925, the two rotations in these tables differ by at most 0.18°. Their pivot rises differ by 0.16 pixel. The net drops cover all 1,031 frames, assuming 0.35° per 428 pixels. They are separate from the short upward movements measured in the strips.

**Cloud streaks give a larger local rise.** This method rotates the frame to level visible bands. A band can slope, change orientation or come from a different depth. Katana reports larger cloud-match [RMS](README.md#terms-in-the-tests) error for this choice (2.59 px versus 1.48 for bank plus pitch and 1.46 for projected up). These residuals measure the fit of the cloud patches. They cannot serve as error bars for the rise. None of the four rules supplies a measured Earth horizon. The clips use matched texture rather than the changing top edge of a bank of clouds.

**The rise is already under way by frame 900.** Relative to 868, the pivot is up 2.42 pixels with bank plus pitch and 2.35 with projected up at 900. In both reconstructions it also has earlier upward and downward stretches. The shape of the pivot curve alone cannot date a physical climb, identify a range or establish a 3D reversal.

## Inspect the cutouts

| Leveling | Only the dark shape on the cloud mosaic | Add a dot for every pivot | Include symbols and graph |
|---|---|---|---|
| Bank plus pitch | [Cutouts](data/Objects-additive.png) | [Trace](data/Trace-additive.png) | [Graph](data/Pivot-additive.png) |
| Projected aircraft up | [Cutouts](data/Objects-projected.png) | [Trace](data/Trace-projected.png) | [Graph](data/Pivot-projected.png) |
| Cloud streaks | [Cutouts](data/Objects-streak.png) | [Trace](data/Trace-streak.png) | [Graph](data/Pivot-streak.png) |
| Display bank only | [Cutouts](data/Objects-bank.png) | [Trace](data/Trace-bank.png) | [Graph](data/Pivot-bank.png) |

The [movie](../Media/README.md#the-image-pivot-across-four-panoramas) shows each original cutout moving along the registered strip at half speed. A copy remains behind it every ten frames. The cyan and gold markers follow the pivot and the dark centroid, respectively. The figures at right give each point's height change from its own frame 868 position. The movie pauses at the 90% angle crossing at frame 925 and the later separation at frame 996. The shape continues to rotate beyond 925. The centroid is a brightness-based position and can move as the shape changes.

## How the points were obtained

1. Read the original [WMV](../Studies/Katana/source/GIMBAL.wmv), [bank readings](data/display.csv), [cloud pairs](data/matches.csv), [orientation paths](data/orientation_paths.csv) and [cloud directions](data/streaks.csv). These inputs match the [Katana study](../Studies/Katana/README.md) byte for byte. See the [cloud streaks](../Studies/Katana/docs/CloudStreaks.md), [calculation](../Studies/Katana/scripts/three_methods.py) and [results](../Studies/Katana/results/streaks.json). Katana's numerical frame 0 is frame 1 here. The full-clip free fit has no external vertical and is omitted from the height comparison.
2. Use Katana's fixed orientations for bank plus pitch, projected up and cloud streaks at its 207 anchors. The aircraft models use pitch 3.6° divided by cosine of bank, with −2° elevation for the projection. Add the [bank-only control](BankRise.md). Fit translations to the same 8,179 cloud pairs using the original robust loss. Check all three Katana vertical traces to 0.005 native pixel. The anchor comparisons at frames 821–941 reproduce 4.33 and 4.41 px of pivot rise for the two main aircraft rules.
3. For each intermediate picture, use the measured smoothed bank, or linearly interpolate the chosen Katana angle between anchors. Level about **(317.5, 241.5)**. Match a 142 × 64 cloud patch to both adjacent anchors by [normalized correlation](README.md#terms-in-the-tests), refine the peaks by quadratic interpolation and combine the two positions with linearly decreasing weight toward the more distant anchor. Every plotted frame contributes actual cloud pixels. The rotations and anchors are shared. The data columns `corr_before`, `corr_after` and `anchor_gap` report this check. At anchors the entries 1, 1, 0 denote a fixed point. The median two-position discrepancy in the projected case is 1.63 pixels in two dimensions over the intervening frames. The extra decimal places allow reproduction. The accuracy is lower.
4. Use the [measured black centroid](data/straight-centroids.csv) for every picture. Transform it and the aircraft symbol by the same rotation and translation as the pivot. All coordinates in the table are relative to the pivot at 868, with x right and up positive. Subtract each series' own initial height to obtain changes. Keep the time ordering, including the brief rightward motion.
5. For the background only, mask the display edges, symbol, gate and target regions, align every third picture and take the median of available grayscale samples. For each object stamp use the largest connected dark region at gray ≤20 in the central crop, plus one pixel of rim. Preserve source intensities and the measured orientation after leveling. Where copies touch, keep the darker pixel. The equal-axis strip has 5× enlargement. The template mask and level references were fixed independently of a jet model.

### Why the previous animation says 3.40 pixels

The [rotation and parallax movie](../Media/README.md#bank-and-the-apparent-rise-of-the-aircraft-symbol) retains its earlier method of linearly interpolating translations between cloud anchors. This gives 3.395 px for bank only and 2.987 px for projected up. The extra between-anchor matches in this panorama give 3.344 and 2.937 px. Both versions are in the [interval table](data/pivot-intervals.csv). The same 2.547 px level-jet example would cover 76% of this new bank-only pivot change, compared with 75% in the animation. All four reconstructions use the same underlying video. Agreement is a sensitivity check.

https://github.com/user-attachments/assets/994a58a4-3a1c-47df-90f0-4ef2e0b37c7d

## Reproduce

From the Claims folder with the [local files and dependencies](Reproduce.md), run

```sh
python3 scripts/pivot_plot.py
python3 scripts/pivot_movie.py
python3 scripts/check_pivot_movie.py out
```

[Measure only](scripts/pivot.py) · [Render stills](scripts/pivot_plot.py) · [Render movie](scripts/pivot_movie.py) · [Verify positions and timing](scripts/check_pivot_movie.py). Generated files go into `out/`. The media test reruns all four fits, compares both tables and checks the saved figures and movie.
