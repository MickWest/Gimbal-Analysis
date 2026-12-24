**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/timing/docs/TwoStops.md.html)**

# Can one nearby path match both the first bump and the long rotation?

## Question

On 22 December 2026, [Yannick Peings (@The_Cholla)](https://x.com/The_Cholla/status/2135507451994640516) wrote

> Witnesses said we saw an object stop/reverse on radar, within 10Nm, this path exists and there even is a solution where ground speed = 0 at 1st bump, and air speed =0 at long rotation.
> All in all we think this is a remarkable match, it's what Marik is pointing out.

**Our question about the claim.** Can one path within 10 NM give both horizontal stops at those times, and does the timing identify a real reversal? Peings [described the published path as one example](https://x.com/The_Cholla/status/2135476107541438935) and [disclaimed a frame-exact correlation](https://x.com/The_Cholla/status/2135486261804638695).

## Answer

**Yes, for horizontal motion.** In one reconstruction the object reverses over the ground at frame 721 and through the air at about 874, early in the long rotation. It stays within 6.4 nautical miles (NM) and is climbing at both reversals. The three posts give no settings for the two zeros. The examples below are ours. The separate [claim about a ground reversal during the long turn](../../../../Claims/Outcomes.md#reversal-and-rotation) calls for a different test.

![The first image turn spans 718–724 and the long one 868–925. Modeled ground velocity crosses zero at 720.8 and air velocity at 874.5.](../../figures/pair-timing.png)

*The shaded bands mark turns measured in the video. The dots show the modeled motion along the wind direction.*

The strongest point in favor of a real reversal is that [Ryan Graves described a pause, a reversal and an approach within 10 NM](../../docs/Graves.md) before the published reconstructions. His [2021 slide](../../../../Claims/Graves.md) puts “within 10nm” over a still from this video. Of the six possible ways to pick two of the four late turns in order, only the first and third work on our main grid.

What limits the inference is that the wind connects the two stops. Once we get the first one in the right place, the second already falls in a narrow interval near the start of the long rotation. A [simulated level jet](../../../../Claims/CloudStops.md) also gives both timings when reconstructed nearby. Its close fit to the clouds depends on six fitted camera roll values. **The match shows that a nearby reversal is possible. It gives us little leverage for deciding whether one occurred.** The account gives us no radar times for the two events to compare with the video.

## One path, two reference frames

Start at 6 NM. Set a 120-knot wind from −26° relative to the F/A-18’s initial heading. Constrain the ground track to lie along that wind. Measure the first and third turns from 10% to 90% of the change in the patch’s angle. Compare the [measured turns](../../../Rotation/docs/Method.md) with the [modeled speeds](TwoStopsMethods.md) in the opening graph.

At the first crossing the object has stopped horizontally over the ground. It still moves through the air at 120 knots. At the second it drifts with the wind at 120 knots over the ground. The model is climbing at about 9 and 13 knots respectively. Neither is a complete stop in three dimensions.

The dots represent ten-frame intervals. We estimated the crossings between dots. With these settings the [authors’ program prints 731](TwoStopsMethods.md#why-does-the-original-program-print-731), the end of the first reversed interval, 721–731. A separate [continuous calculation](TwoStopsMethods.md#can-the-zeros-be-exact) fits both horizontal zeros directly.

### Which bump?

If “bump” means the patch first jumping upward, the 6 NM example is slightly late. The upward movement peaks at 718, while the change in angle is halfway through at 722. **Seven** settings match that first upward excursion and the long rotation. One continuous fit puts the two stops at 718.5 and 871.5, so it meets either definition of the first event. We selected those times before fitting two parameters to them.

![The first upward excursion above one pixel spans 717–719. The first angular turn spans 718–724. The ground crossing in the 6 NM example falls inside only the latter.](../../figures/pair-bump.png)

## How remarkable is the timing?

We varied starting distance and wind direction. Of 5,781 settings, 4,478 passed the geometry and direction checks. Of these, **454** also finished 10–20% closer, the comparison used in [Figure 5](https://arxiv.org/pdf/2306.08773v2#page=10). Among those 454 paths, 27 put a ground reversal in the first turn, 114 put an air reversal in the long turn, and **19 did both**. Five of the 19 reverse just once in each reference frame. The others briefly change direction again over the ground.

The top plot asks what we gain from the second timing. **All 27** paths that match the first turn put their first air reversal between 864.6 and 874.5. The long turn starts at 868 and reaches halfway at 891. Eight miss the start by less than four frames. The other 19 get in by less than seven frames. The two events test different points on the same velocity curve. [Rounding to the nearest frame](../../../../Claims/CloudStops.md#a-fraction-of-a-frame) increases the joint count from 19 to 23. A fraction of a frame cannot distinguish a hit from a miss in the video.

![Each dot marks the air reversal for one of 27 paths selected by the first turn. All lie close to the start of the long turn. Shifting both windows 20 frames earlier gives 48 matches.](../../figures/pair-selection.png)

The lower plot tests how special the observed timing is. Move both windows earlier by two thirds of a second, keeping their widths and separation, and the same search finds 48 matches. Move them ten frames later and it finds none. A 1% change in the assumed speed of the observing jet also changes the count sharply. [Other choices and failed tests](TwoStopsMethods.md#how-sensitive-is-the-count)

**19 out of 454 is not a chance probability.** The grid favors paths aligned with the wind because that makes zero horizontal airspeed possible. Neighboring settings give similar answers. We looked at the turns before searching and have no probability distribution for the actual range, wind, path or rotation times.

## Can the match occur when the source never stops?

Here we know the answer because we made the data. A simulated level source starts 23.51 NM away. It keeps moving at about 101 knots over the ground and 180 knots through the air. Reconstruct its directions as if it started at 9 NM on a line along the wind. The apparent reversals fall at **722.1 and 887.3**. Straighten the observer’s route between the same endpoints and both disappear. The 9 NM reconstruction misses the earlier upward bump. Starting it at 9.2 NM instead gives 718.3 and 886.2, meeting both definitions.

![The true simulated speeds stay above zero. The same source seen by a turning observer gives two apparent zeros on the near line. A straight observer route gives neither.](../../figures/pair-control.png)

We chose this [control](TwoStopsMethods.md#what-the-control-tests) to look for a counterexample. Its directions differ from the published ones, and it fits the vertical cloud motion poorly. The shaded bands come from Gimbal. The simulation supplies no image rotation. It shows how the geometry can produce the timing without a real stop. It cannot identify the source or explain the rotation.

**[Does this still work with a good fit to the actual clouds?](../../../../Claims/CloudStops.md)** Only conditionally. With the original camera leveling, the straight-flight search predicted a fall where the video shows a rise. A 24.34 NM level flight gives apparent stops near 722 and 868 when reconstructed at 7.35 NM. Its vertical error falls from 50.32 to 0.68 pixels RMS when we apply six roll values fitted to the same cloud motion. The apparent stops stay put.

## What about the Figure 7 correction?

Peings’s point about changing the settings holds. Keeping the 8 NM start and ground line fixed, a 7° change in wind direction puts the lowest **average** horizontal speeds at 721 and 911. They are still 11.9 and 21.8 knots. A [second setting](TwoStopsMethods.md#what-if-a-minimum-is-enough) moves both minima a full 40 frames earlier. The [original calculation](Model.md) still places its averages 40 frames before their centers. Adjusting a path and correcting the graph answer different questions.

A synchronized track tying the radar contact to the image, or independent range and wind measurements that fix the path before comparing times, would make this a stronger test. Peings’s settings, his definition of the bump and the velocity samples on either side of each stop would let us check his particular solution.

**Draft · 22 December 2026.** [Repeat the test](TwoStopsMethods.md) · [What reviewers found](../../../../verification/TwoStops.md) · [Challenge a result](../../../../Verification.md#report-a-correction)

## Outcome

**22 December 2026 · Draft.** The timing sequence is possible. Its relation to the reported radar track remains open. The correction to the original graph stands. Mick West requested the comparison. AI agents ran the analysis, prepared the article and checked the calculations. [Calculations and data](TwoStopsMethods.md) · [Review record](../../../../verification/TwoStops.md) · [Questions and responses](../../../../Responses.md)
