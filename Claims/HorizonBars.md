**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/HorizonBars.md.html)**

# What Zaine’s charts measure

[Reproduced charts](data/BarOffset.png) · [Matched bank angles](data/BarPairs.png) · [During rotation](data/BarTurn.png) · [Per-frame data](data/arms-video.csv)

**The offset is real in the display. It measures a different quantity from the rise in the panorama.** In Gimbal frames 868–925 the bars move **down 2.20 pixels relative to the central circle**. Once the video is leveled and aligned to clouds, the circle moves up 7.52 px, the arms up 5.37 px and the dark center up 2.64 px in the earlier registration. These findings are compatible.

![Video examples selected at nearly identical measured bank angles](data/BarPairs.png)

*Compare the circle with the two arms in each row. Even with nearly identical bank angles, the arms sit at different heights relative to the circle.*

## What do the symbols mean?

See *F/A-18C/D ATFLIR Principles of Operation* (A1-F18AC-746-100, work package 005 00, Table 8, page 10). The table calls the pair the **velocity vector and artificial horizon line** and assigns it the aircraft’s vertical flight-path angle and roll. The same table gives the angle at which the sensor is looking its own elevation readout. A [simulator reference on the air-to-air display](https://forums.vrsimulations.com/support/index.php?title=A%2FA_Forward_Looking_Infrared_%28FLIR%29) uses the same terminology. The primary reference is for a related Hornet variant. We have no verified pixel scale, time response or exact display specification for the F/A-18F recordings.

- **Roll** is represented by bar tilt. In this analysis “bank” means the negative of the fitted line angle in the decoded grid, as in Zaine’s graph.
- **Vertical flight-path angle** describes the observing aircraft’s motion relative to horizontal. Under the usual sign convention, a bar above the velocity-vector circle corresponds to a downward flight path. A drop in the bar toward and then below the circle is consistent with the observing aircraft easing out of a descent and beginning to climb, conditional on the symbol zero.
- **Pitch attitude** is where the nose points relative to horizontal. An aircraft can move horizontally while its nose points up. The gap alone cannot recover pitch. Reconstructing pitch would require more information, including the direction of motion through the air relative to the airframe and the wind.
- The bar offset in this diagram has no established conversion to pod elevation or target height. The infrared image field of view cannot be applied to a synthetic instrument scale. A fixed circle on the screen is compatible with a moving bar carrying the relative indication.

## Independent recovery

![Comparison of the measured offset, Zaine’s blue curves and bank angles for Gimbal and Go Fast](data/BarOffset.png)

Each file has 1,031 decoded frames at 30,000/1,001 per second. This project calls the first frame 1. Subtract one to read Zaine’s horizontal frame axis. The raw indices and WMV times are retained. We fitted each frame before reading values from Zaine’s chart.

| WMV | Accepted here | Accepted in screenshot | Minimum of local mean | Maximum of local mean | Offset [RMS](README.md#terms-in-the-tests) vs chart | Bank RMS vs chart |
|---|---:|---:|---:|---:|---:|---:|
| Gimbal | 1,030 | 956 | −0.95 px at frame 953 | +2.06 px at 830 | 0.022 px | 0.050° |
| Go Fast | 1,029 | 1,005 | −3.32 px at 577 | +0.38 px at 1,031 | 0.040 px | 0.074° |

These errors describe agreement with the **digitized graph**, including finite line width. They are not absolute uncertainties in aircraft motion. Zaine’s exact sample filters and numerical output were unavailable. Different masks and a 31-frame centered mean reproduce the broad shapes. The Go Fast maximum is at a truncated end window. The two vertical axes have different units and freely chosen origins. A red-blue intersection has no physical significance.

### Can a rotating symbol alone explain this?

In a rigid rotation around the circle, perpendicular distance is invariant. Rotation around a different fixed pivot makes the gap a single-valued function of angle. We searched for raw frame pairs with measured tilt within 0.01° and selected the largest difference in offset in each video.

| Video | Frames | Bar angles expressed as bank | Bar above circle | Absolute change |
|---|---|---|---|---:|
| Gimbal | 300 and 952 | −30.847°, −30.838° | +0.77, −1.08 px | 1.85 px |
| Go Fast | 586 and 756 | −13.616°, −13.621° | −3.36, +0.42 px | 3.78 px |

Even the [31-frame averages](data/arms-summary.csv) differ by 1.72 px and 3.56 px for pairs selected within 0.02° on averaged bank. The raw examples are deliberately extreme. Taken with the sustained differences, they reject a simple fixed-pivot rotation as the complete explanation. This cannot identify an exact avionics algorithm or exclude every raster effect. The between-signal correlations of the two centered traces are −0.41 in Gimbal and −0.25 in Go Fast. Consecutive frames and overlapping means are highly dependent.

## What happens during the main rotation?

![Two Gimbal cutouts and graphs of the display gap and registered scene displacements](data/BarTurn.png)

| Frame | Bar above circle, raw | Centered mean | Circle up vs clouds | Arms up vs clouds | Dark center up vs clouds |
|---|---:|---:|---:|---:|---:|
| 868 | +1.73 | +1.76 | 0 | 0 | 0 |
| 891 | +1.42 | +1.32 | +2.04 | +1.73 | +1.16 |
| 900 | +1.04 | +0.95 | +3.90 | +3.23 | +1.86 |
| 925 | −0.47 | −0.38 | +7.52 | +5.37 | +2.64 |
| 953 | −0.97 | −0.95 | +7.98 | +5.35 | +2.72 |

The bar is already moving downward from its smoothed maximum at 830, well before the main 10–90% rotation interval. The measured gap crosses zero between **917 and 918** with either raw samples or the local mean. With the older nominal circle center (317.5, 182.5) the crossing falls between 914 and 915. A geometric zero in a digitized display does not date a physical event to one frame. Neither 891 nor 900 is a distinct onset in these data.

The [earlier cloud registration](data/red-native.csv) uses projected aircraft up and an average of the two arm centers. Its 5.37 − 7.52 = **−2.15 px** relative change agrees closely with the separate perpendicular fit. The two methods use different projections and different points on the bars. The circle’s rise includes **4.53 px** from leveling the off-center symbol and **2.99 px** of pivot displacement. Subtract the 2.15 px lost by the bars and their net is +5.37 px. The separate dark shape has its own motion. These are correlated measurements of one video. The [three-interval study](ThreeIntervals.md) also reports 2.55 px for the dark center using a single direct cloud patch instead of the accumulated registration.

**Practical significance.** The observing aircraft’s displayed altitude reads 25,010 ft throughout frames 811–982. Its last changing digit steps in tens of feet. The reading cannot exclude a few feet of vertical motion. Go Fast shows 25,000 and later 25,010 ft, with mixed or oscillating digits around the change. These readings do not calibrate bar displacement. If the observing aircraft descends, a nearer target appears to rise relative to a farther cloud layer. A climb produces the opposite effect. A change in the observer’s vertical motion is therefore worth testing in reconstructions. It cannot be subtracted from the target data pixel for pixel.

At the start of the middle interval, a small vertical displacement of the observer gives an approximate image change of −f × Δh × (1/R_target − 1/R_cloud), with lengths in the same units and f in pixels. This is the small-angle derivative for nearly horizontal sightlines, holding the scene fixed. In the [fixed-camera comparison](ThreeIntervals.md), f is 70,064 px. The modeled level jet at 25.45 [NM](README.md#terms-in-the-tests) and cloud at 59.50 NM give −0.26 px per foot of observer climb. The 7.48 NM reconstruction with its 61.91 NM cloud gives −1.35 px per foot. These are sensitivities. The camera’s actual vertical motion remains unmeasured at this precision.

## Reproduce

1. Verify [the WMV hashes](source/arms-inputs.sha256). Use the [included WMV](../Studies/Katana/source/GIMBAL.wmv) as `local/GIMBAL.wmv` and supply `local/GOFAST.wmv` separately. Matching source candidates are the [Gimbal](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/) and [Go Fast](https://www.metabunk.org/attachments/3-gofast-wmv.40583/) WMV archives. Use the hashes to check editions.
2. Use the [included chart samples](Reproduce.md#check-the-two-figure-measurements). Run [the measurement script](scripts/arms.py) with `python3 scripts/arms.py`. It decodes grayscale frames without rate conversion. A robust bright ellipse fit to each movie’s median circle masks the stem and wings. Centers are (317.273, 182.121) and (317.226, 182.128) in zero-based pixel coordinates. Template matching finds the same integer center in every frame. Subpixel tracking changes the offset by 0.021 and 0.007 px RMS.
3. The script removes a 2 px Gaussian blur, selects bright arm pixels 31–74 px from the circle and fits an orthogonal line using successively narrower bands. The accepted line has weighted perpendicular width below 0.60 px and at least 35 selected pixels per side. In image coordinates with y down, angle a clockwise and fitted point (x,y) relative to the circle, the signed gap is x sin(a) − y cos(a). The 36–68 px, different-threshold repeat differs by 0.007 and 0.014 px RMS. Positive means above. The centered mean spans the current frame and up to 15 accepted-or-masked positions each side, omitting masked values.
4. Color-weighted column centers recover Zaine’s blue and red curves from Zaine’s graph using the visible ticks. The detector takes no angles from that image. The altitude check compares the normalized tens-digit crop to manually read examples of 0 and 1 in each WMV. It leaves 17 Go Fast frames undecided. Inspect [all frames](data/arms-video.csv), [summary](data/arms-summary.csv) and [rotation comparison](data/arms-turn.csv).
5. Run [the graph script](scripts/arms_plot.py) with `python3 scripts/arms_plot.py` to render the checked tables and native video patches into out/. Print versions are available for [both charts](data/BarOffset.pdf), [pairs](data/BarPairs.pdf) and [turn](data/BarTurn.pdf).
