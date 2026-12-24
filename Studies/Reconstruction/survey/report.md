**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/report.md.html)**

# What can the Gimbal video tell us about the target's path?

**The wider search finds several ways to reproduce parts of the video. It does not yet identify the target's distance, its three-dimensional path or its physical nature.** The useful result is a clearer map of which assumptions help a reconstruction, which observations it still misses, and what would make the competing explanations distinguishable.

This survey compares **450 configurations**, covering initial distances from 2 to 120 nautical miles, three target-motion families, three camera-orientation models and five shared environmental/calibration settings. It then refines **18 cases** to fit local cloud motion and the accumulated cloud panorama together. The repository includes the code, observations, complete score tables and 18 refined scenes. Five [separate archives](../../../Media/README.md) hold the individual broad-search fit records.

![Selected source frames showing the target, clouds and display](figures/SourceContactSheet.png)

[The analyzed recording without sound](../../../Media/README.md#the-analyzed-recording-without-sound) ([YouTube](https://www.youtube.com/watch?v=RLeNXzluE8M)). These are source images. The path animations and reconstructed cloud panels below are simulations.

## The basic difficulty: the camera moves too

Imagine filming a distant light through a car window while the car turns. The light can stay near the center of your picture because you turn the camera to follow it. Meanwhile, the landscape slides behind it. That slide depends on the motion of the car, your camera's rotation, the landscape's distance and the light's motion.

The Gimbal reconstruction has the same difficulty in three dimensions. The aircraft carrying the camera turns. The camera follows the target. The clouds move with wind and sit below the aircraft. A small change in camera orientation can partly compensate for a change in the proposed target path. An assumed wind or cloud height can change the answer again.

The fit therefore does not read a target path directly out of the pixels. It proposes a scene, predicts where cloud features should move, and compares those predictions with the recording. A good match means the scene is compatible with some observations under its assumptions. To identify a path, competing scenes must fail for reasons that survive reasonable changes in those assumptions.

## What is the “Katana”?

The Katana is the bent shape of a panorama made by lining up the clouds in successive frames. Each frame is moved and rotated so that its clouds overlap those of neighboring frames. The frame centers trace a curve, rather like the line joining the centers of photographs laid across a table.

![The source cloud panorama](figures/SourceKatana.jpg)

For the particular source-feature selection and registration used here, the curve's largest bend away from the straight line joining its ends is about **136 pixels**. The endpoints are about **4,224 pixels** apart. Rotating the whole finished panorama on the table cannot straighten its bend. That part is unambiguous.

The physical interpretation needs more care. Separately rotating different input frames, changing the selected cloud features, or changing their weights changes the registration problem. Real three-dimensional clouds can have depth-dependent motion, while the panorama approximates each frame's placement with only a rotation and translation. Different feature samples can therefore lead to different best-fitting rigid paths.

![Why a fixed physical scene can yield different registered paths](figures/SamplingDependence.png)

This is why we compare the entire path, not just its maximum bend. We also distinguish two tests: registering predicted motion at the **same source patch locations**, and registering the **pixels of newly rendered cloud images**, whose feature extractor may select different patches. Passing the first does not guarantee passing the second.

The Katana is useful because small, coherent motion errors can build into a visibly wrong curve. It is not independent evidence in addition to the cloud motion: both calculations use the same clouds. Its shape by itself does not supply an independently calibrated physical camera tilt or target distance.

## What the broader search tested

The target families were a straight, level air-relative path; a smoothly turning, level path; and a path that slows to a horizontal stop, reverses and permits a smooth late climb. A fitted climb amplitude can be zero. All three were tested at all ten initial slant distances: the straight-line camera-to-target distance at the start, not necessarily the closest approach. The two level-flight families use prescribed air-relative speed. The stopping family instead specifies ground-relative horizontal speed; it can still move vertically at its horizontal stop. Target wind changes its calculated airspeed, not its fitted ground path. “Stop and climb” is a restricted mathematical family, not a claim that every nearby hypothesis has that form.

The camera alternatives were two restricted orientation laws and one of those laws with six adjustable smooth roll values. Roll means rotation around the direction the camera is looking. The last alternative has more freedom, which can absorb differences between target paths. It should not receive credit as though those fitted rotations had been measured independently.

The five shared settings comprise the nominal assumptions, three joint variations of winds, field of view, temperature, pitch and relevant target settings, and a zero-wind comparison. Every setting was applied to every distance/family/camera combination. This makes matched comparisons possible. Three joint variations in many dimensions are still a sparse sensitivity check, not a complete uncertainty analysis.

![Cloud-motion error across ranges, target families and camera alternatives](figures/RangeMotion.png)

A pixel is one small square in the original image. **Local motion RMS** measures the typical size of the prediction error, with large misses weighted more heavily. The vertical axes use a logarithmic scale: equally spaced steps represent multiplication, so large and small errors fit on one plot. Lower is better. It does not translate directly into a target-distance uncertainty.

Across the complete search, **87 of 450 configurations** have an all-match local-motion RMS of at most 3 pixels. That is a chosen cloud-only benchmark, not a measured noise threshold. It includes different path families at different ranges; it does not mean that 87 explanations reproduce the whole video.

At the nominal settings, the best training-motion examples are a straight path starting at 20 NM, a turning path at 32 NM and a stopping path at 12 NM. Their all-match cloud RMS values are approximately **2.06, 1.83 and 2.14 pixels**, respectively. Their whole-path Katana errors are very different: approximately **29.9, 33.8 and 138.8 pixels**. The nominal stopping example sets the optional climb to zero. Under zero-wind assumptions, the best training-objective stopping example moves from 12 to 20 NM. The preferred range therefore depends on supplied assumptions.

All 450 selected configurations pass the independent geometric checks, including retrospective checks of the 17 early cells fitted before the Earth-obstruction gate was added. That says nothing by itself about image fit or aircraft performance. **287** selected fits meet an optimizer stopping condition; **163** reach their numerical budget without that success flag. **312** contact at least one adjustable-parameter bound. These limitations remain in the published table rather than being hidden by reporting only successful runs.

![Accumulated registered-path error across the same comparisons](figures/RangeRegisteredPath.png)

These plots answer different questions. A configuration can fit small local movements relatively well but accumulate a wrong panorama. A camera correction can improve one score while worsening another. The [complete table](results/survey/Results.csv) preserves the poor results, boundary contacts and unfinished optimizations alongside the better ones.

![Sensitivity to the five shared environmental and calibration settings](figures/RangeSensitivity.png)

Each dot represents one tested configuration. The horizontal spread of dots is only to keep them visible; it is not distance uncertainty. These alternatives show how changing assumptions can move or broaden an apparent best-fitting range.

## What changes when the speed rule changes?

The [initial survey scores](results/survey/Results.csv) allow three comparisons. Hold the camera and environmental settings fixed in each pair. Count a win only if both the local motion error and the whole panorama error are lower.

| Which path has both errors lower? | Settings |
|---|---:|
| 8 NM level turn versus 8 NM reversal | 12 of 15 |
| 32 NM level turn versus 32 NM reversal | 13 of 15 |
| 32 NM level turn versus 8 NM level turn | 14 of 15 |

The [level-turn comparison](../../../Claims/Crosschecks.md#same-motion-at-different-distances) uses the same motion rule at both ranges. Requiring two successful fits reduces the last row to 9 of 10. Excluding fits at parameter limits as well leaves 1 of 2. Each pair uses one recording.

The [45 pairs](../results/pairs.csv) comparing a 32 NM turn with 4, 6 and 8 NM reversals change both range and motion. Each turn enters three pairs. It wins on both measures in all 45 under the original speed rule. That rule requires a nonnegative cubic coefficient, so the object brakes least strongly at the stop. Allowing the coefficient to go negative lets the object brake harder near the stop.

In the [refits](../results/relaxed_reversals.csv), the 32 NM turn wins on both measures in 40 of 45 pairs and on panorama error in all 45. The solver reported no convergence in 22 refits, including four of the five where the reversal fit local motion better. Restricting the comparison to pairs with two successful fits gives 18 of 19. [Details and limits](../README.md#how-much-does-the-speed-rule-matter) · [How to repeat](../docs/Verify.md#relax-the-speed-limit)

## Fitting local motion and the Katana together

The second stage deliberately tries to improve both. For each motion family at 6, 8, 12, 20, 32 and 50 nautical miles, it starts from the best admissible training-objective result at that family and range. It then fits all cloud matches and adds an explicit whole-path penalty.

Each table entry below is **local motion RMS / whole Katana path RMS**, in source pixels. These are in-sample errors after fitting all cloud data. Different entries can use different camera and environmental settings; this is a conditional search, not an equal-complexity probability comparison.

| Initial range | Straight / level | Turning / level | Stop, reverse, climb |
|---:|---:|---:|---:|
| 6 NM | 6.65 / 78.0 | 2.45 / 24.6 | 3.71 / 36.8 |
| 8 NM | 3.67 / 44.9 | 2.22 / 23.7 | 2.98 / 26.6 |
| 12 NM | 2.06 / 21.2 | 1.79 / 4.0 | 2.30 / 18.3 |
| 20 NM | 1.69 / 8.0 | 1.70 / 3.0 | 2.01 / 13.7 |
| 32 NM | 1.77 / 15.6 | 1.68 / 4.5 | 3.45 / 45.5 |
| 50 NM | 8.86 / 149.9 | 3.24 / 53.4 | 3.53 / 45.9 |


[Turning paths at 12, 20 and 32 NM](results/joint/Results.csv) all have small errors. All three use six fitted camera roll corrections. The 12 NM turn uses a 0.387° field of view and different winds from the 20 and 32 NM turns, which use 0.350°, 340 knots and zero winds. Both zero-wind turns reached the evaluation limit. Similar scores under different assumptions leave the distance open.

A **20 NM straight path** reaches about **1.69 pixels of local error and 7.97 pixels of whole-path error**. It uses a 0.302° field of view, a prescribed target airspeed of about 182 knots and substantial winds. The best stopping example also starts at 20 NM, with a 0.387° field of view and different winds. It stops horizontally around 25.1 seconds and climbs about 82 metres. These weather and camera settings are assumptions.

The **6 and 8 NM stopping fits** have larger cloud and path errors. Both push the horizontal stop to about **34 seconds**, the allowed upper time bound. They therefore do not demonstrate a well-constrained mid-clip reversal. Their late climbs are about 88 and 86 metres. The family can also suppress climbing entirely; the 32 and 50 NM stopping fits do so. This restricted family should not be mistaken for every nearby proposal.

All 18 refined scenes pass geometric checks. Sixteen selected solutions meet a numerical stopping condition; the 20 and 32 NM turning solutions exhaust the 100-evaluation budget in their selected passes. Twelve contact a parameter bound. **None fits every sampled azimuth display bin**, and none predicts the target's physical infrared shape or rotation. Low cloud errors alone do not close the case.

![Errors after fitting cloud motion and the registered path together](figures/JointRefinementSummary.png)

![Source Katana compared with three selected joint fits](figures/JointRegisteredPaths.png)

The last figure selects the lowest exact joint objective within each family. All three happen to start at 20 NM, but use different assumptions. The table above shows why that coincidence must not be turned into a 20 NM distance estimate. The [joint results](results/joint/Results.csv) retain the settings, display scores and termination flags for every refined case.

The whole-path score contains information about both the curve's bend and its length. A curve with the correct maximum bow can still miss other parts. The path penalty has a chosen weight; there is no calibrated rule saying that a particular path RMS establishes or excludes a real target trajectory.

## What the statistics can—and cannot—say

Counting successful-looking settings does not tell us the odds of a target being nearby or far away. We chose the distances, the camera families and the sampling of winds. Choosing more settings in one region would change those counts without changing the video.

Instead, we report conditional comparisons: how the error changes across range, what happens when shared assumptions change, and whether a candidate improves one score only by worsening another. The tradeoff plot makes the last point visible.

![Local-motion and whole-path tradeoffs](figures/MotionShapeTradeoff.png)

For the **450 broad-search results**, the following counts combine three chosen benchmarks. The display column uses the retained training samples, whereas the joint-refinement figure above reports all 207 sampled display rows; the two percentages have different denominators.

| Cloud RMS at most | Display-bin coverage at least | Katana path RMS at most | Configurations meeting all three |
|---:|---:|---:|---:|
| 2 px | 90% | 10 px | 0 / 450 |
| 3 px | 90% | 25 px | 2 / 450 |
| 5 px | 90% | 50 px | 8 / 450 |

The two configurations meeting the middle benchmark are turning paths starting at 20 and 32 NM, under the same varied environmental setting and the flexible camera branch. The loosest row contains one straight and seven turning configurations. These counts concern the broad motion fits, whose Katana was calculated afterward; they are not counts from the separate all-data refinement.

These are deliberately chosen numerical benchmarks, **not measured noise limits or rules for rejecting a hypothesis**. The full audit supplies 27 combinations of cutoffs. No result in this table establishes that all known observations have been explained.

We also repeat fixed-model error comparisons after giving different two-second portions of the clip more or less weight. This block-resampling method keeps nearby cloud measurements together. It is more realistic than pretending every patch is unrelated, but only sixteen training blocks and six historical excluded blocks are available. Errors can remain correlated across blocks. The fits are held fixed, and the model-selection process is not repeated.

For example, under the nominal assumptions and the six-correction camera branch, the selected 32 NM turning fit has lower local error than the selected 12 NM stopping fit. The table gives **turning minus stopping mean squared endpoint error**; negative values favor the turning example. Units are pixels squared because the calculation averages squared distances.

| Portion of the clip | Observed difference | 2.5th–97.5th percentiles of block-resampled differences |
|---|---:|---:|
| Training blocks | −0.714 px² | −1.052 to −0.413 px² |
| Historical excluded blocks | −2.870 px² | −7.291 to −0.196 px² |

This describes two fixed, selected fits under one shared setting. It does not include re-fitting, re-selecting ranges or uncertainty about which camera family is correct. The selected straight-versus-turning comparison is less stable in the historical blocks: its percentile span crosses zero. The [complete resampling results](results/statistics/ConditionalBlockResampling.json) preserve both comparisons and the other tested configurations.

The resulting spreads describe sensitivity to weighting observed time blocks. They are not confidence intervals on target distance, and they omit uncertainty about the camera laws and other model assumptions. The historically excluded blocks have already been examined and participate in physical-admissibility checks; they are not a fresh blind test.

## What the videos demonstrate

![Illustrative conditional aircraft and target tracks](figures/ConditionalTracks.png)

[The conditional flight paths](../../../Media/README.md#the-conditional-flight-paths) ([GitHub](https://github.com/user-attachments/assets/e3323f63-1202-4126-88c2-d7dadc9d5e21)). These examples are selected from the **nominal broad survey**, using the lowest training cloud-motion RMS in each family. They show the aircraft, target, viewing direction and assumed cloud layer. The animation is a construction based on fitted parameters; it is not an observed radar track. The camera points to the measured target center by construction, so keeping that target centered is not an independent prediction. Some tested paths require high speeds or accelerations; geometric admissibility does not establish ordinary-aircraft feasibility. Its scale and view are chosen for clarity.

https://github.com/user-attachments/assets/e3323f63-1202-4126-88c2-d7dadc9d5e21

![Source and physically rendered clouds from the earlier three-scene study](figures/CloudExamples.png)

Earlier full cloud comparisons: [near reversal](../../../Media/README.md#cloud-comparison-for-a-nearby-reversal) ([YouTube](https://www.youtube.com/watch?v=bshh56K6i50)), [far straight](../../../Media/README.md#cloud-comparison-for-a-distant-straight-path) ([YouTube](https://www.youtube.com/watch?v=NBimmWCzAOw)), [far turn](../../../Media/README.md#cloud-comparison-for-a-distant-turn) ([YouTube](https://www.youtube.com/watch?v=AfQiRklxT5E)).

Those three cloud videos are labeled illustrations from the preceding reconstruction study, not new winners selected from the 450-cell search. They render fixed three-dimensional clouds from a moving camera. Many cloud-brightness strengths were adjusted to the source pixels. The target silhouette and display overlays are empirical. They therefore demonstrate a constructed cloud scene, not a physical prediction of the target's shape or rotation.

One earlier far-turn example illustrates why both Katana tests matter. Its physical predictions at the source patch locations gave a bow of about **141 pixels**. The rendered images gave about **195 pixels**. Evaluating the same physical flow at the rendered images' newly selected features gave about **205 pixels**. This controlled comparison shows that feature sampling and rigid registration account for much of the discrepancy; it does not establish that the complete image pipeline matches. The source bow is about 136 pixels.

## What is still missing?

The [full observation audit](OBSERVATIONS.md) checks 32 channels. The biggest gaps are:

- **Camera calibration and timing.** The actual output-rotation behavior, pointing-angle reference, aircraft attitude, field of view and channel delays are not independently established. A fitted correction is not a hardware measurement.
- **Target appearance and rotation.** One physical target-and-optics model must predict apparent size, brightness, silhouette and rotation together. Importing the observed silhouette into a video cannot test those predictions.
- **Rapid events.** The late target-rotation steps and cloud-motion jolts need predictions of their timing and a test of whether they share a physical or controller cause. A universal causal ordering is not established.
- **Independent distance and aircraft motion.** Timestamped radar data or a calibrated aircraft track could constrain the geometry much more directly. Witness accounts matter, but no numerical radar record with known errors is provided here.
- **Cloud and atmospheric uncertainty.** Real cloud depth, changing structure, wind shear, refraction and radiometric processing remain incompletely modeled. Three varied environmental settings do not cover all possibilities.
- **Recovery tests.** We need to generate known near and far scenes, hide their identities, run the complete measurement-and-fitting procedure, and see whether it recovers the truth or fits both families equally well. That would test what this method can actually distinguish.

The next useful advance is therefore a controlled recovery and prediction test, alongside better calibration. A lower fitted error is progress in constructing a scene. It becomes evidence for a unique physical explanation only when competing scenes cannot reproduce the observations under a justified, tested measurement model.

Read the [methods](METHODS.md), [observation audit](OBSERVATIONS.md), [sources](SOURCES.md) or [reproduction instructions](REPRODUCE.md).
