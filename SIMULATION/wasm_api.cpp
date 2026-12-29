#include "sim_engine.hpp"

#include <array>
#include <cstdlib>
#include <sstream>
#include <string>

#ifdef __EMSCRIPTEN__
#include <emscripten/emscripten.h>
#else
#define EMSCRIPTEN_KEEPALIVE
#endif

namespace {

bool extract_number(const std::string& json, const std::string& key, double& out) {
    std::string pat = "\"" + key + "\"";
    size_t pos = json.find(pat);
    if (pos == std::string::npos) return false;
    pos = json.find(':', pos + pat.size());
    if (pos == std::string::npos) return false;
    ++pos;
    while (pos < json.size() && (json[pos] == ' ' || json[pos] == '\t' || json[pos] == '\n' || json[pos] == '\r')) ++pos;
    if (pos >= json.size()) return false;
    char* endptr = nullptr;
    double val = std::strtod(json.c_str() + pos, &endptr);
    if (endptr == json.c_str() + pos) return false;
    out = val;
    return true;
}

bool extract_bool(const std::string& json, const std::string& key, bool& out) {
    std::string pat = "\"" + key + "\"";
    size_t pos = json.find(pat);
    if (pos == std::string::npos) return false;
    pos = json.find(':', pos + pat.size());
    if (pos == std::string::npos) return false;
    ++pos;
    while (pos < json.size() && (json[pos] == ' ' || json[pos] == '\t' || json[pos] == '\n' || json[pos] == '\r')) ++pos;
    if (json.compare(pos, 4, "true") == 0) { out = true; return true; }
    if (json.compare(pos, 5, "false") == 0) { out = false; return true; }
    return false;
}

bool extract_string(const std::string& json, const std::string& key, std::string& out) {
    std::string pat = "\"" + key + "\"";
    size_t pos = json.find(pat);
    if (pos == std::string::npos) return false;
    pos = json.find(':', pos + pat.size());
    if (pos == std::string::npos) return false;
    pos = json.find('"', pos + 1);
    if (pos == std::string::npos) return false;
    size_t end = json.find('"', pos + 1);
    if (end == std::string::npos) return false;
    out = json.substr(pos + 1, end - pos - 1);
    return true;
}

bool extract_vanes(const std::string& json, std::array<double, 5>& out) {
    std::string pat = "\"vanes\"";
    size_t pos = json.find(pat);
    if (pos == std::string::npos) {
        pat = "\"vanes_deg\"";
        pos = json.find(pat);
    }
    if (pos == std::string::npos) return false;
    pos = json.find('[', pos);
    if (pos == std::string::npos) return false;
    size_t end = json.find(']', pos);
    if (end == std::string::npos) return false;
    std::string inner = json.substr(pos + 1, end - pos - 1);
    std::stringstream ss(inner);
    std::string item;
    int idx = 0;
    while (std::getline(ss, item, ',') && idx < 5) {
        char* endptr = nullptr;
        double v = std::strtod(item.c_str(), &endptr);
        if (endptr != item.c_str()) out[idx] = v;
        ++idx;
    }
    return idx > 0;
}

turbojet::SimInput parse_sim_input(const std::string& body) {
    turbojet::SimInput in;
    extract_number(body, "throttle_pct", in.throttle_pct);
    extract_number(body, "throttle", in.throttle_pct);
    extract_vanes(body, in.vanes_deg);
    extract_bool(body, "ab_ignition", in.ab_ignition);
    extract_number(body, "ab_throttle_pct", in.ab_throttle_pct);
    extract_number(body, "ab_throttle", in.ab_throttle_pct);
    extract_bool(body, "nozzle_manual", in.nozzle_manual);
    extract_number(body, "nozzle_area_mm2", in.nozzle_area_mm2);
    if (!extract_number(body, "bleed_fraction", in.bleed_fraction)) {
        double pct = 0.0;
        if (extract_number(body, "bleed_pct", pct)) in.bleed_fraction = pct / 100.0;
    }
    extract_bool(body, "bleed_overboard", in.bleed_overboard);
    std::string dest;
    if (extract_string(body, "bleed_destination", dest)) in.bleed_overboard = (dest == "overboard");

    std::string nozzle_type;
    if (extract_string(body, "nozzle_type", nozzle_type)) in.nozzle_cd = (nozzle_type == "cd");

    std::string fuel_mode;
    if (extract_string(body, "fuel_mode", fuel_mode)) in.fuel_track_airflow = (fuel_mode != "fixed");

    auto& a = in.assumptions;
    extract_number(body, "ambient_temperature_k", a.ambient_temperature_k);
    extract_number(body, "ambient_pressure_pa", a.ambient_pressure_pa);
    extract_number(body, "flight_speed_m_s", a.flight_speed_m_s);
    extract_number(body, "fuel_lhv_j_kg", a.fuel_lhv_j_kg);
    extract_number(body, "fuel_flow_idle_kg_s", a.fuel_flow_idle_kg_s);
    extract_number(body, "fuel_flow_full_kg_s", a.fuel_flow_full_kg_s);
    extract_number(body, "ab_fuel_flow_full_kg_s", a.ab_fuel_flow_full_kg_s);
    extract_number(body, "combustor_efficiency", a.combustor_efficiency);
    extract_number(body, "ab_efficiency", a.ab_efficiency);
    extract_number(body, "compressor_stage_efficiency", a.compressor_stage_efficiency);
    extract_number(body, "turbine_stage_efficiency", a.turbine_stage_efficiency);
    extract_number(body, "mechanical_efficiency", a.mechanical_efficiency);
    extract_number(body, "nozzle_discharge_coefficient", a.nozzle_discharge_coefficient);
    extract_number(body, "inlet_total_pressure_loss", a.inlet_total_pressure_loss);
    extract_number(body, "combustor_total_pressure_loss", a.combustor_total_pressure_loss);
    extract_number(body, "compressor_stator_pressure_loss", a.compressor_stator_pressure_loss);
    extract_number(body, "turbine_ngv_pressure_loss", a.turbine_ngv_pressure_loss);
    extract_number(body, "rear_diffuser_pressure_loss", a.rear_diffuser_pressure_loss);
    extract_number(body, "afterburner_dry_pressure_loss", a.afterburner_dry_pressure_loss);
    extract_number(body, "afterburner_lit_pressure_loss", a.afterburner_lit_pressure_loss);
    extract_number(body, "cp_cold_j_kgk", a.cp_cold_j_kgk);
    extract_number(body, "gamma_cold", a.gamma_cold);
    extract_number(body, "cp_hot_j_kgk", a.cp_hot_j_kgk);
    extract_number(body, "gamma_hot", a.gamma_hot);
    extract_number(body, "igv_exit_angle_deg", a.igv_exit_angle_deg);
    extract_number(body, "turbine_ngv_exit_angle_deg", a.turbine_ngv_exit_angle_deg);
    extract_number(body, "incidence_half_efficiency_deg", a.incidence_half_efficiency_deg);
    extract_number(body, "accessory_power_w", a.accessory_power_w);
    extract_number(body, "positive_delta_swirl", a.positive_delta_swirl);
    return in;
}

std::string g_solve_json;
std::string g_spec_json;

}  // namespace

extern "C" {

EMSCRIPTEN_KEEPALIVE
const char* sim_solve_json(const char* body) {
    const std::string input = body ? body : "";
    auto result = turbojet::solve(parse_sim_input(input));
    g_solve_json = turbojet::result_to_json(result);
    return g_solve_json.c_str();
}

EMSCRIPTEN_KEEPALIVE
const char* sim_spec_json() {
    g_spec_json = turbojet::spec_to_json();
    return g_spec_json.c_str();
}

}
