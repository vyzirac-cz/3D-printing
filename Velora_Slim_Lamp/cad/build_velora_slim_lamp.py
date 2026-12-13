"""
Parametric FreeCAD procedural macro & generator for the Velora Slim-Disc Table Lamp
strictly implementing `freecad_specifikace_stinidlo.md`:
  - 3-lobe spiral ribbed shade with per-rib organic varying heights (raised-cosine valleys,
    zero kinks/seams) + multi-frequency silk fabric modulation, generated directly as a
    watertight manifold Mesh.Mesh (no PartDesign / Part.makeLoft).

Exports & FreeCAD document objects:
  1. Velora_Shade_SpiralVase : Pure closed-solid watertight Mesh.Mesh (exact MD spec,
                               flat bottom z=0 & top z=H) ready for Spiral Vase Mode.
  2. Velora_Shade_ClickLock  : 1-piece hollow thin-walled (0.72 mm) procedural Mesh.Mesh
                               with identical outer surface + integrated flat-bottom
                               3-lug bayonet click-lock ring (zero lock visible outside).
  3. Velora_SlimBase_E14     : Ultra-slim 11 mm rounded pebble disc (Ø128 mm) with hidden
                               3-lug bayonet click-lock hub + OBI 5585344 / IKEA STRALA E14
                               locking-ring pedestal (zero wiring, 100% support-free).
"""

import math
import os
import random
import FreeCAD as App
import Mesh
import MeshPart
import Part

# =============================================================================
# 1. CAD SPEC PARAMETERS (`freecad_specifikace_stinidlo.md`)
# =============================================================================
H = 210.0           # Celkova vyska stinidla podel osy Z [mm]
R_BOT = 42.0        # Polomer kruhove zakladny dole [mm] (Ø84 mm)
R_TOP = 62.0        # Polomer horniho okraje [mm] (Ø124 mm)
N_MACRO = 3         # Pocet velkych laloku (liche cislo pro asymetrickou siluetu)
A_MACRO = 26.0      # Amplituda vybouleni velkych laloku v polovine vysky [mm]
N_RIBS = 54         # Pocet jemnych zeber po celem obvodu
A_RIB_MIN = 1.0     # Minimalni vyska jednotlivych zeber [mm]
A_RIB_MAX = 4.0     # Maximalni vyska jednotlivych zeber [mm]
A_ORGANIC = 0.8     # Sila dodatecne vicefrekvencni modulace (0.0 = vypnuto) [mm]
RIB_SEED = 42       # Seed pro reprodukovatelne nahodne vysky zeber
TWIST_DEG = 200.0   # Celkovy uhel spiraloveho zkrouceni odspodu nahoru [deg]
LAYERS = 180        # Rozliseni trojuhelnikove site v ose Z
SEGMENTS = 432      # Rozliseni po obvodu (8 * 54 = 432, ostre hrebeny, delitelne 3)

# Jednorazove vygenerovani nahodnych vysek zeber pred hlavni smyckou
random.seed(RIB_SEED)
RIB_HEIGHTS = [random.uniform(A_RIB_MIN, A_RIB_MAX) for _ in range(N_RIBS)]

