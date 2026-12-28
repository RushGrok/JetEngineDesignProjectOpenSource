# Compressor stage 2

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 83.6 mm to Z = 141.6 mm.
- Triangles kept in `03_compressor_stage_2.stl`: 83,111. Measured Z of those vertices: 83.60 to 141.60 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Stage-2 rotor, centered at Z = 105.4 mm, and stage-2 variable stator, centered at Z = 119.8 mm.

The cut is halfway between the stage-2 stator center (119.8 mm) and the stage-3 rotor center (163.4 mm).

`03_compressor_stage_2.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `273` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Compressor stage 1, ending at Z = 83.6 mm.
- Downstream: Compressor stage 3, starting at Z = 141.6 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
