"""
Parametric FreeCAD procedural Mesh.Mesh generator for the Flamingo Blooming Flower
3-Stage Collection (Bud, Crown, Bloom) — 100% dihedral mirror-symmetric (D_6)
upward-pointing petals with symmetric chevron feather-vein wrinkles, unified to sit
100% FLUSH (Ø 98.0 mm collar, ZERO visible lock) on the single universal base
`Nest_FlushBase_E14` (45-deg self-supporting helical ramp bayonet + hidden recessed
M3 child-proof bottom cover).

Key geometric innovation for scalloped non-flat flower crowns:
  - True watertight thin-walled hollow shell above z = 2.20 mm (normal-compensated
    uniform horizontal wall thickness `WALL_T` so Arachne slices 1 continuous translucent
    perimeter below the petal valleys AND 6 clean freestanding rigid petal tips above
    the valleys — ZERO fake internal bridges or top-cap artifacts!).
  - Solid 3-lug hidden bayonet flange at z = 0..2.20 mm (R_bore = 32.60, R_tab = 30.05)
    100% cross-compatible with `Nest_FlushBase_E14` and all 8 other bird lamps.
"""

import math
import os
import FreeCAD as App
import Mesh

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REPO_ROOT = os.path.dirname(CAD_DIR) if os.path.basename(CAD_DIR) == "cad" else CAD_DIR
STL_DIR = os.path.join(REPO_ROOT, "stl")
os.makedirs(STL_DIR, exist_ok=True)

# Universal Flush Base Bayonet Interface (100% identical to Nest_FlushBase_E14!)
R_BOT = 49.0               # Exact Ø 98.0 mm flush edge-to-edge match with Nest_FlushBase_E14!
SHADE_BORE_R = 32.60       # Clears 32.00 mm hub ledge (+0.60 mm/side)
SHADE_TAB_INNER_R = 30.05  # Clears 29.40 mm hub core (+0.65 mm/side)
SHADE_TAB_THICK = 2.20     # 11 layers at 0.20 mm
LUGS_COUNT = 3
TAB_START_DEG = 5.00       # Centered inside 0..32 deg drop-in cutout
TAB_WIDTH_DEG = 21.75      # 5.00..26.75 deg

# Uniform horizontal wall thickness (slices as 1 continuous Arachne wall on 0.6 & clean thin wall on HF0.4!)
WALL_THICK = 0.72          # [mm] nominal perpendicular wall thickness on shell


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def eval_flamingo_surface(theta, t, cfg):
    """
    Evaluate (r, z) on the 100% dihedral mirror-symmetric (D_6) Flamingo blooming flower surface.
    Rotate petal phase by +30 deg so for 6-fold symmetry the wide petal-tip span aligns along
    the 250 mm X-axis of Prusa CORE One (keeping Y-span well inside 220 mm!).
    """
    N_P = 6
    K_PER = 10
    H_VALLEY = cfg["h_valley"]
    H_TIP = cfg["h_tip"]
    R_BELLY = cfg["r_belly"]
    R_TOP = cfg["r_top"]
    A_PETAL = cfg["a_petal"]
    TIP_CURL = cfg["tip_curl"]
    TIP_POW = cfg["tip_pow"]
    CHEVRON = cfg["chevron"]

    # Align two opposing petal tips along +-X (250 mm bed axis) so Y-span is cos(30 deg) = 0.866x!
    th_p = (theta + math.pi / 6.0) % (2.0 * math.pi)
    u_p = (th_p / (2.0 * math.pi)) * N_P
    frac_p = u_p - math.floor(u_p)
    phi_p = (frac_p - 0.5) * 2.0 * math.pi  # [-pi, pi], 0 = petal centerline

    c_p = 0.5 * (1.0 + math.cos(phi_p))     # 1 at center, 0 at cleft

    b_s1 = cfg.get("belly_s1", 0.20)
    b_pow = cfg.get("belly_pow", 0.78)
    p_s1 = cfg.get("petal_s1", 0.16)
    w_s1 = cfg.get("wrink_s1", 0.06)

    r_base = (
        R_BOT
        + (R_TOP - R_BOT) * (t ** 1.05) * smoothstep(0.0, p_s1, t)
        + R_BELLY * (math.sin(math.pi * (t ** b_pow)) ** 1.15) * smoothstep(0.0, b_s1, t)
        + TIP_CURL * (smoothstep(0.55, 1.0, t) ** 1.35)
    )
    petal_env = smoothstep(0.0, p_s1, t) * (0.40 + 0.60 * (t ** 0.75))
    wrink_env = smoothstep(0.0, w_s1, t) * (1.0 - 0.75 * smoothstep(0.95, 1.0, t))

    r_petal = A_PETAL * petal_env * ((c_p ** 0.65) * 2.0 - 1.0)

    abs_phi = abs(phi_p)
    w_grade = 1.0 + 1.8 * (0.30 + 0.70 * (c_p ** 0.75))
    s_abs = math.sqrt(abs_phi * abs_phi + 0.015) - math.sqrt(0.015)
    phase = K_PER * s_abs - CHEVRON * math.pi * (t ** 1.05)
    r_wrinkle = wrink_env * w_grade * (
        0.5 * (1.0 - math.cos(phase)) + 0.08 * (1.0 - math.cos(2.0 * phase))
    )

    h_local = H_VALLEY + (H_TIP - H_VALLEY) * (c_p ** TIP_POW)
    z = t * (H_VALLEY + (h_local - H_VALLEY) * smoothstep(0.14, 1.0, t))
    r = r_base + r_petal + r_wrinkle
    return r, z


