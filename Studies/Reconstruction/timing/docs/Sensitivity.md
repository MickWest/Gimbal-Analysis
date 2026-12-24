**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/timing/docs/Sensitivity.md.html)**

[Gimbal reconstruction](../../README.md) / Timing sensitivity

# How much can the timing change?

Two modeled paths starting at 8 nautical miles (NM) both finish about 13.5% closer, with about 270 feet of climb. The two paths switch from upwind to downwind at times 80 frames apart. One change lies inside the long rotation marked on Figure 7, the other after it. **The range reduction alone leaves the timing open.**

![The upwind component changes sign at 881 in one path and 961 in another. Only the first falls in the marked rotation.](../../../../images/upwind-timing.svg)

*The band marks the image turn as drawn in Figure 7. Each dot marks a change of sign in one horizontal component of the modeled velocity.*

## Four examples

All use a 120 kt wind. The first and last rows use the scenarios in the [Figure 7 caption](https://arxiv.org/pdf/2306.08773v2#page=14). The middle rows illustrate how similar range reductions can give earlier sign changes. Wind direction is measured from the aircraft's initial heading. Adding the offset gives the direction of the ground-track axis.

| Start NM | Wind from | Offset | Finish NM | Closer | Climb ft | Ground along axis | Air along axis | Air upwind | Lowest horizontal airspeed |
|---|---|---|---|---|---|---|---|---|---|
| 8 | −35° | +15° | 6.933 | 13.34% | 265 | 771 | 941 | 961 | 30.87 kt at 946 |
| 8 | −30° | +5° | 6.918 | 13.52% | 269 | 721, 741, 751 | 881 | 881 | 11.13 kt at 886 |
| 9 | −30° | +5° | 7.828 | 13.02% | 293 | 711 | 881 | 881 | 10.56 kt at 876 |
| 9 | −25° | +20° | 7.313 | 18.75% | 396 | 691 | 941 | 971 | 40.65 kt at 946 |

The columns for ground motion, air motion along the track and upwind motion list **every** change of sign. Each frame number marks the boundary between two ten-frame intervals. The last column gives the minimum interval speed and its midpoint. The first rotation marker is at 720. The shaded rotation runs from 861 to 920. In the second row, ground motion reverses at 721, changes back at 741 and reverses again at 751. The third row has one ground reversal but starts outside the narrower 6–8 NM range discussed by the authors. A change of sign on one axis does not require a complete stop.

## What the other cases show

The [full table](../results/sensitivity.json) crosses three starting ranges (7, 8 and 9 NM), four wind directions (−40°, −35°, −30° and −25°) and four offsets (+5°, +10°, +15° and +20°). Of these 48 examples, 32 reduce the range by 10–20%, the comparison band in [Figure 5](https://arxiv.org/pdf/2306.08773v2#page=10).

**Which event counts as a match?** Use the model’s range grid. For each of the 32 settings, count an event once if it happens anywhere in the paper’s shaded band, model labels 861–920 inclusive. The first two rows use the same horizontal line on the map. The third uses the direction the wind comes from.

| Event in the band | Settings out of 32 | Of these, just one sign change on the entire track |
|---|---:|---:|
| Ground velocity changes sign along the prescribed track | 0 | 0 |
| Air-relative velocity changes sign along the prescribed track | 15 | 6 |
| Air-relative velocity changes sign along the upwind axis | 12 | 6 |
| Midpoint of the slowest ten-frame horizontal airspeed interval | 13 | — |

Thus **15 of 32** counts any air-relative sign change along the track. Nine of those 15 runs have additional sign changes somewhere on that axis. The object can still move sideways or climb. Across the entire run, 21 of 32 settings have a single ground reversal. None occurs in the band.

Using [the measured 10%–90% rotation interval](../../README.md#1-when-does-the-turn-happen) of 868–925 gives the same counts, assuming the first WMV picture corresponds to label 1. The [alternative alignment](../../docs/Verify.md#the-image-clock) gives labels 870–926. That changes only the slowest-interval count, from 13 to 15. The settings reuse the same footage and their spacing affects the counts. These fractions give no probability for a chance match or for a radar reversal.

[Recount from the individual grid records](../../../../tests/test_reconstruction_counts.py) · [How the model identifies sign changes](../scripts/sensitivity.py)

## Method and limits

[`sensitivity.py`](../scripts/sensitivity.py) uses the same verified inputs as [the default calculation](Model.md). It runs the original model once, retains the aircraft's air track and corrected sightline directions, recalculates the wind drift and solves for the target range afresh at each step. The [source's angular search](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L214-L242) scans ranges at 0.0001 NM spacing. The script checks every default range and horizontal position against the source.

Range reduction compares the specified starting range with the range at 1031. The first computed target position is at frame 11. Climb here runs from 11 to 1031, and the first speed covers 11–21. The [separate height check](../../docs/Graves.md#a-check-holding-the-entire-overhead-track-fixed) starts at frame 1 using the nominal range and elevation. That accounts for the difference between 265 ft here and 262.7 ft there. All speed results here use individual intervals before the [Figure 7 averaging](Model.md).

As a numerical check, the script also solves the intersection of each projected sightline with a fixed ground line through the initial target point. In the four rows above both methods give identical sign-change frames and airspeed-minimum midpoints. The two methods agree on all ground reversals in all 48 cases. For each of the two air components they agree in 47 cases. The exact intersections give the same sign-change counts in the table, but the midpoint of the slowest interval falls inside 861–920 in 12 cases instead of 13. The three changes in the second row survive removal of the range grid. Both methods still share the same sampled, interpolated cloud sweep.

This test varies only the three inputs in the table. It leaves the shared wind speed, field of view, prescribed elevation trend, measured input table and straight ground line fixed. It does not test those assumptions, infer range from infrared size, compare fresh cloud measurements or establish radar timing.

To repeat from the study folder, use the Python environment and two source files described in [Model.md](Model.md).

```sh
python3 timing/scripts/sensitivity.py --inputs out/inputs --out out
```
