# Beatoven No. 8

![Beatoven No. 8](Hardware/images/beatoven_no8_banner.png)

Beatoven No. 8, made by Colton Sullivan. Open-source station model of this five-stage turbojet. The moving parts in the model are the five compressor stator rows: variable stator vanes, from −20° to +20° off the CAD neutral.

The build video uses the name “variable-pitch blade control.” In this model those controls are the stator vanes, not the rotor blades.

Build video: [Turbojet Engine with Variable-Pitch Blade Control](https://www.youtube.com/watch?v=ft06jlz_BXk)

![Side cutaway](Hardware/images/beatoven_no8_side_cutaway.png)

Side cutaway. Inlet on the left.

![Variable stator vane control](Hardware/images/beatoven_no8_vane_control.png)

Variable stator vane control at the CAD neutral, 0°.


## Folders

- `Hardware/` holds the whole-engine files, the rendered views, the simulator, and the other files from December 28.
- `Compressor/` is the compression side, cut at Z = 365.3 mm, with a low-detail copy.
- `Combustion/` is the combustion side, the revised hot side, from the cut at Z = 365.3 mm through the nozzle, with a low-detail copy.

What changed on December 28 is written in [NOTES.md](NOTES.md).

## Run

Python 3.9 or newer. No extra packages.

```bash
git clone https://github.com/RushGrok/JetEngineDesignProjectOpenSource.git
cd JetEngineDesignProjectOpenSource
python3 Hardware/SIMULATION/turbojet_sim.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). The server does not open a browser unless you pass `--open`.

On a Mac you can also double-click `Hardware/SIMULATION/Run Turbojet Sim.command`.

Check the blank-input gate:

```bash
python3 Hardware/SIMULATION/turbojet_sim.py --self-test
```

Stop the panel with Ctrl+C in the terminal that started it.

## Panel

![Simulator panel at 50% throttle](Hardware/SIMULATION/panel.png)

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
| `Hardware/SIMULATION/turbojet_sim.py` | Cycle model and local panel server |
| `Hardware/SIMULATION/panel.html` | Instrument page |
| `Hardware/SIMULATION/engine.png` | Cutaway used by the panel |
| `Hardware/SIMULATION/Run Turbojet Sim.command` | Mac launcher |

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

### Dimensions

- Full engine mesh: about X −117 to 127 mm, Y −117 to 165 mm, Z −20.2 to 604.2 mm.
- Closed engine: X ±116.7 mm, Y −117 to 165 mm, Z −20.2 to 605.8 mm, which is the 626.0 mm overall length. Nozzle inner radius about 72 mm, so the exit is still 144 mm.
- Front half: X ±116.6 mm, Y −116.6 to 164.5 mm, Z −4.0 to 337.4 mm. 887,351 triangles.
- One stator-control stage: axial length 65.2 mm.
- Unscaled compressor blade: about 29 × 41 × 85 mm.
- Parts archive: 1,802 STL files.

## License

MIT. See [LICENSE](LICENSE).
