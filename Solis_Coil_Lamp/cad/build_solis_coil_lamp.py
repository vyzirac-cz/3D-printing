"""
Parametric FreeCAD procedural generator for the Solis 5-Coil Spiral Lamp
(5 plump helical rope coils + 75 organic varying-height silk striations + hidden bayonet click-lock).

Generates directly as watertight procedural Mesh.Mesh (no PartDesign / Part.makeLoft):
  1. Solis_Shade_SpiralVase : Pure closed-solid manifold Mesh.Mesh ready for Spiral Vase Mode.
  2. Solis_Shade_ClickLock  : 1-piece solid-body Mesh.Mesh with 3-lug hidden bayonet bore
                              at z = 0..2.2 mm (pairs with height-range modifier in .3mf for
                              a 100% solid bayonet ring + 1 unbroken glowing wall above).
  3. Solis_FlushBase_E14    : Flush Ø98 x 15 mm cylindrical base with the exact same hidden
                              3-lug bayonet click-lock hub (100% interchangeable with
                              Velora_SlimBase_E14) + OBI 5585344 / IKEA STRALA E14 mount.
"""

import math
import os
import random
import FreeCAD as App
import Mesh
import MeshPart
import Part

# =============================================================================
# 1. CAD PARAMETERS — SOLIS 5-COIL ORGANIC SPIRAL SHADE
# =============================================================================
H = 216.0           # Total shade height along Z [mm]
R_BOT = 49.0        # Bottom circular collar radius [mm] (Ø98 mm, flush with base)
R_TOP = 52.0        # Top circular mouth radius [mm] (Ø104 mm)
R_BELLY = 12.0      # Gentle mid-height barrel swell [mm]
N_MACRO = 5         # 5-start odd helical coils (alternating left/right cushions)
A_MACRO = 14.5      # Coil bulge amplitude [mm]
P_SHAPE = 0.68      # Plump rope cushion exponent (< 1 = full pillows + crisp glowing crevices)
CUSP_EPS = 0.03     # Smooth crevice floor rounding for 100% support-free FDM printing
ENV_POW = 1.30      # Vertical envelope exponent (smooth circular bottom & top taper)
TWIST_DEG = 245.0   # Shared helical twist from bottom to top [deg] (~39 deg diagonal slope)
N_RIBS = 75         # Tightly packed organic silk striations around full perimeter
A_RIB_MIN = 0.7     # Minimum individual rib height [mm]
A_RIB_MAX = 2.1     # Maximum individual rib height [mm]
A_ORGANIC = 0.45    # Subtle multi-frequency silk modulation [mm]
RIB_SEED = 17       # Deterministic seed for reproducible organic rib heights
LAYERS = 180        # Z mesh resolution
SEGMENTS = 600      # Angular mesh resolution (8*75 = 600, divisible by 5 coils & 3 bayonet lugs)

random.seed(RIB_SEED)
RIB_HEIGHTS = [random.uniform(A_RIB_MIN, A_RIB_MAX) for _ in range(N_RIBS)]

