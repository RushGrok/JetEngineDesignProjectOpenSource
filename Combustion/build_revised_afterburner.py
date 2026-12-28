
import os
import shutil
import math
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

SRC_PARTS = "/workspace/afterburner-zip/parts"
OUT_DIR = "/workspace/afterburner-revised"
OUT_PARTS = os.path.join(OUT_DIR, "parts")
os.makedirs(OUT_PARTS, exist_ok=True)

# ---------------------------------------------------------------------------
# Utility mesh builders (all right-handed, outward normals, watertight)
# ---------------------------------------------------------------------------

def make_revolved_sector(profile_rz, theta_start=-math.pi, theta_end=0.0, n_theta=72, closed_full=False):
    """
    Revolve a closed 2D polygon profile_rz = [(r0, z0), (r1, z1), ...] around Z axis.
    If closed_full=True, revolves full 360 deg (0..2pi) with no end caps.
    If closed_full=False, revolves [theta_start, theta_end] and caps both end planes.
    """
    pts = np.asarray(profile_rz, dtype=float)
    # Ensure CCW orientation in (r, z) so outward normals point out
    # Shoelace signed area in (r, z)
    area = 0.5 * np.sum(pts[:,0] * np.roll(pts[:,1], -1) - np.roll(pts[:,0], -1) * pts[:,1])
    if area < 0:
        pts = pts[::-1].copy()
    m = len(pts)

    if closed_full:
        thetas = np.linspace(0.0, 2.0 * math.pi, n_theta, endpoint=False)
    else:
        thetas = np.linspace(theta_start, theta_end, n_theta + 1)

    n_rings = len(thetas)
    verts = []
    for th in thetas:
        c, s = math.cos(th), math.sin(th)
        for r, z in pts:
            verts.append([r * c, r * s, z])
    verts = np.array(verts, dtype=float)

    faces = []
    n_seg = n_rings if closed_full else (n_rings - 1)
    for i in range(n_seg):
        i_next = (i + 1) % n_rings
        b0 = i * m
        b1 = i_next * m
        for j in range(m):
            j_next = (j + 1) % m
            v00 = b0 + j
            v01 = b0 + j_next
            v10 = b1 + j
            v11 = b1 + j_next
            faces.append([v00, v10, v11])
            faces.append([v00, v11, v01])

    if not closed_full:
        # Triangulate the 2D polygon using trimesh.creation.triangulate_polygon (or earclip via shapely/ear)
        # Simple fan or shapely triangulation
        poly2d = Polygon(pts)
        # Use trimesh.creation.extrude_polygon trick or earcut? Let's use simple ear-clipping for arbitrary simple polygon
        cap_tris = triangulate_simple_polygon(pts)
        # Start cap at i=0 (normal points in -theta direction)
        for a, b, c in cap_tris:
            faces.append([a, b, c])
        # End cap at i=n_rings-1 (normal points in +theta direction)
        base_end = (n_rings - 1) * m
        for a, b, c in cap_tris:
            faces.append([base_end + a, base_end + c, base_end + b])

    mesh = trimesh.Trimesh(vertices=verts, faces=np.array(faces, dtype=int), process=True)
    trimesh.repair.fix_normals(mesh)
    return mesh


