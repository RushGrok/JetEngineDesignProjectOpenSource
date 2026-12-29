#pragma once

#include <array>
#include <string>
#include <vector>

namespace turbojet {

struct Assumptions {
    // Denver standard atmosphere (5,280 ft / 1,609 m) defaults
    double ambient_temperature_k = 277.7;
    double ambient_pressure_pa = 83428.0;
    double flight_speed_m_s = 0.0;

    // Fuel & combustor (Jet-A defaults)
    double fuel_lhv_j_kg = 43000000.0;
    double fuel_flow_idle_kg_s = 0.020;
    double fuel_flow_full_kg_s = 0.038;
    double ab_fuel_flow_full_kg_s = 0.025;
    double combustor_efficiency = 0.96;
    double ab_efficiency = 0.88;

    // Component efficiencies
    double compressor_stage_efficiency = 0.82;
    double turbine_stage_efficiency = 0.85;
    double mechanical_efficiency = 0.98;
    double nozzle_discharge_coefficient = 0.97;

    // Total-pressure loss fractions
    double inlet_total_pressure_loss = 0.02;
    double combustor_total_pressure_loss = 0.05;
    double compressor_stator_pressure_loss = 0.02;
    double turbine_ngv_pressure_loss = 0.03;
    double rear_diffuser_pressure_loss = 0.02;
    double afterburner_dry_pressure_loss = 0.03;
    double afterburner_lit_pressure_loss = 0.06;

    // Gas properties
    double cp_cold_j_kgk = 1005.0;
    double gamma_cold = 1.40;
    double cp_hot_j_kgk = 1148.0;
    double gamma_hot = 1.33;

    // Angles & shaft
    double igv_exit_angle_deg = 0.0;
    double turbine_ngv_exit_angle_deg = 58.0;
    double incidence_half_efficiency_deg = 60.0;
    double accessory_power_w = 0.0;
    double positive_delta_swirl = 1.0;
};

// Inlet airflow at static full-throttle dry operation, Denver defaults, zero vanes and zero bleed.
constexpr double kFuelReferenceAirflow = 1.522803894038125; // kg/s

struct SimInput {
    double throttle_pct = 0.0;                 // 0..100
    std::array<double, 5> vanes_deg = {0, 0, 0, 0, 0}; // -20..+20
    bool ab_ignition = false;
    double ab_throttle_pct = 0.0;              // 0..100
    bool nozzle_manual = false;                // false keeps the dry/AB area schedule
    double nozzle_area_mm2 = 0.0;              // used only when nozzle_manual is true
    // Compressor bleed taken after the stage-2 stator exit. Fraction of the inlet core flow, 0..0.20.
    double bleed_fraction = 0.0;
    // false: bled air returns ahead of the afterburner (J58 style). true: bled air is dumped overboard.
    bool bleed_overboard = false;
    bool fuel_track_airflow = true; // false: fixed kg/s
    bool nozzle_cd = false;
    Assumptions assumptions;
};

struct StationResult {
    std::string id;
    std::string name;
    std::string group; // diffuser, igv, comp, comb, turb, rear_diff, ab, nozzle
    double z_mm = 0.0;
    bool rotating = false;
    double rpm = 0.0;
    double tt_k = 0.0;
    double tt_c = 0.0;
    double ts_k = 0.0;
    double ts_c = 0.0;
    double pt_kpa = 0.0;
    double ps_kpa = 0.0;
    double mass_flow_kg_s = 0.0;
    double velocity_m_s = 0.0;
    double mach = 0.0;
    bool has_incidence = false;
    double incidence_deg = 0.0;
};

struct SimResult {
    bool ok = false;
    bool running = false; // false at 0% throttle (off/windmilling)
    std::string status;
    std::string mode;     // "OFF", "DRY", "AB ARMED", "AFTERBURNER LIT"

    double throttle_pct = 0.0;
    std::array<double, 5> vanes_deg = {0, 0, 0, 0, 0};
    bool ab_ignition = false;
    bool ab_lit = false;
    double ab_throttle_pct = 0.0;

    double rpm = 0.0;
    double thrust_n = 0.0;
    double thrust_lbf = 0.0;
    double air_mass_flow_kg_s = 0.0;
    double main_fuel_flow_kg_s = 0.0;
    double ab_fuel_flow_kg_s = 0.0;
    double total_fuel_flow_kg_s = 0.0;
    double tsfc_kg_nh = 0.0;
    double opr = 1.0; // overall compressor pressure ratio
    double epr = 1.0; // engine pressure ratio
    double tit_k = 0.0;
    double egt_k = 0.0;
    double exit_mach = 0.0;
    double exit_velocity_m_s = 0.0;
    double flight_mach = 0.0;
    double nozzle_area_mm2 = 13685.0;
    bool nozzle_choked = false;
    bool nozzle_manual = false;
    bool nozzle_cd = false;
    double nozzle_exit_ratio = 1.0;
    double nozzle_exit_area_mm2 = 13685.0;
    std::string nozzle_expansion = "convergent";

    double compressor_power_w = 0.0;
    double turbine_power_w = 0.0;

    double bleed_fraction = 0.0;
    double bleed_mass_flow_kg_s = 0.0;
    bool bleed_overboard = false;
    double bleed_tt_k = 0.0;   // stage-2 stator exit total temperature of the bled air
    double bleed_pt_kpa = 0.0; // stage-2 stator exit total pressure of the bled air
    double core_mass_flow_kg_s = 0.0; // flow through stages 3-5 (inlet flow minus bleed)

    bool fuel_track_airflow = true;
    double fuel_reference_airflow_kg_s = kFuelReferenceAirflow;
    double fuel_ab_reference_airflow_kg_s = kFuelReferenceAirflow;
    double main_fuel_air_ratio = 0.0; // main fuel / combustor air
    double ab_fuel_air_ratio = 0.0;   // AB fuel / air entering the afterburner

    double mass_residual = 0.0;
    double energy_residual = 0.0;
    double shaft_residual = 0.0;

    std::vector<StationResult> stations;
    std::vector<std::string> warnings;
};

SimResult solve(const SimInput& input);
std::string result_to_json(const SimResult& r);
std::string spec_to_json();

} // namespace turbojet
