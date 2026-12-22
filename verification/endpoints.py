"""Recalculate displacements without importing the study or reading its verdict."""

import csv
from decimal import Decimal as D
import shutil
import subprocess
import tempfile
from hashlib import sha256
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1] / "Studies/Katana"
out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "results"
failures = []


def check(label, got, want, tolerance=0):
    ok = got == want if not tolerance else abs(got - want) <= tolerance
    print(f"{label} = {got}" + ("" if ok else f" FAIL expected {want} ± {tolerance}"))
    if not ok:
        failures.append(label)


def rows(name):
    with (out / name).open(newline="") as f:
        return list(csv.DictReader(f))


def path(name, method):
    records = [r for r in rows(name) if r["method"] == method]
    if [int(r["frame"]) for r in records] != list(range(0, 1031, 5)):
        raise ValueError(f"{name} {method} requires one row per sampled frame in order")
    return [(D(r["x_px"]), D(r["y_px"])) for r in records]


run = json.loads((out / "run.json").read_text())
for name, key, expected in [
    (
        "GIMBAL.wmv",
        "video_sha256",
        "78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd",
    ),
    (
        "azimuth.csv",
        "azimuth_sha256",
        "e6bda216614f36daa5efdaebaba97f53832a8f890c5c2bee3144122d6772fa2c",
    ),
]:
    check(name, sha256((root / "source" / name).read_bytes()).hexdigest(), expected)
    check(key, run[key], expected)
check(
    "decoded_gray_sha256",
    run["decoded_gray_sha256"],
    "64f65c41be30f506f1655f63742f97285888db2badc6424a46d4bf31f98fe6b2",
)
display = [int(r["frame"]) for r in rows("display.csv")]
check("display rows", len(display), 1031)
check("consecutive 0..1030", display == list(range(1031)), True)
matches = rows("matches.csv")
check("cloud matches", len(matches), 8179)
check("frame pairs", len({(r["f0"], r["f1"]) for r in matches}), 613)
bank = path("paths.csv", "pitch3.6")
proj = path("orientation_paths.csv", "projected")
add = path("orientation_paths.csv", "additive")
print("Largest |pitch3.6 - additive| in y (px)", max(abs(a[1] - b[1]) for a, b in zip(add, bank)))
drops = []
for method, coords, px, deg in [
    ("pitch3.6", bank, D("441.70"), D("0.361")),
    ("projected", proj, D("42.20"), D("0.035")),
]:
    (x0, y0), (x1, y1) = coords[0], coords[-1]
    print(f"{method} ({len(coords)} placements) f0 ({x0},{y0}) f1030 ({x1},{y1})")
    dy = y1 - y0
    angle = dy * D("0.35") / 428
    check(f"{method} dy (px)", dy, px, D("0.005"))
    check(f"{method} down (deg)", angle, deg, D("0.0005"))
    print(f"  signed deviations from README table = {dy - px:+.9f} px, {angle - deg:+.9f} deg")
    drops.append(dy)
print(f"Difference = {drops[0] - drops[1]} px")
if failures:
    sys.exit("MISMATCH: " + ", ".join(failures))
print("Both endpoint displacements agree within the declared tolerances.")

# Check for sensitivity to a transcription error even if the saved summary is correct.
if "--copy" not in sys.argv:
    with tempfile.TemporaryDirectory() as directory:
        dest = Path(directory)
        for name in (
            "run.json",
            "matches.csv",
            "display.csv",
            "paths.csv",
            "summary.json",
            "orientation.json",
        ):
            shutil.copyfile(out / name, dest / name)
        data = rows("orientation_paths.csv")
        (final,) = [r for r in data if r["frame"] == "1030" and r["method"] == "projected"]
        final["y_px"] = str(D(final["y_px"]) - 1)
        with (dest / "orientation_paths.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        proc = subprocess.run(
            [sys.executable, __file__, dest, "--copy"], capture_output=True, text=True
        )
        if (
            proc.returncode != 1
            or "MISMATCH: projected dy (px), projected down (deg)" not in proc.stderr
        ):
            sys.exit("Expected rejection of the edited endpoint")
        print("Control passed. A one-pixel error in the projected position was detected.")
