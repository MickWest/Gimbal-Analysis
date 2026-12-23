"""Compare assumed sightline changes with the cloud panorama. Run with Reconstruction requirements."""
import argparse
import csv
import io
import math
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1] / "data"
STUDIES = DATA.parents[1] / "Studies"
TIMING = STUDIES / "Reconstruction/timing"
KATANA = STUDIES / "Katana/results"
SAVED = DATA / "tilt.csv"
FT = 6076.12


def read(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def down(start, end, initial=2.0, gain_ft=0.0):
    """Additional depression in degrees. Horizontal range in NM, relative climb in feet."""
    height = start * FT * math.tan(math.radians(initial))
    return math.degrees(math.atan2(height - gain_ft, end * FT)) - initial


def family():
    # Reuse the earlier wind-aligned grid, with no changes to the horizontal tracks.
    sys.path.insert(0, str(TIMING / "scripts"))
    import paired
    import numpy as np

    scene = paired.paper()
    paths = []
    for row in read(TIMING / "results/paired/grid.csv"):
        start = float(row["start_nm"])
        if not (6 <= start <= 8 and row["status"] == "ok" and 10 <= float(row["close_pct"]) <= 20):
            continue
        ranges = paired.solve(scene, [start], float(row["wind_deg"]))[0][0]
        if abs(100 * (1 - ranges[-1] / start) - float(row["close_pct"])) > 1e-6:
            raise ValueError("Range change differs from saved timing study")
        horizontal = ranges * np.linalg.norm(scene[2][:, :2], axis=1)
        paths.append([down(horizontal[0], x) for x in horizontal])
    same_tenth = [p for p in paths if 0.35 <= p[-1] < 0.45]
    print(f"{len(paths)} eligible, {len(same_tenth)} end at 0.4 to nearest tenth")
    if (len(paths), len(same_tenth)) != (190, 74):
        raise ValueError("Review path counts")
    return paths, same_tenth


def table():
    paths, matched = family()
    panorama = {(r["method"], int(r["frame"])): float(r["y_px"]) * .35 / 428
                for r in read(DATA / "orientation_paths.csv")}
    streaks = {int(r["frame"]): float(r["streak_drop"]) for r in read(KATANA / "streaks.csv")}
    heights = read(DATA / "figure6-height.csv")
    d0 = float(heights[0]["horizontal_nm"])
    e0 = float(heights[0]["model_elevation_deg"])
    rows = []
    for i, r in enumerate(heights):
        frame = int(r["frame"]) - 1
        if frame != 10 * i:
            raise ValueError("Unexpected model clock")
        d = float(r["horizontal_nm"])
        fixed = down(d0, d, -e0) if i else 0.0
        if abs(fixed - (e0 - float(r["constant_height_elevation_deg"]))) > 1e-7:
            raise ValueError("Fixed-height check failed")
        subset = [p[i] for p in matched]
        slant = d / math.cos(math.radians(float(r["model_elevation_deg"])))
        rows.append(dict(wmv_zero=frame, model_label=frame+1, slant_nm=slant, horizontal_nm=d,
                         fixed_down=fixed, paper_down=e0-float(r["model_elevation_deg"]),
                         bank_down=panorama["additive", frame],
                         projected_down=panorama["projected", frame], streak_down=streaks[frame],
                         all_min=min(p[i] for p in paths), all_max=max(p[i] for p in paths),
                         match_min=min(subset), match_max=max(subset)))
    if len(rows) != 104 or rows[60]["bank_down"] <= rows[60]["all_max"]:
        raise ValueError("Review the comparison at 20 seconds")
    return rows


def plot(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.ticker import FuncFormatter

    ink, gray = "#142C41", "#476173"
    blue, orange, teal = "#1A59A6", "#BD4D12", "#00776F"
    fig, ax = plt.subplots(figsize=(11, 6.45))
    fig.subplots_adjust(left=.095, right=.79, bottom=.205, top=.78)
    fig.text(.045, .913, "When would the camera look down?", fontsize=22, weight="bold", color=ink)
    fig.text(.045, .85, "Change since the first picture in degrees   /   Positive values mean farther down",
             fontsize=12.5, color=gray)
    x = [r["wmv_zero"] / 30 for r in rows]

    def series(key):
        return [r[key] for r in rows]

    ax.fill_between(x, series("match_min"), series("match_max"), color="#F8DBC2")
    ax.axhline(0, color="#8194A4", lw=1)
    ax.axvline(20, color=gray, ls=":", lw=1.25)
    for key, label, color, ls, dy in [
        ("bank_down", "Cloud panorama\nbank + pitch", blue, "-", .024),
        ("fixed_down", "Default ranges\nfixed height gap", orange, "-", -.027),
        ("paper_down", "Paper’s assumed\nelevation", ink, "--", -.008),
        ("projected_down", "Cloud panorama\nprojected up", teal, "-.", .017),
    ]:
        y = series(key)
        ax.plot(x, y, color=color, lw=2.4, ls=ls)
        ax.annotate(label, xy=(x[-1], y[-1]), xytext=(x[-1]+1.2, y[-1]+dy), va="center",
                    fontsize=10.8, weight="bold", color=color, annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", lw=1.2, color=color))
        if key in {"bank_down", "fixed_down"}:
            ax.scatter(20, y[60], s=62, c=color, edgecolor="white", zorder=5)
            ax.annotate(f"{y[60]:+.3f}°".replace("-", "−"), (20, y[60]), xytext=(-9, 12 if key=="bank_down" else -22),
                        textcoords="offset points", color=color, weight="bold", ha="right", fontsize=11)
    ax.annotate("74 fixed-height paths\nending near 0.4° down", xy=(26,.115), xytext=(14.8,.18),
                fontsize=11, color="#83431B", ha="center",
                arrowprops=dict(arrowstyle="->", color="#83431B", lw=1.3))
    ax.set(xlim=(0, x[-1]), ylim=(-.16,.47), xticks=[0,5,10,15,20,25,30,x[-1]])
    ax.set_xticklabels(["0","5","10","15","20","25","30","34.3 s"])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.1f}°".replace("-", "−")))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DCE4EB")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=gray, labelsize=11)
    fig.text(.045,.078,"The panorama tracks the frame center against clouds. The model curves describe a sightline.",
             color=ink, fontsize=11)
    fig.text(.045,.037,"Comparing them directly assumes correct leveling, stable cloud bearings and centered tracking.",
             color=gray, fontsize=10.5)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the table instead of checking it")
    parser.add_argument("--plot", type=Path, help="optional figure destination")
    args = parser.parse_args()
    print("8 to 6.8 NM, initial gap (ft)", 8*FT*math.tan(math.radians(2)))
    print("Using 4249 ft, final depression", math.degrees(math.atan2(4249, 6.8*FT)))
    print("Additional depression for 0 and 250 ft of climb", down(8, 6.8), down(8, 6.8, gain_ft=250))
    print("Same fraction from 32 NM", down(32, 27.2))
    print("Slant-range convention", math.degrees(math.asin(8*math.sin(math.radians(2))/6.8))-2)
    rows = table()
    gap = rows[0]["horizontal_nm"] * math.tan(math.radians(2))
    for i in (60, 103):
        angle = math.radians(2 + rows[i]["bank_down"])
        print("Picture", rows[i]["wmv_zero"], "required horizontal range at fixed gap (NM)",
              gap / math.tan(angle), "or gain at default ranges (ft)",
              FT * (gap - rows[i]["horizontal_nm"] * math.tan(angle)))
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f"{v:.7f}" if isinstance(v, float) else v for k, v in row.items()})
    data = stream.getvalue().encode()
    if args.write:
        SAVED.write_bytes(data)
    elif SAVED.read_bytes() != data:
        raise ValueError("Recomputed table differs")
    for i in (0, 32, 60, 103):
        print(rows[i])
    if args.plot:
        plot(rows, args.plot)


if __name__ == "__main__":
    main()
