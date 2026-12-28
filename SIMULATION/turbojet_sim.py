#!/usr/bin/env python3
"""Five-stage variable-vane turbojet station model.

Geometry comes from the written specification. The /workspace CAD paths are not
on this machine, so the STL was not remeasured. Performance is not reported
until the unknown fuel, gas, loss, and angle inputs are supplied. A solved
point is an estimate under those inputs, not a measured engine result.
"""

from __future__ import annotations

import argparse
import json
import math
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# Annular areas below are the values stated in the specification, mm^2.
# They do not subtract blade blockage.
COMP_ROTOR = (
    {"stage": 1, "z_mm": 47.4, "hub_mm": 26.0, "tip_mm": 95.0, "area_mm2": 26229.0, "scale": 0.868},
    {"stage": 2, "z_mm": 105.4, "hub_mm": 30.0, "tip_mm": 92.0, "area_mm2": 23763.0, "scale": 0.7859},
    {"stage": 3, "z_mm": 163.4, "hub_mm": 34.0, "tip_mm": 89.0, "area_mm2": 21253.0, "scale": 0.7038},
    {"stage": 4, "z_mm": 221.4, "hub_mm": 38.0, "tip_mm": 86.0, "area_mm2": 18699.0, "scale": 0.6217},
    {"stage": 5, "z_mm": 279.4, "hub_mm": 42.0, "tip_mm": 83.0, "area_mm2": 16101.0, "scale": 0.5396},
)
COMP_STATOR = (
    {"stage": 1, "z_mm": 61.8, "hub_mm": 43.2, "tip_mm": 94.0, "area_mm2": 21950.0, "scale": 0.5959},
    {"stage": 2, "z_mm": 119.8, "hub_mm": 43.2, "tip_mm": 91.0, "area_mm2": 20206.0, "scale": 0.5607},
    {"stage": 3, "z_mm": 177.8, "hub_mm": 43.2, "tip_mm": 88.0, "area_mm2": 18520.0, "scale": 0.5255},
    {"stage": 4, "z_mm": 235.8, "hub_mm": 43.2, "tip_mm": 85.0, "area_mm2": 16889.0, "scale": 0.4903},
    {"stage": 5, "z_mm": 293.8, "hub_mm": 43.2, "tip_mm": 83.5, "area_mm2": 16095.0, "scale": 0.4727},
)
TURB_ROTOR = (
    {"stage": 1, "z_mm": 398.4, "z_ngv_mm": 382.4, "hub_mm": 42.0, "tip_mm": 83.0, "area_mm2": 16101.0, "pitch_hub": 25.0, "pitch_tip": 55.0},
    {"stage": 2, "z_mm": 430.4, "z_ngv_mm": 414.4, "hub_mm": 38.0, "tip_mm": 86.0, "area_mm2": 18699.0, "pitch_hub": 20.0, "pitch_tip": 48.0},
    {"stage": 3, "z_mm": 462.4, "z_ngv_mm": 446.4, "hub_mm": 34.0, "tip_mm": 89.0, "area_mm2": 21253.0, "pitch_hub": 15.0, "pitch_tip": 41.0},
)
# Inlet annulus from the stated 192 mm inner diameter and 64 mm spinner.
INLET_AREA_MM2 = math.pi * (96.0 ** 2 - 32.0 ** 2)
COMBUSTOR_AREA_MM2 = 11404.0
NOZZLE_AREA_MM2 = 16286.0
NGV_INNER_MM = 66.0

# Chord angle from axial on the unscaled blade. The tip value is the stated
# design stagger. Camber is stated as a fraction of chord, not as metal angles.
CHORD_ANGLE_DEG = ((0.0, 13.0), (30.0, 24.0), (45.0, 37.0), (60.0, 51.0), (75.0, 63.0))

FIELDS = (
    ("ambient_temperature_k", "Ambient temperature", "K"),
    ("ambient_pressure_pa", "Ambient pressure", "Pa"),
    ("flight_speed_m_s", "Flight speed", "m/s"),
    ("fuel_lhv_j_kg", "Fuel lower heating value", "J/kg"),
    ("fuel_flow_idle_kg_s", "Main fuel flow approached just above 0% throttle", "kg/s"),
    ("fuel_flow_full_kg_s", "Main fuel flow at 100% throttle", "kg/s"),
    ("combustor_efficiency", "Combustor efficiency", "0 to 1"),
    ("compressor_stage_efficiency", "Compressor efficiency in the stated pressure relation", "0 to 1"),
    ("turbine_stage_efficiency", "Turbine total-to-total efficiency", "0 to 1"),
    ("mechanical_efficiency", "Shaft mechanical efficiency", "0 to 1"),
    ("inlet_total_pressure_loss", "Inlet total-pressure loss fraction", "0 to 1"),
    ("combustor_total_pressure_loss", "Combustor total-pressure loss fraction", "0 to 1"),
    ("stator_total_pressure_loss", "Each compressor-stator total-pressure loss fraction", "0 to 1"),
    ("ngv_total_pressure_loss", "Each turbine nozzle-guide total-pressure loss fraction", "0 to 1"),
    ("afterburner_total_pressure_loss", "Afterburner total-pressure loss fraction with fuel off", "0 to 1"),
    ("nozzle_discharge_coefficient", "Nozzle discharge coefficient", "0 to 1"),
    ("cp_cold_j_kgk", "Compressor-air specific heat", "J/kg/K"),
    ("gamma_cold", "Compressor-air gamma", "-"),
    ("cp_hot_j_kgk", "Turbine-gas specific heat", "J/kg/K"),
    ("gamma_hot", "Turbine-gas gamma", "-"),
    ("igv_exit_angle_deg", "Fixed inlet-guide exit angle from axial", "deg"),
    ("ngv_exit_angle_deg", "Turbine nozzle-guide gas exit angle from axial", "deg"),
    ("incidence_half_efficiency_deg", "Rotor incidence at which compressor efficiency is halved", "deg"),
    ("accessory_power_w", "Accessory power taken from the shaft", "W"),
    ("positive_delta_swirl", "Sign of +vane angle: +1 adds swirl with rotation, -1 against", "+1 or -1"),
)