# =============================================================================
# 2. HIDDEN BAYONET CLICK-LOCK & FLUSH CYLINDRICAL E14 BASE PARAMETERS
#    (100% interchangeable bayonet geometry with Velora_SlimBase_E14!)
# =============================================================================
PARAMS = {
    # Flush Seamless Cylindrical Base (100% hidden recessed M3 bottom cover -> ZERO visible side seam!)
    "BaseOD": 98.0,             # Matches R_BOT*2 = 98.0 mm flush
    "BaseHeight": 17.4,         # Seamless 17.4 mm outer cylinder (6.4 mm hidden pocket + 11.0 mm upper deck)
    "BaseBottomChamfer": 1.0,   # Smooth 45-deg bottom bevel at Z = 0
    "BaseTopChamfer": 0.6,      # Crisp micro-bevel shadow line at shade seam
    # Hidden 3-Lug 45-deg Self-Supporting Helical Ramp Bayonet Hub (ZERO overhang droop; matches Velora!)
    "HubHeight": 8.0,           # 2.8 mm solid top wall above highest point of 45-deg entry ramp
    "HubCoreR": 29.40,          # Generous +0.65 mm radial clearance to shade tab tip (30.05 mm)
    "HubLedgeR": 32.00,         # Generous +0.60 mm radial clearance to shade bore (32.60 mm)
    "RampInnerEntryZ": 2.60,    # Height at R=30.05 tab tip (0 deg) = 3.25 mm (+1.05 mm wide open zero-droop mouth!)
    "RampInnerLockZ": 0.60,     # Height at R=30.05 (-42 deg) = 1.25 mm -> smooth progressive self-centering wedge!
    "LugsCount": 3,
    "EntryDeg": 32.0,
    "ChannelDeg": 42.0,
    # Shade Integrated Bottom Bayonet Bore (unchanged -> 100% compatible with already-printed shades!)
    "ShadeBoreR": 32.60,
    "ShadeTabInnerR": 30.05,
    "ShadeTabThick": 2.20,
    "ShadeTabDeg": 21.60,       # 36 exact segments at SEGMENTS=600 (5.40..27.00 deg)
    # E14 Lock-Ring Socket Pedestal (calibrated to OBI 5585344: Ø42 mm ring + full 44 mm headroom above recessed cover!)
    "PedestalOD": 52.0,
    "E14HoleDia": 29.2,
    "CavityID": 46.0,           # Fits Ø42 mm OBI 5585344 locking ring with +2 mm/side clearance
    "DeckTopZ": 50.4,           # 44.0 mm above closed cover ceiling (Z=6.4) -> entire socket + ring + bend inside!
    "DeckThick": 3.5,
    # 100% Hidden Recessed Child-Proof Bottom Cover (4x M3x4x5 brass inserts + ISO 4762 M3x6/M3x8/M3x10 screws)
    # + Upward S-Labyrinth & Serrated Compression Clamp on Cover (calibrated on real H03VVH2F cable photo!)
    "PocketDia": 86.6,          # Circular underside recess in base (5.7 mm solid seamless outer rim!)
    "PocketDepth": 6.4,         # Pocket ceiling at Z = 6.4 mm (cover sits recessed 0.2 mm above table at Z = 0.2..6.4!)
    "CoverOD": 86.0,            # 0.30 mm/side smooth drop-in clearance inside Ø86.6 pocket
    "CoverThick": 6.2,          # 4.2 mm counterbore + 2.0 mm flange; 1.8 mm floor + 4.4 mm S-labyrinth (zero bulge!)
    "CoverRecessGap": 0.2,      # Cover sits 0.2 mm above table so lamp rests strictly on seamless outer base rim
    "InsertBoltR": 37.0,        # 4x M3 inserts at 45/135/225/315 deg (>=11.8 mm solid PETG away from 230V cavity!)
    "InsertHoleDia": 4.3,       # Calibrated pilot hole for M3x4x5 (OD 5.0 mm) heat-set brass inserts in PETG (+0.5 mm lead-in)
    "InsertHoleDepth": 8.0,     # Z = 6.4..14.4 mm cylinder + 1.95 mm 45-deg drill-point cone -> fits M3x6, M3x8 & M3x10!
    "CordChannelW": 6.6,        # Flat H03VVH2F (5.5..6.0 mm) + smooth lay-in clearance
    "CoverFloorH": 1.8,         # 1.8 mm solid child-proof floor -> 4.4 mm S-labyrinth height (fits 3.5..4.0 mm cords flush!)
    "ClampFloorH": 2.9,         # 6.2 - 2.9 = 3.3 mm flat pinch gap (3.0 mm at rib crests) -> firm grip + 100% flush shut!
}

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REPO_ROOT = os.path.dirname(CAD_DIR) if os.path.basename(CAD_DIR) == "cad" else CAD_DIR
STL_DIR = os.path.join(REPO_ROOT, "stl")
STEP_DIR = os.path.join(REPO_ROOT, "step")
os.makedirs(STL_DIR, exist_ok=True)
os.makedirs(STEP_DIR, exist_ok=True)


