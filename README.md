# Jet Engine Design Project

Open-source station model of a five-stage variable-vane turbojet. The panel shows the cutaway, five compressor-stator dials, a fuel throttle, and a station table.

The geometry is a 3D-printable display model. This program does not contain measured cycle data. Thrust stays blank until the missing fuel, gas, loss, and angle inputs are entered. A solved point is labeled an estimate.

## Run

Python 3.9 or newer. No extra packages.

```bash
python3 turbojet_sim.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). The server does not open a browser unless you pass `--open`.

On a Mac you can also double-click `Run Turbojet Sim.command`.

Check the blank-input gate and the internal balance check:

```bash
python3 turbojet_sim.py --self-test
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
| `turbojet_sim.py` | Cycle model and local panel server |
| `panel.html` | Instrument page |
| `engine.png` | Cutaway used by the panel |
| `Run Turbojet Sim.command` | Mac launcher |

## License

MIT. See [LICENSE](LICENSE).
