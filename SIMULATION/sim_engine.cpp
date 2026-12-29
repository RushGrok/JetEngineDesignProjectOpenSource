#include "sim_engine.hpp"
#include <cstdlib>
#include <iostream>
#include <cstdio>
#include <cstdlib>

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <limits>
#include <optional>
#include <sstream>

namespace turbojet {

namespace {

constexpr double kPi = 3.14159265358979323846;

inline double clamp_val(double v, double lo, double hi) {
    return std::max(lo, std::min(hi, v));
}

inline double deg2rad(double d) { return d * kPi / 180.0; }
inline double rad2deg(double r) { return r * 180.0 / kPi; }
inline double mm2_to_m2(double a) { return a * 1.0e-6; }

constexpr double kInletExitAreaMm2    = 25435.0; // pi*(95.5^2 - 32^2) at Z=-20.2 mm
constexpr double kIgvAreaMm2          = 25736.0; // pi*(96^2 - 32^2)
constexpr double kCombustorAreaMm2    = 11404.0;
constexpr double kNgvInnerMm          = 66.0;
constexpr double kRearDiffuserAreaMm2 = 24467.0; // pi*(92^2 - 26^2) at Z=498.6 mm
constexpr double kAfterburnerAreaMm2  = 22966.0; // pi*(85.5^2) liner ID
constexpr double kNozzleDryAreaMm2    = 13685.0; // Part 09b: R_exit = 66.0 mm
constexpr double kNozzleAbAreaMm2     = 19113.0; // Part 09:  R_exit = 78.0 mm

struct CompRow {
    int stage;
    double z_mm;
    double hub_mm;
    double tip_mm;
    double area_mm2;
    double scale;
};

constexpr std::array<CompRow, 5> kCompRotor = {{
    {1,  47.4, 26.0, 95.0, 26229.0, 0.8680},
    {2, 105.4, 30.0, 92.0, 23763.0, 0.7859},
    {3, 163.4, 34.0, 89.0, 21253.0, 0.7038},
    {4, 221.4, 38.0, 86.0, 18699.0, 0.6217},
    {5, 279.4, 42.0, 83.0, 16101.0, 0.5396},
}};

constexpr std::array<CompRow, 5> kCompStator = {{
    {1,  61.8, 43.2, 94.0, 21950.0, 0.5959},
    {2, 119.8, 43.2, 91.0, 20206.0, 0.5607},
    {3, 177.8, 43.2, 88.0, 18520.0, 0.5255},
    {4, 235.8, 43.2, 85.0, 16889.0, 0.4903},
    {5, 293.8, 43.2, 83.5, 16095.0, 0.4727},
}};

struct TurbRow {
    int stage;
    double z_mm;
    double z_ngv_mm;
    double hub_mm;
    double tip_mm;
    double area_mm2;
    double pitch_hub;
    double pitch_tip;
};

constexpr std::array<TurbRow, 3> kTurbRotor = {{
    {1, 398.4, 382.4, 42.0, 83.0, 16101.0, 25.0, 55.0},
    {2, 430.4, 414.4, 38.0, 86.0, 18699.0, 20.0, 48.0},
    {3, 462.4, 446.4, 34.0, 89.0, 21253.0, 15.0, 41.0},
}};

constexpr std::array<std::pair<double, double>, 5> kChordAngleDeg = {{
    {0.0, 13.0}, {30.0, 24.0}, {45.0, 37.0}, {60.0, 51.0}, {75.0, 63.0}
}};

double chord_angle_deg(double unscaled_span_mm, double unscaled_length_mm) {
    double x = clamp_val(unscaled_span_mm, 0.0, unscaled_length_mm);
    for (size_t i = 0; i + 1 < kChordAngleDeg.size(); ++i) {
        double x0 = kChordAngleDeg[i].first;
        double y0 = kChordAngleDeg[i].second;
        double x1 = kChordAngleDeg[i + 1].first;
        double y1 = kChordAngleDeg[i + 1].second;
        if (x <= x1) {
            double t = (x - x0) / (x1 - x0);
            return y0 + t * (y1 - y0);
        }
    }
    return kChordAngleDeg.back().second;
}

double camber_deflection_deg(double span_frac) {
    double f = clamp_val(span_frac, 0.0, 1.0);
    double camber = 0.08 * (1.0 - 0.55 * f);
    return rad2deg(4.0 * std::atan(2.0 * camber));
}

struct MetalAngles {
    double r_mean_m;
    double beta_in_deg;
    double beta_out_deg;
};

MetalAngles row_metal(double hub_mm, double tip_mm, double scale) {
    double r_mean_mm = std::sqrt(0.5 * (hub_mm * hub_mm + tip_mm * tip_mm));
    double span_mm = tip_mm - hub_mm;
    double frac = (r_mean_mm - hub_mm) / std::max(span_mm, 1.0e-6);
    double unscaled_len = span_mm / std::max(scale, 1.0e-6);
    double chord = chord_angle_deg(frac * unscaled_len, unscaled_len);
    double defl = camber_deflection_deg(frac);
    return {r_mean_mm * 1.0e-3, chord + 0.5 * defl, chord - 0.5 * defl};
}

std::pair<double, double> turbine_pitch(const TurbRow& row) {
    double r_mean_mm = std::sqrt(0.5 * (row.hub_mm * row.hub_mm + row.tip_mm * row.tip_mm));
    double frac = (r_mean_mm - row.hub_mm) / (row.tip_mm - row.hub_mm);
    double pitch = row.pitch_hub + frac * (row.pitch_tip - row.pitch_hub);
    return {r_mean_mm * 1.0e-3, pitch};
}

double casing_inner_mm(double z_mm) {
    double frac = clamp_val((z_mm - 365.4) / (470.4 - 365.4), 0.0, 1.0);
    return 84.0 + 6.0 * frac;
}

double ngv_area_mm2(double z_mm) {
    double r_out = casing_inner_mm(z_mm);
    return kPi * (r_out * r_out - kNgvInnerMm * kNgvInnerMm);
}

double ngv_open_area_mm2(double hub_mm) {
    return kPi * (kNgvInnerMm * kNgvInnerMm - hub_mm * hub_mm);
}

struct Gas {
    double cp;
    double gamma;
    double r;
    double exp_g;