def build_flamingo_clicklock_mesh(name, cfg, layers=180, segments=480):
    """
    Build a watertight manifold thin-walled hollow Click-Lock flower shade:
      - z = 0..2.20 mm : Solid flat 3-lug bayonet flange (R_bore=32.60 / R_tab=30.05 -> R_outer=49.0)
      - z = 2.20..top  : Uniform thin-walled hollow shell (WALL_THICK radial/normal compensated)
                         closing smoothly along the scalloped 6-petal crown rim!
    """
    # Compute outer rings (i = 0 .. layers)
    outer_rz = []
    outer_pts = []
    max_slope = 0.0
    min_r_bulb = 1e9

    for i in range(layers + 1):
        t = i / float(layers)
        rz_row = []
        pt_row = []
        for j in range(segments):
            th = 2.0 * math.pi * j / float(segments)
            r, z = eval_flamingo_surface(th, t, cfg)
            rz_row.append((r, z))
            pt_row.append((r * math.cos(th), r * math.sin(th), z))
            if 65.0 <= z <= 120.0:
                min_r_bulb = min(min_r_bulb, r)
        if i > 0:
            for (r0, z0), (r1, z1) in zip(outer_rz[-1], rz_row):
                dz = max(1e-5, z1 - z0)
                max_slope = max(max_slope, math.degrees(math.atan2(abs(r1 - r0), dz)))
        outer_rz.append(rz_row)
        outer_pts.append(pt_row)

    # Inner shell starts cleanly at i_start where z >= SHADE_TAB_THICK (horizontal ring at z = 2.20 mm!)
    # Because smoothstep(0.14, 1.0, t) == 0 for t <= 0.14, rings near z = 2.20 mm are 100% flat horizontal!
    t_flange = SHADE_TAB_THICK / cfg["h_valley"]
    # Build inner rings matching exact (t, theta) grid from t_flange..1.0 so top rim joins 1-to-1!
    inner_pts = []
    # Find closest ring index or directly re-evaluate inner rings for i = 0..layers with t_in in [t_flange, 1.0]
    # Wait: even cleaner! Keep exact same z-height at every (i, j) for i >= 1, and clamp i=0 of inner wall to z = SHADE_TAB_THICK!
    dth = 2.0 * math.pi / float(segments)
    for i in range(layers + 1):
        t = i / float(layers)
        t_eff = t_flange + (1.0 - t_flange) * t
        # Evaluate outer (r, z) at t_eff and local angular slope dr/dtheta to keep true horizontal wall thickness constant!
        rz_eff = []
        for j in range(segments):
            th = 2.0 * math.pi * j / float(segments)
            rz_eff.append(eval_flamingo_surface(th, t_eff, cfg))
        pt_row = []
        for j in range(segments):
            th = 2.0 * math.pi * j / float(segments)
            r_o, z_o = rz_eff[j]
            r_prev = rz_eff[(j - 1) % segments][0]
            r_next = rz_eff[(j + 1) % segments][0]
            dr_dth = (r_next - r_prev) / (2.0 * dth)
            # Local horizontal wall-normal factor sqrt(1 + (dr / (r dth))^2) keeps perpendicular wall width = WALL_THICK!
            # Clamp factor to <= 1.35 so tiny valleys never self-intersect!
            sec_ang = min(1.35, math.sqrt(1.0 + (dr_dth / max(r_o, 1.0)) ** 2))
            r_in = r_o - WALL_THICK * sec_ang
            pt_row.append((r_in * math.cos(th), r_in * math.sin(th), z_o))
        inner_pts.append(pt_row)

    # Bayonet bore rings at z = 0.0 and z = SHADE_TAB_THICK
    bore_bot = []
    bore_top = []
    for j in range(segments):
        deg_mod = (360.0 * j / float(segments)) % (360.0 / LUGS_COUNT)
        rb = SHADE_TAB_INNER_R if (TAB_START_DEG <= deg_mod < TAB_START_DEG + TAB_WIDTH_DEG) else SHADE_BORE_R
        th = 2.0 * math.pi * j / float(segments)
        bore_bot.append((rb * math.cos(th), rb * math.sin(th), 0.0))
        bore_top.append((rb * math.cos(th), rb * math.sin(th), SHADE_TAB_THICK))

    facets = []
    # 1. Outer wall going UP (outward normal = +r)
    for i in range(layers):
        r0, r1 = outer_pts[i], outer_pts[i + 1]
        for j in range(segments):
            jn = (j + 1) % segments
            facets.append((r0[j], r0[jn], r1[jn]))
            facets.append((r0[j], r1[jn], r1[j]))

    # 2. Inner hollow wall going UP (outward normal = -r, i.e., pointing inward into cavity!)
    for i in range(layers):
        r0, r1 = inner_pts[i], inner_pts[i + 1]
        for j in range(segments):
            jn = (j + 1) % segments
            facets.append((r0[j], r1[jn], r0[jn]))
            facets.append((r0[j], r1[j], r1[jn]))

    # 3. Top scalloped petal rim connecting outer_pts[-1] to inner_pts[-1] (outward normal = +Z)
    o_top, i_top = outer_pts[-1], inner_pts[-1]
    for j in range(segments):
        jn = (j + 1) % segments
        facets.append((o_top[j], o_top[jn], i_top[jn]))
        facets.append((o_top[j], i_top[jn], i_top[j]))

    # 4. Flat bottom bayonet flange at z = 0 (bore_bot -> outer_pts[0], outward normal = -Z)
    o_bot = outer_pts[0]
    for j in range(segments):
        jn = (j + 1) % segments
        facets.append((bore_bot[j], o_bot[jn], o_bot[j]))
        facets.append((bore_bot[j], bore_bot[jn], o_bot[jn]))

    # 5. Inner vertical bayonet bore wall (z = 0 -> 2.20 mm, normal = -r)
    for j in range(segments):
        jn = (j + 1) % segments
        facets.append((bore_bot[j], bore_top[jn], bore_bot[jn]))
        facets.append((bore_bot[j], bore_top[j], bore_top[jn]))

    # 6. Flat top deck of bayonet flange at z = 2.20 mm (bore_top -> inner_pts[0], outward normal = +Z!)
    i_bot = inner_pts[0]
    for j in range(segments):
        jn = (j + 1) % segments
        facets.append((bore_top[j], i_bot[j], i_bot[jn]))
        facets.append((bore_top[j], i_bot[jn], bore_top[jn]))

    mesh = Mesh.Mesh(facets)
    mesh.harmonizeNormals()
    if mesh.Volume < 0:
        mesh.flipNormals()
    assert mesh.isSolid() and not mesh.hasNonManifolds(), f"{name} mesh invalid (solid={mesh.isSolid()}, nm={mesh.hasNonManifolds()})!"

    bb = mesh.BoundBox
    print(
        f"{name}: solid=True, nonManifold=False, max_slope={max_slope:.1f} deg, "
        f"bulb_inner_Ø={2*(min_r_bulb-WALL_THICK):.1f} mm, "
        f"bbox={bb.XLength:.1f}x{bb.YLength:.1f}x{bb.ZLength:.1f} mm, facets={mesh.CountFacets}"
    )
    return mesh


