"""Build or check the small figures in article introductions, offline.

Run from any folder with Python 3.11. Use --write after revising a figure.
Inputs are saved measurements and model outputs, never the rendered articles.
"""
import argparse
import csv
import json
from html import escape
from math import cos, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KATANA = ROOT / "Studies/Katana/results"
TIMING = ROOT / "Studies/Reconstruction/timing/results"
ROTATION = ROOT / "Studies/Rotation"
INK, MUTED, GRID = "#132f40", "#425e71", "#c9d9df"
TEAL, RUST, BLUE = "#006e68", "#ab4314", "#295895"


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Chart:
    def __init__(self, title, description, height):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" '
            f'viewBox="0 0 800 {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<rect width="100%" height="100%" fill="#f5f9fa"/>',
            '<g font-family="Helvetica,Arial,sans-serif">',
        ]
        self.text(25, 39, title, INK, 26, bold=True)

    def text(self, x, y, value, color=MUTED, size=20, anchor="start", bold=False):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" '
                          f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">'
                          f'{escape(str(value))}</text>')

    def line(self, x, y, x2, y2, color=GRID, width=2, dashed=False):
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        self.parts.append(f'<path d="M{x:.2f} {y:.2f} L{x2:.2f} {y2:.2f}" '
                          f'stroke="{color}" stroke-width="{width}"{dash}/>')

    def dot(self, x, y, color, radius=6):
        self.parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{color}"/>')

    def svg(self):
        return "\n".join(self.parts + ["</g></svg>", ""])


def step():
    c = Chart("One step, two ways to level the image",
              "Frame center relative to the clouds, from orientation_paths.csv. Equal scales.", 260)
    c.text(25, 72, "Frames 0 to 5   ·   Equal scales on both axes")
    c.line(80, 111, 720, 111, MUTED, dashed=True)
    c.text(721, 97, "Start", INK, 20, "middle", True)
    for r in rows(KATANA / "orientation_paths.csv"):
        if r["frame"] != "5" or r["method"] not in ("projected", "additive"):
            continue
        projected = r["method"] == "projected"
        color = TEAL if projected else RUST
        label = "Projected aircraft up" if projected else "Bank plus pitch"
        dx, dy = float(r["x_px"]), float(r["y_px"])
        x, y = 720 + 18 * dx, 111 + 18 * dy
        c.line(720, 111, x, y, color, 5)
        c.line(x, 111, x, y, color, 2, True)
        c.dot(x, y, color)
        c.text(100, 101 if projected else 245, f"{label}   ·   {dy:.2f} px down", color, 21, bold=True)
    c.dot(720, 111, INK, 7)
    return c


def bars(title, note, series, scale):
    c = Chart(title, note, 97 + 48 * len(series))
    c.text(25, 72, note)
    c.line(270, 88, 270, 80 + 48 * len(series), MUTED)
    for i, (name, value, label, color) in enumerate(series):
        y = 110 + 48 * i
        c.text(25, y + 7, name, INK)
        c.line(270, y, 270 + scale * value, y, color, 20)
        c.text(284 + scale * value, y + 7, label, color, 21, bold=True)
    return c


def drops():
    end = rows(KATANA / "streaks.csv")[-1]
    bank = next(r for r in rows(KATANA / "paths.csv")
                if r["method"] == "bank" and r["frame"] == end["frame"])
    series = [("Bank plus pitch", float(end["additive_drop"]), RUST),
              ("Bank alone", float(bank["y_px"]) * .35 / 428, BLUE),
              ("Cloud streaks", float(end["streak_drop"]), MUTED),
              ("Projected aircraft up", float(end["projected_drop"]), TEAL)]
    return bars("Apparent drop by leveling method",
                "Frame center against clouds   ·   Frames 0–1030   ·   0.35° per 428 px",
                [(k, v, f"{v:.3f}°", color) for k, v, color in series], 1100)


def closure():
    seconds = 1030 * 1001 / 30000
    times = [(f"{speed:,} kt", 24 * 3600 / speed) for speed in (600, 1200)]
    return bars("Time to close from 32 to 8 nautical miles",
                "Hypothetical mean closing rates compared with the video length",
                [(k, v, f"{v:.0f} s", BLUE) for k, v in times] +
                [("Video span", seconds, f"{seconds:.1f} s", TEAL)], 2.8)


