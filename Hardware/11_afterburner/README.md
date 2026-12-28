# Afterburner

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 498.6 mm to Z = 544.8 mm.
- Triangles kept in `11_afterburner.stl`: 19,557. Measured Z of those vertices: 498.60 to 544.80 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Afterburner casing, Z = 498.6 to 544.6 mm, including the spray bars and V-gutter that are already in the mesh. Afterburner fuel is not modeled.

The casing ends at Z = 544.6 mm. The cut is the nozzle base ring at Z = 544.8 mm.

`11_afterburner.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `16` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Turbine stage 3, ending at Z = 498.6 mm.
- Downstream: Variable nozzle, starting at Z = 544.8 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
