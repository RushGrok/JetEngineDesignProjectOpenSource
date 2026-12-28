# Compressor stage 1

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 34.8 mm to Z = 83.6 mm.
- Triangles kept in `02_compressor_stage_1.stl`: 79,392. Measured Z of those vertices: 34.80 to 83.60 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Stage-1 rotor, centered at Z = 47.4 mm, and stage-1 variable stator, centered at Z = 61.8 mm.

The cut is halfway between the stage-1 stator center (61.8 mm) and the stage-2 rotor center (105.4 mm).

`02_compressor_stage_1.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `286` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Inlet, ending at Z = 34.8 mm.
- Downstream: Compressor stage 2, starting at Z = 83.6 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
