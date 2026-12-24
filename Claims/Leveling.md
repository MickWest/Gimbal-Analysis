**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Leveling.md.html)**

# How can we separate a change in pod elevation from image rotation?

## Question

[Zaine M. asked on Metabunk on 5 December 2025](https://www.metabunk.org/posts/358736/)

> How do we distinguish between, "there's a pod elevation change" and "the camera needs more rotation"

In a [follow-up](https://www.metabunk.org/posts/358783/) he asked how to tell which effect makes the clouds move through the image at an angle. He also questioned whether different cloud lines could be at different elevations.

## Answer

**We need a reference for level that we can check separately from the motion we are trying to explain.** Both a downward change in the sightline and an error in leveling the image can make a cloud feature move diagonally. Both can occur together.

![Reading right to left, the frame center drops 0.72 px with projected aircraft up and 6.06 px with bank plus pitch.](../images/leveling-step.svg)

*Start on the right. Both lines show the frame center moving left relative to the same clouds. The dashed line marks its starting height.*

Try this with the [first five-frame step](../Studies/Katana/docs/CloudStreaks.md). With the aircraft’s up direction projected into the camera view, the frame center moves 33.33 pixels left and 0.72 down relative to the clouds. Using bank plus pitch turns the step about 9° farther. That makes the same step go **6.06 pixels down**. Rotating the axes changes how much sideways motion we count as vertical.

[Compare the two animations at the same instant](Tilt.md#compare-the-two-animations). Over the full recording, the apparent drop is 0.361° with bank plus pitch or 0.035° with projected aircraft up. Both calculations use the same 8,179 matches. Neither requires the first and last cloud bands to be at the same height.

## What can we check separately?

The [direction of a streak in one picture](../Studies/Katana/docs/CloudStreaks.md#what-is-a-cloud-streak) can be measured without stitching that picture to the next. Projected up comes closer to the streak direction in 89 of the first 100 sampled pictures. Later it comes closer in only 35 of 107. This favors projected up early **if the streaks trace horizontal**. Tilted cloud structure or [blur](../Studies/Katana/work/cloud-motion/Texture.md) could change that interpretation. Consecutive samples share much of the same scene.

Even a correctly leveled panorama measures motion relative to clouds. The aircraft moves, and clouds at different distances shift by different amounts. [The viewing geometry](../Studies/Katana/docs/Interpretation.md) matters when converting that motion to a physical elevation change.

## Outcome

**22 December 2026 · Draft.** The apparent drop alone cannot establish how far the pod tilted. A calibrated horizon or synchronized camera attitude record would let us test the leveling independently. This answer brings together the [existing comparison](../Studies/Katana/docs/Rotation.md) and its [replication checks](../verification/STATUS.md). Mick West directed the investigation. AI assisted with the analysis and writing. [Challenges and answers](../README.md#challenges-and-answers)