# Starting values supplied for the panel. Fuel flow is an estimate from the inlet
# annulus, Denver density, inlet Mach 0.4, and a fuel-air ratio near 0.018.
# The inlet-guide angle is the CAD extrusion. 58 degrees is the nozzle-guide
# trailing-edge angle. The vane-angle sign is a starting choice.
DEFAULTS = {
    "ambient_temperature_k": 277.7,
    "ambient_pressure_pa": 83428.0,
    "flight_speed_m_s": 0.0,
    "fuel_lhv_j_kg": 43000000.0,
    "fuel_flow_idle_kg_s": 0.013,
    "fuel_flow_full_kg_s": 0.065,
    "combustor_efficiency": 0.96,
    "compressor_stage_efficiency": 0.82,
    "turbine_stage_efficiency": 0.85,
    "mechanical_efficiency": 0.98,
    "inlet_total_pressure_loss": 0.02,
    "combustor_total_pressure_loss": 0.05,
    "stator_total_pressure_loss": 0.02,
    "ngv_total_pressure_loss": 0.03,
    "afterburner_total_pressure_loss": 0.03,
    "nozzle_discharge_coefficient": 0.97,
    "cp_cold_j_kgk": 1005.0,
    "gamma_cold": 1.4,
    "cp_hot_j_kgk": 1148.0,
    "gamma_hot": 1.33,
    "igv_exit_angle_deg": 0.0,
    "ngv_exit_angle_deg": 58.0,
    "incidence_half_efficiency_deg": 12.0,
    "accessory_power_w": 0.0,
    "positive_delta_swirl": 1.0,
}
DEFAULTS_NOTE = (
    "The form starts from these defaults. The two fuel-flow numbers are estimates: "
    "inlet annulus, Denver air density, an assumed inlet Mach number of 0.4, about 3.6 kg/s of air, "
    "then a fuel-air ratio of about 0.018 at full throttle and about 20% of that just above idle. "
    "The lower heating value is Jet-A, 43 MJ/kg. "
    "The inlet guide vanes are extruded straight along the engine axis, so 0 degrees is the CAD exit angle. "
    "58 degrees is the trailing-edge angle of the turbine nozzle guide vanes, which have a +6 degree stagger and heavy camber. "
    "Shaft rotation is not recorded, so +1 for the vane-angle sign is only a starting choice. "
    "Optional flags stay blank. This design has no recorded RPM or temperature limits. "
    "Rotor inlet and exit metal angles are not in the CAD. The stated camber, 8.5 percent of chord at the root and 3 percent at the tip, is converted to a turning angle and split equally around the chord. "
    "At the CAD neutral, each compressor stator exit is axial, and a dial angle is added to that exit. "
    "A solved point remains an estimate."
)

LIMITS = (
    ("limit_max_rpm", "Maximum shaft speed, if you want an overspeed flag", "rpm"),
    ("limit_max_turbine_inlet_k", "Maximum turbine inlet temperature, if you want an overtemperature flag", "K"),
    ("limit_max_compressor_exit_k", "Maximum compressor exit temperature, if you want an overtemperature flag", "K"),
    ("limit_stall_incidence_deg", "Incidence magnitude that counts as stall", "deg"),
    ("limit_min_fuel_air", "Fuel-air ratio below which to flag flameout", "-"),
)

NOZZLE_NOTE = (
    "Nozzle held at the open position in the final assembly: petal inner radius 72 mm, "
    "144 mm exit diameter, geometric area 16286 mm^2. Afterburner fuel is off."
)
INTERPRETATION = (
    "The compressor chord angle at the area-mean radius is the stagger of the chord line, not a measured metal angle. "
    "The stated camber, 8.5 percent of chord at the root region and 3 percent at the tip, is turned into a circular-arc deflection and split equally around that chord. "
    "Incidence is the inlet relative angle minus the inlet metal angle. "
    "A compressor stator at the CAD neutral removes swirl, so its gas exit is axial. "
    "Each dial adds its angle to that exit. The stator chord angle is not used as the gas angle. "
    "Turbine rotor pitch is interpolated from the stated hub and tip values and used as the relative exit angle. "
    "Turbine nozzle-guide swirl uses the exit angle you enter; the stated +6 degree stagger is not used as that angle. "
    "Those guides run from radius 66 mm to the casing. The inner annulus, from the rotor hub to 66 mm, has no guide wall, so that stream keeps its incoming swirl. "
    "The nozzle-guide loss applies to the guided stream. The two streams mix before the rotor. "
    "Nozzle-guide swirl is taken in the direction of shaft rotation. Bleed and turbine cooling "
    "are unknown and are taken as zero. Blade blockage is not subtracted."
)


def clamp(value: float, low: float, high: float) -> float:
    return low if value < low else high if value > high else value


def mm2_to_m2(area_mm2: float) -> float:
    return area_mm2 * 1.0e-6


def chord_angle_deg(unscaled_span_mm: float, unscaled_length_mm: float) -> float:
    tip = max(unscaled_length_mm, 75.0)
    samples = list(CHORD_ANGLE_DEG) + [(tip, 70.0)]
    position = clamp(unscaled_span_mm, 0.0, tip)
    for (left, left_angle), (right, right_angle) in zip(samples, samples[1:]):
        if position <= right:
            if right == left:
                return left_angle
            fraction = (position - left) / (right - left)
            return left_angle + fraction * (right_angle - left_angle)
    return 70.0


def camber_deflection_deg(span_fraction: float) -> float:
    """Turning angle from the stated camber, as a circular arc.

    Camber is 8.5 percent of chord at the root region and 3 percent at the tip.
    For a circular arc, camber height over chord is 0.5 * tan(angle / 4).
    """
    fraction = clamp(span_fraction, 0.0, 1.0)
    camber_ratio = 0.085 + fraction * (0.03 - 0.085)
    return math.degrees(4.0 * math.atan(2.0 * camber_ratio))


def row_metal(hub_mm: float, tip_mm: float, scale: float) -> tuple[float, float, float]:
    """Chord angle, area-mean radius in meters, and camber deflection in degrees."""
    span_mm = tip_mm - hub_mm
    unscaled_mm = span_mm / scale
    mean_mm = math.sqrt((hub_mm ** 2 + tip_mm ** 2) / 2.0)
    fraction = (mean_mm - hub_mm) / span_mm
    angle = chord_angle_deg(fraction * unscaled_mm, unscaled_mm)
    return angle, mean_mm / 1000.0, camber_deflection_deg(fraction)


def turbine_pitch(row: dict) -> tuple[float, float]:
    mean_mm = math.sqrt((row["hub_mm"] ** 2 + row["tip_mm"] ** 2) / 2.0)
    fraction = (mean_mm - row["hub_mm"]) / (row["tip_mm"] - row["hub_mm"])
    angle = row["pitch_hub"] + fraction * (row["pitch_tip"] - row["pitch_hub"])
    return angle, mean_mm / 1000.0


def casing_inner_mm(z_mm: float) -> float:
    """Casing inner radius grows from 84 mm at Z = 365.4 mm to 90 mm at Z = 470.4 mm."""
    if z_mm <= 365.4:
        return 84.0
    if z_mm >= 470.4:
        return 90.0
    return 84.0 + 6.0 * (z_mm - 365.4) / (470.4 - 365.4)


