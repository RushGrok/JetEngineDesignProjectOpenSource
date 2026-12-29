https://github.com/user-attachments/assets/12488df6-6e42-4c06-ac2b-3c680ed7420a

# Beethoven No. 8

Beethoven No. 8, made by Colton Sullivan. An open-source five-stage turbojet with variable stator vanes.

## View the 3D parts

You can look at the engine and each of its parts in 3D right here on GitHub. Click a link, and the model opens in GitHub's 3D viewer, where you can turn it with your mouse.

- [All the parts, one file each](Parts/) lists the whole engine first, then every part in order from the inlet at the front to the nozzle at the back.
- [The whole engine, assembled](Parts/000%20Full-Assembly.stl) is a lighter viewing copy of the full assembly.
- [Download all the parts as one zip](Hardware/assembly/current_engine_parts.zip) (26 MB).

**Planned improvements:** see [IMPROVEMENTS.txt](IMPROVEMENTS.txt) (blade roots and retaining plates, injectors built into the casing).

## Listen

[Play Beethoven, Symphony No. 8, first movement](https://rushgrok.github.io/JetEngineDesignProjectOpenSource/)

The recording is the public-domain Musopen performance of Symphony No. 8 in F major, Op. 93, I. Allegro vivace e con brio, from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ludwig_van_Beethoven_-_symphony_no._8_in_f_major,_op._93_-_i._allegro_vivace_e_con_brio.ogg). Browsers do not start sound until a visitor clicks. On that page, use **Play Symphony No. 8**, or click anywhere on the page.

## Current engine

The [current combined assembly](Hardware/assembly/turbojet_complete_assembly_fixed.stl) includes the inlet diffuser, the compressor with its fuel system and igniters, the hot end with afterburner fuel and igniters, the outside-tube bypass casing, and the rotating bypass sleeve in the open position. This revision fixed the remaining overlaps between the stator control rings and the bypass tubes, between the main combustor igniters and the bypass tubes, and between the peace-sign fuel mount and the turbine shaft and front bearing hub.

[Open the real STL of the current combined assembly](Hardware/assembly/turbojet_complete_assembly_fixed.stl)

Six external bypass tubes carry air from after compressor stage 4 to the return after the last turbine rotor. Turning the rotating sleeve by 15° closes the bypass inlets.

Details are in the [assembly notes](Hardware/assembly/README.md).

The exhaust nozzle is now a full-360-degree variable convergent-divergent (de Laval) nozzle, shown in the afterburner-open position. It replaces the earlier convergent 7-petal nozzle, which was only the bottom half of a cutaway. It mounts on the same flange at Z = 825 mm, converges to the throat at Z = 885 mm, and its divergent flaps open at a 12 degree half-angle to an exit at Z = 999.3 mm, with an exit area ratio A9/A8 of 1.72 for a Mach 2 design exit. The standalone nozzle is in [`Hardware/13_de_laval_nozzle/`](Hardware/13_de_laval_nozzle/).



## Parts

The current parts are split into separate files in [Parts/](Parts/), and all of them are in [current_engine_parts.zip](Hardware/assembly/current_engine_parts.zip) ([index](Hardware/assembly/current_engine_parts_index.md)). Labeled views name the major parts. The full list, with positions in inches and millimeters, is in [docs/PARTS.md](docs/PARTS.md).

![Side profile with the outer casing removed, parts labeled](docs/images/engine/labeled_side_nocasing.png)

Side profile, casing off.

![Three-quarter rear view with the outer casing removed, parts labeled](docs/images/engine/labeled_34_rear_nocasing.png)

Three-quarter rear view, casing off.

![Side profile with the outer casing on, outer parts labeled](docs/images/engine/labeled_side_casing.png)

Side profile, casing on.

Casing on:

| Three-quarter front | Side |
| --- | --- |
| ![Three-quarter front, casing on](docs/images/engine/view1_34_front.png) | ![Side profile, casing on](docs/images/engine/view2_side.png) |
| ![Three-quarter rear, casing on](docs/images/engine/view3_34_rear.png) | ![Top view, casing on](docs/images/engine/view4_top.png) |
| Three-quarter rear | Top |

Casing off:

| Three-quarter front | Side |
| --- | --- |
| ![Three-quarter front, casing off](docs/images/engine/view1_34_front_nocasing.png) | ![Side profile, casing off](docs/images/engine/view2_side_nocasing.png) |
| ![Three-quarter rear, casing off](docs/images/engine/view3_34_rear_nocasing.png) | ![Top view, casing off](docs/images/engine/view4_top_nocasing.png) |
| Three-quarter rear | Top |

