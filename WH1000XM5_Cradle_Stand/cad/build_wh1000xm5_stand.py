"""
Parametric FreeCAD generator for the Sony WH-1000XM5 Desktop Cradle Stand.
Inspired by compact low-profile dual-pocket desk docks:
- Sculpted sloped front, high curved backrest, and support-free rear undercut
- Two contoured earcup pockets sized for Sony WH-1000XM5 (~102 x 80 x 44.5 mm cups)
- Signature front central split slot and gently contoured center septum
- Symmetric bottom USB-C / 3.5 mm plug relief wells + peaked support-free rear cable channels
- Four recessed bottom pockets for stick-on rubber feet (dia 12.5 mm x 1.2 mm)
- Built-in virtual WH-1000XM5 earcup + USB-C plug zero-interference verification

Run via FreeCAD headless: freecadcmd build_wh1000xm5_stand.py
"""

import math
import os
import FreeCAD
import Part
import Mesh
import MeshPart

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/home/vyzirac/git/3D-printing/WH1000XM5_Cradle_Stand/cad"
PROJ_DIR = os.path.dirname(SCRIPT_DIR)
CAD_DIR = os.path.join(PROJ_DIR, "cad")
STL_DIR = os.path.join(PROJ_DIR, "stl")
STEP_DIR = os.path.join(PROJ_DIR, "step")
RENDER_DIR = os.path.join(PROJ_DIR, "renders")
for d in (CAD_DIR, STL_DIR, STEP_DIR, RENDER_DIR):
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------------------
# Parametric Dimensions (all in mm)
# ---------------------------------------------------------------------------
WIDTH_X = 114.0          # Total width (left -57 to right +57)
DEPTH_Y = 106.0          # Total depth (rear -53 to front +53)
HEIGHT_Z = 76.0          # Peak rear crown height
PLAN_CORNER_R = 22.0     # Vertical corner rounding concentric with earcup curvature

# Sony WH-1000XM5 earcup pocket parameters
# Real WH-1000XM5 earcup: ~102 mm H x 80 mm W x 44-45 mm thick (shell + cushion)
CUP_POCKET_W = 47.5      # Pocket thickness width (X) for 44.5 mm earcup (+3.0 mm ease)
CUP_POCKET_L = 85.0      # Pocket front-to-back length (Y_local) for 80 mm earcup (+5.0 mm ease)
CUP_SEPTUM_W = 6.0       # Slim center divider wall between pockets
CUP_TILT_DEG = 6.0       # Subtle ergonomic backward lean (+X rotation: top leans to -Y rear)
CUP_FLOOR_Z = 30.0       # Minimum earcup resting Z above desk (30 mm vertical USB-C plug room)
CUP_CENTER_Y = 7.5       # Centers pockets cleanly: ~6.5 mm sleek front rim, sturdy rear cradle
CUP_DRAFT_DEG = 2.0      # Slight upward flare for effortless one-handed drop-in

# Signature front center split slot (dividing the two front lobes cleanly)
SPLIT_W = 4.2            # Width of front vertical gap at X = 0
SPLIT_DEPTH = 14.0       # Depth from front nose (+53) inward into center septum (+39)

# USB-C plug relief wells & rear cable channels (symmetric under both pockets)
PLUG_WELL_W = 16.0       # Slot width (X) for USB-C connector body (straight & 90-deg plugs)
PLUG_WELL_L = 32.0       # Slot length (Y) along lower earcup saddle
CABLE_CH_W = 8.0         # Underside cable channel width (fits braided USB-C up to 6 mm OD)
CABLE_CH_WALL_H = 6.0    # Vertical wall height before 45-deg self-supporting peaked roof
                         # Peak roof Z = 6.0 + 4.0 = 10.0 mm (< 13.5 mm rear foot, zero supports!)

# Bottom recessed rubber feet (4 corners)
FOOT_DIA = 12.5          # Fits standard 10 mm or 12 mm stick-on silicone/rubber pads
FOOT_DEPTH = 1.2         # Shallow recess for flush anti-slip grip
FOOT_X = 40.5            # Symmetric X offset
FOOT_Y = 34.5            # Symmetric Y offset