def main():
    doc = App.newDocument("FlamingoLampCollection")
    variants = [
        ("Flamingo_Bud_ClickLock", dict(
            h_valley=162.0, h_tip=230.0, r_belly=24.0, r_top=76.0, a_petal=11.5,
            tip_curl=-19.0, tip_pow=1.60, chevron=3.4,
            belly_s1=0.38, belly_pow=1.10, petal_s1=0.30, wrink_s1=0.20,
        ), 0.0),
        ("Flamingo_Crown_ClickLock", dict(
            h_valley=158.0, h_tip=232.0, r_belly=18.0, r_top=82.0, a_petal=14.5,
            tip_curl=10.0, tip_pow=1.65, chevron=4.2
        ), 240.0),
        ("Flamingo_Bloom_ClickLock", dict(
            h_valley=158.0, h_tip=228.0, r_belly=14.0, r_top=80.0, a_petal=14.0,
            tip_curl=18.0, tip_pow=1.60, chevron=4.2
        ), 480.0),
    ]

    for name, cfg, x_off in variants:
        m = build_flamingo_clicklock_mesh(name, cfg, layers=180, segments=480)
        obj = doc.addObject("Mesh::Feature", name)
        obj.Mesh = m
        obj.Placement = App.Placement(App.Vector(x_off, 0, 0), App.Rotation())
        stl_p = os.path.join(STL_DIR, f"{name}.stl")
        m.write(stl_p)
        print(f"  Exported {os.path.basename(stl_p)} ({os.path.getsize(stl_p)/1e6:.2f} MB)")

    doc.recompute()
    fcstd = os.path.join(CAD_DIR, "flamingo_lamp.FCStd")
    doc.saveAs(fcstd)
    print(f"Saved FreeCAD document: {fcstd}")


if __name__ == "__main__":
    main()
