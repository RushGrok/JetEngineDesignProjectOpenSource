# Jet Engine Design Project

![Beatoven No. 8](Hardware/images/beatoven_no8_banner.png)

Beatoven No. 8, made by Colton Sullivan. Open-source station model of this five-stage variable-vane turbojet. The panel shows the cutaway, five compressor-stator dials, a fuel throttle, and a station table.

The geometry is a 3D-printable display model. This program does not contain measured cycle data. Thrust stays blank until the missing fuel, gas, loss, and angle inputs are entered. A solved point is labeled an estimate.

## Run

Python 3.9 or newer. No extra packages.

```bash
python3 SIMULATION/turbojet_sim.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). The server does not open a browser unless you pass `--open`.

On a Mac you can also double-click `SIMULATION/Run Turbojet Sim.command`.

Check the blank-input gate and the internal balance check:

```bash
python3 SIMULATION/turbojet_sim.py --self-test
```

Stop the panel with Ctrl+C in the terminal that started it.

## Panel

The engine lies horizontally, inlet on the left. Air, fuel, combustion, and exhaust are drawn through the cutaway.

- **Thrust** is the large figure at the top, in newtons. It is an em dash until the required inputs are filled and a steady point is found.
- **Stations** list total and static temperature, total and static pressure, shaft speed, mass flow, and velocity.
- **Stators 1–5** set the five compressor stator rows from −20° to +20° relative to the CAD neutral.
- **Throttle** maps to main-combustor fuel flow. 0% is fuel off. The afterburner stays off.

## Model

One spool. Flow order: inlet guide vanes, inlet, five compressor stages, annular combustor, three turbine stages, afterburner, open variable nozzle. RPM is solved from shaft power balance and continuity. It is not a fixed design speed.

Required inputs that are not in the CAD include fuel heating value and fuel flow, component efficiencies and pressure losses, gas properties, the inlet-guide and turbine-nozzle exit angles, and the sign of a positive stator angle relative to shaft rotation.

## Layout

| File | Role |
| --- | --- |
| `SIMULATION/turbojet_sim.py` | Cycle model and local panel server |
| `SIMULATION/panel.html` | Instrument page |
| `SIMULATION/engine.png` | Cutaway used by the panel |
| `SIMULATION/Run Turbojet Sim.command` | Mac launcher |

## Hardware

CAD for the display model, in millimeters. These files are geometry only. They do not include measured temperatures, pressures, fuel flow, or thrust.

| Path | Contents |
| --- | --- |
| `Hardware/turbojet_five_stage_full_engine_parts/turbojet_five_stage_full_engine.stl` | Full engine mesh. Extent about X −117 to 127 mm, Y −117 to 165 mm, Z −20.2 to 604.2 mm. |
| `Hardware/turbojet_five_stage_closed.stl` | Full closed engine, 483,644 triangles. Extent X ±116.7 mm, Y −117 to 165 mm, Z −20.2 to 605.8 mm (626.0 mm overall). The nozzle petals are still open: inner radius about 72 mm, 144 mm exit. |
| `Hardware/turbojet_five_stage_full_engine_parts/parts/` | The same engine split into 1,802 separate STL bodies, named `part_####.stl`. |
| `Hardware/turbojet_five_stage_vane_control_front.stl` | Front half. 887,351 triangles. Extent X ±116.6 mm, Y −116.6 to 164.5 mm, Z −4.0 to 337.4 mm, from the inlet through the combustor shaft joint. |
| `Hardware/assembled_neutral_vbladecontrol.stl` | One compressor stator-control stage at the CAD neutral angle. Axial length 65.2 mm. |
| `Hardware/turbo_blade.stl` | Unscaled replacement compressor blade. Bounding size about 29 × 41 × 85 mm. |
| `Hardware/images/` | Rendered views of Beatoven No. 8. |

![Closed engine](Hardware/images/beatoven_no8_exterior.png)

![Top view](Hardware/images/beatoven_no8_top.png)

![Side cutaway](Hardware/images/beatoven_no8_side_cutaway.png)

![Compressor and turbine stages](Hardware/images/beatoven_no8_stages.png)

![Compressor rotor](Hardware/images/beatoven_no8_compressor.png)

![Variable stator vane control](Hardware/images/beatoven_no8_vane_control.png)

![Turbine rotor](Hardware/images/beatoven_no8_turbine.png)

![Exhaust nozzle](Hardware/images/beatoven_no8_exhaust.png)

![Made by Colton Sullivan](Hardware/images/beatoven_no8_stamp.png)

## License

MIT. See [LICENSE](LICENSE).