def triangulate_simple_polygon(pts):
    """Simple ear-clipping triangulation for a CCW 2D polygon."""
    idx = list(range(len(pts)))
    tris = []
    pts = np.asarray(pts, dtype=float)

    def cross2d(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def pt_in_tri(p, a, b, c):
        c1 = cross2d(a, b, p)
        c2 = cross2d(b, c, p)
        c3 = cross2d(c, a, p)
        return (c1 >= -1e-9) and (c2 >= -1e-9) and (c3 >= -1e-9)

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        ear_found = False
        n = len(idx)
        for k in range(n):
            i_prev = idx[(k - 1) % n]
            i_curr = idx[k]
            i_next = idx[(k + 1) % n]
            a, b, c = pts[i_prev], pts[i_curr], pts[i_next]
            if cross2d(a, b, c) <= 1e-10:
                continue
            inside = False
            for j in idx:
                if j in (i_prev, i_curr, i_next):
                    continue
                if pt_in_tri(pts[j], a, b, c):
                    inside = True
                    break
            if not inside:
                tris.append((i_prev, i_curr, i_next))
                idx.pop(k)
                ear_found = True
                break
        if not ear_found:
            break
    if len(idx) == 3:
        tris.append((idx[0], idx[1], idx[2]))
    return tris


def make_extruded_xy_prism(poly_xy, z0, z1):
    """Extrude a 2D polygon in XY from z0 to z1."""
    pts = np.asarray(poly_xy, dtype=float)
    area = 0.5 * np.sum(pts[:,0] * np.roll(pts[:,1], -1) - np.roll(pts[:,0], -1) * pts[:,1])
    if area < 0:
        pts = pts[::-1].copy()
    m = len(pts)
    verts = np.vstack([
        np.column_stack([pts, np.full(m, z0)]),
        np.column_stack([pts, np.full(m, z1)]),
    ])
    tris = triangulate_simple_polygon(pts)
    faces = []
    # Bottom (z0, normal -Z)
    for a, b, c in tris:
        faces.append([a, c, b])
    # Top (z1, normal +Z)
    for a, b, c in tris:
        faces.append([m + a, m + b, m + c])
    # Sides
    for j in range(m):
        jn = (j + 1) % m
        faces.append([j, jn, m + jn])
        faces.append([j, m + jn, m + j])
    mesh = trimesh.Trimesh(vertices=verts, faces=np.array(faces, dtype=int), process=True)
    trimesh.repair.fix_normals(mesh)
    return mesh


def make_radial_airfoil_strut(angle_rad, r_start, r_end, z_le, chord, thickness_ratio=0.18, n_chord=20):
    """
    Build a NACA 00xx symmetric airfoil strut along radial angle angle_rad,
    spanning r_start..r_end, leading edge at z_le, trailing edge at z_le + chord.
    """
    # Cosine spacing for crisp leading edge
    beta = np.linspace(0, math.pi, n_chord)
    x = 0.5 * (1.0 - np.cos(beta))  # 0..1
    # NACA 4-digit symmetric half-thickness (with slight finite TE for printability)
    yt = 5.0 * thickness_ratio * (
        0.2969 * np.sqrt(np.maximum(x, 0.0))
        - 0.1260 * x
        - 0.3516 * x**2
        + 0.2843 * x**3
        - 0.1015 * x**4
    )
    yt[-1] = max(yt[-1], 0.015)  # ~0.33 mm half-thickness at TE for 22 mm chord

    # Build closed 2D profile in (tangential_t, axial_z)
    z_upper = z_le + x * chord
    t_upper = yt * chord
    z_lower = z_le + x[::-1][1:-1] * chord
    t_lower = -yt[::-1][1:-1] * chord
    prof_tz = np.column_stack([
        np.concatenate([t_upper, t_lower]),
        np.concatenate([z_upper, z_lower]),
    ])
    m = len(prof_tz)

    # Radial unit vector u_r and tangential unit vector u_t
    ur = np.array([math.cos(angle_rad), math.sin(angle_rad)])
    ut = np.array([-math.sin(angle_rad), math.cos(angle_rad)])

    verts = []
    for r in (r_start, r_end):
        for t, z in prof_tz:
            xy = r * ur + t * ut
            verts.append([xy[0], xy[1], z])
    verts = np.array(verts, dtype=float)

    tris = triangulate_simple_polygon(prof_tz)
    faces = []
    # r_start cap
    for a, b, c in tris:
        faces.append([a, b, c])
    # r_end cap
    for a, b, c in tris:
        faces.append([m + a, m + c, m + b])
    # Side surface
    for j in range(m):
        jn = (j + 1) % m
        faces.append([j, m + j, m + jn])
        faces.append([j, m + jn, jn])

    mesh = trimesh.Trimesh(vertices=verts, faces=np.array(faces, dtype=int), process=True)
    trimesh.repair.fix_normals(mesh)
    return mesh


def make_radial_vgutter_arm(angle_rad, r_start, r_end, z_apex, z_te, width, wall_t=1.8):
    """
    Build a radial V-gutter connecting arm with V-apex upstream at z_apex, open downstream at z_te.
    Cross-section in (tangential t, axial z).
    """
    hw = width / 2.0
    # Outer V profile and inner V offset
    # Apex at (0, z_apex), outer legs to (+hw, z_te) and (-hw, z_te)
    # Inner apex at (0, z_apex + wall_t * 1.6), inner legs to (+hw - wall_t, z_te) and (-hw + wall_t, z_te)
    ihw = max(hw - wall_t, 0.3)
    prof_tz = np.array([
        [0.0, z_apex],
        [hw, z_te],
        [ihw, z_te],
        [0.0, z_apex + wall_t * 2.2],
        [-ihw, z_te],
        [-hw, z_te],
    ], dtype=float)
    m = len(prof_tz)
    ur = np.array([math.cos(angle_rad), math.sin(angle_rad)])
    ut = np.array([-math.sin(angle_rad), math.cos(angle_rad)])

    verts = []
    for r in (r_start, r_end):
        for t, z in prof_tz:
            xy = r * ur + t * ut
            verts.append([xy[0], xy[1], z])
    verts = np.array(verts, dtype=float)

    tris = triangulate_simple_polygon(prof_tz)
    faces = []
    for a, b, c in tris:
        faces.append([a, b, c])
    for a, b, c in tris:
        faces.append([m + a, m + c, m + b])
    for j in range(m):
        jn = (j + 1) % m
        faces.append([j, m + j, m + jn])
        faces.append([j, m + jn, jn])

    mesh = trimesh.Trimesh(vertices=verts, faces=np.array(faces, dtype=int), process=True)
    trimesh.repair.fix_normals(mesh)
    return mesh


# ---------------------------------------------------------------------------
# 1. Copy unchanged parts (02, 03, 04, 05, 06, 10)
# ---------------------------------------------------------------------------
unchanged = [
    "02_turbine_shaft.stl",
    "03_turbine_stage_1_rotor.stl",
    "04_turbine_stage_2_rotor.stl",
    "05_turbine_stage_3_rotor.stl",
    "06_exhaust_cone.stl",
    "10_combustor_foot_fragment_aft_of_cut.stl",
]
for fn in unchanged:
    shutil.copy2(os.path.join(SRC_PARTS, fn), os.path.join(OUT_PARTS, fn))

# ---------------------------------------------------------------------------
# 2. Part 01: Revised Turbine Casing with gentle aft diffuser (Item 6)
#    Preserve Z <= 468.0 verbatim; replace Z=468.0..498.6 abrupt converging cone
#    with gentle outward diffuser R_in: 89.5 -> 92.0 mm, R_out: 99.5 -> 96.0 mm.
# ---------------------------------------------------------------------------
p01_orig = trimesh.load(os.path.join(SRC_PARTS, "01_turbine_casing_with_guide_vanes.stl"), force="mesh")
# Slice to keep Z <= 468.0
p01_front = trimesh.intersections.slice_mesh_plane(
    p01_orig, plane_normal=[0, 0, -1], plane_origin=[0, 0, 468.0], cap=False
)

# Gentle diffuser shell from Z=468.0 to Z=498.6 (cutaway Y <= 0)
diffuser_profile = [
    (89.5, 468.0),
    (99.5, 468.0),
    (96.0, 498.6),
    (92.0, 498.6),
]
p01_diffuser_shell = make_revolved_sector(diffuser_profile, -math.pi, 0.0, n_theta=72, closed_full=False)

# Matching bottom mounting foot under the diffuser (Z=468.0..498.6, Y=-111.5 to -90.0)
# Trapezoidal foot matching original X=[-49.5, 49.5] at Y=-111.5, narrowing slightly to meet outer shell
foot_xy_01 = [
    (-49.5, -111.5),
    (49.5, -111.5),
    (46.0, -88.0),
    (-46.0, -88.0),
]
p01_diffuser_foot = make_extruded_xy_prism(foot_xy_01, 468.0, 498.6)
# Clip foot so it doesn't protrude inside R_in=89.5: check max r of (46, -88) -> sqrt(46^2+88^2)=99.3, and at x=0 y=-88 -> r=88 < 89.5!
# Fix: curve the top of the foot along R=94.0 (strictly inside the shell wall between R_in=92 and R_out=96)!
def make_curved_foot(z0, z1, y_bot=-112.0, x_half_bot=49.5, r_top=94.0, n_arc=24):
    # Arc from x=-46 to +46 along circle r=r_top in Y<0
    th_left = -math.pi + math.acos(min(46.0 / r_top, 0.99))
    th_right = -math.acos(min(46.0 / r_top, 0.99))
    ths = np.linspace(th_right, th_left, n_arc)
    pts = [(-x_half_bot, y_bot), (x_half_bot, y_bot)]
    for th in ths:
        pts.append((r_top * math.cos(th), r_top * math.sin(th)))
    return make_extruded_xy_prism(pts, z0, z1)

p01_diffuser_foot = make_curved_foot(468.0, 498.6, y_bot=-111.5, x_half_bot=49.5, r_top=94.0)
p01_rev = trimesh.util.concatenate([p01_front, p01_diffuser_shell, p01_diffuser_foot])
p01_rev.export(os.path.join(OUT_PARTS, "01_turbine_casing_with_guide_vanes.stl"))
print("Saved 01_turbine_casing_with_guide_vanes.stl")

# ---------------------------------------------------------------------------
# 3. Part 07: Revised Afterburner Casing (Items 2, 3, 6, 8)
#    Z = 498.6 .. 825.0 mm (326.4 mm long), R_in = 92.0 mm, R_out = 96.0 mm
#    6 NACA 0018 faired struts at Z=502..524, inner hub half-ring R=26..29
#    Internal liner standoff ribs at Z=590..596 and Z=814..820
#    Matching curved bottom mounting base at Y=-112.0
# ---------------------------------------------------------------------------
Z_AB_START = 498.6
Z_AB_END = 825.0
R_SHELL_IN = 92.0
R_SHELL_OUT = 96.0

ab_shell = make_revolved_sector(
    [(R_SHELL_IN, Z_AB_START), (R_SHELL_OUT, Z_AB_START), (R_SHELL_OUT, Z_AB_END), (R_SHELL_IN, Z_AB_END)],
    -math.pi, 0.0, n_theta=96, closed_full=False
)

# Bottom mounting base (Y = -112.0, X = [-49.5, 49.5], Z = 498.6..825.0)
ab_foot = make_curved_foot(Z_AB_START, Z_AB_END, y_bot=-112.0, x_half_bot=49.5, r_top=94.0)

# Inner hub half-ring for struts (Z=502.0..524.0, R=26.0..29.0, chamfered LE/TE)
hub_ring = make_revolved_sector(
    [
        (26.0, 502.0), (27.5, 502.0), (29.0, 504.5),
        (29.0, 521.5), (27.5, 524.0), (26.0, 524.0)
    ],
    -math.pi, 0.0, n_theta=48, closed_full=False
)

# 6 NACA 0018 faired radial struts at -15, -45, -75, -105, -135, -165 deg
strut_angles_deg = [-15, -45, -75, -105, -135, -165]
struts = [
    make_radial_airfoil_strut(math.radians(a), r_start=27.5, r_end=93.5, z_le=502.0, chord=22.0, thickness_ratio=0.18, n_chord=20)
    for a in strut_angles_deg
]

# Liner support standoff pads (connecting shell R=92.0 to liner R_out=87.0 at Z=590..596 and Z=814..820)
standoffs = []
for z0, z1 in [(590.0, 596.0), (702.0, 708.0), (814.0, 820.0)]:
    for a in [-25, -90, -155]:
        th0 = math.radians(a - 2.5)
        th1 = math.radians(a + 2.5)
        standoffs.append(make_revolved_sector(
            [(87.0, z0), (92.5, z0), (92.5, z1), (87.0, z1)],
            th0, th1, n_theta=4, closed_full=False
        ))

p07_rev = trimesh.util.concatenate([ab_shell, ab_foot, hub_ring] + struts + standoffs)
p07_rev.export(os.path.join(OUT_PARTS, "07_afterburner_casing.stl"))
print("Saved 07_afterburner_casing.stl")

# ---------------------------------------------------------------------------
# 4. Part 12: Non-rotating Centerbody Fairing (Item 5)
#    Full 360 deg axisymmetric (like 06_exhaust_cone), clears R=8 shaft (Z<=519.9)
#    with R_bore=9.0 up to Z=522.0. Closes the open center through flameholder!
# ---------------------------------------------------------------------------
cb_profile = [
    # Inner bore for shaft clearance (R=9.0, Z=498.2..522.0), then closes to axis
    (9.0, 498.2),
    (13.0, 498.2),
    (19.5, 503.0),
    (26.0, 510.0),
    (26.0, 524.0),
    (23.5, 560.0),
    (20.0, 605.0),
    (20.0, 620.0),
    (13.0, 629.0),
    (3.0, 635.0),
    (0.01, 635.0),
    (0.01, 522.0),
    (9.0, 522.0),
]
p12_cb = make_revolved_sector(cb_profile, closed_full=True, n_theta=64)
p12_cb.export(os.path.join(OUT_PARTS, "12_afterburner_centerbody.stl"))
print(f"Saved 12_afterburner_centerbody.stl (watertight={p12_cb.is_watertight})")

# ---------------------------------------------------------------------------
# 5. Part 11: Perforated Combustion-Chamber Liner (Item 7)
#    Z = 590.0 .. 820.0 mm (230 mm long), R_in = 85.5 mm, R_out = 87.0 mm (t=1.5 mm)
#    Radial gap to outer casing R_in=92.0 mm is 5.0 mm (g/D = 5/171 = 0.029, matches NACA 0.027)
#    Perforations: 3.0 mm diameter holes on 8.0 mm pitch (open area = 11.0%, matches NACA 11.0%)
# ---------------------------------------------------------------------------
def build_perforated_liner(r_in=85.5, r_out=87.0, z_start=590.0, z_end=820.0,
                           hole_d=3.0, pitch_z=8.0, n_circ_cells=34, n_hole_sides=10,
                           margin_z=6.0):
    """
    Build a watertight cutaway (Y <= 0, theta in [-pi, 0]) perforated cylindrical shell.
    Arc length of half-circle at r_mid=86.25 is pi*86.25 = 270.96 mm.
    34 circumferential cells -> pitch_c = 270.96 / 34 = 7.97 mm (~8.0 mm!).
    """
    # Solid upstream & downstream unperforated margin bands (margin_z = 6 mm each)
    z_perf0 = z_start + margin_z
    z_perf1 = z_end - margin_z
    n_z_cells = int(round((z_perf1 - z_perf0) / pitch_z))
    dz = (z_perf1 - z_perf0) / n_z_cells
    dth = math.pi / n_circ_cells
    r_mid = 0.5 * (r_in + r_out)
    r_hole = hole_d / 2.0

    # Build one cell at a time with exact shared boundary vertices? Even cleaner: build each cell
    # in (theta, z) as a closed solid block with a hole, OR share vertices globally and merge_vertices!
    # Using exact quantized coordinates + trimesh process=True merges all shared vertices cleanly!
    verts = []
    faces = []

    def add_quad(p00, p10, p11, p01):
        base = len(verts)
        verts.extend([p00, p10, p11, p01])
        faces.append([base, base + 1, base + 2])
        faces.append([base, base + 2, base + 3])

    def cyl(r, th, z):
        return (r * math.cos(th), r * math.sin(th), z)

    # 1. Perforated cells: for each cell [th0, th1] x [z0, z1]
    # Map 8-point square boundary (corners + edge midpoints? Actually n_hole_sides=8 or 12 maps cleanly to 4 edges!)
    # With n_hole_sides = 12 (3 segments per edge of the square!), outer perimeter has 12 points and inner hole has 12 points!
    N = 12  # 3 per edge -> 1-to-1 quad ring between square perimeter and circular hole!
    # Square perimeter points in normalized cell coords u, v in [-0.5, 0.5], CCW starting from angle 0 (+u)
    # Wait: angle 0 is (+0.5, 0), let's sample 12 angles equally and project onto the unit square!
    ang_h = np.linspace(0, 2 * math.pi, N, endpoint=False)
    # Circle points in (du_mm, dv_mm)
    hc_u = r_hole * np.cos(ang_h)
    hc_v = r_hole * np.sin(ang_h)
    # Square perimeter points in normalized (-0.5..0.5) at exact same angles (project ray onto L_inf=0.5 square)
    ca = np.cos(ang_h)
    sa = np.sin(ang_h)
    scale = 0.5 / np.maximum(np.abs(ca), np.abs(sa))
    sq_u = ca * scale
    sq_v = sa * scale

    for iz in range(n_z_cells):
        z0 = z_perf0 + iz * dz
        zc = z0 + 0.5 * dz
        for it in range(n_circ_cells):
            th0 = -math.pi + it * dth
            thc = th0 + 0.5 * dth
            # Outer square ring & inner hole ring in (th, z)
            outer_th = thc + sq_u * dth
            outer_z = zc + sq_v * dz
            inner_th = thc + hc_u / r_mid
            inner_z = zc + hc_v

            base = len(verts)
            # 0..N-1: outer square @ r_out
            # N..2N-1: inner hole @ r_out
            # 2N..3N-1: outer square @ r_in
            # 3N..4N-1: inner hole @ r_in
            for k in range(N):
                verts.append(cyl(r_out, outer_th[k], outer_z[k]))
            for k in range(N):
                verts.append(cyl(r_out, inner_th[k], inner_z[k]))
            for k in range(N):
                verts.append(cyl(r_in, outer_th[k], outer_z[k]))
            for k in range(N):
                verts.append(cyl(r_in, inner_th[k], inner_z[k]))

            for k in range(N):
                kn = (k + 1) % N
                # Outer cylindrical surface (r_out, outward normal +r)
                # In (th, z) going CCW: (outer[k], outer[kn], inner[kn], inner[k]) has normal in +r
                o0, o1 = base + k, base + kn
                i0, i1 = base + N + k, base + N + kn
                faces.append([o0, o1, i1])
                faces.append([o0, i1, i0])
                # Inner cylindrical surface (r_in, outward normal -r)
                o0i, o1i = base + 2*N + k, base + 2*N + kn
                i0i, i1i = base + 3*N + k, base + 3*N + kn
                faces.append([o0i, i1i, o1i])
                faces.append([o0i, i0i, i1i])
                # Hole bore wall connecting r_out hole to r_in hole (normal pointing into hole center)
                faces.append([i0, i1, i1i])
                faces.append([i0, i1i, i0i])

            # Close cut edges at theta = -pi (it == 0) and theta = 0 (it == n_circ_cells - 1)
            # Edges on sq_u == -0.5 are k where sq_u[k] < -0.499 and sq_u[kn] < -0.499
            if it == 0:
                for k in range(N):
                    kn = (k + 1) % N
                    if sq_u[k] < -0.499 and sq_u[kn] < -0.499:
                        o0, o1 = base + k, base + kn
                        o0i, o1i = base + 2*N + k, base + 2*N + kn
                        faces.append([o0, o0i, o1i])
                        faces.append([o0, o1i, o1])
            if it == n_circ_cells - 1:
                for k in range(N):
                    kn = (k + 1) % N
                    if sq_u[k] > 0.499 and sq_u[kn] > 0.499:
                        o0, o1 = base + k, base + kn
                        o0i, o1i = base + 2*N + k, base + 2*N + kn
                        faces.append([o0, o0i, o1i])
                        faces.append([o0, o1i, o1])
            # Close Z boundaries at iz==0 and iz==n_z_cells-1
            if iz == 0:
                for k in range(N):
                    kn = (k + 1) % N
                    if sq_v[k] < -0.499 and sq_v[kn] < -0.499:
                        o0, o1 = base + k, base + kn
                        o0i, o1i = base + 2*N + k, base + 2*N + kn
                        faces.append([o0, o0i, o1i])
                        faces.append([o0, o1i, o1])
            if iz == n_z_cells - 1:
                for k in range(N):
                    kn = (k + 1) % N
                    if sq_v[k] > 0.499 and sq_v[kn] > 0.499:
                        o0, o1 = base + k, base + kn
                        o0i, o1i = base + 2*N + k, base + 2*N + kn
                        faces.append([o0, o0i, o1i])
                        faces.append([o0, o1i, o1])

    perf_mesh = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces, dtype=int), process=True)
    trimesh.repair.fix_normals(perf_mesh)

    # Add solid upstream & downstream margin rings so the liner has clean rigid rims
    ring_front = make_revolved_sector(
        [(r_in, z_start), (r_out, z_start), (r_out, z_perf0), (r_in, z_perf0)],
        -math.pi, 0.0, n_theta=n_circ_cells * 2, closed_full=False
    )
    ring_back = make_revolved_sector(
        [(r_in, z_perf1), (r_out, z_perf1), (r_out, z_end), (r_in, z_end)],
        -math.pi, 0.0, n_theta=n_circ_cells * 2, closed_full=False
    )
    full_liner = trimesh.util.concatenate([ring_front, perf_mesh, ring_back])
    n_holes = n_z_cells * n_circ_cells
    open_area_pct = 100.0 * (math.pi * r_hole**2) / (dz * (r_mid * dth))
    print(f"Perforated liner: {n_holes} holes (d={hole_d} mm, pitch_z={dz:.2f} mm, pitch_c={r_mid*dth:.2f} mm, open_area={open_area_pct:.1f}%)")
    return full_liner

