#!/usr/bin/env python3
"""Single-spool turbojet with variable stator vanes.

Real-time Brayton station model for a desktop instrument panel.
It is an educational simulation, not a certified engine deck.

    python3 turbojet_sim.py
    python3 turbojet_sim.py --self-test
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# ISA sea-level inlet. One spool, four compressor stages, two turbine stages.
T_AMB = 288.15
P_AMB = 101_325.0
GAMMA_C = 1.40
GAMMA_H = 1.33
CP_C = 1004.5
CP_H = 1150.0
LHV = 43.0e6
ETA_B = 0.98
ETA_M = 0.99
N_DESIGN = 12_500.0
MDOT_DESIGN = 22.0
PR_DESIGN = (1.78, 1.70, 1.60, 1.50)
T4_MIN = 860.0
T4_MAX = 1_320.0
TIT_LIMIT = 1_380.0
VANE_MIN = -10.0
VANE_MAX = 45.0

STAGE_NAMES = ("Comp 1", "Comp 2", "Comp 3", "Comp 4")
DIAL_NAMES = ("IGV", "Stator 1", "Stator 2", "Stator 3")
STATION_ORDER = (
    "Inlet",
    "Comp 1",
    "Comp 2",
    "Comp 3",
    "Comp 4",
    "Burner",
    "Turb 1",
    "Turb 2",
    "Nozzle",
)


def clamp(value: float, low: float, high: float) -> float:
    return low if value < low else high if value > high else value


class Station:
    def __init__(self, name: str, temperature: float, pressure: float, rpm: float) -> None:
        self.name = name
        self.temperature = temperature
        self.pressure = pressure
        self.rpm = rpm


class Engine:
    """Steady-state station march with a lagged spool speed."""

    def __init__(self) -> None:
        self.throttle = 0.72
        self.vanes = [14.0, 14.0, 14.0, 14.0]
        self.rpm = 8_000.0
        self.stations: list[Station] = []
        self.mass_flow = 0.0
        self.fuel_flow = 0.0
        self.thrust = 0.0
        self.opr = 1.0
        self.epr = 1.0
        self.tit = T_AMB
        self.stall = False
        self.tit_limited = False
        self.flow_factors = [1.0, 1.0, 1.0, 1.0]
        self._build_idle_stations()

    def scheduled_angle(self, rpm: float | None = None) -> float:
        speed = clamp((self.rpm if rpm is None else rpm) / N_DESIGN, 0.0, 1.15)
        return 36.0 * (1.0 - min(speed, 1.0))

    def step(self, dt: float) -> None:
        self._march()
        commanded_rpm = N_DESIGN * (0.55 + 0.45 * self.throttle)
        if self._power_ratio < 1.0:
            commanded_rpm *= math.sqrt(max(self._power_ratio, 0.25))
        lag = 1.0 - math.exp(-max(dt, 0.0) / 0.65)
        self.rpm = clamp(self.rpm + (commanded_rpm - self.rpm) * lag, 4_500.0, 14_200.0)
        self._march()

    def _speed_factor(self, speed: float) -> float:
        deficit = max(0.0, 1.0 - speed)
        return clamp(1.0 - 1.6 * deficit * deficit, 0.20, 1.08)

    def _march(self) -> None:
        speed = clamp(self.rpm / N_DESIGN, 0.30, 1.12)
        schedule = self.scheduled_angle()
        work = self._speed_factor(speed)
        temperature = T_AMB
        pressure = P_AMB
        stalls: list[bool] = []
        flows: list[float] = []
        stations = [Station("Inlet", temperature, pressure, self.rpm)]

        for index, design_ratio in enumerate(PR_DESIGN):
            angle = self.vanes[index]
            error = angle - schedule
            too_open = max(0.0, schedule - angle - 4.0)
            too_closed = max(0.0, angle - schedule - 10.0)
            efficiency = 0.88 * math.exp(-((error / 28.0) ** 2))
            efficiency *= 0.86 + 0.14 * min(speed, 1.0)
            efficiency *= math.exp(-(too_open ** 2) / 280.0)
            efficiency *= math.exp(-(too_closed ** 2) / 700.0)
            efficiency = clamp(efficiency, 0.45, 0.93)
            flow = math.cos(math.radians(clamp(angle, VANE_MIN, VANE_MAX) * 0.70))
            flow *= 0.30 + 0.70 * work
            flow *= math.exp(-too_open / 20.0) * (1.0 - 0.012 * too_closed)
            flow = clamp(flow, 0.15, 1.25)
            ratio = 1.0 + (design_ratio - 1.0) * work
            ratio *= math.exp(-too_open / 18.0) * (1.0 - 0.008 * too_closed)
            ratio = clamp(ratio, 1.03, design_ratio * 1.15)
            exponent = ((GAMMA_C - 1.0) / GAMMA_C) / efficiency
            temperature *= ratio ** exponent
            pressure *= ratio
            flows.append(flow)
            stalls.append(too_open > 8.0)
            stations.append(Station(STAGE_NAMES[index], temperature, pressure, self.rpm))

        self.flow_factors = flows
        self.stall = any(stalls)
        compressor_exit_t = temperature
        compressor_exit_p = pressure
        mass_flow = MDOT_DESIGN * min(flows)
        self.mass_flow = mass_flow
        self.opr = compressor_exit_p / P_AMB

        commanded_tit = T4_MIN + self.throttle * (T4_MAX - T4_MIN)
        if commanded_tit <= compressor_exit_t + 5.0:
            fuel_ratio = 0.0
            turbine_inlet = compressor_exit_t
        else:
            fuel_ratio = CP_H * (commanded_tit - compressor_exit_t) / (ETA_B * LHV)
            fuel_ratio = clamp(fuel_ratio, 0.0, 0.040)
            turbine_inlet = compressor_exit_t + ETA_B * fuel_ratio * LHV / CP_H
        self.tit_limited = turbine_inlet >= TIT_LIMIT - 1.0
        turbine_inlet = min(turbine_inlet, TIT_LIMIT)
        self.tit = turbine_inlet
        self.fuel_flow = fuel_ratio * mass_flow
        burner_pressure = compressor_exit_p * 0.95
        stations.append(Station("Burner", turbine_inlet, burner_pressure, self.rpm))

        compressor_power = mass_flow * CP_C * max(0.0, compressor_exit_t - T_AMB)
        exit_mass = max(mass_flow * (1.0 + fuel_ratio), 1e-6)
        needed_drop = compressor_power / (exit_mass * CP_H * ETA_M)
        turbine_efficiency = clamp(0.90 * (0.88 + 0.12 * min(speed, 1.0)), 0.70, 0.92)
        nozzle_floor = P_AMB * 1.35
        max_turbine_ratio = max(1.08, burner_pressure / nozzle_floor)
        heat_exponent = ((GAMMA_H - 1.0) / GAMMA_H) * turbine_efficiency
        max_drop = turbine_inlet * (1.0 - max_turbine_ratio ** (-heat_exponent))
        max_drop = max(30.0, max_drop)
        used_drop = min(needed_drop, max_drop * 0.92)
        self._power_ratio = max_drop / max(needed_drop, 1.0)

        turbine_exit_t = max(500.0, turbine_inlet - used_drop)
        temperature_ratio = clamp(turbine_exit_t / max(turbine_inlet, 1.0), 0.55, 0.995)
        pressure_exponent = GAMMA_H / ((GAMMA_H - 1.0) * turbine_efficiency)
        turbine_ratio = temperature_ratio ** (-pressure_exponent)
        turbine_exit_p = burner_pressure / max(turbine_ratio, 1.01)

        stations.append(
            Station("Turb 1", turbine_inlet - used_drop * 0.58, burner_pressure / (turbine_ratio ** 0.58), self.rpm)
        )
        stations.append(Station("Turb 2", turbine_exit_t, turbine_exit_p, self.rpm))

        nozzle_ratio = max(1.001, turbine_exit_p / P_AMB)
        critical = ((GAMMA_H + 1.0) / 2.0) ** (GAMMA_H / (GAMMA_H - 1.0))
        gas_r = CP_H * (GAMMA_H - 1.0) / GAMMA_H
        if nozzle_ratio >= critical:
            exit_static_t = turbine_exit_t * (2.0 / (GAMMA_H + 1.0))
            exit_pressure = turbine_exit_p / critical
            exit_velocity = math.sqrt(max(1.0, GAMMA_H * gas_r * exit_static_t))
            exit_area = exit_mass * gas_r * exit_static_t / max(exit_pressure * exit_velocity, 1.0)
            thrust = exit_mass * exit_velocity + (exit_pressure - P_AMB) * exit_area
            nozzle_t = exit_static_t
            nozzle_p = exit_pressure
        else:
            nozzle_t = turbine_exit_t / nozzle_ratio ** ((GAMMA_H - 1.0) / GAMMA_H)
            exit_velocity = math.sqrt(max(0.0, 2.0 * CP_H * (turbine_exit_t - nozzle_t)))
            thrust = exit_mass * exit_velocity
            nozzle_p = P_AMB
        stations.append(Station("Nozzle", nozzle_t, nozzle_p, self.rpm))
        self.thrust = max(0.0, thrust)
        self.epr = turbine_exit_p / P_AMB
        self.stations = stations

    def _build_idle_stations(self) -> None:
        self.stations = [Station(name, T_AMB, P_AMB, self.rpm) for name in STATION_ORDER]


def settle(engine: Engine, throttle: float, vane: float, steps: int = 240) -> Engine:
    engine.throttle = throttle
    engine.vanes = [vane, vane, vane, vane]
    for _ in range(steps):
        engine.step(0.05)
    return engine


def self_test() -> None:
    design = settle(Engine(), 1.0, 0.0)
    closed = settle(Engine(), 1.0, 40.0)
    opened = settle(Engine(), 0.35, -8.0)

    def show(label: str, engine: Engine) -> None:
        print(f"\n{label}")
        print(f"  rpm {engine.rpm:7.0f}  thrust {engine.thrust/1000:6.2f} kN  "
              f"OPR {engine.opr:5.2f}  fuel {engine.fuel_flow:5.3f} kg/s  "
              f"stall {engine.stall}")
        for station in engine.stations:
            print(f"  {station.name:8}  {station.temperature - 273.15:7.1f} C  "
                  f"{station.pressure / 1000:7.1f} kPa  {station.rpm:7.0f} rpm")

    show("design vanes, full throttle", design)
    show("vanes 40 deg closed, full throttle", closed)
    show("vanes open at part throttle", opened)

    burner = next(station for station in design.stations if station.name == "Burner")
    comp4 = next(station for station in design.stations if station.name == "Comp 4")
    inlet = design.stations[0]
    if comp4.pressure <= inlet.pressure * 4.0:
        raise SystemExit(f"compressor pressure ratio too low: {design.opr:.2f}")
    if burner.temperature <= comp4.temperature:
        raise SystemExit("burner did not raise temperature")
    if design.rpm < 11_000:
        raise SystemExit(f"spool did not reach design speed: {design.rpm:.0f}")
    if design.stall:
        raise SystemExit("design vane schedule should not be in stall")
    if design.thrust < 8_000:
        raise SystemExit(f"design thrust too low: {design.thrust:.0f}")
    if closed.mass_flow >= design.mass_flow * 0.85:
        raise SystemExit("closing the vanes did not cut airflow")
    if not opened.stall:
        raise SystemExit("opening the vanes at low speed should stall a stage")
    print("\nself-test passed")


class SimServer:
    def __init__(self) -> None:
        self.engine = Engine()
        self.lock = threading.Lock()
        self.running = True

    def snapshot(self) -> dict:
        with self.lock:
            engine = self.engine
            return {
                "throttle": engine.throttle,
                "vanes": list(engine.vanes),
                "schedule": engine.scheduled_angle(),
                "rpm": engine.rpm,
                "thrust_kn": engine.thrust / 1000.0,
                "opr": engine.opr,
                "epr": engine.epr,
                "air": engine.mass_flow,
                "fuel": engine.fuel_flow,
                "tit_c": engine.tit - 273.15,
                "stall": engine.stall,
                "tit_limited": engine.tit_limited,
                "stations": [
                    {
                        "name": station.name,
                        "t_c": station.temperature - 273.15,
                        "p_kpa": station.pressure / 1000.0,
                        "rpm": station.rpm,
                    }
                    for station in engine.stations
                ],
            }

    def apply(self, payload: dict) -> None:
        with self.lock:
            if "throttle" in payload:
                self.engine.throttle = clamp(float(payload["throttle"]), 0.0, 1.0)
            vanes = payload.get("vanes")
            if isinstance(vanes, list) and len(vanes) == 4:
                self.engine.vanes = [clamp(float(value), VANE_MIN, VANE_MAX) for value in vanes]

    def loop(self) -> None:
        last = time.perf_counter()
        while self.running:
            now = time.perf_counter()
            dt = min(0.1, now - last)
            last = now
            with self.lock:
                self.engine.step(dt)
            time.sleep(0.03)


def serve() -> None:
    sim = SimServer()
    page = Path(__file__).with_name("panel.html")
    thread = threading.Thread(target=sim.loop, daemon=True)
    thread.start()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/state":
                body = json.dumps(sim.snapshot()).encode()
                self._send(200, "application/json", body)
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
    url = "http://127.0.0.1:8765"
    print(f"Turbojet panel: {url}")
    print("Ctrl+C closes it.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        sim.running = False
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Turbojet variable-blade simulator")
    parser.add_argument("--self-test", action="store_true", help="print a station check and exit")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    serve()


if __name__ == "__main__":
    main()


