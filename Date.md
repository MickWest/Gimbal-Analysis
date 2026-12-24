**[View as web page with embedded videos](https://mickwest.github.io/Gimbal-Analysis/Date.md.html)**

[Gimbal overview](README.md) / Recording date and time

# When was Gimbal recorded?

**January 2015, probably at night off Jacksonville, Florida. The exact day and hour remain unresolved.** The [Department of Defense release](https://www.war.gov/News/Releases/release/article/2165713/statement-by-the-department-of-defense-on-the-release-of-historical-navy-videos/) establishes the month. A Navy spokesman gave **January 21**. The best match to the crew’s wind remark among three evenings tested here is **January 24**. A [separate check of 30 evenings](data/gofast/evenings.csv) uses the [GFS model](GoFast.md#compare-three-evenings) at 7 p.m. EST and a height of 25,000 ft. The highest wind in the region that hour was 117.2 kt on January 24. The highest on any earlier January evening was 99.4 kt on January 7.

![Regional evening maxima jump to 117.2 knots on January 24. Several later evenings also have strong winds.](images/january-winds.svg)

*Each bar is the [highest modeled wind in the region](data/gofast/evenings.csv) at one hour that day. The aircraft could have been elsewhere in the region or flown at another hour.*

The distinction matters. A reconstruction can use the wind heard on the video, or it can estimate the wind from a date, time, altitude and position. Selecting the date because it fits the spoken wind and then using that day's weather to confirm the remark counts the same evidence twice.

[Was GoFast on the same flight?](GoFast.md) · [The Navy records](#what-the-navy-records-say) · [The dates](#why-so-many-dates) · [The clocks](#two-clocks-two-intervals) · [The weather](#can-the-weather-date-the-flight) · [Reproduce the checks](#reproduce-the-checks)

## What the Navy records say

[Range Fouler Report 2015-002, pages 27–28](https://documents3.theblackvault.com/documents/navy/RFReportsRedacted%28202301%29.pdf#page=27) has **Night** in the day/night field. It describes multiple contacts and cloudy weather with unrestricted visibility. The narrative also says the encounter took place at night. The date is covered. No time is visible in the field for detection time in Zulu (UTC). The number 002 identifies a report. It tells us nothing about the day of the month. [Navy collection](https://www.secnav.navy.mil/foia/readingroom/CaseFiles/UAP%20INFO/UAP%20DOCUMENTS/RF%20Reports%20Redacted%20%28202301%29.pdf)

![The form shows the date covered, no visible detection time and Night in the day or night field.](data/dates/2015-002.png)

*Detail of Navy form 2015-002. The Z under the time field specifies UTC. It cannot tell us which time zone was used in a separate public statement.*

**How do we connect that report to Gimbal?** A [Navy after-action report, pages 5–7](https://documents2.theblackvault.com/documents/navy/DON-NAVY-2022-001613.pdf#page=5) describes a January 16, **2019** briefing on a **2015** encounter off Jacksonville. A weapons systems officer described a contact approaching from the east toward the ship near the end of a night flight during a pre-deployment exercise (COMPTUEX). The account says the press showed part of the video in December 2017. That combination points strongly to Gimbal. The other two well-known Navy clips have different histories. FLIR1 was recorded in 2004 and GoFast became public in 2018. [Release histories](https://www.vice.com/en/article/the-navy-says-the-ufos-in-tom-delonges-videos-are-unidentified-aerial-phenomena/)

The two accounts share distinctive wording. [Mick West compared the different redactions](https://www.metabunk.org/posts/308103/) and [the discussion later returned to the night entry](https://www.metabunk.org/posts/319815/). They appear to describe the same event. Neither published record gives a visible identifier tying the account to this exact file, or an independent clock reading. We also have no basis here for assigning neighboring forms 2015-001 or 2015-003 to GoFast.

[Ryan Graves described a night recovery](https://x.com/uncertainvector/status/1503478901636358144). A [forum post](https://www.metabunk.org/posts/267601/) read that as confirmation of January 20–21. The linked statement gives no day. Night alone also allows the hours before dawn. The [6–9 p.m. estimate](https://www.metabunk.org/posts/361434/) is a later inference from weather and file timing.

## Why so many dates?

The [chronology table](data/dates/chronology.csv) separates proposed flight dates from file creation, briefings and publication. Blank time or zone fields indicate that we lack a verified value. We use Eastern Standard Time (EST) for the flight scenarios, five hours behind UTC in January. We do not know which reporting convention the spokesman used.

| Date in 2015 | Where it came from | How much it tells us |
|---|---|---|
| January 1 | The [Navy’s DVIDS entry](https://www.dvidshub.net/video/956955/gimbal-uap) displays 01.01.2015 under “Date Taken.” | The entry gives no corroborating sensor timestamp. If this was the Roosevelt exercise above, [USNI News reports the ship sailed January 8](https://news.usni.org/2015/01/12/upgraded-carrier-roosevelt-starts-pre-deployment-exercises). Whether January 1 is a placeholder is unknown. |
| January 20 | A [2019 New York Times caption](https://www.nytimes.com/2019/05/26/us/politics/ufo-sightings-navy-pilots.html), [quoted on Metabunk in June 2019](https://www.metabunk.org/posts/231208/), dates Gimbal to January 20 and puts the other encounter weeks later. | The wording here comes from the preserved quotation. The basis and time zone for that date are unclear. |
| January 21 | [John Greenewald reported Navy spokesman Joseph Gradisher’s answer](https://www.theblackvault.com/documentarchive/u-s-navy-releases-dates-of-three-officially-acknowledged-encounters-with-phenomena/) for both Gimbal and GoFast. The answer describes dates of sightings. | This is the most direct attribution to the day of observation we found. [Vice](https://www.vice.com/en/article/the-navy-says-the-ufos-in-tom-delonges-videos-are-unidentified-aerial-phenomena/) credits the same inquiry. No hour, zone or flight log accompanies it. |
| January 24 evening EST | [TheCholla’s February 2023 proposal](https://www.metabunk.org/posts/287409/) and [Peings and von Rennenkampff, page 6](https://arxiv.org/pdf/2306.08773v2#page=6) combine high winds with the WMV file dates and an email. | This would fit a rapid transfer after an evening flight. We have no measured interval between capture and transfer. |
| January 25 UTC | Both Navy WMVs carry this file date. A [photographed email](https://pbs.twimg.com/media/FRhSaz2VcAAqep4.jpg?name=orig) refers to January 25 “Tic-Tac events.” | The photograph names neither clip and gives no location, hour or zone for the event. The visible February 24, 11:50 a.m. belongs to an earlier message in the exchange. [Von Rennenkampff’s original post](https://x.com/MvonRen/status/1520055496836718593) explicitly describes the association as tentative. We cannot verify that this is the complete correspondence behind the paper. |
| January 26 | An [early weather search](https://www.metabunk.org/posts/233937/) considered this date. The [Scientific Coalition for UAP Studies](https://www.explorescu.org/post/scu-analysis-of-dod-uap-videos-press-release) used it for both videos in 2020. | It would place capture after file creation if the 2015 file clock was correct. |

**Can January 20 and 21 both be right?** Yes, if the caption used local time and the Navy gave a UTC date. The overlap is **7 p.m. to midnight on January 20 EST**, equivalent to **00:00 to just before 05:00 UTC on January 21**. This [suggestion](https://www.metabunk.org/posts/259385/) is still [unconfirmed](https://www.metabunk.org/posts/260892/). The conversion cannot account for a difference of several days.

The [Atlas V discussion](https://www.metabunk.org/posts/259341/) illustrates the distinction. [ULA recorded a launch](https://www.ulalaunch.com/missions/missions-details/2015/01/20/united-launch-alliance-successfully-launches-the-u.s.-navy-s-mobile-user-objective-system-3) at 8:04 p.m. EST on January 20, or 01:04 UTC January 21. That fixes the rocket’s time. Using it to date Gimbal would first require evidence that the camera recorded the launch.

The Defense Department authorized release on **April 27, 2020**. DVIDS posted its copy on **March 31, 2025**. Both dates belong to publication history.

## Two clocks, two intervals

| File | File creation, UTC | First and last sampled display readings |
|---|---|---|
| [GoFast, Navy WMV](https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/2020-04/3%20-%20GOFAST.wmv) | 2015-01-25 02:27:05.428 | [42:20 → 42:54](data/dates/GOFAST.png) |
| [Gimbal, Navy WMV](https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/2020-04/2%20-%20GIMBAL.wmv) | 2015-01-25 02:29:16.197 | [52:45 → 53:19](data/dates/GIMBAL.png) |
| [Another Gimbal download archived in 2020](https://www.metabunk.org/attachments/2-gimbal-older-download-wmv.40658/) | 2020-04-27 16:19:42.972 | Same compressed audio and video as the Navy Gimbal WMV |

**The two Navy files were stamped 130.769 seconds apart.** Gimbal’s stamp converts to January 24 at 9:29:16.197 p.m. EST. [Microsoft defines this field](https://learn.microsoft.com/en-us/windows/win32/medfound/mf-pd-asf-fileproperties-creation-time-attribute) as the time the ASF file was created. With a correct clock and ordinary processing, capture would have preceded it. A later export of older footage remains possible.

The [instructions at the foot of the form](https://documents3.theblackvault.com/documents/navy/RFReportsRedacted%28202301%29.pdf#page=27) ask personnel to copy the display tapes to WMV and have squadron intelligence upload the files. They give no deadline. The [2019 briefing record](https://documents2.theblackvault.com/documents/navy/DON-NAVY-2022-001613.pdf#page=6) records questions about the chain of custody. Neither document tells us when this particular file was made from the recording.

We can test the distinction directly. A [forum participant got different dates on two downloads](https://www.metabunk.org/posts/238598/). [The files differ](https://www.metabunk.org/posts/238730/), yet the [compressed video and audio hashes](data/dates/files.json) match separately. Identical picture and sound data survived with file dates five years apart. [How the second file originated](https://www.metabunk.org/posts/238743/) remains open.

**The display shows minutes and seconds.** In the Gimbal sample below, read across each row. Picture 420 ends the third row at 52:59. Picture 450 starts the next at 53:00. That rollover explains the [correction](https://www.metabunk.org/posts/261282/) to calculations that treated all four digits as a count of seconds.

![Gimbal display counter sampled every 30 frames from picture 0 to 1020, advancing from 5245 through 5259 and 5300 to 5319](data/dates/GIMBAL.png)

*Counter crops from the released Navy display. [Compare GoFast](data/dates/GOFAST.png). Courtesy of Naval Air Systems Command. [Usage information](https://www.dvidshub.net/about/copyright). No endorsement implied.*

- [The 2018 comparison](https://www.metabunk.org/posts/220188/) used GoFast’s end and Gimbal’s start. That calculation reported 991 seconds. Subtracting 42:54 from 52:45 in minutes and seconds gives **9 minutes 51 seconds**.
- [The 2021 comparison](https://www.metabunk.org/posts/261111/) used the two starts. Subtracting 42:20 from 52:45 gives **10 minutes 25 seconds**. The old 17 minutes 5 seconds came from treating 1025 as seconds.
- Both calculations assume the same running clock and GoFast first, with no missing hour. The readout has one-second resolution. If the clock wraps at an hour, [the reverse order](https://www.metabunk.org/posts/328183/) could put Gimbal **49 minutes 35 seconds** before GoFast. Different sessions or resets would defeat the comparison. The digits supply no date or UTC hour.

[Graves said in 2022](https://x.com/uncertainvector/status/1512097250138365972) that the same crew recorded both on the same flight. He said he learned this later and did not have the supporting DoD source at hand. He [later described them as minutes apart](https://liberationtimes.squarespace.com/home/broken-aaro-questions-mount-over-go-fast-ufo-investigation). In a [2025 interview](https://theverticalspace.net/episode/98-ryan-graves-asa-uaps-as-a-wake-up-call-for-airspace-safety-and-innovation?t=4346) he put GoFast first. [The GoFast investigation](GoFast.md#which-came-first) traces his account and [checks the display cadence](GoFast.md#what-the-counters-can-tell-us). That favors the short interval over the [weeks-apart account](https://www.metabunk.org/posts/346564/). No common recording log has been produced here. A [shared 1688 code](https://www.metabunk.org/posts/220186/) is weak evidence for identity because [it may be a common setting](https://www.metabunk.org/posts/256013/).

## Can the weather date the flight?

The [paper transcribes the crew’s words](https://arxiv.org/pdf/2306.08773v2#page=6) as “120 knots to the west.” It interprets that as wind **from** the west. We test that interpretation here. [The discussion raises a basic uncertainty](https://www.metabunk.org/posts/267640/). Was that a current wind reading at the aircraft, a forecast, a rounded estimate or a value for another altitude? The clip supplies no measurement error or direction tolerance. The [reported distance offshore](https://thedebrief.org/devices-of-unknown-origin-part-ii-interlopers-over-the-atlantic-ryan-graves/) and the distance from the carrier describe different things. Neither gives the aircraft’s coordinates.

### What the Metabunk search covered

| Investigation | What changed |
|---|---|
| [Early soundings](https://www.metabunk.org/posts/232194/) and [charts](https://www.metabunk.org/posts/252084/) | The Jacksonville soundings at 00 and 12 UTC on January 20 precede that local evening. An [alternative near Norfolk at 18 UTC on January 24](https://www.metabunk.org/posts/254129/) uses a different area and daylight hours. |
| [MERRA-2](https://www.metabunk.org/posts/261182/) and [the 2021 ERA5 thread](https://www.metabunk.org/posts/261419/) | Those searches assumed January 20–21. The [hourly ERA5 animation](https://www.metabunk.org/posts/261421/) ends at 23 UTC on January 21, only 6 p.m. EST. [Stronger winds above 30,000 ft](https://www.metabunk.org/posts/267612/) do not measure the wind at 25,000 ft. |
| [The 03:00 EST possibility](https://www.metabunk.org/posts/285277/) | January 21 at 08 UTC is another nighttime candidate. Our regional maximum there at the assumed flight level was 97.8 kt. The [suggestion of gusts above an hourly average](https://www.metabunk.org/posts/267003/) needs a qualification. [ECMWF table 9](https://confluence.ecmwf.int/pages/viewpage.action?pageId=179741903) describes instantaneous pressure-level fields sampled hourly. The grid still misses local variability. |
| [The switch to January 24](https://www.metabunk.org/posts/287409/) and [the GoFast comparison](https://www.metabunk.org/posts/336278/) | [AARO’s GoFast analysis, page 17](https://www.aaro.mil/Portals/136/PDFs/case_resolution_reports/AARO_GoFast_Case_Resolution_Card_Methodology_Final.pdf#page=17) describes historical wind near 101 kt from 255° at 25,000 ft, using a reported time and general location. Its 15–20 minutes is the difference between the weather data time and reported **GoFast** time. It gives no event timestamp there. Applying this to Gimbal depends on the common-flight claim and how far the aircraft traveled. |
| [The 2026 high-wind search](https://www.metabunk.org/posts/361856/) | The [posted table](https://www.metabunk.org/attachments/high_wind_events_jax_300mi_400hpa-csv.88074/) screens 400 hPa within 300 miles of Jacksonville and omits selected daylight hours. That circle includes land. The hour filter also retains some daylight. |

There is a gap in the GoFast sourcing. The [report](https://www.uap-archive.org/uap/docs/aaro-gofast-case-resolution.pdf#page=17) cites reference 9 for its weather database, but the [list on page 26](https://www.uap-archive.org/uap/docs/aaro-gofast-case-resolution.pdf#page=26) ends at 8. The profile also gives 60 kt from 265° at 13,000 ft. [We tested both winds at once](GoFast.md#compare-three-evenings). Of three 7 p.m. EST comparisons, January 24 gives the lowest error. [The full curve](GoFast.md#the-shape-of-the-wind-profile) and the two stated winds fit best at different places. The [distance between plausible wind readings](GoFast.md#could-the-aircraft-reach-the-stronger-wind) matters even if the recordings were only ten minutes apart. The actual weather query remains unknown.

We counted **2,449** rows in the [2026 high-wind table](https://www.metabunk.org/attachments/high_wind_events_jax_300mi_400hpa-csv.88074/). Interpreting its timestamps as UTC, the local January dates are 4, 5, 7, 8, 16 and 24. The single January 16 row is inland at 31.25° N, 82.75° W. Of the printed speeds, 135 equal 110 kt, so a strict threshold above 110 gives a different count. The 256 rows on January 24 from 4 through 8 p.m. EST give **110–115 kt at 23,609–24,047 ft**. There are no January 20 or 21 rows. The last row is at 01 UTC January 25. The extent of coverage after that is unclear. A filtered list cannot establish the wind at every omitted place or hour. [Counts by hour](data/dates/screen.json)

### A like-for-like wind check

The table compares the Jacksonville balloon sounding with ERA5 winds at 6, 7, 8 and 9 p.m. EST (23, 00, 01 and 02 UTC) on each candidate evening. Both calculations use the pressure corresponding to the displayed 25,010 ft, about **375.845 hPa**. The four offshore sites come from the [attenuation study](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/scripts/common.py#L198-L224). The wider box tests how much the answer changes if the location is free to vary. **All winds below are in knots.**

| January evening, EST | Jacksonville balloon near 7 p.m. | ERA5 range at four offshore sites | ERA5 maximum in wider box | Samples over 120 in box |
|---|---:|---:|---:|---:|
| 20 | 60.4 | 42.0–66.4 | 69.3 | 0 of 1,156 |
| 21 | 67.4 | 59.3–68.1 | 75.4 | 0 of 1,156 |
| 24 | 111.1 | 74.1–110.6 | 122.7 | 47 of 1,156 |

Interpolating the January 21 balloon winds to 375.845 hPa gives **67.4 kt**. The [GoFast comparison](GoFast.md#a-check-from-jacksonville) gives **61 kt** from the same sounding at a lower height.

The choice of altitude matters offshore too. Using 400 hPa gives **zero** samples above 120 kt on January 24. At 350 hPa it gives **267**. The 47 above 120 at the display level come from **252–261° true**. The fastest is on the northern edge of our box, at 32° N, 77.5° W at 6 p.m. At [one point discussed on the forum](https://www.metabunk.org/posts/361425/), 31° N, 76° W, the four values are 100.7, 103.1, 107.8 and 108.8 kt.

The comparison box runs from 28° to 32° N and 80° to 76° W on a quarter-degree grid, 289 points at four hours. The samples are spatially and temporally correlated. **47 out of 1,156 is not a probability of the flight date.** We interpolated east and north wind components bilinearly to the four sites, then linearly in log pressure between 350 and 400 hPa before calculating speed. [Sites, wind components and regional results](data/dates/winds.json)

The [Jacksonville balloon observations](data/dates/station.json) provide a check on the weather near the coast. January 24 was the only local January evening above 100 kt in the 31 nominal 00 UTC profiles at that pressure. The next highest was January 15 at 99.7 kt. The balloon on January 24 launched at 23:23 UTC. Each profile takes time and the balloon drifts. The aircraft could be hundreds of miles away. Reanalysis incorporates observations, so the two checks can share evidence.

### What about the clouds?

An [Aqua image](https://www.metabunk.org/posts/361401/) discussed on the forum was from 19 UTC, or **2 p.m. EST**. The [evening cloud calculation](https://www.metabunk.org/posts/361751/) was for **7 p.m. EST**, five hours later. [One comparison warns about incorrect plot dates](https://www.metabunk.org/posts/361404/). The [corrected cloud map](https://www.metabunk.org/posts/361811/) restores areas with low and high cloud but no middle layer and raises a visibility problem. Low cloud can be present below the aircraft yet fall below the camera’s line of sight.

We checked the [cloud calculations](https://github.com/MickWest/Gimbal-IB6830-Attenuation/blob/207ec50b37659af2457e29f902be7fdbdc65c71e/results/clouds_contrails.json) for **7, 8 and 9 p.m.**, the common evening hours before the file stamp. At each of four sites we tested two bearings (261° and 322°) at an elevation of −2.01°. We counted lines along which the modeled cloud fraction reached 30% anywhere in the sampled volume. The counts were **7 of 24** on January 20, **0 of 24** on January 21 and **0 of 24** on January 24. [Per-line results](data/dates/cloud.json)

The strongest wind evening therefore poses a question about the clouds. These lines sample a narrow geometry. The [effective elevation](https://www.metabunk.org/posts/361813/), heading, location, cloud heights and extent of each modeled line are uncertain. Clouds seen lower in the picture can lie off the center line. A weather grid cannot resolve every cloud visible to the camera. This test cannot exclude January 24 or identify January 20.

## What would settle it?

A release of the detection date and time for **2015-002**, with a confirmed link to the footage and a time standard, would be the most direct test. A time-coded original recording, sortie log or radar record tied to the clip could also establish the hour. A position would let us test weather at the aircraft instead of searching a region for a match. Until then, keep January 21 as the reported date, and label January 24 evening as a weather scenario in any reconstruction.

## Reproduce the checks

Run these commands from a copy of this repository. The first runs offline with Python 3.10 or newer. The second uses FFmpeg, reads the included cloud data and downloads the other [listed source files](data/dates/sources.json), including the NOAA station archive, into a local cache.

```sh
python3 scripts/dates.py
python3 scripts/date_sources.py out/raw --fetch
```

[The comparison script](scripts/dates.py) reads the saved data. [The source script](scripts/date_sources.py) re-extracts the tables, compares them to the saved versions and writes counter crops under `out/dates`. For a local cache, omit `--fetch`. The NOAA archive grows, so we compare the selected profiles even if its file hash changes. The other sources must match their recorded SHA-256 hashes. If a host refuses a download, the compact inputs and the offline calculations remain available.

The [document record](data/dates/records.json) identifies the exact redacted PDFs and email image reviewed here. To reproduce the form detail from that copy of the Navy collection using Poppler, save the PDF as `RangeFouler.pdf` and run the following command.

```sh
pdftoppm -png -singlefile -f 27 -l 27 -scale-to 2360 -x 55 -y 650 -W 710 -H 172 RangeFouler.pdf 2015-002
```

The WMVs have an ASF File Properties object starting at byte 30. Read bytes 78–85, counting from zero, as little-endian [FILETIME](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-filetime). FFmpeg hashes the audio and video payloads separately without transcoding. The counter values are visual readings of every 30th picture starting at zero. The program does not infer the date or synchronize the displays.

Weather sources include [NOAA IGRA 2.2](https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive), station USM00072206, and [ERA5 pressure-level data](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels) via [NSF NCAR](https://gdex.ucar.edu/datasets/d633000/). Contains modified Copernicus Climate Change Service information, retrieved in 2026. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Neither the European Commission nor ECMWF is responsible for this use of the information.

[Evidence guide](Evidence.md) · [How to submit a correction](Verification.md)
