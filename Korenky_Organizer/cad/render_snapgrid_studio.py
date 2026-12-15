#!/usr/bin/env python3
"""
High-craft per-pixel Z-buffered studio renderer for Korenky_Organizer Snap-Grid system.
Renders 4 multi-angle studio images + 256x256 3MF thumbnail directly from the watertight STLs.
"""

import math
import os
import shutil
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/home/vyzirac/git/3D-printing/Korenky_Organizer"
STL_DIR = os.path.join(BASE_DIR, "stl")
RENDER_DIR = os.path.join(BASE_DIR, "renders")
ARTIFACT_DIR = "/home/vyzirac/.gemini/antigravity/brain/f4cc669b-1c77-4394-9cc9-b7bf14e8dfdc"
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(ARTIFACT_DIR, exist_ok=True)

W = 210.0
PITCH_Y = 114.0
FRONT_BACK_XS = [52.5, 157.5]
SIDE_YS = [50.0, 92.0]


# ---------------------------------------------------------------------------
# Binary STL Reader & Transforms
# ---------------------------------------------------------------------------
def load_stl(path: str):
    with open(path, "rb") as f:
        header = f.read(80)
        n_tris = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tris * 50)
    dt = np.dtype([
        ("normal", "<f4", (3,)),
        ("v", "<f4", (3, 3)),
        ("attr", "<u2"),
    ])
    arr = np.frombuffer(raw, dtype=dt)
    tris = arr["v"].astype(np.float32).copy()
    # Recompute exact geometric normals
    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    n = np.cross(e1, e2)
    nl = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / np.maximum(nl, 1e-8)
    return tris, n


def transform_mesh(tris, norms, translate=(0.0, 0.0, 0.0), rot_x=0.0, rot_y=0.0, rot_z=0.0):
    t = tris.copy()
    n = norms.copy()
    R = np.eye(3, dtype=np.float32)
    if rot_x:
        a = math.radians(rot_x)
        c, s = math.cos(a), math.sin(a)
        R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=np.float32) @ R
    if rot_y:
        a = math.radians(rot_y)
        c, s = math.cos(a), math.sin(a)
        R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float32) @ R
    if rot_z:
        a = math.radians(rot_z)
        c, s = math.cos(a), math.sin(a)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=np.float32) @ R
    t = np.einsum("ij,nkj->nki", R, t) + np.array(translate, dtype=np.float32)
    n = np.einsum("ij,nj->ni", R, n)
    return t, n


def make_box_mesh(x0, x1, y0, y1, z0, z1):
    verts = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ], dtype=np.float32)
    idx = [
        (0, 2, 1), (0, 3, 2),
        (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4),
        (1, 2, 6), (1, 6, 5),
        (2, 3, 7), (2, 7, 6),
        (3, 0, 4), (3, 4, 7),
    ]
    tris = np.array([[verts[a], verts[b], verts[c]] for a, b, c in idx], dtype=np.float32)
    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    n = np.cross(e1, e2)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    return tris, n


def make_cyl_mesh(r, length, segs=36, origin=(0, 0, 0)):
    """Cylinder along +Y starting at origin."""
    ox, oy, oz = origin
    tris = []
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        p0 = [ox + r * math.cos(a0), oy, oz + r * math.sin(a0)]
        p1 = [ox + r * math.cos(a1), oy, oz + r * math.sin(a1)]
        q0 = [ox + r * math.cos(a0), oy + length, oz + r * math.sin(a0)]
        q1 = [ox + r * math.cos(a1), oy + length, oz + r * math.sin(a1)]
        c0 = [ox, oy, oz]
        c1 = [ox, oy + length, oz]
        tris.append([p0, q0, q1])
        tris.append([p0, q1, p1])
        tris.append([c0, p1, p0])
        tris.append([c1, q0, q1])
    tris = np.array(tris, dtype=np.float32)
    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    n = np.cross(e1, e2)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    return tris, n


def make_pepco_bottle_meshes(xc, y_offset=0.0, x_offset=0.0):
    ramp_deg = math.degrees(math.atan2(26.9, 116.0))
    tg, ng = make_box_mesh(-22.5, 22.5, 0.0, 84.0, 0.0, 46.0)
    tn, nn = make_cyl_mesh(17.5, 10.0, 28, (0, 84.0, 23.0))
    tc, nc = make_cyl_mesh(23.5, 18.0, 32, (0, 94.0, 23.0))
    tg = np.concatenate([tg, tn], axis=0)
    ng = np.concatenate([ng, nn], axis=0)
    tg, ng = transform_mesh(tg, ng, translate=(xc + x_offset, 4.4 + y_offset, 3.15), rot_x=ramp_deg)
    tc, nc = transform_mesh(tc, nc, translate=(xc + x_offset, 4.4 + y_offset, 3.15), rot_x=ramp_deg)
    return (tg, ng), (tc, nc)


