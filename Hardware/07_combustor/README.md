# Combustor

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 301.4 mm to Z = 365.4 mm.
- Triangles kept in `07_combustor.stl`: 20,628. Measured Z of those vertices: 301.40 to 365.40 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Annular combustor liner, Z = 309.8 to 365.0 mm, and the shaft joint at Z = 337.4 mm.

The front-half STL ends at the shaft joint, Z = 337.4 mm. That file is a print split through this segment, not a stage boundary.

`07_combustor.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `398` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Compressor stage 5, ending at Z = 301.4 mm.
- Downstream: Turbine stage 1, starting at Z = 365.4 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
