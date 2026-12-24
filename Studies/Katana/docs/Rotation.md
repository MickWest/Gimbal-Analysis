**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/docs/Rotation.md.html)**

[Gimbal Katana](../README.md) / [Checks on the panorama](Checks.md)

# Why do the rotations disagree by 26°?

Imagine turning a print on your desk. One way to align the clouds calls for almost 30° of turn from the first picture to the last. Correcting for the aircraft’s bank and pitch calls for about 4°. **The 26° difference describes how far the pictures turn in their own plane.** Small differences in rotation between neighboring pictures add up over the whole strip.

The **0.36° drop** measures something else. It describes how far the center of the view appears to move down across the clouds. Change the rule for leveling the pictures and the drop falls from 0.361° to 0.035°. A second tracker gives nearly the same split.

![Relative turns from frame zero, measured streak direction against two predicted horizons, and the resulting apparent drops](../figures/rotation.png)

*Top, the rotations after subtracting the first value in each series. Middle, the gray dots come from individual images. A predicted horizon slopes the opposite way to the rotation that would level it. Bottom, frame-center displacement relative to the clouds from the start, assuming 0.35° across 428 px, positive downward. [Plotting code](../scripts/rotation_figure.py)*

## What each method measures

| Method | What determines the turn? | First frame | Last frame | Change | Apparent drop |
|---|---|---:|---:|---:|---:|
| Free cloud fit | Rotate and slide the frames to make the cloud patches overlap | 0° by choice | −29.94° | −29.94° | No absolute level |
| Bank plus pitch | Use the full displayed bank plus the proposed pitch correction | −25.67° | −30.01° | −4.34° | 0.3612° |
| Projected up | Project the aircraft’s up direction into the camera view | −16.51° | −30.16° | −13.65° | 0.0345° |

Clockwise rotations applied to each picture are positive. All three use the same 8,179 matches. For the last two rows, each rule sets the rotations before we refit the positions. Both use the same baseline pitch, direction readings and scale. [Original fits](../results/summary.json) · [New fits](../results/orientation.json) · [Frame table](../results/orientation.csv).

Compare the **changes** in the first two rows. We set the first angle of the free fit to zero, so the similar final angles hide a difference of **−29.94° − (−4.34°) ≈ −25.60°**.

## Why the two leveling rules differ

Look straight ahead and bank the aircraft. You expect the horizon to tilt by the bank angle in a body-aligned view. Now look horizontally 90° to the side of the nose with zero pitch. Banking around the nose changes how much of the aircraft’s up direction points along the sightline. Its projection into that side view stays vertical. The simple bank-plus-pitch rule still applies the full bank.

That is a substantial difference in Gimbal. At the start, the camera looks **54° left**. With the same assumptions about pitch, the two corrections differ by **9.16°**. Near the end, the camera looks nearly forward and they differ by only **0.15°**. Replacing bank plus pitch with projected up narrows the 25.60° gap by about **9.31°**. A gap of about **16.30°** remains between projected up and the free fit. These figures compare models. How much of the difference comes from camera rotation remains open.

