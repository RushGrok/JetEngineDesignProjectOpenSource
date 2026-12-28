# Notes, December 28, 2026

Beatoven No. 8 is split into three top-level folders.

- `Hardware/` holds the files that were already in the repository, plus the simulator and today's other files.
- `Compressor/` holds the compression side, cut at Z = 365.3 mm.
- `Combustion/` holds the combustion side, the revised hot side from that same cut through the nozzle.

## What changed

- The simulator moved from `SIMULATION/` to `Hardware/SIMULATION/`. The run commands in the root README point at the new path.
- `Compressor/compression_side.stl` is the compression side after the fuel-system modification: a manifold ring, 8 nozzles, and a side feed line. The compression side from before that change is kept as `Hardware/today/compression_side_before_fuel_system.stl`.
- `Combustion/` has the revised afterburner hot side: the assembled mesh, the separate parts, and the renders.
- Each of those two sides has a low-detail copy, made by snapping vertices to a 6 mm grid, the same method used for the earlier whole-engine low-detail mesh.
- `Hardware/whole_engine_low_detail.stl` is that earlier low-detail whole engine. It matches the older engine length, ending near Z = 606 mm. It does not include the lengthened revised afterburner, which ends at Z = 885 mm.
- `Hardware/today/` keeps the other files from today: the open engine with the bottom casing closed and the shaft gears removed, the earlier hot-side split, and the fuel-system diagrams.

## Fuel system

The fuel-system modification arrived as `compressor_with_fuel_system.stl`. That file is the one in `Compressor/`.