# Edge refinements
BOTTOM_CHAMFER = 1.0     # 45-deg bottom chamfer to eliminate elephant's foot
TOP_FILLET_R = 2.0       # Smooth lip rounding on upper exterior & pocket rims


def make_rounded_rect_wire(cx: float, cy: float, w: float, h: float, r: float, z: float) -> Part.Wire:
    """Create a closed XY rounded-rectangle wire with consistent 8-edge topology."""
    r = min(r, w * 0.49, h * 0.49)
    hw, hh = w / 2.0, h / 2.0
    p1 = FreeCAD.Vector(cx - hw + r, cy - hh, z)
    p2 = FreeCAD.Vector(cx + hw - r, cy - hh, z)
    p3 = FreeCAD.Vector(cx + hw, cy - hh + r, z)
    p4 = FreeCAD.Vector(cx + hw, cy + hh - r, z)
    p5 = FreeCAD.Vector(cx + hw - r, cy + hh, z)
    p6 = FreeCAD.Vector(cx - hw + r, cy + hh, z)
    p7 = FreeCAD.Vector(cx - hw, cy + hh - r, z)
    p8 = FreeCAD.Vector(cx - hw, cy - hh + r, z)

    d = r * (1.0 - math.sqrt(0.5))
    m_br = FreeCAD.Vector(cx + hw - d, cy - hh + d, z)
    m_tr = FreeCAD.Vector(cx + hw - d, cy + hh - d, z)
    m_tl = FreeCAD.Vector(cx - hw + d, cy + hh - d, z)
    m_bl = FreeCAD.Vector(cx - hw + d, cy - hh + d, z)

    edges = [
        Part.makeLine(p1, p2),
        Part.Arc(p2, m_br, p3).toShape(),
        Part.makeLine(p3, p4),
        Part.Arc(p4, m_tr, p5).toShape(),
        Part.makeLine(p5, p6),
        Part.Arc(p6, m_tl, p7).toShape(),
        Part.makeLine(p7, p8),
        Part.Arc(p8, m_bl, p1).toShape(),
    ]
    return Part.Wire(edges)


