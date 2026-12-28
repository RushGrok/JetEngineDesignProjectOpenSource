# Inlet and inlet guide vanes

Segment of Beatoven No. 8. Detailed work for this part of the engine stays in this folder. The mesh is a slice of the existing full-engine STL, not a new design.

## Axial span

- Cut used here: Z = -20.2 mm to Z = 34.8 mm.
- Triangles kept in `01_inlet.stl`: 9,985. Measured Z of those vertices: -20.20 to 34.80 mm.
- A triangle that crosses a cut is clipped on that plane. Each piece stays in the segment it falls in.

## What is in it

Fixed inlet guide vanes and the inlet casing, through the face where the stage-1 rotor blades start.

The inlet casing in the written stations runs to Z = 35.8 mm, and the compressor casing starts at Z = 36.0 mm. This cut is at Z = 34.8 mm because the stage-1 rotor blades start there, 1.2 mm before the compressor casing.

`01_inlet.stl` is the casing, blades, and other faces from the full-engine mesh in this span. `2` numbered bodies in `parts.zip` lie wholly inside the span. Their names are in `parts_wholly_inside.txt`. Bodies that cross into a neighbor stay in the zip and are listed on the low-detail whole engine.

## Joins

- Upstream: The high-bypass inlet fan, which is not modeled. It would sit ahead of Z = -20.2 mm.
- Downstream: Compressor stage 1, which starts at Z = 34.8 mm.
- Fit against the whole engine with `Hardware/whole_engine_low_detail/whole_engine_low_detail.stl`.
