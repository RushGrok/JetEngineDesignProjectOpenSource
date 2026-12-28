# Whole engine, low detail

Fit reference for Beatoven No. 8. Use this when a segment needs to see where it sits. Do detailed work in the segment folder, not in this mesh.

`whole_engine_low_detail.stl` is the full-engine mesh with vertices snapped to a 6 mm grid. Collapsed triangles were dropped. It is not a new shape and it is not for printing.

| Mesh | Triangles | Bytes |
| --- | ---: | ---: |
| `Hardware/turbojet_five_stage_full_engine_parts/turbojet_five_stage_full_engine.stl` | 493,658 | 24,682,984 |
| `whole_engine_low_detail.stl` | 67,450 | 3,372,584 |

The source mesh runs from about Z = -20.2 mm to about Z = 604.2 mm. The written nozzle tip is Z = 605.8 mm. The closed-engine STL in `Hardware/` reaches that tip and is unchanged.

`parts_that_cross_segments.txt` lists numbered bodies from `parts.zip` whose Z extent crosses a segment cut. Bodies that sit inside one segment are named in that segment's `parts_wholly_inside.txt`.
