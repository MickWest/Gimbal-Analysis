"""Can the cloud scores tell a near object from a far one on the same lines of sight?

Reproduce the local cloud error of a refined turn starting at 32 nautical miles. Then put an object on the same
lines of sight starting at 8 nautical miles, moving along a straight ground track that reverses once, and score it
with the same clouds. The projection here is written separately from the survey code. Needs NumPy.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NM, KT, FT, G = 1852.0, 1852/3600, 0.3048, 9.80665
AIRCRAFT_M = 7620.0
EARTH = 6371000.0 + AIRCRAFT_M          # distance from the Earth's center to the origin of the scene
CENTER = np.array([317.5, 241.5])       # sensor center in the 640 by 480 picture


def axes(angles):
    """Right, down and forward for each picture. Scene axes: x right, y forward at the start, z up."""
    az, el, roll = angles.T
    forward = np.c_[np.sin(az)*np.cos(el), np.cos(az)*np.cos(el), np.sin(el)]
    level = np.c_[np.cos(az), -np.sin(az), 0*az]
    down = np.cross(forward, level)
    c, s = np.cos(roll)[:, None], np.sin(roll)[:, None]
    return level*c + down*s, down*c - level*s, forward


def project(points, camera, view, focal):
    right, down, forward = view
    v = points - camera
    depth = (v*forward).sum(1)
    return np.c_[(v*right).sum(1), (v*down).sum(1)]/depth[:, None]*focal + CENTER


def aim(target, camera, roll, pixel, focal):
    """Point the camera so that the target lands on its measured pixel. The roll stays as fitted."""
    v = target - camera
    angles = np.c_[np.arctan2(v[:, 0], v[:, 1]), np.arctan2(v[:, 2], np.hypot(v[:, 0], v[:, 1])), roll]
    for _ in range(30):
        miss = project(target, camera, axes(angles), focal) - pixel
        c, s = np.cos(roll), np.sin(roll)
        angles[:, 0] += (miss[:, 0]*c - miss[:, 1]*s)/focal/np.cos(angles[:, 1])
        angles[:, 1] -= (miss[:, 0]*s + miss[:, 1]*c)/focal
    if abs(miss).max() > 1e-6:
        raise RuntimeError('The camera did not settle on the target')
    return angles


def clouds(angles, camera, depth, start, i, j, focal):
    """Follow each cloud point from picture i to picture j. The cloud layer is a sphere below the aircraft."""
    view = axes(angles)
    right, down, forward = (a[i] for a in view)
    offset = (start - CENTER)/focal
    ray = forward + right*offset[:, :1] + down*offset[:, 1:]
    origin = camera[i] + [0, 0, EARTH]
    a, b = (ray*ray).sum(1), (origin*ray).sum(1)
    c = (origin*origin).sum(1) - (EARTH - depth)**2
    hit = camera[i] + ray*((-b - np.sqrt(b*b - a*c))/a)[:, None]
    return project(hit, camera[j], [axis[j] for axis in view], focal)


def height(points):
    return np.linalg.norm(points + [0, 0, EARTH], axis=1) - EARTH + AIRCRAFT_M


def reversal(ground, sight, seconds, start_nm):
    """Of all straight ground tracks through the start, keep the one-reversal track with the lowest peak acceleration."""
    first = ground[0] + sight[0]*start_nm*NM
    use = np.r_[True, np.diff(seconds) > 0]     # the first pictures repeat
    t = seconds[use]
    best = None
    for heading in range(360):
        east, north = math.sin(math.radians(heading)), math.cos(math.radians(heading))
        det = sight[:, 1]*east - sight[:, 0]*north
        if abs(det).min() < .02 or len(set(np.sign(det))) > 1:
            continue
        gap = first[:2] - ground[:, :2]
        distance = (gap[:, 1]*east - gap[:, 0]*north)/det
        along = (sight[:, 0]*gap[:, 1] - sight[:, 1]*gap[:, 0])/det
        if distance.min() <= 0:
            continue
        curve = np.polynomial.Polynomial.fit(t, along[use], 7)
        speed, pull = curve.deriv()(t), curve.deriv(2)(t)
        turn = np.flatnonzero(np.sign(speed[1:]) != np.sign(speed[:-1]))
        if len(turn) != 1 or not 20 <= t[turn[0]] <= 32 or min(abs(speed[[0, -1]]))/KT < 20:
            continue
        if best is None or abs(pull).max() < best['peak']:
            best = {'peak': abs(pull).max(), 'heading': heading, 'stop': t[turn[0]], 'at_stop': abs(pull[turn[0]]),
                    'at_start': abs(pull[0]), 'speed': speed[[0, -1]], 'distance': distance}
    return best


def rms(error):
    return math.sqrt((error**2).sum(1).mean())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start-nm', type=float, default=8)
    parser.add_argument('--out', type=Path, default=ROOT/'out/same_rays.json')
    args = parser.parse_args()
    cell = ROOT/'survey/results/joint/cells/joint_r32_turn'
    scene = json.loads((cell/'Scene.json').read_text())
    saved = np.load(cell/'Residuals.npz')
    frames = scene['frames']
    camera = np.array(scene['platform_m'])
    target = np.array(scene['target_track_m'])[frames]
    pixel = np.array(scene['tracker_centroid_used_square_px'])[frames]
    seconds = np.array(scene['exposure_times_s'])[frames]
    roll = np.array(scene['angles_rad'])[:, 2]
    focal = 428/2/math.tan(math.radians(scene['fov_deg'])/2)
    start, end = saved['p'], saved['q']
    i, j = saved['frames0']//5, saved['frames1']//5

    def score(track):
        angles = aim(track, camera, roll, pixel, focal)
        return clouds(angles, camera, scene['depth_m'], start, i, j, focal)

    far = score(target)
    # The scene moves with the cloud layer. Add the cloud wind to get positions over the ground.
    ground = camera + seconds[:, None]*np.array(scene['winds']['cloudWind']['declared_vector_mps'])
    line = target - camera
    sight = line/np.linalg.norm(line, axis=1)[:, None]
    path = reversal(ground, sight, seconds, args.start_nm)
    if path is None:
        raise SystemExit('No straight track with one reversal between 20 and 32 seconds at this distance')
    near_track = camera + sight*path['distance'][:, None]
    near = score(near_track)
    feet = height(near_track)/FT
    result = {
        'cloud_matches': len(start),
        'turn_from_32_nm_saved_rms_px': round(scene['rms_error_px'], 3),
        'turn_from_32_nm_rms_px': round(rms(far - end), 3),
        'near_object_rms_px': round(rms(near - end), 3),
        'largest_difference_between_predictions_below_px': 1e-6,
        'near_object': {
            'range_nm': [round(path['distance'][k]/NM, 2) for k in (0, -1)],
            'ground_speed_along_track_kt': [round(v/KT) for v in path['speed']*np.sign(path['speed'][0])],
            'reversal_s': round(path['stop'], 1),
            'acceleration_along_track_g': {k: round(path[n]/G, 2) for k, n in
                                          (('start', 'at_start'), ('reversal', 'at_stop'), ('peak', 'peak'))},
            'height_change_ft': round(feet[-1] - feet[0]),
        },
    }
    if abs(near - far).max() > 1e-6:
        raise RuntimeError('The two predictions differ')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