def ngv_area_mm2(z_mm: float) -> float:
    """Vane annulus from the stated 66 mm root to the casing.

    This is the metal span of the nozzle guides, not the whole turbine duct.
    The area is calculated; it is not in the supplied area table.
    """
    outer = casing_inner_mm(z_mm)
    return math.pi * (outer ** 2 - NGV_INNER_MM ** 2)


def ngv_open_area_mm2(hub_mm: float) -> float:
    """Duct inside the nozzle-guide root.

    The guides end at 66 mm. The turbine mesh has no wall from the rotor hub
    up to that root, so this inner annulus is open.
    """
    inner = min(hub_mm, NGV_INNER_MM)
    return math.pi * (NGV_INNER_MM ** 2 - inner ** 2)


def missing_fields(assumptions: dict) -> list[dict]:
    missing = []
    for key, label, unit in FIELDS:
        value = assumptions.get(key, None)
        if value is None or value == "":
            missing.append({"key": key, "label": label, "unit": unit})
            continue
        if key == "positive_delta_swirl" and abs(abs(float(value)) - 1.0) > 1.0e-6:
            missing.append({"key": key, "label": label, "unit": unit})
    return missing


def _num(assumptions: dict, key: str) -> float:
    return float(assumptions[key])


def input_problems(assumptions: dict) -> list[str]:
    problems = []
    ranges = {
        "combustor_efficiency": (0.05, 1.0),
        "compressor_stage_efficiency": (0.05, 1.0),
        "turbine_stage_efficiency": (0.05, 1.0),
        "mechanical_efficiency": (0.05, 1.0),
        "inlet_total_pressure_loss": (0.0, 0.5),
        "combustor_total_pressure_loss": (0.0, 0.5),
        "stator_total_pressure_loss": (0.0, 0.5),
        "ngv_total_pressure_loss": (0.0, 0.5),
        "afterburner_total_pressure_loss": (0.0, 0.5),
        "nozzle_discharge_coefficient": (0.2, 1.0),
        "gamma_cold": (1.05, 1.67),
        "gamma_hot": (1.05, 1.67),
        "cp_cold_j_kgk": (400.0, 2500.0),
        "cp_hot_j_kgk": (400.0, 2500.0),
        "ambient_temperature_k": (150.0, 400.0),
        "ambient_pressure_pa": (1000.0, 200000.0),
        "fuel_lhv_j_kg": (1.0e6, 2.0e8),
        "incidence_half_efficiency_deg": (1.0, 80.0),
        "igv_exit_angle_deg": (-85.0, 85.0),
        "ngv_exit_angle_deg": (1.0, 85.0),
    }
    for key, (low, high) in ranges.items():
        value = _num(assumptions, key)
        if not (low <= value <= high):
            problems.append(f"{key} must be between {low} and {high}")
    if _num(assumptions, "fuel_flow_idle_kg_s") < 0.0 or _num(assumptions, "fuel_flow_full_kg_s") < 0.0:
        problems.append("fuel flow must be zero or positive")
    if _num(assumptions, "accessory_power_w") < 0.0:
        problems.append("accessory power must be zero or positive")
    if _num(assumptions, "flight_speed_m_s") < 0.0:
        problems.append("flight speed must be zero or positive")
    return problems


class Gas:
    def __init__(self, cp: float, gamma: float) -> None:
        self.cp = cp
        self.gamma = gamma
        self.r = cp * (gamma - 1.0) / gamma
        self.exponent = gamma / (gamma - 1.0)


def _passage(tt: float, pt: float, mass_flow: float, area: float, gas: Gas, tangential):
    """Subsonic annulus state.

    tangential(axial) returns the absolute tangential speed. The axial speed is
    the subsonic root of mass continuity. Returns None when that root is above
    Mach 0.98 or does not exist.
    """
    if tt < 80.0 or pt < 200.0 or area <= 0.0 or mass_flow <= 0.0:
        return None

    def state_at(axial: float):
        if axial <= 0.0 or not math.isfinite(axial):
            return None
        ctheta = tangential(axial)
        speed2 = axial * axial + ctheta * ctheta
        static_t = tt - speed2 / (2.0 * gas.cp)
        if static_t <= 50.0:
            return None
        static_p = pt * (static_t / tt) ** gas.exponent
        if static_p <= 0.0 or not math.isfinite(static_p):
            return None
        speed = math.sqrt(speed2)
        sound = math.sqrt(gas.gamma * gas.r * static_t)
        mach = speed / sound
        flux = static_p / (gas.r * static_t) * axial * area
        return ctheta, speed, static_t, static_p, mach, flux

    rho_total = pt / (gas.r * tt)
    guess = mass_flow / (rho_total * area)
    high = max(5.0, guess)
    high_state = None
    for _ in range(16):
        state = state_at(high)
        if state is None or state[4] >= 0.98:
            break
        high_state = state
        if state[5] >= mass_flow:
            break
        high *= 1.35
    if high_state is None or high_state[5] < mass_flow * 0.998:
        return None
    low = max(0.2, guess * 0.05)
    solved = None
    for _ in range(24):
        mid = 0.5 * (low + high)
        state = state_at(mid)
        if state is None or state[4] >= 0.98 or state[5] < mass_flow:
            low = mid
        else:
            high = mid
            solved = (mid, state)
    if solved is None:
        return None
    axial, state = solved
    _ctheta, _speed, _static_t, _static_p, mach, flux = state
    if mach >= 0.98 or abs(flux - mass_flow) / mass_flow > 0.01:
        return None
    return axial, state


def flow_state(tt: float, pt: float, mass_flow: float, area: float, ctheta: float, gas: Gas):
    """Static state for a known absolute tangential velocity.

    Returns None when the mass flow cannot pass this annulus subsonically.
    """
    solved = _passage(tt, pt, mass_flow, area, gas, lambda _axial: ctheta)
    if solved is None:
        return None
    axial, ( _ctheta, speed, static_t, static_p, mach, _flux) = solved
    return axial, speed, static_t, static_p, mach


def flow_at_angle(tt: float, pt: float, mass_flow: float, area: float, angle_deg: float, gas: Gas):
    """Static state when the exit flow follows a metal angle from axial."""
    tangent = math.tan(math.radians(clamp(angle_deg, -85.0, 85.0)))
    solved = _passage(tt, pt, mass_flow, area, gas, lambda axial: axial * tangent)
    if solved is None:
        return None
    axial, (ctheta, speed, static_t, static_p, mach, _flux) = solved
    return axial, ctheta, speed, static_t, static_p, mach


