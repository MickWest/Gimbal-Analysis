**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/CloudArc.md.html)**

# Do Gimbal’s clouds show that the camera tilted down?

## Objection

Yannick Peings ([@The_Cholla, December 23, 2026](https://x.com/The_Cholla/status/2135848451724222965)) wrote

> Haven't read the whole thread but let's not forget cloud motion is off in Sitrec. [metabunk.org/threads/some-r](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-9#post-360671)
>
> It has an arching pattern that is much less pronounced in the video. Something to feed the AI too because details matter (downward camera motion acts to flatten the arc...)

**Earlier explanation, summarized.** In [post 277, December 19, 2025](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/page-7#post-359627), Peings described a two-part test. Pointing progressively lower straightened the simulated tracks. It also raised the cloud boundary behind the object, something he didn’t see in the recording. He suggested a finite cloud bank or fading infrared contrast. His X link goes to [post 357](https://www.metabunk.org/posts/360671/) about excess rotation in the stitched images. He [asked how we could distinguish image rotation from changing elevation](https://www.metabunk.org/posts/360844/).

## Answer

**Peings found a real discrepancy.** In the first two groups of tracks, starting at 54° and 53° left, the earlier simulation arches more than the recording. At 52° and 51° the order reverses. The consistent error is direction. All nine groups in the old replay run too steeply down and right.

[Our new 3D reconstruction](../Gimbal3D.md) reduces the typical direction error from 1.09° to 0.38° with the camera held 2.45° down. **The earliest bend barely improves.** At 54° left the median bow per 100 pixels of travel is 0.24 pixels in the recording, 0.62 in the old replay and 0.59 in that new run.

A downward pan can flatten a track if most of the change comes late in the crossing. A [simple rotation test](../Gimbal3D.md#follow-one-cloud) also improves the diagonal angle while leaving the bend unchanged. Neither the diagonal nor [the shape of the stitched panorama](Tilt.md#where-is-the-frame-at-20-seconds) settles how much the camera tilted. We have yet to reproduce the rotation of the cloud pattern itself independently.

In a **separate run** the camera tracks a turning aircraft and replays the observed target offsets. We measured [both crossings and the visible boundary in that movie](../Gimbal3D.md#does-the-cloud-edge-rise-behind-the-object). At our main brightness threshold the boundary stays below the object’s center in both panes. It moves differently late in the clip. At a fainter threshold and wider spacing the boundary reaches or passes the center in 25 Navy samples and two simulated samples.

## Outcome

**Q05 · Partly resolved · Internally checked · December 24, 2026 · Sitrec 2.227.0.** We improved the direction of travel more than the curvature. The new bank and camera sweep both use the recording. Neither run tests Peings’s continuous downward pan against all his observations at once.

The next comparison should vary only the timing and amount of downward motion, then score the tracks, rotation and boundary together. [Input uncertainties](../GimbalInputs.md) · [Report a correction](../Verification.md#report-a-correction). AI assisted with analysis, drafting and review.
