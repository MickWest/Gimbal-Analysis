"""Conditional, interval-valued air-data observations and a smooth CAS profile.

The source glyphs are independent measurements; CAS interpretation, pressure
reference, quantizer, timing and smoothness below are explicit assumptions.
Held intervals contribute neither observations nor smoothing targets.
"""
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import minimize
from airdata import (pressure_from_pressure_altitude_ft, mach_from_cas_knots,
                     cas_knots_from_mach, tas_knots_from_cas,
                     isa_temperature_from_pressure_altitude_ft)
from data_paths import DATA as OUT

SOURCE = OUT/'control_validation/airdata_hud_verified.json'
DEFAULT_PRESSURE_ALTITUDE_FT = 25005.


def readings():
    return json.loads(SOURCE.read_text())


def bins(rows, channel, quantizer='nearest'):
    quantum = {'airspeed': 1., 'mach': .01, 'altitude': 10.}[channel]
    # Current alternatives are adjacent, so their union is one interval.
    candidates = [r[channel]['candidate_values'] for r in rows]
    shift = -.5 if quantizer == 'nearest' else 0.
    if quantizer not in ('nearest', 'truncate'):
        raise ValueError('Unknown quantizer')
    return np.array([[min(v)+shift*quantum, max(v)+(shift+1)*quantum]
                     for v in candidates])


def conditional_cas_bins(rows, pressure_altitude_ft=DEFAULT_PRESSURE_ALTITUDE_FT,
                         cas_quantizer='nearest', mach_quantizer='nearest'):
    """Intersect displayed CAS bins and Mach bins at an assumed static pressure."""
    pressure = pressure_from_pressure_altitude_ft(pressure_altitude_ft)
    cb = bins(rows, 'airspeed', cas_quantizer)
    mb = bins(rows, 'mach', mach_quantizer)
    cm = cas_knots_from_mach(mb, pressure)
    return np.column_stack([np.maximum(cb[:, 0], cm[:, 0]),
                            np.minimum(cb[:, 1], cm[:, 1])])


def profile(excluded_blocks=(), pressure_altitude_ft=DEFAULT_PRESSURE_ALTITUDE_FT,
            latency_frames=0., smoothness=10., source=None):
    """One smooth feasible example, not a uniquely recovered airspeed history.

    Each six-frame HUD update supplies one interval. A bounded quadratic fit
    penalizes acceleration and deviation from interval midpoints.
    Intermediate values are shape-preserving interpolation. A positive latency
    means telemetry describes an earlier physical sample than its display.
    """
    doc = readings() if source is None else source
    rows = doc['rows']; ff = np.arange(len(rows)); fps = doc['fps_presentation']
    updates = np.r_[0, np.arange(4, len(rows), 6)]
    kept = np.ones(len(updates), bool)
    for lo, hi in excluded_blocks:
        kept &= ~((updates >= lo) & (updates <= hi))
    bound = conditional_cas_bins(rows, pressure_altitude_ft)[updates]
    if np.any(bound[kept, 0] > bound[kept, 1]):
        raise ValueError('CAS/Mach intervals conflict under this pressure/quantizer branch')
    # Keep a full knot grid to make withholding remove data, not the model grid.
    t = updates/fps
    n = len(updates); second = np.zeros((n-2, n))
    for k in range(n-2):
        da, db = t[k+1]-t[k], t[k+2]-t[k+1]
        second[k, k:k+3] = np.array([1/da, -1/da-1/db, 1/db])*2/(da+db)
    weight = kept.astype(float)
    center = bound.mean(axis=1)
    # No held-out value is allowed even as an initializer or a soft target.
    center[~kept] = np.interp(t[~kept], t[kept], center[kept])
    allowed = bound.copy(); allowed[~kept] = [200., 280.]
    H = np.diag(weight) + smoothness*(second.T@second)
    rhs = weight*center
    def objective(v):
        d = v-center
        dd = second@v
        return float(np.sum(weight*d*d)+smoothness*np.dot(dd, dd)), 2*(H@v-rhs)
    result = minimize(objective, np.clip(center, allowed[:, 0], allowed[:, 1]),
                      method='L-BFGS-B', jac=True, bounds=allowed,
                      options={'ftol': 1e-13, 'gtol': 1e-7, 'maxiter': 12000,
                               'maxls': 40, 'maxcor': 30})
    if not result.success:
        raise RuntimeError('CAS profile fit failed: '+result.message)
    # Repeated opening images share a pose; use the same timing convention as
    # the rest of the reconstruction without claiming acquisition timestamps.
    sample = np.maximum(updates-2-latency_frames, 0)
    unique, ind = np.unique(sample, return_index=True)
    instantaneous_cas = PchipInterpolator(unique, result.x[ind], extrapolate=False)(
        np.clip(np.maximum(ff-2, 0), unique[0], unique[-1]))
    pressure = float(pressure_from_pressure_altitude_ft(pressure_altitude_ft))
    mach = mach_from_cas_knots(instantaneous_cas, pressure)
    temp = float(isa_temperature_from_pressure_altitude_ft(pressure_altitude_ft))
    tas = tas_knots_from_cas(instantaneous_cas, pressure, temp)
    diagnostic = {
        'source': str(SOURCE.relative_to(OUT)), 'source_rows': len(rows),
        'display_updates': updates.tolist(), 'training_update_mask': kept.tolist(),
        'excluded_frame_blocks': [list(v) for v in excluded_blocks],
        'cas_at_display_sample_knots': result.x.tolist(),
        'cas_sample_bounds_knots': bound.tolist(),
        'pressure_altitude_reference_ft': pressure_altitude_ft,
        'static_pressure_reference_Pa': pressure,
        'ISA_static_temperature_K': temp, 'latency_frames_assumed': latency_frames,
        'smoothness_penalty': smoothness, 'optimizer_success': bool(result.success),
        'source_airspeed_interpretation': 'calibrated airspeed in knots (conditional)',
        'quantizer_assumption': 'round to nearest; candidate glyph bins retained',
        'temperature_status': 'ambient static temperature is not measured in this video',
        'profile_status': 'one smooth curve inside training CAS/Mach bins; not a unique recovery',
        'altitude_status': '25005 ft is a representative pressure reference between displayed 25000 and 25010; not recovered true height or altimeter setting',
        'timing_status': 'six-frame display lattice is measured; absolute/channel latency is assumed',
        'cas_knots_all': instantaneous_cas.tolist(), 'mach_all': mach.tolist(),
        'tas_knots_ISA_all': tas.tolist(),
    }
    return instantaneous_cas, mach, diagnostic
