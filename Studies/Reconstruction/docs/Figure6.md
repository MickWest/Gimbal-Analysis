**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/docs/Figure6.md.html)**

[Gimbal reconstruction](../README.md) / Figure 6

# Which track makes the black hook?

[![The two labeled paths with an oval around the end of the black jet track](../figures/figure6-side.png)](../../../Media/README.md#figure-6-viewed-from-different-angles)

[Figure 6 viewed from different angles](../../../Media/README.md#figure-6-viewed-from-different-angles) ([YouTube](https://www.youtube.com/watch?v=OH0VFawPkhk)) · [Read the plotted coordinates](../results/figure6-tracks.csv)

In [Peings and von Rennenkampff, Figure 6](https://arxiv.org/pdf/2306.08773v2#page=13), the F/A-18 makes the black curve. The modeled object follows the pink path, which has its own bend. The [oval on the later slide](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=557s) surrounds the black track and some late lines of sight. The presenter does not say which line he believes the oval identifies.

Follow the two white dots. Each stays attached to a single point on its track. The entire encounter is on screen throughout the orbit. The colors of the rays give their time order.

- **0:00–0:03** · Figure 6a shows the jet turning in the horizontal plane.
- **0:03–0:10.5** · The viewpoint moves down and around the same coordinates.
- **0:10.5–0:13.8** · In the view of Figure 6b, perspective makes the near part of this level turn appear to bend sharply back.
- **0:15.8–0:18.4** · The added edge-on check uses parallel projection and zero viewing elevation. All 104 aircraft points lie on one horizontal line.
- **0:20.5–0:23** · The hook reappears when the Figure 6b viewpoint returns.

## Check the line identities

The authors’ [aircraft calculation](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L79-L124) updates x and y, keeping all z values at zero relative to the jet's reference altitude. The [3D plot](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L238-L261) uses these coordinates in black and draws Gx, Gy, Gz in hot pink. The speed averages appear later in the program and play no role in either curve.

The [movie script](../scripts/figure6_movie.py) runs the original Python program and input table with the default starting range of 8 nautical miles (NM). It reads all 207 lines from the 3D plot and checks every point against the original coordinates. The black line has 104 vertices. Of the 104 sightlines, the first has zero length. The 102 pink segments connect 103 positions. The source has no calculated target position for its first sample, so the corresponding CSV fields are NaN. The table uses nautical miles relative to the observer’s starting position.

## Reproduce the viewpoints

The [original program](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f) leaves the plot interactive. It does not save the final paper views as camera settings. We estimated both viewpoints from the 1,792 × 1,801 pixel image embedded in the v2 PDF. The [fit](../scripts/figure6_fit.py) varies elevation, azimuth, perspective focal length, a common pixel scale and two screen offsets. It keeps the plotted positions, axis limits and box aspect fixed.

| Panel | Elevation | Azimuth | Focal length | Black line RMS | Pink line RMS |
|---|---:|---:|---:|---:|---:|
| 6a | 85.08° | −89.55° | 0.744 | 0.40 px | 0.38 px |
| 6b | 2.87° | −33.34° | 0.172 | 0.35 px | 0.56 px |

The last two columns report the root-mean-square distance between the fitted and printed curves, measured at the points used to fit them. In 6b the residuals measure vertical distance at 355 black and 107 pink centerline samples. A further 1,029 ray crossings contribute horizontal residuals of 0.39 px RMS. The near-overhead view is less constrained. Other camera settings also give close matches. These angles describe a virtual camera looking at the plot. They do not describe the pod on the fighter.

The animation keeps the original Matplotlib axes and projection matrices. It redraws the paths with thicker lines, labels, a marker on each track, a time key and a red oval. The original grid, separate wind arrow and scatter symbols are omitted. The lines of sight fade during the extra edge-on check. This tests identification and projection of the curves. It cannot establish the actual flight paths or range.

### Run it locally

Place the two files from [this source revision](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f) in `out/inputs/` as described in [the model check](../timing/docs/Model.md). The runner checks both file hashes before execution. The movie used Python 3.11.13, NumPy 2.4.6, SciPy 1.16.0, Matplotlib 3.10.7, Pillow 11.3.0 and FFmpeg with libx264. Use a separate environment for this run because the timing study pins different versions of SciPy and Matplotlib.

```sh
python3 scripts/figure6_movie.py --inputs out/inputs
```

The movie, CSV and screenshots are in `out/fig6/`. For a still-only run add `--preview`. To repeat the optional camera fit, supply [the v2 PDF](https://arxiv.org/pdf/2306.08773v2) and run the following from the study root after either movie command.

```sh
pdfimages -f 13 -l 13 -png paper_2306.08773v2.pdf out/fig6/ref
python3 scripts/figure6_fit.py
```
