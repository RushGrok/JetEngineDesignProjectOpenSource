# Compressor stage 4

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 199.6 mm to Z = 257.6 mm.
- Triangles kept in `05_compressor_stage_4.stl`: 81,348. Measured Z of those vertices: 199.60 to 257.60 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Stage-4 rotor, centered at Z = 221.4 mm, and stage-4 variable stator, centered at Z = 235.8 mm.

The cut is halfway between the stage-4 stator center (235.8 mm) and the stage-5 rotor center (279.4 mm).

`05_compressor_stage_4.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `292` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Compressor stage 3, ending at Z = 199.6 mm.
- Downstream: Compressor stage 5, starting at Z = 257.6 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