def build_outer_body() -> Part.Shape:
    """
    Build the sculpted monolithic outer block by intersecting an exact Bezier-controlled
    YZ side silhouette (strictly Z <= HEIGHT_Z, max rear overhang ~18 deg) with a
    chamfered XY rounded-rectangle prism.
    """
    hy = DEPTH_Y / 2.0
    hx = WIDTH_X / 2.0

    p_foot_rear = FreeCAD.Vector(0, -hy, 0.0)
    p_foot_front = FreeCAD.Vector(0, hy, 0.0)
    p_front_v = FreeCAD.Vector(0, hy, 26.0)

    bz_front = Part.BezierCurve()
    bz_front.setPoles([
        FreeCAD.Vector(0, hy, 26.0),
        FreeCAD.Vector(0, hy, 36.0),
        FreeCAD.Vector(0, 45.0, 42.0),
        FreeCAD.Vector(0, 22.0, 52.5),
    ])

    bz_crown = Part.BezierCurve()
    bz_crown.setPoles([
        FreeCAD.Vector(0, 22.0, 52.5),
        FreeCAD.Vector(0, -1.0, 63.0),
        FreeCAD.Vector(0, -18.0, HEIGHT_Z),
        FreeCAD.Vector(0, -37.0, HEIGHT_Z),
    ])

    bz_rear_top = Part.BezierCurve()
    bz_rear_top.setPoles([
        FreeCAD.Vector(0, -37.0, HEIGHT_Z),
        FreeCAD.Vector(0, -48.0, HEIGHT_Z),
        FreeCAD.Vector(0, -53.0, 66.0),
        FreeCAD.Vector(0, -52.8, 52.0),
    ])
    bz_rear_belly = Part.BezierCurve()
    bz_rear_belly.setPoles([
        FreeCAD.Vector(0, -52.8, 52.0),
        FreeCAD.Vector(0, -52.5, 38.0),
        FreeCAD.Vector(0, -46.0, 26.0),
        FreeCAD.Vector(0, -42.0, 19.0),
    ])

    p_waist_top = FreeCAD.Vector(0, -42.0, 19.0)
    p_waist_bot = FreeCAD.Vector(0, -42.0, 16.0)
    p_foot_ledge = FreeCAD.Vector(0, -hy, 13.5)

    yz_edges = [
        Part.makeLine(p_foot_rear, p_foot_front),
        Part.makeLine(p_foot_front, p_front_v),
        bz_front.toShape(),
        bz_crown.toShape(),
        bz_rear_top.toShape(),
        bz_rear_belly.toShape(),
        Part.makeLine(p_waist_top, p_waist_bot),
        Part.makeLine(p_waist_bot, p_foot_ledge),
        Part.makeLine(p_foot_ledge, p_foot_rear),
    ]
    yz_face = Part.Face(Part.Wire(yz_edges))
    side_solid = yz_face.extrude(FreeCAD.Vector(WIDTH_X + 20.0, 0, 0))
    side_solid.translate(FreeCAD.Vector(-(hx + 10.0), 0, 0))

    w_bot = make_rounded_rect_wire(0, 0, WIDTH_X - 2 * BOTTOM_CHAMFER, DEPTH_Y - 2 * BOTTOM_CHAMFER,
                                   PLAN_CORNER_R - BOTTOM_CHAMFER, 0.0)
    w_ch = make_rounded_rect_wire(0, 0, WIDTH_X, DEPTH_Y, PLAN_CORNER_R, BOTTOM_CHAMFER)
    plan_chamfer = Part.makeLoft([w_bot, w_ch], True, True)
    plan_upper = Part.Face(w_ch).extrude(FreeCAD.Vector(0, 0, HEIGHT_Z + 10.0))
    plan_solid = plan_chamfer.fuse(plan_upper).removeSplitter()

    return side_solid.common(plan_solid)


def build_earcup_pocket_cutter(x_center: float) -> tuple[Part.Shape, float, float]:
    """Build one contoured WH-1000XM5 earcup pocket cutter via smooth multi-section loft."""
    draft_tan = math.tan(math.radians(CUP_DRAFT_DEG))
    bowl_h = 16.0

    profile_specs = [
        (0.0,    0.66, 0.68, 0.45),
        (1.8,    0.82, 0.84, 0.45),
        (4.8,    0.92, 0.93, 0.44),
        (9.0,    0.97, 0.98, 0.43),
        (12.8,   0.995, 0.995, 0.42),
        (bowl_h, 1.00, 1.00, 0.42),
    ]
    bowl_wires = []
    for zl, sw, sl, cr in profile_specs:
        w = CUP_POCKET_W * sw
        l = CUP_POCKET_L * sl
        r = min(w, l) * cr
        bowl_wires.append(make_rounded_rect_wire(0.0, 0.0, w, l, r, zl))

    shaft_wires = [bowl_wires[-1]]
    for zl in (50.0, 110.0):
        dz = zl - bowl_h
        w = CUP_POCKET_W + 2.0 * dz * draft_tan
        l = CUP_POCKET_L + 2.0 * dz * draft_tan
        r = min(w, l) * 0.42
        shaft_wires.append(make_rounded_rect_wire(0.0, 0.0, w, l, r, zl))

    bowl_solid = Part.makeLoft(bowl_wires, True, False)
    shaft_solid = Part.makeLoft(shaft_wires, True, True)
    cutter = bowl_solid.fuse(shaft_solid)

    cutter.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), CUP_TILT_DEG)
    bb = cutter.BoundBox
    z_shift = CUP_FLOOR_Z - bb.ZMin
    cutter.translate(FreeCAD.Vector(x_center, CUP_CENTER_Y, z_shift))

    well_y = CUP_CENTER_Y - 3.5
    return cutter, z_shift, well_y


