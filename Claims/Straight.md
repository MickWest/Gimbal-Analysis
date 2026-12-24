**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Straight.md.html)**

# Can one straight, level jet follow the cloud-relative track?

[A straight level flight across the clip](../Media/README.md#a-straight-level-flight-across-the-clip) ([YouTube](https://www.youtube.com/watch?v=FVHFk8zBqSg)) · [Full-resolution plot](data/Straight.png) · [Every frame](data/straight-paths.csv) · [Fit parameters and errors](data/straight-fit.json) · [Earlier short-interval test](JetTest.md)

**Yes, conditionally.** The closest full-clip example found has a single constant velocity and constant altitude. The horizontal and vertical [RMS](README.md#terms-in-the-tests) errors are **0.95 and 0.59 native pixels** across the 1,031 pictures. The main limitation is camera calibration. Achieving that fit took six smooth roll corrections estimated from the same video. When we kept the original [projected leveling](README.md#terms-in-the-tests) fixed, the best vertical fit we found missed the upturn.

![The measured motion, the fitted path, the fixed-leveling control, errors and fitted roll correction](data/Straight.png)

Teal shows the measured dark or bright patch relative to the moving clouds. Orange shows a projection of the modeled scene into those same coordinates. Left and up are positive, measured from frame zero. The two motion plots have very different scales. The fit error plot keeps the small discrepancies visible. The dotted series in the vertical panel uses a separate optimization with the original leveling. The shaded band covers frames 867–924.

[Can a level jet also give the two apparent stops?](CloudStops.md) Using an existing fit with the long rotation omitted from the fit penalties, the nearby reconstruction gives both horizontal reversals.

## What the best track actually does

| Quantity | Value in the plotted fit |
|---|---:|
| Slant range at first and last pictures | 24.33 → 23.83 [NM](README.md#terms-in-the-tests) |
| Target altitude | 20,363 ft throughout |
| Target true airspeed | 258.8 kt, about 190 kt calibrated and Mach 0.42 at this altitude |
| Air heading relative to the F/A-18’s initial heading | −67.05° |
| Ground speed and initial course in the same reference | 169.5 kt, −89.12° |
| Horizontal displacement left, measured and modeled | 4,209.35 and 4,208.83 px |
| Final vertical displacement, measured and modeled | −41.81 and −40.68 px |
| Lowest point in the image, measured and modeled | −51.06 at 651 and −50.60 at 620 |
| Largest absolute errors, horizontal and vertical | 3.69 and 2.51 px |
| RMS distance per local cloud match | 1.65 px |

The target has no fitted turn, acceleration, stop, climb or change of heading. Its track is a constant-speed arc on a sphere at fixed altitude, the local equivalent of straight flight. The air vector and a uniform wind set a single ground velocity. The camera aircraft turns.

**The long image rotation remains a useful check.** From frames 867 to 924 this fit predicts 97.32 pixels left and **1.69 up**. The frame-by-frame measurement gives 100.99 left and **2.65 up**. In the [red-line comparison](RedLine.md) the original five-frame translations were interpolated to these two frames, giving 99.39 left and 2.64 up. Here the intervening cloud positions were measured separately. The full-clip fit gets the sign but undershoots the local rise by about a pixel. The 350 kt example in the [late-rise test](JetTest.md) matched the local rise more closely after its heading was chosen using just that interval. It was a different track. The [three-interval fit](ThreeIntervals.md) uses a third, at 375 kt.

## How much does calibration matter?

Every row gives the RMS error against the same 1,031 patch positions under projected up. Only the prediction changes. The [panorama comparison](Tilt.md#can-a-distant-flight-give-the-same-apparent-drop) uses 207 frame centers under bank plus pitch.

| Run | Horizontal | Vertical | What was allowed |
|---|---:|---:|---|
| Target only | 4.74 | 18.16 | Target range, airspeed and heading only |
| Fixed leveling | 2.96 | 15.87 | Also vary environment, view and observer speed. Keep projected leveling fixed |
| One pitch and roll offset | 2.82 | 3.96 | Nominal scene, observer speed scale, one pitch parameter and a constant roll offset |
| Variable scene and attitude | 2.48 | 3.27 | Vary scene, pitch and constant roll within the search bounds |
| Six roll corrections | **0.95** | **0.59** | Nominal scene, observer speed scale and six roll corrections |
| Six roll corrections at 30 NM | 0.97 | 0.59 | Start at 30 NM, fit layer height and field of view with six roll corrections |

The plotted fit leaves the field of view at 0.35° across 428 pixels, the starting view at −53.6° azimuth and −2° elevation, the cloud layer at 15,000 ft and the observer at 25,000 ft. The aircraft wind is 120 kt from −35°, and the cloud wind is 17 kt from −65°. These are the earlier study’s assumptions. The fitted F/A-18 speed scale is 0.9742 of the paper’s nominal true airspeed, with the turn rate scaled inversely at the same bank. The 30 NM example requires a 0.30° field, at the low end of the search, and a 13,107 ft layer. It flies at 271 kt and 19,432 ft. The apparent motion does not determine a unique range.

**The six fitted corrections matter.** Relative to the original projected leveling, the corrections in degrees clockwise at WMV 0, 206, 412, 618, 824 and 1030 are +1.56, +1.01, +1.50, −0.10, −1.14 and −2.63. A natural cubic spline connects them. With over 4,200 pixels of lateral displacement, a one-degree error in the reference direction can mix about 73 pixels into the vertical motion. The model uses the correction when projecting both ends of each cloud match. It leaves the target trajectory level.

The corrections have no independent calibration here. Treating cloud streaks as horizontal gives a 2.25° RMS mismatch with the original projected leveling and a slightly worse 2.68° mismatch after the fitted correction. Streaks can slope. They offer little support for this particular correction history. The fitted relative azimuth also falls inside the displayed one-degree bin at only about 70% of the 207 anchors under the assumed three-frame display delay. Its RMS excess outside the bin is 0.15°. The predicted elevation stays between −2.033° and −1.997°.

**Checks against fitting too much.** Excluding frames 815–950 from the smooth fit’s position and display penalties gives 1.35 px horizontal and 1.29 px vertical RMS within the omitted block. That run still uses information from both sides of the block. Changing the [centroid](README.md#terms-in-the-tests) cutoff gives 0.96 and 0.59 px for the plotted solution. These are checks on one clip. The fitted camera history is not an independent prediction. The alternate pitch and constant-offset fit reaches four search bounds, including 2° pitch, 0.30° field, −2.45° initial elevation and 50 kt cloud wind. Additional comparisons, including fits without a display penalty, are in the [search log](data/straight-search.csv).

## Measurements and model

1. [Decode and measure](scripts/straight_measure.py) the released WMV without inserting frames before its first timestamp. There are 1,031 distinct frame indices at 30000/1001 fps, with 34.368 seconds between the first and last. Find the largest bright component above 110 through frame 371 and the largest dark component at or below 20 thereafter in the central crop. On frame 371 use the bright even lines because the fields have opposite polarity. Repeat at cutoffs 135 and 10. [Centroids](data/straight-centroids.csv)
2. Use [8,179 matches](data/matches.csv) between 207 anchors at intervals of 5, 10 and 15 frames and the [projected display convention](Methods.md#pan). For the other 824 frames, rotate each crop to the same reference and match the cloud texture to each neighboring anchor by [normalized correlation](README.md#terms-in-the-tests), refining the peak with a parabola on both axes. Average the two placements. The weakest accepted peak is 0.852. Save both scores and the disagreement in the [placement table](data/straight-flow.csv). Intermediate placements are checks on the fit. The optimizer uses the 207 anchors.
3. [Project the physical scene](scripts/straight.py) on a sphere of radius 6,371 km. Reconstruct the camera aircraft’s air motion from [its position columns](data/figure6-tracks.csv) and the assumed wind. The paper’s target columns are unused. For each initial measured cloud pixel, form a ray in the local frame relative to the patch, intersect the nearer side of the cloud sphere, carry that point with the cloud wind, and project into the later target-centered view. Require each cloud behind the jet, with valid intersections and visibility at both ends. Apply the camera corrections in the projection, leaving the measured series unchanged.
4. Solve for positions with frame zero fixed, using the same network of cloud matches and robust weights for measurements and predictions. Weights are frozen from the measured registration residuals, with 1.5 px scale. Check that this reproduces the original anchors within 0.001 pixel. Interpolate only the model between its five-frame anchor predictions. Plot all measured frames and score them separately from the [local-match and anchor errors](data/straight-fit.json).
5. Minimize equal-weight squared horizontal and vertical pixel errors. For the display-constrained models add 25 pixels per degree of azimuth or elevation outside the nearest displayed half-degree tolerance before squaring. This is a modeling weight. Solve first on 613 groups of image pairs and refine with all 8,179 matches. Keep physically valid results. Fit constants, starting guesses, angle conventions, limits and the weighting are in the code. [Roll, range and angle diagnostics](data/straight-diagnostics.csv) give the 207 anchor values. This is the best cloud-position match found in the reported searches. It is not a proof of a global optimum.

The six-control roll option follows the approach in [survey/METHODS.md](../Studies/Reconstruction/survey/METHODS.md). This calculation derives a fresh trajectory using the original WMV and the current study’s match coordinates. The result addresses whether the cloud-relative path is compatible with straight flight. It does not identify the infrared source, adjudicate the radar testimony or explain the changing outline.

## Reproduction

Use the [project dependencies](Reproduce.md) and run from this folder. The numerical fit alone works from the saved measurements. Re-extracting centroids, measuring clouds and rendering the movie require the local WMV. The original four-study replication regenerates the five-frame cloud inputs.

```sh
python3 scripts/straight_measure.py
cmp out/straight-centroids.csv data/straight-centroids.csv
cmp out/straight-flow.csv data/straight-flow.csv
python3 scripts/straight.py
for item in paths.csv search.csv diagnostics.csv fit.json
do
    cmp "out/straight-$item" "data/straight-$item"
done
python3 scripts/straight_plot.py --movie
```

The [rendering script](scripts/straight_plot.py) writes a PNG and a silent MP4 with one source frame per chart step. The output has no artificial delay. The displayed time is relative to the first image. The movie retains the original orientation on the left and plots motion against the clouds on the right. Small numerical differences in fitted parameters are possible with different solver builds.
