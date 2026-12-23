"""Stitch predicted cloud matches for existing straight flights. Run in Claims/."""
import argparse
import csv
import io
import json
from pathlib import Path
import sys

import numpy as np
import straight as s
from redline import poses, center

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Studies/Katana/scripts"))
from analyze import solve
from clouds import rigid

TABLE = Path("data/tilt-jet.csv")
SCALE = .35 / 428
RULES = ("additive", "projected")


def stitch(pairs, angles):
    split = np.flatnonzero(np.any(np.diff(pairs[:, :2], axis=0), axis=1)) + 1
    edges = [dict(f0=int(m[0, 0]), f1=int(m[0, 1]), matches=m[:, 2:6],
                  transform=rigid(m[:, 2:4], m[:, 4:6])) for m in np.split(pairs, split)]
    paths = {}
    for rule in RULES:
        stats, result = solve(edges, angles[rule])
        if stats["iterations"] >= 40 or stats["points"] != len(pairs):
            raise ValueError("Review registration")
        paths[rule] = result[:, 1:3]
    return paths


def replay():
    models = json.loads(Path("data/straight-fit.json").read_text())["models"]
    links = s.Links(group=False)
    pairs = np.loadtxt("data/matches.csv", delimiter=",", skiprows=1)
    angles = {rule: poses(rule)[s.F, 2]*s.D for rule in RULES}
    observed = stitch(pairs, angles)
    for rule in RULES:
        np.testing.assert_allclose(observed[rule], poses(rule)[s.F, :2], atol=1e-5, rtol=0)
    np.testing.assert_array_equal(pairs[:, :2], np.c_[s.F[links.i], s.F[links.j]])
    # Center the target exactly in every frame. Pass only first pixels and clocks
    # to the projector. simulate's local residual is output minus q, so set q=0
    # to obtain predicted pixels directly. Discard its original weighted path.
    proj = angles["projected"]
    links.p = s.rotate(pairs[:, 2:4] - center, proj[links.i])
    links.q = np.zeros_like(links.p)
    cols = dict(wmv_zero=s.F, seconds=s.T, observed=observed["additive"][:, 1]*SCALE,
                observed_projected=observed["projected"][:, 1]*SCALE)
    for name in ("nominal", "simple", "smooth", "removed"):
        params = models["smooth" if name == "removed" else name]["parameters"]
        x = np.array([params[key] for key in s.names if key in params])
        if x[8] != .35:
            raise ValueError("Check field of view")
        d = links.simulate(x[:12] if name == "removed" else x, detail=True)
        if name == "smooth":
            smooth_ray = d["ray"]
        if name == "removed":
            np.testing.assert_array_equal(smooth_ray, d["ray"])
        if not (min(d["visible"]) > 0 and min(d["discr"]) > 0 and min(d["clearance"]) > 199
                and np.all(d["distance"] > d["range"][links.i]) and np.max(abs(d["local"])) < 214):
            raise ValueError("Cloud projection outside scene")
        predicted = center + s.rotate(d["local"], -proj[links.j])
        paths = stitch(np.c_[pairs[:, :4], predicted], angles)
        gap = paths["additive"] - observed["additive"]
        cols[name+"_bank"] = paths["additive"][:, 1]*SCALE
        cols[name+"_projected"] = paths["projected"][:, 1]*SCALE
        cols[name+"_sightline"] = d["elevation"][0] - d["elevation"]
        cols[name+"_dx_px"], cols[name+"_dy_px"] = gap.T
        print(name, "range NM", d["range"][[0, -1]], "RMS px", s.rms(gap),
              "azimuth in bin", np.mean(abs(d["hud"]) <= .5))
        for key in ("bank", "projected", "sightline"):
            print(key, "picture 600 and end", cols[name+"_"+key][[120, -1]])
    return cols


def plot(cols, dest):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.ticker import FuncFormatter
    ink, gray, blue, orange, teal = "#132F45", "#465F73", "#1A59A6", "#B7470A", "#00776F"
    fig, ax = plt.subplots(figsize=(11, 6))
    fig.subplots_adjust(left=.09, right=.76, top=.77, bottom=.22)
    fig.text(.045, .904, "A distant level flight can give the same apparent drop",
             fontsize=20, color=ink, weight="bold")
    fig.text(.045, .838, "Change from the first picture in degrees    /    Positive means farther down",
             color=gray, fontsize=12)
    t = cols["seconds"]
    ax.axhline(0, color="#94A5B3", lw=1)
    for key, label, color, y in [
        ("observed", "Video panorama", blue, .327),
        ("simple_bank", "Model panorama", orange, .397),
        ("simple_sightline", "Model sightline", teal, .04),
    ]:
        values = cols[key]
        if key == "simple_bank":
            ax.plot(t, values, color=color, marker="o", mfc="white", ms=5, mew=1.7,
                    markevery=[*range(0, 203, 8), 206], lw=1.4, dashes=[3, 4])
        else:
            ax.plot(t, values, color=color, lw=2.8)
        angle = f"{abs(values[-1]):.4f}° up" if values[-1] < 0 else f"{values[-1]:.3f}° down"
        ax.annotate(label+"\n"+angle, xy=(t[-1], values[-1]), xytext=(36, y),
                    va="center", annotation_clip=False, fontsize=11, color=color, weight="bold",
                    arrowprops=dict(arrowstyle="-", color=color, lw=1.3))
    ax.set(xlim=(0, t[-1]), ylim=(-.045, .437), yticks=np.arange(0, .41, .1))
    ax.set_xticks([0, 5, 10, 15, 20, 25, 30, t[-1]], ["0","5","10","15","20","25","30","34.4 s"])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.1f}°"))
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=gray, labelsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE7ED")
    fig.text(.045, .089, "Both panoramas use bank plus pitch. The model tracks a centered target starting 24.71 NM away.",
             fontsize=11, color=ink)
    fig.text(.045, .043, "The flight, observer speed, pitch and one constant roll offset were fitted to this video.",
             fontsize=11, color=gray)
    fig.savefig(dest, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    cols = replay()
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(cols.keys())
    for frame, *row in zip(*cols.values()):
        writer.writerow([frame] + [f"{v:.7f}" for v in row])
    if args.write:
        TABLE.write_bytes(buf.getvalue().encode())
    elif TABLE.read_bytes() != buf.getvalue().encode():
        raise ValueError("Recomputed table differs")
    if args.plot:
        plot(cols, args.plot)
