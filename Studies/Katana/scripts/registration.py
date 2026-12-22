"""Fit registered image centers to overlapping cloud observations."""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

CENTER = np.array([317.5, 241.5])
ANGLE_SCALE = 300.0


def rotation(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s], [s, c]])


def unpack_matches(edges, selected=None):
    frames = np.arange(0, 1031, 5)
    data = []
    for edge in edges:
        for m in edge["matches"]:
            if selected is None or selected(edge, m):
                data.append([edge["f0"] // 5, edge["f1"] // 5, *m[:4]])
    rows = np.array(data)
    if not len(rows):
        raise ValueError("No cloud matches")
    i, j = rows[:, 0].astype(int), rows[:, 1].astype(int)
    # A missing frame is an unidentifiable pose, not something to interpolate away.
    seen = {0}
    for _ in frames:
        before = len(seen)
        for a, b in zip(i, j):
            if a in seen or b in seen:
                seen.update((a, b))
        if len(seen) == before:
            break
    if len(seen) != len(frames):
        raise ValueError(
            f"Disconnected registration graph: {len(seen)}/{len(frames)} frames"
        )
    return frames, i, j, rows[:, 2:4] - CENTER, rows[:, 4:6] - CENTER


def fit_poses(
    edges,
    selected=None,
    weights=None,
    initial=None,
    max_iterations=40,
    fixed_angles=None,
):
    frames, i, j, p, q = unpack_matches(edges, selected)
    n, m = len(frames), len(i)
    z = np.zeros((n, 3)) if initial is None else np.array(initial, copy=True)
    if initial is None:
        # Start with a measured, short-edge spanning tree; then jointly refine.
        known = {0}
        for _ in frames:
            for e in sorted(edges, key=lambda e: e["f1"] - e["f0"]):
                a, b = e["f0"] // 5, e["f1"] // 5
                angle, tx, ty = e["transform"]
                delta = rotation(angle) @ CENTER + [tx, ty] - CENTER
                if a in known and b not in known:
                    z[b, 0] = z[a, 0] - angle * ANGLE_SCALE
                    z[b, 1:] = z[a, 1:] - rotation(z[b, 0] / ANGLE_SCALE) @ delta
                    known.add(b)
                elif b in known and a not in known:
                    z[a, 0] = z[b, 0] + angle * ANGLE_SCALE
                    z[a, 1:] = z[b, 1:] + rotation(z[b, 0] / ANGLE_SCALE) @ delta
                    known.add(a)
            if len(known) == n:
                break
    weights = np.ones(m) if weights is None else np.asarray(weights)
    if fixed_angles is not None:
        z[:, 0] = (np.asarray(fixed_angles) - fixed_angles[0]) * ANGLE_SCALE
    active = np.arange(3 * (n - 1))
    if fixed_angles is not None:
        active = active[active % 3 != 0]

    def evaluate(zz, jac=False):
        a = zz[:, 0] / ANGLE_SCALE
        c, s = np.cos(a), np.sin(a)
        rp = np.column_stack(
            [c[i] * p[:, 0] - s[i] * p[:, 1], s[i] * p[:, 0] + c[i] * p[:, 1]]
        )
        rq = np.column_stack(
            [c[j] * q[:, 0] - s[j] * q[:, 1], s[j] * q[:, 0] + c[j] * q[:, 1]]
        )
        residual = rp + zz[i, 1:] - rq - zz[j, 1:]
        if not jac:
            return residual
        rr, cc, vv = [], [], []
        for indices, rotated, sign in [(i, rp, 1), (j, rq, -1)]:
            keep = indices > 0
            k = np.flatnonzero(keep)
            col = (indices[keep] - 1) * 3
            rr.extend([2 * k, 2 * k + 1, 2 * k, 2 * k + 1])
            cc.extend([col, col, col + 1, col + 2])
            vv.extend(
                [
                    -sign * rotated[keep, 1] / ANGLE_SCALE,
                    sign * rotated[keep, 0] / ANGLE_SCALE,
                    np.full(len(k), sign),
                    np.full(len(k), sign),
                ]
            )
        J = coo_matrix(
            (np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))),
            shape=(2 * m, 3 * (n - 1)),
        ).tocsr()
        return residual, J[:, active]

    def objective(residual):
        # Isotropic soft-L1 on each 2D patch error; explicit 1.5-pixel scale.
        return float(
            np.sum(
                weights
                * 2
                * 1.5**2
                * (np.sqrt(1 + np.sum(residual**2, axis=1) / 1.5**2) - 1)
            )
        )

    history = []
    for iteration in range(max_iterations):
        residual, J = evaluate(z, True)
        norm = np.sum(residual**2, axis=1)
        scale = np.repeat(np.sqrt(weights / np.sqrt(1 + norm / 1.5**2)), 2)
        WJ = J.multiply(scale[:, None]).tocsr()
        increment = spsolve((WJ.T @ WJ).tocsc(), -(WJ.T @ (residual.ravel() * scale)))
        step = np.zeros(3 * (n - 1))
        step[active] = increment
        step = step.reshape(n - 1, 3)
        cost = objective(residual)
        factor = 1.0
        for _ in range(15):
            candidate = z.copy()
            candidate[1:] += factor * step
            newcost = objective(evaluate(candidate))
            if newcost <= cost:
                break
            factor *= 0.5
        if not np.isfinite(newcost):
            raise ValueError("Singular pose fit")
        if newcost > cost:
            break
        z = candidate
        history.append(newcost)
        if np.max(np.abs(factor * step)) < 1e-5 or abs(cost - newcost) < 1e-8 * max(
            1.0, cost
        ):
            break
    residual = evaluate(z)
    errors = np.linalg.norm(residual, axis=1)
    return (
        z,
        {
            "points": m,
            "median_px": float(np.median(errors)),
            "rms_px": float(np.sqrt(np.mean(errors**2))),
            "p95_px": float(np.percentile(errors, 95)),
            "iterations": len(history),
            "objective": objective(residual),
        },
        (i, j, p, q, residual),
    )


def curve(z):
    center = z[:, 1:]
    chord = center[-1] - center[0]
    angle = np.arctan2(chord[1], chord[0])
    aligned = (center - center[0]) @ rotation(-angle).T
    idx = np.argmax(np.abs(aligned[:, 1]))
    return {
        "aligned_center_px": aligned.tolist(),
        "chord_rotation_rad": float(angle),
        "chord_length_px": float(np.linalg.norm(chord)),
        "signed_max_sag_px": float(aligned[idx, 1]),
        "max_sag_frame": int(idx * 5),
        "sag_over_chord": float(aligned[idx, 1] / np.linalg.norm(chord)),
        "end_image_rotation_deg": float(np.rad2deg(z[-1, 0] / ANGLE_SCALE)),
    }