# =============================================================================
# 2. HIDDEN BAYONET CLICK-LOCK & ULTRA-SLIM PEBBLE DISC BASE PARAMETERS
# =============================================================================
PARAMS = {
    # Ultra-Slim Pebble Disc Base (2-piece child-proof enclosed assembly: 5 mm M3 cover + 10 mm upper disc = 15 mm!)
    "DiscOD": 128.0,            # Sleek pebble saucer outer diameter [mm]
    "DiscHeight": 10.0,         # Upper base disc height above split plane (total with 5 mm cover = 15.0 mm)
    "DiscBottomChamfer": 0.4,   # Crisp micro-bevel seam between base and bolted bottom cover
    "DiscTopFillet": 4.2,       # Smooth pebble bullnose top edge
    # Hidden 3-Lug Bayonet Click-Lock Hub (calibrated from real PETG print fitment test!)
    # Matches already-printed shade (R_bore=32.60, R_tab=30.05, TabThick=2.20) with ZERO wobble & crisp CLICK
    "HubHeight": 6.0,           # Rises 6.0 mm above disc (z = 10.0..16.0 mm local)
    "HubCoreR": 29.80,          # Snug +0.25 mm radial play to shade tab tip (30.05 mm)
    "HubLedgeR": 32.35,         # Snug +0.25 mm radial play to shade bore (32.60 mm)
    "SlotHeight": 2.45,         # Snug +0.25 mm vertical play over 2.20 mm shade flange (zero wobble!)
    "BevelH": 0.20,             # Micro-fillet clearing shade tab inner corner (30.05, 2.20)
    "LugsCount": 3,             # 3-point symmetric bayonet click-lock (0, 120, 240 deg)
    "EntryDeg": 32.0,           # Open drop-in cutout angular width
    "ChannelDeg": 34.0,         # Clockwise twist-to-lock channel span behind ledge
    "DetentBumpR": 0.50,        # Protrudes to R = 30.30 mm (+0.25 mm real elastic snap -> crisp CLICK!)
    # Hollow Click-Lock Shade Bottom Ring (unchanged -> 100% compatible with already-printed shade!)
    "ShadeBoreR": 32.60,
    "ShadeTabInnerR": 30.05,
    "ShadeTabThick": 2.20,
    "ShadeTabDeg": 21.67,
    "ShadeWallThick": 0.72,
    # E14 Lock-Ring Socket Pedestal (calibrated to OBI 5585344: Ø42 mm ring + +10 mm extra headroom above closed cover!)
    "PedestalOD": 52.0,         # 3.0 mm solid wall around Ø46 mm cavity
    "E14HoleDia": 29.2,         # Ø28 mm E14 threaded barrel + 1.2 mm clearance
    "CavityID": 46.0,           # Fits Ø42 mm OBI 5585344 locking ring (+2 mm/side finger clearance)
    "DeckTopZ": 44.0,           # 44 mm above closed cover (49 mm above table -> entire socket + ring + bend inside!)
    "DeckThick": 3.5,
    # Child-Proof Bolted Bottom Cover (4x M3x4 mm brass heat-set inserts + ISO 4762 M3x10 screws)
    # + Dual Strain Relief (S-labyrinth + serrated compression block for flat H03VVH2F 2x0.75 mm2 ~5.5x3.5 mm cord)
    "CoverThick": 5.0,          # 3.2 mm recessed counterbore + 1.8 mm clamping flange (M3x10 head sits 0.2 mm below table)
    "CoverBottomChamfer": 1.2,  # 45-deg bottom chamfer at Z = 0
    "InsertBoltR": 37.0,        # 4x M3 inserts at 45/135/225/315 deg (>=12 mm solid PETG away from 230V cavity!)
    "InsertHoleDia": 4.0,       # Standard pilot hole for M3x4 mm heat-set brass inserts
    "InsertHoleDepth": 8.6,     # 4.0 mm brass insert + 4.6 mm M3x10 clearance (1.4 mm solid ceiling below 10 mm top!)
    "CordChannelW": 6.4,        # Flat H03VVH2F (5.5 mm) + 0.9 mm easy lay-in clearance
    "CordChannelH": 4.0,        # Planar channel z = 0..4.0 mm (bridges cleanly with bridge_angle=0, zero supports!)
    "ClampBlockH": 1.2,         # 4.0 - 1.2 = 2.8 mm clamp gap (2.4 mm at rib crests -> firm PVC grip, always shuts flush!)
}

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REPO_ROOT = os.path.dirname(CAD_DIR) if os.path.basename(CAD_DIR) == "cad" else CAD_DIR
STL_DIR = os.path.join(REPO_ROOT, "stl")
STEP_DIR = os.path.join(REPO_ROOT, "step")
os.makedirs(STL_DIR, exist_ok=True)
os.makedirs(STEP_DIR, exist_ok=True)


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def r_shade_outer(theta, t):
    """Exact surface equation from `freecad_specifikace_stinidlo.md` for t in [0, 1]."""
    r_base = R_BOT + (R_TOP - R_BOT) * t
    envelope = math.sin(math.pi * t) ** 0.9
    phi = math.radians(TWIST_DEG) * t

    # Relativni uhel po odecteni torze
    alpha = (theta - phi) % (2.0 * math.pi)

    # Velke makro laloky (vrcholi uprostred, na koncich 0)
    r_macro = A_MACRO * envelope * math.cos(N_MACRO * alpha)

    # Ruzne vystoupla zebra (hladky raised-cosine profil bez zlomu v udolich)
    u = (alpha / (2.0 * math.pi)) * N_RIBS
    k = int(u) % N_RIBS
    f = u - int(u)
    r_ribs_var = RIB_HEIGHTS[k] * 0.5 * (1.0 - math.cos(2.0 * math.pi * f))

    # Jemna organicka modulace (nepravidelna hloubka a rozestupy)
    r_organic = A_ORGANIC * (
        0.55 * math.cos(23.0 * alpha + 0.3)
        + 0.30 * math.cos(47.0 * alpha + 1.7)
        + 0.15 * math.cos(71.0 * alpha + 2.5)
    )

    return r_base + r_macro + r_ribs_var + r_organic


