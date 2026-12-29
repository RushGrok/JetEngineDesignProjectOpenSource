# De Laval (convergent-divergent) exhaust nozzle

Model-scale variable convergent-divergent nozzle for the combined assembly, `Hardware/assembly/turbojet_complete_assembly_fixed.stl`. It replaces the earlier convergent 7-petal nozzle, which was only the bottom half (Y <= 0) of a cutaway. This nozzle is full 360 degrees.

Dimensions are in inches, with millimeters in parentheses. Units in the CAD files are millimeters. The engine axis is Z, and the exhaust is toward positive Z.

## Files

- `de_laval_nozzle.step`: the nozzle as separate solids (flange ring, petals, seals, flaps, hinge ring, pins).
- `de_laval_nozzle.stl`: the same nozzle as one mesh, in the assembly coordinate system.
- `build_de_laval_nozzle.py`: the CadQuery script that generates both files.

## Design

The nozzle mounts on the existing nozzle flange position at Z = 32.480 in (825 mm), the aft face of the afterburner casing. The flange ring keeps the old collar profile: it meets the afterburner wall (inner radius 3.622 in / 92 mm, outer radius 3.780 in / 96 mm) and has the same outer radius of 3.937 in (100 mm).

The convergent section keeps the petal-and-seal layout of the old nozzle, shown in the afterburner-open position. The old half nozzle had 7 petals and 6 seals over 180 degrees, so the full circle has 14 convergent petals and 14 seals between them. The petals are hinged at Z = 32.874 in (835 mm) and converge to the throat at Z = 34.843 in (885 mm).

- Throat radius, afterburner open: 3.071 in (78 mm), area 29.63 sq in (19,113 mm2).
- Throat radius, dry closed: 2.598 in (66 mm), area 21.21 sq in (13,685 mm2). The CAD shows the open position.
- Convergent length: 2.362 in (60 mm), Z = 32.480 to 34.843 in (825 to 885 mm).

The divergent section is 14 flaps with 14 seals between them, hinged at the throat on a hinge ring with visible knuckles and pins. The flaps open at a 12 degree half-angle, the same divergence the simulator draws.

- Area ratio A9/A8: 1.72, the Mach 2 design exit.
- Exit radius: 4.028 in (102.3 mm), area 50.96 sq in (32,875 mm2).
- Divergent length: 4.500 in (114.3 mm).
- Exit plane: Z = 39.343 in (999.3 mm).

Wall thickness is about 0.079 in (2.0 mm) on the petals and flaps and 0.059 in (1.5 mm) on the seals. Every part is a watertight solid.
