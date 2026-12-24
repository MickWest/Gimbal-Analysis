**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Katana/work/cloud-motion/Pitch.md.html)**

[Gimbal Katana](../../README.md) / [Rotation](../../docs/Rotation.md)

# Which pitch and which azimuth?

The projected-up result is **0.03451° down relative to the clouds** with the [published inputs](../rotation/NOTES.md#the-two-predictions). Keeping all 8,179 matches and using a constant nose pitch of 3.6° gives **0.01946°**. Changing the reference axes can bring the endpoints to within a few pixels of level. The video supplies no calibrated zero for this comparison.

![The opening frame has a 54° left azimuth, a minus 2° readout and a tilted pair of white arms.](../../figures/frame-0.png)

*The opening frame supplies display readings. To turn them into a camera orientation we still need a convention for the angles and an estimate of nose pitch.*

**Pitch** is the nose’s elevation above horizontal. **Angle of attack** (α) here is the angle from the air-relative velocity to the nose in the aircraft’s plane of symmetry. In a bank that plane tilts away from vertical. The published calculation uses `3.6° / cos B` as pitch, with bank B read from the display. The following test instead assigns that value to α and assumes horizontal air-relative flight with zero sideslip. Both uses of the formula are assumptions.

## Interpreting the same readings

Each entry is the apparent frame-center drop in degrees, positive down. In both columns we hold the sightline at −2° relative to local horizontal for calculating the leveling turn. We keep the displayed azimuth A positive to the right.

| Meaning of A | B about the direction of flight | B about the nose |
|---|---:|---:|
| Horizontal bearing from air velocity | +0.04727° | +0.04379° |
| Horizontal bearing from nose heading | +0.02288° | +0.01950° |
| Angle in the banked aircraft, from nose toward right wing | +0.00224° | −0.00092° |

The first column uses the three proposed angles of attack. The second preserves the original convention for bank. At frame zero, B is −22.514° and α is 3.897°. In the first column the resulting nose roll is −22.561° and pitch is 3.600°. The second gives −22.514° and 3.601°. That small difference matters when a panorama extends over 4,200 pixels sideways.

**How to calculate it.** Write N for the nose unit vector, U for aircraft up, V for the direction of air velocity and Z for local up. In both columns `V = N cos α − U sin α`.

- For the first column take V as horizontal forward. Bank Z through B about V to get W. Then `N = V cos α + W sin α` and `U = W cos α − V sin α`.
- For the second, apply pitch P and then roll B about N. Setting the vertical component of V to zero gives `sin P cos α = cos B cos P sin α`, hence `tan P = cos B tan α`.
- For the last row, turn N through A toward the right wing in the aircraft plane perpendicular to U. Tilt this ray toward U until its Earth elevation is −2°. The code checks the resulting azimuth and elevation.
- Project Z and U perpendicular to the ray. Use their signed angle as the leveling turn. The code checks it against the [original formula](../../scripts/orientation.py) and [refits the positions](../../scripts/registration.py) every time.

## A common roll offset

The published projected endpoint is `(x, y) = (−4208.994, +42.200)` pixels, with y down. Adding the same clockwise turn δ to every applied leveling angle gives `y′ = x sin δ + y cos δ`. Thus **+0.57444° clockwise**, from `atan2(y, −x)`, levels the endpoints. The path still departs from level by up to 0.01571° in between. Turning the opposite way gives 0.06902° down. Both refits preserve the 1.456 px RMS match error. Changing the bank reading is a [different test](../rotation/NOTES.md#how-close-to-zero).

These calculations show sensitivity to assumptions. They supply neither an instrument error estimate nor a confidence interval. Identifying the actual camera tilt would also require the display convention and the [change in cloud bearing](../../docs/Interpretation.md#even-a-perfectly-level-image-leaves-a-question).

## Repeat

After [setup](../../docs/VERIFY.md#from-the-video), run `python3 scripts/pitch_inputs.py` at the study folder. The [script](../../scripts/pitch_inputs.py) uses [display readings](../../results/display.csv) every fifth frame and [cloud matches](../../results/matches.csv). It writes `out/pitch_inputs.json` and compares it with the [reference values](../../results/pitch_inputs.json). Use `--fresh` after `python3 scripts/reproduce.py` to read both input tables from `out/`.