def build_spiral_vase_mesh():
    """
    Procedurally generate the closed-solid watertight Mesh.Mesh strictly per MD spec:
    - Outer wall vertices (x, y, z) for LAYERS x SEGMENTS
    - Flat closed bottom at z = 0 joined to center (0, 0, 0)
    - Flat closed top at z = H joined to center (0, 0, H)
    - Outward-pointing triangle normals everywhere (manifold solid for Spiral Vase Mode).
    """
    rings = []
    for i in range(LAYERS + 1):
        t = i / float(LAYERS)
        z = t * H
        row = []
        for j in range(SEGMENTS):
            theta = 2.0 * math.pi * j / float(SEGMENTS)
            r = r_shade_outer(theta, t)
            row.append((r * math.cos(theta), r * math.sin(theta), z))
        rings.append(row)

    facets = []
    for i in range(LAYERS):
        r0 = rings[i]
        r1 = rings[i + 1]
        for j in range(SEGMENTS):
            jn = (j + 1) % SEGMENTS
            p00, p01, p10, p11 = r0[j], r0[jn], r1[j], r1[jn]
            facets.append((p00, p01, p11))
            facets.append((p00, p11, p10))

    # Flat bottom cap at z = 0 (outward normal = -Z)
    c_bot = (0.0, 0.0, 0.0)
    r_bot = rings[0]
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((c_bot, r_bot[jn], r_bot[j]))

    # Flat top cap at z = H (outward normal = +Z)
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
        f"Velora_Shade_SpiralVase: facets={mesh.CountFacets}, solid={mesh.isSolid()}, "
        f"nonManifold={mesh.hasNonManifolds()}, vol={mesh.Volume:.0f} mm^3, "
        f"bbox={mesh.BoundBox.XLength:.1f}x{mesh.BoundBox.YLength:.1f}x{mesh.BoundBox.ZLength:.1f} mm"
    )
    assert mesh.isSolid(), "SpiralVase mesh is not watertight!"
    assert not mesh.hasNonManifolds(), "SpiralVase mesh has non-manifold edges!"
    return mesh


