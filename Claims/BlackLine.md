**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/BlackLine.md.html)**

# Which line is circled, and what happens around frame 900?

[Figure 6 and the black track](../Media/README.md#figure-6-and-the-black-track) · [Frame 900 graph](data/Frame900.png) · [Red-line edit](RedLine.md)

https://github.com/user-attachments/assets/c41d6b77-751e-4a5d-b3ee-235177b9711d

## The black line

**The right-hand oval encloses part of the F/A-18F’s black flight path and nearby sightlines.** The modeled target is the pink line toward the top of the diagram. The [09:25 slide](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=565s) has two ovals. The right one singles out a different curve from the target’s track, even though the panel as a whole shows both paths.

Three checks are available without accepting any proposed range.

1. Read the caption on [the 08:16 slide in Marik’s own video](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=496s) or [page 13 of the paper](https://arxiv.org/pdf/2306.08773v2#page=13). Figure 6 explicitly calls the object’s proposed track the “pink curve” and identifies the “F/A-18F (black curve).” The colors carry through from panel a to panel b.
2. Follow the colored rays. Each begins at the black fighter track, passes through the pink path and extends beyond. The [authors’ plotting code](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L250-L261) draws the fighter in black and the computed object in hot pink. The paper's time color scale applies to the rays.
3. Check [the actual coordinates](data/figure6-tracks.csv). All 104 jet z values equal zero in the paper's relative height system. The 103 finite target samples bottom at label 281 and then gain 301 ft. A level turn can look sharp when viewed almost edge-on. Comparing the sharpness of that projection with the overhead turn is misleading. The [animation](../Media/README.md#figure-6-and-the-black-track) shows the same black path first from the slide angle, then overhead, then from a level viewpoint.

**Consequence.** This corrects what the oval demonstrates. The pink target genuinely rises in the calculation. A coincident rise in a panorama and a physical altitude increase are separate claims. [Observer-turn test](Coryat.md) tests how a false rising path can arise.

## Is 900 the onset?

![Five excerpts and aligned measurements of the white arms, registered image, rotation and model](data/Frame900.png)

*The edit in [Marik von Rennenkampff’s post](https://x.com/MvonRen/status/2135258537400189165) credits [@ZaineMichael1](https://x.com/ZaineMichael1). The underlying [Gimbal footage](https://www.dvidshub.net/video/956955/gimbal-uap) is from the U.S. Navy. Gimbal Analysis cropped five frames and added the plots. [Edit measurements](data/frame900-edit.csv) · [Navy recording measurements](data/frame900-native.csv).*

The [frame 900 image from the red-line comparison](Reproduce.md#from-the-recordings-and-authors-code) puts the live tile labeled 900 to the left of older, stationary tiles. The white bars clear the guide more visibly than on the earlier tiles. The next visible older label is 870. The moving tile covers the intervening positions. The red stripe is centered near row 146 of this enlarged still and the arm brightness peaks are near 132–133. These screenshot pixels cannot be compared directly to original video pixels.

In the [edited clip](source/red-line.sha256) the foreground is measurable between those labels. On the [released recording](../Studies/Katana/source/GIMBAL.wmv), register clouds and measure the frame center, midpoint of the two arms, and patch [centroid](README.md#terms-in-the-tests) separately. Use [projected leveling](README.md#terms-in-the-tests) as in [the red-line comparison](RedLine.md), with the original translations every five frames. The top row of the plot shows a **gap from the guide**. The second shows **movement since 868**. They have different resolutions and zero points.

| Frame label | Arms above guide in edit | Native arms up | Frame center up | Patch up | Screen rotation complete | Model height gain |
|---|---:|---:|---:|---:|---:|---:|
| 868 | 1.09 px | 0 | 0 | 0 | 11% | 0 |
| 891 | 2.45 px | 1.73 px | 1.52 px | 1.16 px | 50% | 15.2 ft |
| 900 | 2.97 px | 3.23 px | 2.40 px | 1.86 px | 60% | 21.4 ft |
| 925 | 5.48 px | 5.37 px | 2.99 px | 2.64 px | 90% | 38.6 ft |

**What lines up.** The arms visibly separate from the guide during the long rotation. At label 900 the original arms have made 60% of their net rise over 868–925. The patch has made 71% and the frame center about 80%. The [three-way comparison](ThreeWay.md) uses per-frame cloud measurements and five-frame smoothing. These give 1.70 of 2.65 px for the patch, about 64%. The onset is imprecise, but movement is evident before label 900 under both methods. The graph’s blue percentage uses the entire rotation between the before and after plateaus.

**What the arms add.** From 900 to 925 the arms rise a further 2.14 px while the registered frame center rises just 0.58 px. The remaining 1.56 px is change in the arms’ position relative to that center. Leveling rotates the off-center graphic. This makes the most visually striking late separation a poor measure of camera tilt. Cloud motion, leveling and tracking also affect the frame center. None is direct pointing telemetry.

**What the model predicts.** The 8 [NM](README.md#terms-in-the-tests) example is already climbing from label 281. The ground component changes sign near 771. At label 900, its value is about −103 kt. The component along the same line through the air is still about +13 kt, changing sign near 941. The paper's illustrated estimate of a stop around 720 and the released code's sampled ground-velocity sign change are distinct. A low airspeed overlaps the long rotation. None of these quantities demonstrates a frame-specific onset of a physical climb at 900.

## Reproduction

[Measured edit labels](data/frame900-edit.csv) · [Native and modeled series](data/frame900-native.csv) · [Frame script](scripts/frame900.py) · [3D program](scripts/figure6_movie.py)

Use `python3 scripts/frame900.py --tables` with the [included row measurements](Reproduce.md#check-the-two-figure-measurements) to regenerate both tables. To render the figure as well, run `python3 scripts/frame900.py` after the [red-line measurements](RedLine.md#reproduction) and [three-way comparison](ThreeWay.md#reproduction) with the [red-line clip](source/red-line.sha256) in `local/`. The labels in the table are read from the foreground of the MP4, including edit frame 194 at 6.47 s, labeled 900. The measurements use seven-frame medians in the edit. Align labels to nominal WMV index L−1 provisionally. Labels repeat or skip in the edit and its numbering alone cannot synchronize a radar record. All comparisons use the [red-line convention](RedLine.md). No extra time offset or attitude correction was fitted.

Run `python3 scripts/stills.py` with the [local presentation](Methods.md#record) to extract the 09:25 slide. Use `python3 scripts/figure6_movie.py --movie` for the 24-second silent animation. It uses the same 3D coordinates throughout. The first panel is an excerpt of the slide. Nine landmarks set an approximate perspective and display scaling to match the diagram, with about 1.53 source pixels [RMS](README.md#terms-in-the-tests) per coordinate. Only the visualization viewpoint is estimated here. The red outline subsequently tracks the projected bounds of the selected fighter samples. The redraw normalizes the axes during the turn to overhead and increases the height scale to 8× at the end for visibility. Dots replay the same sequence at different speeds. The last gain is measured from the target’s minimum, rather than from its first finite sample. Both scripts write to `out/`.
