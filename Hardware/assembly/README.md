# Combined turbojet assembly

This folder holds the combined turbojet assembly: the inlet diffuser, the compressor with fuel and both igniters, the hot end with afterburner fuel and igniters, the outside-tube bypass casing, and the rotating sleeve in the open position.

Parts are separate solids in one STL coordinate system. Units are millimeters. The engine axis is Z, with the inlet toward negative Z and the exhaust toward positive Z.

## Files

- `turbojet_complete_assembly_fixed.stl` is the current assembly, with the three remaining overlaps fixed.
- `assembly_fixed_side_views.png` shows the fixed assembly from the side.
- `assembly_fixed_closeups.png` shows the relocated bypass tubes, the moved main combustor igniters, and the relieved peace-sign hub.
- `turbojet_complete_assembly_cleaned.stl` is the earlier cleaned assembly, kept for comparison.
- `assembly_cleaned_side_views.png` shows that earlier cleaned assembly.

## Flag

The stage 4 and stage 5 rotors are different. That is noted here so it can be picked up next.

## Notes on the fixed assembly

The cleaned assembly still had three overlaps. Those are fixed in `turbojet_complete_assembly_fixed.stl`.

### Stage 4 and stage 5 stator control rings

The stage 4 and stage 5 stator control rings passed through the outside bypass tubes and collectors. The control rings, linkage pins, and levers were left uncut.

The six bypass inlet collectors now run inside the casing wall, under the stage 4 unison ring, and exit radially in the gap between stage 4 and stage 5. The six outside bypass tubes were moved outward to a center radius of 131 mm, then curve back into the unchanged return collectors. The reported overlap between the compressor and the bypass tubes is 0 mm³.

### Main combustor igniters

The two main combustor igniters sat on the 60° and 240° bypass tubes, so a clearance hole there would have opened the bypass. Both igniters were turned to 150° and 330°. They stay 30° off the bypass tubes and still reach the combustor.

A clearance port was cut in the combustor liner at 330° so the lower igniter can enter. Clearance holes were cut in the casing at 150° and 330°. Those holes were checked against the bypass air passage and did not open it.

### Peace-sign fuel mount

The back of the peace-sign fuel mount ran into the turbine shaft and the front bearing hub. The center of the aft hub was opened to a radius of 17.5 mm, and the three spokes are joined by a collar outside the shaft and the bearing hub. The reported overlap with the turbine shaft is 0 mm³.

The aft end of the spoke at 315° was also jogged to 332° so it clears the turbine bearing strut. That changes more than the back hub alone.

## Earlier cleanup

The cleaned assembly removed duplicate outer casings, cleared the lower bypass ports, and cut clearance holes for the fuel feeds, the afterburner igniters, and the stator stems that did not hit the tubes.

## Unchanged

The casing ends at Z = 569.8 mm. The nozzle is now the full-360-degree de Laval nozzle from `Hardware/13_de_laval_nozzle/`: it mounts at Z = 825 mm, its throat is at Z = 885 mm, and its divergent exit is at Z = 999.3 mm. The turbine nozzle guides are unchanged. The open top of the engine is still open.