    Gas(double cp_in, double gamma_in) {
        cp = std::max(cp_in, 200.0);
        gamma = clamp_val(gamma_in, 1.05, 1.67);
        r = cp * (gamma - 1.0) / gamma;
        exp_g = gamma / (gamma - 1.0);
    }
};

struct FlowOut {
    double axial = 0.0;
    double ctheta = 0.0;
    double speed = 0.0;
    double ts = 0.0;
    double ps = 0.0;
    double mach = 0.0;
};

template <typename SwirlFn>
std::optional<FlowOut> solve_passage(double tt, double pt, double mass_flow, double area, const Gas& gas, SwirlFn swirl_fn) {
    if (tt <= 20.0 || pt <= 10.0 || area <= 1.0e-9 || mass_flow < 0.0) return std::nullopt;
    if (mass_flow == 0.0) {
        return FlowOut{0.0, 0.0, 0.0, tt, pt, 0.0};
    }

    auto eval = [&](double axial) -> std::optional<std::pair<FlowOut, double>> {
        double ct = swirl_fn(axial);
        double v2 = axial * axial + ct * ct;
        double ts = tt - v2 / (2.0 * gas.cp);
        if (ts <= 10.0) return std::nullopt;
        double ratio = ts / tt;
        double ps = pt * std::pow(ratio, gas.exp_g);
        double rho = ps / (gas.r * ts);
        double flux = rho * axial * area;
        double speed = std::sqrt(v2);
        double a = std::sqrt(gas.gamma * gas.r * ts);
        double mach = speed / std::max(a, 1.0e-6);
        return std::make_pair(FlowOut{axial, ct, speed, ts, ps, mach}, flux);
    };

    double v_max = std::sqrt(2.0 * gas.cp * tt);
    constexpr int kSteps = 48;
    double best_ax = 0.0;
    double best_flux = -1.0;
    double prev_ax = 0.0;
    double prev_flux = 0.0;
    double lo = 0.0, hi = 0.0;
    bool bracketed = false;

    for (int i = 1; i <= kSteps; ++i) {
        double ax = v_max * 0.96 * (static_cast<double>(i) / kSteps);
        auto res = eval(ax);
        if (!res) break;
        double fl = res->second;
        if (fl > best_flux) {
            best_flux = fl;
            best_ax = ax;
        }
        if (prev_flux <= mass_flow && fl >= mass_flow) {
            lo = prev_ax;
            hi = ax;
            bracketed = true;
            break;
        }
        if (fl < prev_flux) break;
        prev_ax = ax;
        prev_flux = fl;
    }

    if (!bracketed) {
        double a = std::max(1.0e-6, best_ax - v_max * 0.02);
        double b = std::min(v_max * 0.98, best_ax + v_max * 0.02);
        for (int it = 0; it < 20; ++it) {
            double m1 = a + (b - a) / 3.0;
            double m2 = b - (b - a) / 3.0;
            auto r1 = eval(m1);
            auto r2 = eval(m2);
            double f1 = r1 ? r1->second : -1.0;
            double f2 = r2 ? r2->second : -1.0;
            if (f1 < f2) a = m1; else b = m2;
        }
        double peak_ax = 0.5 * (a + b);
        auto peak = eval(peak_ax);
        if (!peak || peak->second < mass_flow) return std::nullopt;
        lo = 0.0;
        hi = peak_ax;
    }

    for (int it = 0; it < 42; ++it) {
        double mid = 0.5 * (lo + hi);
        auto res = eval(mid);
        if (!res) {
            hi = mid;
            continue;
        }
        if (res->second < mass_flow) lo = mid;
        else hi = mid;
    }
    auto fin = eval(0.5 * (lo + hi));
    if (!fin) return std::nullopt;
    return fin->first;
}

std::optional<FlowOut> flow_state(double tt, double pt, double mass_flow, double area, double ctheta, const Gas& gas) {
    return solve_passage(tt, pt, mass_flow, area, gas, [ctheta](double) { return ctheta; });
}

std::optional<FlowOut> flow_at_angle(double tt, double pt, double mass_flow, double area, double angle_deg, const Gas& gas) {
    double t = std::tan(deg2rad(clamp_val(angle_deg, -85.0, 85.0)));
    return solve_passage(tt, pt, mass_flow, area, gas, [t](double ax) { return ax * t; });
}

std::optional<double> compressor_pressure(double pt, double tt, double tt_out, double eta, const Gas& gas) {
    double e = std::max(eta, 0.05);
    if (tt_out < tt) {
        double drop = tt - tt_out;
        double tt_is = tt - drop / e;
        if (tt_is <= 40.0) return std::nullopt;
        return pt * std::pow(tt_is / tt, gas.exp_g);
    }
    double inside = 1.0 + e * (tt_out / tt - 1.0);
    if (inside <= 0.05) return std::nullopt;
    double upd = pt * std::pow(inside, gas.exp_g);
    if (!std::isfinite(upd) || upd <= 0.0) return std::nullopt;
    return upd;
}

std::optional<double> turbine_pressure(double pt, double tt, double tt_out, double eta, const Gas& gas) {
    if (tt_out >= tt) return compressor_pressure(pt, tt, tt_out, eta, gas);
    double e = std::max(eta, 0.05);
    double drop = tt - tt_out;
    double tt_is = tt - drop / e;
    if (tt_is <= 40.0 || tt_is >= tt) return std::nullopt;
    double upd = pt * std::pow(tt_is / tt, gas.exp_g);
    if (!std::isfinite(upd) || upd <= 0.0) return std::nullopt;
    return upd;
}

struct GuideResult {
    double pt_mix;
    double ctheta_mix;
    FlowOut flow;
};

std::optional<GuideResult> guide_row(double tt, double pt, double mass, double hub_mm, double z_mm,
                                     double angle_deg, double inlet_ctheta, double loss, const Gas& gas) {
    double guided_area = mm2_to_m2(ngv_area_mm2(z_mm));
    double open_area = mm2_to_m2(ngv_open_area_mm2(hub_mm));
    double pt_guided = pt * (1.0 - clamp_val(loss, 0.0, 0.5));
    double pt_open = pt;

    auto eval_split = [&](double frac) -> std::optional<GuideResult> {
        double gm = frac * mass;
        double om = mass - gm;
        std::optional<FlowOut> g, o;
        if (gm > mass * 1.0e-4) {
            g = flow_at_angle(tt, pt_guided, gm, guided_area, angle_deg, gas);
            if (!g) return std::nullopt;
        }
        if (om > mass * 1.0e-4) {
            o = flow_state(tt, pt_open, om, open_area, inlet_ctheta, gas);
            if (!o) return std::nullopt;
        }
        if (!g && !o) return std::nullopt;
        double pt_mix = (gm * pt_guided + om * pt_open) / mass;
        double ct_mix = ((g ? gm * g->ctheta : 0.0) + (o ? om * o->ctheta : 0.0)) / mass;
        auto mix = flow_state(tt, pt_mix, mass, guided_area + open_area, ct_mix, gas);
        if (!mix) return std::nullopt;
        return GuideResult{pt_mix, ct_mix, *mix};
    };

    double best_frac = 0.6;
    double best_err = std::numeric_limits<double>::infinity();
    bool found = false;
    for (int i = 0; i <= 20; ++i) {
        double frac = static_cast<double>(i) / 20.0;
        double gm = frac * mass;
        double om = mass - gm;
        std::optional<FlowOut> g, o;
        if (gm > mass * 1.0e-4) {
            g = flow_at_angle(tt, pt_guided, gm, guided_area, angle_deg, gas);
            if (!g) continue;
        }
        if (om > mass * 1.0e-4) {
            o = flow_state(tt, pt_open, om, open_area, inlet_ctheta, gas);
            if (!o) continue;
        }
        if (g && o) {
            double err = std::abs(g->ps - o->ps);
            if (err < best_err) {
                best_err = err;
                best_frac = frac;
                found = true;
            }
        } else if (!found) {
            best_frac = frac;
            found = true;
        }
    }
    if (!found) return std::nullopt;
    return eval_split(best_frac);
}

StationResult make_station(const std::string& id, const std::string& name, const std::string& group,
                           double z_mm, bool rotating, double rpm,
                           double tt, double ts, double pt, double ps,
                           double mass, double vel, double mach,
                           bool has_inc = false, double inc = 0.0) {
    StationResult s;
    s.id = id;
    s.name = name;
    s.group = group;
    s.z_mm = z_mm;
    s.rotating = rotating;
    s.rpm = rotating ? rpm : 0.0;
    s.tt_k = tt;
    s.tt_c = tt - 273.15;
    s.ts_k = ts;
    s.ts_c = ts - 273.15;
    s.pt_kpa = pt / 1000.0;
    s.ps_kpa = ps / 1000.0;
    s.mass_flow_kg_s = mass;
    s.velocity_m_s = vel;
    s.mach = mach;
    s.has_incidence = has_inc;
    s.incidence_deg = inc;
    return s;
}

struct MarchOut {
    bool ok = false;
    std::string reason;
    std::vector<StationResult> stations;
    double mass_flow = 0.0;
    double hot_mass = 0.0;
    double exit_mass = 0.0;
    double nozzle_mass_flow = 0.0;
    double compressor_power_w = 0.0;
    double turbine_power_w = 0.0;
    double shaft_balance_w = 0.0;
    double thrust_n = 0.0;
    double opr = 1.0;
    double epr = 1.0;
    double tit_k = 0.0;
    double egt_k = 0.0;
    double exit_mach = 0.0;
    double exit_velocity_m_s = 0.0;
    double flight_mach = 0.0;
    double nozzle_area_mm2 = kNozzleDryAreaMm2;
    bool nozzle_choked = false;
    double mass_residual = 0.0;
    double energy_residual = 0.0;
    double shaft_residual = 0.0;
    double bleed_mass = 0.0;
    double bleed_tt = 0.0;
    double bleed_pt = 0.0;
    double core_mass = 0.0;
    double main_fuel = 0.0;
    double ab_fuel = 0.0;
    double main_far = 0.0;
    double ab_far = 0.0;
    std::vector<std::string> warnings;
};

thread_local bool use_minimum_fuel = false;

MarchOut march(double mass_flow, double rpm, const std::array<double, 5>& vanes,
               double main_fuel, double ab_fuel, bool ab_lit, double ab_throttle_pct,
               const Assumptions& a, double nozzle_area_override_mm2 = 0.0,
               double bleed_fraction = 0.0, bool bleed_overboard = false,
               bool fuel_track = false) {
    MarchOut out;
    const double bleed_b = clamp_val(bleed_fraction, 0.0, 0.20);
    const bool bleed_on = bleed_b > 0.0;
    Gas cold(a.cp_cold_j_kgk, a.gamma_cold);
    Gas hot(a.cp_hot_j_kgk, a.gamma_hot);

    double tamb = std::max(a.ambient_temperature_k, 150.0);
    double pamb = std::max(a.ambient_pressure_pa, 1000.0);
    double flight = std::max(a.flight_speed_m_s, 0.0);
    double swirl_sign = (a.positive_delta_swirl >= 0.0) ? 1.0 : -1.0;
    double eta_c = clamp_val(a.compressor_stage_efficiency, 0.1, 0.99);
    double eta_t = clamp_val(a.turbine_stage_efficiency, 0.1, 0.99);
    double eta_b = clamp_val(a.combustor_efficiency, 0.1, 1.0);
    double eta_ab = clamp_val(a.ab_efficiency, 0.1, 1.0);
    double eta_m = clamp_val(a.mechanical_efficiency, 0.1, 1.0);
    double half_inc = a.incidence_half_efficiency_deg;
    double omega = rpm * 2.0 * kPi / 60.0;

    double a_amb = std::sqrt(cold.gamma * cold.r * tamb);
    out.flight_mach = flight / std::max(a_amb, 1.0);

    double tt0 = tamb + (flight * flight) / (2.0 * cold.cp);
    double pt0 = pamb * std::pow(tt0 / tamb, cold.exp_g);

    double mil_rec = 1.0;
    if (out.flight_mach > 1.0) {
        mil_rec = std::max(0.45, 1.0 - 0.075 * std::pow(out.flight_mach - 1.0, 1.35));
    }
    double pt = pt0 * mil_rec * (1.0 - clamp_val(a.inlet_total_pressure_loss, 0.0, 0.5));
    double tt = tt0;

    auto diff_flow = flow_state(tt, pt, mass_flow, mm2_to_m2(kInletExitAreaMm2), 0.0, cold);
    if (!diff_flow) { out.reason = "inlet diffuser cannot pass this mass flow"; return out; }
    out.stations.push_back(make_station(
        "inlet_diffuser", "Inlet Diffuser", "diffuser", -230.2, false, rpm,
        tt, diff_flow->ts, pt, diff_flow->ps, mass_flow, diff_flow->speed,
        (out.flight_mach > diff_flow->mach ? out.flight_mach : diff_flow->mach)));

    double igv_angle = clamp_val(a.igv_exit_angle_deg, -85.0, 85.0) * swirl_sign;
    auto igv_flow = flow_at_angle(tt, pt, mass_flow, mm2_to_m2(kIgvAreaMm2), igv_angle, cold);
    if (!igv_flow) { out.reason = "IGV cannot pass this mass flow"; return out; }
    double ctheta = igv_flow->ctheta;
    double pt_inlet_face = pt;
    out.stations.push_back(make_station(
        "igv", "IGV", "igv", -10.2, false, rpm,
        tt, igv_flow->ts, pt, igv_flow->ps, mass_flow, igv_flow->speed, igv_flow->mach));

    double compressor_power = 0.0;
    double max_rotor_mach = 0.0;
    // Bleed: stages 1-2 pass the full inlet flow. After the stage-2 stator exit a fraction
    // bleed_b is removed, so stages 3-5 (and everything downstream to the turbine exit) see
    // row_mass = (1 - bleed_b) * mass_flow.
    double row_mass = mass_flow;
    double bleed_mass = 0.0;
    double bleed_tt = 0.0;
    double bleed_pt = 0.0;
    double compressor_power_core = 0.0; // work done on the air that stays in the core
    for (int i = 0; i < 5; ++i) {
        const auto& rrow = kCompRotor[i];
        const auto& srow = kCompStator[i];
        double r_area = mm2_to_m2(rrow.area_mm2);
        auto rin = flow_state(tt, pt, row_mass, r_area, ctheta, cold);
        if (!rin) { out.reason = "compressor rotor " + std::to_string(i + 1) + " choked"; return out; }

        MetalAngles rm = row_metal(rrow.hub_mm, rrow.tip_mm, rrow.scale);
        double u = omega * rm.r_mean_m;
        double beta_in = rad2deg(std::atan2(u - ctheta, std::max(rin->axial, 1.0e-5)));
        double incidence = beta_in - rm.beta_in_deg;

        double eta_stage = eta_c;
        if (half_inc > 0.1) {
            double r_inc = incidence / half_inc;
            eta_stage = eta_c / (1.0 + r_inc * r_inc);
        }
        eta_stage = clamp_val(eta_stage, 0.10, 0.98);

        double axial = rin->axial;
        double ctheta_out = ctheta;
        double tt_out = tt;
        double pt_out_val = pt;
        double tan_beta_out = std::tan(deg2rad(clamp_val(rm.beta_out_deg, -75.0, 75.0)));
        bool settled = false;
        for (int iter = 0; iter < 12; ++iter) {
            ctheta_out = u - axial * tan_beta_out;
            double delta_h = u * (ctheta_out - ctheta);
            tt_out = tt + delta_h / cold.cp;
            if (tt_out <= 80.0) { out.reason = "compressor stage temperature invalid"; return out; }
            auto pt_try = compressor_pressure(pt, tt, tt_out, eta_stage, cold);
            if (!pt_try) { out.reason = "compressor pressure update failed"; return out; }
            auto ex = flow_state(tt_out, *pt_try, row_mass, r_area, ctheta_out, cold);
            if (!ex) { out.reason = "compressor rotor exit choked"; return out; }
            if (std::abs(ex->axial - axial) < 0.004 * std::max(axial, 1.0)) {
                axial = ex->axial;
                pt_out_val = *pt_try;
                settled = true;
                break;
            }
            axial = 0.5 * (axial + ex->axial);
            pt_out_val = *pt_try;
        }
        if (!settled) { out.reason = "compressor velocity triangle did not settle"; return out; }

        double stage_power = row_mass * u * (ctheta_out - ctheta);
        compressor_power += stage_power;
        // Stages 1-2 work on the full flow, but only the (1 - b) share that continues
        // carries that work into the core; stages 3-5 work only on the remaining core flow.
        compressor_power_core += (i < 2) ? (1.0 - bleed_b) * stage_power : stage_power;
        tt = tt_out;
        pt = pt_out_val;
        ctheta = ctheta_out;

        auto rout = flow_state(tt, pt, row_mass, r_area, ctheta, cold);
        if (!rout) { out.reason = "compressor rotor exit choked"; return out; }
        max_rotor_mach = std::max(max_rotor_mach, rout->mach);

        out.stations.push_back(make_station(
            "c" + std::to_string(i + 1) + "_rotor",
            "Comp R" + std::to_string(i + 1), "comp",
            rrow.z_mm, true, rpm,
            tt, rout->ts, pt, rout->ps, row_mass, rout->speed, rout->mach,
            true, incidence));

        // Variable Stator i: 0 deg = axial straightening; delta (-20..+20 deg) sets exit swirl
        double vane_delta = clamp_val(vanes[i], -20.0, 20.0);
        double stator_exit_angle = clamp_val(vane_delta * swirl_sign, -80.0, 80.0);
        double stator_loss = clamp_val(a.compressor_stator_pressure_loss, 0.0, 0.35);
        double extra_loss = 0.00012 * vane_delta * vane_delta;
        pt *= (1.0 - clamp_val(stator_loss + extra_loss, 0.0, 0.45));

        auto sout = flow_at_angle(tt, pt, row_mass, mm2_to_m2(srow.area_mm2), stator_exit_angle, cold);
        if (!sout) { out.reason = "compressor stator " + std::to_string(i + 1) + " choked"; return out; }
        ctheta = sout->ctheta;
        max_rotor_mach = std::max(max_rotor_mach, sout->mach);

        out.stations.push_back(make_station(
            "c" + std::to_string(i + 1) + "_stator",
            "Stator " + std::to_string(i + 1), "comp",
            srow.z_mm, false, rpm,
            tt, sout->ts, pt, sout->ps, row_mass, sout->speed, sout->mach));

        if (i == 1 && bleed_on) {
            // Bleed port right after the stage-2 stator exit. Bled air keeps the stage-2
            // exit total temperature and total pressure (no bleed-duct loss modeled).
            bleed_tt = tt;
            bleed_pt = pt;
            bleed_mass = bleed_b * mass_flow;
            row_mass = mass_flow - bleed_mass;
        }
    }
    if (compressor_power <= 0.0) { out.reason = "compressor work not positive"; return out; }

    out.opr = pt / std::max(pt_inlet_face, 1.0);

    const double core_mass = row_mass; // inlet flow minus bleed (== mass_flow when bleed is 0)
    // Scheduled fuel is resolved for every candidate airflow inside the mass-flow match.
    // With bleed, main fuel follows the air that actually enters the combustor.
    const double scheduled_main_far = fuel_track ? main_fuel / kFuelReferenceAirflow : 0.0;
    const double scheduled_ab_far = fuel_track ? ab_fuel / kFuelReferenceAirflow : 0.0;
    if (fuel_track) {
        double scheduled = scheduled_main_far * core_mass;
        main_fuel = use_minimum_fuel ? std::max(main_fuel, scheduled) : scheduled;
    }
    double hot_mass = core_mass + main_fuel;
    // Enthalpy balance referenced to 298.15 K, so the cold-air / hot-gas cp change does not
    // create a spurious temperature jump.
    constexpr double kTref = 298.15;
    double burning_main_fuel = main_fuel;
    if (fuel_track) burning_main_fuel = std::min(main_fuel, 0.068 * core_mass);
    double tt4 = kTref + (core_mass * cold.cp * (tt - kTref) + burning_main_fuel * eta_b * a.fuel_lhv_j_kg) / (hot_mass * hot.cp);
    if (tt4 <= 150.0 || !std::isfinite(tt4)) { out.reason = "combustor temperature invalid"; return out; }
    pt *= (1.0 - clamp_val(a.combustor_total_pressure_loss, 0.0, 0.45));
    tt = tt4;
    out.tit_k = tt4;

    auto comb_flow = flow_state(tt, pt, hot_mass, mm2_to_m2(kCombustorAreaMm2), 0.0, hot);
    if (!comb_flow) { out.reason = "combustor cannot pass flow"; return out; }
    ctheta = 0.0;
    out.stations.push_back(make_station(
        "combustor", "Combustor", "comb", 333.3, false, rpm,
        tt, comb_flow->ts, pt, comb_flow->ps, hot_mass, comb_flow->speed, comb_flow->mach));

    double turbine_power = 0.0;
    double ngv_angle = clamp_val(a.turbine_ngv_exit_angle_deg, 1.0, 85.0);
    for (int i = 0; i < 3; ++i) {
        const auto& trow = kTurbRotor[i];
        // Full-span nozzle guide: the guides turn the whole annulus from the rotor hub to the casing.
        // (The display CAD leaves the passage inside the 66 mm guide radius open; modeling that
        //  opening as an unguided bypass stops the turbine from driving the compressor.)
        double ngv_area = mm2_to_m2(kPi * (casing_inner_mm(trow.z_ngv_mm) * casing_inner_mm(trow.z_ngv_mm)
                                          - trow.hub_mm * trow.hub_mm));
        pt *= (1.0 - clamp_val(a.turbine_ngv_pressure_loss, 0.0, 0.5));
        auto ngv = flow_at_angle(tt, pt, hot_mass, ngv_area, ngv_angle, hot);
        if (!ngv) { out.reason = "turbine NGV " + std::to_string(i + 1) + " choked"; return out; }
        ctheta = ngv->ctheta;

        double t_area = mm2_to_m2(trow.area_mm2);
        auto tin = flow_state(tt, pt, hot_mass, t_area, ctheta, hot);
        if (!tin) { out.reason = "turbine rotor " + std::to_string(i + 1) + " inlet choked"; return out; }

        auto [r_mean_m, pitch_deg] = turbine_pitch(trow);
        double u = omega * r_mean_m;
        double axial = tin->axial;
        double tt_in = tt, pt_in = pt, ct_in = ctheta;
        double tt_out = tt, pt_out_val = pt, ctheta_out = ctheta;
        double tan_beta = std::tan(deg2rad(clamp_val(pitch_deg, -78.0, 78.0)));
        bool settled = false;
        for (int iter = 0; iter < 12; ++iter) {
            ctheta_out = u - axial * tan_beta;
            double work = u * (ct_in - ctheta_out);
            tt_out = tt_in - work / hot.cp;
            if (tt_out <= 80.0) { out.reason = "turbine stage over-expanded"; return out; }
            auto pt_try = turbine_pressure(pt_in, tt_in, tt_out, eta_t, hot);
            if (!pt_try) { out.reason = "turbine pressure update failed"; return out; }
            auto ex = flow_state(tt_out, *pt_try, hot_mass, t_area, ctheta_out, hot);
            if (!ex) { out.reason = "turbine rotor exit choked"; return out; }
            if (std::abs(ex->axial - axial) < 0.004 * std::max(axial, 1.0)) {
                axial = ex->axial;
                pt_out_val = *pt_try;
                settled = true;
                break;
            }
            axial = 0.5 * (axial + ex->axial);
            pt_out_val = *pt_try;
        }
        if (!settled) { out.reason = "turbine velocity triangle did not settle"; return out; }

        turbine_power += hot_mass * u * (ct_in - ctheta_out);
        tt = tt_out;
        pt = pt_out_val;
        ctheta = ctheta_out;

        auto tout = flow_state(tt, pt, hot_mass, t_area, ctheta, hot);
        if (!tout) { out.reason = "turbine rotor " + std::to_string(i + 1) + " exit choked"; return out; }

        out.stations.push_back(make_station(
            "t" + std::to_string(i + 1) + "_rotor",
            "Turb T" + std::to_string(i + 1), "turb",
            trow.z_mm, true, rpm,
            tt, tout->ts, pt, tout->ps, hot_mass, tout->speed, tout->mach));
    }

    double tt5 = tt;
    out.epr = pt / std::max(pt_inlet_face, 1.0);

    pt *= (1.0 - clamp_val(a.rear_diffuser_pressure_loss, 0.0, 0.3));
    auto rdiff_flow = flow_state(tt, pt, hot_mass, mm2_to_m2(kRearDiffuserAreaMm2), 0.25 * ctheta, hot);
    if (!rdiff_flow) { out.reason = "rear diffuser cannot pass flow"; return out; }
    out.stations.push_back(make_station(
        "rear_diffuser", "Rear Diffuser", "rear_diff", 483.3, false, rpm,
        tt, rdiff_flow->ts, pt, rdiff_flow->ps, hot_mass, rdiff_flow->speed, rdiff_flow->mach));

    if (bleed_on && !bleed_overboard) {
        // J58-style return: the bled air rejoins after the rear diffuser, ahead of the
        // afterburner. Mass and energy (enthalpy referenced to 298.15 K) are conserved.
        // The mixed stream is carried with the hot-gas cp used downstream.
        // Pressure assumption: the mixed total pressure is the mass-flow-weighted average of
        // the rear-diffuser exit Pt and the stage-2 bleed Pt, with no extra mixing loss.
        double m_core = hot_mass;
        double m_mix = m_core + bleed_mass;
        tt = kTref + (m_core * hot.cp * (tt - kTref) + bleed_mass * cold.cp * (bleed_tt - kTref)) / (m_mix * hot.cp);
        pt = (m_core * pt + bleed_mass * bleed_pt) / m_mix;
        hot_mass = m_mix;
    }

    if (fuel_track) ab_fuel = scheduled_ab_far * (hot_mass - main_fuel);

    double exit_mass = hot_mass;
    double ab_loss = clamp_val(a.afterburner_dry_pressure_loss, 0.0, 0.35);
    if (ab_lit && ab_fuel > 0.0) {
        exit_mass = hot_mass + ab_fuel;
        // Only fuel up to stoichiometric can burn. Jet-A stoichiometric fuel/air is about 0.068.
        // Fuel already burned in the combustor counts against that limit. Excess AB fuel is
        // carried as mass but adds no heat, which keeps a rich afterburner from inventing temperature.
        constexpr double kStoichFar = 0.068;
        // Air available in the afterburner: inlet air, minus bleed only when it is dumped overboard.
        double ab_air = bleed_on ? (hot_mass - main_fuel) : mass_flow;
        double burnable_ab = std::max(0.0, std::min(ab_fuel, kStoichFar * ab_air - main_fuel));
        double tt_ab = tt + burnable_ab * eta_ab * a.fuel_lhv_j_kg / (exit_mass * hot.cp);
        if (tt_ab <= 150.0 || !std::isfinite(tt_ab)) { out.reason = "afterburner temperature invalid"; return out; }
        tt = tt_ab;
        ab_loss = clamp_val(a.afterburner_lit_pressure_loss, 0.0, 0.45);
    }
    pt *= (1.0 - ab_loss);
    out.egt_k = tt;

    auto ab_flow = flow_state(tt, pt, exit_mass, mm2_to_m2(kAfterburnerAreaMm2), 0.0, hot);
    if (!ab_flow) { out.reason = "afterburner duct choked"; return out; }
    out.stations.push_back(make_station(
        "afterburner", "Afterburner", "ab", 661.8, false, rpm,
        tt, ab_flow->ts, pt, ab_flow->ps, exit_mass, ab_flow->speed, ab_flow->mach));

    double ab_open_frac = (ab_lit && ab_fuel > 0.0) ? clamp_val(ab_throttle_pct / 100.0, 0.0, 1.0) : 0.0;
    double area_geo_mm2 = kNozzleDryAreaMm2 + ab_open_frac * (kNozzleAbAreaMm2 - kNozzleDryAreaMm2);
    if (nozzle_area_override_mm2 > 0.0) {
        area_geo_mm2 = clamp_val(nozzle_area_override_mm2, 4000.0, 28000.0);
    }
    out.nozzle_area_mm2 = area_geo_mm2;
    double area_geo = mm2_to_m2(area_geo_mm2);
    double area_eff = area_geo * clamp_val(a.nozzle_discharge_coefficient, 0.5, 1.0);

    double crit_ratio = std::pow(0.5 * (hot.gamma + 1.0), hot.exp_g);
    double pr = pt / pamb;
    if (pr <= 1.0001) { out.reason = "nozzle pressure below ambient"; return out; }

    double ts_exit = tt, ps_exit = pamb, v_exit = 0.0, nozzle_mass = 0.0, mach_exit = 0.0;
    if (pr >= crit_ratio) {
        out.nozzle_choked = true;
        ts_exit = tt * 2.0 / (hot.gamma + 1.0);
        ps_exit = pt / crit_ratio;
        v_exit = std::sqrt(hot.gamma * hot.r * ts_exit);
        nozzle_mass = ps_exit * v_exit * area_eff / (hot.r * ts_exit);
        mach_exit = 1.0;
    } else {
        out.nozzle_choked = false;
        ts_exit = tt * std::pow(pamb / pt, 1.0 / hot.exp_g);
        if (ts_exit >= tt) { out.reason = "nozzle expansion failed"; return out; }
        v_exit = std::sqrt(std::max(0.0, 2.0 * hot.cp * (tt - ts_exit)));
        ps_exit = pamb;
        nozzle_mass = ps_exit * v_exit * area_eff / (hot.r * ts_exit);
        mach_exit = v_exit / std::sqrt(hot.gamma * hot.r * ts_exit);
    }

    double thrust = exit_mass * v_exit - mass_flow * flight + (ps_exit - pamb) * area_geo;
    out.stations.push_back(make_station(
        "nozzle", "Nozzle", "nozzle", 885.0, false, rpm,
        tt, ts_exit, pt, ps_exit, exit_mass, v_exit, mach_exit));

    // Energy balance of the core stream at the turbine exit (before any bleed return).
    double energy_rhs = core_mass * cold.cp * (tt0 - kTref) + compressor_power_core +
                        burning_main_fuel * eta_b * a.fuel_lhv_j_kg - turbine_power;
    double energy_lhs = (core_mass + main_fuel) * hot.cp * (tt5 - kTref);
    out.energy_residual = (energy_lhs - energy_rhs) / std::max(std::abs(energy_rhs), 1.0);

    double shaft_supplied = turbine_power * eta_m;
    double shaft_demand = compressor_power + std::max(a.accessory_power_w, 0.0);
    out.shaft_balance_w = shaft_supplied - shaft_demand;
    out.shaft_residual = out.shaft_balance_w / std::max(std::abs(shaft_demand), 1.0);
    out.mass_residual = (nozzle_mass - exit_mass) / std::max(exit_mass, 1.0e-9);

    if (max_rotor_mach >= 0.98) {
        out.warnings.push_back("Compressor blade-row near choking (M >= 0.98)");
    }

    out.ok = true;
    out.mass_flow = mass_flow;
    out.hot_mass = hot_mass;
    out.exit_mass = exit_mass;
    out.nozzle_mass_flow = nozzle_mass;
    out.bleed_mass = bleed_mass;
    out.bleed_tt = bleed_tt;
    out.bleed_pt = bleed_pt;
    out.core_mass = core_mass;
    out.main_fuel = main_fuel;
    out.ab_fuel = ab_fuel;
    out.main_far = core_mass > 0.0 ? main_fuel / core_mass : 0.0;
    out.ab_far = (hot_mass - main_fuel) > 0.0 ? ab_fuel / (hot_mass - main_fuel) : 0.0;
    out.compressor_power_w = compressor_power;
    out.turbine_power_w = turbine_power;
    out.thrust_n = thrust;
    out.exit_mach = mach_exit;
    out.exit_velocity_m_s = v_exit;
    return out;
}

std::optional<MarchOut> match_mass(double rpm, const std::array<double, 5>& vanes,
                                   double main_fuel, double ab_fuel, bool ab_lit, double ab_throttle_pct,
                                   const Assumptions& a, double nozzle_area_override_mm2 = 0.0,
                                   double bleed_fraction = 0.0, bool bleed_overboard = false,
                                   bool fuel_track = false) {
    double lo_m = 0.0, hi_m = 0.0;
    double lo_f = 0.0;
    bool have_prev = false;
    bool bracketed = false;
    double prev_m = 0.0, prev_f = 0.0;

    constexpr int kScan = 56;
    for (int i = 0; i <= kScan; ++i) {
        double t = static_cast<double>(i) / kScan;
        double m = 0.08 * std::pow(14.0 / 0.08, t);
        auto res = march(m, rpm, vanes, main_fuel, ab_fuel, ab_lit, ab_throttle_pct, a, nozzle_area_override_mm2, bleed_fraction, bleed_overboard, fuel_track);
        if (!res.ok) {
            if (have_prev) {
                // The next sample is past a flow limit (for example a turbine NGV choke).
                // The mass-flow root can sit between the last feasible sample and that limit,
                // where the coarse scan never lands. Walk up to the edge of the feasible
                // region and see whether the nozzle residual changes sign before the limit.
                double good_m = prev_m;
                double bad_m = m;
                MarchOut edge;
                for (int k = 0; k < 40; ++k) {
                    double mid = 0.5 * (good_m + bad_m);
                    auto trial = march(mid, rpm, vanes, main_fuel, ab_fuel, ab_lit, ab_throttle_pct, a, nozzle_area_override_mm2, bleed_fraction, bleed_overboard, fuel_track);
                    if (trial.ok) { good_m = mid; edge = trial; }
                    else bad_m = mid;
                }
                if (edge.ok) {
                    double f_edge = edge.nozzle_mass_flow - edge.exit_mass;
                    if (std::abs(f_edge) / std::max(edge.exit_mass, 1.0e-6) < 1.0e-5) {
                        return edge;
                    }
                    if ((prev_f <= 0.0 && f_edge >= 0.0) || (prev_f >= 0.0 && f_edge <= 0.0)) {
                        lo_m = prev_m; lo_f = prev_f;
                        hi_m = good_m;
                        bracketed = true;
                    }
                }
                break;
            }
            continue;
        }
        double f = res.nozzle_mass_flow - res.exit_mass;
        if (std::abs(f) / std::max(res.exit_mass, 1.0e-6) < 1.0e-5) {
            return res;
        }
        if (have_prev && ((prev_f <= 0.0 && f >= 0.0) || (prev_f >= 0.0 && f <= 0.0))) {
            lo_m = prev_m; lo_f = prev_f;
            hi_m = m;
            bracketed = true;
            break;
        }
        prev_m = m;
        prev_f = f;
        have_prev = true;
    }

    if (!bracketed) return std::nullopt;

    MarchOut best;
    for (int it = 0; it < 44; ++it) {
        double mid = 0.5 * (lo_m + hi_m);
        auto res = march(mid, rpm, vanes, main_fuel, ab_fuel, ab_lit, ab_throttle_pct, a, nozzle_area_override_mm2, bleed_fraction, bleed_overboard, fuel_track);
        if (!res.ok) {
            hi_m = mid;
            continue;
        }
        best = res;
        double f = res.nozzle_mass_flow - res.exit_mass;
        if (std::abs(f) / std::max(res.exit_mass, 1.0e-6) < 1.0e-6) break;
        if ((lo_f <= 0.0 && f <= 0.0) || (lo_f >= 0.0 && f >= 0.0)) {
            lo_m = mid; lo_f = f;
        } else {
            hi_m = mid;
        }
    }
    if (!best.ok) return std::nullopt;
    return best;
}


std::string json_escape(const std::string& s) {
    std::ostringstream o;
    for (char c : s) {
        switch (c) {
            case '"':  o << "\\\""; break;
            case '\\': o << "\\\\"; break;
            case '\n': o << "\\n";  break;
            case '\r': o << "\\r";  break;
            case '\t': o << "\\t";  break;
            default:   o << c;      break;
        }
    }
    return o.str();
}

double clean_num(double v) {
    if (!std::isfinite(v)) return 0.0;
    if (std::abs(v) < 1.0e-12) return 0.0;
    return v;
}

} // namespace


SimResult solve_once(const SimInput& input) {
    SimResult res;
    res.throttle_pct = clamp_val(input.throttle_pct, 0.0, 100.0);
    for (int i = 0; i < 5; ++i) {
        res.vanes_deg[i] = clamp_val(input.vanes_deg[i], -20.0, 20.0);
    }
    res.ab_ignition = input.ab_ignition;
    res.ab_throttle_pct = clamp_val(input.ab_throttle_pct, 0.0, 100.0);
    res.nozzle_manual = input.nozzle_manual && input.nozzle_area_mm2 > 0.0;
    res.bleed_fraction = clamp_val(input.bleed_fraction, 0.0, 0.20);
    res.bleed_overboard = input.bleed_overboard;
    const double bleed_fraction = res.bleed_fraction;
    const bool bleed_overboard = res.bleed_overboard;
    const bool fuel_track = input.fuel_track_airflow;
    res.fuel_track_airflow = fuel_track;
    const double nozzle_override_mm2 = res.nozzle_manual
        ? clamp_val(input.nozzle_area_mm2, 4000.0, 28000.0)
        : 0.0;

    const Assumptions& a = input.assumptions;
    Gas cold(a.cp_cold_j_kgk, a.gamma_cold);
    double tamb = std::max(a.ambient_temperature_k, 150.0);
    double pamb = std::max(a.ambient_pressure_pa, 1000.0);
    double flight = std::max(a.flight_speed_m_s, 0.0);
    double a_amb = std::sqrt(cold.gamma * cold.r * tamb);
    res.flight_mach = flight / std::max(a_amb, 1.0);

    if (res.throttle_pct <= 0.0) {
        res.ok = true;
        res.running = false;
        res.mode = "OFF";
        res.status = "Throttle at 0% — engine off (advance throttle to start combustion).";
        res.rpm = 0.0;
        res.thrust_n = 0.0;
        res.thrust_lbf = 0.0;
        res.tit_k = tamb;
        res.egt_k = tamb;
        res.nozzle_area_mm2 = res.nozzle_manual ? nozzle_override_mm2 : kNozzleDryAreaMm2;

        double tt0 = tamb + (flight * flight) / (2.0 * cold.cp);
        double pt0 = pamb * std::pow(tt0 / tamb, cold.exp_g);

        auto add_off = [&](const std::string& id, const std::string& name, const std::string& grp, double z, bool rot) {
            res.stations.push_back(make_station(id, name, grp, z, rot, 0.0, tt0, tamb, pt0, pamb, 0.0, flight, res.flight_mach));
        };
        add_off("inlet_diffuser", "Inlet Diffuser", "diffuser", -230.2, false);
        add_off("igv", "IGV", "igv", -10.2, false);
        for (int i = 0; i < 5; ++i) {
            add_off("c" + std::to_string(i + 1) + "_rotor", "Comp R" + std::to_string(i + 1), "comp", kCompRotor[i].z_mm, true);
            add_off("c" + std::to_string(i + 1) + "_stator", "Stator " + std::to_string(i + 1), "comp", kCompStator[i].z_mm, false);
        }
        add_off("combustor", "Combustor", "comb", 333.3, false);
        for (int i = 0; i < 3; ++i) {
            add_off("t" + std::to_string(i + 1) + "_rotor", "Turb T" + std::to_string(i + 1), "turb", kTurbRotor[i].z_mm, true);
        }
        add_off("rear_diffuser", "Rear Diffuser", "rear_diff", 483.3, false);
        add_off("afterburner", "Afterburner", "ab", 661.8, false);
        add_off("nozzle", "Nozzle", "nozzle", 885.0, false);
        return res;
    }

    double idle_f = std::max(a.fuel_flow_idle_kg_s, 0.0);
    double full_f = std::max(a.fuel_flow_full_kg_s, idle_f);
    double main_fuel = idle_f + (res.throttle_pct / 100.0) * (full_f - idle_f);
    if (main_fuel <= 0.0) {
        res.ok = true;
        res.running = false;
        res.mode = "OFF";
        res.status = "Fuel flow is 0 kg/s — engine not sustaining combustion.";
        return res;
    }

    bool ab_lit = res.ab_ignition && (res.ab_throttle_pct > 0.0) && (a.ab_fuel_flow_full_kg_s > 0.0);
    double ab_fuel = ab_lit ? (res.ab_throttle_pct / 100.0) * a.ab_fuel_flow_full_kg_s : 0.0;
    if (res.nozzle_manual) {
        res.nozzle_area_mm2 = nozzle_override_mm2;
    } else {
        double ab_open_frac = ab_lit ? clamp_val(res.ab_throttle_pct / 100.0, 0.0, 1.0) : 0.0;
        res.nozzle_area_mm2 = kNozzleDryAreaMm2 + ab_open_frac * (kNozzleAbAreaMm2 - kNozzleDryAreaMm2);
    }

    double lo_rpm = 0.0, hi_rpm = 0.0;
    double lo_bal = 0.0;
    bool have_prev = false;
    bool bracketed = false;
    double prev_rpm = 0.0, prev_bal = 0.0;
    std::optional<MarchOut> best_fallback;
    double best_fallback_rpm = 0.0;
    double best_fallback_err = std::numeric_limits<double>::infinity();

    constexpr int kRpmSteps = 44;
    for (int i = 0; i <= kRpmSteps; ++i) {
        double rpm = 3000.0 + (62000.0 - 3000.0) * (static_cast<double>(i) / kRpmSteps);
        auto m = match_mass(rpm, res.vanes_deg, main_fuel, ab_fuel, ab_lit, res.ab_throttle_pct, a, nozzle_override_mm2, bleed_fraction, bleed_overboard, fuel_track);
        if (!m) continue;
        double bal = m->shaft_balance_w;
        double rel = std::abs(m->shaft_residual);
        if (rel < best_fallback_err) {
            best_fallback_err = rel;
            best_fallback = m;
            best_fallback_rpm = rpm;
        }
        // Constant fuel-air ratio can give two equilibria. The lower one is unstable:
        // below it the shaft loses speed, above it the shaft accelerates. Track-airflow
        // mode uses the stable equilibrium, where excess shaft power falls with RPM.
        bool accept_exact = !fuel_track || !have_prev || prev_bal >= 0.0;
        if (fuel_track && !have_prev) accept_exact = false;
        if (rel < 1.0e-4 && accept_exact) {
            lo_rpm = hi_rpm = rpm;
            best_fallback = m;
            best_fallback_rpm = rpm;
            bracketed = false;
            break;
        }
        bool rising = prev_bal <= 0.0 && bal >= 0.0 && !fuel_track;
        if (have_prev && (rising || (prev_bal >= 0.0 && bal <= 0.0))) {
            lo_rpm = prev_rpm; lo_bal = prev_bal;
            hi_rpm = rpm;
            bracketed = true;
            break;
        }
        prev_rpm = rpm;
        prev_bal = bal;
        have_prev = true;
    }

    std::optional<MarchOut> solved = best_fallback;
    double solved_rpm = best_fallback_rpm;

    if (bracketed) {
        for (int it = 0; it < 36; ++it) {
            double mid = 0.5 * (lo_rpm + hi_rpm);
            auto m = match_mass(mid, res.vanes_deg, main_fuel, ab_fuel, ab_lit, res.ab_throttle_pct, a, nozzle_override_mm2, bleed_fraction, bleed_overboard, fuel_track);
            if (!m) break;
            solved = m;
            solved_rpm = mid;
            double bal = m->shaft_balance_w;
            if (std::abs(m->shaft_residual) < 1.0e-5) break;
            if ((lo_bal <= 0.0 && bal <= 0.0) || (lo_bal >= 0.0 && bal >= 0.0)) {
                lo_rpm = mid; lo_bal = bal;
            } else {
                hi_rpm = mid;
            }
        }
    }

    if (solved && solved->ok && std::abs(solved->shaft_residual) > 0.02) {
        res.ok = false;
        res.running = false;
        res.mode = "NO SHAFT BALANCE";
        std::ostringstream ns;
        ns << "No steady-state shaft balance for this fuel and vane setting (closest shaft residual "
           << std::fixed << std::setprecision(1) << solved->shaft_residual * 100.0 << "%).";
        res.status = ns.str();
        return res;
    }

    if (!solved || !solved->ok) {
        res.ok = false;
        res.running = false;
        res.mode = "STALL / NO SOLUTION";
        res.status = "No steady-state shaft balance found for these vane angles and fuel settings.";
        return res;
    }

    if (solved->tit_k > 2050.0 || solved->egt_k > 2700.0) {
        res.ok = false;
        res.running = false;
        res.mode = "NONPHYSICAL TEMPERATURE";
        res.status = "The matched point exceeds a physical turbine-inlet or exhaust temperature, so it is not reported as a steady state.";
        return res;
    }

    res.ok = true;
    res.running = true;
    res.ab_lit = ab_lit;
    if (ab_lit) res.mode = "AFTERBURNER LIT";
    else if (res.ab_ignition) res.mode = "AB ARMED";
    else res.mode = "DRY";

    res.rpm = solved_rpm;
    res.thrust_n = solved->thrust_n;
    res.thrust_lbf = solved->thrust_n * 0.224808943;
    res.air_mass_flow_kg_s = solved->mass_flow;
    if (fuel_track) {
        main_fuel = solved->main_fuel;
        ab_fuel = solved->ab_fuel;
    }
    res.main_fuel_flow_kg_s = main_fuel;
    res.ab_fuel_flow_kg_s = ab_fuel;
    res.main_fuel_air_ratio = solved->main_far;
    res.ab_fuel_air_ratio = solved->ab_far;
    res.total_fuel_flow_kg_s = main_fuel + ab_fuel;
    res.tsfc_kg_nh = (res.thrust_n > 1.0) ? (res.total_fuel_flow_kg_s * 3600.0 / res.thrust_n) : 0.0;
    res.opr = solved->opr;
    res.epr = solved->epr;
    res.tit_k = solved->tit_k;
    res.egt_k = solved->egt_k;
    res.exit_mach = solved->exit_mach;
    res.exit_velocity_m_s = solved->exit_velocity_m_s;
    res.nozzle_area_mm2 = solved->nozzle_area_mm2;
    res.nozzle_choked = solved->nozzle_choked;
    res.compressor_power_w = solved->compressor_power_w;
    res.turbine_power_w = solved->turbine_power_w;
    res.bleed_mass_flow_kg_s = solved->bleed_mass;
    res.bleed_tt_k = solved->bleed_tt;
    res.bleed_pt_kpa = solved->bleed_pt / 1000.0;
    res.core_mass_flow_kg_s = solved->core_mass;
    res.mass_residual = solved->mass_residual;
    res.energy_residual = solved->energy_residual;
    res.shaft_residual = solved->shaft_residual;
    res.stations = std::move(solved->stations);
    res.warnings = std::move(solved->warnings);

    std::ostringstream st;
    st << std::fixed << std::setprecision(0)
       << "Converged steady-state (" << res.mode << ") at " << res.rpm << " RPM, "
       << std::setprecision(1) << res.thrust_n << " N thrust"
       << (res.nozzle_choked ? " (nozzle choked)." : " (nozzle unchoked).");
    res.status = st.str();
    return res;
}

SimResult solve_convergent(const SimInput& input) {
    SimResult primary = solve_once(input);
    if (!input.fuel_track_airflow || input.throttle_pct <= 0.0) return primary;

    // Dividing the idle fuel by full-throttle airflow gives a mixture too lean to
    // sustain static idle. Keep the requested ratio whenever it gives a balanced
    // solution; otherwise hold at least the throttle's original fuel flow.
    bool no_balance = primary.mode == "NO SHAFT BALANCE" || primary.mode == "STALL / NO SOLUTION";
    bool approximate = primary.ok && primary.running && std::abs(primary.shaft_residual) > 0.001;
    if (!no_balance && !approximate) return primary;

    struct Guard {
        bool previous = use_minimum_fuel;
        Guard() { use_minimum_fuel = true; }
        ~Guard() { use_minimum_fuel = previous; }
    } guard;
    SimResult fallback = solve_once(input);
    if (fallback.ok && fallback.running &&
        (no_balance || std::abs(fallback.shaft_residual) < std::abs(primary.shaft_residual))) {
        return fallback;
    }
    return primary;
}

SimResult solve(const SimInput& input) {
    SimResult res = solve_convergent(input);
    res.nozzle_cd = input.nozzle_cd;
    res.nozzle_exit_area_mm2 = res.nozzle_area_mm2;
    if (!input.nozzle_cd) return res;
    res.nozzle_expansion = "off";
    if (!res.ok || !res.running) return res;
    if (!res.nozzle_choked) {
        res.nozzle_expansion = "unchoked";
        return res;
    }

    // A choked throat isolates the upstream engine from the diverging section.
    auto it=std::find_if(res.stations.begin(),res.stations.end(),
                         [](const StationResult& st){return st.id=="nozzle";});
    if(it==res.stations.end()) return res;
    StationResult throat=*it;
    const Assumptions& a=input.assumptions;
    Gas hot(a.cp_hot_j_kgk,a.gamma_hot);
    const double g=hot.gamma;
    const double pt=throat.pt_kpa*1000.0;
    const double tt=throat.tt_k;
    const double pamb=std::max(a.ambient_pressure_pa,1000.0);
    constexpr double max_ratio=1.72;
    auto area_ratio=[g](double m) {
        return (1.0/m)*std::pow((2.0/(g+1.0))*(1.0+(g-1.0)*0.5*m*m),(g+1.0)/(2.0*(g-1.0)));
    };
    double m=std::sqrt(std::max(0.0,2.0/(g-1.0)*(std::pow(pt/pamb,(g-1.0)/g)-1.0)));
    m=std::max(1.0,m);
    double ratio=area_ratio(m);
    res.nozzle_expansion="ideal";
    if(ratio>max_ratio) {
        ratio=max_ratio;
        double lo=1.0,hi=std::max(2.0,m);
        for(int k=0;k<60;k++) {
            double mid=0.5*(lo+hi);
            if(area_ratio(mid)<ratio) lo=mid; else hi=mid;
        }
        m=0.5*(lo+hi);
        res.nozzle_expansion="underexpanded";
    }
    double temp_ratio=1.0/(1.0+(g-1.0)*0.5*m*m);
    double ts=tt*temp_ratio;
    double ps=pt*std::pow(temp_ratio,g/(g-1.0));
    if(res.nozzle_expansion=="ideal") ps=pamb;
    double v=m*std::sqrt(g*hot.r*ts);
    res.nozzle_exit_ratio=ratio;
    res.nozzle_exit_area_mm2=res.nozzle_area_mm2*ratio;
    double pressure_a=res.nozzle_exit_area_mm2*1.0e-6;
    res.thrust_n=throat.mass_flow_kg_s*v
        -res.air_mass_flow_kg_s*std::max(a.flight_speed_m_s,0.0)
        +(ps-pamb)*pressure_a;
    res.thrust_lbf=res.thrust_n*0.224808943;
    res.tsfc_kg_nh=res.thrust_n>1.0 ? res.total_fuel_flow_kg_s*3600.0/res.thrust_n : 0.0;
    res.exit_mach=m;
    res.exit_velocity_m_s=v;
    StationResult exit=throat;
    exit.id="nozzle_exit";exit.name="C-D exit";exit.z_mm=960.0;
    exit.ts_k=ts;exit.ts_c=ts-273.15;exit.ps_kpa=ps/1000.0;
    exit.velocity_m_s=v;exit.mach=m;
    res.stations.push_back(exit);
    std::ostringstream st;
    st<<std::fixed<<std::setprecision(0)
      <<"Converged steady-state ("<<res.mode<<") at "<<res.rpm<<" RPM, "
      <<std::setprecision(1)<<res.thrust_n<<" N thrust (nozzle choked, C-D "<<res.nozzle_expansion<<").";
    res.status=st.str();
    return res;
}

std::string result_to_json(const SimResult& r) {
    std::ostringstream o;
    o << std::fixed << std::setprecision(4);
    o << "{";
    o << "\"ok\":" << (r.ok ? "true" : "false") << ",";
    o << "\"running\":" << (r.running ? "true" : "false") << ",";
    o << "\"status\":\"" << json_escape(r.status) << "\",";
    o << "\"mode\":\"" << json_escape(r.mode) << "\",";
    o << "\"throttle_pct\":" << clean_num(r.throttle_pct) << ",";
    o << "\"vanes_deg\":[" << clean_num(r.vanes_deg[0]) << "," << clean_num(r.vanes_deg[1]) << ","
      << clean_num(r.vanes_deg[2]) << "," << clean_num(r.vanes_deg[3]) << "," << clean_num(r.vanes_deg[4]) << "],";
    o << "\"ab_ignition\":" << (r.ab_ignition ? "true" : "false") << ",";
    o << "\"ab_lit\":" << (r.ab_lit ? "true" : "false") << ",";
    o << "\"ab_throttle_pct\":" << clean_num(r.ab_throttle_pct) << ",";
    o << "\"rpm\":" << clean_num(r.rpm) << ",";
    o << "\"thrust_n\":" << clean_num(r.thrust_n) << ",";
    o << "\"thrust_lbf\":" << clean_num(r.thrust_lbf) << ",";
    o << "\"air_mass_flow_kg_s\":" << clean_num(r.air_mass_flow_kg_s) << ",";
    o << "\"fuel_mode\":\"" << (r.fuel_track_airflow ? "track" : "fixed") << "\",";
    o << "\"main_fuel_air_ratio\":" << std::setprecision(6) << clean_num(r.main_fuel_air_ratio) << ",";
    o << "\"ab_fuel_air_ratio\":" << clean_num(r.ab_fuel_air_ratio) << std::setprecision(4) << ",";
    o << "\"fuel_reference_airflow_kg_s\":" << r.fuel_reference_airflow_kg_s << ",";
    o << "\"main_fuel_flow_kg_s\":" << clean_num(r.main_fuel_flow_kg_s) << ",";
    o << "\"ab_fuel_flow_kg_s\":" << clean_num(r.ab_fuel_flow_kg_s) << ",";
    o << "\"total_fuel_flow_kg_s\":" << clean_num(r.total_fuel_flow_kg_s) << ",";
    o << "\"tsfc_kg_nh\":" << clean_num(r.tsfc_kg_nh) << ",";
    o << "\"opr\":" << clean_num(r.opr) << ",";
    o << "\"epr\":" << clean_num(r.epr) << ",";
    o << "\"tit_k\":" << clean_num(r.tit_k) << ",";
    o << "\"tit_c\":" << clean_num(r.tit_k - 273.15) << ",";
    o << "\"egt_k\":" << clean_num(r.egt_k) << ",";
    o << "\"egt_c\":" << clean_num(r.egt_k - 273.15) << ",";
    o << "\"exit_mach\":" << clean_num(r.exit_mach) << ",";
    o << "\"exit_velocity_m_s\":" << clean_num(r.exit_velocity_m_s) << ",";
    o << "\"flight_mach\":" << clean_num(r.flight_mach) << ",";
    o << "\"nozzle_area_mm2\":" << clean_num(r.nozzle_area_mm2) << ",";
    o << "\"nozzle_choked\":" << (r.nozzle_choked ? "true" : "false") << ",";
    o << "\"nozzle_type\":\"" << (r.nozzle_cd ? "cd" : "convergent") << "\",";
    o << "\"nozzle_exit_ratio\":" << clean_num(r.nozzle_exit_ratio) << ",";
    o << "\"nozzle_exit_area_mm2\":" << clean_num(r.nozzle_exit_area_mm2) << ",";
    o << "\"nozzle_expansion\":\"" << r.nozzle_expansion << "\",";
    o << "\"nozzle_manual\":" << (r.nozzle_manual ? "true" : "false") << ",";
    o << "\"compressor_power_kw\":" << clean_num(r.compressor_power_w / 1000.0) << ",";
    o << "\"bleed_fraction\":" << clean_num(r.bleed_fraction) << ",";
    o << "\"bleed_pct\":" << clean_num(r.bleed_fraction * 100.0) << ",";
    o << "\"bleed_mass_flow_kg_s\":" << clean_num(r.bleed_mass_flow_kg_s) << ",";
    o << "\"bleed_destination\":\"" << (r.bleed_overboard ? "overboard" : "return") << "\",";
    o << "\"bleed_tt_k\":" << clean_num(r.bleed_tt_k) << ",";
    o << "\"bleed_pt_kpa\":" << clean_num(r.bleed_pt_kpa) << ",";
    o << "\"core_mass_flow_kg_s\":" << clean_num(r.core_mass_flow_kg_s) << ",";
    o << "\"turbine_power_kw\":" << clean_num(r.turbine_power_w / 1000.0) << ",";
    o << std::scientific << std::setprecision(3);
    o << "\"residuals\":{\"mass\":" << clean_num(r.mass_residual)
      << ",\"energy\":" << clean_num(r.energy_residual)
      << ",\"shaft\":" << clean_num(r.shaft_residual) << "},";
    o << std::fixed << std::setprecision(3);
    o << "\"warnings\":[";
    for (size_t i = 0; i < r.warnings.size(); ++i) {
        if (i > 0) o << ",";
        o << "\"" << json_escape(r.warnings[i]) << "\"";
    }
    o << "],\"stations\":[";
    for (size_t i = 0; i < r.stations.size(); ++i) {
        const auto& s = r.stations[i];
        if (i > 0) o << ",";
        o << "{\"id\":\"" << json_escape(s.id) << "\","
          << "\"name\":\"" << json_escape(s.name) << "\","
          << "\"group\":\"" << json_escape(s.group) << "\","
          << "\"z_mm\":" << clean_num(s.z_mm) << ","
          << "\"rotating\":" << (s.rotating ? "true" : "false") << ","
          << "\"rpm\":" << clean_num(s.rpm) << ","
          << "\"tt_k\":" << clean_num(s.tt_k) << ","
          << "\"tt_c\":" << clean_num(s.tt_c) << ","
          << "\"ts_k\":" << clean_num(s.ts_k) << ","
          << "\"ts_c\":" << clean_num(s.ts_c) << ","
          << "\"pt_kpa\":" << clean_num(s.pt_kpa) << ","
          << "\"ps_kpa\":" << clean_num(s.ps_kpa) << ","
          << "\"mass_flow_kg_s\":" << clean_num(s.mass_flow_kg_s) << ","
          << "\"velocity_m_s\":" << clean_num(s.velocity_m_s) << ","
          << "\"mach\":" << clean_num(s.mach) << ","
          << "\"incidence_deg\":" << (s.has_incidence ? std::to_string(clean_num(s.incidence_deg)) : "null")
          << "}";
    }
    o << "]}";
    return o.str();
}

std::string spec_to_json() {
    Assumptions d;
    std::ostringstream o;
    o << std::fixed << std::setprecision(4);
    o << "{"
      << "\"engine_name\":\"Five-Stage Variable-Vane Turbojet (Revised Full Assembly)\","
      << "\"overall_length_mm\":1464.0,"
      << "\"z_range_mm\":[-578.99, 885.0],"
      << "\"geometry_notes\":["
      << "\"Front Inlet & Subsonic Diffuser (SR-71 style): Z = -578.99 to -20.2 mm (558.8 mm long), 15 deg spike, cowl lip R=138 mm, throat A=19,302 mm^2, diffuser exit A=25,435 mm^2.\","
      << "\"5-Stage Axial Compressor: Z = 36.0 to 301.2 mm, 5 rotors + 5 independent 24-vane variable stator rows (-20 to +20 deg), single 16 mm D-shaft.\","
      << "\"Annular Combustor: Z = 301.4 to 365.2 mm, A=11,404 mm^2 (no fuel hardware/injectors modeled in revised hot-side CAD).\","
      << "\"3-Stage Axial Turbine: Z = 365.4 to 469.4 mm, partial-span NGVs (inner R=66 mm) + 3 rotors on the same spool.\","
      << "\"Revised Rear Exhaust Diffuser: Z = 468.0 to 498.6 mm, gentle +4.7 deg expansion (R_in 89.5 -> 92.0 mm) with non-rotating centerbody fairing (A=24,467 mm^2).\","
      << "\"Lengthened Afterburner: Z = 498.6 to 825.0 mm (326.4 mm long), perforated liner R_in=85.5 mm (A=22,966 mm^2), two-ring V-gutter flameholder at Z=605-625 mm (33.5% blockage).\","
      << "\"Revised Variable Exhaust Nozzle: Z = 825.0 to 885.0 mm; Dry closed A8=13,685 mm^2 (R=66 mm), Afterburning open A8=19,113 mm^2 (R=78 mm, +39.7%).\""
      << "],"
      << "\"defaults\":{"
      << "\"ambient_temperature_k\":" << d.ambient_temperature_k << ","
      << "\"ambient_pressure_pa\":" << d.ambient_pressure_pa << ","
      << "\"flight_speed_m_s\":" << d.flight_speed_m_s << ","
      << "\"fuel_lhv_j_kg\":" << d.fuel_lhv_j_kg << ","
      << "\"fuel_flow_idle_kg_s\":" << d.fuel_flow_idle_kg_s << ","
      << "\"fuel_flow_full_kg_s\":" << d.fuel_flow_full_kg_s << ","
      << "\"ab_fuel_flow_full_kg_s\":" << d.ab_fuel_flow_full_kg_s << ","
      << "\"combustor_efficiency\":" << d.combustor_efficiency << ","
      << "\"ab_efficiency\":" << d.ab_efficiency << ","
      << "\"compressor_stage_efficiency\":" << d.compressor_stage_efficiency << ","
      << "\"turbine_stage_efficiency\":" << d.turbine_stage_efficiency << ","
      << "\"mechanical_efficiency\":" << d.mechanical_efficiency << ","
      << "\"nozzle_discharge_coefficient\":" << d.nozzle_discharge_coefficient << ","
      << "\"inlet_total_pressure_loss\":" << d.inlet_total_pressure_loss << ","
      << "\"combustor_total_pressure_loss\":" << d.combustor_total_pressure_loss << ","
      << "\"compressor_stator_pressure_loss\":" << d.compressor_stator_pressure_loss << ","
      << "\"turbine_ngv_pressure_loss\":" << d.turbine_ngv_pressure_loss << ","
      << "\"rear_diffuser_pressure_loss\":" << d.rear_diffuser_pressure_loss << ","
      << "\"afterburner_dry_pressure_loss\":" << d.afterburner_dry_pressure_loss << ","
      << "\"afterburner_lit_pressure_loss\":" << d.afterburner_lit_pressure_loss << ","
      << "\"cp_cold_j_kgk\":" << d.cp_cold_j_kgk << ","
      << "\"gamma_cold\":" << d.gamma_cold << ","
      << "\"cp_hot_j_kgk\":" << d.cp_hot_j_kgk << ","
      << "\"gamma_hot\":" << d.gamma_hot << ","
      << "\"igv_exit_angle_deg\":" << d.igv_exit_angle_deg << ","
      << "\"turbine_ngv_exit_angle_deg\":" << d.turbine_ngv_exit_angle_deg << ","
      << "\"incidence_half_efficiency_deg\":" << d.incidence_half_efficiency_deg << ","
      << "\"accessory_power_w\":" << d.accessory_power_w << ","
      << "\"positive_delta_swirl\":" << d.positive_delta_swirl
      << "}}";
    return o.str();
}

} // namespace turbojet
