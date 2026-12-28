# Notes, December 28, 2026

This package uses the media in Downloads from today. Files that were not in Downloads were left out.

## Folders

- `Hardware/` has the files that were already on the page, the simulator, and the other downloads from today.
- `Compressor/` has the compression side, `turbojet_front_section_without_hot_side.stl`.
- `Combustion/` has the revised hot side, including the V-gutter flame holder and the perforated liner.

## What changed

- The simulator moved from `SIMULATION/` to `Hardware/SIMULATION/`.
- Today's downloads were sorted into those three folders.
- The page now shows the revised afterburner views, and it records where the work stands.

## Where the work stands

- The revised afterburner uses V-gutter flame holders and a perforated liner.
- The simulation does not report thrust with the inputs it ships with. That still has to be fixed.
- After the fuel system is fixed, the next additions are air bleed-off and an auxiliary power unit.
- The engine was split into stage folders so detailed work can stay inside the detail window. That split is in the open pull request, and it is not on the main page.

## Later update

The main page now shows the combined assembly, the fuel and ignition details, and the variable stator vane controls. The C++ simulator replaced the earlier Python simulator, which did not report thrust with its default inputs.
