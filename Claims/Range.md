# What would a different encounter time have to explain?

[Timing evidence](Graves.md) · [Witness chronology](data/graves-timeline.csv) · [Survey comparison](Crosschecks.md#same-motion-at-different-distances) · [Calculation](scripts/range_check.py)

The witness accounts constrain possible encounters. The cloud fits alone leave both nearby and distant paths open. A synchronized range measurement would distinguish them.

## Three possible histories

1. **One contact at close range during the video.** A time-tagged 6–8 [NM](README.md#terms-in-the-tests) range reliably correlated with the filmed source would directly conflict with the 32 NM trajectories. This would establish proximity at that instant. Body attitude and acceleration would still need independent tests.
2. **One contact, a close approach at a different time.** Test the elapsed time and relative motion. The full span from picture 0 to 1030 at 30000/1001 frames per second is 34.368 seconds. Changing separation from 32 to 8 NM in that span requires a mean closing rate of at least 2,514 kt. Even 30 to 10 NM takes 2,095 kt. If the absolute range rate were limited to 600 kt, the 24 NM change would take at least 144 seconds. At 1,200 kt it would take at least 72 seconds. These rates are illustrations. There is no measured speed bound here. The comparison requires both ranges to refer to the same pair of aircraft or objects. All 3,105 sampled distances across the [15 distant turning trajectories](data/positions.json) lie between 31.53 and 33.37 NM. None includes a close pass in the released clip. Extending a specific fit outside the clip would require the actual time available, headings and a feasible maneuver.
3. **Different sources.** A credible close radar contact and a distant thermal source could coexist. A distinct-source explanation needs more than missing data. Reconstruct where and when their bearings, elevation, cue uncertainty and acquisition gate permitted the association. Check the selected track before and after lock. The existence of multiple contacts alone does not establish a switch.

A stable track makes a persistent detection more credible. It does not independently supply range, sensor identity, the duration of a lock or the time of closest approach. The distinction between a synchronized reading and a report of an approach matters on both sides of the comparison.

## How much separation do the clouds provide?

Each row pairs trials in the [saved broad survey](data/survey.csv) using the same turning model, camera family and environmental setting. The individual fitted parameters can differ. In this table both optimizers reported success. Compare the **median of paired differences** in local root mean square error, other distance minus 32 NM. A positive value favors the 32 NM turn. The last column requires a smaller error in local cloud motion and the path of the stitched image together.

| Other initial range | Local advantage at 32 NM | Lower local error | Lower error on both |
|---:|---:|---:|---:|
| 6 NM | 2.087 px | 11/11 | 10/11 |
| 8 NM | 0.623 px | 10/10 | 9/10 |
| 12 NM | 0.133 px | 9/9 | 7/9 |
| 20 NM | 0.020 px | 8/9 | 6/9 |

The counts alone obscure how small some differences become. Of the ten converged 8 NM pairs, two avoid active parameter limits on both sides. Their local advantages for 32 NM are 0.330 and 0.348 px. Their path scores split. Within this family larger distances fit better because every turn must hold a prescribed airspeed and height. The clouds record only the directions to the source, so they [cannot supply that preference](../Studies/Reconstruction/README.md#the-scores-cannot-rank-distance).

Exclude the nominal setting. The distant turn wins local error in all nine remaining converged comparisons and both metrics in eight. Just one avoids parameter limits on both sides. The [full calculation](data/range_check.csv) also includes all trials, interior pairs and two historical time blocks excluded from the local motion objective. Those blocks were already examined during earlier work and entered feasibility checks. They are useful diagnostics with no claim to blind validation. The stitched path and individual alignments share pixels. Neither multiple metrics nor repeated fits create independent encounters. The turn model assumes a smooth heading change at constant altitude and airspeed. The source survey also tested separate constant-heading and stop-and-climb families. There is no new trajectory fit here.

From the Claims folder run `python3 scripts/range_check.py` then `cmp out/range_check.csv data/range_check.csv`. The program prints the timing bounds and sampled range limits. The survey design is documented in [survey/METHODS.md](../Studies/Reconstruction/survey/METHODS.md), sections on the grid, local objective and path comparison.

## Two checks on the individual questions

**When would pursuit become visible?** Use the horizontal coordinates of the [default example](data/figure6-tracks.csv). Its modeled object moves back 0.0033 NM in the first second after label 771, 0.0536 NM by label 891 and 0.2206 NM by label 1031. At the paper’s 30 frames per second, that last interval is 8.67 seconds. Detecting a change in the sign of a computed velocity and noticing pursuit of a group on a display are different observations. Under illustrative thresholds of 0.10 and 0.20 NM, the first qualifying samples are labels 941 and 1021. That leaves 3.0 and 0.33 s for witnessing pursuit. A fair test needs the displayed scale, reference frame, track history, update rate and positions of the other contacts. A freeze in a displayed symbol would not by itself establish zero speed.

**How much adjustment does the cloud fit require?** For both converged 8 versus 32 NM pairs away from parameter limits, each fit has 14 active parameters, including six smooth roll corrections. In the nominal pair the largest absolute extra roll is 8.55° at 8 NM and 1.56° at 32 NM. For the other pair it is 8.73° and 2.62°. The distant examples need less correction to the assumed camera orientation. This is a fitted quantity. Its importance depends on independent calibration of the instrument.

## Does the best cloud example predict growth?

Test cloud motion and aspect on the same path. Apply the identical projected rear-disk calculation to the actual simulated endpoints. Assume a horizontal normal along the air heading and a fixed resolved disk. Projected angular area scales with the cosine of the viewing angle divided by the squared distance. These are the nominal runs with six fitted roll corrections unless specified otherwise.

| Start | End | Disk area change | Local cloud error |
|---:|---:|---:|---:|
| 8 NM | 8.86 NM | −12.55% | 2.18 px |
| 20 NM | 20.93 NM | −9.75% | 1.85 px |
| 32 NM | 32.80 NM | −0.011% | 1.83 px |
| 32 NM, bank plus pitch | 32.74 NM | +7.50% | 6.40 px |

The nominal fit with 1.83 px error predicts almost no change. The earlier example with +7.50% predicts the right sign at the cost of much larger cloud error. The 8 NM turn in this comparison also recedes and does poorly on this test. It differs from the 8 NM closing reversal in the paper. These are checks on a geometric assumption. They do not model extracted thermal area, image polarity changes, radiance or saturation, and they provide no aircraft identification.

[Six endpoint records with original scene hashes](data/turn-endpoints.json) · [Results including the other interior pair](data/aspect.csv) · [Calculation](scripts/aspect.py)

Run `python3 scripts/aspect.py` and compare out/aspect.csv with data/aspect.csv. To repeat extraction from the restored ZIP archives, use the commands below. The source directory is optional for the standard tests.

```sh
python3 scripts/aspect.py ../Studies/Reconstruction/survey/results/survey
cmp out/turn-endpoints.json data/turn-endpoints.json
cmp out/aspect.csv data/aspect.csv
```
