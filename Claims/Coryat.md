**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Coryat.md.html)**

# Can a straight, level jet produce the nearby hook?

[Straightening the observing flight path](../Media/README.md#straightening-the-observing-flight-path) · [Curve comparison](data/Coryat.png) · [Which line is the jet?](BlackLine.md) · [Figure 6 and the black track](../Media/README.md#figure-6-and-the-black-track) · [Results](data/coryat-controls.csv)

https://github.com/user-attachments/assets/0b7980bd-b532-4bf1-b588-4df2b30bf5ab

https://github.com/user-attachments/assets/c41d6b77-751e-4a5d-b3ee-235177b9711d

**Yes, on simulated sightlines that approximate those in Figure 6.** On the exact sampled directions, the best straight, level, constant-speed path misses by 117.2 m RMS. The paper assumes an elevation sequence that the video cannot establish on its own.

Start with a distant source moving straight and level. Use the observer’s curved route and force the source onto the nearby track plane used in Figure 6. The resulting apparent target climbs and doubles back. Straighten only the observer’s route between the same endpoints, recompute the rays to the same source, and the reversal disappears. This control isolates the effect of the observer’s turn.

![Observer turn and two near reconstructions compared to the actual Figure 6 target](data/Coryat.png)

The blue and pink curves overlap. Comparing their coordinates is more informative than judging a resemblance in a perspective drawing. The [black line](BlackLine.md) turns horizontally at constant height. The pink path reverses along a prescribed horizontal line while gaining height. The source of the apparent similarity can be tested by changing only the observing path in a synthetic scene.

## What the earlier discussion establishes

In [Gimbal Blender Simulation with Clouds, posts 25 and 32](https://www.metabunk.org/threads/gimbal-blender-simulation-with-clouds.12209/#post-263744), Edward Current explored a family of traversals, including a straight, level example starting around 29.4 [NM](README.md#terms-in-the-tests). The cloud assumptions, platform path and reconstruction differ from this experiment. He did not claim to have generated this specific reversal. [Sitrec’s guide](https://github.com/MickWest/Sitrec2/blob/ecf02414763f70884a4b716face7e4ce50d1afeb/docs/TraverseAnalysis.md#does-it-fly-the-cameras-path) describes the range effect as a Coryat curve.

## Two different tests

**First, keep the Figure 6 rays exactly.** In the paper’s flat coordinates, a constant height fixes distance on every ray once the distance on the first usable ray is given. For any trial initial range r, each reconstructed point is the observer P plus r times a known vector. Remove the best constant-velocity line from this whole track. The residual is linear in r, so minimizing its squared length has a closed-form solution. At 30 NM the [RMS](README.md#terms-in-the-tests) departure is 134.0 m. Across all starting ranges the best is 117.2 m at 40.64 NM. An exact straight, level, constant-speed solution on these particular sampled directions fails. The paper prescribes the elevation sequence. This calculation cannot exclude level flight using the original video. [Exact-ray results](data/coryat-exact.csv)

**Then, permit approximate rays and keep the paper’s camera.** Use the published flat-frame F/A-18F coordinates, a fixed first viewing angle of −53.6° azimuth and −2° elevation, and 30 fps. Vary just starting distance and two constant horizontal velocity components to minimize equally weighted squared azimuth and elevation discrepancies at all 103 usable model samples. The fit starts at 38.43 NM and moves at −304.7 and +72.3 kt in the two horizontal coordinates. No roll, parameter of the near track, reversal time or path-shape statistic entered this fit. The angles miss by **0.0241° and 0.00543° RMS**, respectively. The miss matters. This is a fit to reconstructed directions, with no raw video or cloud fit in this step. [Parameter estimates](data/coryat-fit.csv)

For each synthetic sightline intersect a vertical plane through the initial 8 NM point, oriented −20° horizontally, just as the near solution constrains the horizontal path. The returned points are **10.8 m RMS** from the pink points at matching timestamps. This closeness follows in part from fitting the rays derived from those points. It is not a blind prediction.

| Input to the near reconstruction | Ground reversal, WMV index | Distance back from turn | Height gain after turn | Rise during 867–924 |
|---|---:|---:|---:|---:|
| Published near model | 770 | 409 m | 174 ft | 38.6 ft |
| Level source at 38.43 NM, paper camera | 760 | 385 m | 171 ft | 36.5 ft |
| Same source, straightened camera | None | 0 m | — | 13.2 ft |
| Level source at 24.33 NM | 720 | 416 m | 163 ft | 31.4 ft |
| Same source, straightened camera | None | 0 m | — | 12.3 ft |
| Level source at 30 NM | 750 | 396 m | 155 ft | 32.2 ft |

**The observer’s turn controls the reversal in these examples.** Both endpoints are held fixed, so the total height gain survives straightening the observer. It remains 257 ft in the flat example and 236 ft in the 24.33 NM spherical example. The timing and the amount of rise during the rotation change. Straightening the observer changes intermediate sightlines. Those controls have no claim to match the original film.

The two level-jet examples use [six roll corrections inferred from the video](Straight.md). The ray projection here uses the resulting physical geometries without further fitting. The [supplementary grid](data/coryat-variations.csv) checks 36 combinations of 6–12 NM and −35° to −10° on the same 24.33 NM synthetic rays. All produced a return. This selected grid is neither a frequency estimate for the incident nor evidence that a near track with a different constraint must reverse. Even the fixed-leveling example generates a hook despite its large error against the film.

## Why the camera matters

For observer P, distant source T and proposed near point N along the same ray, let k be near range divided by far range.

    N = P + k (T − P)
    acceleration(N) = (1 − k) acceleration(P) + k acceleration(T)
                      + 2 k′ (velocity(T) − velocity(P)) + k″ (T − P)

If k is constant, a straight target leaves a scaled copy of the camera acceleration. Two level paths in flat geometry then give zero climb. **The actual constraint is different.** For a plane through A with horizontal normal n, k = n·(A−P) / n·(T−P). In the 24.33 NM example k changes from 0.329 to 0.281. The changing fraction produces height change when the source is below the observer and can reverse the inferred direction of travel.

For the straightened camera C, subtract the associated near point N(C) from N(P). The exact change at each time is

    N(P) − N(C) = (1 − k) [ (P − C) − (T − C) n·(P − C) / n·(T − C) ]

Thus the displacement from the control curve comes from the observer’s deviation from its straight route, projected into the near plane along the control ray. The script checks the identity numerically. The fixed plane also makes the horizontal projection of that displacement one-dimensional. A visual match under some viewing angles need not persist under a 3D vector comparison.

**Direct test of a scaled copy.** Compare simultaneous second differences over half-windows of 1, 2 and 4 seconds on the common interior of each sampled path. Use Sitrec’s median signed scale, a minimum observer acceleration of 0.01 g and 50% vector tolerance. The pink path passes on **0 of 79** samples at each window. The known false hook in the level-jet example passes on **0 of 80**. A fixed-ratio control on those level-jet rays passes on **80 of 80**, scale 0.671, with no reversal. These counts test the first vector criterion only. A negative result misses the varying-ratio mechanism. [Vector results](data/coryat-vectors.csv)

## Reproduction

From the Claims folder run `python3 scripts/coryat.py`. Compare all seven `out/coryat-*.csv` files with their copies in `data/`. Then run `python3 scripts/coryat_plot.py --movie`. The [geometry code](scripts/coryat.py) checks the [level-jet rays](Straight.md) against the archived parameters and the [renderer](scripts/coryat_plot.py) recomputes the line-plane intersections at each step as the observing route straightens. [Source coordinates](data/coryat-sources.csv) · [Projected positions](data/coryat-paths.csv) · [Figure 6 data](data/figure6-tracks.csv)

The first finite pink sample has label 11, zero-based frame 10. The control table measures displacement and gain from each series’ own first valid point. The plot uses the common nominal 8 NM starting point. The level-jet tracks follow constant-height great circles, using a vertical plane in the initial tangent coordinates and spherical altitude. The straightened observer is the end-to-end chord normalized to the original radius at each sample. Reversal times use discrete ten-frame samples and the provisional numbering convention. No radar clock is available.
