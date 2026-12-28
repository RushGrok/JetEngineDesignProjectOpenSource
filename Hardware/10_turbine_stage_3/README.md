# Turbine stage 3

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 438.4 mm to Z = 498.6 mm.
- Triangles kept in `10_turbine_stage_3.stl`: 21,481. Measured Z of those vertices: 438.40 to 498.60 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Stage-3 nozzle guides, Z = 438.4 to 454.4 mm, the stage-3 rotor, Z = 455.4 to 469.4 mm, and the exhaust taper from Z = 470.4 to 498.4 mm.

The exhaust taper is still inside the turbine and exhaust casing, which ends at Z = 498.4 mm. It stays with this stage rather than with the afterburner.

`10_turbine_stage_3.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `6` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Turbine stage 2, ending at Z = 438.4 mm.
- Downstream: Afterburner, starting at Z = 498.6 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
