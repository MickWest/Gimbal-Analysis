**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/work/cloud-motion/Texture.md.html)**

[Gimbal Katana](../../README.md) / [Rotation](../../docs/Rotation.md)

# Could motion blur explain the cloud streaks?

In the first few seconds the streaks almost follow the motion. For the 19 samples at frames 5, 10, …, 95, they average **17.28°** clockwise from image right. The cloud patches move at **17.94°** on average, traveling 6.31 pixels per frame. Bank plus pitch predicts **28.49°** for a horizontal layer. Could blur pull that prediction down to 17°?

![Enlarged frame 50 cloud texture before and after marking two dark bands.](../../figures/cloud-50.png)

*The arrows identify bands in one recorded picture. The experiment below starts with textures like this and adds a known amount of blur.*

The test turns each cloud texture to the angle predicted for that frame, then simulates uniform motion blur along its measured direction of travel. The table gives mean recovered directions. The last column adds about two frames’ worth of travel as a stress test. The actual exposure is unknown.

| Texture and planted direction | No added blur | 6 px | 12.6 px |
| --- | ---: | ---: | ---: |
| Recorded clouds, bank plus pitch | 28.47° | 28.02° | 27.16° |
| Recorded clouds, projected aircraft up (mean 18.94°) | 18.93° | 18.82° | 18.58° |
| Strongly elongated synthetic texture, bank plus pitch | 28.85° | 28.30° | 26.70° |
| Weakly elongated synthetic texture, bank plus pitch | 29.44° | 26.94° | 22.67° |

With bank plus pitch the largest added blur shifted the recorded textures by **1.31°** on average against an **11.22°** gap. Across the wider sample of 99 frames from 5 through 495, it shifted them by 1.13°. Extra blur alone fell short in these tests.

The original pixels already contain any camera blur, processing and compression. Rotating them also turns those effects. The weak synthetic texture moved considerably farther, although its directional coherence rose only from 0.23 to 0.38 on a scale from zero to one. The recorded streaks averaged 0.73. The original unblurred texture is unknown, so this experiment cannot exclude a contribution from blur or establish that the streaks mark a horizon.

## What if the clouds slope?

For all 207 samples, take the observed streak angle minus each predicted direction. Give each rule the same freedom to describe a cloud angle that stays fixed or changes linearly with signed azimuth. The entries are RMS angular differences.

| Rule | Assume level | Fit an offset | Fit offset and trend | Fitted trend per degree of azimuth |
| --- | ---: | ---: | ---: | ---: |
| Bank plus pitch | 5.36° | 4.07° | 2.38° | +0.181° |
| Projected aircraft up | 2.25° | 2.17° | 2.17° | −0.002° |

A free trend narrows the difference to **0.22° RMS**. Bank plus pitch needs an apparent cloud angle that changes by about **11°** across the 61° sweep. Fitting a line to these same frames gives no physical explanation for that change. Neighboring frames share cloud detail, and the results describe this recording.

## Directions on the panoramas

The [illustration](../../figures/streak-panorama.png) uses the same WMV pictures and [8,179 matches](../../results/matches.csv) for both strips. The [plotting script](../../scripts/streak_panorama.py) measures the bands in each original picture before stitching. It applies the picture’s rotation to the measured direction and places the center of the measurement window at its matching location in the panorama. Both axes have the same scale. Positive angles in the figure rise toward the right, so their signs reverse the clockwise convention of the table above.

**Short lines.** To compare the same frames on both strips, average the two horizontal positions of each window center. Divide that span into nine equal widths. In each section, draw a line at the mean position and mean angle of its samples in each panorama. The line indicates direction across a region. Its length is fixed. The first section on the right includes frames 0–70 and the last on the left includes 770–1030.

**Fits.** Fit a straight line to the [207 individual angles](../../results/streaks.csv) as a function of signed azimuth. Give each sampled frame equal weight. Multiply the absolute value of the [unrounded slope](../../results/texture_controls.json) by 61°. This gives **11.012°** for bank plus pitch and **0.116°** for projected aircraft up. Changing the number of sections above would leave these fits unchanged.

After [setup](../../docs/VERIFY.md#from-the-video), run `python3 scripts/streak_panorama.py` from `Studies/Katana`. It checks the individual directions, [frame placements](../../results/orientation_paths.csv) and both fits before writing `out/streak-panorama.png`.

## Tracked motion on the panoramas

The [overlay](../../figures/motion-panorama.png) uses the same nine sections and pictures as the streaks. The [script](../../scripts/motion_panorama.py) reads the [retained feature positions](../../results/local_tracks.csv). For each picture it follows patches from five frames earlier to five frames later, shortening the interval at either end. It rotates each endpoint about the registration center using **that endpoint’s frame**. It leaves out the shifts used to assemble the panorama, since those shifts would largely cancel the motion we want to show.

**Arrows.** Fit the [shift and turn](NOTES.md#a-translation-and-a-turn) of the features and evaluate the displacement at the center of the streak window. Divide by the actual interval in frames. Average the horizontal and vertical velocities separately within each section. The turquoise arrow points along that mean vector. The arrow and the yellow line have a small vertical separation for readability. Their lengths are fixed.

**Plots.** For each of the 207 samples, compare the velocity direction with the streak angle modulo 180°. Take the median of the absolute differences before grouping into sections. The short [reversal](../../docs/CloudStreaks.md#how-do-the-directions-compare-in-the-original-frames) matters here. At frame 1000, for example, the bank plus pitch velocity is about 0.57 pixels left and 0.58 down per frame. That line rises 45.4° to the right. The three triangles in each plot mark frames 1005, 1000 and 975 from left to right. Their angles are printed above the plot.

**Sensitivity.** Applying the streak study’s linear fit against azimuth to the motion angles gives a signed change of −9.37° with bank plus pitch and +1.82° with Jet Up. Leaving out just the three steepest readings changes those figures to −12.68° and −1.37°. This is a check on the effect of slow and reversing motion. The overlay retains all 207 samples.

Run `python3 scripts/motion_panorama.py` from `Studies/Katana` after [setup](../../docs/VERIFY.md#from-the-video). The script verifies both components of motion against the [two-panel movie data](../../results/leveled-motion.csv), prints the section angles and writes `out/motion-panorama.png`.

## Reproduce the controls

After [setup](../../docs/VERIFY.md#from-the-video), run `python3 scripts/texture_controls.py` from the study folder. Use `--fresh` after `python3 scripts/reproduce.py` to read the rebuilt tables. Both modes decode the recording and compare `out/texture_controls.json` with the [reference results](../../results/texture_controls.json).

The [script](../../scripts/texture_controls.py) uses the [ten-frame template matches](../../scripts/motion_check.py) evaluated at the cloud-region center. For recorded textures it measures the angle on a 269 × 56 pixel interior of the 321 × 108 cloud crop, then rotates that footprint with the texture to avoid display symbols and edge effects. The gradient calculation uses the same 2.5 px Gaussian smoothing as the [streak estimator](../../scripts/orientation.py). The no-blur result checks recovery of a relative turn. Synthetic fields start with seeded Gaussian noise smoothed horizontally and vertically with widths of 8 and 2.5 px or 5 and 3.5 px. Their planted direction uses the filter axis, so each finite sample can deviate from it.
