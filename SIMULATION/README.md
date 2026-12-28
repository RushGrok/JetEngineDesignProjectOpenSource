# Simulation

This folder sits at the repository root, beside `Hardware/`, `Compressor/`, and `Combustion/`.

The current model is the C++17 station solver in `sim_engine.cpp`. `panel.html` is the matching browser panel. The earlier Python simulator is still here as `turbojet_sim.py` with `panel_python.html`.

## Browser on GitHub Pages

GitHub Pages cannot run the C++ HTTP server. The same C++ solver is compiled to WebAssembly and served from `docs/`:

https://rushgrok.github.io/JetEngineDesignProjectOpenSource/simulation.html

The Pages panel loads `docs/turbojet_sim.js` and `docs/turbojet_sim.wasm`. Startup audio is the existing recording at `docs/audio/beethoven_symphony_no8_mvt1.mp3`. Browsers may block autoplay until a click.

Rebuild the Pages files after a solver change:

```bash
# Requires Emscripten (em++)
cd SIMULATION
make wasm
```

## C++ locally

Needs a C++17 compiler.

```bash
cd SIMULATION
make
./turbojet_sim
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). The server reads `panel.html` from this folder and the Beethoven first movement from `docs/audio/`.

```bash
./turbojet_sim --test
```

`--test` prints the station cases. 100% throttle with the afterburner lit at Mach 1.5 does not find a steady shaft balance; that case is reported as a failure and is a known limitation of the current model.

The panel has a Start Engine button under the afterburner control. It shows the start from zero throttle through fuel ignition, a solver search of the stator dials, spool-up, and afterburner to max thrust. The nozzle throat slider sits under that button. Leave it in AUTO to keep the dry 13,685 mm² and afterburner 19,113 mm² schedule. Moving the slider switches to MANUAL and sends that area to the solver.

## Python locally

Python 3.9 or newer. No extra packages.

```bash
python3 SIMULATION/turbojet_sim.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). On a Mac you can also double-click `SIMULATION/Run Turbojet Sim.command`, which builds and starts the C++ simulator.

```bash
python3 SIMULATION/turbojet_sim.py --self-test
```