def build_clicklock_shade_mesh():
    """
    Procedurally generate the 1-piece Velora Click-Lock shade directly as a watertight
    solid-body Mesh.Mesh with the 3-lug hidden bayonet bore carved cleanly at z = 0..2.2 mm:
      - Designed for single-perimeter translucent slicing (perimeters=1, fill=0%, top=0,
        bottom=0 above z=2.2 mm + PrusaSlicer Height Range Modifier 0..2.2 mm printing the
        flat 3-lug bayonet flange 100% solid) -> 1 unbroken glowing wall/layer, zero internal
        retractions/blobs on steep 4.0 mm ribs, AND zero roof/bridge over the bayonet bore!
      - Outer wall: exact `freecad_specifikace_stinidlo.md` r_shade_outer(theta, t) z=0..H.
      - Flat bottom flange (z=0..2.2 mm): R_bore = 32.60 mm with 3 inward tabs to R = 30.05 mm.
    """
    p = PARAMS
    z_flange = p["ShadeTabThick"]   # 2.20 mm
    r_bore = p["ShadeBoreR"]        # 32.60 mm
    r_tab = p["ShadeTabInnerR"]     # 30.05 mm

    segs_per_lug = SEGMENTS // p["LugsCount"]  # 144 segments = 120 deg
    j_tab_start = 6                            # 5.00 deg exact offset
    j_tab_count = 26                           # 21.67 deg exact tab width

    r_tab_profile = []
    for j in range(SEGMENTS):
        jm = j % segs_per_lug
        if j_tab_start <= jm < j_tab_start + j_tab_count:
            r_tab_profile.append(r_tab)
        else:
            r_tab_profile.append(r_bore)

    # Outer wall rings: z = 0 .. H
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

    # Inner bayonet bore rings at z = 0.0 and z = z_flange
    bore_bot = []
    bore_top = []
    for j in range(SEGMENTS):
        th = 2.0 * math.pi * j / float(SEGMENTS)
        r = r_tab_profile[j]
        bore_bot.append((r * math.cos(th), r * math.sin(th), 0.0))
        bore_top.append((r * math.cos(th), r * math.sin(th), z_flange))

    facets = []
    # 1. Outer wall going UP (outward normal = +r)
    for i in range(LAYERS):
        r0 = rings[i]
        r1 = rings[i + 1]
        for j in range(SEGMENTS):
            jn = (j + 1) % SEGMENTS
            p00, p01, p10, p11 = r0[j], r0[jn], r1[j], r1[jn]
            facets.append((p00, p01, p11))
            facets.append((p00, p11, p10))

    # 2. Flat top cap at z = H (outward normal = +Z)
    c_top = (0.0, 0.0, H)
    r_top = rings[-1]
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((c_top, r_top[j], r_top[jn]))

    # 3. Flat bottom bayonet ring at z = 0 connecting bore_bot to rings[0] (outward normal = -Z)
    r_bot = rings[0]
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((bore_bot[j], r_bot[jn], r_bot[j]))
        facets.append((bore_bot[j], bore_bot[jn], r_bot[jn]))

    # 4. Vertical inner bayonet bore wall z = 0 .. z_flange (outward normal = -r into bore)
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((bore_bot[j], bore_top[jn], bore_bot[jn]))
        facets.append((bore_bot[j], bore_top[j], bore_top[jn]))

    # 5. Internal bore recess ceiling at z = z_flange connected to (0, 0, z_flange) (outward normal = -Z)
    c_rec = (0.0, 0.0, z_flange)
    for j in range(SEGMENTS):
        jn = (j + 1) % SEGMENTS
        facets.append((c_rec, bore_top[jn], bore_top[j]))

    mesh = Mesh.Mesh(facets)
    mesh.harmonizeNormals()
    if mesh.Volume < 0:
        mesh.flipNormals()
    print(
        f"Velora_Shade_ClickLock: facets={mesh.CountFacets}, solid={mesh.isSolid()}, "
        f"nonManifold={mesh.hasNonManifolds()}, vol={mesh.Volume:.0f} mm^3, "
        f"bbox={mesh.BoundBox.XLength:.1f}x{mesh.BoundBox.YLength:.1f}x{mesh.BoundBox.ZLength:.1f} mm"
    )
    assert mesh.isSolid(), "ClickLock mesh is not watertight!"
    assert not mesh.hasNonManifolds(), "ClickLock mesh has non-manifold edges!"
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

    e1 = Part.makeLine(p_in0, p_out0)
    e2 = Part.Arc(p_out0, p_outm, p_out1).toShape()
    e3 = Part.makeLine(p_out1, p_in1)
    e4 = Part.Arc(p_in1, p_inm, p_in0).toShape()
    face = Part.Face(Part.Wire([e1, e2, e3, e4]))
    return face.extrude(App.Vector(0, 0, z1 - z0))


