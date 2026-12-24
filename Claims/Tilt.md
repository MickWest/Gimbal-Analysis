**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Tilt.md.html)**

# Does the Gimbal panorama show a 0.4° camera tilt?

## Question

> Assuming a 0.35° AN/ASQ-228 ATFLIR field of view (i.e., “NAR” FOV with 2X zoom), calculate the approximate downward tilt of the camera (to tenths of a degree) as the F/A-18 closes on the object below it (2° ATFLIR angle of depression) in the 6-8 nautical mile flight path described in the attached AIAA/arXiv paper. Due to uncertainty about the cloud line, ignore the paper’s assumptions.

Prompt shown in the two screenshots accompanying [Marik von Rennenkampff’s post, 22 December 2026](https://x.com/MvonRen/status/2135522588554383781). [Shared ChatGPT exchange](https://chatgpt.com/share/6b2b0a4d-3e78-83ea-9903-aeb2ff348811?ogimg=plain) · [Paper](https://arxiv.org/pdf/2306.08773v2#page=11)

Marik wrote

> Two separate AI models find that the camera would tilt down ~0.4° in the anomalous 6-8 nautical mile path observed on radar by aircrew and found in 3D recreations.
>
> A ~0.4° downward tilt is what we found in the stitched panorama.

## Answer

**At 20 seconds, the modeled target is still farther away than at the start. By then, our bank-plus-pitch panorama already shows 98% of the net drop.**

If a target stays a fixed height below you, it has to come closer than its starting distance before you need to look farther down. In the [Figure 6 reconstruction](data/tilt.csv), the range starts at 8.00 nautical miles (NM), increases to 8.24 NM, then starts to fall.

At 20 seconds the range is **8.05 NM**. That puts the sightline **0.013° higher** than at the start under the fixed-height assumption. Yet the frame center has moved **0.353° down** against the clouds, out of **0.361°** for the whole clip.

![At the 20-second mark the blue panorama curve has nearly leveled off at 0.353° down. The orange fixed-height sightline is still 0.013° above its starting angle.](data/Tilt.png)

*Follow the dotted line at 20 seconds. Blue shows the frame center against the clouds. Orange shows the direction to a target at a fixed height below the jet. The range falls below 8 NM only after about 21 seconds.* [Full-size graph](data/Tilt.png) · [Compare the other paths](#when-does-the-nearby-path-close)

Suppose we take the curved panorama literally. Starting 2° below horizontal and keeping the height difference fixed, the target would have to be **about 6.8 NM away by 20 seconds** to explain that drop. The [calculation from 8 to 6.8 NM](#what-did-the-two-ai-answers-calculate) gives **0.4°** after rounding, but the modeled approach would produce the drop too late.

## Compare the two animations

Watch the range in the overhead view. Gold follows the frame center against the clouds. Green follows the calculated sightline at a fixed height difference. Both animations pause at **26.53 seconds** to show frame 600, **20.02 seconds into the Navy recording**.

[**Bank plus pitch**](../Media/README.md#panorama-drop-and-range-with-bank-plus-pitch) · The gold curve is nearly flat by the time the range falls below 8 NM.

https://github.com/user-attachments/assets/9e876a5d-4221-429f-9b4e-ab4b98c41214

[**Projected aircraft up (Jet Up)**](../Media/README.md#panorama-drop-and-range-with-projected-aircraft-up) · Change only how we level the frames. The apparent drop shrinks to **0.041° at 20 seconds** and **0.035° at the end**. The apparent agreement with 0.4° disappears.

https://github.com/user-attachments/assets/db14158b-ecd2-4399-938d-ca53fef34e43

## Where is the frame at 20 seconds?

![Two panoramas of the Navy recording. Frame 600 is 432.2 pixels below the starting center with bank plus pitch and 50.4 pixels below it with Jet Up.](data/TiltPanorama.png)

*Read from right to left. The dashed lines mark the starting height. The arrows measure the drop at frame 600.* [Full-size panoramas](data/TiltPanorama.png) · [207 frame positions](data/orientation_paths.csv) · [Navy recording](../Studies/Katana/source/GIMBAL.wmv)

We reconstructed both panoramas from the same 8,179 cloud matches. We don’t have the individual frame positions from Marik’s stitch. Repeating the calculation with just the 4,626 matches through frame 600 gives the same two drops to three decimal places.

[**The Katana study explains how to level the frames**](../Studies/Katana/README.md#four-ways-to-choose-level). Early [cloud streaks and tracked motion](../Studies/Katana/README.md#what-can-we-check-in-the-video) favor Jet Up if both are roughly horizontal. There is no clear natural horizon. Even with perfect leveling, [the clouds shift as the F/A-18 moves](../Studies/Katana/docs/Interpretation.md#which-sign-applies-here), so neither panorama directly measures camera tilt.

## What did the two AI answers calculate?

The [shared answer](https://chatgpt.com/share/6b2b0a4d-3e78-83ea-9903-aeb2ff348811?ogimg=plain) holds the height difference fixed, setting aside the [climb in the paper](https://arxiv.org/pdf/2306.08773v2#page=12). The other screenshot gives the same rounded answer but omits the intermediate steps. With a starting depression of 2° and horizontal distances of 8 and 6.8 NM, the calculation is

```text
height difference = 8 × 6076.12 × tan(2°) = 1,697 ft
change = atan((8 / 6.8) × tan(2°)) − 2° = 0.3526° down
```

ChatGPT printed 4,249 ft in one step. Correcting that error gives a final depression of 2.353°, so **0.4° down** survives rounding. Using slant distances gives 0.3531°. The field of view only enters when converting image displacement to degrees.

**The height assumption matters.** Let the target gain 250 ft relative to the fighter over the same distances and the drop falls to **0.006°**. Conversely, any target starting 2° below horizontal and closing by the same fraction at a fixed height difference gives the same 0.3526°. That includes a change from 32 to 27.2 NM in this simple geometry.

## When does the nearby path close?

The [crew account](Graves.md) supports testing a nearby target. The [8 and 6.8 NM distances](https://arxiv.org/pdf/2306.08773v2#page=11) come from an illustrated reconstruction. We have no synchronized radar ranges for those frames. The [released program](https://github.com/ypeings/Gimbal-UAP/blob/0ed79b37dafc5f263ee24102ba7cc41310e5180f/Gimbal_LoS_main.py#L161) ends at **6.93 NM**. Its ranges give 0.307° down at fixed height difference. The paper’s own elevation assumption gives about 0.05° up.

Could a different nearby path get the timing right? Of [190 eligible paths](../Studies/Reconstruction/timing/docs/TwoStopsMethods.md) starting at 6–8 NM and closing by 10–20%, **74** give a final drop rounding to 0.4° at fixed height difference. They form the orange band in the [graph](#answer). At 20 seconds they span **0.100° up to 0.036° down**. None approaches the blue curve. [Saved paths](../Studies/Reconstruction/timing/results/paired/grid.csv)

That test leaves other flights open. Following the blue curve literally at the default ranges would require the target to [lose about 313 ft relative to the fighter](Crosschecks.md#how-much-does-the-upturn-add) by 20 seconds, then recover most of that height. The [elevation display is rounded](https://arxiv.org/pdf/2306.08773v2#page=8), and the [aircraft symbol](HorizonBars.md) lacks a [confirmed vertical speed calibration](BarCalibration.md) for the fighter.

## Can a distant flight give the same apparent drop?

**Yes.** This is our follow-up to the [earlier claim about a distant jet](../Studies/Katana/PROVENANCE.md#s3--the-statements-tested). In a [previously fitted straight, level flight](Straight.md#how-much-does-calibration-matter) starting at 24.71 NM, the sightline ends **0.0007° higher**. The simulated panorama drops **0.366° with bank plus pitch** and **0.039° with Jet Up**.

![The simulated and video panoramas follow similar curves throughout the clip under bank plus pitch. The simulated sightline stays nearly level.](data/TiltJet.png)

We kept the [earlier settings](data/straight-fit.json), centered the target and predicted where each matched cloud feature would move. We then stitched those predicted positions under both leveling rules. The last column gives the root mean square vertical error over 207 frame centers.

| Earlier straight flight | Sightline change | Bank plus pitch, 20 s → end | Projected up, 20 s → end | Bank plus pitch vertical RMS |
|---|---:|---:|---:|---:|
| Video | Unknown | 0.353° → 0.361° | 0.041° → 0.035° | Reference |
| 23.51 NM, original camera settings | 0.095° down | 0.332° → 0.377° | 0.020° → 0.051° | 18.34 px |
| 24.71 NM, one pitch and one roll offset | 0.0007° up | 0.349° → 0.366° | 0.036° → 0.039° | 3.91 px |
| 24.33 NM, six fitted roll corrections | 0.033° down | 0.354° → 0.361° | 0.042° → 0.034° | 0.93 px |
| Same 24.33 NM flight, corrections removed | 0.033° down | 0.301° → 0.321° | −0.011° → −0.006° | 48.80 px |

Compare the last two rows. Removing six fitted roll corrections changes the apparent drop while the sightline stays identical. Even the original camera settings give a rounded 0.4°, though the curve fits poorly. The plotted flight uses a pitch at the 2° search limit and a 0.42° roll offset. These [fits used the same video](Straight.md#how-much-does-calibration-matter). They show why the drop cannot exclude a distant flight. They cannot establish which flight occurred.

## Repeat the check

From the repository root, with FFmpeg and the [Claims packages](requirements.txt) installed, run

```sh
(cd Claims && python3 -B scripts/tilt_jet.py --plot out/TiltJet.png)
(cd Claims && python3 -B scripts/tilt_panorama.py out/TiltPanorama.png)
python3 -B Claims/scripts/tilt.py --plot Tilt.png
python3 -B -m unittest discover -s tests -p test_tilt.py
```

The [panorama check](scripts/tilt_panorama.py) uses 0.35° across 428 pixels. We provisionally pair zero-based WMV frame 600 at 30000/1001 frames per second with model label 601 at 30 frames per second. The [nearby calculation](scripts/tilt.py) uses the declared 8 NM start because the first model point is missing. [104 samples](data/tilt.csv) · [Coordinate check](../tests/test_tilt.py) · [Distant calculation](scripts/tilt_jet.py) · [207 samples](data/tilt-jet.csv)

To rebuild the [animations](scripts/tilt_movie.py) in `Claims/out/tilt/`, use FFmpeg with libx264. Add `--dejavu` for the fallback font.

```sh
python3 -B Claims/scripts/tilt_movie.py --render
python3 -B Claims/scripts/tilt_movie.py --render --jet-up
```

## Outcome

**22 December 2026 · Draft. Updated 23 December to show the timing first.** The fixed-height arithmetic stands. The timing and the alternative leveling rule both weaken the proposed match. Tilt and range remain open. Independent camera calibration and synchronized range and height data could settle the comparison.

Mick West directed the investigation. AI assisted with analysis, code and writing. [Checks](../Verification.md) · [Questions and responses](../Responses.md)
