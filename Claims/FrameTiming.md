**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/FrameTiming.md.html)**

# When do the climb, reversal and rotation occur?

[Full plot](data/GimbalTiming.png) · [Vector PDF](data/GimbalTiming.pdf) · [One-frame data](data/timing-frames.csv) · [Average timestamps](data/timing-offset.csv) · [Sensitivity checks](data/timing-sensitivity.csv)

![Model altitude and signed velocities, measured rotation and rise, and the speed averages before and after centering](data/GimbalTiming.png)

The [panorama measurements](data/panorama-copies.csv) distinguish the effects of leveling and image motion. Panel 04 separates the ring center from the horizon arms. Between frames 868 and 925 the ring gains 7.52 pixels, the arms 5.37 and the black center 2.64 against the clouds. Leveling accounts for 4.53 pixels of the ring’s rise. The [montage and its source credit](PanoramaRise.md) and [cloud checks](data/CloudCheck.png) show why the ring appears to clear the stripe around frame 900. The speed timestamps below have no effect on this observation.

**Both original smoothed speed curves place full averages 40 frames early.** The lowest smoothed airspeed appears at frame 891, the first frame at or above 50% of the measured angle change (50.077%). The time midpoint of frames 868–925 is 896.5. That average covers frames 881–981. Its midpoint is **frame 931**, six frames after the 90% rotation crossing. The window itself overlaps the rotation.

## Frame comparison

Here frame 1 is provisionally the first WMV picture. See [the alternative alignment](../Studies/Reconstruction/docs/Verify.md#what-if-the-alignment-differs-by-two-frames). Changing that assumption changes the image percentages at the model labels. The 40-frame midpoint correction is unaffected. Image measurements stay fixed. Only the modeled path and velocity have been recalculated at one-frame intervals.

| Event | Original model or image frame | One-frame replay | Time from 50% angle crossing |
|---|---:|---:|---:|
| Modeled height minimum, followed by a climb | 281 | 285 | −20.22 s |
| Modeled ground direction reverses | 771 | 773 | −3.94 s |
| Image rotation crosses 10% | 868 | 868 | −0.77 s |
| Image rotation crosses 50% | 891 | 891 | 0.00 s |
| Rotation reaches about 60%, with 80% of the net frame-center rise | 900 | 900 | +0.30 s |
| Image rotation crosses 90% | 925 | 925 | +1.13 s |
| Modeled air-relative component along the track changes sign | 941 | 947 | +1.87 s |

The air-relative crossing leaves about 31 kt perpendicular to the assumed track. The modeled source is also climbing. Neither a speed minimum nor one component crossing zero establishes a full stop. The image comparison uses the [original registration and patch measurements](BlackLine.md). By frame 900 the center rises 2.40 of 2.99 pixels relative to the clouds over frames 868–925. That is an image displacement under the [projected leveling](README.md#terms-in-the-tests) assumption. Physical altitude requires range information.

## Why the speed plot is early

The [published code](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L307-L401) computes a speed at the end of each ten-frame interval. At frame F it then averages that speed and the following nine. The first interval runs from F−10 to F and the last from F+80 to F+90. The center of the whole window is F+40. At the WMV cadence this is 1.3347 seconds later. The offset is common to the two speed curves. It does not apply to the signed velocities, the height series, the video or the rotation measurements. The first two copied samples and shortened final windows require separate treatment. The figure uses complete windows only.

| Minimum horizontal speed average | Ground | Air |
|---|---:|---:|
| Original plotted frame | 711 | 891 |
| Same original value at the center of its window | 751 | 931 |
| Fresh 100-interval average of the one-frame speeds, centered | 756 | 937 |

Panel 05 isolates timestamp placement by keeping each original value unchanged. The last row above also changes the numerical integration and allows a window to start on any frame. The one-frame velocity curves in panel 02 have no moving average. The short steps in those curves can arise from changes in the slopes of the interpolated cloud measurements.

## Reproduction and limits

Run `python3 scripts/timing_plot.py` at the Claims folder using the [media dependencies and saved source inputs](Reproduce.md). The [calculation](scripts/frame_timing.py) and [renderer](scripts/timing_plot.py) write three CSVs and both graphics to `out/`. The calculation alone runs with `python3 scripts/frame_timing.py`.

1. Verify the original ten-frame integration against all 104 published observer coordinates. Use the paper's 30 Hz physics convention and the released 30000/1001 Hz frame rate for elapsed video time. Match the two sequences by first frame, provisionally.
2. Map indicated speed to true airspeed with the authors’ lookup table. Linearly interpolate bank and true airspeed to every frame. Advance the fighter's heading and position once per frame using the original order of operations. The resulting observer positions differ from the coarser integration by up to 19.8 m. No additional roll or time offset is fitted.
3. Use the original 20 cloud-scan anchors, linear interpolation, 0.35° field, initial −53.6° bearing and prescribed elevation ramp. Intersect each sightline analytically with the vertical plane through the initial 8 [NM](README.md#terms-in-the-tests) point along −20°. This avoids amplifying the published 0.0001 NM range grid into 10.8 kt increments when differencing one frame at a time.
4. Difference each adjacent pair of positions, giving 1,030 velocities. Plot each at the interval midpoint. A change of sign is assigned to the frame shared by the two intervals. Use wind of 120 kt from −35°. Recompute the original speed means separately from the archived ten-frame positions and check against [the original table](data/model.csv).
5. Check sensitivity. Keeping all published observer positions with cubic interpolation gives frames 282, 771 and 944. Substituting measured video bank gives 286, 776 and 951. A shape-preserving cubic through the cloud-scan points gives 285, 771 and 939. These are examples of numerical sensitivity. Exact event times are limited by the sparse inputs and the absence of a synchronized radar record.
