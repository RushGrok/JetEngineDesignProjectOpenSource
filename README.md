[![Beethoven No. 8, with the new engine and Play Symphony No. 8](media/beethoven_no8_main.png)](https://github.com/RushGrok/JetEngineDesignProjectOpenSource/blob/main/media/beethoven_no8_full.mp4)

# Beethoven No. 8


## Listen

[Play Beethoven, Symphony No. 8, first movement](https://rushgrok.github.io/JetEngineDesignProjectOpenSource/)

The recording is the public-domain Musopen performance of Symphony No. 8 in F major, Op. 93, I. Allegro vivace e con brio, from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ludwig_van_Beethoven_-_symphony_no._8_in_f_major,_op._93_-_i._allegro_vivace_e_con_brio.ogg). Browsers do not start sound until a visitor clicks. On that page, use **Play Symphony No. 8**, or click anywhere on the page.

![Beethoven No. 8](Hardware/images/beethoven_no8_banner.png)

Beethoven No. 8, made by Colton Sullivan. An open-source five-stage turbojet with variable stator vanes.

The build video uses the name "variable-pitch blade control." In this model those controls are the stator vanes, not the rotor blades.

Build video: [Turbojet Engine with Variable-Pitch Blade Control](https://www.youtube.com/watch?v=ft06jlz_BXk)

## Today

The engine is packaged in three folders: [Hardware](Hardware/), [Compressor](Compressor/), and [Combustion](Combustion/).

<table>
<tr>
<td align="center" width="50%"><img src="Combustion/renders/02_assembled_top_cutaway.png" alt="Revised hot side, top cutaway"><br><b>Perforated liner</b><br>Top cutaway of the revised hot side. The gold liner is the perforated wall.</td>
<td align="center" width="50%"><img src="Combustion/renders/04_flame_holder_iso.png" alt="V-gutter flame holder and centerbody"><br><b>V-gutter flame holder</b><br>The flame holder and centerbody, seen from upstream.</td>
</tr>
<tr>
<td align="center"><img src="Combustion/renders/03_flame_holder_end_view.png" alt="Flame holder end view"><br><b>Flame holder, end view</b><br>Looking upstream at the V-gutters.</td>
<td align="center"><img src="Combustion/renders/01_assembled_side.png" alt="Revised hot side, side view"><br><b>Revised hot side</b><br>Side view, with the afterburning nozzle open.</td>
</tr>
</table>

### Where it stands

- The revised afterburner has V-gutter flame holders and perforated sides.
- The simulation does not report thrust with the inputs it ships with. We have to come back and fix that.
- After the fuel system is fixed, the next additions are air bleed-off and an auxiliary power unit.
- The engine was split by stage so detailed work fits the detail window.

Notes on this packaging are in [NOTES.md](NOTES.md).

## Folders

| Folder | What is in it |
| --- | --- |
| [`Hardware/`](Hardware/) | Whole-engine files, renders, the simulator, and the other downloads from today |
| [`Compressor/`](Compressor/) | Compression side, from the inlet to the cut at Z = 365.3 mm |
| [`Combustion/`](Combustion/) | Revised hot side, from that cut through the nozzle |

## Run

Python 3.9 or newer. No extra packages.

```bash
git clone https://github.com/RushGrok/JetEngineDesignProjectOpenSource.git
cd JetEngineDesignProjectOpenSource
python3 Hardware/SIMULATION/turbojet_sim.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765). The server does not open a browser unless you pass `--open`.

On a Mac you can also double-click `Hardware/SIMULATION/Run Turbojet Sim.command`.

```bash
python3 Hardware/SIMULATION/turbojet_sim.py --self-test
```

Stop the panel with Ctrl+C.

## Simulation

![Simulator panel at 50% throttle](Hardware/SIMULATION/panel.png)

The shot is at 50% throttle with all five stators at 0°. The defaults are filled in, and the thrust figure is blank.

The simulation does not currently find a steady point for these defaults. The turbine nozzle guides end at a radius of 66 mm, the inner stream stays open, and shaft power does not balance, so thrust is withheld. This is unfinished and still needs a fix.

## Gallery

<table>
<tr>
<td align="center"><img src="Hardware/images/beethoven_no8_exterior.png" width="220" alt="Closed engine"><br>Closed engine</td>
<td align="center"><img src="Hardware/images/beethoven_no8_top.png" width="220" alt="Top view"><br>Top view</td>
<td align="center"><img src="Hardware/images/beethoven_no8_stages.png" width="220" alt="Compressor and turbine stages"><br>Compressor and turbine stages</td>
</tr>
<tr>
<td align="center"><img src="Hardware/images/beethoven_no8_compressor.png" width="220" alt="Compressor rotor"><br>Compressor rotor</td>
<td align="center"><img src="Hardware/images/beethoven_no8_turbine.png" width="220" alt="Turbine rotor"><br>Turbine rotor</td>
<td align="center"><img src="Hardware/images/beethoven_no8_exhaust.png" width="220" alt="Exhaust nozzle"><br>Exhaust nozzle</td>
</tr>
</table>

![Variable stator vane control](Hardware/images/beethoven_no8_vane_control.png)

Variable stator vane control at the CAD neutral, 0°.

## License

MIT. See [LICENSE](LICENSE).