def build_front_split_and_septum_scoop() -> Part.Shape:
    """Build the signature front vertical split slot (X=0) and gentle center septum saddle."""
    hy = DEPTH_Y / 2.0
    r = SPLIT_W / 2.0
    y_back = hy - SPLIT_DEPTH
    slot_w = make_rounded_rect_wire(0.0, (y_back + hy + 10.0) / 2.0,
                                    SPLIT_W, (hy + 10.0 - y_back), r, -1.0)
    split_slot = Part.Face(slot_w).extrude(FreeCAD.Vector(0, 0, HEIGHT_Z + 10.0))

    scoop_cyl = Part.makeCylinder(
        26.0, CUP_SEPTUM_W + 4.0,
        FreeCAD.Vector(-(CUP_SEPTUM_W + 4.0) / 2.0, -4.0, HEIGHT_Z + 6.0),
        FreeCAD.Vector(1, 0, 0)
    )
    return split_slot.fuse(scoop_cyl)


def build_cable_cutouts(x_center: float, well_y_center: float) -> Part.Shape:
    """Build vertical USB-C / 3.5 mm plug relief well + rear-exiting 45-deg peaked cable channel."""
    hy = DEPTH_Y / 2.0
    well_wire = make_rounded_rect_wire(x_center, well_y_center,
                                       PLUG_WELL_W, PLUG_WELL_L,
                                       PLUG_WELL_W * 0.48, -1.0)
    well_solid = Part.Face(well_wire).extrude(FreeCAD.Vector(0, 0, CUP_FLOOR_Z + 14.0))

    hw = CABLE_CH_W / 2.0
    z_peak = CABLE_CH_WALL_H + hw
    ch_pts = [
        FreeCAD.Vector(x_center - hw, -hy - 5.0, -1.0),
        FreeCAD.Vector(x_center + hw, -hy - 5.0, -1.0),
        FreeCAD.Vector(x_center + hw, -hy - 5.0, CABLE_CH_WALL_H),
        FreeCAD.Vector(x_center,      -hy - 5.0, z_peak),
        FreeCAD.Vector(x_center - hw, -hy - 5.0, CABLE_CH_WALL_H),
        FreeCAD.Vector(x_center - hw, -hy - 5.0, -1.0),
    ]
    ch_face = Part.Face(Part.makePolygon(ch_pts))
    ch_len = (well_y_center + 2.0) - (-hy - 5.0)
    ch_solid = ch_face.extrude(FreeCAD.Vector(0, ch_len, 0))

    return well_solid.fuse(ch_solid)


def build_rubber_foot_recesses() -> Part.Shape:
    """Build 4 shallow circular bottom recesses for stick-on rubber feet."""
    recesses = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cyl = Part.makeCylinder(
                FOOT_DIA / 2.0,
                FOOT_DEPTH + 1.0,
                FreeCAD.Vector(sx * FOOT_X, sy * FOOT_Y, -1.0),
                FreeCAD.Vector(0, 0, 1)
            )
            recesses.append(cyl)
    res = recesses[0]
    for c in recesses[1:]:
        res = res.fuse(c)
    return res


def build_virtual_wh1000xm5_check(pocket_x: float, z_shift: float, well_y: float) -> tuple[Part.Shape, Part.Shape]:
    """Build virtual Sony WH-1000XM5 earcups (102 x 80 x 44.5 mm) + 26 mm straight USB-C plug."""
    cups = []
    for sx in (-1.0, 1.0):
        w_0 = make_rounded_rect_wire(0, 0, 26.0, 48.0, 12.0, 0.0)
        w_1 = make_rounded_rect_wire(0, 0, 36.5, 65.0, 16.5, 4.5)
        w_2 = make_rounded_rect_wire(0, 0, 42.5, 76.0, 19.0, 11.0)
        w_3 = make_rounded_rect_wire(0, 0, 44.5, 80.0, 20.0, 20.0)
        w_4 = make_rounded_rect_wire(0, 0, 44.5, 80.0, 20.0, 82.0)
        w_5 = make_rounded_rect_wire(0, 0, 26.0, 48.0, 12.0, 102.0)
        cup = Part.makeLoft([w_0, w_1, w_2, w_3, w_4, w_5], True, False)
        cup.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), CUP_TILT_DEG)
        cup.translate(FreeCAD.Vector(sx * pocket_x, CUP_CENTER_Y, z_shift + 1.5))
        cups.append(cup)
    cups_compound = Part.makeCompound(cups)

    plug_w = make_rounded_rect_wire(pocket_x, well_y, 7.5, 13.0, 3.2, CUP_FLOOR_Z - 26.0)
    plug = Part.Face(plug_w).extrude(FreeCAD.Vector(0, 0, 26.0))
    return cups_compound, plug


