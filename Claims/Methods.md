**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Methods.md.html)**

# Repeat the argument tests

[Claims](Claims.md) · [Inputs](source/claims.psv) · [Calculated values](data/checks.json) · [Return](README.md)

[What we measured directly in the edit and during the turn](Crosschecks.md) · [Rebuild from the two videos and study code](Reproduce.md)

Run at the Claims folder with Python 3.11. The two main programs use the standard library. Study tables are frozen inputs with their own conventions. These checks start from them. A comparison with a hypothesis or a conditional calculation does not stand in for the unavailable Navy records.

```sh
python3 scripts/build.py
python3 scripts/check.py
cmp out/checks.json data/checks.json
```

## Record

The [presentation](https://www.youtube.com/watch?v=hk_cuDp3pY4) runs 1,378.174 seconds in the 1080p AV1 copy used here. [File fingerprints](source/inputs.sha256) identify the encodes and subtitle files. The [passage index](Passages.md) uses the [start and end times](source/times.csv) of 515 overlapping caption cues. The last two cue end times extend past the recording. Playback links use cue starts. Slide times identify useful points in the video separately. The [chapter metadata](source/chapters.json) repeats 11:53. The index uses 12:53 for the section on testing glare, following the video description. Listen and check the speaker before quoting anyone.

The 720p copy runs 1,378.197 seconds. The [audio check](source/alignment.json) compares decoded mono at 8,000 samples per second. It matches two seconds starting 20 ms into each ten-second block, then correlates the aligned blocks. The 1080p copy lags by 12 samples. The two caption files agree after normalizing milliseconds. These comparisons check timing. Automatic captions can still be wrong.

For a local check with the [matching copies](Reproduce.md#from-the-recordings-and-authors-code), decode the presentation, extract the three frames used for the Figure 6 animation and shift checks, then compare the recordings, subtitles and cue times.

```sh
ffmpeg -v error -xerror -i local/Marik1080.mp4 -map 0:v:0 -map 0:a:0 -f null -
python3 scripts/stills.py
python3 scripts/media.py
```

The event record is the [Navy clip](https://www.dvidshub.net/video/956955/gimbal-uap), measured on this [WMV copy](https://www.metabunk.org/attachments/2-gimbal-wmv.40582/). Its 1,031 decoded pictures run at nominal 30000/1001 Hz. It is a recorded display. Use the [dated account table](data/graves-timeline.csv), including its qualifications, links and time locators. Read [Graves’s account](https://ryangraves.substack.com/p/gimbal), the [hearing](https://www.govinfo.gov/content/pkg/CHRG-118hhrg53022/pdf/CHRG-118hhrg53022.pdf#page=42), [written testimony](https://oversight.house.gov/wp-content/uploads/2023/07/Ryan-HOC-Testimony.pdf) and [AARO catalog](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/). Log speaker, event phase, what they actually saw, source of the range, units and date of recollection. Check the March 18, 2022 qualification about climb and the March 2023 Lehto discussion. Later testimony can test a story without being an input to the original video. No raw synchronized radar tracks, confirmed handoff, roster or flight log are in this record.

## Pan

[Additional measurements](Crosschecks.md#do-cloud-changes-precede-rotation)

[Katana cloud correspondences](data/matches.csv) · [Display](data/display.csv) · [Paths](data/orientation_paths.csv) · [Texture](data/streaks.csv) · [Flow](data/leveled-motion.csv)

Use 207 frames numbered 0 through 1030 by fives. Rotate each image around (317.5,241.5) pixels. The additive rotation is displayed bank b plus atan(tan(p) sin(azimuth)), with p = 3.6°/cos(b). The projected rule resolves aircraft up in the viewing plane at elevation −2°. Refit translations so the same 8,179 matched clouds coincide. The end ordinate times 0.35°/428 gives 0.361° and 0.035° down. The recovery from deepest center to end is 0.0048° and 0.0074°. Texture as level gives a third net drop of 0.069°. Each requires a reference assumption. Cloud distance, motion and parallax still matter.

[Figure 9](data/figure9.csv) uses a different observable. From WMV 818 to 938 the patch rises 4.56 pixels against matched clouds. The fixed-direction background predictions for 8 and 30 [NM](README.md#terms-in-the-tests) agree at all 25 rows because the two paths share directions. Inspect [the matched comparisons](data/pairs.csv) separately. A 32 NM turning family scores lower on local and path errors than the tested 4, 6 and 8 NM reversal families in all 45 pairs under 15 settings. Only 32 pairs report both solvers successful. These are restricted models and a reused video. The scores depend only on viewing directions, so they [cannot rank distance](../Studies/Reconstruction/README.md#the-scores-cannot-rank-distance).

## Geometry

[Additional measurements](Crosschecks.md#how-much-does-the-upturn-add)

Use signed relative height h and horizontal range r. Elevation is atan2(h,r). At fixed height, moving from −2° to −2.4° requires about 16.7% horizontal closure. The [six checks](scripts/check.py) give initial r, h in meters and their rates in m/s over 34.4 seconds. A distant level receding example rises 0.103°. Giving it 17 m/s descent instead yields 0.424° down. A distant level closing example falls 0.396°. These flat local examples isolate an implication. They have no azimuth, wind or cloud fit.

Keep the [near horizontal distances](data/figure6-height.csv) fixed and vary only the end elevation. The published model uses about 0.050° **up** over the clip and gains 263 ft. Constant height needs about 0.307° **down**. Taking the additive panorama literally as physical elevation gives about 40 ft of net descent with these distances. Projected up gives about 201 ft of gain. A late local climb can coexist with net descent. Compare like intervals before claiming corroboration.

## Track

[Additional measurements](Crosschecks.md#is-the-far-rival-actually-receding)

[Paper v2](https://arxiv.org/pdf/2306.08773v2) · [Authors’ pinned program](https://github.com/ypeings/Gimbal-UAP/tree/0ed79b37dafc5f263ee24102ba7cc41310e5180f) · [Track coordinates](data/figure6-tracks.csv) · [Speeds](data/model.csv)

The [Reconstruction study](../Studies/Reconstruction/README.md) supplies the 8 NM example. For each of the 103 finite horizontal positions at labels 11–1031, subtract the jet and normalize. Place a second object on that ray with horizontal depth interpolated linearly between the same endpoints. Use the same elevation for height. Multiply horizontal increments in NM by 10,800 for knots at 10 frames per step and 30 frames/s. The minimum sampled speeds are 3.33 and 126.87 kt. This construction addresses uniqueness from directions and endpoints alone. It does not fit the rest of the encounter. The paper’s first object coordinate is missing in this table.

The ground-track component reverses at the boundary 771. The minimum average horizontal airspeed at label 891 uses ten intervals from 881 to 981, centered at 931. Compare the ten midpoint and speed means. The along-line air component changes sign at 941. The minimum airspeed interval is 941–951 at 30.87 kt. Inside the long-turn band 861–920 a ten-frame interval reaches 32.06 kt. Aligning first pictures provisionally puts turn three about 50% complete at 891 and 97% at 931. The paper describes 1,034 pictures. Neither alignment nor a radar clock follows from that average.

## Axis

[Additional measurements](Crosschecks.md#measure-the-edit-itself)

[Rotation angle series](data/axis.csv). Clockwise is positive. Use one-based labels. Compute medians on 1–30 and 571–600. The patch changes +3.46° in the frame. Varying thresholds and row parity gives +2.32° to +4.98°. Within white-hot and black-hot alone the changes are +2.27° and +1.25°. Use the four before/after windows in [the script](scripts/check.py) and first crossings of the centered five-frame median at 10, 50 and 90%. The half-change labels are 722, 818, 891 and 983. The third change covers 65.2° counterclockwise over a turn whose 10–90% span is 1.90 s. Windows were selected after inspection.

Subtract the common screen correction to put the patch in the proposed level reference. Early changes become −6.88° or −13.49°. Subtracting the transformed border cancels that correction. Flow direction in the additive picture changes about +7.37° between the same windows. The comparison is sensitive to what is tracked and what is called level.

## Size

[Additional measurements](Crosschecks.md#does-size-track-the-predicted-distance)

Compare [the slide](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=496s) with Figures 6 and A2 and pages 10 and 22 of the linked paper. A fixed projected area scales as inverse squared distance. Increased count by 15% then means 6.75% closure. If the increase refers to width, closure is 13.04%. The printed 8 to 6.8 NM implies 15%. Distinguish rounded labels, the default code and the measurement. The original ImageJ table, threshold, masks and polarity adjustment are missing.

[Gimbal-IB6830-Attenuation measurements](data/gimbal_blob.csv) allow a separate sensitivity test. Within each polarity compare the first and last 30 successful rows. Half-contrast median area rises from 152.5 to 166 pixels in white-hot and 211.5 to 220 in black-hot. The long dimension increases in the first and decreases slightly in the second. A fixed-width Gaussian cut at a fixed threshold has area proportional to log(peak/threshold). A peak ratio change from 2 to 2.22 produces 15.06% more area without any closure. These measurements do not reproduce the authors’ missing settings. Geometric resolution is 2 atan(width/(2 range)) divided by the nominal angular pixel scale. Detection also depends on aspect, contrast and blur.

## Optics

Use two angles entering a common derotator. Adding −10° to 10° and 30° leaves their 20° difference unchanged. If the second has turned 5° upstream, the final difference becomes 25°. Identify the image stage and whether an angle describes a texture, a velocity or an axis. Translation with a time-varying direction can change flow angle with no image rotation at all. The [full quotation slide](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=861s) matters.

## Pod

[Additional measurements](Crosschecks.md#could-seven-fields-be-a-reasonable-scale)

[Patent](https://patents.google.com/patent/EP2525235B1/en) · [Slide](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1104s) · [Correspondence at 18:38](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1118s). Search for “singularity” and “tracking an object”. Compare ordinary AA/BB operation with the example AA/TT switch. The actual build, axis alignment and servo law remain unverified. Seven 0.35° fields in 0.3 s correspond to 2.45° and 8.17°/s on the sky. Compute internal demand from the difference between required and delivered coarse pointing after projection, then apply optical gain. The origin of the stated field count and the actuator limits are missing. A conditional reconstruction of the scale is possible. The smooth demonstrations and animations carry no synchronized roll telemetry.

## Expert

Read the [three panels](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1184s) from left to right, separating original text from annotations. Record proposed mechanism, knowledge of this unit, source material seen and qualifications. The letters have redactions. The correspondence as presented can be inspected. Authorship, representativeness and production applicability require independent documentation.

## Joint

Test four combinations of near or distant source and physical or optical rotation. Treat the range testimony as an external constraint only to the extent that track identity and phase are established. Cloud drop and recovery reuse the same registration. The reconstruction uses a selected path family, range and cloud-informed directions. Axis measurements use other pixels from the same clip. A track history with time, position, altitude, uncertainty and sensor association would test the range and timing. A matched instrument pass with measured roll, internal pointing and known target attitude would separately test the optical mechanism.