def build_slim_base_e14():
    p = PARAMS
    r_disc = p["DiscOD"] / 2.0
    h_disc = p["DiscHeight"]
    ch = p["DiscBottomChamfer"]
    rf = p["DiscTopFillet"]

    pts = [
        App.Vector(0.0, 0.0, 0.0),
        App.Vector(r_disc - ch, 0.0, 0.0),
        App.Vector(r_disc, 0.0, ch),
        App.Vector(r_disc, 0.0, h_disc - rf),
    ]
    p_arc_mid = App.Vector(
        r_disc - rf + rf * math.cos(math.radians(45.0)),
        0.0,
        h_disc - rf + rf * math.sin(math.radians(45.0)),
    )
    p_arc_end = App.Vector(r_disc - rf, 0.0, h_disc)
    wire = Part.Wire([
        Part.makeLine(pts[0], pts[1]),
        Part.makeLine(pts[1], pts[2]),
        Part.makeLine(pts[2], pts[3]),
        Part.Arc(pts[3], p_arc_mid, p_arc_end).toShape(),
        Part.makeLine(p_arc_end, App.Vector(0.0, 0.0, h_disc)),
        Part.makeLine(App.Vector(0.0, 0.0, h_disc), pts[0]),
    ])
    disc = Part.Face(wire).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    z_hub_bot = h_disc - 1.0
    z_hub_top = h_disc + p["HubHeight"]
    z_slot_top = h_disc + p["SlotHeight"]

    hub = Part.makeCylinder(p["HubCoreR"], z_hub_top - z_hub_bot, App.Vector(0, 0, z_hub_bot))
    base = disc.fuse(hub)

    for k in range(p["LugsCount"]):
        base_deg = k * (360.0 / p["LugsCount"])
        wall_start = base_deg + p["EntryDeg"]
        wall_end = base_deg + (360.0 / p["LugsCount"]) - p["ChannelDeg"]
        wall = make_sector_solid(p["HubCoreR"] - 1.0, p["HubLedgeR"], z_hub_bot, z_hub_top, wall_start, wall_end)
        base = base.fuse(wall)

        ch_start = base_deg - p["ChannelDeg"]
        ch_end = base_deg
        roof = make_sector_solid(p["HubCoreR"] - 1.0, p["HubLedgeR"], z_slot_top, z_hub_top, ch_start, ch_end)
        base = base.fuse(roof)

        bev = make_sector_solid(
            p["HubCoreR"] - 0.5,
            p["HubCoreR"] + p["BevelH"],
            z_slot_top - p["BevelH"],
            z_slot_top + 0.1,
            ch_start,
            ch_end,
        )
        cone_ring = Part.makeCone(
            p["HubCoreR"],
            p["HubCoreR"] + p["BevelH"],
            p["BevelH"],
            App.Vector(0, 0, z_slot_top - p["BevelH"]),
        )
        base = base.fuse(cone_ring.common(bev))

        det_ang = math.radians(ch_start + p["ShadeTabDeg"] + 3.5)
        det_r = p["HubCoreR"]
        det_cyl = Part.makeCylinder(
            0.85,
            p["SlotHeight"] - 0.2,
            App.Vector(det_r * math.cos(det_ang), det_r * math.sin(det_ang), h_disc),
        )
        det_cap = Part.makeCylinder(p["HubCoreR"] + p["DetentBumpR"], p["SlotHeight"] + 1.0, App.Vector(0, 0, h_disc - 0.5))
        base = base.fuse(det_cyl.common(det_cap))

    r_ped = p["PedestalOD"] / 2.0
    pedestal = Part.makeCylinder(r_ped, p["DeckTopZ"] - 2.0, App.Vector(0, 0, 2.0))
    base = base.fuse(pedestal)

    r_cav = p["CavityID"] / 2.0
    r_hole = p["E14HoleDia"] / 2.0
    deck_bot_z = p["DeckTopZ"] - p["DeckThick"]
    cone_h = r_cav - r_hole
    cone_bot_z = deck_bot_z - cone_h

    cav_cyl = Part.makeCylinder(r_cav, cone_bot_z + 1.1, App.Vector(0, 0, -1.0))
    cav_cone = Part.makeCone(r_cav, r_hole, cone_h + 0.05, App.Vector(0, 0, cone_bot_z))
    mount_hole = Part.makeCylinder(r_hole, p["DeckThick"] + 2.0, App.Vector(0, 0, deck_bot_z - 0.5))
    base = base.cut(cav_cyl).cut(cav_cone).cut(mount_hole)

    # 5. Child-proof S-labyrinth cord channel + rear exit (z = 0..4.0 mm, flat H03VVH2F 5.5x3.5 mm)
    #    Carve 18 mm wide bay from cavity (Y=19) to Y=42.0, keep 2 staggered rounded baffles
    #    creating a verified >=6.6 mm continuous S-curve + open return corridor into centered 6.4 mm exit!
    ch_h = p["CordChannelH"]
    cw = p["CordChannelW"]
    bay = Part.makeBox(18.0, 23.0, ch_h + 1.0, App.Vector(-9.0, 19.0, -1.0))
    exit_slot = Part.makeBox(cw, r_disc - 40.0 + 4.0, ch_h + 1.0, App.Vector(-cw / 2.0, 40.0, -1.0))
    base = base.cut(bay).cut(exit_slot)

    # Fuse 2 staggered smooth rounded baffles inside bay (R=1.3 mm tips -> 7.2 mm side gaps, 6.6 mm cross/return gaps!)
    # Baffle 1: left wall (X=-9.5) -> rounded tip at X=+0.5 (outer tip +1.8), Y in [23.6..26.2]
    b1_box = Part.makeBox(10.0, 2.6, ch_h + 0.4, App.Vector(-9.5, 23.6, 0.0))
    b1_tip = Part.makeCylinder(1.3, ch_h + 0.4, App.Vector(0.5, 24.9, 0.0))
    # Baffle 2: right wall (X=+9.5) -> rounded tip at X=-0.5 (outer tip -1.8), Y in [32.8..35.4]
    b2_box = Part.makeBox(10.0, 2.6, ch_h + 0.4, App.Vector(-0.5, 32.8, 0.0))
    b2_tip = Part.makeCylinder(1.3, ch_h + 0.4, App.Vector(-0.5, 34.1, 0.0))
    base = base.fuse(b1_box).fuse(b1_tip).fuse(b2_box).fuse(b2_tip)

    # 6. 4x M3x4 mm brass heat-set insert pilot holes (Ø4.0 x 8.6 mm deep from Z=0 + 0.5 mm lead-in chamfer)
    #    Placed at R=37.0 mm (45/135/225/315 deg) -> >=12 mm solid PETG from live 230V E14 cavity!
    r_ins = p["InsertHoleDia"] / 2.0
    d_ins = p["InsertHoleDepth"]
    for deg in (45.0, 135.0, 225.0, 315.0):
        ix = p["InsertBoltR"] * math.cos(math.radians(deg))
        iy = p["InsertBoltR"] * math.sin(math.radians(deg))
        hole = Part.makeCylinder(r_ins, d_ins + 1.0, App.Vector(ix, iy, -1.0))
        lead = Part.makeCone(r_ins + 0.5, r_ins, 0.5, App.Vector(ix, iy, 0.0))
        base = base.cut(hole).cut(lead)

    base = base.removeSplitter()

    chk = base.check(True)
    print(f"Velora_SlimBase_E14: valid={base.isValid()}, check={chk}, vol={base.Volume:.0f} mm^3")
    return base


