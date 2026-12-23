"""Compare existing survey turns and patch areas on identical WMV frames. No fitting."""
import argparse
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[1] / "data"
SURVEY = DATA.parents[1] / "Studies/Reconstruction/survey/results/survey"
MODES = ("white-hot", "black-hot")


def rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def scene(cell, records):
    name = f"cells/{cell}/Scene.json"
    record = records[name]
    raw = (DATA / "growth" / name).read_bytes()
    if len(raw) != record["bytes"] or sha256(raw).hexdigest() != record["sha256"]:
        raise ValueError(f"Scene differs from the survey record for {cell}")
    s = json.loads(raw)
    if (s["descriptive_survey_metadata"]["cell"]["id"] != cell or
            s["target_speed_reference"] != "airspeed" or
            s["target_track_frames"] != list(range(1031)) or
            s["frames"] != list(range(0, 1031, 5))):
        raise ValueError(f"Unexpected path or time base for {cell}")
    return s


def disk_area(s):
    """Project a fixed disk with a horizontal normal along the air heading.

    The survey saves a target position per picture and an observer position
    every fifth picture. Repeat the observer integration in joint_validation.py
    and compare at all 207 saved positions before using the intervening ones.
    Both tracks use coordinates moving with the cloud layer.
    """
    times = s["exposure_times_s"]
    speed = [kt * 1852 / 3600 for kt in s["platform_tas_knots_all"]]
    rate = [9.78 * math.tan(math.radians(bank)) / v
            for bank, v in zip(s["bank_deg_all"], speed, strict=True)]
    wx, wy, _ = s["winds"]["localWind"]["declared_vector_mps"]
    radius = s["earth_radius_m"] + 7620
    x = dict(zip(s["fit_parameter_names"], s["fit_parameters"], strict=True))
    east = north = yaw = 0.
    result = []
    for i, t in enumerate(times):
        if not math.isclose(t, max(0, i - s["initial_repeated_frames"]) / s["fps"], abs_tol=1e-9):
            raise ValueError(f"Unexpected exposure time at {i}")
        if i:
            dt = t - times[i-1]
            yaw += dt * (rate[i-1] + rate[i]) / 2
        ve = speed[i] * math.sin(yaw) + wx
        vn = speed[i] * math.cos(yaw) + wy
        if i:
            east += dt * (last_e + ve) / 2
            north += dt * (last_n + vn) / 2
        last_e, last_n = ve, vn
        height = math.sqrt(radius**2 - east**2 - north**2) - radius
        observer = [v - t*w for v, w in zip((east, north, height), s["cloud_wind_mps"], strict=True)]
        if i % 5 == 0 and math.dist(observer, s["platform_m"][i//5]) > 1e-6:
            raise ValueError(f"Observer position differs at WMV frame {i}")

        u = t / times[-1]
        z = 2*u - 1
        bend = x["heading_curve_deg"] + z*x["heading_cubic_deg"] + z*z*x["heading_quartic_deg"]
        heading = math.radians(x["heading0_deg"] + u*x["heading_delta_deg"] + u*(1-u)*bend)
        delta = [b-a for a, b in zip(observer, s["target_track_m"][i], strict=True)]
        distance = math.hypot(*delta)
        cosine = (delta[0]*math.sin(heading) + delta[1]*math.cos(heading)) / distance
        if not 0 < cosine <= 1:
            raise ValueError(f"Rear disk no longer visible at WMV frame {i}")
        result.append(cosine / distance**2)
    return result


def compare():
    records = {r["path"]: r for r in json.loads((SURVEY/"RecordManifest.json").read_bytes())["files"]}
    fits = rows("survey.csv")
    # Choose the reference and alternatives by cloud error alone.
    def error(r):
        return float(r["all_local_rms_px"])
    nominal = min((r for r in fits if r["stage"] == "nominal_full_factorial"), key=error)
    alternatives = sorted((r for r in fits if error(r) < error(nominal)), key=error)
    paths = {}
    for fit in [nominal, *alternatives]:
        key = fit["cell"]
        if (fit["admissible"], fit["solver_success"], fit["family"], fit["camera"]) != (
                "True", "True", "turn", "smooth6"):
            raise ValueError(f"Check selected model {key}")
        s = scene(key, records)
        if not math.isclose(s["rms_error_px"], error(fit), abs_tol=1e-9):
            raise ValueError(f"Survey score differs for {key}")
        paths[key] = disk_area(s)

    blob = rows("gimbal_blob.csv")
    for mode in MODES:
        measured = {int(r["frame"]): float(r["L50_area_px"]) for r in blob
                    if r["polarity"] == mode and r["failed"] == "False"}
        good = sorted(measured)
        windows = good[:30], good[-30:]
        if len(good) < 60:
            raise ValueError("Overlapping area windows")
        for label, series in [("measured", measured), *paths.items()]:
            first, last = [median(series[i] for i in window) for window in windows]
            yield mode, label, *[f"{w[0]}-{w[-1]}" for w in windows], 100*(last/first - 1)


def report(data):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["polarity", "source", "first_wmv", "last_wmv", "change_pct"])
    for *keys, value in data:
        writer.writerow([*keys, f"{value:.5f}"])
    return output.getvalue()


def chart(data):
    """Draw changes on the same percentage scale in each panel."""
    names = {"measured": "Measured patch", "nominal": "Nominal disk", "zerowind": "Zero wind",
             "matchedlhs01": "Wind and camera 1", "matchedlhs02": "Wind and camera 2"}
    series = {(m, k.split("_")[0]): pct for m, k, _, _, pct in data}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 446" width="1040" height="446">',
           '<title>Change in area over the same pictures for the measurement and four disk models</title>',
           '<rect width="1040" height="446" fill="#fbfcfe"/>',
           '<g font-family="Arial, Helvetica, sans-serif" fill="#12283b">']

    def label(x, y, text, size=18, weight=400, anchor="start"):
        svg.append(f'<text x="{x:.2f}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{text}</text>')

    label(24, 37, "How much did the area change?", 27, 700)
    label(24, 65, "Each comparison uses the first and last 30 successful measurements in that display mode.")
    svg.append('<rect x="12" y="123" width="1016" height="55" fill="#e9f1fa"/>')
    for i, title in enumerate(names.values()):
        label(24, 157 + 54*i, title, 18, 700 if i == 0 else 400)
    for mode, zero in zip(MODES, (298, 706)):
        label(zero, 106, mode.capitalize(), 21, 700)
        for tick in range(-2, 11, 2):
            x = zero + 25*tick
            color = "#617484" if tick == 0 else "#d4dee7"
            svg.append(f'<path d="M{x} 122 V393" stroke="{color}"/>')
            label(x, 420, str(tick).replace("-", "−") + "%", 16, 400, "middle")
        for i, key in enumerate(names):
            value = series[mode, key]
            x = zero + 25*value
            y = 150 + 54*i
            ink = "#155594" if i == 0 else "#09766c"
            svg.append(f'<path d="M{zero} {y} H{x:.2f}" stroke="{ink}" stroke-width="6"/>')
            svg.append(f'<circle cx="{x:.2f}" cy="{y}" r="6" fill="{ink}"/>')
            label(x + (12 if value >= 0 else -12), y+6, f"{value:+.2f}%".replace("-", "−"),
                  18, 700, "start" if value >= 0 else "end")
    return "\n".join(svg + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check both published outputs")
    parser.add_argument("--svg", action="store_true", help="Print the graphic instead of the table")
    args = parser.parse_args()
    data = list(compare())
    outputs = {"csv": report(data), "svg": chart(data)}
    if args.check:
        for ext, content in outputs.items():
            path = DATA / f"growth.{ext}"
            if path.read_bytes() != content.encode():
                raise SystemExit(f"Matched growth result differs from {path.name}")
    print(outputs["svg" if args.svg else "csv"], end="")
