**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Crosschecks.md.html)**

# Cross-checks on the measurements

These tests reuse the footage, including windows chosen after seeing it. Results are conditional on each stated model. [Run them](Reproduce.md) · [Original arguments](Claims.md)

![GoFast first gives 10 min 25 s between starts. Gimbal first gives 49 min 35 s across the hour.](../images/counter-order.svg)

*Read the first sample on the [GoFast](data/GOFAST.png) and [Gimbal](data/GIMBAL.png) displays. These are the shortest gaps in each order if the clocks ran together.*

## The contacts and the two clocks

The Navy crew’s fleet call, an overhead view recalled at debrief, and a distance attributed to the recording crew are different observations. Check [Graves’s chronology](data/graves-timeline.csv) against [his account and diagrams](https://ryangraves.substack.com/p/gimbal). The reported apparent wait and reversal in 2019 and approach within 10 [NM](README.md#terms-in-the-tests) in 2021 precede publication of the 3D solution. They deserve weight. The two expressions of confidence shown at [03:15](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=195s) come from Graves. His March 27, 2022 statement relays an approach to 6–8 NM. The later range estimates differ. He qualified the climb on March 18, 2022 and subsequently credited analysis for it. The [two displays](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=399s) and [later sequence](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=440s) are illustrations with the same visible clock. They cannot date the reversal.

On [AIAA slide 10](https://www.youtube.com/watch?v=8R34a9_sRKQ&t=1129s) Graves puts the illustrated observation within 10 NM. We matched the still to the Navy clip at approximately 17.15 s. His [March 14 sequence](https://x.com/uncertainvector/status/1503478901636358144) puts the 6–8 NM approach during use of the infrared display. No display switch marks either edge of the public excerpt. [Read the timing audit](Graves.md).

Read the first and last [GoFast](data/GOFAST.png) and [Gimbal](data/GIMBAL.png) samples captured every 30 frames. The 52:59 to 53:00 change is consistent with minutes and seconds. 52:45 minus 42:20 gives 625 seconds or 10 min 25 s between starts **if** these are the same running clock without intervening hour rollover. In the other order the modulo-hour difference is 2,975 s. This supports checking the same-flight claim. The clocks do not identify the crew or a radar contact.

The closing montage also shows [a redacted account](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=1200s). Compare the [2019 briefing summary](https://documents2.theblackvault.com/documents/navy/DON-NAVY-2022-001613.pdf#page=5) with the [paper, pages 3–4](https://arxiv.org/pdf/2306.08773v2#page=3). The descriptions support investigating the association. The authors attribute the range to the weapons systems officer through Graves. The public redactions prevent reading back that number.

| Source and date | Visible or attributed words | What remains to check |
|---|---|---|
| 2019 briefing, upper version of [Figure 1](https://arxiv.org/pdf/2306.08773v2#page=4) | “stable trackfile” then “gain a lock via the” followed by a black bar | Page 3 supplies the ATFLIR interpretation. The sensor name is obscured in this passage. |
| Same briefing, lower version | A formation, a return east and “nothing more was ever discussed or analyzed about the event after it occurred” | The return supplies no measured turn radius. The preceding redactions limit the scope of that closing sentence. |
| Graves, [2021 account shown at 03:44](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=224s) | An admiral was called and Graves learned much later of further reporting. | A debrief, subsequent crew involvement and a report up the chain are three different events. Look for a dated report and recipient. |

These are two redactions of a related account. Counting them as two independent confirmations would inflate the evidence.

The [paper on pages 11–12](https://arxiv.org/pdf/2306.08773v2#page=11) explicitly distinguishes an earlier apparent stop on the overhead display from later slow motion through the air. It gives the first turn a possible role in that sequence. The ground reversal at 771 follows the first midpoint at 722, precedes the second at 818 and precedes the third midpoint at 891 by about four seconds on the provisional alignment.

A continuous association between the near contact and the filmed target at the same time would contradict a 30 NM source. To test an alternative, show that the reported close approach happened at another phase or identify the moment when two tracks fell within the acquisition gate. Track history must cover both objects before and after any switch. An unobserved switch cannot be added merely because a jet fits the image.

## Which line bends?

[The presentation’s altitude comparison, with the red oval at lower right around the black curve](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=565s)

The [09:25 slide](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=565s) highlights the black hook and adjacent sightlines. The [paper diagram](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=496s) and [plot code](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L250-L261) identify black as the observing fighter. All 104 of its [z coordinates](data/figure6-tracks.csv) are zero. Its bend comes from the view of the plot. The modeled target is the **pink** line higher up. That line really does climb in the model. The highlight can misdirect a viewer. It cannot tell us what the presenter intended.

## How much does the upturn add?

[Red-line test](RedLine.md) · [Replay the turn with the dark patch held still](RedLine.html). This checks the arms and the patch separately across WMV 867–924. The following longer intervals answer a different timing question.

Use the [default horizontal ranges](data/figure6-height.csv). Provisionally pair model label L with WMV L−1. Treat the registered center as physical sightline elevation for this sensitivity test. With y positive down, set θ = −2° − y × 0.35°/428. At each endpoint height relative to the fighter is 6076.12 r tan θ in feet with horizontal r in NM. Recalculate holding θ fixed at the start of **each** interval. This isolates the part supplied by changing angle.

| Zero-based frames | Level | Implied gain | Gain if angle stays fixed | Added by angle | Paper gain |
|---|---|---:|---:|---:|---:|
| 0–1030 | Bank plus pitch | −39.6 ft | 226.2 ft | −265.8 ft | 262.7 ft |
| 0–1030 | Projected up | 200.8 ft | 226.2 ft | −25.4 ft | 262.7 ft |
| 820–940 | Bank plus pitch | 92.7 ft | 90.0 ft | 2.7 ft | 79.0 ft |
| 820–940 | Projected up | 80.3 ft | 77.5 ft | 2.8 ft | 79.0 ft |
| 860–920 | Bank plus pitch | 47.7 ft | 46.0 ft | 1.7 ft | 40.4 ft |
| 860–920 | Projected up | 41.3 ft | 39.7 ft | 1.6 ft | 40.4 ft |

[Full table](data/windows.csv) · [Calculation](scripts/windows.py). The comparison at 820–940 uses the original grid. The [Figure 9 panel matches](data/figure9.csv) use 818–938. The long-turn window approximates paper labels 861–920 on the ten-frame grid. The positive terminal sign survives either leveling **given near closure**. Its apparent confirmation mostly comes from that assumed closure. Finite cloud distance, wind and tracking offsets can change this conversion.

## Is the far rival actually receding?

Recompute separation at every fifth frame for the [15 distant turns](data/positions.json) by taking the Euclidean distance in meters divided by 1852. [Twelve finish farther away](data/turns.csv), including eight of eleven converged fits. Six recede at every sampled step, including three converged fits. These examples directly address recession, without identifying the specific simulation pictured at [01:55](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=115s).

The [45 comparisons](data/pairs.csv) reuse each distant fit three times. All 45 prescribed reversals touch parameter limits. [Allowing a negative cubic term in the speed rule](../Studies/Reconstruction/README.md#how-much-does-the-speed-rule-matter) leaves the turn ahead on both measures in 40 of 45 pairs. The solver reported no convergence for 22 refits. The [full survey](data/survey.csv) shows that even at 8 NM a turn beats the 8 NM prescribed reversal on both scores in 12 of 15 settings. Both motion and distance change in the far comparison. These reversals use a particular stop and climb parameterization. A controlled test of Figure 6 itself needs matched calibration freedom and a reserved section of the cloud record.

## Measure the edit itself

[13:17](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=797s) · [13:30](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=810s) · [Sampled border](data/border.csv) · [Patch in those pictures](data/edited.csv)

Read one main picture per second from 13:15 through 13:46. For the [lower edge](scripts/border.py) take the last bright pixel in each column of a 340 × 450 crop at (1400,590). Fit a line, reject residuals over five pixels and compare thresholds 6, 10 and 15. For the [patch axis](scripts/edited.py) use the closest connected component to the central target in a 160 × 140 crop at (1200,410), outside the enlarged insets. The central thresholds are >110 and <45. Angles below are relative to screen horizontal.

| Presentation second | Border counterclockwise | Patch clockwise | Patch clockwise from border |
|---:|---:|---:|---:|
| 802 | 26.10° | 21.73° | 47.83° |
| 805 | 30.02° | 19.24° | 49.26° |
| 814 | 33.95° | 15.12° | 49.06° |
| 823 | 36.72° | 13.03° | 49.75° |

Three visible advances, one pass. The patch moves less than the border. The second replay at [15:01](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=901s) and [15:36](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=936s) spans counters 0 and 700, beyond 20 seconds. Grayscale principal axes at these two instants give 20.80° and 12.64° clockwise. Thresholds >80 and <30, columns 1252–1304 and rows 460–509. The claim of literal stationarity in either reference is too strong. Use the native WMV series for the early 20-second test.

## Do cloud changes precede rotation?

For frames 0–499 the [RMS](README.md#terms-in-the-tests) departures of [flow and cloud band angles](data/leveled-motion.csv) from horizontal are 8.24° and 7.42° under additive leveling, 1.01° and 2.49° under projected up. The latter fits a horizontal prior better. A cloud band can slope and motion need not parallel a band. Neither is a calibrated horizon.

In the [original series at gray threshold 20](data/tracks.csv), compare the 20 frames ending on the last sampled frame before each 10% turn crossing. Projected up gives +0.61, +1.04, +1.00 and +0.27 px of rise. The first reverses to −0.87 px with additive leveling. These exploratory changes include the trend, tracking error and silhouette changes. [Values](data/cone.csv)

A different test looks for a one-frame disturbance in the **clouds**. Track a 16-pixel grid in the lower field, 31 × 31 Lucas–Kanade windows, one pyramid level beyond native, round-trip error under 1 px. Rotate each endpoint around (317.5,241.5) by its own proposed correction. Take the median upward motion. Of 431 frame pairs ending at one-based labels 601–1031, 44 end within five frames of a 10% crossing. With [OpenCV decoding](data/shifts_cv.csv), seven of nine projected upward shifts above 0.4 px lie inside those windows. With [FFmpeg grayscale](data/shifts.csv), eight of eleven do. The strongest nearby shift for the last event moves from 979 to 983, across the onset at 980. Two events are weak on the right. This is evidence worth testing for a camera disturbance. The selected windows, correlated samples, spatial asymmetry and sensitivity to decoding preclude a general claim about cause or precedence. [Code](scripts/shifts.py)

## Could seven fields be a reasonable scale?

Yes, for a particular geometric question. Suppose an uncompensated line at fixed cone angle α sweeps through roll R. Its endpoint separation is 2 asin(sin α sin(|R|/2)). For the first event take R = 9.38° from image rotation. With α = 14° from displayed azimuth alone the sweep spans 6.48 nominal display widths. Assuming a nose-aligned roll axis, pitch 3.6°/cos(bank), elevation −2° and a common azimuth reference gives α = 15.39° and 7.11 widths. The latter convention gives a minimum cone angle of 6.25° in the clip. The [other turns](data/cone.csv) show the sensitivity to assumed axis. Neither angle is a mechanical measurement. The third event lasts much longer than 0.3 seconds. [Calculation](scripts/pod.py)

This scale merits a servo test. It does not supply the residual demand on a fine mirror after simultaneous steering by the other axes. The [patent](https://patents.google.com/patent/EP2525235B1/en) distinguishes third axis TT from beam steering mirror 22A and mentions coordinated motion while staring. Search for “Staring with a square” and “back-scan”. Search-mode step-staring and roll steps during sustained target track are distinct operations.

The [controller model](data/controller/checks.json) uses eight parameters fitted to Gimbal. Its inner trigger is near 2° and the return goes about 0.33° across center. At frames 887–935 it predicts a rotation rate of 19.53°/s in magnitude. The measured rate is 24.36°/s.

In a separate [GoFast comparison](data/controller/gofast_windows.json), only the last of three predicted time windows contains a recorded shift within 30° of the predicted direction. The first has no recorded shift. The second has two, both more than 160° away. This tests the candidate model against the recorded detections. It cannot establish the actual ATFLIR control law or rule out other explanations for glare.

## Does size track the predicted distance?

Convert horizontal to slant range with r/cos θ. Interpolate on model labels, use provisional label = WMV frame + 1, calculate inverse squared range and compare first and last 30 successful frames in each polarity. These are **changes in area**, with + indicating growth.

| Mode | Fixed projected area at model ranges | Observed half-contrast area | Observed tenth-contrast area |
|---|---:|---:|---:|
| White hot | −5.1% | +8.9% | +6.8% |
| Black hot | +38.8% | +4.0% | +0.95% |

[Calculation](scripts/size_path.py) · [15, 30 and 50 frame windows and alternate alignment](data/size_path.csv). The +3 label experiment extrapolates the final two frames linearly. The scale mismatch survives. This checks a simple ruler assumption. Changing aspect, saturation, image processing or genuine maneuvering could all affect the footprint. A 10 m span subtends about 12.6 pixels at 30 NM. A distant-aircraft explanation must account for a black-hot major axis near 24 pixels under the same imaging conditions. A consumer demonstration or a different airborne camera cannot settle that comparison.

### Can the image really grow by 15%?

Yes. A direct [mask calculation](scripts/masks.py) on the WMV selects the largest connected region centered within 14 pixels of the crop center. At white-hot levels ≥110 and black-hot levels ≤47, take 21-frame median counts around frames 15 and 1015. Scale the latter by the ratio of the medians around 351 and 391, assuming the intrinsic footprint did not change there. This gives **14.67% area growth**. The 48 [threshold and normalization choices](data/masks.csv) give 8.94% to 19.31%. This supports the plausibility of the displayed effect. It cannot recover the authors’ masks. Within black-hot alone, the 0–47 region grows from 230 to 241 pixels between windows centered on 400 and 1000. The default path would give about 36.6% more area for constant projected shape.

### Does the conversion matter to path selection?

The paper uses a 10–20% closure band in its wind discussion. If inferred from apparent linear scale, reinterpreting the underlying measure as area maps the endpoints to 1−√0.90 and 1−√0.80, about 5.13–10.56%. Rebuild the observer and rays with the authors’ input table. For each horizontal track line through the initial 8 NM point, solve for the range where each ray intersects that line. Require all positive distances and no sign crossing in the line-normal component of the ray. The [grid](data/selection.csv) uses winds −70° through +70° in 5° steps and nine offsets. [Exact intersections](scripts/selection.py) retain 22 of 261 cases under the original limits and six under the transformed limits. The separate −35° wind, +15° offset example closes by 13.33% and passes only the original band. That is a selection sensitivity, not a new measurement of wind or uncertainty.

## Same motion at different distances

[Procedure](scripts/rivals.py) · [All pairs and checks](data/rivals.json) · [Input scores](data/survey.csv)

Hold the motion family, camera choice and environmental setting fixed. For every 32 NM turn, replace only the range tag in its name with 8 or 20. Compare root mean square errors in local cloud alignment and in the overall path. Report how often the 32 NM candidate has **lower** error. Converged means both solvers report success. An interior pair also has no recorded parameter at its limit.

| Other start | Local, all | Both measures, all | Both, converged | Both, interior and converged |
|---|---:|---:|---:|---:|
| 8 NM | 15/15 | 14/15 | 9/10 | 1/2 |
| 20 NM | 14/15 | 11/15 | 6/9 | 5/8 |

This ranks level turns at a prescribed airspeed. It is no evidence of distance by itself, because an object at a quarter of the range on the same lines of sight [gets the same two scores](../Studies/Reconstruction/README.md#the-scores-cannot-rank-distance) with an airspeed that varies. Eight of the ten converged 8 NM alternatives reach constraints. The two remaining comparisons share a camera model with six roll corrections. One favors the distant turn on both measures and one splits. These are variations on one clip. The counts give no odds of an encounter at a given distance.

### Can a receding source grow?

Use the nominal 32 NM bank-plus-pitch turn. Its distance increases at every sampled step, ending at 32.737 NM. Test a hypothetical resolved disk with its normal along the horizontal air heading. Read heading0_deg and target_heading_change_deg from the nominal archive’s Scene.json as specified in [the script](scripts/rivals.py). The start heading is −82.930° and the change is +14.809°. Dot the east, north and up vector (sin h, cos h, 0) into the normalized fighter-to-target direction. The resulting angle β falls from 28.87° to 9.85°. The relative angular area cos β / range² grows by **7.50%**. This establishes the sign possibility even under constant radiance. This fit has local error 6.40 px compared with 1.83 px under the more flexible camera correction. Neither model renders the actual thermal patch. A meaningful comparison needs the same track to predict clouds, intensity, outline and missing features.

### How fragile is the timing?

Only one of the 261 [wind cases](data/selection.csv) passes both bands. The six analytic intersections under the area transformation need not all be reachable on the original numerical grid. In the −20°, −20° case the maximum step is about 0.064 NM, exceeding 0.05 NM. As a direct test, [repeat the discrete search](scripts/selection.py) within ±0.05 NM of the previous range, in 0.0001 NM increments. Minimize the difference between the horizontal line angle and the prescribed direction, as in the authors’ code. Use an 8 NM start and 120 kt wind throughout. Add back wind to get air-relative velocity. Project velocities onto the track line and label the boundary between intervals of opposite sign.

| Wind from | Offset | Closure | Ground sign change | Air sign change | Lowest horizontal airspeed |
|---:|---:|---:|---:|---:|---:|
| −35° | +15° | 13.339% | 771 | 941 | 30.87 kt at 946 |
| −36.193° | +5° | 6.751% | 771 | 881 | 11.29 kt at 876 |
| −41.926° | +15° | 6.753% | 801 | 951 | 30.92 kt at 946 |

The [two alternatives](data/alternatives.csv) were chosen to show the same hypothetical 6.75% closure. In one the air-relative sign changes during the long turn at 868–925. In the other it changes afterward. Both initially recede. Velocities across the line can remain nonzero. A reversal of one component differs from a physical stop.

### Which disturbances survive a stricter test?

On the [two shift series](data/rivals.json), require both halves of the image to exceed 0.4 px upward in the same pair. Within ±5 labels of each turn’s 10% crossing, both decoders now retain **718 and 979**. In the five labels strictly before each crossing only 979 remains. Both also flag 698 and 725 away from the four windows. Requiring spatial agreement may miss a roll or localized event.

The table lists all upward shifts of the projected median above 0.4 px within five labels either way. Bold entries are strictly earlier than the crossing. The same label can occur in both decodes.

| Crossing | FFmpeg | OpenCV |
|---:|---|---|
| 718 | 718 | 718 |
| 813 | 813, 814 | 813, 814 |
| 868 | **863** | **863** |
| 980 | **979**, 981, 982, 983 | **979**, 982, 983 |

Four of the eight nearby FFmpeg shifts belong to the fourth event. Check the patch itself using the rise over 20 frames minus the rise in the previous 20. End at WMV 715, 810, 860 and 975 to avoid including the nearby peaks. Threshold 20 gives +0.73, +0.73, −0.04 and +0.31 px. Threshold 30 changes the last sign. This weakens a universal precursor claim.

For the fitted first late event, use [9.447° roll in 8.37 frames](data/controller/fit_late.json) and [16.007° nod](data/controller/checks.json). The same cone formula gives **2.602° or 7.435 fields in 0.279 s** at 30 fps. The calculation makes the mechanical question concrete. The fitted angles and the fixed-nod assumption cannot establish how far any actual mirror moved.
