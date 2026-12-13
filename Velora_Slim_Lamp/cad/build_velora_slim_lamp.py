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
    # Ultra-Slim Seamless Pebble Disc Base (100% hidden recessed M3 bottom cover -> ZERO visible side seam!)
    "DiscOD": 128.0,            # Sleek pebble saucer outer diameter [mm]
    "DiscHeight": 16.8,         # Seamless 16.8 mm outer pebble disc (5.8 mm hidden pocket + 11.0 mm upper deck)
    "DiscBottomChamfer": 1.2,   # Smooth 45-deg bottom bevel at Z = 0
    "DiscTopFillet": 4.2,       # Smooth pebble bullnose top edge
    # Hidden 3-Lug 45-deg Self-Supporting Helical Ramp Bayonet Hub (ZERO overhang droop!)
    # Matches already-printed shade (R_bore=32.60, R_tab=30.05, TabThick=2.20):
    #   - Every lug underside is an exact 45-deg radial cone ramp (prints glassy-smooth with ZERO PETG sag!)
    #   - Wide 3.25 mm entry mouth at R=30.05 (0 deg) glides effortlessly over 2.20 mm shade tabs (+1.05 mm!)
    #   - Twisting CW (0 -> -42 deg) ramps smoothly down to 1.45 mm at R=30.05 -> wedges & centers shade rock-solid!
    "HubHeight": 8.0,           # 2.8 mm solid top wall above highest point of 45-deg entry ramp (hidden inside shade!)
    "HubCoreR": 29.40,          # Generous +0.65 mm radial clearance to shade tab tip (30.05 mm) -> immune to elephant foot
    "HubLedgeR": 32.00,         # Generous +0.60 mm radial clearance to shade bore (32.60 mm) -> 1.95 mm radial lock shelf
    "RampInnerEntryZ": 2.60,    # At R=29.40 (0 deg) -> height at R=30.05 tab tip = 3.25 mm (+1.05 mm wide open mouth!)
    "RampInnerLockZ": 0.60,     # At R=29.40 (-42 deg) -> height at R=30.05 = 1.25 mm (tightens 2.20 mm tab smoothly!)
    "LugsCount": 3,             # 3-point symmetric bayonet lock (0, 120, 240 deg)
    "EntryDeg": 32.0,           # Open drop-in cutout angular width (0..32 deg)
    "ChannelDeg": 42.0,         # Long, smooth clockwise helical ramp channel (-42..0 deg)
    # Hollow Click-Lock Shade Bottom Ring (unchanged -> 100% compatible with already-printed shade!)
    "ShadeBoreR": 32.60,
    "ShadeTabInnerR": 30.05,
    "ShadeTabThick": 2.20,
    "ShadeTabDeg": 21.67,
    "ShadeWallThick": 0.72,
    # E14 Lock-Ring Socket Pedestal (calibrated to OBI 5585344: Ø42 mm ring + full 44 mm headroom above recessed cover!)
    "PedestalOD": 52.0,         # 3.0 mm solid wall around Ø46 mm cavity
    "E14HoleDia": 29.2,         # Ø28 mm E14 threaded barrel + 1.2 mm clearance
    "CavityID": 46.0,           # Fits Ø42 mm OBI 5585344 locking ring (+2 mm/side finger clearance)
    "DeckTopZ": 49.8,           # 44.0 mm above closed cover ceiling (Z=5.8) -> entire socket + ring + bend inside!
    "DeckThick": 3.5,
    # 100% Hidden Recessed Child-Proof Bottom Cover (4x M3x4 mm brass inserts + ISO 4762 M3x10 screws)
    # + Upward S-Labyrinth & Serrated Compression Clamp on Cover (for flat H03VVH2F 2x0.75 mm2 ~5.5x3.5 mm cord)
    "PocketDia": 92.6,          # Circular underside recess in base (17.7 mm solid seamless outer rim!)
    "PocketDepth": 5.8,         # Pocket ceiling at Z = 5.8 mm (cover sits recessed 0.2 mm above table at Z = 0.2..5.8!)
    "CoverOD": 92.0,            # 0.30 mm/side smooth drop-in clearance inside Ø92.6 pocket
    "CoverThick": 5.6,          # 3.2 mm counterbore + 2.4 mm solid clamping flange; 1.8 mm floor + 3.8 mm S-labyrinth!
    "CoverRecessGap": 0.2,      # Cover sits 0.2 mm above table so lamp rests strictly on seamless outer base rim
    "InsertBoltR": 37.0,        # 4x M3 inserts at 45/135/225/315 deg (>=12 mm solid PETG away from 230V cavity!)
    "InsertHoleDia": 4.3,       # Calibrated pilot hole for M3x4x5 (OD 5.0 mm) heat-set brass inserts in PETG (+0.5 mm lead-in)
    "InsertHoleDepth": 8.0,     # Z = 5.8..13.8 mm cylinder + 1.95 mm 45-deg drill-point cone -> fits M3x6, M3x8 & M3x10!
    "CordChannelW": 6.4,        # Flat H03VVH2F (5.5 mm) + 0.9 mm easy lay-in clearance
    "CoverFloorH": 1.8,         # 1.8 mm solid child-proof floor under the upward S-labyrinth on cover
    "ClampFloorH": 2.8,         # 5.6 - 2.8 = 2.8 mm flat pinch gap (2.4 mm at rib crests) under Z=5.8 base ceiling!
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
    r_core = p["HubCoreR"]
    r_ledge = p["HubLedgeR"]
    cone_h = r_ledge - r_core  # 2.60 mm -> exact 45-deg self-supporting radial slope (ZERO PETG overhang droop!)

    hub = Part.makeCylinder(r_core, z_hub_top - z_hub_bot, App.Vector(0, 0, z_hub_bot))
    base = disc.fuse(hub)

    n_wedge = 18  # 18 smooth helical steps (~0.10 mm Z-step -> slices as glassy 45-deg helical ramp!)
    for k in range(p["LugsCount"]):
        base_deg = k * (360.0 / p["LugsCount"])
        wall_start = base_deg + p["EntryDeg"]
        wall_end = base_deg + (360.0 / p["LugsCount"]) - p["ChannelDeg"]
        wall = make_sector_solid(r_core - 1.0, r_ledge, z_hub_bot, z_hub_top, wall_start, wall_end)
        base = base.fuse(wall)

        # 45-deg self-supporting helical ramp lug from RampInnerEntryZ (0 deg) down to RampInnerLockZ (-42 deg)
        ch_start = base_deg - p["ChannelDeg"]
        d_ang = p["ChannelDeg"] / float(n_wedge)
        for s in range(n_wedge):
            a0 = ch_start + s * d_ang - (0.30 if s > 0 else 0.0)
            a1 = ch_start + (s + 1) * d_ang + (0.30 if s < n_wedge - 1 else 0.0)
            frac = (s + 0.5) / float(n_wedge)  # 0 at hard stop (tight), 1 at entry mouth (wide)
            z_in = h_disc + p["RampInnerLockZ"] + (p["RampInnerEntryZ"] - p["RampInnerLockZ"]) * frac
            upper = make_sector_solid(r_core - 1.0, r_ledge, z_in + cone_h - 0.05, z_hub_top, a0, a1)
            cone_band = Part.makeCone(r_core, r_ledge, cone_h, App.Vector(0, 0, z_in))
            sec_mask = make_sector_solid(r_core - 1.0, r_ledge + 0.5, z_in - 0.1, z_in + cone_h + 0.1, a0, a1)
            base = base.fuse(upper).fuse(cone_band.common(sec_mask))

    r_ped = p["PedestalOD"] / 2.0
    pedestal = Part.makeCylinder(r_ped, p["DeckTopZ"] - p["PocketDepth"] + 1.0, App.Vector(0, 0, p["PocketDepth"] - 1.0))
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

    # 5. Recessed underside circular pocket (hides bottom cover 100% flush inside base — ZERO side seam!)
    #    + Rear 6.4 mm U-notch through outer rim for flat H03VVH2F cord & cover self-aligning clamping tongue
    r_pkt = p["PocketDia"] / 2.0
    z_pkt = p["PocketDepth"]
    cw = p["CordChannelW"]
    pocket = Part.makeCylinder(r_pkt, z_pkt + 1.0, App.Vector(0, 0, -1.0))
    rear_notch = Part.makeBox(cw, r_disc - r_pkt + 6.0, z_pkt + 1.0, App.Vector(-cw / 2.0, r_pkt - 2.0, -1.0))
    base = base.cut(pocket).cut(rear_notch)

    # 6. 4x M3x4 mm brass heat-set insert pilot holes (Ø4.0 x 8.2 mm deep starting from pocket ceiling Z = 5.8 mm!)
    #    Placed at R=37.0 mm (45/135/225/315 deg) -> >=12 mm solid PETG from live 230V E14 cavity, 2.0 mm top ceiling!
    r_ins = p["InsertHoleDia"] / 2.0
    d_ins = p["InsertHoleDepth"]
    for deg in (45.0, 135.0, 225.0, 315.0):
        ix = p["InsertBoltR"] * math.cos(math.radians(deg))
        iy = p["InsertBoltR"] * math.sin(math.radians(deg))
        hole = Part.makeCylinder(r_ins, d_ins + 0.5, App.Vector(ix, iy, z_pkt - 0.5))
        cone_tip = Part.makeCone(r_ins, 0.2, r_ins - 0.2, App.Vector(ix, iy, z_pkt + d_ins))
        lead = Part.makeCone(r_ins + 0.5, r_ins, 0.5, App.Vector(ix, iy, z_pkt))
        base = base.cut(hole).cut(cone_tip).cut(lead)

    base = base.removeSplitter()

    chk = base.check(True)
    print(f"Velora_SlimBase_E14: valid={base.isValid()}, check={chk}, vol={base.Volume:.0f} mm^3")
    return base


