
import os
import math
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/workspace/afterburner-revised"
PARTS_DIR = os.path.join(OUT_DIR, "parts")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

def load(name):
    return trimesh.load(os.path.join(PARTS_DIR, name), force="mesh")

parts = {
    "01_casing":   (load("01_turbine_casing_with_guide_vanes.stl"), (74, 108, 145)),
    "02_shaft":    (load("02_turbine_shaft.stl"),                   (160, 165, 175)),
    "03_r1":       (load("03_turbine_stage_1_rotor.stl"),           (110, 130, 155)),
    "04_r2":       (load("04_turbine_stage_2_rotor.stl"),           (110, 130, 155)),
    "05_r3":       (load("05_turbine_stage_3_rotor.stl"),           (110, 130, 155)),
    "06_cone":     (load("06_exhaust_cone.stl"),                    (60, 145, 95)),
    "07_ab":       (load("07_afterburner_casing.stl"),              (62, 95, 135)),
    "08_fh":       (load("08_afterburner_flame_holder.stl"),        (195, 78, 42)),
    "09_noz_open": (load("09_variable_exhaust_nozzle_afterburning_open.stl"), (120, 76, 150)),
    "09b_noz_dry": (load("09b_variable_exhaust_nozzle_dry_closed.stl"),       (165, 95, 175)),
    "10_foot":     (load("10_combustor_foot_fragment_aft_of_cut.stl"), (74, 108, 145)),
    "11_liner":    (load("11_perforated_liner.stl"),                (210, 165, 65)),
    "12_cb":       (load("12_afterburner_centerbody.stl"),          (48, 165, 145)),
}

def render_orthographic(mesh_color_list, cam_dir, up_hint, width=1200, height=750, bg=(247, 246, 241), title=""):
    """
    Fast, exact orthographic z-buffer rasterizer in NumPy + PIL.
    cam_dir: unit vector pointing FROM target TOWARD camera.
    """
    f = np.asarray(cam_dir, dtype=float)
    f = f / np.linalg.norm(f)
    u0 = np.asarray(up_hint, dtype=float)
    r = np.cross(u0, f)
    if np.linalg.norm(r) < 1e-6:
        u0 = np.array([1.0, 0.0, 0.0])
        r = np.cross(u0, f)
    r = r / np.linalg.norm(r)
    u = np.cross(f, r)

    # Collect all vertices to compute orthographic bounds
    all_v = np.vstack([m.vertices for m, _ in mesh_color_list])
    px_all = all_v @ r
    py_all = all_v @ u
    min_x, max_x = px_all.min(), px_all.max()
    min_y, max_y = py_all.min(), py_all.max()
    span_x = max(max_x - min_x, 1e-3)
    span_y = max(max_y - min_y, 1e-3)
    pad = 0.08
    scale = min((width * (1 - 2*pad)) / span_x, (height * (1 - 2*pad)) / span_y)
    cx = 0.5 * (min_x + max_x)
    cy = 0.5 * (min_y + max_y)

    img = np.full((height, width, 3), bg, dtype=np.uint8)
    zbuf = np.full((height, width), -1e18, dtype=np.float32)

    # Key light slightly above-right of camera + fill light
    light1 = 0.65 * f + 0.50 * u + 0.57 * r
    light1 /= np.linalg.norm(light1)
    light2 = 0.40 * f - 0.50 * u - 0.76 * r
    light2 /= np.linalg.norm(light2)

    for mesh, base_rgb in mesh_color_list:
        v = mesh.vertices
        faces = mesh.faces
        if len(faces) == 0:
            continue
        # Project all vertices
        sx = (v @ r - cx) * scale + width * 0.5
        sy = height * 0.5 - (v @ u - cy) * scale
        sz = v @ f  # larger sz = closer to camera

        tri_v = v[faces]
        e1 = tri_v[:, 1] - tri_v[:, 0]
        e2 = tri_v[:, 2] - tri_v[:, 0]
        nrm = np.cross(e1, e2)
        nlen = np.linalg.norm(nrm, axis=1, keepdims=True)
        valid = (nlen[:, 0] > 1e-8)
        nrm = nrm[valid] / nlen[valid]
        f_idx = faces[valid]

        # Two-sided shading (so cutaway non-watertight original meshes still render cleanly)
        ndotf = nrm @ f
        flip = ndotf < 0
        nrm_vis = np.where(flip[:, None], -nrm, nrm)

        d1 = np.clip(nrm_vis @ light1, 0.0, 1.0)
        d2 = np.clip(nrm_vis @ light2, 0.0, 1.0)
        shade = 0.24 + 0.62 * d1 + 0.18 * d2
        cols = np.clip(np.outer(shade, np.array(base_rgb, dtype=float)), 0, 255).astype(np.uint8)

        # Triangle screen coords
        x0, y0, z0 = sx[f_idx[:, 0]], sy[f_idx[:, 0]], sz[f_idx[:, 0]]
        x1, y1, z1 = sx[f_idx[:, 1]], sy[f_idx[:, 1]], sz[f_idx[:, 1]]
        x2, y2, z2 = sx[f_idx[:, 2]], sy[f_idx[:, 2]], sz[f_idx[:, 2]]

        # Bounding boxes
        bx0 = np.maximum(0, np.floor(np.minimum(np.minimum(x0, x1), x2)).astype(int))
        bx1 = np.minimum(width - 1, np.ceil(np.maximum(np.maximum(x0, x1), x2)).astype(int))
        by0 = np.maximum(0, np.floor(np.minimum(np.minimum(y0, y1), y2)).astype(int))
        by1 = np.minimum(height - 1, np.ceil(np.maximum(np.maximum(y0, y1), y2)).astype(int))

        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        nondeg = np.abs(area) > 0.05

        idxs = np.nonzero(nondeg & (bx1 >= bx0) & (by1 >= by0))[0]
        for k in idxs:
            ix0, ix1, iy0, iy1 = bx0[k], bx1[k], by0[k], by1[k]
            if ix1 == ix0 and iy1 == iy0:
                zm = max(z0[k], z1[k], z2[k])
                if zm > zbuf[iy0, ix0]:
                    zbuf[iy0, ix0] = zm
                    img[iy0, ix0] = cols[k]
                continue
            xs = np.arange(ix0, ix1 + 1, dtype=np.float32) + 0.5
            ys = np.arange(iy0, iy1 + 1, dtype=np.float32) + 0.5
            gx, gy = np.meshgrid(xs, ys)
            invA = 1.0 / area[k]
            w0 = ((x1[k] - gx) * (y2[k] - gy) - (y1[k] - gy) * (x2[k] - gx)) * invA
            w1 = ((x2[k] - gx) * (y0[k] - gy) - (y2[k] - gy) * (x0[k] - gx)) * invA
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(inside):
                continue
            gz = w0 * z0[k] + w1 * z1[k] + w2 * z2[k]
            sub_z = zbuf[iy0:iy1+1, ix0:ix1+1]
            upd = inside & (gz > sub_z)
            if np.any(upd):
                sub_z[upd] = gz[upd]
                img[iy0:iy1+1, ix0:ix1+1][upd] = cols[k]

    pil_img = Image.fromarray(img, mode="RGB")
    if title:
        draw = ImageDraw.Draw(pil_img)
        draw.text((16, 12), title, fill=(30, 35, 42))
    return pil_img

