# Parts

Named parts of the current combined assembly, [Hardware/assembly/turbojet_complete_assembly_fixed.stl](../Hardware/assembly/turbojet_complete_assembly_fixed.stl). The engine axis is Z. The inlet is toward negative Z and the exhaust is toward positive Z. Positions are inches, with millimeters in parentheses.

Part names use at most two words joined by a hyphen, plus a stage number in parentheses where stages repeat. Descriptions are in their own column. File names in the repository are unchanged. The current parts, split out of the assembly, are in [Parts/](../Parts/) as individual files you can open in GitHub's 3D viewer, and in [current_engine_parts.zip](../Hardware/assembly/current_engine_parts.zip) ([index](../Hardware/assembly/current_engine_parts_index.md)). In the assembly mesh, the bypass tubes and the turbine guide vanes are joined to the main casing, so they are inside `005 Main-Casing.stl`.

## Labeled views

![Side profile with the outer casing removed](images/engine/labeled_side_nocasing.png)

Side profile, casing off.

![Three-quarter rear view with the outer casing removed](images/engine/labeled_34_rear_nocasing.png)

Three-quarter rear view, casing off.

![Side profile with the outer casing on](images/engine/labeled_side_casing.png)

Side profile, casing on, for the outer parts.

## Parts table

| Name | Description | Position | File |
| --- | --- | --- | --- |
| Inlet-Spike | Pointed centerbody that sets up the inlet flow. | −22.80 to −0.80 in (−579.0 to −20.2 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Inlet-Diffuser | Outer inlet cowl around the spike, slowing the incoming air. | −11.90 to −0.80 in (−302.2 to −20.2 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Inlet-Strut | Struts that hold the spike inside the inlet. | −4.34 to −1.11 in (−110.2 to −28.2 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Inlet-Vane | Fixed inlet guide vanes ahead of the first compressor rotor. | −0.80 to 1.37 in (−20.2 to 34.8 mm) | [01_inlet.stl](../Hardware/01_inlet/01_inlet.stl) |
| Compressor-Rotor (1) | First compressor rotor, spinning with the shaft. | 1.87 in (47.4 mm) | [02_compressor_stage_1.stl](../Hardware/02_compressor_stage_1/02_compressor_stage_1.stl) |
| Stator-Vane (1) | First variable compressor stator, behind rotor 1. | 2.43 in (61.8 mm) | [02_compressor_stage_1.stl](../Hardware/02_compressor_stage_1/02_compressor_stage_1.stl) |
| Compressor-Rotor (2) | Second compressor rotor. | 4.15 in (105.4 mm) | [03_compressor_stage_2.stl](../Hardware/03_compressor_stage_2/03_compressor_stage_2.stl) |
| Stator-Vane (2) | Second variable compressor stator. | 4.72 in (119.8 mm) | [03_compressor_stage_2.stl](../Hardware/03_compressor_stage_2/03_compressor_stage_2.stl) |
| Compressor-Rotor (3) | Third compressor rotor. | 6.43 in (163.4 mm) | [04_compressor_stage_3.stl](../Hardware/04_compressor_stage_3/04_compressor_stage_3.stl) |
| Stator-Vane (3) | Third variable compressor stator. | 7.00 in (177.8 mm) | [04_compressor_stage_3.stl](../Hardware/04_compressor_stage_3/04_compressor_stage_3.stl) |
| Compressor-Rotor (4) | Fourth compressor rotor. | 8.72 in (221.4 mm) | [05_compressor_stage_4.stl](../Hardware/05_compressor_stage_4/05_compressor_stage_4.stl) |
| Stator-Vane (4) | Fourth variable compressor stator. | 9.28 in (235.8 mm) | [05_compressor_stage_4.stl](../Hardware/05_compressor_stage_4/05_compressor_stage_4.stl) |
| Compressor-Rotor (5) | Fifth compressor rotor. | 11.00 in (279.4 mm) | [06_compressor_stage_5.stl](../Hardware/06_compressor_stage_5/06_compressor_stage_5.stl) |
| Stator-Vane (5) | Fifth variable compressor stator. | 11.57 in (293.8 mm) | [06_compressor_stage_5.stl](../Hardware/06_compressor_stage_5/06_compressor_stage_5.stl) |
| Control-Ring (1) | Unison ring that turns the stage 1 stator vanes. | About 2.43 in (61.8 mm) | [02_compressor_stage_1.stl](../Hardware/02_compressor_stage_1/02_compressor_stage_1.stl) |
| Control-Ring (2) | Unison ring that turns the stage 2 stator vanes. | About 4.72 in (119.8 mm) | [03_compressor_stage_2.stl](../Hardware/03_compressor_stage_2/03_compressor_stage_2.stl) |
| Control-Ring (3) | Unison ring that turns the stage 3 stator vanes. | About 7.00 in (177.8 mm) | [04_compressor_stage_3.stl](../Hardware/04_compressor_stage_3/04_compressor_stage_3.stl) |
| Control-Ring (4) | Unison ring that turns the stage 4 stator vanes. | About 9.28 in (235.8 mm) | [05_compressor_stage_4.stl](../Hardware/05_compressor_stage_4/05_compressor_stage_4.stl) |
| Control-Ring (5) | Unison ring that turns the stage 5 stator vanes. | About 11.57 in (293.8 mm) | [06_compressor_stage_5.stl](../Hardware/06_compressor_stage_5/06_compressor_stage_5.stl) |
| Control-Lever (1) | Lever on the stage 1 control ring. | About 2.43 in (61.8 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Control-Lever (2) | Lever on the stage 2 control ring. | About 4.72 in (119.8 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Control-Lever (3) | Lever on the stage 3 control ring. | About 7.00 in (177.8 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Control-Lever (4) | Lever on the stage 4 control ring. | About 9.28 in (235.8 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Control-Lever (5) | Lever on the stage 5 control ring. | About 11.57 in (293.8 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Bypass-Tube | One of six outside tubes carrying bleed air from after compressor stage 4 to the return after the last turbine rotor. | About 9.72 to 18.86 in (247 to 479 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Main-Casing | Outer casing around the compressor, combustor, and turbine. | −0.80 to 22.43 in (−20.2 to 569.8 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Combustor | Annular combustor liner. | 12.20 to 14.37 in (309.8 to 365.0 mm) | [07_combustor.stl](../Hardware/07_combustor/07_combustor.stl) |
| Fuel-Ring | Main combustor fuel ring, with eight nozzles pointing downstream. | 13.98 in (355 mm) | [fuel_system_with_peacesign.stl](../Compressor/fuel_system_with_peacesign.stl) |
| Fuel-Support | Peace-sign support that holds the main fuel ring. | At the fuel ring, 13.98 in (355 mm) | [fuel_system_with_peacesign.stl](../Compressor/fuel_system_with_peacesign.stl) |
| Combustor-Igniter | One of two bolt-in triethylborane igniters for the main combustor. | 13.84 in (351.5 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Guide-Vane (1) | Stage 1 turbine nozzle guide vanes. | 14.74 to 15.37 in (374.4 to 390.4 mm) | [01_turbine_casing_with_guide_vanes.stl](../Combustion/parts/01_turbine_casing_with_guide_vanes.stl) |
| Turbine-Rotor (1) | First turbine rotor. | 15.41 to 15.96 in (391.4 to 405.4 mm) | [03_turbine_stage_1_rotor.stl](../Combustion/parts/03_turbine_stage_1_rotor.stl) |
| Guide-Vane (2) | Stage 2 turbine nozzle guide vanes. | 16.00 to 16.63 in (406.4 to 422.4 mm) | [01_turbine_casing_with_guide_vanes.stl](../Combustion/parts/01_turbine_casing_with_guide_vanes.stl) |
| Turbine-Rotor (2) | Second turbine rotor. | 16.67 to 17.22 in (423.4 to 437.4 mm) | [04_turbine_stage_2_rotor.stl](../Combustion/parts/04_turbine_stage_2_rotor.stl) |
| Guide-Vane (3) | Stage 3 turbine nozzle guide vanes. | 17.26 to 17.89 in (438.4 to 454.4 mm) | [01_turbine_casing_with_guide_vanes.stl](../Combustion/parts/01_turbine_casing_with_guide_vanes.stl) |
| Turbine-Rotor (3) | Third turbine rotor. | 17.93 to 18.48 in (455.4 to 469.4 mm) | [05_turbine_stage_3_rotor.stl](../Combustion/parts/05_turbine_stage_3_rotor.stl) |
| Turbine-Shaft | Shaft joining the turbine rotors to the compressor rotors. | 0.67 to 20.47 in (17.0 to 519.9 mm) | [02_turbine_shaft.stl](../Combustion/parts/02_turbine_shaft.stl) |
| Spray-Bar | One of twelve radial afterburner spray bars. | 19.88 in (505 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Afterburner-Igniter | One of two bolt-in triethylborane igniters for the afterburner. | 20.87 in (530 mm) | [Assembly STL](../Hardware/assembly/turbojet_complete_assembly_fixed.stl) |
| Centerbody | Non-rotating fairing around the aft end of the shaft. | 19.61 to 25.00 in (498.2 to 635.0 mm) | [12_afterburner_centerbody.stl](../Combustion/parts/12_afterburner_centerbody.stl) |
| Flame-Holder | Two-ring V-gutter flame holder in the afterburner. | 23.82 to 24.61 in (605.0 to 625.0 mm) | [08_afterburner_flame_holder.stl](../Combustion/parts/08_afterburner_flame_holder.stl) |
| Afterburner-Liner | Perforated liner inside the afterburner casing. | 23.23 to 32.28 in (590 to 820 mm) | [11_perforated_liner.stl](../Combustion/parts/11_perforated_liner.stl) |
| Afterburner-Casing | Outer casing of the afterburner. | 19.63 to 32.48 in (498.6 to 825 mm) | [07_afterburner_casing.stl](../Combustion/parts/07_afterburner_casing.stl) |
| Exhaust-Nozzle | Full variable convergent-divergent de Laval nozzle. | 32.48 to 39.34 in (825.0 to 999.3 mm) | [de_laval_nozzle.stl](../Hardware/13_de_laval_nozzle/de_laval_nozzle.stl), [de_laval_nozzle.step](../Hardware/13_de_laval_nozzle/de_laval_nozzle.step) |
| Nozzle-Flange | Flange where the nozzle mounts on the afterburner casing. | 32.48 in (825 mm) | [de_laval_nozzle.step](../Hardware/13_de_laval_nozzle/de_laval_nozzle.step) |
| Nozzle-Throat | Throat of the de Laval nozzle. | 34.84 in (885 mm) | [de_laval_nozzle.stl](../Hardware/13_de_laval_nozzle/de_laval_nozzle.stl) |
| Nozzle-Exit | Exit plane of the divergent flaps. | 39.34 in (999.3 mm) | [de_laval_nozzle.stl](../Hardware/13_de_laval_nozzle/de_laval_nozzle.stl) |

## Renders

Casing on:

| Three-quarter front | Side |
| --- | --- |
| ![Three-quarter front, casing on](images/engine/view1_34_front.png) | ![Side profile, casing on](images/engine/view2_side.png) |
| ![Three-quarter rear, casing on](images/engine/view3_34_rear.png) | ![Top view, casing on](images/engine/view4_top.png) |
| Three-quarter rear | Top |

| Three-quarter front | Side |
| --- | --- |
| ![Three-quarter front, casing off](images/engine/view1_34_front_nocasing.png) | ![Side profile, casing off](images/engine/view2_side_nocasing.png) |
| ![Three-quarter rear, casing off](images/engine/view3_34_rear_nocasing.png) | ![Top view, casing off](images/engine/view4_top_nocasing.png) |
| Three-quarter rear | Top |

Casing off is the second pair of tables. The outer casing shells are hidden only in those renders. The assembly STL is unchanged.