def fillet_clean_rims(shape: Part.Shape, radius: float) -> Part.Shape:
    """Fillet verified upper perimeter & pocket lip edges with bbox/volume invariants."""
    orig_bb = shape.BoundBox
    cur = shape

    def is_sane(candidate: Part.Shape, ref: Part.Shape) -> bool:
        if not candidate.isValid() or not candidate.isClosed():
            return False
        cbb = candidate.BoundBox
        if (cbb.ZMax > orig_bb.ZMax + 0.3 or cbb.ZMin < orig_bb.ZMin - 0.1 or
                cbb.XMax > orig_bb.XMax + 0.2 or cbb.XMin < orig_bb.XMin - 0.2 or
                cbb.YMax > orig_bb.YMax + 0.2 or cbb.YMin < orig_bb.YMin - 0.2):
            return False
        dv = ref.Volume - candidate.Volume
        return 0.0 < dv < ref.Volume * 0.04

    outer_cand = [
        e for e in cur.Edges
        if e.BoundBox.ZMin > 25.0 and e.Length > 3.0 and (
            abs(e.BoundBox.XMin) > 54.0 or abs(e.BoundBox.XMax) > 54.0 or
            e.BoundBox.YMax > 50.0 or e.BoundBox.YMin < -48.0
        )
    ]
    for r in (radius, radius * 0.75, radius * 0.5):
        try:
            res = cur.makeFillet(r, outer_cand)
            if is_sane(res, cur):
                print(f"   Filleted outer_top_rim ({len(outer_cand)} edges) at R={r:.2f} mm")
                cur = res
                break
        except Exception:
            pass

    lip_cand = [
        e for e in cur.Edges
        if e.BoundBox.ZMin > 31.0 and e.BoundBox.ZMax > 36.0 and e.Length > 3.5 and
        abs(e.BoundBox.XMin) < 53.0 and abs(e.BoundBox.XMax) < 53.0 and
        e.BoundBox.YMax < 50.0 and e.BoundBox.YMin > -46.0
    ]
    applied = False
    for r in (radius * 0.85, radius * 0.6, radius * 0.45):
        try:
            res = cur.makeFillet(r, lip_cand)
            if is_sane(res, cur):
                print(f"   Filleted pocket_lips ({len(lip_cand)} edges) at R={r:.2f} mm")
                cur = res
                applied = True
                break
        except Exception:
            pass
    if not applied and lip_cand:
        ok_idx = []
        r_test = radius * 0.65
        for i, e in enumerate(lip_cand):
            try:
                t = cur.makeFillet(r_test, [e])
                if is_sane(t, cur):
                    ok_idx.append(i)
            except Exception:
                pass
        if ok_idx:
            try:
                res = cur.makeFillet(r_test, [lip_cand[i] for i in ok_idx])
                if is_sane(res, cur):
                    print(f"   Filleted {len(ok_idx)}/{len(lip_cand)} pocket_lips at R={r_test:.2f} mm")
                    cur = res
            except Exception:
                pass

    return cur