asm_list = [
    parts["01_casing"], parts["02_shaft"], parts["03_r1"], parts["04_r2"],
    parts["05_r3"], parts["06_cone"], parts["07_ab"], parts["08_fh"],
    parts["09_noz_open"], parts["10_foot"], parts["11_liner"], parts["12_cb"]
]

# 1. Side view (+X toward -X, Z left-to-right, Y up)
im1 = render_orthographic(asm_list, cam_dir=[-1, 0, 0], up_hint=[0, 1, 0], width=1300, height=620,
                          title="Revised Hot Side - Side View (Z: 365.3 -> 885.0 mm | Afterburning Nozzle Open)")
im1.save(os.path.join(RENDERS_DIR, "01_assembled_side.png"))
print("Rendered 01_assembled_side.png")

# 2. Top cutaway view (+Y looking down into cutaway, Z left-to-right)
im2 = render_orthographic(asm_list, cam_dir=[0, 1, 0], up_hint=[1, 0, 0], width=1300, height=620,
                          title="Revised Hot Side - Top Cutaway View (Blue: Casing/Struts | Gold: Perforated Liner | Teal: Centerbody | Red: V-Gutter FH | Purple: Nozzle)")
im2.save(os.path.join(RENDERS_DIR, "02_assembled_top_cutaway.png"))
print("Rendered 02_assembled_top_cutaway.png")

# 3. Flame holder end view (looking upstream from +Z toward -Z, without nozzle so FH/liner/struts/CB are clear)
ab_end_list = [parts["07_ab"], parts["11_liner"], parts["08_fh"], parts["12_cb"], parts["06_cone"]]
im3 = render_orthographic(ab_end_list, cam_dir=[0, 0, 1], up_hint=[0, 1, 0], width=900, height=780,
                          title="Flame Holder & Afterburner End View (Looking Upstream -Z)")