p11_liner = build_perforated_liner()
p11_liner.export(os.path.join(OUT_PARTS, "11_perforated_liner.stl"))
print(f"Saved 11_perforated_liner.stl (verts={len(p11_liner.vertices)}, faces={len(p11_liner.faces)})")

# ---------------------------------------------------------------------------
# 6. Part 08: Revised V-Gutter Flame Holder (Item 4 + Item 5 integration)
#    Z = 605.0 .. 625.0 mm (20.0 mm deep), V-apex upstream at Z=605.0, open aft at Z=625.0
#    Two concentric V-gutters (w=9.0 mm, t=2.0 mm, 25.4 deg included angle):
#      Inner V-gutter: R = 31.0 .. 40.0 mm (apex at R=35.5)
#      Outer V-gutter: R = 58.0 .. 67.0 mm (apex at R=62.5)
#    Outer mounting rim: R = 83.5 .. 85.5 mm
#    3 radial V-gutter flame-propagation & support arms at -30, -90, -150 deg (width 4.0 mm)
# ---------------------------------------------------------------------------
Z_FH_LE = 605.0
Z_FH_TE = 625.0

def make_vgutter_ring(r_inner, r_outer, z_le, z_te, wall_t=2.0, n_theta=72):
    r_mid = 0.5 * (r_inner + r_outer)
    # V-shaped cross section in (r, z) with apex at (r_mid, z_le) and open legs at z_te
    # Outer V: (r_mid, z_le) -> (r_outer, z_te), (r_mid, z_le) -> (r_inner, z_te)
    # Inner offset V: apex shifted aft by wall_t / sin(half_angle)
    half_w = 0.5 * (r_outer - r_inner)
    dz = z_te - z_le
    half_ang = math.atan2(half_w, dz)
    dz_apex = wall_t / math.sin(half_ang)
    dr_leg = wall_t / math.cos(half_ang)
    prof = [
        (r_mid, z_le),
        (r_outer, z_te),
        (r_outer - dr_leg, z_te),
        (r_mid, z_le + dz_apex),
        (r_inner + dr_leg, z_te),
        (r_inner, z_te),
    ]
    return make_revolved_sector(prof, -math.pi, 0.0, n_theta=n_theta, closed_full=False)

