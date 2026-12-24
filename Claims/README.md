**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Claims/)**

# Testing the case for a nearby maneuver

[Marik von Rennenkampff](https://www.youtube.com/watch?v=hk_cuDp3pY4) argues that the object was nearby, climbed and reversed course as its image turned. With [projected leveling](#terms-in-the-tests), the dark patch rises [about 2.6 pixels against the clouds](RiseMeasurements.md) during the long rotation. The ring in the aircraft symbol rises about 7.5 pixels. The footage alone leaves the distance, the timing of any radar reversal and the cause of the rotation open.

[Horizon arms and the dark patch at half speed](../Media/README.md#horizon-arms-and-the-dark-patch-at-half-speed) · [Full-size still](data/RedLine.png)

https://github.com/user-attachments/assets/4439c5bf-adcc-4348-b93e-91c23503d614

*Watch the gap between the white arms and the circle, then compare the dark patch with the clouds. [How the points are tracked](RedLine.md).*

[Reversal, downward pan and glare](Outcomes.md) · [94 presentation entries](Claims.md) · [Interactive reader](Reader.html) · [Findings](Findings.md) · [How to repeat the tests](Reproduce.md)

## Four questions

| Question | What the tests show |
|---|---|
| [How close was it?](Graves.md) | A slide places a still from the video alongside an account of being within ten nautical miles. The [witness records](GravesSources.md) give no synchronized range measurement. [Compare distances](Range.md). |
| [What rises in the picture?](RiseMeasurements.md) | The answer changes with the point tracked and the way the image is leveled. [Compare the display bars](HorizonBars.md) and [test their calibration](BarCalibration.md). |
| [Did the turn coincide with the rotation?](FrameTiming.md) | The speed averages in Figure 7 belong 40 model frames later than plotted. A ground reversal, minimum airspeed and rotation of the image occur at different times in the example. [Compare three intervals](ThreeIntervals.md). |
| [Can glare explain the changing outline?](Glare.md) | A fixed outline stretched and rotated misses part of the change. [Tests of a point source](Shape.md) reproduce some features but leave discrepancies. |

## Finding a calculation

Some plots and scripts identify tests by number. These links give the question behind each identifier.

| ID | Test | ID | Test |
|---|---|---|---|
| S01 | [The red guide and the horizon arms](RedLine.md) | S07 | [How the observer’s turn affects a reconstruction](Coryat.md) |
| S02 | [A level jet during the late rise](JetTest.md) | S08 | [When the climb, reversal and rotation occur](FrameTiming.md) |
| S03 | [One level jet across all 34 seconds](Straight.md) | S09 | [The symbol and the patch in a panorama](PanoramaRise.md) |
| S04 | [Three changes during the turn](ThreeWay.md) | S10 | [The symbol at fixed camera elevation](BankRise.md) |
| S05 | [What was happening by frame 900](BlackLine.md#is-900-the-onset) | S11 | [Cloud parallax at fixed camera settings](BankRise.md#add-cloud-parallax-with-the-assumed-camera-settings-held-fixed) |
| S06 | [Which line is circled in Figure 6](BlackLine.md#the-black-line) | S12 | [Where the image pivot goes](Pivot.md) |

[Equal intervals around the turn](Rise.md) · [Effect of a change in altitude](BarEffect.md) · [Limits of the Hornet comparison](F18D.md) · [Other checks](Crosschecks.md) · [Methods](Methods.md)

## Terms in the tests

- **Centroid** is the average position of the selected pixels. Changing which pixels count can shift it.
- **Normalized correlation** compares two patterns after adjusting their scale. A high score means the patterns are similar under that comparison.
- **RMS** means root mean square. Square each error, average the squares and take the square root. Large errors carry extra weight.
- **Projected leveling** rotates the picture so that the aircraft’s assumed up direction, projected into the image plane, points up on the page.
- **NM** means nautical miles. One nautical mile is 1,852 meters.

Check the [passage times](Passages.md) against the recording before quoting a speaker. The [frame key](RiseMeasurements.md#frame-numbers) explains the numbering used in the comparisons. [Gimbal overview](../README.md)