def r_shade_outer(theta, t):
    """Exact Solis 5-coil organic spiral surface equation r(theta, t) for t in [0, 1]."""
    r_base = R_BOT + (R_TOP - R_BOT) * t + R_BELLY * (math.sin(math.pi * t) ** 1.15)
    env = math.sin(math.pi * t) ** ENV_POW
    phi = math.radians(TWIST_DEG) * t
    alpha = (theta - phi) % (2.0 * math.pi)

    # Plump rope cushion profile with smooth printable crevice floor
    c01 = 0.5 * (1.0 + math.cos(N_MACRO * alpha))
    eps_t = (CUSP_EPS / (1.0 + CUSP_EPS)) ** P_SHAPE
    c_plump = (((c01 + CUSP_EPS) / (1.0 + CUSP_EPS)) ** P_SHAPE - eps_t) / (1.0 - eps_t)
    r_macro = A_MACRO * env * (2.0 * c_plump - 1.0)

    # 75 organic varying-height silk striations (C1 raised-cosine valleys, smooth collar fade)
    u = (alpha / (2.0 * math.pi)) * N_RIBS
    k = int(u) % N_RIBS
    f = u - int(u)
    rib_env = min(1.0, t / 0.08) * (0.35 + 0.65 * (math.sin(math.pi * t) ** 0.7))
    r_ribs = rib_env * RIB_HEIGHTS[k] * 0.5 * (1.0 - math.cos(2.0 * math.pi * f))

    r_org = rib_env * A_ORGANIC * (
        0.55 * math.cos(29.0 * alpha + 0.4)
        + 0.30 * math.cos(53.0 * alpha + 1.3)
        + 0.15 * math.cos(83.0 * alpha + 2.1)
    )
    return r_base + r_macro + r_ribs + r_org


def build_spiral_vase_mesh():
    rings = []
    for i in range(LAYERS + 1):
        t = i / float(LAYERS)
        z = t * H
        row = []
        for j in range(SEGMENTS):
            th = 2.0 * math.pi * j / float(SEGMENTS)
            r = r_shade_outer(th, t)
            row.append((r * math.cos(th), r * math.sin(th), z))
        rings.append(row)

    facets = []
    for i in range(LAYERS):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(SEGMENTS):
            jn = (j + 1) % SEGMENTS
            p00, p01, p10, p11 = r0[j], r0[jn], r1[j], r1[jn]
            facets.append((p00, p01, p11))
            facets.append((p00, p11, p10))

    c_bot = (0.0, 0.0, 0.0)
    r_bot = rings[0]
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((c_bot, r_bot[jn], r_bot[j]))

    c_top = (0.0, 0.0, H)
    r_top = rings[-1]
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((c_top, r_top[j], r_top[jn]))

    mesh = Mesh.Mesh(facets)
    mesh.harmonizeNormals()
    if mesh.Volume < 0:
        mesh.flipNormals()
    print(
        f"Solis_Shade_SpiralVase: facets={mesh.CountFacets}, solid={mesh.isSolid()}, "
        f"nonManifold={mesh.hasNonManifolds()}, vol={mesh.Volume:.0f} mm^3, "
        f"bbox={mesh.BoundBox.XLength:.1f}x{mesh.BoundBox.YLength:.1f}x{mesh.BoundBox.ZLength:.1f} mm"
    )
    assert mesh.isSolid() and not mesh.hasNonManifolds()
    return mesh


def build_clicklock_shade_mesh():
    p = PARAMS
    z_flange = p["ShadeTabThick"]
    r_bore = p["ShadeBoreR"]
    r_tab = p["ShadeTabInnerR"]

    segs_per_lug = SEGMENTS // p["LugsCount"]  # 200 segments = 120 deg
    j_tab_start = 9                            # 5.40 deg exact
    j_tab_count = 36                           # 21.60 deg exact

    r_tab_profile = [
        r_tab if (j_tab_start <= (j % segs_per_lug) < j_tab_start + j_tab_count) else r_bore
        for j in range(SEGMENTS)
    ]

    rings = []
    for i in range(LAYERS + 1):
        t = i / float(LAYERS)
        z = t * H
        row = []
        for j in range(SEGMENTS):
            th = 2.0 * math.pi * j / float(SEGMENTS)
            r = r_shade_outer(th, t)
            row.append((r * math.cos(th), r * math.sin(th), z))
        rings.append(row)

    bore_bot, bore_top = [], []
    for j in range(SEGMENTS):
        th = 2.0 * math.pi * j / float(SEGMENTS)
        r = r_tab_profile[j]
        bore_bot.append((r * math.cos(th), r * math.sin(th), 0.0))
        bore_top.append((r * math.cos(th), r * math.sin(th), z_flange))

    facets = []
    for i in range(LAYERS):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(SEGMENTS):
            jn = (j + 1) % SEGMENTS
            p00, p01, p10, p11 = r0[j], r0[jn], r1[j], r1[jn]
            facets.append((p00, p01, p11))
            facets.append((p00, p11, p10))

    c_top = (0.0, 0.0, H)
    r_top = rings[-1]
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((c_top, r_top[j], r_top[jn]))

    r_bot = rings[0]
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((bore_bot[j], r_bot[jn], r_bot[j]))
        facets.append((bore_bot[j], bore_bot[jn], r_bot[jn]))

    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((bore_bot[j], bore_top[jn], bore_bot[jn]))
        facets.append((bore_bot[j], bore_top[j], bore_top[jn]))

    c_rec = (0.0, 0.0, z_flange)
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((c_rec, bore_top[jn], bore_top[j]))

    mesh = Mesh.Mesh(facets)
    mesh.harmonizeNormals()
    if mesh.Volume < 0:
        mesh.flipNormals()
    print(
        f"Solis_Shade_ClickLock: facets={mesh.CountFacets}, solid={mesh.isSolid()}, "
        f"nonManifold={mesh.hasNonManifolds()}, vol={mesh.Volume:.0f} mm^3, "
        f"bbox={mesh.BoundBox.XLength:.1f}x{mesh.BoundBox.YLength:.1f}x{mesh.BoundBox.ZLength:.1f} mm"
    )
    assert mesh.isSolid() and not mesh.hasNonManifolds()
    return mesh


