# Model-scale variable convergent-divergent (de Laval) exhaust nozzle
# for the combined assembly Hardware/assembly/turbojet_complete_assembly_fixed.stl
#
# Replaces the half (Y <= 0) 7-petal convergent nozzle at Z 825-885 mm with a
# full-360-degree C-D nozzle. Units: mm. Engine axis Z, exhaust toward +Z.
#
# Run with a Python that has CadQuery (e.g. the CadQuery venv) from the folder
# where the outputs should go:
#     python build_de_laval_nozzle.py [output_dir]
import math, os, sys, json
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

# ---------------- stations ----------------
Z_MOUNT   = 825.0          # nozzle flange front face = afterburner casing aft face
Z_HINGE   = 835.0          # convergent petal hinge line (as on the old nozzle)
Z_THROAT  = 885.0          # throat = old nozzle exit plane
R8        = 78.0           # throat radius, afterburner-open position (A8 = 19,113 mm^2)
AREA_RATIO = 1.72          # A9/A8
DIV_HALF_ANGLE = 12.0      # degrees
R9        = R8 * math.sqrt(AREA_RATIO)
L_DIV     = (R9 - R8) / math.tan(math.radians(DIV_HALF_ANGLE))
Z_EXIT    = Z_THROAT + L_DIV

R_PETAL_HINGE = 85.5       # petal inner surface at the hinge (old nozzle)
PETAL_T   = 2.0            # convergent petal wall
SEAL_T    = 1.5            # convergent seal wall
SEAL_GAP  = 0.3            # radial gap petal outer -> seal inner
FLAP_T    = 2.0            # divergent flap wall
DSEAL_T   = 1.5            # divergent seal wall

N_PETALS  = 14             # full circle: the old half nozzle had 7 petals + 6 seals over 180 deg
PITCH     = 360.0 / N_PETALS

def sector(profile_rz, a0, a1):
    """Closed (r, z) polygon revolved from angle a0 to a1 degrees about Z."""
    s = cq.Workplane("XZ").polyline(profile_rz).close().revolve(a1 - a0, (0, 0), (0, 1))
    return s.rotate((0, 0, 0), (0, 0, 1), a0)

def cone_shell(z_a, r_a, z_b, r_b, t, a0, a1, dr=0.0):
    """Conical shell, inner surface from (z_a, r_a) to (z_b, r_b), radial thickness t."""
    pts = [(r_a + dr, z_a), (r_b + dr, z_b), (r_b + dr + t, z_b), (r_a + dr + t, z_a)]
    return sector(pts, a0, a1)

def knuckle(r, z, length, radius, c_deg):
    """Cylindrical hinge knuckle, axis tangential, centred at angle c_deg."""
    k = cq.Workplane("YZ").circle(radius).extrude(length).translate((-length / 2, 0, 0))
    k = k.translate((r, 0, z)).rotate((0, 0, 0), (0, 0, 1), c_deg)
    return k

def radial_box(r0, r1, w, z0, z1, c_deg):
    """Box from r0 to r1, tangential width w, z0 to z1, centred at angle c_deg."""
    b = cq.Workplane("XY").box(r1 - r0, w, z1 - z0, centered=(False, True, False))
    b = b.translate((r0, 0, z0)).rotate((0, 0, 0), (0, 0, 1), c_deg)
    return b

parts = []   # (name, solid)

# ---------------- mounting flange ring (full 360) ----------------
# Same profile as the old half collar: mates the afterburner aft face (R 92-96) at Z 825,
# outer collar R 100 from Z 830 to 837.
flange_profile = [
    (92.0, Z_MOUNT), (96.0, Z_MOUNT), (96.0, Z_MOUNT + 3.0),
    (100.0, Z_MOUNT + 5.0), (100.0, Z_HINGE + 2.0),
    (88.0, Z_HINGE + 2.0), (88.0, Z_MOUNT + 4.0), (92.0, Z_MOUNT),
]
flange = cq.Workplane("XZ").polyline(flange_profile).close().revolve(360, (0, 0), (0, 1))
parts.append(("mounting_flange_ring", flange))