def build_stand() -> tuple[Part.Shape, float, float, float]:
    body = build_outer_body()
    pocket_x = (CUP_SEPTUM_W + CUP_POCKET_W) / 2.0
    left_pocket, z_shift, well_y = build_earcup_pocket_cutter(-pocket_x)
    right_pocket, _, _ = build_earcup_pocket_cutter(+pocket_x)
    body = body.cut(left_pocket).cut(right_pocket)
    body = body.cut(build_front_split_and_septum_scoop())
    body = body.cut(build_cable_cutouts(-pocket_x, well_y)).cut(build_cable_cutouts(+pocket_x, well_y))
    body = body.cut(build_rubber_foot_recesses())
    body = body.removeSplitter()
    body = fillet_clean_rims(body, TOP_FILLET_R)

    assert body.isValid() and body.isClosed(), "Stand solid is not valid/closed!"
    cups, plug = build_virtual_wh1000xm5_check(pocket_x, z_shift, well_y)
    cup_inter = body.common(cups).Volume
    plug_inter = body.common(plug).Volume
    print(f"FITMENT CHECK -> Earcup interference: {cup_inter:.4f} mm^3, USB-C plug interference: {plug_inter:.4f} mm^3")
    assert cup_inter < 1e-3 and plug_inter < 1e-3, "Interference detected!"
    return body, pocket_x, z_shift, well_y


def render_gallery(stand_mesh: Mesh.Mesh, cups_mesh: Mesh.Mesh, plug_mesh: Mesh.Mesh) -> None:
    """Render clean individual gallery PNGs into renders/ and a 256x256 3MF thumbnail."""
    import numpy as np
    from PIL import Image, ImageDraw

    def mesh_to_arrays(m):
        facets = m.Facets
        tris = np.array([[[p[0], p[1], p[2]] for p in f.Points] for f in facets], dtype=np.float32)
        norms = np.array([[f.Normal[0], f.Normal[1], f.Normal[2]] for f in facets], dtype=np.float32)
        norms /= np.maximum(np.linalg.norm(norms, axis=1, keepdims=True), 1e-8)
        return tris, norms

    t_stand, n_stand = mesh_to_arrays(stand_mesh)
    t_cups, n_cups = mesh_to_arrays(cups_mesh)
    t_plug, n_plug = mesh_to_arrays(plug_mesh)

    def render_scene(meshes_with_cols, elev_deg, azim_deg, size=720, bg=(245, 246, 248)):
        all_t = np.concatenate([m[0] for m in meshes_with_cols], axis=0)
        all_n = np.concatenate([m[1] for m in meshes_with_cols], axis=0)
        all_c = np.concatenate([
            np.tile(np.array(m[2], dtype=np.float32), (len(m[0]), 1))
            for m in meshes_with_cols
        ], axis=0)

        center = (all_t.min(axis=(0, 1)) + all_t.max(axis=(0, 1))) * 0.5
        tc = all_t - center

        el, az = math.radians(elev_deg), math.radians(azim_deg)
        cam_dir = np.array([
            math.cos(el) * math.cos(az),
            math.cos(el) * math.sin(az),
            math.sin(el)
        ], dtype=np.float32)
        up_world = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        if abs(np.dot(cam_dir, up_world)) > 0.99:
            up_world = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        right = np.cross(up_world, cam_dir)
        right /= np.linalg.norm(right)
        up = np.cross(cam_dir, right)

        x2d = np.tensordot(tc, right, axes=([2], [0]))
        y2d = np.tensordot(tc, up, axes=([2], [0]))
        z2d = np.tensordot(tc, cam_dir, axes=([2], [0]))

        facing = np.dot(all_n, cam_dir)
        vis = facing > -0.05
        x2d, y2d, z2d = x2d[vis], y2d[vis], z2d[vis]
        n_vis, c_vis = all_n[vis], all_c[vis]

        light1 = cam_dir * 0.68 + up * 0.58 - right * 0.45
        light1 /= np.linalg.norm(light1)
        light2 = cam_dir * 0.42 - up * 0.25 + right * 0.87
        light2 /= np.linalg.norm(light2)

        span = max(float(x2d.max() - x2d.min()), float(y2d.max() - y2d.min()), 1.0)
        scale = (size * 0.82) / span
        px = (x2d - 0.5 * (x2d.max() + x2d.min())) * scale + size * 0.5
        py = size * 0.5 - (y2d - 0.5 * (y2d.max() + y2d.min())) * scale

        d1 = np.clip(np.dot(n_vis, light1), 0.0, 1.0)
        d2 = np.clip(np.dot(n_vis, light2), 0.0, 1.0)
        h1 = light1 + cam_dir
        h1 /= np.linalg.norm(h1)
        spec = np.power(np.clip(np.dot(n_vis, h1), 0.0, 1.0), 20.0) * 0.25
        intensity = 0.24 + 0.62 * d1 + 0.22 * d2

        order = np.argsort(z2d.mean(axis=1))
        img = Image.new("RGB", (size, size), bg)
        draw = ImageDraw.Draw(img)
        for idx in order:
            c = np.clip(c_vis[idx] * intensity[idx] + 255.0 * spec[idx] * 0.35, 0, 255).astype(int)
            pts = [(float(px[idx, 0]), float(py[idx, 0])),
                   (float(px[idx, 1]), float(py[idx, 1])),
                   (float(px[idx, 2]), float(py[idx, 2]))]
            draw.polygon(pts, fill=(int(c[0]), int(c[1]), int(c[2])))
        return img

    stand_col = (88, 93, 102)
    cup_col = (44, 47, 54)
    plug_col = (225, 110, 45)

    specs = [
        ("01_hero_iso.png", [(t_stand, n_stand, stand_col)], 28, 50),
        ("02_rear_undercut_iso.png", [(t_stand, n_stand, stand_col)], 22, -138),
        ("03_side_profile.png", [(t_stand, n_stand, stand_col)], 2, 0),
        ("04_top_pockets.png", [(t_stand, n_stand, stand_col)], 86, 90),
        ("05_bottom_channels_feet.png", [(t_stand, n_stand, stand_col)], -86, 90),
        ("06_fitment_xm5_usbc.png", [
            (t_stand, n_stand, stand_col),
            (t_cups, n_cups, cup_col),
            (t_plug, n_plug, plug_col),
        ], 22, 42),
    ]
    for fname, scene, el, az in specs:
        out_p = os.path.join(RENDER_DIR, fname)
        render_scene(scene, el, az, size=720).save(out_p)
        print("Saved render:", out_p)

    thumb_p = "/tmp/wh1000xm5_thumb.png"
    render_scene([(t_stand, n_stand, (54, 57, 62))], 28, 50, size=256, bg=(255, 255, 255)).save(thumb_p)
    print("Saved 3MF thumbnail:", thumb_p)


