**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/code/)**

# Numerical code

Start with the [reader report](../report.md). Installation and commands are in [Reproduce](../REPRODUCE.md).

- `fit_survey.py`: the 450-configuration local-motion/display search.
- `joint_refinement.py`: the 18 all-data motion-and-panorama refinements.
- `survey_api.py` and `engine/`: shared scene and objective implementation.
- `audit_survey.py`: independent numerical geometry checks and descriptive statistics.
- `fit_scene.py`: evaluate saved scenes, or run a smaller local-motion baseline.
- `render_scene.py` and `camera.py`: physical spherical-emitter cloud rendering.
- `data/`: exported numerical observations and declared assumptions, with provenance.

The geometry fit does not predict the target's infrared shape, rotation or brightness. Scores are conditional on the supplied model and settings. They are not probabilities of the target being at a particular distance.