im3.save(os.path.join(RENDERS_DIR, "03_flame_holder_end_view.png"))
print("Rendered 03_flame_holder_end_view.png")

# 4. Flame holder + centerbody isometric close-up (upstream-pointing V-gutters!)
fh_iso_list = [parts["08_fh"], parts["12_cb"]]
im4 = render_orthographic(fh_iso_list, cam_dir=[0.65, 0.55, -0.52], up_hint=[0, 1, 0], width=950, height=750,
                          title="V-Gutter Flame Holder & Centerbody - Upstream Iso View (V-Apex Upstream at Z=605 mm)")
im4.save(os.path.join(RENDERS_DIR, "04_flame_holder_iso.png"))
print("Rendered 04_flame_holder_iso.png")

# 5. Longitudinal section at X = 0 (Z horizontal, Y vertical)
W, H = 1400, 620
sec_img = Image.new("RGB", (W, H), (250, 249, 245))
draw = ImageDraw.Draw(sec_img)
z_min, z_max = 355.0, 900.0
y_min, y_max = -125.0, 105.0
sc = min((W - 80) / (z_max - z_min), (H - 90) / (y_max - y_min))
def to_px(z, y):
    return (40 + (z - z_min) * sc, H - 45 - (y - y_min) * sc)

# Grid & axis line Y=0
draw.line([to_px(z_min, 0), to_px(z_max, 0)], fill=(195, 195, 195), width=1)
for z_tick in [365.3, 468.0, 498.6, 524.0, 590.0, 605.0, 625.0, 825.0, 885.0]:
    p0 = to_px(z_tick, y_min)
    p1 = to_px(z_tick, y_max)
    draw.line([p0, p1], fill=(225, 225, 220), width=1)
    draw.text((p0[0] - 14, H - 30), f"{z_tick:.0f}", fill=(90, 90, 90))

sec_parts = [
    ("01_casing", (50, 85, 130)),
    ("02_shaft",  (130, 135, 145)),
    ("06_cone",   (45, 140, 85)),
    ("07_ab",     (40, 75, 125)),
    ("11_liner",  (195, 140, 25)),
    ("12_cb",     (25, 150, 135)),
    ("08_fh",     (200, 55, 25)),
    ("09_noz_open", (115, 65, 155)),
]
for key, col in sec_parts:
    m = parts[key][0]
    sec = m.section(plane_origin=[0.01, 0, 0], plane_normal=[1, 0, 0])
    if sec is None:
        continue
    for ent in sec.entities:
        pts = sec.vertices[ent.points]
        for i in range(len(pts) - 1):
            p0 = to_px(pts[i, 2], pts[i, 1])
            p1 = to_px(pts[i+1, 2], pts[i+1, 1])
            draw.line([p0, p1], fill=col, width=2)

draw.text((16, 12), "Longitudinal Section X=0 (Z horizontal, Y vertical, mm) | Axis Y=0 dashed | Red: V-Gutter FH | Gold: Liner | Teal: Centerbody | Purple: Nozzle", fill=(25, 30, 35))
sec_img.save(os.path.join(RENDERS_DIR, "05_longitudinal_section_x0.png"))
print("Rendered 05_longitudinal_section_x0.png")

# 6. Nozzle comparison: Afterburning Open (R_exit=78) vs Dry Closed (R_exit=66)
im6_a = render_orthographic([parts["09_noz_open"]], cam_dir=[0, 0, 1], up_hint=[0, 1, 0], width=600, height=520,
                            title="09: Afterburning OPEN (R_exit=78 mm, A8=19,113 mm^2)")
im6_b = render_orthographic([parts["09b_noz_dry"]], cam_dir=[0, 0, 1], up_hint=[0, 1, 0], width=600, height=520,
                            title="09b: Dry CLOSED (R_exit=66 mm, A8=13,685 mm^2)")
im6_c = render_orthographic([parts["09_noz_open"]], cam_dir=[-1, 0, 0], up_hint=[0, 1, 0], width=600, height=400,
                            title="Open (Afterburning) Side - 8.5 deg convergence")
im6_d = render_orthographic([parts["09b_noz_dry"]], cam_dir=[-1, 0, 0], up_hint=[0, 1, 0], width=600, height=400,
                            title="Closed (Dry) Side - 22.2 deg convergence")
comp = Image.new("RGB", (1200, 920), (247, 246, 241))
comp.paste(im6_a, (0, 0))
comp.paste(im6_b, (600, 0))
comp.paste(im6_c, (0, 520))
comp.paste(im6_d, (600, 520))
comp.save(os.path.join(RENDERS_DIR, "06_nozzle_open_vs_closed.png"))
print("Rendered 06_nozzle_open_vs_closed.png")