fh_inner_ring = make_vgutter_ring(31.0, 40.0, Z_FH_LE, Z_FH_TE, wall_t=2.0, n_theta=72)
fh_outer_ring = make_vgutter_ring(58.0, 67.0, Z_FH_LE, Z_FH_TE, wall_t=2.0, n_theta=72)
fh_mount_rim = make_revolved_sector(
    [(83.5, Z_FH_LE + 2.0), (85.5, Z_FH_LE + 2.0), (85.5, Z_FH_TE), (83.5, Z_FH_TE)],
    -math.pi, 0.0, n_theta=72, closed_full=False
)
fh_arms = [
    make_radial_vgutter_arm(math.radians(a), r_start=20.2, r_end=84.5, z_apex=Z_FH_LE, z_te=Z_FH_TE, width=4.0, wall_t=1.4)
    for a in [-30, -90, -150]
]
p08_rev = trimesh.util.concatenate([fh_inner_ring, fh_outer_ring, fh_mount_rim] + fh_arms)
p08_rev.export(os.path.join(OUT_PARTS, "08_afterburner_flame_holder.stl"))

# Verify exact projected frontal blockage inside R=85.5 half-duct
tris_xy = p08_rev.vertices[p08_rev.faces][:, :, :2]
areas = 0.5 * np.abs((tris_xy[:,1,0]-tris_xy[:,0,0])*(tris_xy[:,2,1]-tris_xy[:,0,1]) - (tris_xy[:,2,0]-tris_xy[:,0,0])*(tris_xy[:,1,1]-tris_xy[:,0,1]))
polys = [Polygon(t).buffer(0) for t, a in zip(tris_xy, areas) if a > 1e-4]
fh_proj = unary_union([p for p in polys if p.is_valid and not p.is_empty])
half_duct = Polygon([(85.5*math.cos(t), 85.5*math.sin(t)) for t in np.linspace(-math.pi, 0, 181)])
half_cb = Polygon([(20.0*math.cos(t), 20.0*math.sin(t)) for t in np.linspace(-math.pi, 0, 91)])
half_annulus = half_duct.difference(half_cb)
blk_duct = 100.0 * fh_proj.intersection(half_duct).area / half_duct.area
blk_ann = 100.0 * fh_proj.intersection(half_annulus).area / half_annulus.area
print(f"Saved 08_afterburner_flame_holder.stl | Blockage: {blk_duct:.1f}% of R=85.5 duct, {blk_ann:.1f}% of annulus (outside R=20 centerbody)")

