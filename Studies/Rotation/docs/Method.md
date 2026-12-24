**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Rotation/docs/Method.md.html)**

[Gimbal rotation](../README.md) / Method

# From the recording to the angle

[Naval Air Systems Command](https://www.dvidshub.net/video/956955/gimbal-uap) dates the Gimbal recording to January 2015. The [Department of Defense authorized its release on April 27, 2020](https://www.war.gov/News/Releases/release/article/2165713/statement-by-the-department-of-defense-on-the-release-of-historical-navy-videos/). DVIDS posted its copy on March 31, 2025. Courtesy of Naval Air Systems Command via DVIDS. [Usage information](https://www.dvidshub.net/about/copyright).

![The measured long axis turns from about 23° clockwise at frame 850 to 40° counterclockwise at 950.](../../../images/patch-axes.svg)

*Each solid line shows the [five-picture median angle](../results/axis.csv) of the patch relative to the image horizontal. The line length stays fixed to isolate the turn.*

The [WMV measured here](../source/GIMBAL.wmv) is a recording of a processed infrared display. It has 1,031 pictures at 640 × 480, nominally 30000/1001 frames per second. The original sensor frames are unavailable here. Other encodings can differ. [WMV archive](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/) · [WMV file record](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/PROVENANCE.md#L97).

The WMV has 13,517,612 bytes. SHA-256 is `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd`. See the [code](../scripts/measure.py) for the decoder command and window selections.

## Repeat

Check that `python3 --version` reports Python 3.11 and that `ffmpeg -version` works. On macOS or Linux, open a terminal in the project folder and run these commands one at a time.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/measure.py
python3 scripts/check.py
```

The [measurement program](../scripts/measure.py) checks the video hash before decoding and writes `out/axis.csv` and `out/summary.json`. Save previous experiments elsewhere. The [checker](../scripts/check.py) compares these files with [the frame table](../results/axis.csv) and [the summary](../results/summary.json). Expect `All frame rows, summary fields and hashes agree.` This confirms the calculation on the supplied recording. The program runs FFmpeg with `-cpuflags 0`. Without it, FFmpeg uses fast code that rounds some brightness values differently on ARM and x86 processors. On x86 that changed 47 of the 9,270 angles, by up to 0.78°.

To try two other ways of measuring the patch, follow the [instructions for the alternative measures](../checks/README.md#repeat-the-checks). Those checks also need FFprobe and SciPy.

To redraw [the chart](../figures/axis.png), install `matplotlib==3.11.2` in the same environment and run `python3 scripts/figure.py`. The [plot program](../scripts/figure.py) reads the reference tables in `results/` and writes `out/axis.png`. [Values used in the plot](../figures/plot.txt).

## Pixel selection

1. **Crop the same area in every picture.** Decode in display order, preserving each picture. Take a 96 × 76 grayscale crop starting at column 272 and row 202, counted from zero. This area includes the patch even when it moves late in the recording. Leave the frames in their original orientation and position.
2. **Find the patch.** Count pictures from 1. In pictures 1–371, select pixels brighter than 110 on a 0–255 scale. Skip picture 372, where the display changes polarity. From picture 373 onward, select pixels darker than 15. Keep the largest group of pixels joined along edges or diagonals. Stop if it touches the crop boundary or contains fewer than 20 pixels.
3. **Measure its long axis.** Give each selected pixel equal weight. Let x increase to the right and y downward. Compute the covariance matrix of these coordinates. The long axis follows the direction of greatest spread. Its angle is half of `atan2(2 cov(x,y), var(x) − var(y))`, converted to degrees. The axis ratio is `sqrt(larger eigenvalue / smaller eigenvalue)`. A ratio near 1 means the shape is nearly round and its angle can be unstable. None of the comparison intervals crosses the ±90° boundary.
4. **Vary the pixel selection.** Runs 1–3 use the main cutoffs. Runs 4–6 use 85 and 30. Runs 7–9 use 135 and 5. For each pair of cutoffs, measure all rows, then even rows alone, then odd rows alone, counting from zero. Alternate rows can sample different moments. Keep their original two-pixel spacing. The spread across runs describes sensitivity to those choices. It gives no calibrated error bound.

## Time and reference angles

Take the median of the raw angles in each interval below, including both ends. Subtract the before angle from the after angle to get the signed change.

For each late turn, calculate `(five-frame median − before angle) / signed change` at each frame. Center the median on that frame. Start at the last frame of the before interval and stop at the first frame of the after interval, including both. Report the first frame where the fraction reaches or exceeds 10%, 50% and 90%, respectively. The 50% crossing marks half the angle change. It need not fall halfway through the elapsed time. Noise or continued motion can carry the fraction above 1 or below 0.

| Part | Before | After |
|---|---|---|
| Early, both polarities | 1–30 | 571–600 |
| Bright only | 1–30 | 341–370 |
| Dark only, early | 381–410 | 571–600 |
| First late change | 690–710 | 731–751 |
| Second | 785–805 | 835–855 |
| Third | 835–855 | 950–970 |
| Fourth | 950–970 | 1001–1021 |

The main bright-only change is +2.27° and the dark-only early change is +1.25°. This reduces the concern that switching polarity accounts for the entire early shift. Differences in contour, interlacing, changing aspect, compression and gain can still bias the axis. None of these numbers determines physical rotation.
