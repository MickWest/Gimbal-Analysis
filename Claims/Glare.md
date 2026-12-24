**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/Glare.md.html)**

# Could the shape be glare?

[Reader](Reader.html#C33) · [Size and contrast](Methods.md#size) · [Rotation](../Studies/Rotation/README.md) · [Optical tests](Shape.md)

**A hot engine could produce an elongated patch larger than the engine. The difficult part is the changing shape.** As the patch turns, one side sticks out farther, the image becomes rounder, and then it lengthens again. A simple oval spinning in place misses both changes. A physical object, its thermal emission and an optical effect could all contribute.

![Nine enlarged crops of the Navy video from frame 100 to 1020](data/shape-examples.png)

*Look at frames 800, 880 and 960. The protrusion moves from lower left to below the center to lower right. These are selected crops at seven times display scale with brightness multiplied by 1.6 for viewing. The first two use white-hot. The measurements below use the underlying video.*

## What could vary as the glare turns?

Consider two effects. First, an optical error changes the light distribution as the pod points in different directions. A brighter tip on one side and a dimmer one on the other can move a few pixels across the brightness threshold without much change in total area. Second, unequal magnification along two fixed directions makes the turning patch appear broader at some angles than at others.

The [empirical model](Shape.md) approximates much of the black-hot change, including growth of the protrusion while the patch barely turns. The measured angles are inputs. The model assumes an area transfer and uses a fitted stretch. A [separate optical simulation](Shape.md#can-a-point-source-make-an-uneven-image) gives an uneven image of the right scale but too much area growth. No evidence directly measures the proposed distortion in this pod.

Test the two effects [together](Shape.md#further-controls). The same stretch applied to the clouds worsens the direction fit under fixed calibration. The proposed relation between asymmetry and pointing misses a difference at 6° left and right. At almost equal area the patch still grows more uneven. The final decline and white-hot structure remain unexplained.

## What favors an optical contribution?

- A hot spot can dominate an infrared image while cooler wings blend into the background. At the nominal scale, a projected 10 m span is about **13 pixels at 30 [NM](README.md#terms-in-the-tests)**, against **47 at 8 NM**. Missing wings pose a stronger challenge nearby. Resolving a span geometrically still requires enough contrast to see it. The [aircraft montage](https://www.youtube.com/watch?v=hk_cuDp3pY4&t=664s) lacks the controlled ranges, aspect and gain needed to establish a constant glare-to-wingspan ratio. The [IB6830 comparison](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/README.md) used a different camera and four widely spaced engines.
- Display processing matters. The median black-hot patch has **74%** of its half-contrast pixels near the display limit. The white-hot median is zero by that test. The bright rim around the black patch could reflect edge enhancement. The recording cannot determine whether the detector itself saturated. Clipping alone supplies no preferred angle.
- An asymmetric blur formed before the optics rotate the image can turn against the stabilized scene. The [3.46° early drift](data/checks.json) rules against a pattern perfectly fixed to the delivered picture. The [cloud disturbances](Crosschecks.md#do-cloud-changes-precede-rotation) near later turns suggest camera motion, which could also occur while tracking a maneuver. We lack an independent record of the pod angles.

## Where the simple models fail

| WMV frames, zero-based | Long / short axis | Area, pixels |
|---|---:|---:|
| 385–715 | 2.22 | 214 |
| 730–815 | 2.23 | 216 |
| 890–980 | 1.83 | 214 |
| 1004–1030 | 2.03 | 220 |

**Changing proportions.** Each row gives the median ratio and median area within the half-contrast outline, all in black-hot. A rigidly rotated image would keep its proportions. A fitted change in optical stretch follows much of the variation. An extra stretch along a fixed display direction can fit it too. Neither mechanism has been verified on this pod.

**Unequal ends of the short axis.** The longer projection turns with the image and grows to roughly two display pixels in the earlier detailed analysis. For a point source in focus, a pupil that only blocks or transmits light produces a pattern symmetric under a 180° turn. A lopsided opening by itself cannot explain this feature. This follows from the [intensity formula](https://wp.optics.arizona.edu/visualopticslab/wp-content/uploads/sites/52/2016/08/Section1.5Notes.pdf#page=11). A real pupil function has conjugate Fourier values at opposite coordinates, hence equal intensities. A wavefront error combined with an asymmetric pupil, a displaced secondary image, or a structured heat source could break that symmetry.

A model that takes the four turn times from the film cannot independently predict those times.

**The most informative test** would film a known aircraft through the same pod at measured distances and aspects, retaining gain, focus, gimbal angles and image rotation. Predict the area, protrusion, early drift and four turns together before checking additional passes. A close source could still generate glare. An optical explanation would leave identification and distance to be established separately.

## Check the measurements

- [Shape calculations](scripts/shape.py) use the [saved measurements](data/gimbal_blob.csv) and [produce this table](data/shape.csv). Take the major and minor axes from second moments of the connected patch at half peak contrast. Use the per-frame ratio before taking the median. Near the display limit means at least 98% of the available contrast. The angular scale assumes 0.35° across 428 display pixels.
- [The new asymmetry check](scripts/asymmetry.py) uses the WMV with three fixed black-hot cutoffs. It measures skewness, the third standardized moment of pixel positions along the short axis pointing toward the lower half of the screen. At cutoff 30 the median rises from 0.010 at 385–450 to 0.241 at 730–815 and remains 0.249 at 940–980 after the large turn. [Cutoffs 15 and 47](data/asymmetry.csv) preserve this pattern. This checks imbalance in the outline. It does not estimate the protrusion in pixels or distinguish an optical effect from source structure. The windows were chosen with the footage in view.
- [Repeat the optical calculations](Shape.md#reproduction) and [check the measured outline](Reproduce.md#check-the-shape).
