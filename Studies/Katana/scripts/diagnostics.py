"""Compare image turns, patch errors and pitch-corrected paths from exported data."""

import csv
import os
from pathlib import Path

import numpy as np
from analyze import read_pairs, solve
from registration import CENTER, rotation
from scipy.ndimage import median_filter
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parents[1]
SCALE = 0.35 / 428
REFERENCE = "pitch3.6"


def read_paths(source):
    with (source / "paths.csv").open() as stream:
        rows = list(csv.reader(stream))[1:]
    paths = {
        key: np.array([row[1:5] for row in rows if row[0] == key], float)
        for key in ("images", "short", "long", REFERENCE)
    }
    for path in paths.values():
        if not np.array_equal(path[:, 0], np.arange(0, 1031, 5)):
            raise ValueError("Incomplete path or unexpected frame numbering")
    return paths


def alternatives(source, edges):
    hud = np.genfromtxt(source / "display.csv", names=True, delimiter=",")
    if not np.array_equal(hud["frame"], np.arange(1031)):
        raise ValueError("Missing or reordered display frame")
    az = np.deg2rad(hud["azimuth_deg"][::5])

    def refit(bank_deg, select=None):
        b = np.deg2rad(bank_deg[::5])
        theta = b + np.arctan(np.tan(np.deg2rad(3.6) / np.cos(b)) * np.sin(az))
        return solve(edges, theta, select)[1][:, :4]

    # Hold bank and azimuth fixed. Split using the first point in each match.
    paths = {
        "pitch3.6_upper": refit(hud["bank_deg"], lambda e, m: m[1] < 337),
        "pitch3.6_lower": refit(hud["bank_deg"], lambda e, m: m[1] >= 337),
    }
    # Now retain all matches and read each arm separately, filtering before sampling.
    for arm in ("left", "right"):
        raw = hud[f"{arm}_arm_deg"]
        paths[f"pitch3.6_{arm}"] = refit(
            savgol_filter(median_filter(raw, size=5), 31, 2)
        )
    return paths


