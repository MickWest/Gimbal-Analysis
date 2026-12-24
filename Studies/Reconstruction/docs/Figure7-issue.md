**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/docs/Figure7-issue.md.html)**

# Should the smoothed speed minima in Figure 7 be plotted 40 frames later?

A rerun of the default 8 NM example at [0ed79b3](https://github.com/ypeings/Gimbal-UAP/commit/0ed79b37dafc5f263ee24102ba7cc41310e5180f) matches the curves in [Figure 7](https://arxiv.org/pdf/2306.08773v2#page=14) to plotting precision. The exact frame labels below come from the code.

![Figure 7 plots the slowest ground and air averages at 711 and 891. Their intervals center on 751 and 931.](../../../images/speed-windows.svg)

*Each short segment spans ten frames. The dot labeled “Plotted” marks where the program puts the average of all ten segments.*

Starting at index 2, the [speed calculation](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L318-L370) stores each horizontal speed at the **end** of its interval. At both minima the [smoothing loop](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L372-L394) averages that speed with the **next nine**, then plots the result at the original label.

For example, the lowest mean airspeed (blue) at 891 averages speeds over 881–891 through 971–981. The center of that span is **931**, 40 frames (1.33 seconds) later.

| Lowest mean horizontal speed | Plotted at | Frames covered | Center |
|---|---:|---:|---:|
| Ground, 12.47 kt | 711 | 701–801 | 751 |
| Air, 33.99 kt | 891 | 881–981 | 931 |

[Pages 11–12](https://arxiv.org/pdf/2306.08773v2#page=11) discuss the timing and note that distance and heading affect it. Here the path stays fixed. Centering puts the lowest mean ground speed 31 frames after the first rotation marker at 720. The lowest mean airspeed moves from the middle of the shaded band (861–920) to 11 frames past it.

**Both averaging windows still overlap their respective rotations.** Each spans 3.33 seconds. Horizontal airspeed over 901–911 is 32.06 kt, close to the lowest individual value of 30.87 kt over 941–951. The averages alone can’t time a reversal.

To reproduce, put `Gimbal_LoS_main.py` and `Data_Banking-Az-nFov` together, create the `Figures` subdirectory and insert this after line 376, outside the loop. On macOS or Linux run `MPLBACKEND=Agg python Gimbal_LoS_main.py` with the defaults. The snippet accounts for the first two copied speeds and the shorter windows at the end.

```python
mid = (frame[1:-1] + frame[2:]) / 2
mid = np.r_[mid[0], mid[0], mid]
centers = [np.mean(mid[i:i + window]) for i in range(len(frame))]
for speed in (v2d, V2d):
    i = np.argmin(speed)
    print(frame[i], centers[i], round(speed[i], 2))
```

To test the [proposed timing correction](https://github.com/ypeings/Gimbal-UAP/issues/1), plot both curves against `centers` in the [two plot calls](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L387-L388) and leave the video markers fixed.