# ---------------- convergent petals, seals, hinge lugs and pins ----------------
petal_out_hinge = R_PETAL_HINGE + PETAL_T
petal_out_throat = R8 + PETAL_T
for i in range(N_PETALS):
    c = i * PITCH
    pet = cone_shell(Z_HINGE, R_PETAL_HINGE, Z_THROAT, R8, PETAL_T,
                     c - 0.44 * PITCH, c + 0.44 * PITCH)
    # hinge lug on the petal back, tied into the flange collar
    lug = radial_box(petal_out_hinge - 0.5, 101.5, 5.0, Z_HINGE - 2.0, Z_HINGE + 5.0, c)
    pet = pet.union(lug)
    parts.append((f"convergent_petal_{i+1:02d}", pet))
    pin = knuckle(99.0, Z_HINGE + 1.5, 9.0, 1.6, c)
    parts.append((f"convergent_hinge_pin_{i+1:02d}", pin))

    cs = c + PITCH / 2
    seal = cone_shell(Z_HINGE + 1.0, R_PETAL_HINGE, Z_THROAT - 2.0, R8, SEAL_T,
                      cs - 0.24 * PITCH, cs + 0.24 * PITCH, dr=PETAL_T + SEAL_GAP)
    parts.append((f"convergent_seal_{i+1:02d}", seal))

# ---------------- throat hinge ring with knuckles ----------------
# outer ring carrying the divergent-flap hinges, clear of the convergent seal backs
seal_back_throat = R8 + PETAL_T + SEAL_GAP + SEAL_T
RING_RI, RING_RO = 86.5, 89.5
ring = cq.Workplane("XY").workplane(offset=Z_THROAT - 3.0).circle(RING_RO).circle(RING_RI).extrude(6.0)
parts.append(("throat_hinge_ring", ring))

# ---------------- divergent flaps and seals, 12 deg half-angle ----------------
for i in range(N_PETALS):
    c = i * PITCH
    flap = cone_shell(Z_THROAT, R8, Z_EXIT, R9, FLAP_T, c - 0.44 * PITCH, c + 0.44 * PITCH)
    # hinge leaf from the flap root out to the throat ring, plus a knuckle
    leaf = radial_box(R8 + FLAP_T - 0.3, RING_RO, 5.0, Z_THROAT - 1.0, Z_THROAT + 4.0, c)
    flap = flap.union(leaf)
    parts.append((f"divergent_flap_{i+1:02d}", flap))
    pin = knuckle(RING_RO - 0.5, Z_THROAT + 1.0, 9.0, 1.6, c)
    parts.append((f"divergent_hinge_pin_{i+1:02d}", pin))

    cs = c + PITCH / 2
    dseal = cone_shell(Z_THROAT + 1.0, R8, Z_EXIT - 1.0, R9 - (R9 - R8) / L_DIV, DSEAL_T,
                       cs - 0.24 * PITCH, cs + 0.24 * PITCH, dr=FLAP_T + SEAL_GAP)
    parts.append((f"divergent_seal_{i+1:02d}", dseal))

# ---------------- export ----------------
asm = cq.Assembly(name="de_laval_nozzle")
for name, s in parts:
    asm.add(s, name=name)
step_path = os.path.join(OUT, "de_laval_nozzle.step")
asm.save(step_path)

comp = cq.Compound.makeCompound([s.val() for _, s in parts])
stl_path = os.path.join(OUT, "de_laval_nozzle.stl")
cq.exporters.export(cq.Workplane("XY").add(comp), stl_path, tolerance=0.05, angularTolerance=0.15)

report = dict(
    z_mount=Z_MOUNT, z_hinge=Z_HINGE, z_throat=Z_THROAT, z_exit=round(Z_EXIT, 2),
    throat_radius=R8, throat_area=round(math.pi * R8 ** 2, 1),
    exit_radius=round(R9, 2), exit_area=round(math.pi * R9 ** 2, 1),
    area_ratio=AREA_RATIO, div_half_angle_deg=DIV_HALF_ANGLE,
    convergent_length=Z_THROAT - Z_MOUNT, divergent_length=round(L_DIV, 2),
    petals=N_PETALS, parts=len(parts),
    solids_valid=all(s.val().isValid() for _, s in parts),
)
json.dump(report, open(os.path.join(OUT, "build_report.json"), "w"), indent=1)
print(json.dumps(report, indent=1))