# ---------------------------------------------------------------------------
# Exact Per-Pixel Z-Buffer Studio Rasterizer (2x SSAA + Crease Darkening)
# ---------------------------------------------------------------------------
def rasterize_scene(
    items,
    elev_deg: float,
    azim_deg: float,
    width: int = 900,
    height: int = 680,
    bg=(244, 243, 240),
    fill_ratio: float = 0.84,
    ssaa: int = 2,
    center_override=None,
    span_override=None,
    draw_edges: bool = True,
):
    """
    items: list of (tris, norms, rgb_tuple, alpha_float)
      Opaque items (alpha >= 0.99) rendered first into exact z-buffer.
      Translucent items (alpha < 0.99) alpha-blended back-to-front against z-buffer!
    """
    W_hi, H_hi = width * ssaa, height * ssaa

    all_t_ref = np.concatenate([it[0] for it in items], axis=0)
    if center_override is not None:
        center = np.array(center_override, dtype=np.float32)
    else:
        center = (all_t_ref.min(axis=(0, 1)) + all_t_ref.max(axis=(0, 1))) * 0.5

    el, az = math.radians(elev_deg), math.radians(azim_deg)
    cam_dir = np.array([
        math.cos(el) * math.cos(az),
        math.cos(el) * math.sin(az),
        math.sin(el),
    ], dtype=np.float32)
    up_world = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    if abs(float(np.dot(cam_dir, up_world))) > 0.99:
        up_world = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    right = np.cross(up_world, cam_dir)
    right /= np.linalg.norm(right)
    up = np.cross(cam_dir, right)

    # Studio 3-point lighting (warm key, cool fill, crisp rim)
    l_key = cam_dir * 0.62 + up * 0.62 - right * 0.48
    l_key /= np.linalg.norm(l_key)
    l_fill = cam_dir * 0.40 - up * 0.15 + right * 0.90
    l_fill /= np.linalg.norm(l_fill)
    l_rim = -cam_dir * 0.35 + up * 0.85 + right * 0.38
    l_rim /= np.linalg.norm(l_rim)
    h_key = l_key + cam_dir
    h_key /= np.linalg.norm(h_key)

    # Compute screen bounds
    tc_ref = all_t_ref - center
    rx = np.tensordot(tc_ref, right, axes=([2], [0]))
    ry = np.tensordot(tc_ref, up, axes=([2], [0]))
    cx_2d = 0.5 * (float(rx.min()) + float(rx.max()))
    cy_2d = 0.5 * (float(ry.min()) + float(ry.max()))
    if span_override is not None:
        scale = min(W_hi, H_hi) * fill_ratio / span_override
    else:
        span_x = max(float(rx.max() - rx.min()), 1e-3)
        span_y = max(float(ry.max() - ry.min()), 1e-3)
        scale = min((W_hi * fill_ratio) / span_x, (H_hi * fill_ratio) / span_y)

    color_buf = np.empty((H_hi, W_hi, 3), dtype=np.float32)
    color_buf[:, :] = np.array(bg, dtype=np.float32)
    z_buf = np.full((H_hi, W_hi), -1e9, dtype=np.float32)
    norm_buf = np.zeros((H_hi, W_hi, 3), dtype=np.float32)
    id_buf = np.full((H_hi, W_hi), -1, dtype=np.int32)

    def shade(norms, base_col):
        d1 = np.clip(np.dot(norms, l_key), 0.0, 1.0)
        d2 = np.clip(np.dot(norms, l_fill), 0.0, 1.0)
        d3 = np.clip(np.dot(norms, l_rim), 0.0, 1.0)
        spec = np.power(np.clip(np.dot(norms, h_key), 0.0, 1.0), 28.0) * 0.24
        bc = np.array(base_col, dtype=np.float32)
        warm = np.array([1.03, 1.00, 0.96], dtype=np.float32)
        cool = np.array([0.92, 0.96, 1.04], dtype=np.float32)
        col = (
            bc * 0.26
            + bc * warm * (0.64 * d1[:, None])
            + bc * cool * (0.22 * d2[:, None])
            + bc * (0.12 * d3[:, None])
            + 255.0 * spec[:, None]
        )
        return np.clip(col, 0.0, 255.0)

    def raster_tris(tris, norms, cols, obj_id, alpha=1.0, backface_cull=True):
        tc = tris - center
        x2d = np.tensordot(tc, right, axes=([2], [0]))
        y2d = np.tensordot(tc, up, axes=([2], [0]))
        z2d = np.tensordot(tc, cam_dir, axes=([2], [0]))

        facing = np.dot(norms, cam_dir)
        if backface_cull:
            vis = facing > -0.02
            x2d, y2d, z2d = x2d[vis], y2d[vis], z2d[vis]
            norms, cols = norms[vis], cols[vis]

        px = (x2d - cx_2d) * scale + W_hi * 0.5
        py = H_hi * 0.5 - (y2d - cy_2d) * scale

        # For translucent, sort back-to-front
        if alpha < 0.99:
            order = np.argsort(z2d.mean(axis=1))
        else:
            order = range(len(px))

        for i in order:
            x0, x1, x2 = float(px[i, 0]), float(px[i, 1]), float(px[i, 2])
            y0, y1, y2 = float(py[i, 0]), float(py[i, 1]), float(py[i, 2])
            z0, z1, z2 = float(z2d[i, 0]), float(z2d[i, 1]), float(z2d[i, 2])

            minx = max(0, int(math.floor(min(x0, x1, x2))))
            maxx = min(W_hi - 1, int(math.ceil(max(x0, x1, x2))))
            miny = max(0, int(math.floor(min(y0, y1, y2))))
            maxy = min(H_hi - 1, int(math.ceil(max(y0, y1, y2))))
            if minx > maxx or miny > maxy:
                continue

            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-4:
                continue

            xs = np.arange(minx, maxx + 1, dtype=np.float32) + 0.5
            ys = np.arange(miny, maxy + 1, dtype=np.float32) + 0.5
            gx, gy = np.meshgrid(xs, ys)

            inv_a = 1.0 / area
            w0 = ((x1 - gx) * (y2 - gy) - (x2 - gx) * (y1 - gy)) * inv_a
            w1 = ((x2 - gx) * (y0 - gy) - (x0 - gx) * (y2 - gy)) * inv_a
            w2 = 1.0 - w0 - w1

            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(inside):
                continue

            zz = w0 * z0 + w1 * z1 + w2 * z2
            sub_z = z_buf[miny:maxy + 1, minx:maxx + 1]
            mask = inside & (zz > sub_z)
            if not np.any(mask):
                continue

            if alpha >= 0.99:
                sub_z[mask] = zz[mask]
                color_buf[miny:maxy + 1, minx:maxx + 1][mask] = cols[i]
                norm_buf[miny:maxy + 1, minx:maxx + 1][mask] = norms[i]
                id_buf[miny:maxy + 1, minx:maxx + 1][mask] = obj_id
            else:
                # Translucent overlay on top of opaque z-buffer (do not overwrite opaque z)
                sub_c = color_buf[miny:maxy + 1, minx:maxx + 1]
                sub_c[mask] = sub_c[mask] * (1.0 - alpha) + cols[i] * alpha

    # Pass 1: opaque meshes
    for oid, (tris, norms, rgb, alpha) in enumerate(items):
        if alpha >= 0.99:
            cols = shade(norms, rgb)
            raster_tris(tris, norms, cols, oid, alpha=1.0, backface_cull=True)

    # Subtle studio edge/crease emphasis on opaque buffer (like CAD studio render!)
    if draw_edges:
        # Normal discontinuity + object-ID boundary + depth silhouette
        dn_x = np.linalg.norm(norm_buf[:, 1:] - norm_buf[:, :-1], axis=2)
        dn_y = np.linalg.norm(norm_buf[1:, :] - norm_buf[:-1, :], axis=2)
        di_x = (id_buf[:, 1:] != id_buf[:, :-1])
        di_y = (id_buf[1:, :] != id_buf[:-1, :])
        dz_x = np.abs(z_buf[:, 1:] - z_buf[:, :-1]) > 2.2
        dz_y = np.abs(z_buf[1:, :] - z_buf[:-1, :]) > 2.2

        edge = np.zeros((H_hi, W_hi), dtype=np.float32)
        ex = ((dn_x > 0.42) | di_x | dz_x) & ((id_buf[:, 1:] >= 0) | (id_buf[:, :-1] >= 0))
        ey = ((dn_y > 0.42) | di_y | dz_y) & ((id_buf[1:, :] >= 0) | (id_buf[:-1, :] >= 0))
        edge[:, 1:] = np.maximum(edge[:, 1:], ex.astype(np.float32))
        edge[1:, :] = np.maximum(edge[1:, :], ey.astype(np.float32))
        color_buf *= (1.0 - 0.30 * edge[:, :, None])

    # Pass 2: translucent meshes (glass bottles!)
    for oid, (tris, norms, rgb, alpha) in enumerate(items):
        if alpha < 0.99:
            cols = shade(norms, rgb)
            raster_tris(tris, norms, cols, oid, alpha=alpha, backface_cull=True)

    # Downsample SSAA cleanly
    img_hi = Image.fromarray(np.clip(color_buf, 0, 255).astype(np.uint8), mode="RGB")
    if ssaa > 1:
        return img_hi.resize((width, height), Image.Resampling.LANCZOS)
    return img_hi