def transmission():
    c = Chart("Modeled infrared transmission in clear air",
              "Minimum and maximum over the sampled paths in data/IB6830/results/paths.json.", 320)
    c.text(25, 73, "750 K source   ·   3–5 µm band   ·   Minimum to maximum across paths")
    paths = read(ROOT / "data/IB6830/results/paths.json")["paths"]
    for pct in range(0, 61, 15):
        x = 225 + 6.5 * pct
        c.line(x, 97, x, 275)
        c.text(x, 301, f"{pct}%", MUTED, 18, "middle")
    for i, key in enumerate(["IB6830_ref", "E20", "E21", "P24"]):
        select = [r for r in paths if r["group"] == key or
                  (r["group"] == "G_time" and r["hypothesis"] == "far" and r["evening"] == key)]
        values = [100 * r["bands"]["MX15_3-5um_750K"]["total"] for r in select]
        lo, hi = min(values), max(values)
        y, color = 115 + i * 48, TEAL if i else RUST
        c.text(25, y + 7, f"Gimbal · Jan {key[1:]}" if i else "IB6830", INK)
        c.line(225 + lo * 6.5, y, 225 + hi * 6.5, y, color, 13)
        c.text(774, y + 7, f"{lo:.1f}–{hi:.1f}%", color, 21, "end", True)
    return c


def winds():
    c = Chart("Highest wind in the search area each evening",
              "GFS maxima, January 1 to 30, 2015. Source data/gofast/evenings.csv.", 323)
    c.text(25, 72, "GFS at 25,000 ft   ·   7 pm EST   ·   January 2015")
    for speed in (0, 60, 120):
        y = 268 - speed * 1.25
        c.line(89, y, 776, y)
        c.text(79, y + 6, f"{speed} kt", MUTED, 18, "end")
    for r in rows(ROOT / "data/gofast/evenings.csv"):
        day, speed = int(r["est"][8:10]), float(r["max_kt25"])
        x, y = 78 + 22.9 * day, 268 - 1.25 * speed
        color = RUST if day == 24 else TEAL
        c.line(x, 268, x, y, color, 15)
        if day in (1, 7, 14, 21, 24, 30):
            c.text(x, 298, day, color, 20, "middle", True)
        if day in (7, 24):
            c.text(x, 100, f"Jan {day} · {speed:.1f} kt", color, 20, "middle", True)
    return c


def counters():
    c = Chart("How far apart are the two starts?",
              "Conditional time differences using first displayed minutes and seconds.", 224)
    c.text(25, 73, "Assume a shared, continuous clock showing minutes and seconds")
    a, b = 42 * 60 + 20, 52 * 60 + 45  # First readings in data/dates/{GOFAST,GIMBAL}.png
    for i, (left, right, delta, color) in enumerate([
            ("GoFast  42:20", "Gimbal  52:45", b - a, TEAL),
            ("Gimbal  52:45", "GoFast  42:20", a + 3600 - b, BLUE)]):
        y = 116 + i * 64
        c.text(25, y + 7, left, color, 22, bold=True)
        c.text(775, y + 7, right, color, 22, "end", True)
        c.line(200, y, 282, y, color, 3)
        c.line(518, y, 600, y, color, 3)
        for d in [-9, 9]:
            c.line(590, y + d, 600, y, color, 3)
        c.text(400, y + 7, f"{delta // 60} min {delta % 60} s", INK, 23, "middle", True)
    return c

def minima():
    c = Chart("Which frame should get the average speed?",
              "Figure 7 default path. The line spans all ten intervals used in each mean.", 294)
    c.text(25, 74, "Lowest mean speeds   ·   Default 8 NM path   ·   Figure 7 frame labels")
    data = rows(TIMING / "model.csv")
    for i, kind in enumerate(["ground", "air"]):
        r = min(data, key=lambda t: float(t[f"mean_{kind}_kt"] or "inf"))
        a, b = int(r["mean_start"]), int(r["mean_end"])
        y = 136 + 98 * i
        c.text(25, y + 7, ["Ground", "Air"][i], INK, 22, bold=True)
        c.line(165, y, 750, y, MUTED, 4)
        for j in range(11):
            x = 165 + j * 58.5
            c.line(x, y - 6, x, y + 6, MUTED)
        for value, label, color in [(int(r["label"]), "Plotted", RUST),
                                    (int(float(r["mean_center"])), "Center", TEAL)]:
            x = 165 + 585 * (value - a) / (b - a)
            c.dot(x, y, color, 8)
            c.text(x, y - 16, f"{label} {value}", color, 21, "middle", True)
        for x, label in [(165, a), (750, b)]:
            c.text(x, y + 30, label, MUTED, 19, "middle")
    return c