def station(name, rotating, rpm, tt, ts, pt, ps, mass_flow, velocity, z_mm, incidence, mach) -> dict:
    return {
        "name": name,
        "z_mm": z_mm,
        "rotating": rotating,
        "rpm": rpm if rotating else None,
        "shaft_rpm": rpm,
        "tt_k": tt,
        "tt_c": tt - 273.15,
        "ts_k": ts,
        "ts_c": ts - 273.15,
        "pt_kpa": pt / 1000.0,
        "ps_kpa": ps / 1000.0,
        "mass_flow_kg_s": mass_flow,
        "velocity_m_s": velocity,
        "incidence_deg": incidence,
        "mach": mach,
    }


def compressor_pressure(pt: float, tt: float, tt_out: float, eta: float, gas: Gas):
    if tt_out < tt:
        drop = tt - tt_out
        tt_is = tt - drop / max(eta, 0.05)
        if tt_is <= 40.0:
            return None
        return pt * (tt_is / tt) ** gas.exponent
    inside = 1.0 + eta * (tt_out / tt - 1.0)
    if inside <= 0.05:
        return None
    updated = pt * inside ** gas.exponent
    if not math.isfinite(updated) or updated <= 0.0:
        return None
    return updated


def turbine_pressure(pt: float, tt: float, tt_out: float, eta: float, gas: Gas):
    if tt_out >= tt:
        return compressor_pressure(pt, tt, tt_out, eta, gas)
    drop = tt - tt_out
    tt_is = tt - drop / max(eta, 0.05)
    if tt_is <= 40.0 or tt_is >= tt:
        return None
    updated = pt * (tt_is / tt) ** gas.exponent
    if not math.isfinite(updated) or updated <= 0.0:
        return None
    return updated


def failed_march(reason: str) -> dict:
    return {"flow_ok": False, "reason": reason}


def guide_row(tt: float, pt: float, mass: float, hub_mm: float, z_mm: float, angle_deg: float, inlet_ctheta: float, loss: float, gas: Gas):
    """Partial-span nozzle guide.

    The vanes set the exit angle only on the annulus from 66 mm to the casing.
    The open inner annulus carries the incoming swirl. Mass splits so the two
    exit static pressures match. Returns the mixed state, or None if the sum
    of the two passages cannot carry this mass.
    """
    guided_area = mm2_to_m2(ngv_area_mm2(z_mm))
    open_area = mm2_to_m2(ngv_open_area_mm2(hub_mm))
    pt_guided = pt * (1.0 - loss)
    pt_open = pt

    def streams(fraction: float):
        guided_mass = fraction * mass
        open_mass = mass - guided_mass
        guided = None
        opened = None
        if guided_mass > mass * 1.0e-4:
            guided = flow_at_angle(tt, pt_guided, guided_mass, guided_area, angle_deg, gas)
            if guided is None:
                return None
        if open_mass > mass * 1.0e-4:
            opened = flow_state(tt, pt_open, open_mass, open_area, inlet_ctheta, gas)
            if opened is None:
                return None
        return opened, guided

    both = None
    only = None
    for step in range(21):
        fraction = step / 20.0
        pair = streams(fraction)
        if pair is None:
            continue
        opened, guided = pair
        if opened is None or guided is None:
            if only is None:
                only = (fraction, pair)
            continue
        gap = abs(guided[4] - opened[3])
        if both is None or gap < both[0]:
            both = (gap, fraction, pair)
    if both is not None:
        _gap, fraction, pair = both
    elif only is not None:
        fraction, pair = only
    else:
        return None
    if pair is None:
        return None
    opened, guided = pair
    guided_mass = fraction * mass
    open_mass = mass - guided_mass
    ctheta = 0.0
    pt_mix = 0.0
    speed = 0.0
    mach = 0.0
    static_t = 0.0
    static_p = 0.0
    if opened is not None and open_mass > 0.0:
        _axial, open_speed, open_ts, open_ps, open_mach = opened
        ctheta += open_mass * inlet_ctheta
        pt_mix += open_mass * pt_open
        speed += open_mass * open_speed
        static_t += open_mass * open_ts
        static_p += open_mass * open_ps
        mach = max(mach, open_mach)
    if guided is not None and guided_mass > 0.0:
        _g_axial, g_ctheta, g_speed, g_ts, g_ps, g_mach = guided
        ctheta += guided_mass * g_ctheta
        pt_mix += guided_mass * pt_guided
        speed += guided_mass * g_speed
        static_t += guided_mass * g_ts
        static_p += guided_mass * g_ps
        mach = max(mach, g_mach)
    ctheta /= mass
    pt_mix /= mass
    speed /= mass
    static_t /= mass
    static_p /= mass
    return {
        "pt": pt_mix,
        "ctheta": ctheta,
        "speed": speed,
        "static_t": static_t,
        "static_p": static_p,
        "mach": mach,
        "guided_fraction": fraction,
    }


