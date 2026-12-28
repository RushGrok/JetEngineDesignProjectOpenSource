# Notes, December 28, 2026

This package uses the media in Downloads from today. Files that were not in Downloads were left out.

## Folders

- `Hardware/` has the files that were already on the page and the other downloads from today.
- `Compressor/` has the compression side, `turbojet_front_section_without_hot_side.stl`.
- `Combustion/` has the revised hot side, including the V-gutter flame holder and the perforated liner.
- `SIMULATION/` has the C++17 station model, the browser panel, and the earlier Python simulator. It sits at the repository root, beside the hardware folders.

## What changed

- The simulator moved from `Hardware/SIMULATION/` to `SIMULATION/` at the repository root.
- The updated C++17 station model and panel were added in `SIMULATION/`.
- The earlier Python files stayed in that same folder. The Python panel is `panel_python.html`.
- GitHub Pages runs the C++ model in the browser from `docs/simulation.html`.
- Today's downloads were sorted into the hardware folders.
- The page now shows the revised afterburner views, and it records where the work stands.

## Where the work stands

- The revised afterburner uses V-gutter flame holders and a perforated liner.
- The C++ station model reports thrust at the Denver defaults once throttle is advanced.
- 100% throttle with the afterburner lit at Mach 1.5 does not find a steady shaft balance.
- After the fuel system is fixed, the next additions are air bleed-off and an auxiliary power unit.
- The engine was split into stage folders so detailed work can stay inside the detail window. That split is in the open pull request, and it is not on the main page.

## Later update

The main page now shows the combined assembly, the fuel and ignition details, and the variable stator vane controls. The C++ simulator replaced the earlier Python simulator, which did not report thrust with its default inputs.