def residuals(paths, edges, out):
    def place(poses, frame, xy):
        _, x, y, angle = poses[frame // 5]
        return (xy - CENTER) @ rotation(np.deg2rad(angle)).T + [x, y]

    # Subtract the later registered position from the earlier one, y positive down.
    with (
        (out / "residuals.csv").open("w", newline="") as points,
        (out / "columns.csv").open("w", newline="") as pairs,
    ):
        p = csv.writer(points, lineterminator="\n")
        q = csv.writer(pairs, lineterminator="\n")
        p.writerow(
            ["method", "f0", "f1", "x0", "y0", "x1", "y1", "error_x_px", "error_y_px"]
        )
        q.writerow(["method", "f0", "f1", "shared_rows", "mean_145_minus_313_px"])
        for name in ("images", REFERENCE):
            poses = paths[name]
            diffs = []
            for edge in edges:
                a, b = edge["f0"], edge["f1"]
                m = edge["matches"]

                errors = place(poses, a, m[:, :2]) - place(poses, b, m[:, 2:])
                for xy, err in zip(m, errors):
                    p.writerow([name, a, b, *xy, *err])
                if b - a != 15:
                    continue
                yerr = {(x, y): dy for (x, y, _, _), (_, dy) in zip(m, errors)}
                shared = [
                    dy - yerr[313, y]
                    for (x, y), dy in yerr.items()
                    if x == 145 and (313, y) in yerr
                ]
                if shared:
                    diffs.append(np.mean(shared))
                    q.writerow([name, a, b, len(shared), diffs[-1]])
            if not diffs:
                raise ValueError("No comparable 15-frame pairs")
            print(
                f"{name} 145 minus 313: {sum(v > 0 for v in diffs)}/{len(diffs)} positive, mean {np.mean(diffs):+.4f} px"
            )


def plot(paths, out):
    os.environ.setdefault("MPLCONFIGDIR", str(out / ".mpl"))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context(
        {"font.size": 12, "axes.spines.top": False, "axes.spines.right": False}
    ):
        fig, (a, b) = plt.subplots(2, 1, figsize=(11.5, 8.5), layout="constrained")
        for ax in (a, b):
            ax.grid(color="#dce4eb")
            ax.set_axisbelow(True)
            ax.set_xlabel("WMV frame")
            ax.set_xlim(0 if ax is a else 500, 1030)
        a.set_title(
            "Change in rotation applied to each image since frame 0",
            loc="left",
            weight="bold",
        )
        a.set_ylabel("Rotation (°, positive clockwise)")
        for key, label, color, style in [
            ("images", "Clouds · all pairs", "#244b73", "-"),
            ("short", "5-frame gaps", "#11917b", "--"),
            ("long", "10–15-frame gaps", "#92549b", ":"),
            (REFERENCE, "Bank + pitch", "#ba4b28", "-"),
        ]:
            frame, _, _, angle = paths[key].T
            a.plot(frame, angle - angle[0], style, label=label, color=color, lw=2.3)
        a.legend(loc="lower left", framealpha=0.97)
        b.set_title(
            "Apparent drop with bank and pitch correction  ·  detail from frame 500",
            loc="left",
            weight="bold",
        )
        b.set_ylabel("Degrees down from frame 0")
        for key, label, color, style in [
            ("pitch3.6_upper", "Upper patches", "#244b73", "-"),
            ("pitch3.6_lower", "Lower patches", "#11917b", "-"),
            ("pitch3.6_left", "Left arm", "#92549b", "--"),
            ("pitch3.6_right", "Right arm", "#947106", "--"),
            (REFERENCE, "All patches, both arms", "#ba4b28", "-"),
        ]:
            frame, _, y, _ = paths[key].T
            visible = frame >= 500
            b.plot(
                frame[visible],
                y[visible] * SCALE,
                style,
                label=label,
                color=color,
                lw=2.2,
            )
            k = np.argmax(y)
            b.scatter(
                frame[k], y[k] * SCALE, s=58, c=color, zorder=5, edgecolors="white"
            )
        b.invert_yaxis()
        b.legend(loc="upper right", ncol=3, framealpha=0.97, fontsize=10)
        fig.text(
            0.5,
            -0.028,
            "Dots mark the largest drop in each fit. The lower plot assumes 0.35° per 428 pixels.",
            ha="center",
            fontsize=11,
        )
        fig.savefig(out / "diagnostics.png", dpi=150, bbox_inches="tight")
        plt.close(fig)


def run(source, out):
    out.mkdir(parents=True, exist_ok=True)
    paths = read_paths(source)
    edges = read_pairs(source / "matches.csv")
    paths.update(alternatives(source, edges))
    with (out / "diagnostics.csv").open("w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(
            [
                "method",
                "frame",
                "x_px",
                "y_px",
                "rotation_deg",
                "change_deg",
                "conditional_down_deg",
                "short_of_max_drop_px",
            ]
        )
        for key, path in paths.items():
            free = key in ("images", "short", "long")
            peak = np.argmax(path[:, 2])
            for frame, x, y, angle in path:
                w.writerow(
                    [
                        key,
                        int(frame),
                        x,
                        y,
                        angle,
                        angle - path[0, 3],
                        "" if free else y * SCALE,
                        "" if free else path[peak, 2] - y,
                    ]
                )
            print(
                f"{key:8s} rotation change {path[-1, 3] - path[0, 3]:+.3f} deg", end=" "
            )
            if not free:
                print(
                    f"end {path[-1, 2]:.3f} px, {path[-1, 2] * SCALE:.6f} deg, peak at {int(path[peak, 0])}",
                    end="",
                )
            print()
    y = paths[REFERENCE][:, 2]
    for f in (775, 815, 995):
        print(f"Frame {f}: {y.max() - y[f // 5]:.4f} px short of maximum drop")
    residuals(paths, edges, out)
    plot(paths, out)


if __name__ == "__main__":
    run(ROOT / "results", ROOT / "out")