def make_sector_solid(r_in, r_out, z0, z1, deg0, deg1):
    a0, a1 = math.radians(deg0), math.radians(deg1)
    am = 0.5 * (a0 + a1)
    p_in0 = App.Vector(r_in * math.cos(a0), r_in * math.sin(a0), z0)
    p_inm = App.Vector(r_in * math.cos(am), r_in * math.sin(am), z0)
    p_in1 = App.Vector(r_in * math.cos(a1), r_in * math.sin(a1), z0)
    p_out0 = App.Vector(r_out * math.cos(a0), r_out * math.sin(a0), z0)
    p_outm = App.Vector(r_out * math.cos(am), r_out * math.sin(am), z0)
    p_out1 = App.Vector(r_out * math.cos(a1), r_out * math.sin(a1), z0)
    wire = Part.Wire([
        Part.makeLine(p_in0, p_out0),
        Part.Arc(p_out0, p_outm, p_out1).toShape(),
        Part.makeLine(p_out1, p_in1),
        Part.Arc(p_in1, p_inm, p_in0).toShape(),
    ])
    return Part.Face(wire).extrude(App.Vector(0, 0, z1 - z0))


def build_flush_base_e14():
    p = PARAMS
    r_base = p["BaseOD"] / 2.0
    h_base = p["BaseHeight"]
    cb = p["BaseBottomChamfer"]
    ct = p["BaseTopChamfer"]

    pts = [
        App.Vector(0.0, 0.0, 0.0),
        App.Vector(r_base - cb, 0.0, 0.0),
        App.Vector(r_base, 0.0, cb),
        App.Vector(r_base, 0.0, h_base - ct),
        App.Vector(r_base - ct, 0.0, h_base),
        App.Vector(0.0, 0.0, h_base),
    ]
    edges = [Part.makeLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    disc = Part.Face(Part.Wire(edges)).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    z_hub_bot = h_base - 1.0
    z_hub_top = h_base + p["HubHeight"]
    r_core = p["HubCoreR"]
    r_ledge = p["HubLedgeR"]
    cone_h = r_ledge - r_core  # 2.60 mm -> exact 45-deg self-supporting radial slope (ZERO PETG overhang droop!)

    hub = Part.makeCylinder(r_core, z_hub_top - z_hub_bot, App.Vector(0, 0, z_hub_bot))
    base = disc.fuse(hub)

    n_wedge = 18
    for k in range(p["LugsCount"]):
        base_deg = k * (360.0 / p["LugsCount"])
        wall_start = base_deg + p["EntryDeg"]
        wall_end = base_deg + (360.0 / p["LugsCount"]) - p["ChannelDeg"]
        base = base.fuse(make_sector_solid(r_core - 1.0, r_ledge, z_hub_bot, z_hub_top, wall_start, wall_end))

        ch_start = base_deg - p["ChannelDeg"]
        d_ang = p["ChannelDeg"] / float(n_wedge)
        for s in range(n_wedge):
            a0 = ch_start + s * d_ang - (0.30 if s > 0 else 0.0)
            a1 = ch_start + (s + 1) * d_ang + (0.30 if s < n_wedge - 1 else 0.0)
            frac = (s + 0.5) / float(n_wedge)
            z_in = h_base + p["RampInnerLockZ"] + (p["RampInnerEntryZ"] - p["RampInnerLockZ"]) * frac
            upper = make_sector_solid(r_core - 1.0, r_ledge, z_in + cone_h - 0.05, z_hub_top, a0, a1)
            cone_band = Part.makeCone(r_core, r_ledge, cone_h, App.Vector(0, 0, z_in))
            sec_mask = make_sector_solid(r_core - 1.0, r_ledge + 0.5, z_in - 0.1, z_in + cone_h + 0.1, a0, a1)
            base = base.fuse(upper).fuse(cone_band.common(sec_mask))

    pedestal = Part.makeCylinder(p["PedestalOD"] / 2.0, p["DeckTopZ"] - p["PocketDepth"] + 1.0, App.Vector(0, 0, p["PocketDepth"] - 1.0))
    base = base.fuse(pedestal)

    r_cav = p["CavityID"] / 2.0
    r_hole = p["E14HoleDia"] / 2.0
    deck_bot_z = p["DeckTopZ"] - p["DeckThick"]
    cone_h = r_cav - r_hole
    cone_bot_z = deck_bot_z - cone_h

    base = base.cut(Part.makeCylinder(r_cav, cone_bot_z + 1.1, App.Vector(0, 0, -1.0)))
    base = base.cut(Part.makeCone(r_cav, r_hole, cone_h + 0.05, App.Vector(0, 0, cone_bot_z)))
    base = base.cut(Part.makeCylinder(r_hole, p["DeckThick"] + 2.0, App.Vector(0, 0, deck_bot_z - 0.5)))

    # Recessed underside circular pocket (hides bottom cover 100% flush inside base — ZERO side seam!)
    # + Rear 6.4 mm U-notch through outer rim for flat H03VVH2F cord & cover self-aligning clamping tongue
    r_pkt = p["PocketDia"] / 2.0
    z_pkt = p["PocketDepth"]
    cw = p["CordChannelW"]
    base = base.cut(Part.makeCylinder(r_pkt, z_pkt + 1.0, App.Vector(0, 0, -1.0)))
    base = base.cut(Part.makeBox(cw, r_base - r_pkt + 6.0, z_pkt + 1.0, App.Vector(-cw / 2.0, r_pkt - 2.0, -1.0)))

    # 4x M3x4 mm brass heat-set insert pilot holes (Ø4.0 x 8.2 mm deep starting from pocket ceiling Z = 5.8 mm!)
    r_ins = p["InsertHoleDia"] / 2.0
    d_ins = p["InsertHoleDepth"]
    for deg in (45.0, 135.0, 225.0, 315.0):
        ix = p["InsertBoltR"] * math.cos(math.radians(deg))
        iy = p["InsertBoltR"] * math.sin(math.radians(deg))
        base = base.cut(Part.makeCylinder(r_ins, d_ins + 0.5, App.Vector(ix, iy, z_pkt - 0.5)))
        base = base.cut(Part.makeCone(r_ins, 0.2, r_ins - 0.2, App.Vector(ix, iy, z_pkt + d_ins)))
        base = base.cut(Part.makeCone(r_ins + 0.5, r_ins, 0.5, App.Vector(ix, iy, z_pkt)))

    base = base.removeSplitter()

    chk = base.check(True)
    print(f"Solis_FlushBase_E14: valid={base.isValid()}, check={chk}, vol={base.Volume:.0f} mm^3")
    return base


def build_bottom_cover_m3():
    """100% support-free, completely hidden recessed child-proof bottom cover (Ø86 x 5.6 mm) for Solis_FlushBase_E14."""
    p = PARAMS
    r_cov = p["CoverOD"] / 2.0
    r_base = p["BaseOD"] / 2.0
    h_cov = p["CoverThick"]
    z_floor = p["CoverFloorH"]
    cw = p["CordChannelW"]

    pts = [
        App.Vector(0.0, 0.0, 0.0),
        App.Vector(r_cov - 0.4, 0.0, 0.0),
        App.Vector(r_cov, 0.0, 0.4),
        App.Vector(r_cov, 0.0, h_cov),
        App.Vector(0.0, 0.0, h_cov),
    ]
    edges = [Part.makeLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    cover = Part.Face(Part.Wire(edges)).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    # Rear self-aligning clamping tongue (6.0 mm wide inside 6.6 mm base notch, tucked 1.8 mm inside outer wall!)
    t_w = cw - 0.6
    t_y0 = 39.0
    t_y1 = r_base - 1.8  # 47.2 mm -> tucked cleanly inside outer bevel, zero visible edge!
    cover = cover.fuse(Part.makeBox(t_w, t_y1 - t_y0, z_floor, App.Vector(-t_w / 2.0, t_y0, 0.0)))

    # Carve upward S-labyrinth bay (X in [-9..+9], Y in [12..39.9]) + exit opening into rear tongue
    cover = cover.cut(Part.makeBox(18.0, 27.9, h_cov - z_floor + 1.0, App.Vector(-9.0, 12.0, z_floor)))
    cover = cover.cut(Part.makeBox(cw, r_cov - 38.0 + 2.0, h_cov - z_floor + 1.0, App.Vector(-cw / 2.0, 38.0, z_floor)))

    # 2 staggered smooth rounded baffles UPWARD inside cover bay (zero overhangs!)
    cover = cover.fuse(Part.makeBox(10.0, 2.6, h_cov - z_floor + 0.3, App.Vector(-9.5, 21.5, z_floor - 0.3)))
    cover = cover.fuse(Part.makeCylinder(1.3, h_cov - z_floor + 0.3, App.Vector(0.5, 22.8, z_floor - 0.3)))
    cover = cover.fuse(Part.makeBox(10.0, 2.6, h_cov - z_floor + 0.3, App.Vector(-0.5, 30.7, z_floor - 0.3)))
    cover = cover.fuse(Part.makeCylinder(1.3, h_cov - z_floor + 0.3, App.Vector(-0.5, 32.0, z_floor - 0.3)))

    # Raised serrated clamping pad on rear tongue (Y in [41.0..46.6], z=2.9 mm -> 3.3 mm flat / 3.0 mm at 2 grip ribs!)
    c_y0, c_len = 41.0, 5.6
    cover = cover.fuse(Part.makeBox(t_w, c_len, p["ClampFloorH"] - z_floor + 0.4, App.Vector(-t_w / 2.0, c_y0, z_floor - 0.4)))
    for ry in (c_y0 + 1.4, c_y0 + 4.2):
        cover = cover.fuse(Part.makeCylinder(0.35, t_w, App.Vector(-t_w / 2.0, ry, p["ClampFloorH"] - 0.05), App.Vector(1, 0, 0)))

    # 4x recessed ISO 4762 M3x6 / M3x8 / M3x10 counterbores (Ø5.5x3.0 head in Ø6.2x4.2 cbore -> exact 2.0 mm flange!)
    cb_d = h_cov - 2.0
    for deg in (45.0, 135.0, 225.0, 315.0):
        ix = p["InsertBoltR"] * math.cos(math.radians(deg))
        iy = p["InsertBoltR"] * math.sin(math.radians(deg))
        cover = cover.cut(Part.makeCylinder(3.10, cb_d + 1.0, App.Vector(ix, iy, -1.0)))
        cover = cover.cut(Part.makeBox(6.20, 3.40, 0.25, App.Vector(ix - 3.10, iy - 1.70, cb_d - 0.02)))
        cover = cover.cut(Part.makeCylinder(1.70, h_cov + 2.0, App.Vector(ix, iy, -1.0)))

    cover = cover.removeSplitter()
    chk = cover.check(True)
    print(f"Solis_BottomCover_M3: valid={cover.isValid()}, check={chk}, vol={cover.Volume:.0f} mm^3")
    return cover


def verify_cover_and_screws_fitment(base, cover):
    p = PARAMS
    z_gap = p["CoverRecessGap"]
    cov_asm = cover.copy()
    cov_asm.translate(App.Vector(0, 0, z_gap))
    inter_cov = base.common(cov_asm).Volume
    print(f"Recessed Cover-to-Base Fitment Check: interference={inter_cov:.4f} mm^3 (cover at Z=0.2..5.8 mm)")
    assert inter_cov < 0.01, f"Cover-to-base interference detected: {inter_cov}"

    cb_d = p["CoverThick"] - 2.0
    max_sc_inter = 0.0
    for shank_len in (6.0, 8.0, 10.0):
        for deg in (45.0, 135.0, 225.0, 315.0):
            ix = p["InsertBoltR"] * math.cos(math.radians(deg))
            iy = p["InsertBoltR"] * math.sin(math.radians(deg))
            screw = Part.makeCylinder(2.75, 3.0, App.Vector(ix, iy, z_gap + cb_d - 3.0)).fuse(
                Part.makeCylinder(1.50, shank_len, App.Vector(ix, iy, z_gap + cb_d))
            )
            max_sc_inter = max(max_sc_inter, cov_asm.common(screw).Volume, base.common(screw).Volume)
    print(f"M3x6 / M3x8 / M3x10 Screw Fitment Check: max_interference={max_sc_inter:.4f} mm^3 (2.0 mm flange -> M3x6 engages full 4.0 mm insert!)")
    assert max_sc_inter < 0.01, f"M3 screw interference detected: {max_sc_inter}"

    # Verify continuous 5.8 x 4.0 mm plump flat H03VVH2F cord sweeps cleanly through S-labyrinth (Z=2.15..6.15)!
    pts = [(5.4, 18.0), (5.4, 27.4), (-5.4, 27.4), (-5.4, 36.6), (0.0, 36.6), (0.0, 38.0)]
    cw, ch, z0 = 5.8, 4.0, z_gap + p["CoverFloorH"] + 0.15
    cord = Part.makeCylinder(cw / 2.0, ch, App.Vector(pts[0][0], pts[0][1], z0))
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        if abs(x1 - x0) < 1e-6:
            seg = Part.makeBox(cw, abs(y1 - y0), ch, App.Vector(x0 - cw / 2.0, min(y0, y1), z0))
        else:
            seg = Part.makeBox(abs(x1 - x0), cw, ch, App.Vector(min(x0, x1), y0 - cw / 2.0, z0))
        cord = cord.fuse(seg).fuse(Part.makeCylinder(cw / 2.0, ch, App.Vector(x1, y1, z0)))
    inter_cord = max(base.common(cord).Volume, cov_asm.common(cord).Volume)
    exit_cord = Part.makeBox(cw, p["BaseOD"] / 2.0 - 40.0 + 3.0, 2.8, App.Vector(-cw / 2.0, 40.0, z_gap + p["ClampFloorH"] + 0.45))
    inter_exit = max(base.common(exit_cord).Volume, cov_asm.common(exit_cord).Volume)
    print(f"S-Labyrinth Cord Path Check (5.8x4.0 mm H03VVH2F): bay_inter={inter_cord:.4f} mm^3, exit_inter={inter_exit:.4f} mm^3")
    assert inter_cord < 0.01 and inter_exit < 0.01, f"Flat cord collides: bay={inter_cord}, exit={inter_exit}"


def verify_bayonet_fitment_analytic(base):
    p = PARAMS
    ring = Part.makeCylinder(R_BOT, p["ShadeTabThick"], App.Vector(0, 0, 0))
    bore = Part.makeCylinder(p["ShadeBoreR"], p["ShadeTabThick"] + 2.0, App.Vector(0, 0, -1.0))
    deg_per_seg = 360.0 / float(SEGMENTS)
    for k in range(p["LugsCount"]):
        a0 = k * 120.0 + (9 - 1) * deg_per_seg
        a1 = k * 120.0 + (9 + 36 + 1) * deg_per_seg
        bore = bore.cut(make_sector_solid(p["ShadeTabInnerR"], p["ShadeBoreR"] + 1.0, -1.5, p["ShadeTabThick"] + 2.5, a0, a1))
    flange = ring.cut(bore)

    max_sweep_inter = 0.0
    for deg in (0.0, -6.0, -12.0, -18.0, -24.0):
        f_rot = flange.copy()
        f_rot.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), deg)
        f_rot.translate(App.Vector(0, 0, p["BaseHeight"]))
        max_sweep_inter = max(max_sweep_inter, base.common(f_rot).Volume)

    f_tight = flange.copy()
    f_tight.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -42.0)
    f_tight.translate(App.Vector(0, 0, p["BaseHeight"]))
    wedge_bite = base.common(f_tight).Volume

    f_pull = flange.copy()
    f_pull.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -34.0)
    f_pull.translate(App.Vector(0, 0, p["BaseHeight"] + 4.0))
    lock_engage = base.common(f_pull).Volume

    print(
        f"45-deg Helical Ramp Bayonet Check: sweep_0_to_-24deg_inter={max_sweep_inter:.4f} mm^3, "
        f"ramp_clamp_at_-38deg={wedge_bite:.2f} mm^3, pull_up_lock={lock_engage:.1f} mm^3"
    )
    assert max_sweep_inter < 0.01 and wedge_bite > 0.5 and lock_engage > 120.0


