[Gimbal Katana](../../README.md) / [Rotation](../../docs/Rotation.md)

# Could motion blur explain the cloud streaks?

In the first few seconds the streaks almost follow the motion. For the 19 samples at frames 5, 10, …, 95, they average **17.28°** clockwise from image right. The cloud patches move at **17.94°** on average, traveling 6.31 pixels per frame. Bank plus pitch predicts **28.49°** for a horizontal layer. Could blur pull that prediction down to 17°?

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

## Reproduce the controls

After [setup](../../docs/VERIFY.md#from-the-video), run `python3 scripts/texture_controls.py` from the study folder. Use `--fresh` after `python3 scripts/reproduce.py` to read the rebuilt tables. Both modes decode the recording and compare `out/texture_controls.json` with the [reference results](../../results/texture_controls.json).

The [script](../../scripts/texture_controls.py) uses the [ten-frame template matches](../../scripts/motion_check.py) evaluated at the cloud-region center. For recorded textures it measures the angle on a 269 × 56 pixel interior of the 321 × 108 cloud crop, then rotates that footprint with the texture to avoid display symbols and edge effects. The gradient calculation uses the same 2.5 px Gaussian smoothing as the [streak estimator](../../scripts/orientation.py). The no-blur result checks recovery of a relative turn. Synthetic fields start with seeded Gaussian noise smoothed horizontally and vertically with widths of 8 and 2.5 px or 5 and 3.5 px. Their planted direction uses the filter axis, so each finite sample can deviate from it.