def march(mass_flow: float, rpm: float, vanes: list[float], fuel_flow: float, assumptions: dict) -> dict:
    cold = Gas(_num(assumptions, "cp_cold_j_kgk"), _num(assumptions, "gamma_cold"))
    hot = Gas(_num(assumptions, "cp_hot_j_kgk"), _num(assumptions, "gamma_hot"))
    swirl_sign = 1.0 if _num(assumptions, "positive_delta_swirl") >= 0.0 else -1.0
    tamb = _num(assumptions, "ambient_temperature_k")
    pamb = _num(assumptions, "ambient_pressure_pa")
    flight = _num(assumptions, "flight_speed_m_s")
    eta_c = _num(assumptions, "compressor_stage_efficiency")
    eta_t = _num(assumptions, "turbine_stage_efficiency")
    half_incidence = _num(assumptions, "incidence_half_efficiency_deg")
    tt = tamb + flight * flight / (2.0 * cold.cp)
    pt = pamb * (tt / tamb) ** cold.exponent
    tt0 = tt
    rows = []
    flags = []

    igv_angle = clamp(_num(assumptions, "igv_exit_angle_deg"), -85.0, 85.0)
    turned = flow_at_angle(tt, pt, mass_flow, mm2_to_m2(INLET_AREA_MM2), igv_angle * swirl_sign, cold)
    if turned is None:
        return failed_march("inlet guide vane cannot pass this mass flow")
    _axial, ctheta, velocity, ts, ps, mach = turned
    rows.append(station("IGV", False, rpm, tt, ts, pt, ps, mass_flow, velocity, -10.2, None, mach))

    pt *= 1.0 - _num(assumptions, "inlet_total_pressure_loss")
    carried = flow_state(tt, pt, mass_flow, mm2_to_m2(INLET_AREA_MM2), ctheta, cold)
    if carried is None:
        return failed_march("inlet cannot pass this mass flow")
    axial, velocity, ts, ps, mach = carried
    rows.append(station("Inlet", False, rpm, tt, ts, pt, ps, mass_flow, velocity, 18.0, None, mach))
    pt_compressor_in = pt

    compressor_power = 0.0
    incidences = []
    max_rotor_mach = 0.0
    for rotor, stator, delta in zip(COMP_ROTOR, COMP_STATOR, vanes):
        chord, radius, deflection = row_metal(rotor["hub_mm"], rotor["tip_mm"], rotor["scale"])
        beta_in = chord + 0.5 * deflection
        beta_out = chord - 0.5 * deflection
        area = mm2_to_m2(rotor["area_mm2"])
        blade_speed = 2.0 * math.pi * rpm * radius / 60.0
        inlet = flow_state(tt, pt, mass_flow, area, ctheta, cold)
        if inlet is None:
            return failed_march(f"compressor {rotor['stage']} inlet cannot pass this mass flow")
        inlet_axial = inlet[0]
        relative = math.atan2(blade_speed - ctheta, max(inlet_axial, 1.0e-6))
        incidence = math.degrees(relative) - beta_in
        incidences.append(incidence)
        eta = eta_c / (1.0 + (incidence / half_incidence) ** 2)
        axial = inlet_axial
        ctheta_out = ctheta
        tt_out = tt
        pt_out = pt
        settled = False
        for _ in range(12):
            ctheta_out = blade_speed - axial * math.tan(math.radians(beta_out))
            specific_work = blade_speed * (ctheta_out - ctheta)
            tt_out = tt + specific_work / cold.cp
            if tt_out < 80.0:
                return failed_march(f"compressor {rotor['stage']} temperature collapsed")
            pt_try = compressor_pressure(pt, tt, tt_out, eta, cold)
            if pt_try is None:
                return failed_march(f"compressor {rotor['stage']} pressure relation failed")
            exit_state = flow_state(tt_out, pt_try, mass_flow, area, ctheta_out, cold)
            if exit_state is None:
                return failed_march(f"compressor {rotor['stage']} exit cannot pass this mass flow")
            updated_axial = exit_state[0]
            if abs(updated_axial - axial) < 0.004 * max(axial, 1.0):
                axial = updated_axial
                pt_out = pt_try
                settled = True
                break
            axial = 0.5 * axial + 0.5 * updated_axial
            pt_out = pt_try
        if not settled:
            return failed_march(f"compressor {rotor['stage']} velocity triangle did not settle")
        specific_work = blade_speed * (ctheta_out - ctheta)
        tt, pt, ctheta = tt_out, pt_out, ctheta_out
        compressor_power += mass_flow * specific_work
        exit_state = flow_state(tt, pt, mass_flow, area, ctheta, cold)
        if exit_state is None:
            return failed_march(f"compressor {rotor['stage']} exit state failed")
        axial, velocity, ts, ps, mach = exit_state
        max_rotor_mach = max(max_rotor_mach, mach)
        rows.append(station(f"Compressor {rotor['stage']}", True, rpm, tt, ts, pt, ps, mass_flow, velocity, rotor["z_mm"], incidence, mach))

        alpha = clamp(delta, -85.0, 85.0)
        pt *= 1.0 - _num(assumptions, "stator_total_pressure_loss")
        stator_state = flow_at_angle(tt, pt, mass_flow, mm2_to_m2(stator["area_mm2"]), alpha * swirl_sign, cold)
        if stator_state is None:
            return failed_march(f"stator {stator['stage']} cannot pass this mass flow at {alpha:.1f} deg")
        axial, ctheta, velocity, ts, ps, mach = stator_state
        max_rotor_mach = max(max_rotor_mach, mach)
        rows.append(station(f"Stator {stator['stage']}", False, rpm, tt, ts, pt, ps, mass_flow, velocity, stator["z_mm"], None, mach))

    if compressor_power <= 0.0:
        return failed_march("compressor work is not positive at this speed and flow")
    compressor_exit_tt = tt
    compressor_exit_pt = pt
    opr = compressor_exit_pt / pt_compressor_in

    fuel_flow = max(0.0, fuel_flow)
    hot_mass = mass_flow + fuel_flow
    if fuel_flow <= 0.0:
        tt4 = tt
    else:
        tt4 = (
            mass_flow * cold.cp * tt
            + fuel_flow * _num(assumptions, "combustor_efficiency") * _num(assumptions, "fuel_lhv_j_kg")
        ) / (hot_mass * hot.cp)
    pt4 = pt * (1.0 - _num(assumptions, "combustor_total_pressure_loss"))
    tt, pt = tt4, pt4
    burner = flow_state(tt, pt, hot_mass, mm2_to_m2(COMBUSTOR_AREA_MM2), ctheta, hot)
    if burner is None:
        return failed_march("combustor annulus cannot pass this mass flow")
    axial, velocity, ts, ps, mach = burner
    rows.append(station("Combustor", False, rpm, tt, ts, pt, ps, hot_mass, velocity, 337.4, None, mach))

    ngv_angle = clamp(_num(assumptions, "ngv_exit_angle_deg"), 1.0, 85.0)
    ngv_loss = _num(assumptions, "ngv_total_pressure_loss")
    turbine_power = 0.0
    for rotor in TURB_ROTOR:
        beta, radius = turbine_pitch(rotor)
        guide = guide_row(
            tt, pt, hot_mass, rotor["hub_mm"], rotor["z_ngv_mm"], ngv_angle, ctheta, ngv_loss, hot
        )
        if guide is None:
            return failed_march(f"turbine nozzle guide {rotor['stage']} cannot pass this mass flow")
        pt = guide["pt"]
        ctheta = guide["ctheta"]
        velocity = guide["speed"]
        ts = guide["static_t"]
        ps = guide["static_p"]
        mach = guide["mach"]
        rows.append(station(f"Nozzle guide {rotor['stage']}", False, rpm, tt, ts, pt, ps, hot_mass, velocity, rotor["z_ngv_mm"], None, mach))
        carried = flow_state(tt, pt, hot_mass, mm2_to_m2(rotor["area_mm2"]), ctheta, hot)
        if carried is None:
            return failed_march(f"turbine {rotor['stage']} inlet cannot pass this mass flow")
        ctheta_in = ctheta
        blade_speed = 2.0 * math.pi * rpm * radius / 60.0
        axial = carried[0]
        tt_in, pt_in = tt, pt
        settled = False
        tt_out, pt_out, ctheta_out = tt, pt, ctheta_in
        for _ in range(12):
            ctheta_out = blade_speed - axial * math.tan(math.radians(beta))
            specific_work = blade_speed * (ctheta_in - ctheta_out)
            tt_out = tt_in - specific_work / hot.cp
            if tt_out < 80.0:
                return failed_march(f"turbine {rotor['stage']} temperature collapsed")
            pt_try = turbine_pressure(pt_in, tt_in, tt_out, eta_t, hot)
            if pt_try is None:
                return failed_march(f"turbine {rotor['stage']} pressure relation failed")
            exit_state = flow_state(tt_out, pt_try, hot_mass, mm2_to_m2(rotor["area_mm2"]), ctheta_out, hot)
            if exit_state is None:
                return failed_march(f"turbine {rotor['stage']} exit cannot pass this mass flow")
            updated_axial = exit_state[0]
            if abs(updated_axial - axial) < 0.004 * max(axial, 1.0):
                axial = updated_axial
                pt_out = pt_try
                settled = True
                break
            axial = 0.5 * axial + 0.5 * updated_axial
            pt_out = pt_try
        if not settled:
            return failed_march(f"turbine {rotor['stage']} velocity triangle did not settle")
        specific_work = blade_speed * (ctheta_in - ctheta_out)
        turbine_power += hot_mass * specific_work
        tt, pt = tt_out, pt_out
        exit_state = flow_state(tt, pt, hot_mass, mm2_to_m2(rotor["area_mm2"]), ctheta_out, hot)
        if exit_state is None:
            return failed_march(f"turbine {rotor['stage']} exit state failed")
        axial, velocity, ts, ps, mach = exit_state
        rows.append(station(f"Turbine {rotor['stage']}", True, rpm, tt, ts, pt, ps, hot_mass, velocity, rotor["z_mm"], None, mach))

    tt5 = tt
    pt *= 1.0 - _num(assumptions, "afterburner_total_pressure_loss")
    after = flow_state(tt, pt, hot_mass, mm2_to_m2(NOZZLE_AREA_MM2), 0.0, hot)
    if after is None:
        return failed_march("afterburner cannot pass this mass flow")
    axial, velocity, ts, ps, mach = after
    rows.append(station("Afterburner", False, rpm, tt, ts, pt, ps, hot_mass, velocity, 521.6, None, mach))

    area_geo = mm2_to_m2(NOZZLE_AREA_MM2)
    area_eff = area_geo * _num(assumptions, "nozzle_discharge_coefficient")
    critical = ((hot.gamma + 1.0) / 2.0) ** hot.exponent
    nozzle_choked = pt / pamb >= critical
    if nozzle_choked:
        ts_exit = tt * 2.0 / (hot.gamma + 1.0)
        ps_exit = pt / critical
        velocity = math.sqrt(hot.gamma * hot.r * ts_exit)
        nozzle_mass = ps_exit * velocity * area_eff / (hot.r * ts_exit)
        exit_pressure = ps_exit
        flags.append("nozzle choked")
    else:
        ts_exit = tt / (pt / pamb) ** ((hot.gamma - 1.0) / hot.gamma)
        if ts_exit >= tt:
            return failed_march("nozzle expansion failed")
        velocity = math.sqrt(max(0.0, 2.0 * hot.cp * (tt - ts_exit)))
        ps_exit = pamb
        nozzle_mass = ps_exit * velocity * area_eff / (hot.r * ts_exit)
        exit_pressure = pamb
    thrust = hot_mass * velocity - mass_flow * flight + (exit_pressure - pamb) * area_geo
    rows.append(station("Nozzle", False, rpm, tt, ts_exit, pt, exit_pressure, hot_mass, velocity, 605.8, None, velocity / math.sqrt(hot.gamma * hot.r * ts_exit)))

    energy_rhs = mass_flow * cold.cp * tt0 + compressor_power + fuel_flow * _num(assumptions, "combustor_efficiency") * _num(assumptions, "fuel_lhv_j_kg") - turbine_power
    energy_lhs = hot_mass * hot.cp * tt5
    energy_relative = (energy_lhs - energy_rhs) / max(abs(energy_rhs), 1.0)
    shaft_supplied = turbine_power * _num(assumptions, "mechanical_efficiency")
    shaft_demand = compressor_power + _num(assumptions, "accessory_power_w")
    shaft_relative = (shaft_supplied - shaft_demand) / max(abs(shaft_demand), 1.0)
    mass_relative = (nozzle_mass - hot_mass) / max(hot_mass, 1.0e-9)

    limit_flags = []
    if "limit_max_rpm" in assumptions and rpm > float(assumptions["limit_max_rpm"]):
        limit_flags.append("overspeed")
    if "limit_max_turbine_inlet_k" in assumptions and tt4 > float(assumptions["limit_max_turbine_inlet_k"]):
        limit_flags.append("turbine overtemperature")
    if "limit_max_compressor_exit_k" in assumptions and compressor_exit_tt > float(assumptions["limit_max_compressor_exit_k"]):
        limit_flags.append("compressor overtemperature")
    if "limit_stall_incidence_deg" in assumptions:
        limit = float(assumptions["limit_stall_incidence_deg"])
        if any(abs(value) > limit for value in incidences):
            limit_flags.append("stall")
    fuel_air = fuel_flow / mass_flow
    if "limit_min_fuel_air" in assumptions and fuel_air < float(assumptions["limit_min_fuel_air"]):
        limit_flags.append("flameout")
    if max_rotor_mach >= 0.98:
        limit_flags.append("blade-row choking")

    return {
        "flow_ok": True,
        "reason": "",
        "stations": rows,
        "mass_flow": mass_flow,
        "hot_mass": hot_mass,
        "nozzle_mass_flow": nozzle_mass,
        "compressor_power_w": compressor_power,
        "turbine_power_w": turbine_power,
        "shaft_supplied_w": shaft_supplied,
        "shaft_demand_w": shaft_demand,
        "opr": opr,
        "fuel_air": fuel_air,
        "exit_velocity_m_s": velocity,
        "thrust_n": thrust,
        "compressor_exit_tt": compressor_exit_tt,
        "compressor_exit_pt": compressor_exit_pt,
        "turbine_inlet_tt": tt4,
        "incidences_deg": incidences,
        "flags": flags + limit_flags,
        "nozzle_choked": nozzle_choked,
        "residuals": {
            "mass_flow_relative": mass_relative,
            "shaft_power_relative": shaft_relative,
            "energy_relative": energy_relative,
        },
    }


