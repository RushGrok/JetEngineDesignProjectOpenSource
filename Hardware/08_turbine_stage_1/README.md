# Turbine stage 1

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 365.4 mm to Z = 406.4 mm.
- Triangles kept in `08_turbine_stage_1.stl`: 17,271. Measured Z of those vertices: 365.40 to 406.40 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Stage-1 nozzle guides, Z = 374.4 to 390.4 mm, and the stage-1 rotor, Z = 391.4 to 405.4 mm.

The turbine casing starts at Z = 365.4 mm, 9 mm before the first nozzle guide. That gap stays in this segment.

`08_turbine_stage_1.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `16` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Combustor, ending at Z = 365.4 mm.
- Downstream: Turbine stage 2, starting at Z = 406.4 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