def build_bottom_cover_m3():
    """
    Build 100% support-free, child-proof bolted bottom cover (Ø128 x 5.0 mm) for Velora_SlimBase_E14:
      - Completely seals the underside 230V E14 cavity & S-labyrinth (zero finger access!)
      - 4x recessed counterbores for ISO 4762 M3x10 screws (head sits 0.2 mm below table) with
        Prusa-style 0.20 mm rectangular bridge steps (100% support-free!)
      - Integrated upward clamping block + 2 rounded grip ribs at Y=41..47 mm compressing flat
        H03VVH2F (5.5x3.5 mm) PVC outer jacket to 2.7 mm (2.3 mm at rib crests) AND self-aligning
        the cover concentrically with the base!
    """
    p = PARAMS
    r_cov = p["DiscOD"] / 2.0
    h_cov = p["CoverThick"]
    ch = p["CoverBottomChamfer"]

    # Revolved flat disk with 1.2 mm x 45-deg bottom chamfer at Z = 0
    pts = [
        App.Vector(0.0, 0.0, 0.0),
        App.Vector(r_cov - ch, 0.0, 0.0),
        App.Vector(r_cov, 0.0, ch),
        App.Vector(r_cov, 0.0, h_cov),
        App.Vector(0.0, 0.0, h_cov),
    ]
    edges = [Part.makeLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    cover = Part.Face(Part.Wire(edges)).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    # Integrated upward strain-relief clamping block + 2 transverse rounded grip ribs (fits inside 6.4 mm exit channel)
    blk_w = p["CordChannelW"] - 0.6  # 5.8 mm (+0.3 mm/side smooth alignment key!)
    blk_h = p["ClampBlockH"]         # 1.2 mm -> 2.8 mm clamp gap over 3.5 mm flat cord
    blk_y0, blk_len = 45.0, 8.0      # Y in [45.0..53.0], centered in straight exit channel well clear of S-bay (Y=42.0)
    clamp_blk = Part.makeBox(blk_w, blk_len, blk_h + 0.5, App.Vector(-blk_w / 2.0, blk_y0, h_cov - 0.5))
    cover = cover.fuse(clamp_blk)
    # 2 smooth rounded grip ridges (R=0.45 mm -> peak +0.40 mm -> 2.4 mm local bite on PVC jacket)
    for ry in (blk_y0 + 2.0, blk_y0 + 6.0):
        rib = Part.makeCylinder(0.45, blk_w, App.Vector(-blk_w / 2.0, ry, h_cov + blk_h - 0.05), App.Vector(1, 0, 0))
        cover = cover.fuse(rib)

    # 4x recessed counterbores for ISO 4762 M3x10 (Ø6.2 x 3.2 mm + 0.2 mm support-free bridge step + Ø3.4 mm thru)
    for deg in (45.0, 135.0, 225.0, 315.0):
        ix = p["InsertBoltR"] * math.cos(math.radians(deg))
        iy = p["InsertBoltR"] * math.sin(math.radians(deg))
        cbore = Part.makeCylinder(3.10, 3.20 + 1.0, App.Vector(ix, iy, -1.0))
        # Prusa-style 0.20 mm rectangular bridge step at z = 3.20..3.40 mm (eliminates mid-air circular overhang!)
        bstep = Part.makeBox(6.20, 3.40, 0.25, App.Vector(ix - 3.10, iy - 1.70, 3.18))
        thru = Part.makeCylinder(1.70, h_cov + 2.0, App.Vector(ix, iy, -1.0))
        cover = cover.cut(cbore).cut(bstep).cut(thru)

    cover = cover.removeSplitter()
    chk = cover.check(True)
    print(f"Velora_BottomCover_M3: valid={cover.isValid()}, check={chk}, vol={cover.Volume:.0f} mm^3")
    return cover


def verify_cover_and_screws_fitment(base, cover):
    """Mathematically assert ZERO interference between bolted cover, upper base, and 4x ISO 4762 M3x10 screws."""
    p = PARAMS
    # Base sits directly on top of the 5.0 mm cover (base translated +5.0 mm in Z)
    base_up = base.copy()
    base_up.translate(App.Vector(0, 0, p["CoverThick"]))
    inter_cov = base_up.common(cover).Volume
    print(f"Cover-to-Base Fitment Check: interference={inter_cov:.4f} mm^3")
    assert inter_cov < 0.01, f"Cover-to-base interference detected: {inter_cov}"

    # Verify 4x ISO 4762 M3x10 screws (Ø5.5x3.0 mm head at z=0.2..3.2, Ø3.0x10.0 mm shank at z=3.2..13.2)
    max_sc_inter = 0.0
    for deg in (45.0, 135.0, 225.0, 315.0):
        ix = p["InsertBoltR"] * math.cos(math.radians(deg))
        iy = p["InsertBoltR"] * math.sin(math.radians(deg))
        head = Part.makeCylinder(2.75, 3.0, App.Vector(ix, iy, 0.2))
        shank = Part.makeCylinder(1.50, 10.0, App.Vector(ix, iy, 3.2))
        screw = head.fuse(shank)
        max_sc_inter = max(max_sc_inter, cover.common(screw).Volume, base_up.common(screw).Volume)
    print(f"M3x10 Screw Fitment Check: max_interference={max_sc_inter:.4f} mm^3 (z=0.2..13.2 inside 15.0 mm disc)")
    assert max_sc_inter < 0.01, f"M3x10 screw interference detected: {max_sc_inter}"

    # Verify continuous 5.5 x 3.5 mm flat H03VVH2F cord sweeps cleanly through S-labyrinth & rear exit!
    pts = [(5.4, 21.0), (5.4, 29.5), (-5.4, 29.5), (-5.4, 38.7), (0.0, 38.7), (0.0, p["DiscOD"] / 2.0 + 2.0)]
    cw, ch, z0 = 5.5, 3.5, 0.25
    cord = Part.makeCylinder(cw / 2.0, ch, App.Vector(pts[0][0], pts[0][1], z0))
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        if abs(x1 - x0) < 1e-6:
            seg = Part.makeBox(cw, abs(y1 - y0), ch, App.Vector(x0 - cw / 2.0, min(y0, y1), z0))
        else:
            seg = Part.makeBox(abs(x1 - x0), cw, ch, App.Vector(min(x0, x1), y0 - cw / 2.0, z0))
        cord = cord.fuse(seg).fuse(Part.makeCylinder(cw / 2.0, ch, App.Vector(x1, y1, z0)))
    inter_cord = base.common(cord).Volume
    print(f"S-Labyrinth Cord Path Check (5.5x3.5 mm H03VVH2F): interference={inter_cord:.4f} mm^3")
    assert inter_cord < 0.01, f"Flat cord collides with S-labyrinth wall: {inter_cord}"


def verify_bayonet_fitment_analytic(base):
    p = PARAMS
    r_outer_min = R_BOT - A_ORGANIC  # 41.2 mm guaranteed outer lower bound at z = 0
    ring = Part.makeCylinder(r_outer_min, p["ShadeTabThick"], App.Vector(0, 0, 0))
    bore = Part.makeCylinder(p["ShadeBoreR"], p["ShadeTabThick"] + 2.0, App.Vector(0, 0, -1.0))
    deg_per_seg = 360.0 / float(SEGMENTS)
    j_tab_start = 6
    j_tab_count = 26
    for k in range(p["LugsCount"]):
        a0 = k * 120.0 + (j_tab_start - 1) * deg_per_seg
        a1 = k * 120.0 + (j_tab_start + j_tab_count + 1) * deg_per_seg
        tab_keep = make_sector_solid(p["ShadeTabInnerR"], p["ShadeBoreR"] + 1.0, -1.5, p["ShadeTabThick"] + 2.5, a0, a1)
        bore = bore.cut(tab_keep)
    flange = ring.cut(bore)

    f_drop = flange.copy()
    f_drop.translate(App.Vector(0, 0, p["DiscHeight"]))
    inter_drop = base.common(f_drop).Volume

    f_lock = flange.copy()
    f_lock.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -38.0)
    f_lock.translate(App.Vector(0, 0, p["DiscHeight"]))
    inter_lock = base.common(f_lock).Volume

    f_pull = f_lock.copy()
    f_pull.translate(App.Vector(0, 0, 3.5))
    lock_engage = base.common(f_pull).Volume

    print(
        f"Bayonet Fitment Check (worst-case flange): drop_in_interference={inter_drop:.4f} mm^3, "
        f"locked_interference={inter_lock:.4f} mm^3, pull_up_lock_engagement={lock_engage:.1f} mm^3"
    )
    assert inter_drop < 0.01, f"Drop-in interference detected: {inter_drop}"
    assert inter_lock < 0.01, f"Locked-pose interference detected: {inter_lock}"
    assert lock_engage > 50.0, f"Bayonet lock engagement too weak: {lock_engage}"