if __name__ == "__main__":
    doc = FreeCAD.newDocument("WH1000XM5_Cradle_Stand")
    stand_shape, pocket_x, z_shift, well_y = build_stand()

    feat = doc.addObject("Part::Feature", "WH1000XM5_Stand")
    feat.Shape = stand_shape
    doc.recompute()

    fcstd_path = os.path.join(CAD_DIR, "WH1000XM5_Cradle_Stand.FCStd")
    step_path = os.path.join(STEP_DIR, "WH1000XM5_Cradle_Stand.step")
    stl_path = os.path.join(STL_DIR, "WH1000XM5_Cradle_Stand.stl")

    doc.saveAs(fcstd_path)
    stand_shape.exportStep(step_path)

    stand_mesh = MeshPart.meshFromShape(
        Shape=stand_shape,
        LinearDeflection=0.06,
        AngularDeflection=0.12,
        Relative=False
    )
    stand_mesh.write(stl_path)
    assert stand_mesh.isSolid() and not stand_mesh.hasNonManifolds() and not stand_mesh.hasSelfIntersections()
    mbb = stand_mesh.BoundBox
    print(f"Exported watertight STL ({stand_mesh.CountFacets} facets): "
          f"{mbb.XLength:.2f} x {mbb.YLength:.2f} x {mbb.ZLength:.2f} mm")

    cups_shape, plug_shape = build_virtual_wh1000xm5_check(pocket_x, z_shift, well_y)
    cups_mesh = MeshPart.meshFromShape(Shape=cups_shape, LinearDeflection=0.25, AngularDeflection=0.25, Relative=False)
    plug_mesh = MeshPart.meshFromShape(Shape=plug_shape, LinearDeflection=0.25, AngularDeflection=0.25, Relative=False)
    render_gallery(stand_mesh, cups_mesh, plug_mesh)
