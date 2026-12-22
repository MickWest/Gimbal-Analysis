"""Exploratory test of a stationary cloud layer on a sphere, without a target.

Match the first and last azimuths by choosing observer speed. Then test
every intermediate azimuth against the same model. All angles internal
to the geometry are in radians. Lengths are in meters except where noted.
"""

import numpy as np
from scipy.optimize import brentq
from numpy import sin, cos, tan, arctan2, deg2rad as rad, rad2deg as deg
from leveling import EARTH, DT, G, SCALE, table, fit, angles

display = table("display")
azobs = display[4, ::5]
az0 = rad(azobs[0])
e0 = rad(2)
b = rad(display[3])
turn_per_speed = (G * DT * (tan(b[:-1]) + tan(b[1:])) / 2).reshape(-1, 5).sum(axis=1)


def endpoint_radius(d, angle):
    return np.hypot(EARTH - d * tan(angle), d)


def unit(vec):
    return vec / np.linalg.norm(vec, axis=-1, keepdims=True)


def observer(v):
    # Right, forward, up orthonormal vectors in a fixed Cartesian basis.
    right, head, up = np.eye(3)
    frames = [[right, head, up]]
    a = 5 * DT * v / EARTH
    for phi in turn_per_speed / v:
        # Half heading change, surface great-circle step, half heading change.
        c, s = cos(phi / 2), sin(phi / 2)
        right, head = c * right - s * head, s * right + c * head
        head, up = cos(a) * head - sin(a) * up, sin(a) * head + cos(a) * up
        right, head = c * right - s * head, s * right + c * head
        frames.append([right, head, up])
    return np.array(frames)


def sight(az, down, triad):
    right, head, up = np.moveaxis(triad, -2, 0)

    def comp(x):
        return np.asarray(x)[..., None]

    return comp(cos(down)) * (comp(cos(az)) * head + comp(sin(az)) * right) - comp(sin(down)) * up


def range_to_shell(down, height_diff):
    # Stable near branch of ray-sphere intersection.
    c = height_diff * (2 * EARTH - height_diff)
    z = EARTH * sin(down)
    return c / (z + np.sqrt(z * z - c))


def camera(triad, steps, dkm, patch_deg):
    # At step start the assumed patch is patch_deg below boresight and centered laterally.
    # The observed image translation dictates its end location in the next leveled frame.
    patch = rad(patch_deg)
    height = EARTH - endpoint_radius(1000 * dkm, e0 + patch)
    az, down = az0, e0
    path = [(az, down)]
    for i, (dx, dy) in enumerate(steps):
        dist = range_to_shell(down + patch, height)
        cloud = EARTH * triad[i, 2] + dist * sight(az, down + patch, triad[i])
        ray = unit(cloud - EARTH * triad[i + 1, 2])
        xx, yy, zz = triad[i + 1] @ ray
        x, y = -dx, tan(patch) - dy
        down = np.arcsin(-zz * np.sqrt(1 + x * x / (1 + y * y))) - np.arctan(y)
        az = arctan2(xx, yy) - arctan2(x, cos(down) - y * sin(down))
        path.append((az, down))
    return np.array(path)


def main():
    errors = []
    for mode, theta in angles(display[3, ::5], azobs).items():
        path, _, _ = fit(table("matches"), theta)
        steps = np.diff(np.column_stack((path.real, path.imag)), axis=0) * rad(SCALE)
        for km in (25, 50, 100, 150):
            for offset in (0.05, 0.10, 0.15):

                def residual(speed):
                    return deg(camera(observer(speed), steps, km, offset)[-1, 0]) - azobs[-1]

                speed = brentq(residual, 145.0, 220.0)
                az, down = deg(camera(observer(speed), steps, km, offset)).T
                delta = az - azobs
                if not np.all(np.isfinite(delta)) or abs(delta[-1]) > 1e-6:
                    raise ValueError("Endpoint fitting failed")
                # A constant shift minimizing max absolute error centers the range of differences.
                errors.append(np.ptp(delta) / 2)
                print(
                    f"{mode} {km} km offset {offset} deg, {speed:.4f} m/s, "
                    f"depression change {down[-1] - down[0]:.6f} deg, "
                    f"{np.count_nonzero(abs(delta) > 0.5)} outside ±0.5 deg before shift, "
                    f"max error after shift {errors[-1]:.6f} deg"
                )
    print(f"{len(errors)} cases, best maximum error {min(errors):.6f} deg")
    if min(errors) <= 0.5:
        raise ValueError("At least one case is within the assumed rounding tolerance")


if __name__ == "__main__":
    main()
