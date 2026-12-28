#include "sim_engine.hpp"

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>

#include <algorithm>
#include <chrono>
#include <csignal>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

namespace {

volatile sig_atomic_t g_running = 1;
int g_server_fd = -1;

void handle_signal(int) {
    g_running = 0;
    if (g_server_fd >= 0) {
        shutdown(g_server_fd, SHUT_RDWR);
        close(g_server_fd);
        g_server_fd = -1;
    }
}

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

std::string read_file_all(const std::string& path) {
    std::ifstream ifs(path, std::ios::binary);
    if (!ifs) return "";
    std::ostringstream ss;
    ss << ifs.rdbuf();
    return ss.str();
}

void send_response(int fd, int code, const std::string& status_text,
                   const std::string& content_type, const std::string& body) {
    std::ostringstream hdr;
    hdr << "HTTP/1.1 " << code << " " << status_text << "\r\n"
        << "Content-Type: " << content_type << "\r\n"
        << "Content-Length: " << body.size() << "\r\n"
        << "Cache-Control: no-store\r\n"
        << "Access-Control-Allow-Origin: *\r\n"
        << "Access-Control-Allow-Headers: Content-Type\r\n"
        << "Access-Control-Allow-Methods: GET, POST, OPTIONS\r\n"
        << "Connection: close\r\n\r\n";
    std::string full = hdr.str() + body;
    size_t sent = 0;
    while (sent < full.size()) {
        ssize_t n = send(fd, full.data() + sent, full.size() - sent, MSG_NOSIGNAL);
        if (n <= 0) break;
        sent += static_cast<size_t>(n);
    }
}

void handle_client(int client_fd, const std::string& base_dir) {
    struct timeval tv{5, 0};
    setsockopt(client_fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

    std::string req;
    char buf[4096];
    size_t header_end = std::string::npos;
    size_t content_length = 0;

    while (req.size() < 256 * 1024) {
        ssize_t n = recv(client_fd, buf, sizeof(buf), 0);
        if (n <= 0) break;
        req.append(buf, static_cast<size_t>(n));
        if (header_end == std::string::npos) {
            header_end = req.find("\r\n\r\n");
            if (header_end != std::string::npos) {
                std::string headers = req.substr(0, header_end);
                std::string lower = headers;
                std::transform(lower.begin(), lower.end(), lower.begin(), ::tolower);
                size_t cl = lower.find("content-length:");
                if (cl != std::string::npos) {
                    content_length = static_cast<size_t>(std::strtoul(lower.c_str() + cl + 15, nullptr, 10));
                }
            }
        }
        if (header_end != std::string::npos && req.size() >= header_end + 4 + content_length) {
            break;
        }
    }

    if (req.empty()) {
        close(client_fd);
        return;
    }

    std::istringstream first_line(req.substr(0, req.find("\r\n")));
    std::string method, path;
    first_line >> method >> path;
    size_t qpos = path.find('?');
    if (qpos != std::string::npos) path = path.substr(0, qpos);

    std::string body = (header_end != std::string::npos) ? req.substr(header_end + 4) : "";

    if (method == "OPTIONS") {
        send_response(client_fd, 204, "No Content", "text/plain", "");
    } else if (method == "GET" && (path == "/" || path == "/index.html" || path == "/panel.html")) {
        std::string html = read_file_all(base_dir + "/panel.html");
        if (html.empty()) {
            send_response(client_fd, 404, "Not Found", "text/plain", "panel.html not found");
        } else {
            send_response(client_fd, 200, "OK", "text/html; charset=utf-8", html);
        }
    } else if (method == "GET" && path == "/api/spec") {
        send_response(client_fd, 200, "OK", "application/json; charset=utf-8", turbojet::spec_to_json());
    } else if (method == "POST" && path == "/api/sim") {
        auto in = parse_sim_input(body);
        auto res = turbojet::solve(in);
        send_response(client_fd, 200, "OK", "application/json; charset=utf-8", turbojet::result_to_json(res));
    } else if (method == "GET" && (path == "/audio/beethoven_symphony_no8_mvt1.mp3"
                                  || path == "/docs/audio/beethoven_symphony_no8_mvt1.mp3")) {
        std::string audio = read_file_all(base_dir + "/audio/beethoven_symphony_no8_mvt1.mp3");
        if (audio.empty()) {
            audio = read_file_all(base_dir + "/../docs/audio/beethoven_symphony_no8_mvt1.mp3");
        }
        if (audio.empty()) {
            send_response(client_fd, 404, "Not Found", "text/plain", "audio not found");
        } else {
            send_response(client_fd, 200, "OK", "audio/mpeg", audio);
        }
    } else if (method == "GET" && path == "/api/health") {
        send_response(client_fd, 200, "OK", "application/json", "{\"status\":\"ok\",\"engine\":\"cpp17\"}");
    } else {
        send_response(client_fd, 404, "Not Found", "application/json", "{\"error\":\"not found\"}");
    }

    close(client_fd);
}

int run_self_test() {
    std::cout << "=== C++17 Five-Stage Variable-Vane Turbojet Self-Test ===\n";
    struct Case {
        std::string label;
        double throttle;
        std::array<double, 5> vanes;
        bool ab_ign;
        double ab_thr;
        double flight_ms;
    };
    std::vector<Case> cases = {
        {"0% Throttle (OFF)",              0.0,   {0, 0, 0, 0, 0},       false, 0.0,   0.0},
        {"50% Throttle (Dry)",            50.0,   {0, 0, 0, 0, 0},       false, 0.0,   0.0},
        {"100% Throttle (Mil Dry)",      100.0,   {0, 0, 0, 0, 0},       false, 0.0,   0.0},
        {"100% + AB ARMED (0% AB fuel)", 100.0,   {0, 0, 0, 0, 0},       true,  0.0,   0.0},
        {"100% + AB LIT (100% AB)",      100.0,   {0, 0, 0, 0, 0},       true, 100.0,  0.0},
        {"100% Vanes -15 deg",           100.0,   {-15,-15,-15,-15,-15}, false, 0.0,   0.0},
        {"100% Vanes +15 deg",           100.0,   {15, 15, 15, 15, 15},  false, 0.0,   0.0},
        {"100% + AB @ Mach 1.5",         100.0,   {0, 0, 0, 0, 0},       true, 100.0, 501.0},
    };

    int failures = 0;
    std::cout << std::left << std::setw(31) << "Case"
              << std::right << std::setw(8) << "RPM"
              << std::setw(10) << "Air(kg/s)"
              << std::setw(8) << "OPR"
              << std::setw(9) << "T4(C)"
              << std::setw(9) << "EGT(C)"
              << std::setw(7) << "Mach"
              << std::setw(10) << "Thrust(N)"
              << std::setw(9) << "Time(ms)"
              << "  Mode\n";
    std::cout << std::string(115, '-') << "\n";

    for (const auto& c : cases) {
        turbojet::SimInput in;
        in.throttle_pct = c.throttle;
        in.vanes_deg = c.vanes;
        in.ab_ignition = c.ab_ign;
        in.ab_throttle_pct = c.ab_thr;
        in.assumptions.flight_speed_m_s = c.flight_ms;

        auto t0 = std::chrono::steady_clock::now();
        auto r = turbojet::solve(in);
        auto t1 = std::chrono::steady_clock::now();
        double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();

        if (!r.ok) {
            ++failures;
            std::cout << std::left << std::setw(31) << c.label << "  FAILED: " << r.status << "\n";
            continue;
        }
        std::cout << std::left << std::setw(31) << c.label
                  << std::right << std::fixed
                  << std::setw(8) << std::setprecision(0) << r.rpm
                  << std::setw(10) << std::setprecision(2) << r.air_mass_flow_kg_s
                  << std::setw(8) << std::setprecision(2) << r.opr
                  << std::setw(9) << std::setprecision(0) << (r.tit_k - 273.15)
                  << std::setw(9) << std::setprecision(0) << (r.egt_k - 273.15)
                  << std::setw(7) << std::setprecision(2) << r.exit_mach
                  << std::setw(10) << std::setprecision(1) << r.thrust_n
                  << std::setw(9) << std::setprecision(2) << ms
                  << "  " << r.mode << "\n";

        if (r.running) {
            if (std::abs(r.mass_residual) > 1e-3 || std::abs(r.energy_residual) > 1e-3 || std::abs(r.shaft_residual) > 1e-3) {
                std::cout << "  [WARN] Residuals: mass=" << r.mass_residual
                          << " energy=" << r.energy_residual
                          << " shaft=" << r.shaft_residual << "\n";
            }
        }
    }

    {
        turbojet::SimInput in;
        in.throttle_pct = 80.0;
        in.assumptions.flight_speed_m_s = 0.0;
        in.assumptions.accessory_power_w = 0.0;
        in.assumptions.igv_exit_angle_deg = 0.0;
        in.assumptions.inlet_total_pressure_loss = 0.0;
        in.assumptions.compressor_stator_pressure_loss = 0.0;
        in.assumptions.rear_diffuser_pressure_loss = 0.0;
        in.assumptions.incidence_half_efficiency_deg = 0.0;
        auto r = turbojet::solve(in);
        if (!r.ok || !r.running) {
            ++failures;
            std::cout << "Zero-value safety test FAILED: " << r.status << "\n";
        } else {
            std::cout << "Zero-value safety test PASSED (" << std::fixed << std::setprecision(1)
                      << r.thrust_n << " N at " << std::setprecision(0) << r.rpm << " RPM)\n";
        }
    }

    {
        turbojet::SimInput dry;
        dry.throttle_pct = 100.0;
        auto dry_r = turbojet::solve(dry);
        turbojet::SimInput ab;
        ab.throttle_pct = 100.0;
        ab.ab_ignition = true;
        ab.ab_throttle_pct = 100.0;
        auto ab_r = turbojet::solve(ab);
        turbojet::SimInput manual = ab;
        manual.nozzle_manual = true;
        manual.nozzle_area_mm2 = 11000.0;
        auto man_r = turbojet::solve(manual);
        bool auto_ok = dry_r.ok && std::abs(dry_r.nozzle_area_mm2 - 13685.0) < 0.1
            && ab_r.ok && std::abs(ab_r.nozzle_area_mm2 - 19113.0) < 0.1
            && !dry_r.nozzle_manual && !ab_r.nozzle_manual;
        bool manual_ok = man_r.nozzle_manual && std::abs(man_r.nozzle_area_mm2 - 11000.0) < 0.1;
        if (!auto_ok || !manual_ok) {
            ++failures;
            std::cout << "Nozzle area control test FAILED"
                      << " dryA=" << dry_r.nozzle_area_mm2
                      << " abA=" << ab_r.nozzle_area_mm2
                      << " manA=" << man_r.nozzle_area_mm2
                      << " man_ok=" << man_r.ok
                      << " man_status=" << man_r.status << "\n";
        } else {
            std::cout << "Nozzle area control test PASSED (auto dry "
                      << std::fixed << std::setprecision(0) << dry_r.nozzle_area_mm2
                      << " mm^2, auto AB " << ab_r.nozzle_area_mm2
                      << " mm^2, manual " << man_r.nozzle_area_mm2
                      << " mm^2, manual choked=" << (man_r.nozzle_choked ? "yes" : "no")
                      << ", manual exit Mach " << std::setprecision(2) << man_r.exit_mach
                      << ")\n";
        }
    }

    std::cout << (failures == 0 ? "ALL TESTS PASSED.\n" : "TESTS FAILED.\n");
    return failures == 0 ? 0 : 1;
}

} // namespace

int main(int argc, char** argv) {
    int port = 8765;
    bool test_mode = false;
    std::string base_dir = ".";

    if (argc > 0 && argv[0]) {
        std::string exe(argv[0]);
        size_t slash = exe.find_last_of('/');
        if (slash != std::string::npos) {
            base_dir = exe.substr(0, slash);
        }
    }

    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--test" || arg == "--cli") {
            test_mode = true;
        } else if (arg == "--port" && i + 1 < argc) {
            port = std::atoi(argv[++i]);
        } else if (arg == "--dir" && i + 1 < argc) {
            base_dir = argv[++i];
        }
    }

    if (test_mode) {
        return run_self_test();
    }

    std::signal(SIGINT, handle_signal);
    std::signal(SIGTERM, handle_signal);

    g_server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (g_server_fd < 0) {
        std::cerr << "Failed to create socket\n";
        return 1;
    }

    int opt = 1;
    setsockopt(g_server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    addr.sin_port = htons(static_cast<uint16_t>(port));

    if (bind(g_server_fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0) {
        std::cerr << "Failed to bind 127.0.0.1:" << port << "\n";
        close(g_server_fd);
        return 1;
    }

    if (listen(g_server_fd, 32) < 0) {
        std::cerr << "Failed to listen\n";
        close(g_server_fd);
        return 1;
    }

    std::cout << "Turbojet C++17 Simulator running at http://127.0.0.1:" << port << "/\n"
              << "Serving UI from: " << base_dir << "/panel.html\n"
              << "Press Ctrl+C to stop.\n" << std::flush;

    while (g_running) {
        sockaddr_in client_addr{};
        socklen_t client_len = sizeof(client_addr);
        int client_fd = accept(g_server_fd, reinterpret_cast<sockaddr*>(&client_addr), &client_len);
        if (client_fd < 0) {
            if (!g_running) break;
            continue;
        }
        std::thread(handle_client, client_fd, base_dir).detach();
    }

    if (g_server_fd >= 0) close(g_server_fd);
    return 0;
}