The projected-up calculation assumes a particular relationship between the aircraft, sightline and displayed image. An optical or electronic system can rotate the image differently. [The equations and sign checks](../work/rotation/NOTES.md#the-two-predictions) let you test that assumption or substitute a different one.

## Why the downward movement changes so much

The panorama is over 4,000 pixels long. A small tilt of its axes turns some horizontal motion into vertical motion. For example, take a 100-pixel step to the left and rotate it 9° counterclockwise. Its vertical component becomes about **16 pixels down**.

Apply that calculation to each of the 206 short steps in the projected path, using the changing difference between the two corrections. No new patch matching is involved.

| Contribution to the extra drop in the bank-plus-pitch path | Pixels down |
|---|---:|
| Horizontal movement projected onto the changed vertical axis | +400.09 |
| Change in the vertical component of the original y movement | −0.39 |
| Remainder after refitting | −0.20 |
| **Actual difference between the two fitted paths** | **399.50** |

At the assumed scale, **399.50 × 0.35 ÷ 428 ≈ 0.327°**. The difference is almost entirely accounted for by the choice of axes. By the midpoint, frame 515, the horizontal contribution is already 363 pixels. This explains why the drop is most conspicuous early. [Step-by-step calculation](../work/rotation/NOTES.md#turn-each-step) · [Cumulative columns](../results/orientation.csv).

## Why the free cloud fit turns farther

A rigid alignment has only three ways to move a picture. It can slide left or right, slide up or down, and turn. If some clouds slide farther than others, a small rotation can make them fit better. Repeating this over hundreds of steps can produce a large accumulated turn.

**We can see the accumulation directly.** Start with the bank-plus-pitch correction. Measure the small remaining turn between each successive pair of sampled frames. The average forward turn is only 0.121° per five frames. Apply the reverse turns to align the images. Over 206 intervals these sum to **−24.93°**, close to the **−25.60°** from the joint fit. That calculation explains where the discrepancy builds up. It doesn’t tell us whether the turning is camera roll.

Repeat with projected up. The extra turns now sum to **−15.62°**. Add each rule’s own turn and both chains give **−29.27°**. This agreement is automatic. Each intermediate picture contributes a rotation in one pair and the opposite rotation in the next. [The cancellation](../work/rotation/NOTES.md#measure-the-local-turn) means this check cannot independently validate either leveling rule.

**The matched points do not move as a perfectly rigid picture.** Let each small group of patches stretch or shear as well as rotate. In a rigid picture, horizontal and vertical lines turn by the same amount. For pairs 15 frames apart under the additive rule, the average fitted horizontal line turns **0.28°** while the vertical line turns **0.89°**. This disagreement also appears with projected up. The estimates depend on frame separation, patch selection and matching errors. [Per-pair data](../results/flow_gradients.csv) · [How to repeat the calculation](../work/rotation/NOTES.md#measure-the-local-turn).

**A controlled test shows how the fit can be fooled.** Give the solver points with a known −13.65° change in orientation. With rigid motion it recovers −13.65°. Make lower points move sideways a little more, as nearer clouds might when viewed from a moving aircraft. With a shear comparable in size to the early measured average, the fitted turn becomes **−22.04°**, even though the planted turn is unchanged. Doubling that shear gets close to −30° but produces more shear than observed. [Control and limitations](../work/rotation/NOTES.md#plant-a-known-rotation).

So a rigid fit can absorb differential motion as rotation. This test does **not** establish that cloud parallax accounts for all the discrepancy. Other possibilities include changing cloud texture, bias in the accepted matches, and a different actual image rotation. The precise physical split is unresolved.

## Is there a check that does not use the motion?

[See the original pixels with and without pointers](CloudStreaks.md#what-is-a-cloud-streak) and [compare the streaks with separately measured motion](CloudStreaks.md#which-way-do-the-patches-move). The [pitch convention](../work/cloud-motion/Pitch.md) matters for interpreting the small residual.

In one picture at a time, find the direction along which the brightness of a cloud patch varies least. That gives an estimate of the direction of the streaks without using patch motion or camera angles. The middle graph shows the result.

You can check the sign on [the first picture](../figures/frame-0.png). The [first data row](../results/orientation.csv) gives a streak angle of 15.496° clockwise from horizontal. Rotate the picture by −25.668° and the streaks slope back about 10.17° past level. Rotate it by −16.511° and the remaining tilt is about 1.0°. The last frame is much less useful for distinguishing the two rules because both predict about the same angle.

If these streaks tend to lie parallel to the horizon, **projected up is the better of the two tested leveling rules**. The root mean square difference between streaks and predicted horizon is **2.25°** for projected up and **5.36°** for bank plus pitch. The difference is most visible early. After removing one constant offset per series, the RMS differences are 2.17° for projection, 4.07° for the additive rule and 5.83° for free rotation.

The ordering for the two leveling rules survives changes in image smoothing and measuring alternate video rows separately. [Controls and results](../work/rotation/NOTES.md#measure-streaks-in-one-frame-at-a-time). The clouds need not be horizontal. Streak direction can change across the scene. Blur, compression and a preferred cloud direction can all bias this check. It uses different information in the **same** footage. It supplies no independent calibration.

## Does another tracker get the same result?

The two drop estimates barely change. A separate program found corners in the cloud texture and followed them from frame to frame using optical flow. It reused the recording, display readings, leveling formulas and final position solver.

| Tracker | Accepted points | Total turn, free fit | Drop, bank plus pitch | Drop, projected up |
|---|---:|---:|---:|---:|
| Original templates | 8,179 | −29.94° | 0.3612° | 0.0345° |
| Optical flow, 31 px | 19,062 | −26.06° | 0.3632° | 0.0363° |
| Optical flow, 41 px | 20,789 | −27.90° | 0.3631° | 0.0361° |
| Optical flow, 51 px | 19,816 | −28.62° | 0.3628° | 0.0359° |

[Code](../scripts/track_check.py) · [Outputs](../results/track_check.json) · [Control and shared assumptions](../work/rotation/NOTES.md#repeat-with-a-different-tracker). The tracker changes the free turn by several degrees. It barely changes the much larger difference between the **two drop estimates**.

## What can we conclude about a downward pan?

**Neither 0.361° nor 0.035° establishes how far the camera panned.** The larger drop repeats with bank plus pitch. Projected up gives roughly a tenth as much and better matches the streaks overall, especially early in the recording. The streaks give us no calibrated horizon.

For example, a common clockwise change of only [0.57° in the projected axes](../work/rotation/NOTES.md#how-close-to-zero) would make those endpoints level. Neither model measures the change in cloud bearing as the aircraft moves. In the [level-flight example](Interpretation.md#which-sign-applies-here) that change would increase the true depression required for an apparent drop, by an unknown amount. None of these alternative values is a confidence limit.

To go further I’d want a recording in the same display mode with a visible horizon or independently known attitude and pointing. Test the rule through a comparable bank and azimuth sweep, including the middle, before applying it to Gimbal. With that reference, model cloud depths, observer motion and possible target paths and [compare their predicted motion in the images](Interpretation.md#what-would-rule-out-a-distant-jet). The angle calculated here cannot by itself settle the target’s distance.

[Reproduce this investigation](VERIFY.md#rotation-study) · [Experiment details](../work/rotation/NOTES.md) · [What has been checked](../verification/STATUS.md)