## Full engine

[Open the real STL of the current combined assembly](Hardware/assembly/turbojet_complete_assembly_fixed.stl)

The full engine is the current combined assembly STL, from the inlet diffuser through the compressor, the combustor, the turbine, and the afterburner to the nozzle. Open the STL link to view it in GitHub.

## Combustor side

![Cutaway of the combustor side with the main fuel ring, peace-sign support, and TEB igniters](Hardware/cutaways/combustor_side_cutaway.png)

The combustor side is the aft end of the compression section, where the main fuel ring and the main combustor igniters sit, just ahead of the cut at Z = 365.3 mm.

The main fuel ring is at Z = 355 mm, on a centerline radius of 65 mm, with eight nozzles pointing downstream. It was first held only by its side feed. Three small saddle clamps were added and then rejected. The replacement is the peace-sign support: three thin crossbars, one straight up at 90° and two down and outward at 225° and 315°, so the ring is held without the rejected clamps. In the combined assembly the back of that support was opened around the turbine shaft and front bearing hub.

![Aft view of the peace-sign fuel ring support](Hardware/cutaways/combustor_fuel_support.png)

Ignition on this side uses two opposite bolt-in triethylborane injectors, matching the afterburner. They were first clocked 90° from the afterburner pair, at 60° and 240°. Those positions sat on the bypass tubes, so both igniters were later turned to 150° and 330°. The picture above shows the earlier 60° and 240° positions. The outlets point inward and downstream toward the fuel nozzle tips.

![Longitudinal section of the main combustor igniters, fuel ring, and nozzle tips](Hardware/cutaways/combustor_igniter_section.png)

## Hot side

![Cutaway of the hot side with the afterburner fuel rail, TEB igniter, flame holder, and perforated liner](Hardware/cutaways/hot_side_cutaway.png)

The hot side runs from the cut at Z = 365.3 mm through the turbine and the revised afterburner to the de Laval nozzle, whose throat is at Z = 885 mm and whose exit is at Z = 999.3 mm.

The afterburner fuel is twelve radial spray bars on an external manifold. Scaling the spray-bar station in NACA RM E55L12 to this engine put that station inside the turbine, so the bars were placed near the front of the afterburner instead, at Z = 505 mm. That is 100 mm upstream of the flame holder. The bars sit between the inlet struts, and the shell penetrations stay ahead of the perforated liner, which starts at Z = 590 mm.

![Longitudinal section of the afterburner spray bars, showing the scaled station inside the turbine](Hardware/cutaways/hot_side_spraybar_section.png)

Ignition is a triethylborane spray system. Two bolt-in injectors sit opposite each other at Z = 530 mm, 25 mm downstream of the spray bars and 75 mm upstream of the flame holder, so the igniter discharge meets the fuel spray before it reaches the V-gutter. The main combustor was then given the same two bolt-in triethylborane igniters.

![Longitudinal section of the afterburner igniters between the spray bars and the flame holder](Hardware/cutaways/hot_side_igniter_section.png)

The afterburner was lengthened and given a two-ring V-gutter flame holder and a perforated liner. In the current engine, the afterburner liner and the flame holder are both full 360-degree parts. The liner runs from Z = 590 mm to Z = 820 mm, with 918 holes of 3.0 mm on an 8.0 mm pitch, 11.0% open area, and a 5.0 mm gap to the casing. The notes describe that gap as a cooling and damping annulus, and the 11.0% open area matches the NACA figure used for the liner.

![Top cutaway of the revised hot side, showing the V-gutter flame holder and the perforated liner](Hardware/cutaways/hot_side_perforated_liner.png)

## Fuel

### Main combustor fuel

The main fuel ring sits behind the fifth compressor stage, at Z = 355 mm and a centerline radius of 65 mm. A side feed line and inlet fitting supply the 5 mm ring, and eight nozzles spaced 45° apart point downstream into the annular flow path.

The ring was first held only by its side feed line. Three small saddle clamps were then added and rejected. The replacement is a peace-sign support: three thin crossbars, one straight up at 90° and two down and outward at 225° and 315°. Two matching halves, one upstream and one downstream of the ring, hold it in semicircular grooves. Each crossbar is 1.6 mm thick, presenting a narrow edge to the flow. See the [fuel rail mount notes](Compressor/FUEL_RAIL_MOUNT_CHANGE.md).

