# Compressor stage 5

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 257.6 mm to Z = 301.4 mm.
- Triangles kept in `06_compressor_stage_5.stl`: 72,311. Measured Z of those vertices: 257.60 to 301.40 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Stage-5 rotor, centered at Z = 279.4 mm, and stage-5 variable stator, centered at Z = 293.8 mm.

This cut is the combustor-casing start, Z = 301.4 mm. The compressor casing ends at Z = 301.2 mm. It is not a midpoint between blade rows.

`06_compressor_stage_5.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `165` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Compressor stage 4, ending at Z = 257.6 mm.
- Downstream: Combustor, starting at Z = 301.4 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