def timing():
    data = read(TIMING / "sensitivity.json")
    c = Chart("When does the upwind component change sign?",
              "Two 8 NM paths from sensitivity.json. The band marks the Figure 7 rotation.", 252)
    c.text(25, 74, "Both start at 8 NM   ·   120 kt wind   ·   Figure 7 frame labels")
    x = lambda f: 250 + (f - 840) * 3.5
    a, b = data["rotation_band"]
    c.line(x(a), 151, x(b), 151, "#d4e6eb", 120)
    c.text((x(a) + x(b)) / 2, 112, f"Rotation {a}–{b}", INK, 18, "middle")
    for i, (wind, offset, color) in enumerate([(-30, 5, TEAL), (-35, 15, RUST)]):
        r = next(t for t in data["cases"] if
                 (t["start_nm"], t["wind_from_deg"], t["offset_deg"]) == (8, wind, offset))
        frame, = r["grid"]["air_upwind"]
        y = 145 + 47 * i
        c.text(25, y + 7, f'{r["range_reduction_pct"]:.2f}% closer', color, 21, bold=True)
        c.line(x(840), y, x(980), y, GRID)
        c.dot(x(frame), y, color, 8)
        c.text(x(frame) + 14, y - 9, frame, color, 20, bold=True)
    for f in (840, 880, 920, 960):
        c.text(x(f), 234, f, MUTED, 18, "middle")
    return c


def rotation():
    c = Chart("Three measurements of the long rotation",
              "Third rotation crossing times from the main run and two pixel selection checks.", 268)
    c.text(25, 73, "Lines span 10% to 90% of the change   ·   Dots mark halfway   ·   Frame 1 first")
    main = read(ROTATION / "results/summary.json")["runs"][0]
    checks = read(ROTATION / "checks/results.json")["primary"]
    x = lambda f: 273 + 7.8 * (f - 868)
    for i, (label, row, color) in enumerate([("Main measurement", main, TEAL),
                                             ("Edge ellipse", checks["ellipse"], BLUE),
                                             ("Contrast weighting", checks["weighted"], RUST)]):
        y = 121 + 58 * i
        a, m, b = [row["third"][k] for k in ("f10", "f50", "f90")]
        c.text(25, y + 6, label, INK)
        c.text(x(a) - 12, y + 6, a, MUTED, 19, "end")
        c.line(x(a), y, x(b), y, color, 5)
        c.dot(x(m), y, color, 8)
        c.text(x(m), y - 13, m, color, 20, "middle", True)
        c.text(x(b) + 12, y + 6, b, MUTED, 19)
    return c


def axes():
    c = Chart("How the long axis turns on the display",
              "Five-frame median angles from Studies/Rotation/results/axis.csv.", 222)
    c.text(25, 72, "Frame labels start at 1   ·   Clockwise angles are positive")
    data = rows(ROTATION / "results/axis.csv")
    for i, frame in enumerate([850, 870, 890, 910, 930, 950]):
        angle = float(data[frame - 1]["median5_deg"])
        x, y = 80 + i * 128, 145
        u, v = 47 * cos(radians(angle)), 47 * sin(radians(angle))
        c.line(x - 52, y, x + 52, y, MUTED, 1.5, True)
        c.line(x - u, y - v, x + u, y + v, TEAL, 6)
        c.text(x, 102, frame, INK, 20, "middle", True)
        c.text(x, 208, f"{angle:+.1f}°".replace("-", "−"), TEAL, 21, "middle", True)
    return c


def rise():
    c = Chart("Rise against the clouds in three intervals",
              "Projected aircraft up, first template in Claims/data/rise-control.csv.", 296)
    c.text(25, 73, "Projected aircraft up   ·   150 × 75 px template   ·   Frame 1 first")
    for i, (label, key, color) in enumerate([("Direct match", "direct_up", TEAL),
                                              ("Panorama", "panorama_up", BLUE),
                                              ("Level jet", "predicted_up", RUST)]):
        c.text(307 + i * 176, 111, label, color, 20, "middle", True)
        data = rows(ROOT / "Claims/data/rise-control.csv")
        selected = [r for r in data if r["method"] == "projected" and r["crop"] == "1"]
        for j, r in enumerate(selected):
            x, y = 235 + i * 176, 148 + j * 56
            if i == 0:
                c.text(25, y + 9, f'Frames {r["first"]}–{r["last"]}', INK)
            val = float(r[key])
            c.line(x, y - 9, x + 24 * val, y - 9, color, 10)
            c.line(x, y - 17, x, y, MUTED)
            c.text(x, y + 20, f"{val:+.2f} px".replace("-", "−"), color, 20, bold=True)
    return c


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the saved figures")
    args = parser.parse_args()
    figures = {"leveling-step": step, "panorama-drops": drops, "closing-time": closure,
               "transmission": transmission, "january-winds": winds, "counter-order": counters,
               "speed-windows": minima, "upwind-timing": timing, "rotation-checks": rotation,
               "patch-axes": axes, "rise-windows": rise}
    for name, draw in figures.items():
        path = ROOT / "images" / (name + ".svg")
        svg = draw().svg()
        if args.write:
            path.write_text(svg, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != svg:
            raise SystemExit(f"Recheck {path} against its source data")
    print(f"{len(figures)} article figures {'written' if args.write else 'verified'}")


if __name__ == "__main__":
    main()
