# Turbine stage 2

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 406.4 mm to Z = 438.4 mm.
- Triangles kept in `09_turbine_stage_2.stl`: 18,283. Measured Z of those vertices: 406.40 to 438.40 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Stage-2 nozzle guides, Z = 406.4 to 422.4 mm, and the stage-2 rotor, Z = 423.4 to 437.4 mm.

The cut is the start of the stage-3 nozzle guides.

`09_turbine_stage_2.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `4` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Turbine stage 1, ending at Z = 406.4 mm.
- Downstream: Turbine stage 3, starting at Z = 438.4 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