![Main combustor fuel ring, nozzles, and peace-sign support](Compressor/peacesign_isometric.png)

In the current assembly, the back of this support is opened around the turbine shaft and front bearing hub, and clearance holes were cut through the casing for the fuel feeds.

### Afterburner fuel

A separate external manifold supplies twelve radial spray bars, 30° apart, near the front of the afterburner. Each bar has six 1.0 mm orifices facing downstream. The bars sit between the inlet struts at Z = 505 mm, 100 mm upstream of the flame holder.

The placement was compared with the radial spray bars in NACA RM E55L12. Scaling that report's distance to this engine put the spray bars inside the turbine, so they were placed near the front of the afterburner instead. See the [spray-bar notes](Hardware/fuel-ignition/afterburner_spraybars.txt).

![Afterburner radial spray bars and external fuel manifold](Hardware/fuel-ignition/afterburner_spraybars.png)

### Preliminary fuel proposal

The [preliminary fuel proposal](Hardware/today/fuel_system_proposal_page6.png) compared three fuel configurations inspired by the PW4062. It recommended building the electric-pump, single-ring configuration first as a bench prototype because it needed minimal custom machining and avoided rear power take-off fuel-seal risk. A staged dual-manifold configuration was proposed as a later step to improve fuel turndown across the variable stator range. That proposal assumed Jet-A or kerosene. The simulation uses Jet-A defaults.

## Ignition

The afterburner ignition is a triethylborane (TEB) spray system, chosen for that section and built as two bolt-in injectors on the casing. The main combustor uses the same two bolt-in TEB igniters, matching the afterburner.

Both the main combustor and the afterburner have two opposite bolt-in TEB igniter injectors. Each injector has an external feed fitting and a hollow stem that passes through the casing. A curved flange with four M3 bolts mounts it to the casing.

- **Main combustor:** The injectors are at Z = 351.5 mm. Their outlets point inward and downstream toward the main fuel nozzle tips. They were first placed at 60° and 240°, where they sat on the bypass tubes. Cutting clearance holes there would have opened the bypass, so in the current assembly both were turned to 150° and 330°, 30° away from the bypass tubes, while still reaching the combustor.
- **Afterburner:** The injectors are at Z = 530 mm, 25 mm downstream of the spray bars and midway between neighboring inlet struts. Their outlets point inward and upstream toward the fuel spray.

The main combustor igniters use the same bolt-in arrangement as the afterburner igniters. Their flanges are narrower, 23 mm instead of 26 mm, to give the lower flange more clearance to the bottom mounting foot.

![Main combustor TEB igniters in their original 60° and 240° positions](Hardware/fuel-ignition/main_combustor_igniters.png)