def main():
    doc = App.ActiveDocument or App.newDocument("SolisCoilLamp")
    for obj in list(doc.Objects):
        if obj.Name in ("Solis_FlushBase_E14", "Solis_BottomCover_M3", "Solis_Shade_ClickLock", "Solis_Shade_SpiralVase"):
            doc.removeObject(obj.Name)

    base = build_flush_base_e14()
    cover = build_bottom_cover_m3()
    shade_vase = build_spiral_vase_mesh()
    shade_click = build_clicklock_shade_mesh()
    verify_bayonet_fitment_analytic(base)
    verify_cover_and_screws_fitment(base, cover)

    o_cover = doc.addObject("Part::Feature", "Solis_BottomCover_M3")
    o_cover.Shape = cover
    o_cover.Placement = App.Placement(App.Vector(0, 0, PARAMS["CoverRecessGap"]), App.Rotation())

    o_base = doc.addObject("Part::Feature", "Solis_FlushBase_E14")
    o_base.Shape = base

    o_click = doc.addObject("Mesh::Feature", "Solis_Shade_ClickLock")
    o_click.Mesh = shade_click
    o_click.Placement = App.Placement(
        App.Vector(0, 0, PARAMS["BaseHeight"]),
        App.Rotation(App.Vector(0, 0, 1), -38.0),
    )

    o_vase = doc.addObject("Mesh::Feature", "Solis_Shade_SpiralVase")
    o_vase.Mesh = shade_vase
    o_vase.Placement = App.Placement(App.Vector(220.0, 0, 0), App.Rotation())

    base_mesh = MeshPart.meshFromShape(Shape=base, LinearDeflection=0.06, AngularDeflection=0.14, Relative=False)
    base_stl = os.path.join(STL_DIR, "Solis_FlushBase_E14.stl")
    base_mesh.write(base_stl)
    base.exportStep(os.path.join(STEP_DIR, "Solis_FlushBase_E14.step"))
    print(f"  STL: Solis_FlushBase_E14.stl (facets={base_mesh.CountFacets}, solid={base_mesh.isSolid()}, {os.path.getsize(base_stl)/1e6:.2f} MB)")

    cov_mesh = MeshPart.meshFromShape(Shape=cover, LinearDeflection=0.06, AngularDeflection=0.14, Relative=False)
    cov_stl = os.path.join(STL_DIR, "Solis_BottomCover_M3.stl")
    cov_mesh.write(cov_stl)
    cover.exportStep(os.path.join(STEP_DIR, "Solis_BottomCover_M3.step"))
    print(f"  STL: Solis_BottomCover_M3.stl (facets={cov_mesh.CountFacets}, solid={cov_mesh.isSolid()}, {os.path.getsize(cov_stl)/1e6:.2f} MB)")

    click_stl = os.path.join(STL_DIR, "Solis_Shade_ClickLock.stl")
    shade_click.write(click_stl)
    print(f"  STL: Solis_Shade_ClickLock.stl (facets={shade_click.CountFacets}, solid={shade_click.isSolid()}, {os.path.getsize(click_stl)/1e6:.2f} MB)")

    vase_stl = os.path.join(STL_DIR, "Solis_Shade_SpiralVase.stl")
    shade_vase.write(vase_stl)
    print(f"  STL: Solis_Shade_SpiralVase.stl (facets={shade_vase.CountFacets}, solid={shade_vase.isSolid()}, {os.path.getsize(vase_stl)/1e6:.2f} MB)")

    doc.recompute()
    fcstd = os.path.join(CAD_DIR, "solis_coil_lamp.FCStd")
    doc.saveAs(fcstd)
    print(f"Saved FreeCAD assembly: {fcstd}")

    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.SendMsgToActiveView("ViewFit")


if __name__ == "__main__":
    main()