def fuel_flow_for(throttle: float, assumptions: dict) -> float:
    """Map throttle to fuel flow.

    0% is fuel off. Above 0%, flow = idle + throttle * (full - idle), so 100%
    is the full-throttle flow. This mapping is a definition, not a measured pump curve.
    """
    if throttle <= 0.0:
        return 0.0
    idle = _num(assumptions, "fuel_flow_idle_kg_s")
    full = _num(assumptions, "fuel_flow_full_kg_s")
    return idle + throttle * (full - idle)


def match_mass(rpm: float, vanes: list[float], fuel_flow: float, assumptions: dict):
    """Mass flow that makes the nozzle pass the same flow the engine carried.

    A failed march is not a mass residual. Only a sign change between two
    successful neighbors is a bracket. A failure between them means that side
    cannot pass, so the search moves off the failure.
    """
    probes = (0.2, 0.35, 0.5, 0.7, 1.0, 1.4, 1.9, 2.5, 3.2, 4.0, 5.0)
    samples = [march(mass_flow, rpm, vanes, fuel_flow, assumptions) for mass_flow in probes]
    bracket = None
    for left, right in zip(samples, samples[1:]):
        if not left["flow_ok"] or not right["flow_ok"]:
            continue
        left_err = left["residuals"]["mass_flow_relative"]
        right_err = right["residuals"]["mass_flow_relative"]
        if left_err == 0.0 or left_err * right_err < 0.0:
            bracket = (left, right, left_err)
            break
    usable = [item for item in samples if item["flow_ok"]]
    if bracket is None:
        if not usable:
            return samples[len(samples) // 2]
        return min(usable, key=lambda item: abs(item["residuals"]["mass_flow_relative"]))
    low = bracket[0]["mass_flow"]
    high = bracket[1]["mass_flow"]
    low_err = bracket[2]
    best = bracket[0] if abs(bracket[0]["residuals"]["mass_flow_relative"]) <= abs(bracket[1]["residuals"]["mass_flow_relative"]) else bracket[1]
    for _ in range(18):
        mid = 0.5 * (low + high)
        outcome = march(mid, rpm, vanes, fuel_flow, assumptions)
        if not outcome["flow_ok"]:
            reason = outcome["reason"]
            if "nozzle expansion" in reason or "work is not positive" in reason:
                low = mid
            else:
                high = mid
            continue
        error = outcome["residuals"]["mass_flow_relative"]
        best = outcome
        if abs(error) < 0.002:
            return outcome
        if low_err * error <= 0.0:
            high = mid
        else:
            low = mid
            low_err = error
    return best


def solve(vanes: list[float], throttle: float, assumptions: dict) -> dict:
    missing = missing_fields(assumptions)
    base = {
        "nozzle": NOZZLE_NOTE,
        "interpretation": INTERPRETATION,
        "afterburner": "off",
        "bleed": "Cooling and bleed are unknown and are taken as zero in any estimate.",
        "fuel_map": "Above 0% throttle, fuel flow = idle + throttle × (full − idle). At 0%, fuel is off.",
        "defaults_note": DEFAULTS_NOTE,
    }
    if missing:
        return {
            **base,
            "ok": False,
            "estimate": False,
            "running": False,
            "missing": missing,
            "message": "Performance is not calculated. Required inputs are still unknown.",
        }
    problems = input_problems(assumptions)
    if problems:
        return {
            **base,
            "ok": False,
            "estimate": False,
            "running": False,
            "missing": [],
            "message": "Some inputs are outside the range this mean-line model can use. " + "; ".join(problems),
        }
    if throttle <= 0.0:
        return {
            **base,
            "ok": True,
            "estimate": False,
            "running": False,
            "missing": [],
            "message": "Throttle is zero, so fuel is off. This is not a self-sustaining running state.",
        }
    angles = [clamp(float(value), -20.0, 20.0) for value in vanes]
    fuel = fuel_flow_for(clamp(throttle, 0.0, 1.0), assumptions)
    if fuel <= 0.0:
        return {
            **base,
            "ok": True,
            "estimate": False,
            "running": False,
            "missing": [],
            "message": "The fuel mapping gives no fuel at this throttle. This is not a self-sustaining running state.",
        }

    samples = []
    for index in range(18):
        rpm = 5000.0 * (90000.0 / 5000.0) ** (index / 17.0)
        outcome = match_mass(rpm, angles, fuel, assumptions)
        if outcome["flow_ok"] and outcome["compressor_power_w"] > 0.0:
            samples.append(outcome)
    usable = [item for item in samples if abs(item["residuals"]["mass_flow_relative"]) < 0.08]
    pool = usable or samples
    if not pool:
        return {
            **base,
            "ok": False,
            "estimate": False,
            "running": False,
            "missing": [],
            "message": (
            "No steady point was found. The nozzle guides end at 66 mm and the hub inside that radius is open, "
            "so gas can pass, but most of it misses the vanes. The turbine does not drive the compressor, and thrust is not reported."
        ),
        }

    def power_error(item: dict) -> float:
        return item["residuals"]["shaft_power_relative"]

    pool.sort(key=lambda item: item["stations"][0]["shaft_rpm"])
    bracket = None
    for left, right in zip(pool, pool[1:]):
        if power_error(left) == 0.0 or power_error(left) * power_error(right) < 0.0:
            bracket = (left, right)
            break
    best = min(pool, key=lambda item: abs(power_error(item)))
    if bracket is not None:
        low_rpm = bracket[0]["stations"][0]["shaft_rpm"]
        high_rpm = bracket[1]["stations"][0]["shaft_rpm"]
        low_sign = power_error(bracket[0])
        for _ in range(10):
            mid_rpm = 0.5 * (low_rpm + high_rpm)
            outcome = match_mass(mid_rpm, angles, fuel, assumptions)
            if not outcome["flow_ok"]:
                high_rpm = mid_rpm
                continue
            best = outcome
            if low_sign * power_error(outcome) <= 0.0:
                high_rpm = mid_rpm
            else:
                low_rpm = mid_rpm
                low_sign = power_error(outcome)
    residuals = best["residuals"]
    converged = (
        best["flow_ok"]
        and abs(residuals["mass_flow_relative"]) < 0.03
        and abs(residuals["shaft_power_relative"]) < 0.03
        and abs(residuals["energy_relative"]) < 1.0e-3
        and best["compressor_power_w"] > 0.0
    )
    payload = {
        **base,
        "ok": converged,
        "estimate": converged,
        "running": converged,
        "missing": [],
        "assumptions_used": {key: assumptions[key] for key, _label, _unit in FIELDS},
        "residuals": residuals,
        "flags": best.get("flags", []),
        "incidences_deg": best.get("incidences_deg", []),
        "rpm": best["stations"][0]["shaft_rpm"] if best["flow_ok"] else None,
    }
    if not converged:
        payload["message"] = (
            "No steady point was found. The nozzle guides end at 66 mm and the hub inside that radius is open, "
            "so gas can pass, but most of it misses the vanes. The turbine does not drive the compressor, and thrust is not reported."
        )
        payload["thrust_n"] = None
        payload["stations"] = []
        return payload
    payload["message"] = (
        "Estimate only. The form values are not measured engine data. "
        "Neutral stator exit is axial, rotor metal angles split the stated camber around the chord, "
        "and the nozzle-guide hub inside 66 mm is open."
    )
    payload.update({
        "thrust_n": best["thrust_n"],
        "opr": best["opr"],
        "fuel_air": best["fuel_air"],
        "fuel_flow_kg_s": fuel,
        "compressor_power_w": best["compressor_power_w"],
        "turbine_power_w": best["turbine_power_w"],
        "exit_velocity_m_s": best["exit_velocity_m_s"],
        "mass_flow_kg_s": best["mass_flow"],
        "turbine_inlet_k": best["turbine_inlet_tt"],
        "compressor_exit_k": best["compressor_exit_tt"],
        "stations": best["stations"],
        "nozzle_choked": best["nozzle_choked"],
    })
    return payload


def geometry_summary() -> dict:
    return {
        "length_mm": 626.0,
        "z_mm": [-20.2, 605.8],
        "casing_outer_diameter_mm": 199.0,
        "nozzle": "open, 144 mm exit, 16286 mm^2",
        "inlet_area_mm2": INLET_AREA_MM2,
        "inlet_area_note": "Calculated from the 192 mm inlet inner diameter and the 64 mm spinner. Blockage is not subtracted.",
        "compressor_stages": 5,
        "turbine_stages": 3,
        "vane_range_deg": [-20.0, 20.0],
        "afterburner": "off",
        "spool": "single shaft, eight rotors at one solved RPM",
    }


class SimServer:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.vanes = [0.0, 0.0, 0.0, 0.0, 0.0]
        self.throttle = 0.0
        self.assumptions: dict = dict(DEFAULTS)
        self.cache_key = None
        self.cache_value = None

    def snapshot(self) -> dict:
        with self.lock:
            key = json.dumps({"vanes": self.vanes, "throttle": self.throttle, "assumptions": self.assumptions}, sort_keys=True)
            if key != self.cache_key:
                self.cache_value = solve(self.vanes, self.throttle, self.assumptions)
                self.cache_key = key
            return {
                "vanes": list(self.vanes),
                "throttle": self.throttle,
                "geometry": geometry_summary(),
                "inputs": dict(self.assumptions),
                "fields": [{"key": key, "label": label, "unit": unit} for key, label, unit in FIELDS],
                "limits": [{"key": key, "label": label, "unit": unit} for key, label, unit in LIMITS],
                **self.cache_value,
            }

    def apply(self, payload: dict) -> None:
        with self.lock:
            vanes = payload.get("vanes")
            if isinstance(vanes, list) and len(vanes) == 5:
                self.vanes = [clamp(float(value), -20.0, 20.0) for value in vanes]
            if "throttle" in payload:
                self.throttle = clamp(float(payload["throttle"]), 0.0, 1.0)
            incoming = payload.get("assumptions")
            if isinstance(incoming, dict):
                allowed = {key for key, _label, _unit in FIELDS + LIMITS}
                for key, value in incoming.items():
                    if key not in allowed:
                        continue
                    if value in (None, ""):
                        self.assumptions.pop(key, None)
                    else:
                        self.assumptions[key] = float(value)


def self_test() -> None:
    area = math.pi * (95.0 ** 2 - 26.0 ** 2)
    if abs(area - 26229.0) > 2.0:
        raise SystemExit(f"stage 1 rotor area does not match the specification: {area:.1f}")
    blocked = solve([0, 0, 0, 0, 0], 1.0, {})
    if blocked["ok"] or len(blocked["missing"]) != len(FIELDS):
        raise SystemExit("solver reported a result with no inputs")
    if set(DEFAULTS) != {key for key, _label, _unit in FIELDS} or missing_fields(DEFAULTS):
        raise SystemExit("panel defaults do not cover every required input")
    fuel_off_defaults = solve([0, 0, 0, 0, 0], 0.0, DEFAULTS)
    if fuel_off_defaults["running"] or "fuel is off" not in fuel_off_defaults["message"]:
        raise SystemExit("default inputs at zero throttle were reported as running")
    cold = Gas(DEFAULTS["cp_cold_j_kgk"], DEFAULTS["gamma_cold"])
    inlet = flow_state(277.7, 83428.0, 3.6, mm2_to_m2(INLET_AREA_MM2), 0.0, cold)
    if inlet is None or not 120.0 < inlet[0] < 180.0:
        raise SystemExit(f"inlet passage solver missed the subsonic root: {inlet}")
    hot = Gas(DEFAULTS["cp_hot_j_kgk"], DEFAULTS["gamma_hot"])
    if flow_state(987.5, 194190.0, 3.665, mm2_to_m2(COMBUSTOR_AREA_MM2), 0.0, hot) is not None:
        raise SystemExit("combustor passage accepted a mass above its subsonic capacity")
    full = solve([0, 0, 0, 0, 0], 1.0, DEFAULTS)
    if full["running"]:
        residuals = full["residuals"]
        if abs(residuals["mass_flow_relative"]) > 0.03 or abs(residuals["shaft_power_relative"]) > 0.03:
            raise SystemExit(f"a reported point still has large residuals: {residuals}")
        if abs(residuals["energy_relative"]) > 1.0e-3 or full.get("thrust_n") is None:
            raise SystemExit("a reported point is missing a closed energy balance or a thrust")
    elif full.get("thrust_n") not in (None,):
        raise SystemExit("thrust was reported for a point that did not converge")
    print("self-test passed")
    print(f"missing inputs when blank: {len(blocked['missing'])}")
    print("passage solver keeps the subsonic root and rejects an over-capacity annulus")
    if full["running"]:
        print("default inputs at full throttle converged; residuals are inside tolerance")
    else:
        print("default inputs at full throttle do not close; thrust is withheld")


def serve(open_browser: bool) -> None:
    sim = SimServer()
    page = Path(__file__).with_name("panel_python.html")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/state":
                self._send(200, "application/json", json.dumps(sim.snapshot()).encode())
                return
            if path == "/engine.png":
                self._send(200, "image/png", page.with_name("engine.png").read_bytes())
                return
            self._send(200, "text/html; charset=utf-8", page.read_bytes())

        def do_POST(self) -> None:  # noqa: N802
            if self.path.split("?", 1)[0] != "/control":
                self._send(404, "text/plain", b"not found")
                return
            length = int(self.headers.get("Content-Length", "0"))
            try:
                payload = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                self._send(400, "text/plain", b"bad json")
                return
            sim.apply(payload)
            self._send(204, "text/plain", b"")

        def log_message(self, format: str, *args) -> None:
            return

        def _send(self, code: int, content_type: str, body: bytes) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if body:
                self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("Turbojet panel: http://127.0.0.1:8765")
    print("Ctrl+C closes it.")
    if open_browser:
        webbrowser.open("http://127.0.0.1:8765")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Five-stage variable-vane turbojet simulator")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--open", action="store_true", help="open a browser window")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    serve(args.open)


if __name__ == "__main__":
    main()