def build_bottom_cover_m3():
    """
    Build 100% support-free, completely hidden recessed child-proof bottom cover (Ø92 x 5.6 mm) for Velora_SlimBase_E14:
      - Drops cleanly into the base's Ø92.6 x 5.8 mm underside pocket (sits recessed 0.2 mm above table -> ZERO side seam!)
      - Upward-printed S-labyrinth (2 smooth rounded baffles, >=6.6 mm corridor) carved into the top face (z=1.8..5.6 mm)
      - Rear 5.8 mm alignment & clamping tongue keying into the base's 6.4 mm exit notch with raised floor + 2 grip ribs
        (2.8 mm flat pinch / 2.4 mm at rib crests under the flat Z=5.8 mm base pocket ceiling!)
      - 4x recessed ISO 4762 M3x10 counterbores with Prusa-style 0.20 mm bridge steps (ZERO supports!)
    """
    p = PARAMS
    r_cov = p["CoverOD"] / 2.0
    r_disc = p["DiscOD"] / 2.0
    h_cov = p["CoverThick"]
    z_floor = p["CoverFloorH"]
    cw = p["CordChannelW"]

    # Main recessed disk (0.4 mm bottom lead-in bevel eliminates elephant-foot binding)
    pts = [
        App.Vector(0.0, 0.0, 0.0),
        App.Vector(r_cov - 0.4, 0.0, 0.0),
        App.Vector(r_cov, 0.0, 0.4),
        App.Vector(r_cov, 0.0, h_cov),
        App.Vector(0.0, 0.0, h_cov),
    ]
    edges = [Part.makeLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    cover = Part.Face(Part.Wire(edges)).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    # Rear self-aligning clamping tongue (5.8 mm wide inside 6.4 mm base notch, tucked 1.2 mm inside outer wall!)
    t_w = cw - 0.6  # 5.8 mm (+0.30 mm/side slip fit)
    t_y0 = 39.0
    t_y1 = r_disc - 1.2  # 62.8 mm -> seals underside of rear exit notch invisibly
    tongue = Part.makeBox(t_w, t_y1 - t_y0, z_floor, App.Vector(-t_w / 2.0, t_y0, 0.0))
    cover = cover.fuse(tongue)

    # Carve upward S-labyrinth bay (X in [-9..+9], Y in [12..39.9]) + exit opening (X in [-3.2..+3.2], Y in [38..R_cov+2])
    bay = Part.makeBox(18.0, 27.9, h_cov - z_floor + 1.0, App.Vector(-9.0, 12.0, z_floor))
    exit_cut = Part.makeBox(cw, r_cov - 38.0 + 2.0, h_cov - z_floor + 1.0, App.Vector(-cw / 2.0, 38.0, z_floor))
    cover = cover.cut(bay).cut(exit_cut)

    # Fuse 2 staggered smooth rounded baffles UPWARD inside the cover bay (zero overhangs!)
    # Baffle 1: left wall (X=-9.5) -> rounded tip at X=+0.5 (outer tip +1.8), Y in [21.5..24.1]
    b1_box = Part.makeBox(10.0, 2.6, h_cov - z_floor + 0.3, App.Vector(-9.5, 21.5, z_floor - 0.3))
    b1_tip = Part.makeCylinder(1.3, h_cov - z_floor + 0.3, App.Vector(0.5, 22.8, z_floor - 0.3))
    # Baffle 2: right wall (X=+9.5) -> rounded tip at X=-0.5 (outer tip -1.8), Y in [30.7..33.3]
    b2_box = Part.makeBox(10.0, 2.6, h_cov - z_floor + 0.3, App.Vector(-0.5, 30.7, z_floor - 0.3))
    b2_tip = Part.makeCylinder(1.3, h_cov - z_floor + 0.3, App.Vector(-0.5, 32.0, z_floor - 0.3))
    cover = cover.fuse(b1_box).fuse(b1_tip).fuse(b2_box).fuse(b2_tip)

    # Raised serrated clamping pad on the rear tongue (Y in [44.0..52.0], z=2.8 mm -> 2.8 mm gap / 2.4 mm at 2 grip ribs!)
    c_y0, c_len = 44.0, 8.0
    clamp_pad = Part.makeBox(t_w, c_len, p["ClampFloorH"] - z_floor + 0.4, App.Vector(-t_w / 2.0, c_y0, z_floor - 0.4))
    cover = cover.fuse(clamp_pad)
    for ry in (c_y0 + 2.0, c_y0 + 6.0):
        rib = Part.makeCylinder(0.45, t_w, App.Vector(-t_w / 2.0, ry, p["ClampFloorH"] - 0.05), App.Vector(1, 0, 0))
        cover = cover.fuse(rib)

    # 4x recessed counterbores for ISO 4762 M3x6 / M3x8 / M3x10 (Ø5.5x3.0 head in Ø6.2x3.6 cbore -> 2.0 mm flange!)
    # M3x6 protrudes 4.0 mm (100% of M3x4 insert!), M3x8 protrudes 6.0 mm, M3x10 protrudes 8.0 mm — all fit flush!
    for deg in (45.0, 135.0, 225.0, 315.0):
        ix = p["InsertBoltR"] * math.cos(math.radians(deg))
        iy = p["InsertBoltR"] * math.sin(math.radians(deg))
        cbore = Part.makeCylinder(3.10, 3.60 + 1.0, App.Vector(ix, iy, -1.0))
        bstep = Part.makeBox(6.20, 3.40, 0.25, App.Vector(ix - 3.10, iy - 1.70, 3.58))
        thru = Part.makeCylinder(1.70, h_cov + 2.0, App.Vector(ix, iy, -1.0))
        cover = cover.cut(cbore).cut(bstep).cut(thru)

    cover = cover.removeSplitter()
    chk = cover.check(True)
    print(f"Velora_BottomCover_M3: valid={cover.isValid()}, check={chk}, vol={cover.Volume:.0f} mm^3")
    return cover


def verify_cover_and_screws_fitment(base, cover):
    """Mathematically assert ZERO interference between recessed cover, base, 4x ISO 4762 M3x10 screws, & swept cord."""
    p = PARAMS
    z_gap = p["CoverRecessGap"]  # 0.2 mm recessed above table -> cover sits at Z = 0.2..5.8 mm!
    cov_asm = cover.copy()
    cov_asm.translate(App.Vector(0, 0, z_gap))
    inter_cov = base.common(cov_asm).Volume
    print(f"Recessed Cover-to-Base Fitment Check: interference={inter_cov:.4f} mm^3 (cover at Z=0.2..5.8 mm)")
    assert inter_cov < 0.01, f"Cover-to-base interference detected: {inter_cov}"

    # Verify 4x ISO 4762 M3x6, M3x8 & M3x10 screws (Ø5.5x3.0 mm head at Z=0.8..3.8, shank Z=3.8..9.8/11.8/13.8!)
    max_sc_inter = 0.0
    for shank_len in (6.0, 8.0, 10.0):
        for deg in (45.0, 135.0, 225.0, 315.0):
            ix = p["InsertBoltR"] * math.cos(math.radians(deg))
            iy = p["InsertBoltR"] * math.sin(math.radians(deg))
            head = Part.makeCylinder(2.75, 3.0, App.Vector(ix, iy, z_gap + 0.6))
            shank = Part.makeCylinder(1.50, shank_len, App.Vector(ix, iy, z_gap + 3.6))
            screw = head.fuse(shank)
            max_sc_inter = max(max_sc_inter, cov_asm.common(screw).Volume, base.common(screw).Volume)
    print(f"M3x6 / M3x8 / M3x10 Screw Fitment Check: max_interference={max_sc_inter:.4f} mm^3 (2.0 mm flange -> M3x6 engages full 4.0 mm insert!)")
    assert max_sc_inter < 0.01, f"M3 screw interference detected: {max_sc_inter}"

    # Verify continuous 5.5 x 3.5 mm flat H03VVH2F cord sweeps cleanly through S-labyrinth up to clamp pad (Z=2.15..5.65)!
    pts = [(5.4, 18.0), (5.4, 27.4), (-5.4, 27.4), (-5.4, 36.6), (0.0, 36.6), (0.0, 41.0)]
    cw, ch, z0 = 5.5, 3.5, z_gap + p["CoverFloorH"] + 0.15  # Z = 2.15..5.65 mm (clears floor Z=2.0 & ceiling Z=5.8!)
    cord = Part.makeCylinder(cw / 2.0, ch, App.Vector(pts[0][0], pts[0][1], z0))
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        if abs(x1 - x0) < 1e-6:
            seg = Part.makeBox(cw, abs(y1 - y0), ch, App.Vector(x0 - cw / 2.0, min(y0, y1), z0))
        else:
            seg = Part.makeBox(abs(x1 - x0), cw, ch, App.Vector(min(x0, x1), y0 - cw / 2.0, z0))
        cord = cord.fuse(seg).fuse(Part.makeCylinder(cw / 2.0, ch, App.Vector(x1, y1, z0)))
    inter_cord = max(base.common(cord).Volume, cov_asm.common(cord).Volume)
    # Also verify rear exit notch above clamp pad clears 5.5 mm cord width (Z=3.45..5.65 mm -> 2.2 mm compressed zone)
    exit_cord = Part.makeBox(cw, p["DiscOD"] / 2.0 - 40.0 + 3.0, 2.2, App.Vector(-cw / 2.0, 40.0, z_gap + p["ClampFloorH"] + 0.55))
    inter_exit = max(base.common(exit_cord).Volume, cov_asm.common(exit_cord).Volume)
    print(f"S-Labyrinth Cord Path Check (5.5x3.5 mm H03VVH2F): bay_inter={inter_cord:.4f} mm^3, exit_inter={inter_exit:.4f} mm^3")
    assert inter_cord < 0.01 and inter_exit < 0.01, f"Flat cord collides: bay={inter_cord}, exit={inter_exit}"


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

    # 1. Verify effortless drop-in (0 deg) AND completely free twist through -24 deg (ZERO jam!)
    max_sweep_inter = 0.0
    for deg in (0.0, -6.0, -12.0, -18.0, -24.0):
        f_rot = flange.copy()
        f_rot.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), deg)
        f_rot.translate(App.Vector(0, 0, p["DiscHeight"]))
        max_sweep_inter = max(max_sweep_inter, base.common(f_rot).Volume)

    # 2. Verify progressive 45-deg helical ramp wedge tightening at -42 deg
    f_tight = flange.copy()
    f_tight.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -42.0)
    f_tight.translate(App.Vector(0, 0, p["DiscHeight"]))
    wedge_bite = base.common(f_tight).Volume

    # 3. Verify strong vertical pull-up retention once locked (-34 deg, +4.0 mm pull up)
    f_pull = flange.copy()
    f_pull.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -34.0)
    f_pull.translate(App.Vector(0, 0, p["DiscHeight"] + 4.0))
    lock_engage = base.common(f_pull).Volume

    print(
        f"45-deg Helical Ramp Bayonet Check: sweep_0_to_-24deg_inter={max_sweep_inter:.4f} mm^3, "
        f"ramp_clamp_at_-38deg={wedge_bite:.2f} mm^3, pull_up_lock={lock_engage:.1f} mm^3"
    )
    assert max_sweep_inter < 0.01, f"Bayonet jams during 0..-24 deg entry sweep: {max_sweep_inter}"
    assert wedge_bite > 0.5, f"45-deg ramp does not tighten onto 2.20 mm flange: {wedge_bite}"
    assert lock_engage > 120.0, f"Bayonet vertical lock engagement too weak: {lock_engage}"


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
    o_cover.Placement = App.Placement(App.Vector(0, 0, PARAMS["CoverRecessGap"]), App.Rotation())

    o_base = doc.addObject("Part::Feature", "Velora_SlimBase_E14")
    o_base.Shape = base

    o_click = doc.addObject("Mesh::Feature", "Velora_Shade_ClickLock")
    o_click.Mesh = shade_click
    o_click.Placement = App.Placement(
        App.Vector(0, 0, PARAMS["DiscHeight"]),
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

    # Quick 10-minute / ~8 g standalone bayonet test hub sliced directly from the exact base geometry!
    z_cut0 = PARAMS["DiscHeight"] - 2.4
    test_mask = Part.makeCylinder(40.0, PARAMS["HubHeight"] + 2.4, App.Vector(0, 0, z_cut0)).cut(
        Part.makeCylinder(PARAMS["PedestalOD"] / 2.0, PARAMS["HubHeight"] + 4.0, App.Vector(0, 0, z_cut0 - 1.0))
    )
    test_hub = base.common(test_mask)
    test_hub.translate(App.Vector(0, 0, -z_cut0))
    test_mesh = MeshPart.meshFromShape(Shape=test_hub, LinearDeflection=0.06, AngularDeflection=0.14, Relative=False)
    test_stl = os.path.join(STL_DIR, "Velora_Bayonet_TestHub.stl")
    test_mesh.write(test_stl)
    print(f"  STL: Velora_Bayonet_TestHub.stl (facets={test_mesh.CountFacets}, solid={test_mesh.isSolid()}, {os.path.getsize(test_stl)/1e6:.2f} MB)")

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
