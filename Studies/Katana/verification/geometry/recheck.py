#!/usr/bin/env python3
"""Check path geometry and point alignment from two CSV exports.

Run with Python 3.8+ and pass paths.csv followed by matches.csv.
The three method names, image center, rotation convention and angular scale
are inputs. This checks the exported numbers only. It cannot verify the
underlying images, choice of matches, calibration or physical interpretation.
"""

import argparse
import csv
import math


METHODS = ("images", "bank", "pitch3.6")
IMAGE_CENTER = (317.5, 241.5)
DEG_PER_PIXEL = 0.35 / 428


def read_paths(filename):
    paths = {name: {} for name in METHODS}
    with open(filename, encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            name = row["method"]
            if name in paths:
                frame = int(row["frame"])
                if frame in paths[name]:
                    raise ValueError(f"Duplicate frame {frame} for {name}")
                paths[name][frame] = tuple(float(row[k]) for k in ("x_px", "y_px", "rotation_deg"))
    return paths


def read_matches(filename):
    with open(filename, encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            yield (int(row["f0"]), int(row["f1"]), float(row["x0"]), float(row["y0"]),
                   float(row["x1"]), float(row["y1"]))


def geometry(path):
    frames = sorted(path)
    x0, y0, _ = path[frames[0]]
    x1, y1, _ = path[frames[-1]]
    dx, dy = x1 - x0, y1 - y0
    chord = math.hypot(dx, dy)
    if chord == 0:
        raise ValueError("Coincident endpoints do not define a chord direction")

    def distance(frame):
        x, y, _ = path[frame]
        return abs(dx * (y - y0) - dy * (x - x0)) / chord

    peak = max(frames, key=distance)
    return chord, distance(peak), peak, dy


def project(pose, x, y):
    cx, cy, degrees = pose
    u, v = x - IMAGE_CENTER[0], y - IMAGE_CENTER[1]
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    # In axes with y increasing down, a positive quarter turn maps right to down.
    return cx + c * u - s * v, cy + s * u + c * v


def alignment_rms(path, matches):
    # Every match gets the same weight, including matches across longer gaps.
    squared = (math.dist(project(path[i], x0, y0), project(path[j], x1, y1)) ** 2
               for i, j, x0, y0, x1, y1 in matches)
    return math.sqrt(math.fsum(squared) / len(matches))


def self_test():
    # A 3-4-5 chord with interior points on opposite sides, at distances 2 and 3.
    path = {0: (10, 5, 0), 1: (9, 7, 0), 2: (13, 4, 0), 3: (13, 9, 0)}
    if geometry(path) != (5, 3, 2, 4):
        raise ArithmeticError("Chord check failed")
    # The rotated point lands at (4, 3). The two residuals should be 0 and 5.
    poses = {0: (4, 2, 90), 1: (0, 0, 0)}
    pairs = [(0, 1, 318.5, 241.5, 321.5, 244.5), (0, 1, 318.5, 241.5, 318.5, 240.5)]
    if not math.isclose(alignment_rms(poses, pairs), math.sqrt(12.5)):
        raise ArithmeticError("Rotation or RMS check failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths_csv")
    parser.add_argument("matches_csv")
    args = parser.parse_args()
    self_test()
    paths = read_paths(args.paths_csv)
    matches = list(read_matches(args.matches_csv))
    if not matches:
        parser.error("No matches")
    print(f"Self-tests passed. Using {len(matches)} point pairs.")
    for name, path in paths.items():
        if len(path) < 2:
            parser.error(f"Need at least two frames for {name}")
        chord, peak, frame, dy = geometry(path)
        print(f"{name} ({len(path)} frames, {min(path)} to {max(path)})")
        print(f"  Chord {chord:.10f} px, maximum perpendicular distance {peak:.10f} px at frame {frame}")
        print(f"  Net y {dy:+.10f} px", end="")
        print(f" ({dy * DEG_PER_PIXEL:+.10f} deg)" if name != "images" else "")
        print(f"  RMS point separation {alignment_rms(path, matches):.10f} px")


if __name__ == "__main__":
    main()
