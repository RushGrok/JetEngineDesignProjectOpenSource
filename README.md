# Jet Engine Design Project

Open-source single-spool turbojet simulator with variable compressor stators. The panel shows a cutaway of the engine, a live thrust figure, station temperature, pressure, and rpm, and a dial for each variable blade row.

This is a real-time Brayton-cycle model for design exploration. It is not a certified engine deck and it does not reproduce a specific production engine.

## Run

Python 3.9 or newer. No extra packages.

```bash
python3 turbojet_sim.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765).

On a Mac you can also double-click `Run Turbojet Sim.command`.

Check the station march without the panel:

```bash
python3 turbojet_sim.py --self-test
```

Stop the panel with Ctrl+C in the terminal that started it.

## Panel

The engine lies horizontally. Air enters at the inlet on the left. Fuel and combustion are in the burner. Exhaust leaves through the turbine on the right.

- **Thrust** is the large figure at the top, in kilonewtons.
- **Stations** under the engine show temperature, pressure, and spool rpm.
- **IGV, Stator 1, Stator 2, Stator 3** set the variable blade angle. Drag a dial or use the scroll wheel. The green tick is the angle scheduled for the current rpm.
- **Throttle** sets the fuel schedule and the spool speed command.

Closing the stators reduces airflow and thrust. Opening them well past the schedule at low speed stalls a compressor stage.

## Model

Sea-level inlet, one spool, four compressor stages, a burner, and two turbine stages. Variable vanes change stage flow, pressure ratio, and efficiency. The spool speed lags toward the throttle command and drops if the turbine cannot cover the compressor work.

| | |
| --- | --- |
| Design spool speed | 12,500 rpm |
| Design airflow | 22 kg/s |
| Design overall pressure ratio | about 7.3 |
| Design thrust | about 17 kN |

## Layout

| File | Role |
| --- | --- |
| `turbojet_sim.py` | Cycle model and local panel server |
| `panel.html` | Instrument page |
| `engine.png` | Cutaway used by the panel |
| `Run Turbojet Sim.command` | Mac launcher |

## License

MIT. See [LICENSE](LICENSE).
