Turbojet Hot Side — Revised Afterburner Design (Items 2–9)
==========================================================

Units: millimeters (mm). Engine axis: Z (X = 0, Y = 0).
Flow direction: inlet toward -Z, exhaust toward +Z. Y is up.
Cutaway convention: bottom half closed (Y <= 0), top half open (Y > 0),
except naturally full-360-deg parts (shaft, turbine rotors, exhaust cone,
and the new non-rotating centerbody).

Note on Item 1 (Fuel System):
No spray bars, injectors, manifolds, or fuel passages were added to the CAD.
Fuel hardware is left to the fuel engineer; see recommendations below.

Files
-----
00_hot_side_revised_assembled.stl
    Complete revised hot side (parts 01 through 12, using the afterburning
    open nozzle 09). Do not combine with individual files in parts/.

parts/
  01_turbine_casing_with_guide_vanes.stl  [REVISED: gentle aft diffuser, Z <= 468.0 preserved verbatim]
  02_turbine_shaft.stl                    [UNCHANGED]
  03_turbine_stage_1_rotor.stl            [UNCHANGED]
  04_turbine_stage_2_rotor.stl            [UNCHANGED]
  05_turbine_stage_3_rotor.stl            [UNCHANGED]
  06_exhaust_cone.stl                     [UNCHANGED]
  07_afterburner_casing.stl               [REVISED: lengthened, R_in=92 mm, NACA 0018 struts, liner standoffs]
  08_afterburner_flame_holder.stl         [REVISED: two-ring V-gutter + 3 radial V-arms, 33.5% blockage]
  09_variable_exhaust_nozzle_afterburning_open.stl  [REVISED: open AB throat R_exit=78.0 mm, A8=19,113 mm^2]
  09b_variable_exhaust_nozzle_dry_closed.stl        [NEW COMPANION: closed dry throat R_exit=66.0 mm, A8=13,685 mm^2]
  10_combustor_foot_fragment_aft_of_cut.stl         [UNCHANGED]
  11_perforated_liner.stl                 [NEW: 918 holes, d=3.0 mm, 8.0 mm pitch, 11.0% open area, 5.0 mm gap]
  12_afterburner_centerbody.stl           [NEW: full-360 non-rotating fairing, clears R=8 shaft]

renders/
  01_assembled_side.png
  02_assembled_top_cutaway.png
  03_flame_holder_end_view.png
  04_flame_holder_iso.png
  05_longitudinal_section_x0.png
  06_nozzle_open_vs_closed.png

Key Z Stations & Dimensions (Before vs. After)
----------------------------------------------
Feature                         Original (mm)          Revised (mm)
------------------------------  ---------------------  ---------------------
Combustor cut plane             Z = 365.3              Z = 365.3 (unchanged)
Stage 3 rotor exit              Z = 469.4              Z = 469.4 (unchanged)
Diffuser transition (Part 01)   Z = 468.0 -> 498.5     Z = 468.0 -> 498.6
  Outer wall inner radius       89.5 -> 72.0 (-29.8°)  89.5 -> 92.0 (+4.7°)
Afterburner casing (Part 07)    Z = 498.6 -> 544.0*    Z = 498.6 -> 825.0 (326.4 long)
  Casing inner / outer radius   72.0 / 75.5            92.0 / 96.0 (4.0 wall)
Inlet struts (6 in lower half)  Z = 498.6 -> ~508      Z = 502.0 -> 524.0 (NACA 0018, c=22, t=4.0)
Mixing zone (inlet -> FH LE)    17.8 mm                106.4 mm (81.0 mm clear aft of struts)
Perforated liner (Part 11)      None                   Z = 590.0 -> 820.0 (230.0 long)
  Liner R_in / R_out / gap      —                      85.5 / 87.0 / 5.0 mm radial gap
  Holes / pitch / open area     —                      d=3.0 mm, 8.0 mm pitch, 11.0% open (918 holes)
Centerbody (Part 12)            None (open R<33.4)     Z = 498.2 -> 635.0 (R=26 at struts -> R=20 at FH -> R=3 tail)
Flame holder (Part 08)          Z = 516.4 -> 530.4     Z = 605.0 -> 625.0 (20.0 deep V-gutters)
  Gutter shape & width          Blunt U-rings          25.4° V-gutters, w=9.0 mm (R=31-40, R=58-67)
  Projected duct blockage       49.0% (incl. rim)      33.5% of R=85.5 duct (35.4% of annulus)
Combustion duct (FH TE -> exit) 13.6 mm (73.8 to noz)  200.0 mm (260.0 mm to nozzle exit)
Variable nozzle (Parts 09/09b)  Z = 544.8 -> 604.2     Z = 825.0 -> 885.0 (60.0 long, 7 petals + 6 seals)
  Afterburning open throat      Undefined (gapped)     R_exit = 78.0 mm (D=156, A8=19,113 mm^2, 8.5° conv.)
  Dry closed throat (09b)       Undefined              R_exit = 66.0 mm (D=132, A8=13,685 mm^2, 22.2° conv.)
  Area ratio A8_ab / A8_dry     —                      1.40 (+39.7%)
Total hot-side length           238.9 mm (365.3-604.2) 519.7 mm (365.3-885.0)
*Original casing duct wall ended at Z=544.0; bottom mounting foot extended to Z=559.6.

Fuel-Line Recommendations (for the Fuel Engineer)
-------------------------------------------------
- Injection plane: Place radial spray bars just aft of the faired inlet struts at
  Z = 528–535 mm (giving 70–77 mm of unobstructed mixing length ahead of the V-gutter
  apex at Z = 605.0 mm), or integrate into a dedicated spray-bar ring at Z = 530 mm.
- Radial distribution: Span the active annulus from R = 28 mm to R = 82 mm (staying
  clear of the R = 23.5–26 mm centerbody and keeping fuel off the R = 85.5 mm liner
  wall at Z >= 590 mm). Weight orifice spacing to match annular area so both the inner
  V-gutter (R = 31–40 mm) and outer V-gutter (R = 58–67 mm) see a uniform fuel-air ratio.
- Clearances / keep-out zones:
  * Rotating turbine shaft (02) reaches Z = 519.9 mm (R = 8 mm) inside the centerbody.
  * Faired inlet struts occupy Z = 502–524 mm at -15°, -45°, -75°, -105°, -135°, -165°;
    clock spray bars between struts (e.g., -30°, -60°, -90°, -120°, -150°) or downstream
    of Z = 526 mm.
  * Perforated liner starts at Z = 590.0 mm with a 5.0 mm cooling/damping annulus
    (R = 87.0–92.0 mm); route external manifold/feed bosses through the outer shell
    ahead of Z = 585 mm so they do not pierce the liner or block the damping annulus.
