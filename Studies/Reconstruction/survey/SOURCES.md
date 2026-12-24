**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Studies/Reconstruction/survey/SOURCES.md.html)**

# Sources and what the files represent

## The video

[Naval Air Systems Command’s Gimbal entry on DVIDS](https://www.dvidshub.net/video/956955/gimbal-uap) dates the 34-second recording to January 2015. The [All-domain Anomaly Resolution Office](https://www.aaro.mil/UAP-Cases/Official-UAP-Imagery/) identifies a Navy F/A-18 crew. The [Department of Defense authorized release on April 27, 2020](https://www.war.gov/News/Releases/release/article/2165713/statement-by-the-department-of-defense-on-the-release-of-historical-navy-videos/). DVIDS posted its copy on March 31, 2025 and lists the video as public domain subject to its [usage conditions](https://www.dvidshub.net/about/copyright).

![Survey frame 500 showing the dark infrared patch, clouds and display symbology.](data/source_frames/f0500.png)

*Frame 500 of the analyzed sequence, courtesy of Naval Air Systems Command. Compare it with the [source and simulated scenes](figures/CloudExamples.png).*

The measurements in this project come from a 640 × 480 WMV-derived frame set, with 1,031 analyzed frames. We do not claim that it is detector-original imagery or that its encoded bytes match the DVIDS download. The observation-data manifest identifies the exact measured inputs and selected source-frame hashes. The original camera calibration and recording history are not available here.

The source images and source panels of comparison videos are excerpts from that analyzed frame set. Reconstructed panels are simulations and are labeled accordingly. Presentation videos are compressed viewing copies; the supplied numerical observations, rather than newly extracted measurements from those compressed copies, are the inputs for reproducing the fits.

## The nearby-path proposal

Yannick Peings and Marik von Rennenkampff describe potential nearby trajectories and the relevant witness accounts in **[Reconstruction of Potential Flight Paths for the January 2015 Gimbal UAP](https://arxiv.org/abs/2306.08773v2)**, revised 15 November 2023. This project tests a restricted horizontal stop/reversal trajectory with a smooth late climb. It does not claim to reproduce every path in that paper. Reported range and radar behavior are treated as testimony; the underlying radar measurements are not supplied with this project.

## Measurements, assumptions and new results

- **Observations:** cloud-patch correspondences, image centroid, display glyph readings, bank-line measurements and air-data candidates derived from the analyzed frames. These are processed measurements with selection and calibration limitations, not direct target positions in space.
- **Assumptions:** field of view, wind, temperature, platform height, camera transformations and restricted target dynamics. The search configuration lists the values tested. A tested value is not evidence that it was the actual value.
- **Results:** calculated trajectories, residuals, registered paths, plots and simulated cloud images produced by the accompanying code. Their meaning and limits are explained in the report.

See the [source and reuse notes](../../../Sources.md) for licensing information. Third-party footage and cited publications retain their own terms. No endorsement by the Navy, DVIDS or the cited authors is implied.
