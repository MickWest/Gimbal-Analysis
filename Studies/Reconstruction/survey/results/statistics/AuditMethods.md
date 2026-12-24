**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/results/statistics/AuditMethods.md.html)**

# Independent survey audit and descriptive statistics

`audit_survey.py` reads completed cell files and writes only this audit folder. Re-run it after the grid finishes: while workers are active, selected candidates, counts and frontiers cover **available completed cells only** and are provisional.

The independent check constructs camera bases and ray/sphere intersections, reproduces cloud endpoint scores and split masks, and reconstructs the complete 1,031-frame ground tracks from saved parameters without importing the fit engine. It verifies target altitude and camera-to-target Earth clearance at every frame, restores cloud wind before Earth calculations, and examines every recorded start before checking minimum-feasible-objective selection. Earth geometry uses the same sphere and no atmospheric refraction. A ray clipped for optimizer continuation is not a physical intersection.

A fit can be physically admissible yet numerically unfinished, or numerically converged yet miss observations. Preserve both flags. Target model assumptions and inferred extreme speeds are separate from mathematical feasibility. The surface/occultation test does not establish an ordinary aircraft can perform the trajectory.

## Paired two-second block resampling

For each nominal camera branch (vector and smooth6) and each target family, select the physically eligible completed cell with the lowest **training local endpoint RMS**, across tested ranges. This is a descriptive, postselected comparator; it is not necessarily the best joint cloud/HUD/Katana fit. Nominal nuisance settings are shared, avoiding selection across different weather/FOV settings. Comparisons are paired on identical source patch and frame identities.

Squared two-dimensional endpoint errors are grouped by two-second blocks of source-frame exposure time. Draw observed blocks with replacement 2,000 times, preserving all matches within each sampled block and weighting by patch count. Compute differences in mean squared endpoint error between fixed fitted candidates. Report 2.5th, 50th and 97.5th percentiles separately for training and historical excluded subsets. A separately declared fixed nominal32NM turning smooth6 reference is also available once that cell completes.

These are **conditional resampling distributions**, not confidence limits on range or parameters, calibrated tests, p-values, significance, or model probabilities. Fits and comparator selection are not repeated within replicates. Correlations can extend beyond two seconds; lagged endpoints can cross block boundaries. The initial partial grid has only six blocks in the historical subset versus sixteen in training. Repeatedly inspected historical blocks are not blind; their measured q endpoints also enter the all-endpoint physical-admissibility gate. They are not fully untouched observations even when excluded from the fit objective.

## Descriptive joint benchmarks and Pareto frontier

`ThresholdSensitivity.json` crosses chosen local RMS ceilings2/3/5px, HUD-bin coverage floors90/95/100%, and full registered-path RMS ceilings10/25/50px. Local RMS uses all8,120accepted matches; HUD coverage uses the retained training samples with the existing0.01degree tolerance beyond bins; path RMS uses all207source-aligned center positions without scale adjustment. The latter is derived from the same clouds, not independent evidence.

These are deliberately chosen descriptive benchmarks, **not calibrated compatibility or exclusion thresholds**. Counts depend on the grid, priors, nuisance settings, convergence and selection. A zero count does not rule out a physical family. A nonzero count does not establish closure, ordinary-aircraft feasibility, or identity.

The exploratory union Pareto frontier minimizes all-match local RMS, HUD-bin violation RMS and registered-path RMS simultaneously over geometrically admissible completed cells. This union mixes assumptions and parameter counts. For causal comparisons, retain matched nuisance settings and camera branches; do not turn frontier membership or grid frequency into probability. Once broader cells are available, report their assumptions beside all rankings.
