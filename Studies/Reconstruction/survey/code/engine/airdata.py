"""Subsonic air-data conversions with explicit reference quantities.

CAS is the sea-level standard speed producing the measured pitot impact
pressure. EAS instead preserves incompressible dynamic pressure. Temperature
below is static/ambient temperature, never uncorrected total-air temperature.
Pressure altitude is a standard-atmosphere geopotential coordinate, not a claim
about true geometric height. Winds do not enter air-data conversion.

Physics: https://www.grc.nasa.gov/www/k-12/airplane/isentrop.html
Definitions: Brown, Subsonic Relationships between Pressure Altitude, Calibrated
Airspeed, and Mach Number (2012), NTIS ADA569074. Dry ideal air, gamma=1.4.
"""
import numpy as np

KNOT_MPS=1852/3600
FOOT_M=.3048
GAMMA=1.4
R_AIR=287.05287
P0=101325.
T0=288.15
G0=9.80665
LAPSE=.0065
A0=np.sqrt(GAMMA*R_AIR*T0)
RHO0=P0/(R_AIR*T0)

def _positive(x,name,zero=False):
    x=np.asarray(x,dtype=float)
    if np.any(~np.isfinite(x)) or np.any(x<0 if zero else x<=0):
        raise ValueError(name+' must be finite and '+('nonnegative' if zero else 'positive'))
    return x

def speed_of_sound(static_temperature_K):
    return np.sqrt(GAMMA*R_AIR*_positive(static_temperature_K,'static temperature'))

def pressure_from_pressure_altitude_ft(pressure_altitude_ft):
    h=np.asarray(pressure_altitude_ft,dtype=float)*FOOT_M
    if np.any(~np.isfinite(h)) or np.any((h < -1000)|(h>20000)):
        raise ValueError('pressure altitude supported from -1000 to 20000 geopotential metres')
    t11=T0-LAPSE*11000;p11=P0*(t11/T0)**(G0/(R_AIR*LAPSE))
    return np.where(h<=11000,P0*((T0-LAPSE*np.minimum(h,11000))/T0)**(G0/(R_AIR*LAPSE)),
                    p11*np.exp(-G0*(h-11000)/(R_AIR*t11)))

def pressure_altitude_ft_from_pressure(pressure_pa):
    p=_positive(pressure_pa,'static pressure');t11=T0-LAPSE*11000;p11=P0*(t11/T0)**(G0/(R_AIR*LAPSE))
    h=np.where(p>=p11,T0/LAPSE*(1-(p/P0)**(R_AIR*LAPSE/G0)),11000-R_AIR*t11/G0*np.log(p/p11))
    return h/FOOT_M

def isa_temperature_from_pressure_altitude_ft(pressure_altitude_ft):
    pressure_from_pressure_altitude_ft(pressure_altitude_ft)  # Same supported domain.
    h=np.asarray(pressure_altitude_ft,dtype=float)*FOOT_M
    return T0-LAPSE*np.minimum(h,11000)

def impact_pressure_from_cas_knots(cas_knots):
    cas=_positive(cas_knots,'CAS',zero=True)*KNOT_MPS
    if np.any(cas>=A0):raise ValueError('CAS reference Mach must be subsonic')
    return P0*np.expm1(GAMMA/(GAMMA-1)*np.log1p((GAMMA-1)/2*(cas/A0)**2))

def cas_knots_from_impact_pressure(impact_pressure_pa):
    q=_positive(impact_pressure_pa,'impact pressure',zero=True)
    return A0*np.sqrt(2/(GAMMA-1)*np.expm1((GAMMA-1)/GAMMA*np.log1p(q/P0)))/KNOT_MPS

def mach_from_impact_pressure(impact_pressure_pa,static_pressure_pa):
    q=_positive(impact_pressure_pa,'impact pressure',zero=True);p=_positive(static_pressure_pa,'static pressure')
    m=np.sqrt(2/(GAMMA-1)*np.expm1((GAMMA-1)/GAMMA*np.log1p(q/p)))
    if np.any(m>=1):raise ValueError('subsonic pitot relation used outside M<1')
    return m

def impact_pressure_from_mach(mach,static_pressure_pa):
    m=_positive(mach,'Mach',zero=True);p=_positive(static_pressure_pa,'static pressure')
    if np.any(m>=1):raise ValueError('subsonic pitot relation used outside M<1')
    return p*np.expm1(GAMMA/(GAMMA-1)*np.log1p((GAMMA-1)/2*m*m))

def mach_from_cas_knots(cas_knots,static_pressure_pa):
    return mach_from_impact_pressure(impact_pressure_from_cas_knots(cas_knots),static_pressure_pa)

def cas_knots_from_mach(mach,static_pressure_pa):
    return cas_knots_from_impact_pressure(impact_pressure_from_mach(mach,static_pressure_pa))

def tas_knots_from_mach(mach,static_temperature_K):
    return _positive(mach,'Mach',zero=True)*speed_of_sound(static_temperature_K)/KNOT_MPS

def tas_knots_from_cas(cas_knots,static_pressure_pa,static_temperature_K):
    return tas_knots_from_mach(mach_from_cas_knots(cas_knots,static_pressure_pa),static_temperature_K)

def cas_knots_from_tas(tas_knots,static_pressure_pa,static_temperature_K):
    m=_positive(tas_knots,'TAS',zero=True)*KNOT_MPS/speed_of_sound(static_temperature_K)
    return cas_knots_from_mach(m,static_pressure_pa)

def eas_knots_from_mach(mach,static_pressure_pa):
    m=_positive(mach,'Mach',zero=True);p=_positive(static_pressure_pa,'static pressure')
    return A0*m*np.sqrt(p/P0)/KNOT_MPS

def static_pressure_from_cas_mach(cas_knots,mach):
    m=_positive(mach,'Mach')
    if np.any(m>=1):raise ValueError('subsonic pitot relation used outside M<1')
    denominator=np.expm1(GAMMA/(GAMMA-1)*np.log1p((GAMMA-1)/2*m*m))
    return impact_pressure_from_cas_knots(cas_knots)/denominator

def static_temperature_from_total(total_temperature_K,mach,recovery_factor=1.):
    """Recover ambient SAT from ideal TAT (r=1) or probe recovery temperature."""
    if not 0<=recovery_factor<=1:raise ValueError('recovery factor must be 0–1')
    m=_positive(mach,'Mach',zero=True)
    return _positive(total_temperature_K,'total/recovery temperature')/(1+recovery_factor*(GAMMA-1)/2*m*m)

def wind_from_heading_speed(heading_from_deg,speed_knots,reference_heading_deg=0):
    """Horizontal reference-heading axes, not banked body axes; wind FROM true."""
    speed=_positive(speed_knots,'wind speed',zero=True)*KNOT_MPS
    angle=np.deg2rad(np.asarray(heading_from_deg)+180-reference_heading_deg)
    if np.any(~np.isfinite(angle)):raise ValueError('wind/reference heading must be finite')
    return np.stack([speed*np.sin(angle),speed*np.cos(angle),np.zeros_like(angle+speed)],axis=-1)
