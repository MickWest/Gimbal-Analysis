**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/BarEffect.md.html)**

# How much would vertical motion of the filming jet matter?

[Zaine’s charts and display reference](HorizonBars.md) · [Three-interval fits](ThreeIntervals.md) · [Model output](data/bar-sensitivity.csv) · [Scale checks](data/bar-scale.csv)

**The blue curve could explain part of the apparent rise without any target climb.** A descending observer sees an object in front of a cloud layer rise against it. A climbing observer sees the opposite. A nearer object responds more. The blue curve gives a possible shape for the observer’s flight path, with no verified conversion into feet.

![Measured bar separation, a hypothetical three-foot descent and relative image motion at two ranges](data/BarEffect.png)

## Separate the measurement from the example

The [measured offset](data/BarOffset.png), shown in blue on Zaine’s original graph, is the signed perpendicular gap from the central circle to the bar. If zero corresponds to level flight and gap is proportional to downward flight-path angle, integrate the gap times horizontal distance to get an altitude profile up to scale. The lowest point then falls near frame 917, where the gap crosses zero. This is an inference about the filming airplane. Sensor tilt, nose pitch and the target’s height remain separate quantities. The red curve is bank. A crossing of the red and blue traces depends on the arbitrary scales on their two axes.

For illustration, set the drop from frame 811 to that low point to 3 ft. This imposes changes of −2.00, −0.97 and +0.85 ft across the three windows. All other scene assumptions, including camera settings and the moving cloud layer, are held fixed. The modeled observer stays at the reference height at 868. The table gives **extra upward motion of the target against the cloud patch** caused by the observer's movement, with the two target trajectories held fixed.

| Frames | Observer change | 25.45 [NM](README.md#terms-in-the-tests) level jet | 7.48 NM physical track |
|---|---:|---:|---:|
| 811–868 | −2.00 ft | +0.52 px | +2.67 px |
| 868–925 | −0.97 ft | +0.25 px | +1.35 px |
| 925–982 | +0.85 ft | −0.22 px | −1.19 px |

The direct cloud measurement in the middle window was +2.55 px. The table gives the change to a model prediction, not an additional observed signal. The observer is still descending for most of that window in the example. The apparent lift due to that descent is slowing. By construction it is biggest in the preceding window. Timing alone does not require a new target climb around frame 900.

## Does either trajectory improve?

We reran the same endpoint fits at each assumed descent, holding the camera settings fixed. Each entry is the worst two-dimensional displacement error across the three windows after refitting only the target parameters. The last column gives the height change at the peak of the rise-and-return jet profile.

| Assumed observer drop | Level jet | Nearly level jet | Refitted near, constant climb and varying horizontal acceleration | Jet peak |
|---|---:|---:|---:|---:|
| 0 ft | 2.59 px | 1.84 px | 1.58 px | 5.60 ft |
| 1 ft | 2.51 px | 1.85 px | 2.23 px | 5.29 ft |
| 2 ft | 2.45 px | 1.85 px | 2.88 px | 4.98 ft |
| 3 ft | 2.38 px | 1.86 px | 3.53 px | 4.67 ft |

The level jet benefits slightly from added early rise and reduced late rise. The refitted near trajectory already overshoots early and undershoots late with a level observer. Extra parallax aggravates both errors. A different near vertical profile could absorb those changes. Refitting to every frame instead gives 2D [RMS](README.md#terms-in-the-tests) errors of 1.95 px, 1.88 px and 2.77 px respectively in the 3 ft example, versus 2.02, 1.90 and 2.16 with a level observer. All reference the original direct patch and projected aircraft up. No odds or range determination follow from these conditional fits.

**Holding a target path fixed differs from holding sightlines fixed.** The near physical control places the previous range along each local ray and keeps the resulting positions fixed when the observer moves. If instead the rays are kept fixed, the implicit target moves along with the observer and only the cloud projection changes. That calculation gives −0.18 px in the middle window, independent of target range. A reconstructed path derived from the same rays cannot serve as independent corroboration.

## Limits and reproduction

The displayed altitude stays at 25,010 ft from frame 531 through 1031. In the illustrative 3 ft example, the integrated height span over this longer period is 8.58 ft. If one ideal ten-foot display bin captured instantaneous geometric height with the assumed zero and gain throughout, the local drop could be at most about 3.5 ft. This is only a consistency check. The earlier display steps upward from 25,000 to 25,010 at 530–531 while the bar gap is still positive. Those readouts cannot establish a constant scale or zero. The same shape from raw samples gives similar interval fractions. Changing the assumed circle center shifts the inferred low point by three frames.

Run [the numerical comparison](scripts/bar_parallax.py) with `python3 scripts/bar_parallax.py` from this repository. Compare both out/bar-*.csv files with data/. The script checks that the zero-motion case reproduces the original endpoint and per-frame errors. The [plot](scripts/bar_effect_plot.py) uses the checked tables and renders with `python3 scripts/bar_effect_plot.py`. The CSV contains the original frozen paths, reoptimized endpoint fits and independent all-frame fits. Jet parameters are range, horizontal airspeed, heading and optional rise in feet. Near parameters are signed ground speed, acceleration, vertical speed and rate of change of acceleration as in the [three-interval analysis](ThreeIntervals.md).
