# Variable nozzle

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = 544.8 mm to Z = 605.8 mm.
- Triangles kept in `12_variable_nozzle.stl`: 16,879. Measured Z of those vertices: 544.80 to 604.23 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Nozzle base ring from Z = 544.8 mm and the open petals. The written petal tips are at Z = 605.8 mm.

The full-engine mesh used for this slice ends near Z = 604.2 mm, about 1.6 mm short of the written tip at 605.8 mm. The closed-engine STL reaches 605.8 mm and is left in Hardware/ as its own file.

`12_variable_nozzle.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `14` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: Afterburner, ending at Z = 544.8 mm.
- Downstream: None. This is the exhaust end.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
