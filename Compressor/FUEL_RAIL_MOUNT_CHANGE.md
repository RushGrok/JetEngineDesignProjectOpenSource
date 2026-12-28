# Fuel rail mount change — Beethoven No. 8 compressor

Date: December 28, 2026
Repository: https://github.com/RushGrok/JetEngineDesignProjectOpenSource
Destination folder: `Compressor/`

The compressor model in the repo, `Compressor/compression_side.stl`, is the same file as the compressor Colton gave the fuel system bot. It is the compression side, cut at Z = 365.3 mm. Units are millimeters. The engine axis is Z.

## What changed

The main combustor fuel rail was first held only by its side feed line. Three small saddle clamps were then added at 188°, 263°, and 352°. Colton rejected those three small clamps.

The mount is now a peace-sign support:

- Three thin crossbars meet at the engine axis.
- One crossbar goes straight up, at 90°.
- Two crossbars go down and outward, at 225° and 315°.
- The support is two matching halves, one upstream and one downstream, that sandwich the fuel ring along Z.
- Each half has a semicircular groove of radius 2.5 mm, matching the 5 mm fuel tube, so the ring sits in the slots and the second half holds it in.
- Each vane is 1.6 mm thick in the circumferential direction, so it presents a narrow edge to the flow.
- Three points of connection:
  - 90°: the upward bar reaches forward to the upper compressor casing, at about Z = 320.8 mm, because the upper diffuser vanes end ahead of the fuel ring.
  - 225°: the lower-left bar meets the diffuser and the outer casing.
  - 315°: the lower-right bar meets the diffuser wall.
- The center junction passes behind the shaft with about 1 mm clearance. It extends to Z = 372.3 mm, about 7 mm past the compressor cut at Z = 365.3 mm.

The fuel system itself, unchanged by the mount swap:

- One main combustor fuel ring behind the fifth compressor stage, at Z = 355 mm and centerline radius 65 mm.
- Eight nozzles, 45° apart, pointing downstream into the annular flow path.
- A side feed line and inlet fitting on the −X side.
- The side feed still needs a passage cut through the diffuser wall and outer casing. That hole is not in the model.

Do not commit the rejected saddle-clamp models.

## Files in this package

- `compressor_with_fuel_system_peacesign.stl` — compressor plus fuel system plus peace-sign mount. Same coordinates as `Compressor/compression_side.stl`.
- `fuel_system_with_peacesign.stl` — fuel ring, nozzles, side feed, and peace-sign mount only.
- `peacesign_aft.png` — aft view of the peace sign and the three connections.
- `peacesign_isometric.png` — isometric view.
- `peacesign_closeup.png` — fuel ring seated between the two slotted halves.
- `peacesign_profile.png` — side sections of the three crossbars.

## Requested git action

Colton asked that this package be committed and pushed to RushGrok/JetEngineDesignProjectOpenSource, in the Compressor folder, as the compression side after the fuel-system mount change.

Suggested commit message:

Replace the three saddle clamps on the compressor fuel rail with a peace-sign mount