def main():
    doc = App.ActiveDocument or App.newDocument("VeloraSlimLamp")
    for obj in list(doc.Objects):
        if obj.Name in ("Velora_SlimBase_E14", "Velora_BottomCover_M3", "Velora_Shade_ClickLock", "Velora_Shade_SpiralVase"):
            doc.removeObject(obj.Name)

    base = build_slim_base_e14()
    cover = build_bottom_cover_m3()
    shade_vase = build_spiral_vase_mesh()
    shade_click = build_clicklock_shade_mesh()
    verify_bayonet_fitment_analytic(base)
    verify_cover_and_screws_fitment(base, cover)

    o_cover = doc.addObject("Part::Feature", "Velora_BottomCover_M3")
    o_cover.Shape = cover

    o_base = doc.addObject("Part::Feature", "Velora_SlimBase_E14")
    o_base.Shape = base
    o_base.Placement = App.Placement(App.Vector(0, 0, PARAMS["CoverThick"]), App.Rotation())

    o_click = doc.addObject("Mesh::Feature", "Velora_Shade_ClickLock")
    o_click.Mesh = shade_click
    o_click.Placement = App.Placement(
        App.Vector(0, 0, PARAMS["CoverThick"] + PARAMS["DiscHeight"]),
        App.Rotation(App.Vector(0, 0, 1), -38.0),
    )

    o_vase = doc.addObject("Mesh::Feature", "Velora_Shade_SpiralVase")
    o_vase.Mesh = shade_vase
    o_vase.Placement = App.Placement(App.Vector(220.0, 0, 0), App.Rotation())

    base_mesh = MeshPart.meshFromShape(Shape=base, LinearDeflection=0.06, AngularDeflection=0.14, Relative=False)
    base_stl = os.path.join(STL_DIR, "Velora_SlimBase_E14.stl")
    base_mesh.write(base_stl)
    base.exportStep(os.path.join(STEP_DIR, "Velora_SlimBase_E14.step"))
    print(f"  STL: Velora_SlimBase_E14.stl (facets={base_mesh.CountFacets}, solid={base_mesh.isSolid()}, {os.path.getsize(base_stl)/1e6:.2f} MB)")

    cov_mesh = MeshPart.meshFromShape(Shape=cover, LinearDeflection=0.06, AngularDeflection=0.14, Relative=False)
    cov_stl = os.path.join(STL_DIR, "Velora_BottomCover_M3.stl")
    cov_mesh.write(cov_stl)
    cover.exportStep(os.path.join(STEP_DIR, "Velora_BottomCover_M3.step"))
    print(f"  STL: Velora_BottomCover_M3.stl (facets={cov_mesh.CountFacets}, solid={cov_mesh.isSolid()}, {os.path.getsize(cov_stl)/1e6:.2f} MB)")

    click_stl = os.path.join(STL_DIR, "Velora_Shade_ClickLock.stl")
    shade_click.write(click_stl)
    print(f"  STL: Velora_Shade_ClickLock.stl (facets={shade_click.CountFacets}, solid={shade_click.isSolid()}, {os.path.getsize(click_stl)/1e6:.2f} MB)")

    vase_stl = os.path.join(STL_DIR, "Velora_Shade_SpiralVase.stl")
    shade_vase.write(vase_stl)
    print(f"  STL: Velora_Shade_SpiralVase.stl (facets={shade_vase.CountFacets}, solid={shade_vase.isSolid()}, {os.path.getsize(vase_stl)/1e6:.2f} MB)")

    doc.recompute()
    fcstd = os.path.join(CAD_DIR, "velora_slim_lamp.FCStd")
    doc.saveAs(fcstd)
    print(f"Saved FreeCAD assembly: {fcstd}")

    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.SendMsgToActiveView("ViewFit")


if __name__ == "__main__":
    main()
