# Beatoven No. 8

![Beatoven No. 8](Hardware/images/beatoven_no8_banner.png)

Beatoven No. 8, made by Colton Sullivan. Open-source station model of this five-stage turbojet. The moving parts in the model are the five compressor stator rows: variable stator vanes, from −20° to +20° off the CAD neutral.

The banner print says “variable-pitch blade control.” The build video uses that same name. In this model those controls are the stator vanes, not the rotor blades.

Build video: [Turbojet Engine with Variable-Pitch Blade Control](https://www.youtube.com/watch?v=ft06jlz_BXk)

![Side cutaway](Hardware/images/beatoven_no8_side_cutaway.png)

Side cutaway. Inlet on the left.

![Variable stator vane control](Hardware/images/beatoven_no8_vane_control.png)

Variable stator vane control at the CAD neutral, 0°.

## Segments

Detailed work happens in one segment folder at a time. Each folder is that part of the current engine, cut from the full-engine mesh. The original files in `Hardware/` stay where they are, including both whole-engine STLs and the numbered bodies in `parts.zip`.

When a segment needs the rest of the engine for fit, use the low-detail copy, `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`. That file is 3,372,584 bytes and 67,450 triangles. The full-detail mesh it came from is 24,682,984 bytes and 493,658 triangles.

| Folder | Axial span | What is in it |
| --- | --- | --- |
| `Hardware/00_high_bypass_inlet_fan/` | Ahead of Z = −20.2 mm | New front segment. The fan geometry has not been built. |
| `Hardware/01_inlet/` | −20.2 to 34.8 mm | Inlet and inlet guide vanes |
| `Hardware/02_compressor_stage_1/` | 34.8 to 83.6 mm | Compressor stage 1 |
| `Hardware/03_compressor_stage_2/` | 83.6 to 141.6 mm | Compressor stage 2 |
| `Hardware/04_compressor_stage_3/` | 141.6 to 199.6 mm | Compressor stage 3 |
| `Hardware/05_compressor_stage_4/` | 199.6 to 257.6 mm | Compressor stage 4 |
| `Hardware/06_compressor_stage_5/` | 257.6 to 301.4 mm | Compressor stage 5 |
| `Hardware/07_combustor/` | 301.4 to 365.4 mm | Combustor |
| `Hardware/08_turbine_stage_1/` | 365.4 to 406.4 mm | Turbine stage 1 |
| `Hardware/09_turbine_stage_2/` | 406.4 to 438.4 mm | Turbine stage 2 |
| `Hardware/10_turbine_stage_3/` | 438.4 to 498.6 mm | Turbine stage 3, including the exhaust taper |
| `Hardware/11_afterburner/` | 498.6 to 544.8 mm | Afterburner |
| `Hardware/12_variable_nozzle/` | 544.8 mm to the mesh end | Open variable nozzle |
| `Hardware/whole_engine_low_detail/` | Whole current engine | Low-detail fit reference |

A triangle that crosses a station is clipped on that plane. Each segment README gives the join to its neighbors. Numbered bodies that sit entirely inside one span are named in that folder. Fifty-one bodies cross a cut, including the shaft and the long casings. Those stay in `parts.zip`, and the segment mesh still has the portion that falls inside the span.

The inlet cut is at Z = 34.8 mm, where the stage-1 rotor blades start, rather than at the compressor-casing start of Z = 36.0 mm. Compressor cuts after that are halfway between a stator and the next rotor. Stage 5 ends at the combustor casing, Z = 301.4 mm. Turbine stage 3 includes the exhaust taper back to the afterburner at Z = 498.6 mm. The full-engine mesh ends at Z = 604.2 mm, 1.6 mm short of the written nozzle tip at 605.8 mm.

## Run

Python 3.9 or newer. No extra packages.

```bash
git clone https://github.com/RushGrok/JetEngineDesignProjectOpenSource.git
cd JetEngineDesignProjectOpenSource
python3 SIMULATION/turbojet_sim.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). The server does not open a browser unless you pass `--open`.

On a Mac you can also double-click `SIMULATION/Run Turbojet Sim.command`.

Check the blank-input gate:

```bash
python3 SIMULATION/turbojet_sim.py --self-test
```

Stop the panel with Ctrl+C in the terminal that started it.

## Panel

![Simulator panel at 50% throttle](SIMULATION/panel.png)

The shot is at 50% throttle with all five stators at 0°. The defaults are already filled in, and the thrust figure is blank.

The engine lies horizontally, inlet on the left. Air, fuel, combustion, and exhaust are drawn through the cutaway.

The form opens with estimated defaults already filled in. The two fuel-flow numbers, the efficiencies, and the angles are not measured engine data. Optional limit fields stay blank. This design has no recorded RPM or temperature limits.

- **Throttle at 0%** turns fuel off. The thrust figure is an em dash. That is not a running engine.
- **Throttle above 0%** asks the mean-line for one shaft speed and one mass flow that satisfy mass, energy, and shaft power together. With these defaults that point is not found. Stators at −20°, −10°, 0°, +10°, and +20°, from just above 0% throttle through 100%, all leave the thrust figure blank.
- **Why the figure stays blank:** the turbine nozzle guides end at a radius of 66 mm. The mesh has no wall from the rotor hub up to that root, so the inner stream stays open and most of the gas misses the vanes. The turbine then does not pick up enough swirl to drive the five compressor stages. Shaft power does not balance, and thrust is withheld instead of printing a number that does not close.
- **When a point does close,** the large figure is thrust in newtons and the badge says ESTIMATE. Stations list total and static temperature, total and static pressure, shaft speed, mass flow, and velocity.
- **Stators 1–5** are the five compressor stator rows.
- **Afterburner** stays off.

## Model

One spool. Flow order: inlet guide vanes, inlet, five compressor stages, annular combustor, three turbine stages, afterburner, open variable nozzle. RPM is solved from shaft power balance and continuity. It is not a fixed design speed.

A compressor stator at the CAD neutral takes the swirl out, so its gas exit is axial. Each dial adds its angle to that exit. Rotor inlet and exit metal angles are not in the CAD. The stated camber, 8.5 percent of chord at the root and 3 percent at the tip, is converted as a circular arc and split around the chord angle. That conversion is an assumption.

The turbine nozzle guides run from radius 66 mm out to the casing and leave at the angle in the form, 58° with these defaults. The inner annulus is open. The stated guide loss is applied to the guided stream, and the two streams mix before each turbine rotor.

Required inputs that are not in the CAD include fuel heating value and fuel flow, component efficiencies and pressure losses, gas properties, the inlet-guide and turbine-nozzle exit angles, and the sign of a positive stator angle relative to shaft rotation.

## Layout

| File | Role |
| --- | --- |
| `SIMULATION/turbojet_sim.py` | Cycle model and local panel server |
| `SIMULATION/panel.html` | Instrument page |
| `SIMULATION/engine.png` | Cutaway used by the panel |
| `SIMULATION/Run Turbojet Sim.command` | Mac launcher |

## Gallery

<table>
<tr>
<td align="center"><img src="Hardware/images/beatoven_no8_exterior.png" width="220" alt="Closed engine"><br>Closed engine</td>
<td align="center"><img src="Hardware/images/beatoven_no8_top.png" width="220" alt="Top view"><br>Top view</td>
<td align="center"><img src="Hardware/images/beatoven_no8_stages.png" width="220" alt="Compressor and turbine stages"><br>Compressor and turbine stages</td>
</tr>
<tr>
<td align="center"><img src="Hardware/images/beatoven_no8_compressor.png" width="220" alt="Compressor rotor"><br>Compressor rotor</td>
<td align="center"><img src="Hardware/images/beatoven_no8_turbine.png" width="220" alt="Turbine rotor"><br>Turbine rotor</td>
<td align="center"><img src="Hardware/images/beatoven_no8_exhaust.png" width="220" alt="Exhaust nozzle"><br>Exhaust nozzle</td>
</tr>
<tr>
<td align="center" colspan="3"><img src="Hardware/images/beatoven_no8_stamp.png" width="220" alt="Made by Colton Sullivan"><br>Made by Colton Sullivan</td>
</tr>
</table>

## Hardware

CAD for the display model, in millimeters. These files are geometry only. They do not include measured temperatures, pressures, fuel flow, or thrust.

| Path | What it is for |
| --- | --- |
| `Hardware/turbojet_five_stage_full_engine_parts/turbojet_five_stage_full_engine.stl` | One mesh of the whole engine. Open this to view the assembly. |
| `Hardware/turbojet_five_stage_closed.stl` | Whole engine with the casing closed. The nozzle petals are still open. |
| `Hardware/turbojet_five_stage_full_engine_parts/parts.zip` | The same engine split into 1,802 bodies named `part_####.stl`, for printing parts separately. |
| `Hardware/turbojet_five_stage_vane_control_front.stl` | Front half, from the inlet through the combustor shaft joint. |
| `Hardware/assembled_neutral_vbladecontrol.stl` | One compressor stator-control stage at the CAD neutral angle. |
| `Hardware/turbo_blade.stl` | Unscaled replacement compressor blade. |
| `Hardware/images/` | Rendered views of Beatoven No. 8. |
| `Hardware/whole_engine_low_detail/` | Small copy of the whole engine for checking how a segment fits. |
| `Hardware/00_high_bypass_inlet_fan/` through `Hardware/12_variable_nozzle/` | One stage at a time. See Segments above. |

### Dimensions

- Full engine mesh: about X −117 to 127 mm, Y −117 to 165 mm, Z −20.2 to 604.2 mm.
- Closed engine: X ±116.7 mm, Y −117 to 165 mm, Z −20.2 to 605.8 mm, which is the 626.0 mm overall length. Nozzle inner radius about 72 mm, so the exit is still 144 mm.
- Front half: X ±116.6 mm, Y −116.6 to 164.5 mm, Z −4.0 to 337.4 mm. 887,351 triangles.
- One stator-control stage: axial length 65.2 mm.
- Unscaled compressor blade: about 29 × 41 × 85 mm.
- Parts archive: 1,802 STL files.

## License

MIT. See [LICENSE](LICENSE).