# ---------------------------------------------------------------------------
# 7. Parts 09 & 09b: Revised Variable Exhaust Nozzle (Item 9)
#    Z = 825.0 .. 885.0 mm (60.0 mm long), cutaway Y <= 0
#    09: Afterburning (Open) position -> R_exit = 78.0 mm (D=156 mm, A8=19,113 mm^2)
#    09b: Dry (Closed) position       -> R_exit = 66.0 mm (D=132 mm, A8=13,685 mm^2)
#    Area ratio A8_ab / A8_dry = 1.40 (+39.7%)
# ---------------------------------------------------------------------------
def build_variable_nozzle(r_exit, z_start=825.0, z_hinge=835.0, z_end=885.0, n_petals=7):
    meshes = []
    # 1. Mounting shroud & hinge collar (Z=825..837, R=92..96 + outer collar R=96..100)
    collar = make_revolved_sector(
        [
            (92.0, z_start), (96.0, z_start), (96.0, z_start + 3.0),
            (100.0, z_start + 5.0), (100.0, z_hinge + 2.0),
            (88.0, z_hinge + 2.0), (88.0, z_start + 4.0), (92.0, z_start)
        ],
        -math.pi, 0.0, n_theta=72, closed_full=False
    )
    meshes.append(collar)

    # 2. Primary convergent petals (7 petals in [-pi, 0]) + 6 overlapping seal flaps
    r_hinge_in = 85.5
    petal_t = 2.5
    dth = math.pi / n_petals  # ~25.71 deg per petal

    def make_petal(th_center, half_ang_in, half_ang_out, r0_in, r1_in, thickness, z0, z1):
        # Curved conical petal panel of 6 angular segments
        n_s = 6
        verts = []
        faces = []
        for iz, (z, r_in, ha) in enumerate([(z0, r0_in, half_ang_in), (z1, r1_in, half_ang_out)]):
            ths = np.linspace(th_center - ha, th_center + ha, n_s + 1)
            for th in ths:
                verts.append([r_in * math.cos(th), r_in * math.sin(th), z])
            for th in ths:
                verts.append([(r_in + thickness) * math.cos(th), (r_in + thickness) * math.sin(th), z])
        m_ring = 2 * (n_s + 1)
        # Inner surface (z0 -> z1)
        for k in range(n_s):
            a0, a1 = k, k + 1
            b0, b1 = m_ring + k, m_ring + k + 1
            faces.append([a0, b1, a1])
            faces.append([a0, b0, b1])
        # Outer surface
        off = n_s + 1
        for k in range(n_s):
            a0, a1 = off + k, off + k + 1
            b0, b1 = m_ring + off + k, m_ring + off + k + 1
            faces.append([a0, a1, b1])
            faces.append([a0, b1, b0])
        # End caps (z0 and z1)
        for k in range(n_s):
            faces.append([k, k + 1, off + k + 1])
            faces.append([k, off + k + 1, off + k])
            faces.append([m_ring + k, m_ring + off + k + 1, m_ring + k + 1])
            faces.append([m_ring + k, m_ring + off + k, m_ring + off + k + 1])
        # Side edges (k=0 and k=n_s)
        faces.append([0, off, m_ring + off])
        faces.append([0, m_ring + off, m_ring])
        faces.append([n_s, m_ring + n_s, m_ring + off + n_s])
        faces.append([n_s, m_ring + off + n_s, off + n_s])
        pm = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces, dtype=int), process=True)
        trimesh.repair.fix_normals(pm)
        return pm

    # Primary petals
    for i in range(n_petals):
        th_c = -math.pi + (i + 0.5) * dth
        # Petal spans 82% of sector at hinge, tapers slightly in angular width at exit as petals close
        ha0 = 0.44 * dth
        ha1 = 0.40 * dth
        meshes.append(make_petal(th_c, ha0, ha1, r_hinge_in, r_exit, petal_t, z_hinge, z_end))

        # Hinge lug + pin on outer face at z_hinge
        lug = make_revolved_sector(
            [(r_hinge_in + petal_t, z_hinge - 2.0), (101.5, z_hinge - 2.0),
             (101.5, z_hinge + 5.0), (r_hinge_in + petal_t, z_hinge + 5.0)],
            th_c - 0.04, th_c + 0.04, n_theta=3, closed_full=False
        )
        meshes.append(lug)

    # Overlapping inner seal flaps between adjacent primary petals (slightly smaller radius by 2.0 mm)
    for i in range(n_petals - 1):
        th_c = -math.pi + (i + 1.0) * dth
        ha0 = 0.22 * dth
        ha1 = 0.26 * dth
        meshes.append(make_petal(th_c, ha0, ha1, r_hinge_in + petal_t + 0.3, r_exit + petal_t + 0.3, 1.5, z_hinge + 1.0, z_end - 2.0))

    return trimesh.util.concatenate(meshes)