def get_font(size=20, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def add_header(img: Image.Image, title: str, subtitle: str = "", bg=(244, 243, 240)):
    pad_top = 64 if subtitle else 44
    out = Image.new("RGB", (img.width, img.height + pad_top), bg)
    out.paste(img, (0, pad_top))
    d = ImageDraw.Draw(out)
    d.text((22, 12), title, fill=(32, 35, 42), font=get_font(21, bold=True))
    if subtitle:
        d.text((22, 39), subtitle, fill=(95, 100, 110), font=get_font(14, bold=False))
    return out


# ---------------------------------------------------------------------------
# Cross-Section Engineering Diagram (Exact Parametric Dimensions!)
# ---------------------------------------------------------------------------
def render_cross_section(out_path: str):
    """Exact 2D CAD cross-section through the 45-deg Snap-Grid tooth & female detent groove."""
    W_img, H_img = 1240, 620
    bg = (248, 247, 244)
    img = Image.new("RGB", (W_img, H_img), bg)
    d = ImageDraw.Draw(img)

    f_title = get_font(22, bold=True)
    f_sub = get_font(15, bold=False)
    f_lbl = get_font(15, bold=True)
    f_dim = get_font(14, bold=False)

    d.text((28, 18), "Řez zacvakávacím zámkem (45° Z-lock — 100 % bez podpor na 0.6 mm ObXidian PETG)", fill=(30, 34, 40), font=f_title)
    d.text((28, 48), "Čtverec 34×34×2.90 mm | XY vůle jen 0.10 mm | Aktivní předpětí pružiny 0.05 mm (nulový vakl) | 0 dlouhých mostů", fill=(90, 96, 108), font=f_sub)

    # Coordinate mapping: X in [10.0 .. 23.0] mm, Z in [-1.2 .. 9.0] mm
    scale = 48.0  # px per mm
    ox = 80.0 - 10.0 * scale
    oz = 530.0  # Z = 0 line

    def pt(x_mm, z_mm):
        return (ox + x_mm * scale, oz - z_mm * scale)

    # Grid lines (subtle)
    for xmm in range(10, 24):
        xpx = pt(xmm, 0)[0]
        d.line([(xpx, 95), (xpx, 560)], fill=(232, 230, 225), width=1)
    for zmm in range(0, 9):
        zpx = pt(10, zmm)[1]
        d.line([(65, zpx), (720, zpx)], fill=(232, 230, 225), width=1)

    # Floor line Z = 0
    d.line([(50, oz), (740, oz)], fill=(120, 125, 135), width=2)
    d.text((52, oz + 8), "Z = 0.0 mm (dno šuplíku / podložka tiskárny)", fill=(90, 95, 105), font=f_dim)

    # 1. Module solid wall (right side: X >= 17.10 mm, with 45-deg groove & 45-deg vaulted ceiling!)
    mod_poly = [
        pt(17.55, 0.00),
        pt(17.10, 0.45),
        pt(17.10, 0.65),
        pt(17.95, 1.50),
        pt(17.95, 1.95),
        pt(17.10, 2.80),
        pt(17.10, 3.05),
        pt(12.60, 7.55),   # 45-deg vaulted roof!
        pt(10.20, 7.55),
        pt(10.20, 8.60),
        pt(22.50, 8.60),
        pt(22.50, 0.00),
    ]
    d.polygon(mod_poly, fill=(84, 92, 106), outline=(42, 47, 56), width=3)

    # 2. PETG Snap-Grid Square: rigid inner ring (X = 10.2..12.2) + cantilever spring arm (15.7..17.0) + 45-deg tooth (to 18.00)
    ring_poly = [pt(10.2, 0.0), pt(12.2, 0.0), pt(12.2, 2.90), pt(10.2, 2.90)]
    d.polygon(ring_poly, fill=(235, 118, 42), outline=(145, 62, 12), width=3)

    arm_tooth_poly = [
        pt(15.70, 0.00),
        pt(17.00, 0.00),
        pt(17.00, 0.60),
        pt(18.00, 1.60),
        pt(18.00, 1.85),
        pt(17.00, 2.85),
        pt(17.00, 2.90),
        pt(15.70, 2.90),
    ]
    d.polygon(arm_tooth_poly, fill=(242, 126, 48), outline=(145, 62, 12), width=3)

    # Flex air-gap arrow between 12.20 and 15.70
    gy = pt(13.95, 1.45)[1]
    d.line([(pt(12.25, 1.45)[0], gy), (pt(15.65, 1.45)[0], gy)], fill=(35, 120, 175), width=2)
    d.text((pt(12.40, 2.15)[0], pt(12.40, 2.15)[1]), "3.5 mm vůle\npro pružení", fill=(28, 98, 148), font=f_dim)

    # Labels inside solids
    d.text((pt(18.5, 4.6)[0], pt(18.5, 4.6)[1]), "MODUL KOŘENEK\n(PETG 0.6 mm)", fill=(240, 244, 250), font=f_lbl)
    d.text((pt(11.6, 8.2)[0], pt(11.6, 8.2)[1]), "45° samonosná klenba (max most 12–21 mm = 0 podpor!)", fill=(240, 244, 250), font=f_dim)

    # Callout annotations on right side
    rx = 770
    callouts = [
        ("1. Nulový vakl — aktivní předpětí",
         "Vůle v XY ztažena na 0.10 mm/stranu. Zuby mají\n0.05 mm lehké pružinové předpětí ze všech 4 stran\n-> automaticky vymezí výrobní toleranci bez vaklu.",
         (225, 102, 28)),
        ("2. 100 % bez podpor (ověřeno v PrusaSliceru)",
         "Přední kapsy otevřené = 0 mm most. Zadní/boční\nkapsy mají 45° klenbu (most jen 12–21 mm).\nZuby mají max. 45° převis = nulové podpory.",
         (48, 112, 172)),
        ("3. Pevné zamčení v X, Y i Z",
         "8 pružných ramen na jednom 34×34 mm čtverci\n(4 v každém modulu). Při zvednutí kořenek nevypadne,\nv tahu od sebe se ramena namáhají čistým tahem.",
         (52, 138, 78)),
        ("4. +0.0 mm k výšce organizéru",
         "Výška čtverce 2.90 mm je pod nejnižším místem\nrampy (3.00 mm). Nulová kolize s lahvičkami\nPepco (přední hrana drží 65 % šířky každé lahvičky).",
         (95, 76, 145)),
    ]
    yy = 105
    for heading, body, col in callouts:
        d.rounded_rectangle([rx, yy, W_img - 28, yy + 105], radius=10, fill=(255, 255, 255), outline=col, width=2)
        d.rectangle([rx, yy, rx + 8, yy + 105], fill=col)
        d.text((rx + 20, yy + 10), heading, fill=col, font=f_lbl)
        d.text((rx + 20, yy + 35), body, fill=(52, 56, 64), font=f_dim)
        yy += 118

    # Dimension arrows on diagram
    d.line([pt(18.00, 1.72), pt(18.45, 1.72)], fill=(255, 190, 140), width=2)
    d.text((pt(18.55, 2.25)[0], pt(18.55, 2.25)[1]), "Zub 18.00 / Drážka 17.95\n(0.05 mm předpětí, +0.90 mm)", fill=(255, 220, 190), font=f_dim)

    # Height 2.90 mm
    d.line([pt(15.70, 2.90), pt(14.6, 2.90)], fill=(180, 75, 15), width=2)
    d.text((pt(13.2, 3.35)[0], pt(13.2, 3.35)[1]), "H = 2.90 mm", fill=(180, 75, 15), font=f_lbl)

    img.save(out_path)
    print("Saved cross-section:", out_path)


# ---------------------------------------------------------------------------
# Main Gallery Generation
# ---------------------------------------------------------------------------
def main():
    mod_t, mod_n = load_stl(os.path.join(STL_DIR, "Korenky_Organizer_Nested.stl"))
    sq_t, sq_n = load_stl(os.path.join(STL_DIR, "Korenky_SnapGrid_Square.stl"))

    COL_SLATE = (72, 78, 88)       # Prusament PETG Anthracite / Galaxy Black
    COL_BLUE = (74, 118, 162)      # Contrasting module #2 (Steel Blue)
    COL_TEAL = (64, 134, 132)      # Contrasting module #3
    COL_WARM = (102, 108, 118)     # Contrasting module #4
    COL_ORANGE = (238, 118, 36)    # Prusa Orange PETG Snap-Grid Square!
    COL_GLASS = (170, 215, 226)    # Pepco glass bottle (translucent)
    COL_BAMBOO = (204, 166, 110)   # Bamboo cap

    # -----------------------------------------------------------------------
    # RENDER 1: Snap-Grid Square Detail (2-panel: Iso Hero + Top Plan)
    # -----------------------------------------------------------------------
    p1_iso = rasterize_scene(
        [(sq_t, sq_n, COL_ORANGE, 1.0)],
        elev_deg=34, azim_deg=38, width=640, height=580, fill_ratio=0.78
    )
    p1_top = rasterize_scene(
        [(sq_t, sq_n, COL_ORANGE, 1.0)],
        elev_deg=88, azim_deg=-90, width=560, height=580, fill_ratio=0.76
    )
    comp1 = Image.new("RGB", (1200, 580), (244, 243, 240))
    comp1.paste(p1_iso, (0, 0))
    comp1.paste(p1_top, (640, 0))
    d1 = ImageDraw.Draw(comp1)
    d1.line([(640, 20), (640, 560)], fill=(215, 212, 206), width=2)
    d1.text((22, 540), "Izometrie — 45° samonosné zuby a 2×2 tuhá mřížka", fill=(70, 75, 85), font=get_font(15, True))
    d1.text((662, 540), "Pohled shora — 34 × 34 × 2.90 mm (8 ramen, 90° symetrie)", fill=(70, 75, 85), font=get_font(15, True))
    r1 = add_header(
        comp1,
        "1. Nový PETG zacvakávací mřížkový čtverec (34 × 34 × 2.90 mm)",
        "1 univerzální díl pro podélné i příčné spoje | 5.9× větší plocha než stará 14 mm spojka | 100 % bez podpor (0.6 mm ObXidian)"
    )
    p_r1 = os.path.join(RENDER_DIR, "01_snapgrid_square_detail.png")
    r1.save(p_r1)
    print("Saved:", p_r1)

    # -----------------------------------------------------------------------
    # RENDER 2: Underside View — Flipped Modules + Exploded & Seated Squares
    # -----------------------------------------------------------------------
    # Flip 2 nested modules upside down (rot_x=180) so Z=0 bottom pockets face UP!
    m1_t, m1_n = transform_mesh(mod_t, mod_n, translate=(0, 0, 0))
    m2_t, m2_n = transform_mesh(mod_t, mod_n, translate=(0, PITCH_Y, 0))
    # Rotate whole assembly around X=180 so bottom pockets are clearly visible on top!
    m1u_t, m1u_n = transform_mesh(m1_t, m1_n, rot_x=180)
    m2u_t, m2u_n = transform_mesh(m2_t, m2_n, rot_x=180)

    # Left FB seam square (X=52.5, Y=114): SEATED FLUSH!
    sq_seated_t, sq_seated_n = transform_mesh(sq_t, sq_n, translate=(52.5, PITCH_Y, 0.0))
    sq_seated_t, sq_seated_n = transform_mesh(sq_seated_t, sq_seated_n, rot_x=180)

    # Right FB seam square (X=157.5, Y=114): EXPLODED +22 mm ABOVE pocket (showing click-in direction!)
    sq_expl_t, sq_expl_n = transform_mesh(sq_t, sq_n, translate=(157.5, PITCH_Y, -22.0))
    sq_expl_t, sq_expl_n = transform_mesh(sq_expl_t, sq_expl_n, rot_x=180)

    # Also show 1 side square exploded at X=210, Y=47 to show side-to-side mounting!
    sq_side_t, sq_side_n = transform_mesh(sq_t, sq_n, translate=(W, SIDE_YS[0], -18.0))
    sq_side_t, sq_side_n = transform_mesh(sq_side_t, sq_side_n, rot_x=180)

    img2_raw = rasterize_scene(
        [
            (m1u_t, m1u_n, COL_SLATE, 1.0),
            (m2u_t, m2u_n, COL_BLUE, 1.0),
            (sq_seated_t, sq_seated_n, COL_ORANGE, 1.0),
            (sq_expl_t, sq_expl_n, COL_ORANGE, 1.0),
            (sq_side_t, sq_side_n, COL_ORANGE, 1.0),
        ],
        elev_deg=36, azim_deg=-42, width=1200, height=700, fill_ratio=0.84
    )
    d2 = ImageDraw.Draw(img2_raw)
    d2.rounded_rectangle([24, 622, 435, 680], radius=8, fill=(255, 255, 255), outline=COL_ORANGE, width=2)
    d2.text((38, 632), "Vlevo: čtverec ZACVAKNUTÝ zároveň (Z = 0)", fill=(180, 72, 14), font=get_font(15, True))
    d2.text((38, 654), "Vpravo & na boku: rozstřel před zacvaknutím", fill=(65, 70, 80), font=get_font(14, False))
    r2 = add_header(
        img2_raw,
        "2. Pohled zespodu — kapsy protikusu a zacvaknutí PETG čtverců",
        "Moduly otočené dnem vzhůru: prázdné kapsy se 45° náběhy, 1 čtverec zacvaknutý zároveň + 2 čtverce v rozstřelu"
    )
    p_r2 = os.path.join(RENDER_DIR, "02_underside_pockets_and_snap.png")
    r2.save(p_r2)
    print("Saved:", p_r2)

    # -----------------------------------------------------------------------
    # RENDER 3: Exact Cross-Section Diagram of 45° Z-Lock Latch
    # -----------------------------------------------------------------------
    p_r3 = os.path.join(RENDER_DIR, "03_cross_section_latch_mechanism.png")
    render_cross_section(p_r3)

    # -----------------------------------------------------------------------
    # RENDER 4: Full 2x2 Array (4 Modules = 16 Spice Jars) + Locked Squares
    # -----------------------------------------------------------------------
    scene4 = []
    mod_colors = [
        (0.0, 0.0, COL_SLATE),
        (0.0, PITCH_Y, COL_BLUE),
        (W, 0.0, COL_TEAL),
        (W, PITCH_Y, COL_WARM),
    ]
    for dx, dy, col in mod_colors:
        mt, mn = transform_mesh(mod_t, mod_n, translate=(dx, dy, 0.0))
        scene4.append((mt, mn, col, 1.0))

    # All 8 interior connecting PETG squares seated flush!
    sq_positions = [
        # Front-to-back seam (left column)
        (52.5, PITCH_Y), (157.5, PITCH_Y),
        # Front-to-back seam (right column)
        (W + 52.5, PITCH_Y), (W + 157.5, PITCH_Y),
        # Left-to-right seam (front row)
        (W, SIDE_YS[0]), (W, SIDE_YS[1]),
        # Left-to-right seam (back row)
        (W, PITCH_Y + SIDE_YS[0]), (W, PITCH_Y + SIDE_YS[1]),
        # Plus 2 exposed squares on front edge of front-left module so user sees front open-top pockets!
        (52.5, 0.0), (157.5, 0.0),
    ]
    for sx, sy in sq_positions:
        st, sn = transform_mesh(sq_t, sq_n, translate=(sx, sy, 0.0))
        scene4.append((st, sn, COL_ORANGE, 1.0))

    # Add Pepco bottles on the BACK TWO modules (keep front-left open so user sees the open-top pockets & seated orange squares!)
    for dx, dy in [(0.0, PITCH_Y), (W, 0.0), (W, PITCH_Y)]:
        for xc in [26.25, 78.75, 131.25, 183.75]:
            (tg, ng), (tc, nc) = make_pepco_bottle_meshes(xc, y_offset=dy, x_offset=dx)
            scene4.append((tc, nc, COL_BAMBOO, 1.0))
            scene4.append((tg, ng, COL_GLASS, 0.38))

    img4_raw = rasterize_scene(
        scene4, elev_deg=32, azim_deg=-52, width=1240, height=740, fill_ratio=0.86
    )
    r4 = add_header(
        img4_raw,
        "4. Sestava 2×2 modulů (16 kořenek Pepco) — podélné i příčné spojení",
        "Přední levý modul bez lahviček ukazuje otevřené přední kapsy s oranžovými PETG čtverci zároveň pod rampou (+0 mm výšky)"
    )
    p_r4 = os.path.join(RENDER_DIR, "04_assembly_2x2_and_bottles.png")
    r4.save(p_r4)
    print("Saved:", p_r4)

    # -----------------------------------------------------------------------
    # 256x256 Thumbnail for .3mf
    # -----------------------------------------------------------------------
    thumb = rasterize_scene(
        [
            (mod_t, mod_n, COL_SLATE, 1.0),
            (transform_mesh(sq_t, sq_n, translate=(52.5, 0.0, 0.0))[0],
             transform_mesh(sq_t, sq_n, translate=(52.5, 0.0, 0.0))[1], COL_ORANGE, 1.0),
            (transform_mesh(sq_t, sq_n, translate=(157.5, 0.0, 0.0))[0],
             transform_mesh(sq_t, sq_n, translate=(157.5, 0.0, 0.0))[1], COL_ORANGE, 1.0),
        ],
        elev_deg=32, azim_deg=-50, width=256, height=256, bg=(255, 255, 255), ssaa=2
    )
    thumb.save(os.path.join(RENDER_DIR, "thumbnail_256.png"))

    # -----------------------------------------------------------------------
    # RENDER 5: Modular Family — 4-Slot + 2-Slot + 1-Slot (Top Iso + Underside)
    # -----------------------------------------------------------------------
    m2_stl_t, m2_stl_n = load_stl(os.path.join(STL_DIR, "Korenky_Organizer_Nested_2Slot.stl"))
    m1_stl_t, m1_stl_n = load_stl(os.path.join(STL_DIR, "Korenky_Organizer_Nested_1Slot.stl"))

    # Left panel: Top-iso of 4-Slot + 2-Slot + 1-Slot snapped together side-by-side (367.5 mm = 7 jars!)
    # Add small 12 mm visual gap between 4->2 and 2->1 with orange squares bridging, or snapped flush!
    # Snapped flush at X=0 (4-slot), X=210 (2-slot), X=315 (1-slot) + 1 exposed orange square on right of 1-slot!
    top5_scene = [
        (mod_t, mod_n, COL_SLATE, 1.0),
        (*transform_mesh(m2_stl_t, m2_stl_n, translate=(210.0, 0.0, 0.0)), COL_BLUE, 1.0),
        (*transform_mesh(m1_stl_t, m1_stl_n, translate=(315.0, 0.0, 0.0)), COL_TEAL, 1.0),
    ]
    for sx, sy in [(210.0, 50.0), (210.0, 92.0), (315.0, 50.0), (315.0, 92.0), (367.5, 50.0), (367.5, 92.0)]:
        top5_scene.append((*transform_mesh(sq_t, sq_n, translate=(sx, sy, 0.0)), COL_ORANGE, 1.0))
    # Also show 1 front square seated in 2-slot front pocket at X=210+52.5=262.5
    top5_scene.append((*transform_mesh(sq_t, sq_n, translate=(262.5, 0.0, 0.0)), COL_ORANGE, 1.0))

    p5_top = rasterize_scene(top5_scene, elev_deg=34, azim_deg=-52, width=1240, height=440, fill_ratio=0.86)

    # Bottom panel: Flipped UPSIDE DOWN (rot_x=180) close-up of 2-Slot (blue) + 1-Slot (teal)
    u2_t, u2_n = transform_mesh(m2_stl_t, m2_stl_n, translate=(0.0, 0.0, 0.0), rot_x=180)
    u1_t, u1_n = transform_mesh(m1_stl_t, m1_stl_n, translate=(105.0, 0.0, 0.0), rot_x=180)
    # 1 square seated at seam (105, 50), 1 exploded above seam (105, 92), 1 exploded above 2-slot front (52.5, 0)
    usq1_t, usq1_n = transform_mesh(sq_t, sq_n, translate=(105.0, 50.0, 0.0))
    usq1_t, usq1_n = transform_mesh(usq1_t, usq1_n, rot_x=180)
    usq2_t, usq2_n = transform_mesh(sq_t, sq_n, translate=(105.0, 92.0, -18.0))
    usq2_t, usq2_n = transform_mesh(usq2_t, usq2_n, rot_x=180)
    usq3_t, usq3_n = transform_mesh(sq_t, sq_n, translate=(52.5, 0.0, -18.0))
    usq3_t, usq3_n = transform_mesh(usq3_t, usq3_n, rot_x=180)

    p5_bot = rasterize_scene(
        [
            (u2_t, u2_n, COL_BLUE, 1.0),
            (u1_t, u1_n, COL_TEAL, 1.0),
            (usq1_t, usq1_n, COL_ORANGE, 1.0),
            (usq2_t, usq2_n, COL_ORANGE, 1.0),
            (usq3_t, usq3_n, COL_ORANGE, 1.0),
        ],
        elev_deg=38, azim_deg=-42, width=1240, height=480, fill_ratio=0.82
    )

    comp5 = Image.new("RGB", (1240, 920), (244, 243, 240))
    comp5.paste(p5_top, (0, 0))
    comp5.paste(p5_bot, (0, 440))
    d5 = ImageDraw.Draw(comp5)
    d5.line([(20, 440), (1220, 440)], fill=(210, 207, 200), width=2)
    d5.text((22, 412), "Nahoře: rodina modulů 4-pozice (210 mm) + 2-pozice (105 mm) + 1-pozice (52.5 mm) zacvaknuté k sobě", fill=(60, 66, 76), font=get_font(15, True))
    d5.text((22, 892), "Dole (pohled zespodu): 2-pozice má kapsy vpředu/vzadu i na bocích (6×) | 1-pozice má kapsy POUZE na bočních krajích (4×)", fill=(60, 66, 76), font=get_font(15, True))
    r5 = add_header(
        comp5,
        "5. Modulární sada: 4-pozice + 2-pozice + 1-pozice (libovolná šířka šuplíku po 52.5 mm)",
        "2-pozice (105 mm) se středovým zámkem X=52.5 mm sedí na rastr 4-pozice | 1-pozice (52.5 mm) má uchycení pouze na levém/pravém okraji"
    )
    p_r5 = os.path.join(RENDER_DIR, "05_modular_family_4_2_1.png")
    r5.save(p_r5)
    print("Saved:", p_r5)

    # Copy all gallery renders into Artifact Directory for inline chat display!
    for fname in [
        "01_snapgrid_square_detail.png",
        "02_underside_pockets_and_snap.png",
        "03_cross_section_latch_mechanism.png",
        "04_assembly_2x2_and_bottles.png",
        "05_modular_family_4_2_1.png",
    ]:
        shutil.copy2(os.path.join(RENDER_DIR, fname), os.path.join(ARTIFACT_DIR, fname))
    print("Copied all 5 studio renders to artifact directory!")


if __name__ == "__main__":
    main()
