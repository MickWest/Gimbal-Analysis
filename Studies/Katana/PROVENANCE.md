**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/PROVENANCE.md.html)**

[Gimbal Katana](README.md) / Source record

# What went into the calculation?

## S1 · The recording

[`source/GIMBAL.wmv`](source/GIMBAL.wmv) is the 640 × 480 WMV release, 13,517,612 bytes. This is a copy of the public recording, with audio. The analysis uses the video stream only. Neither unprocessed sensor frames nor the original calibration are available here.

![First grayscale frame of the analyzed WMV showing the bright patch and the 54° left reading.](figures/frame-0.png)

*This is [frame 0](figures/frame-0.png) after the grayscale conversion used for the measurements. The source recorded the display markings along with the clouds.*

- [Naval Air Systems Command’s Gimbal listing](https://www.dvidshub.net/video/956955/gimbal-uap) dates the recording to January 2015 and gives its duration as 34 seconds. The [All-domain Anomaly Resolution Office](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/) identifies a U.S. Navy F/A-18 crew in its Gimbal entry.
- The [Department of Defense authorized release on April 27, 2020](https://www.war.gov/News/Releases/release/article/2165713/statement-by-the-department-of-defense-on-the-release-of-historical-navy-videos/). The March 31, 2025 date on the Navy listing is when DVIDS posted that copy.
- [Archived WMV on Metabunk](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/) · [Archive notes](https://www.metabunk.org/threads/original-flir1-gimbal-and-go-fast-ufo-raw-video-files.10802/). Compare the file hash below before measuring another copy.
- SHA-256 `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd`, matching the [IB6830 study’s WMV record](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/PROVENANCE.md#L97).
- Courtesy of Naval Air Systems Command via DVIDS. [Usage information](https://www.dvidshub.net/about/copyright). No endorsement implied. The DVIDS download may have different encoded bytes.
- [Extraction](scripts/extract.py) reads in display order with FFmpeg. There are 1,031 frames at a nominal 30000/1001 frames per second. The [first](figures/frame-0.png) and [last](figures/frame-1030.png) pictures are full frames after the same grayscale conversion used for analysis. See [run details](results/run.json) for the hash of all the grayscale frames in sequence.

## S2 · Labeled examples from S1

[`source/azimuth.csv`](source/azimuth.csv) pairs 62 frame numbers with an integer azimuth on the display. Negative means left. The examples were chosen inside runs of the same reading where possible. The last reading, 7° right, lasts only two frames. Compare the [enlarged crops](figures/labels.png) and [final digit check](docs/Checks.md#the-last-azimuth-reading). These annotations come from S1. The [method](docs/METHOD.md) explains how to replace them. The image-only fit doesn't use these readings.

SHA-256 `e6bda216614f36daa5efdaebaba97f53832a8f890c5c2bee3144122d6772fa2c`. Line endings are LF.

## S3 · The statements tested

- Marik von Rennenkampff, [*The “Gimbal” UFO — New Findings Falsify Prosaic Explanations*](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=288s), around 04:48–05:26 and 20:29–20:49. The description here paraphrases his argument. The analysis uses S1, never a screen capture of the presentation.
- Zaine M., [7 December 2025, post 97](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-3#post-358921) on the 0.37° estimate, field of view and effect of closure, and [4 January 2026, post 335](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-9#post-360465) on removing bank and camera tilt. The numerical implementation here makes explicit choices for that procedure. It doesn't purport to be the original stitcher's code.
- The 0.35° scale, 428-pixel image width and 3.6° baseline pitch are assumptions for this comparison. The [related study's limitations](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md#what-this-shows-and-what-it-does-not-show) also discuss the angular scale.

## S4 · Where the leveling rules came from

- In August 2022 Logicbear [described a camera that turns in the aircraft’s wing plane and then tilts](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276183). See [the implementation discussion](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276284) and [the shorter vector form](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276445). The projected-up calculation implements this geometry.
- In November 2025 Logicbear [distinguished that calculation from the earlier Sin Cos approximation](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/#post-358424). [Zaine M.’s reply](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/#post-358429) discusses GoFast, elevation and pitch. [The comparison here](docs/CloudStreaks.md#which-formula-is-which) distinguishes both calculations from applying full bank plus a pitch correction.
- The [three-method movie](../../Media/README.md#three-ways-to-level-the-panorama), pixel examples and tracking plots derive from S1. The [scripts and reproduction steps](docs/VERIFY.md#cloud-streaks-and-motion) use no footage from the presentation or forum posts.

https://github.com/user-attachments/assets/4a42d924-1ca8-4ece-9df6-f648a9c153eb

The presentation and forum contributions remain their authors' work. [Reuse terms for this project](LICENSE).