p09_open = build_variable_nozzle(r_exit=78.0)
p09_open.export(os.path.join(OUT_PARTS, "09_variable_exhaust_nozzle_afterburning_open.stl"))
p09_closed = build_variable_nozzle(r_exit=66.0)
p09_closed.export(os.path.join(OUT_PARTS, "09b_variable_exhaust_nozzle_dry_closed.stl"))

a8_ab = math.pi * 78.0**2
a8_dry = math.pi * 66.0**2
print(f"Saved 09 (Open/AB: R_exit=78.0, A8={a8_ab:.0f} mm^2) & 09b (Closed/Dry: R_exit=66.0, A8={a8_dry:.0f} mm^2), ratio={a8_ab/a8_dry:.2f}")

# ---------------------------------------------------------------------------
# 8. Assembled revised hot side (01..12, using 09_afterburning_open)
# ---------------------------------------------------------------------------
assembled_parts = [
    p01_rev,
    trimesh.load(os.path.join(OUT_PARTS, "02_turbine_shaft.stl"), force="mesh"),
    trimesh.load(os.path.join(OUT_PARTS, "03_turbine_stage_1_rotor.stl"), force="mesh"),
    trimesh.load(os.path.join(OUT_PARTS, "04_turbine_stage_2_rotor.stl"), force="mesh"),
    trimesh.load(os.path.join(OUT_PARTS, "05_turbine_stage_3_rotor.stl"), force="mesh"),
    trimesh.load(os.path.join(OUT_PARTS, "06_exhaust_cone.stl"), force="mesh"),
    p07_rev,
    p08_rev,
    p09_open,
    trimesh.load(os.path.join(OUT_PARTS, "10_combustor_foot_fragment_aft_of_cut.stl"), force="mesh"),
    p11_liner,
    p12_cb,
]
assembled = trimesh.util.concatenate(assembled_parts)
assembled.export(os.path.join(OUT_DIR, "00_hot_side_revised_assembled.stl"))
b = assembled.bounds
print(f"Saved 00_hot_side_revised_assembled.stl | bounds X:[{b[0,0]:.1f},{b[1,0]:.1f}] Y:[{b[0,1]:.1f},{b[1,1]:.1f}] Z:[{b[0,2]:.1f},{b[1,2]:.1f}] (len={b[1,2]-b[0,2]:.1f} mm)")