*The main combustor image above shows the igniters before they were moved to 150° and 330°. The close-ups in the [variable vane section](#variable-stator-vane-pitch) show the current positions.*

![Afterburner TEB igniters downstream of the spray bars](Hardware/fuel-ignition/afterburner_igniters.png)

The fuel and ignition hardware is a geometric concept. Fuel flow, mixing, and combustion of these parts have not been analyzed. See the [main combustor igniter notes](Hardware/fuel-ignition/main_combustor_igniters.txt) and [afterburner igniter notes](Hardware/fuel-ignition/afterburner_igniters.txt).

## Variable stator vane pitch

Each of the five compressor stages has a rotor followed by a row of 24 variable stator vanes. Each row has its own control. A side hand lever turns a 12-tooth pinion, which turns an external unison ring through an 8.5:1 gear ratio. The unison ring moves two-arm linkages connected to capstan drums on the vane spindles, so all 24 vanes in a row pivot together. The five rows can be set independently from −20° to +20° relative to the neutral CAD position.

Changing the vane angle changes the direction and swirl of the air leaving that stator row. This changes the incidence on the following compressor rotor, the flow turning, the stage work, and the flow capacity.

The compressor rotor blades, turbine rotor blades, inlet guide vanes, and turbine nozzle guide vanes are fixed pitch. The build video uses the name "variable-pitch blade control." In this model those controls are the stator vanes, not the rotor blades.

![Close-ups of the stator control rings, relocated main igniters, and relieved fuel mount](Hardware/assembly/assembly_fixed_closeups.png)

In the current assembly, the stage 4 and stage 5 stator control rings, linkage pins, and levers were left uncut. The bypass collectors and tubes were rerouted around them instead, and the reported overlap between the compressor and the bypass tubes is 0 mm³.

Build video: [Turbojet Engine with Variable-Pitch Blade Control](https://www.youtube.com/watch?v=ft06jlz_BXk)


## Turbine blades

![Turbine stage 1 rotor with 30 rooted blades](Hardware/turbine-blades/turbine_stage1_rotor.png)

The three turbine rotors use the rooted turbo-blade shape that was already on the compressor rotors. Each turbine rotor has 30 of those blades, spaced 12° apart, set into the disk. Stage 3 is mirrored along the engine axis and shifted aft so the blades clear the nozzle-guide trailing edges, and its radial size is reduced 1.5% so the swept tips clear the shroud.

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

![The curved dovetail root used on the turbine blades](Hardware/turbine-blades/blade_root_closeup.png)

The root is a curved dovetail. It follows the cambered root chord, with a waisted shank between the lower dovetail and the hub collar. A separate three-lobe fir-tree root was modeled for a stage 3 exhaust blade, but the blades on the three turbine rotors use this curved dovetail.

![The rooted turbo blade, showing the twist from root to tip](Hardware/turbine-blades/blade_isometric.png)

On that blade, the stagger from the engine axis is 12° at the root and 70° at the tip, a twist of 58°. The chord grows from 23.5 mm at the root to 45.0 mm at the tip.

## THE SIMULATION

[![The live simulator panel](SIMULATION/panel_live.png)](https://rushgrok.github.io/JetEngineDesignProjectOpenSource/simulation.html)

*The live simulator panel, before the engine is started. Click it to open the running simulation.*

[THE SIMULATION](https://rushgrok.github.io/JetEngineDesignProjectOpenSource/simulation.html) models the revised full engine, from the inlet diffuser through the five-stage compressor, combustor, three-stage turbine, rear diffuser, and afterburner to the variable exhaust nozzle. The browser panel controls the main throttle, each of the five stator rows, and the afterburner, and displays thrust, shaft speed, airflow, fuel flow, and temperature, pressure, and Mach number at each station.


The simulation ships with Denver atmospheric defaults and Jet-A fuel assumptions. It treats the turbine nozzle guides as full-span guides. The display CAD leaves the passage inside the 66 mm guide radius open; modeling that opening as an unguided bypass would stop the turbine from driving the compressor. The results are calculated estimates under the model's assumptions, not measured engine results. In the built-in test cases, the stationary dry and afterburning cases and the vane-angle cases converge. The case at 100% throttle with the afterburner lit at Mach 1.5 does not find a steady-state shaft balance.

### Run

Linux or macOS, with a C++17 compiler and `make`.

```bash
git clone https://github.com/RushGrok/JetEngineDesignProjectOpenSource.git
cd JetEngineDesignProjectOpenSource
make -C SIMULATION
SIMULATION/turbojet_sim
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). Use `--port 8766` to choose another port.

On a Mac you can also double-click `SIMULATION/Run Turbojet Sim.command`, which builds and starts the simulator.

Run the built-in test cases with:

```bash
make -C SIMULATION test
```

Stop the panel with Ctrl+C.

## Where it stands

- The revised afterburner has V-gutter flame holders and a perforated liner.
- The stage 4 and stage 5 rotors are different. That difference is noted for the next revision.
- An auxiliary power unit remains a planned addition.
- The engine was split by stage so detailed work fits the detail window.

Earlier packaging notes are in [NOTES.md](NOTES.md).

## Folders

| Folder | What is in it |
| --- | --- |
| [Hardware](Hardware/) | Whole-engine files, the [combined assembly](Hardware/assembly/), and [fuel and ignition details](Hardware/fuel-ignition/) |
| [Compressor](Compressor/) | Compression side, from the inlet to the cut at Z = 365.3 mm |
| [Combustion](Combustion/) | Revised hot side, from that cut through the nozzle |
| [SIMULATION](SIMULATION/) | C++17 station model, browser panel, and the earlier Python simulator |

## Run

The station simulator also runs in the browser on GitHub Pages:

[https://rushgrok.github.io/JetEngineDesignProjectOpenSource/simulation.html](https://rushgrok.github.io/JetEngineDesignProjectOpenSource/simulation.html)

GitHub Pages serves the same C++ model compiled to WebAssembly. The local C++ server is in `SIMULATION/`.

## License

MIT. See [LICENSE](LICENSE).
