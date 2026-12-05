"""
Parametric FreeCAD generator for the Minimalist Spiral Lamp
Modeled from Instagram reel DghtgENhckA (kraken.decor):
  - Modular saucer base with E27 split-clamp socket holder, rear (+Y) cable slot
    with printable rounded clamp ears, underside cord exit channel, and 3 inner
    shade retention detents.
  - Sculpted spiral lamp shade with 16 primary + 16 fading secondary spiral
    flutes, organic waisted barrel silhouette, and cylindrical base collar.
  - Exports both Vase-Mode solid shade and Hollow shelled shade (.FCStd, .stl, .step).
"""

import math
import os
import FreeCAD as App
import Part
import MeshPart

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Parametric Dimensions (all in mm, angles in degrees)
# ---------------------------------------------------------------------------
PARAMS = {
    # Modular Base (front is -Y, rear cord exit is +Y)
    "BaseOD": 120.0,            # Outer diameter of saucer base
    "BaseHeight": 20.0,         # Total height of outer rim
    "BaseFloor": 6.0,           # Floor thickness (leaves 14.0 mm shade pocket + solid roof over cord channel)
    "BaseRimWall": 4.0,         # Outer rim wall thickness -> BaseID = 112.0 mm
    "DetentCount": 3,           # Internal shade retention nubs
    "DetentDepth": 0.35,        # Radial protrusion of retention nub
    "SocketID": 40.5,           # E27 smooth cylindrical socket inner diameter
    "SocketWall": 3.0,          # Socket holder wall thickness -> OD = 46.5 mm
    "SocketHeight": 38.0,       # Height of socket cup above base floor
    "CableSlotWidth": 9.0,      # Vertical cord/clamp slot width on rear (+Y) of socket cup
    "ClampEarHeight": 9.0,      # Height of top split-clamp ears
    "ClampEarProtrusion": 8.5,  # Radial protrusion of rounded ears beyond socket OD
    "ClampEarThick": 3.2,       # Thickness of each clamp ear
    "ClampHoleDia": 3.2,        # M3 screw or zip-tie hole diameter
    "CordChannelWidth": 7.5,    # Rear underside cord exit channel width (fits flat 2-wire cord)
    "CordChannelHeight": 4.5,   # Rear underside cord channel height (stays below BaseFloor=6.0 mm)
    # IKEA Lock-Ring Bases (STRALA E14 + HEMMA/SEKOND E27)
    "IkeaBaseHeight": 21.0,     # Outer rim height (8 mm floor + 13 mm shade pocket)
    "IkeaBaseFloor": 8.0,       # Floor thickness (leaves 1.8 mm solid roof over 6.2 mm cord channel)
    "IkeaCordWidth": 8.2,       # Fits flat STRALA cord and round textile SEKOND/HEMMA cord
    "IkeaCordHeight": 6.2,      # Underside cord channel clearance
    "IkeaDeckThick": 3.5,       # Mounting deck thickness clamped by IKEA plastic lock ring
    "StralaHoleDia": 29.2,      # IKEA STRALA E14 threaded barrel (28 mm + clearance)
    "StralaPedestalOD": 46.0,   # Flat seat for ~42 mm IKEA STRALA locking ring
    "StralaCavityID": 40.0,     # Underside cavity hiding STRALA strain relief + wire bend
    "StralaDeckTopZ": 32.0,     # Top of E14 mounting deck
    "IkeaE27HoleDia": 40.6,     # IKEA HEMMA / SEKOND E27 threaded barrel (40 mm + clearance)
    "IkeaE27PedestalOD": 58.0,  # Flat seat for ~52 mm IKEA E27 locking ring
    "IkeaE27CavityID": 50.0,    # Underside cavity hiding E27 cord boot + bend
    "IkeaE27DeckTopZ": 33.0,    # Top of E27 mounting deck
    # Spiral Lamp Shade
    "ShadeHeight": 244.0,       # Total shade height (fits < 250 mm Z printers)
    "CollarClearance": 0.45,    # Radial clearance between base ID and shade collar OD
    "CollarHeight": 15.0,       # Smooth cylindrical collar seated 14 mm inside base pocket
    "PrimaryRibs": 16,          # Main full-height sculpted spiral flutes
    "TwistDeg": 106.0,          # Total spiral twist from collar to top rim
    "WallThick": 1.4,           # Wall thickness for hollow non-vase variant
    "BottomShoulderR": 65.5,    # Radius at lower shoulder (v ~ 0.11)
    "WaistR": 62.4,             # Radius at subtle mid-height waist (v ~ 0.56)
    "UpperShoulderR": 68.5,     # Radius at wider upper shoulder (v ~ 0.84)
    "TopMouthR": 59.0,          # Radius at open top mouth (v = 1.00)
    "PrimaryAmpMax": 4.1,       # Max primary flute depth (upper body)
    "SecondaryAmpMax": 2.2,     # Max secondary rib depth (lower body, fades upward)
}


def smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def catmull_rom_eval(pts, u):
    """Evaluate a Fritsch-Carlson monotone cubic Hermite spline through (u_k, r_k)."""
    if u <= pts[0][0]:
        return pts[0][1]
    if u >= pts[-1][0]:
        return pts[-1][1]
    n = len(pts)
    d = [(pts[k + 1][1] - pts[k][1]) / (pts[k + 1][0] - pts[k][0]) for k in range(n - 1)]
    m = [0.0] * n
    m[0] = d[0]
    m[-1] = d[-1]
    for k in range(1, n - 1):
        if d[k - 1] * d[k] <= 0.0:
            m[k] = 0.0
        else:
            w1 = 2.0 * (pts[k + 1][0] - pts[k][0]) + (pts[k][0] - pts[k - 1][0])
            w2 = (pts[k + 1][0] - pts[k][0]) + 2.0 * (pts[k][0] - pts[k - 1][0])
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    for i in range(n - 1):
        u0, y0 = pts[i]
        u1, y1 = pts[i + 1]
        if u0 <= u <= u1:
            h = u1 - u0
            t = (u - u0) / h
            h00 = 2 * t**3 - 3 * t**2 + 1
            h10 = t**3 - 2 * t**2 + t
            h01 = -2 * t**3 + 3 * t**2
            h11 = t**3 - t**2
            return h00 * y0 + h10 * h * m[i] + h01 * y1 + h11 * h * m[i + 1]
    return pts[-1][1]


def build_base(p):
    """
    Build the modular saucer lamp base with E27 split-clamp holder and rear (+Y) cord routing.
    Front of lamp faces -Y so standard FreeCAD Front view shows the seamless front face.
    """
    base_r = p["BaseOD"] / 2.0
    base_h = p["BaseHeight"]
    floor_h = p["BaseFloor"]
    rim_w = p["BaseRimWall"]
    inner_r = base_r - rim_w

    sock_ir = p["SocketID"] / 2.0
    sock_or = sock_ir + p["SocketWall"]
    sock_h = p["SocketHeight"]
    slot_w = p["CableSlotWidth"]

    # 1. Outer saucer body (cylinder minus recessed pocket)
    outer_cyl = Part.makeCylinder(base_r, base_h)
    pocket = Part.makeCylinder(inner_r, base_h - floor_h + 1.0, App.Vector(0, 0, floor_h))
    saucer = outer_cyl.cut(pocket)

    # 2. Subtle inner shade-retention detents spaced 120 deg (at -90, +30, +150 deg, clear of +Y rear)
    detent_r = 2.0
    detent_z = floor_h + (base_h - floor_h) * 0.55
    for idx in range(int(p["DetentCount"])):
        ang = math.radians(-90.0 + idx * 120.0)
        radial_pos = inner_r + detent_r - p["DetentDepth"]
        cx = radial_pos * math.cos(ang)
        cy = radial_pos * math.sin(ang)
        nub = Part.makeSphere(detent_r, App.Vector(cx, cy, detent_z))
        nub = nub.common(Part.makeCylinder(base_r - 0.5, base_h))
        saucer = saucer.fuse(nub)

    # 3. Central E27 socket holder cup (sits on base floor, extends upward by sock_h)
    sock_outer = Part.makeCylinder(sock_or, sock_h, App.Vector(0, 0, floor_h))
    sock_inner = Part.makeCylinder(sock_ir, sock_h + 2.0, App.Vector(0, 0, floor_h + 1.2))
    socket_cup = sock_outer.cut(sock_inner)

    # 4. Rounded, support-free split-clamp ears at top rear (+Y) of socket cup
    ear_h = p["ClampEarHeight"]
    ear_r = ear_h / 2.0
    ear_pro = p["ClampEarProtrusion"]
    ear_t = p["ClampEarThick"]
    ear_top_z = floor_h + sock_h
    ear_mid_z = ear_top_z - ear_r
    ear_tip_y = sock_or + ear_pro - ear_r  # Center of rounded outer tip & screw hole
    ear_root_y = sock_or - 3.0             # Overlap cleanly into cylinder wall

    # Build 2D profile in YZ plane with 45-degree bottom support gusset for support-free printing
    # Profile vertices: top-root -> top-tip -> (semicircle around tip) -> bot-tip -> 45-deg gusset -> wall
    gusset_drop = max(0.0, ear_tip_y - sock_or + 1.5)
    p1 = App.Vector(0, ear_root_y, ear_top_z)
    p2 = App.Vector(0, ear_tip_y, ear_top_z)
    p_arc_mid = App.Vector(0, ear_tip_y + ear_r, ear_mid_z)
    p3 = App.Vector(0, ear_tip_y, ear_top_z - ear_h)
    p4 = App.Vector(0, sock_or - 1.0, ear_top_z - ear_h - gusset_drop)
    p5 = App.Vector(0, ear_root_y, ear_top_z - ear_h - gusset_drop)

    ear_edges = [
        Part.makeLine(p1, p2),
        Part.Arc(p2, p_arc_mid, p3).toShape(),
        Part.makeLine(p3, p4),
        Part.makeLine(p4, p5),
        Part.makeLine(p5, p1),
    ]
    ear_face_template = Part.Face(Part.Wire(ear_edges))

    ears = None
    for side in (-1.0, 1.0):
        x0 = (slot_w / 2.0) if side > 0 else -(slot_w / 2.0 + ear_t)
        f_copy = ear_face_template.copy()
        f_copy.translate(App.Vector(x0, 0, 0))
        ear_solid = f_copy.extrude(App.Vector(ear_t, 0, 0))
        ears = ear_solid if ears is None else ears.fuse(ear_solid)

    base = saucer.fuse(socket_cup).fuse(ears)

    # 5. Cut vertical cable / clamp slot along rear (+Y) of socket cup
    slot_box = Part.makeBox(
        slot_w,
        sock_or + ear_pro + 6.0,
        sock_h + 6.0,
        App.Vector(-slot_w / 2.0, 0.0, floor_h - 0.5),
    )
    base = base.cut(slot_box)

    # 6. Drill horizontal M3 / zip-tie hole cleanly centered inside the rounded clamp ears
    clamp_hole = Part.makeCylinder(
        p["ClampHoleDia"] / 2.0,
        slot_w + 2.0 * ear_t + 6.0,
        App.Vector(-(slot_w / 2.0 + ear_t + 3.0), ear_tip_y, ear_mid_z),
        App.Vector(1, 0, 0),
    )
    base = base.cut(clamp_hole)

    # 7. Central wire passage + underside rear (+Y) cord exit channel (stays cleanly below BaseFloor!)
    cw = p["CordChannelWidth"]
    ch = min(p["CordChannelHeight"], floor_h - 1.4)  # Guarantee >= 1.4 mm solid floor roof

    # Central wire passage under socket cup
    wire_hole = Part.makeCylinder(10.5, floor_h + 3.0, App.Vector(0, 0, -0.5))
    # Rear passage through socket cup floor so cord drops straight into underside channel
    socket_cord_pass = Part.makeBox(
        cw,
        sock_or + 1.0,
        floor_h + 2.0,
        App.Vector(-cw / 2.0, 0.0, -0.5),
    )
    # Underside flat-roofed channel from center straight out rear (+Y) rim edge
    # Arch top at outer rim for easy bridging & clean appearance
    arch_r = min(cw / 2.0, ch * 0.45)
    under_box = Part.makeBox(
        cw,
        base_r + 4.0,
        ch - arch_r + 1.0,
        App.Vector(-cw / 2.0, 0.0, -1.0),
    )
    # Roof chamfered / rounded slightly inside floor
    under_top = Part.makeBox(
        cw - 1.0,
        base_r + 4.0,
        ch + 1.0,
        App.Vector(-(cw - 1.0) / 2.0, 0.0, -1.0),
    )

    base = base.cut(wire_hole)
    base = base.cut(socket_cord_pass)
    base = base.cut(under_box)
    base = base.cut(under_top)

    base = base.removeSplitter()

    # 8. Subtle fillets on outer rim top edges & socket top inner lead-in
    fillet_edges = []
    for e in base.Edges:
        if isinstance(e.Curve, Part.Circle):
            r = e.Curve.Radius
            z = e.Curve.Center.z
            if abs(r - base_r) < 0.2 and abs(z - base_h) < 0.2:
                fillet_edges.append(e)
            elif abs(r - inner_r) < 0.2 and abs(z - base_h) < 0.2:
                fillet_edges.append(e)
            elif abs(r - sock_ir) < 0.2 and abs(z - (floor_h + sock_h)) < 0.2:
                fillet_edges.append(e)
    if fillet_edges:
        try:
            base = base.makeFillet(0.6, fillet_edges)
        except Exception as exc:
            print("Note: skipped optional base rim fillet:", exc)

    return base


def build_ikea_lockring_base(p, hole_dia, pedestal_od, cavity_id, deck_top_z):
    """
    Build a 100% support-free, zero-screw modular saucer base for IKEA threaded
    cord sets (STRALA E14 or HEMMA / SEKOND E27) using IKEA's included plastic
    shade locking ring.

    Assembly (no wire cutting, no screws, no glue):
      1. Push the IKEA socket up from underneath through the central hole.
      2. Screw IKEA's original locking ring down from above onto the flat deck.
      3. Tuck the cord into the rear (+Y) underside exit channel.
      4. Screw in an IKEA SOLHETTA or TRADFRI LED bulb and drop on the spiral shade.
    """
    base_r = p["BaseOD"] / 2.0
    base_h = p["IkeaBaseHeight"]
    floor_h = p["IkeaBaseFloor"]
    rim_w = p["BaseRimWall"]
    inner_r = base_r - rim_w
    deck_t = p["IkeaDeckThick"]

    ped_r = pedestal_od / 2.0
    r_cav = cavity_id / 2.0
    r_hole = hole_dia / 2.0

    # 1. Outer saucer matching exact SpiralShade collar fit (BaseID = 112.0 mm)
    outer_cyl = Part.makeCylinder(base_r, base_h)
    pocket = Part.makeCylinder(inner_r, base_h - floor_h + 1.0, App.Vector(0, 0, floor_h))
    saucer = outer_cyl.cut(pocket)

    # 2. 3 subtle internal shade-retention detents (clear of +Y rear cord exit)
    detent_r = 2.0
    detent_z = floor_h + (base_h - floor_h) * 0.55
    for idx in range(int(p["DetentCount"])):
        ang = math.radians(-90.0 + idx * 120.0)
        radial_pos = inner_r + detent_r - p["DetentDepth"]
        cx = radial_pos * math.cos(ang)
        cy = radial_pos * math.sin(ang)
        nub = Part.makeSphere(detent_r, App.Vector(cx, cy, detent_z))
        nub = nub.common(Part.makeCylinder(base_r - 0.5, base_h))
        saucer = saucer.fuse(nub)

    # 3. Central lock-ring mounting pedestal
    pedestal = Part.makeCylinder(ped_r, deck_top_z)
    base = saucer.fuse(pedestal)

    # 4. Support-free underside cavity with exact 45-deg internal transition cone
    deck_bot_z = deck_top_z - deck_t
    cone_h = max(0.5, r_cav - r_hole)
    cone_bot_z = deck_bot_z - cone_h

    cav_cyl = Part.makeCylinder(r_cav, cone_bot_z + 1.1, App.Vector(0, 0, -1.0))
    cav_cone = Part.makeCone(r_cav, r_hole, cone_h + 0.05, App.Vector(0, 0, cone_bot_z))
    mount_hole = Part.makeCylinder(r_hole, deck_t + 2.0, App.Vector(0, 0, deck_bot_z - 0.5))

    base = base.cut(cav_cyl)
    base = base.cut(cav_cone)
    base = base.cut(mount_hole)

    # 5. Rear (+Y) underside cord exit channel (fits flat STRALA & braided SEKOND cords)
    cw = p["IkeaCordWidth"]
    ch = min(p["IkeaCordHeight"], floor_h - 1.6)
    under_chan = Part.makeBox(
        cw,
        base_r + 4.0,
        ch + 1.0,
        App.Vector(-cw / 2.0, 0.0, -1.0),
    )
    base = base.cut(under_chan)
    base = base.removeSplitter()

    # 6. Clean fillets on rim top and pedestal outer top edge
    fillet_edges = []
    for e in base.Edges:
        if isinstance(e.Curve, Part.Circle):
            r = e.Curve.Radius
            z = e.Curve.Center.z
            if abs(r - base_r) < 0.2 and abs(z - base_h) < 0.2:
                fillet_edges.append(e)
            elif abs(r - inner_r) < 0.2 and abs(z - base_h) < 0.2:
                fillet_edges.append(e)
            elif abs(r - ped_r) < 0.2 and abs(z - deck_top_z) < 0.2:
                fillet_edges.append(e)
    if fillet_edges:
        try:
            base = base.makeFillet(0.6, fillet_edges)
        except Exception as exc:
            print("Note: skipped optional IKEA base fillet:", exc)

    return base


def shade_profile_radius(u, p):
    """
    Smooth vertical base radius profile R(u) for u in [0, 1].
    Matches reel f_06.5.png silhouette:
      - Smooth cylindrical lower collar (u = 0.00 .. collar_u) fitting inside BaseID
      - Flared lower shoulder (v ~ 0.11)
      - Subtle mid-height waist (v ~ 0.56)
      - Fuller upper shoulder (v ~ 0.84)
      - Smoothly tapered open top mouth (v = 1.00)
    """
    collar_r = (p["BaseOD"] / 2.0) - p["BaseRimWall"] - p["CollarClearance"]
    collar_u = p["CollarHeight"] / p["ShadeHeight"]

    if u <= collar_u:
        return collar_r

    v = (u - collar_u) / (1.0 - collar_u)

    ctrl = [
        (0.00, collar_r),
        (0.03, collar_r + 1.1),
        (0.11, p["BottomShoulderR"]),
        (0.25, p["BottomShoulderR"] - 1.0),
        (0.42, p["WaistR"] + 0.8),
        (0.56, p["WaistR"]),
        (0.72, p["BottomShoulderR"] + 0.5),
        (0.84, p["UpperShoulderR"]),
        (0.92, p["UpperShoulderR"] - 3.0),
        (0.97, p["TopMouthR"] + 1.2),
        (1.00, p["TopMouthR"]),
    ]
    return catmull_rom_eval(ctrl, v)


def shade_twist_rad(u, p):
    """
    Smooth S-curve spiral twist phi(u) in radians.
    Sweeps steadily bottom-left to top-right on the front (-Y) face,
    easing cleanly into vertical near the collar and top mouth.
    """
    collar_u = p["CollarHeight"] / p["ShadeHeight"]
    if u <= collar_u * 0.75:
        return 0.0
    v = (u - collar_u * 0.75) / (1.0 - collar_u * 0.75)
    s = v * v * (3.0 - 2.0 * v)
    t_curve = 0.42 * v + 0.58 * s
    return math.radians(p["TwistDeg"]) * t_curve


def shade_radial_offset(alpha, u, p):
    """
    Sculpted spiral rib modulation at relative angle alpha = N * (theta - phi(u)).
    Combines:
      - 16 primary flutes with crisp crests and smooth wide concave valleys
      - 16 intermediate secondary ribs (2N harmonic) strong in lower half, smoothly
        fading out through mid-height (v = 0.30..0.68) just like the reel!
    """
    collar_u = p["CollarHeight"] / p["ShadeHeight"]
    if u <= collar_u:
        return 0.0

    v = (u - collar_u) / (1.0 - collar_u)

    # Smooth fade-in above collar
    fade_in = smoothstep(0.0, 0.09, v)
    # Smooth lip softening near the open top mouth so the top rim is clean and sleek
    top_fade = 1.0 - 0.88 * smoothstep(0.86, 1.00, v)

    # Primary flute amplitude: moderate at bottom, bold and sculptural through upper half
    a1_env = (0.34 + 0.66 * smoothstep(0.26, 0.70, v)) * fade_in * top_fade
    a1 = p["PrimaryAmpMax"] * a1_env

    # Secondary rib amplitude (2N): strong across lower shoulder & lower body, fades out by v ~ 0.68
    a2_env = fade_in * (1.0 - smoothstep(0.30, 0.68, v))
    a2 = p["SecondaryAmpMax"] * a2_env

    # Crisp scalloped crest profile for primary flutes (slightly asymmetric swept crest + wide concave valley)
    primary_wave = (
        0.74 * math.cos(alpha)
        + 0.20 * math.cos(2.0 * alpha - 0.28)
        + 0.06 * math.cos(3.0 * alpha - 0.56)
    )

    # Secondary ribs sit cleanly midway between primary crests
    secondary_wave = 0.85 * math.cos(2.0 * alpha) + 0.15 * math.cos(4.0 * alpha)

    return a1 * primary_wave + a2 * secondary_wave


def build_bspline_surface(u_vals, p, radial_shrink=0.0, n_v=256):
    """
    Build an exact periodic-in-V (angle), clamped-in-U (height) cubic BSplineSurface.
    V-iso curves track the helical twist phi(u) so spiral crests remain razor-clean
    with C^2 periodic continuity and exact planar end rims at Z=0 and Z=ShadeHeight.
    """
    n_u = len(u_vals)
    n_ribs = int(p["PrimaryRibs"])
    poles = []
    for u in u_vals:
        z = u * p["ShadeHeight"]
        r_base = shade_profile_radius(u, p) - radial_shrink
        phi = shade_twist_rad(u, p)
        row = []
        for i in range(n_v):
            dtheta = 2.0 * math.pi * i / n_v
            theta = phi + dtheta
            alpha = n_ribs * dtheta
            r = r_base + shade_radial_offset(alpha, u, p)
            row.append(App.Vector(r * math.cos(theta), r * math.sin(theta), z))
        poles.append(row)

    deg_u = 3
    n_int_u = n_u - deg_u - 1
    uknots = [0.0] + [(k + 1.0) / (n_int_u + 1.0) for k in range(n_int_u)] + [1.0]
    umults = [deg_u + 1] + [1] * n_int_u + [deg_u + 1]

    deg_v = 3
    vknots = [k / float(n_v) for k in range(n_v + 1)]
    vmults = [1] * (n_v + 1)

    surf = Part.BSplineSurface()
    surf.buildFromPolesMultsKnots(poles, umults, vmults, uknots, vknots, False, True, deg_u, deg_v)
    return surf


def build_shades(p):
    """
    Build both:
      1. SpiralShade_VaseMode: Watertight solid outer envelope for Spiral Vase Mode printing
      2. SpiralShade_Hollow:   Watertight hollow shell (WallThick) open at top and bottom
    """
    n_u = 68
    u_vals = [j / float(n_u - 1) for j in range(n_u)]
    print(f"Building NURBS shade surfaces ({n_u} x 256 poles)...")

    outer_surf = build_bspline_surface(u_vals, p, radial_shrink=0.0, n_v=256)
    inner_surf = build_bspline_surface(u_vals, p, radial_shrink=p["WallThick"], n_v=256)

    outer_face = outer_surf.toShape()
    inner_face = inner_surf.toShape()

    w_out_bot = Part.Wire([outer_surf.uIso(0.0).toShape()])
    w_out_top = Part.Wire([outer_surf.uIso(1.0).toShape()])
    w_in_bot = Part.Wire([inner_surf.uIso(0.0).toShape()])
    w_in_top = Part.Wire([inner_surf.uIso(1.0).toShape()])

    # 1. Vase-Mode Solid Shade
    f_vase_bot = Part.Face(w_out_bot)
    f_vase_top = Part.Face(w_out_top)
    vase_shell = Part.makeShell([outer_face, f_vase_bot, f_vase_top])
    vase_shell.sewShape()
    vase_solid = Part.makeSolid(vase_shell)
    if vase_solid.Volume < 0:
        vase_solid.reverse()

    # 2. Hollow Shelled Shade
    inner_face_rev = inner_face.copy()
    inner_face_rev.reverse()
    f_hol_bot = Part.Face(w_out_bot).cut(Part.Face(w_in_bot))
    f_hol_top = Part.Face(w_out_top).cut(Part.Face(w_in_top))

    hollow_faces = [outer_face, inner_face_rev] + list(f_hol_bot.Faces) + list(f_hol_top.Faces)
    hollow_shell = Part.makeShell(hollow_faces)
    hollow_shell.sewShape()
    hollow_solid = Part.makeSolid(hollow_shell)
    if hollow_solid.Volume < 0:
        hollow_solid.reverse()

    print("OCCT check -> VaseMode:", vase_solid.check(True), "| Hollow:", hollow_solid.check(True))
    return vase_solid, hollow_solid


def populate_spreadsheet(doc, p):
    """Add a documented Params spreadsheet to the FreeCAD document."""
    sheet = doc.addObject("Spreadsheet::Sheet", "Params")
    sheet.set("A1", "Parameter")
    sheet.set("B1", "Value")
    sheet.set("C1", "Unit")
    row = 2
    for key, val in p.items():
        sheet.set(f"A{row}", key)
        sheet.set(f"B{row}", str(val))
        unit = "deg" if "Deg" in key else ("count" if "Count" in key or "Ribs" in key else "mm")
        sheet.set(f"C{row}", unit)
        sheet.setAlias(f"B{row}", key)
        row += 1
    doc.recompute()
    return sheet


def export_stl(shape, path, linear_deflection=0.12, angular_deflection=0.25):
    mesh = MeshPart.meshFromShape(
        Shape=shape,
        LinearDeflection=linear_deflection,
        AngularDeflection=angular_deflection,
        Relative=False,
    )
    mesh.write(path)
    print(f"Exported STL: {path} (facets={mesh.CountFacets}, watertight={mesh.isSolid()})")


def main():
    doc = App.newDocument("MinimalistSpiralLamp")
    populate_spreadsheet(doc, PARAMS)

    print("Building LampBase_IKEA_STRALA_E14...")
    strala_base = build_ikea_lockring_base(
        PARAMS,
        hole_dia=PARAMS["StralaHoleDia"],
        pedestal_od=PARAMS["StralaPedestalOD"],
        cavity_id=PARAMS["StralaCavityID"],
        deck_top_z=PARAMS["StralaDeckTopZ"],
    )
    print(
        f"LampBase_IKEA_STRALA_E14: valid={strala_base.isValid()}, "
        f"check={strala_base.check(True)}, vol={strala_base.Volume:.1f} mm^3"
    )

    print("Building LampBase_IKEA_E27_LockRing...")
    ikea_e27_base = build_ikea_lockring_base(
        PARAMS,
        hole_dia=PARAMS["IkeaE27HoleDia"],
        pedestal_od=PARAMS["IkeaE27PedestalOD"],
        cavity_id=PARAMS["IkeaE27CavityID"],
        deck_top_z=PARAMS["IkeaE27DeckTopZ"],
    )
    print(
        f"LampBase_IKEA_E27_LockRing: valid={ikea_e27_base.isValid()}, "
        f"check={ikea_e27_base.check(True)}, vol={ikea_e27_base.Volume:.1f} mm^3"
    )

    print("Building LampBase (Generic E27 Clamp)...")
    clamp_base = build_base(PARAMS)
    print(
        f"LampBase: valid={clamp_base.isValid()}, check={clamp_base.check(True)}, "
        f"vol={clamp_base.Volume:.1f} mm^3"
    )

    print("Building SpiralShade (VaseMode + Hollow)...")
    vase_shape, hollow_shape = build_shades(PARAMS)
    print(
        f"SpiralShade_VaseMode: valid={vase_shape.isValid()}, vol={vase_shape.Volume:.1f} mm^3"
    )
    print(
        f"SpiralShade_Hollow: valid={hollow_shape.isValid()}, vol={hollow_shape.Volume:.1f} mm^3"
    )

    # Main assembled view at origin uses IKEA STRALA E14 base + seated SpiralShade_Hollow
    strala_obj = doc.addObject("Part::Feature", "LampBase_IKEA_STRALA_E14")
    strala_obj.Shape = strala_base

    seat_z = PARAMS["IkeaBaseFloor"] + 0.2
    hollow_obj = doc.addObject("Part::Feature", "SpiralShade_Hollow")
    hollow_obj.Shape = hollow_shape
    hollow_obj.Placement.Base = App.Vector(0, 0, seat_z)

    # Additional bases and VaseMode print solid laid out cleanly along +X at Z=0
    ikea_e27_obj = doc.addObject("Part::Feature", "LampBase_IKEA_E27_LockRing")
    ikea_e27_obj.Shape = ikea_e27_base
    ikea_e27_obj.Placement.Base = App.Vector(150.0, 0, 0)

    clamp_obj = doc.addObject("Part::Feature", "LampBase_Generic_E27_Clamp")
    clamp_obj.Shape = clamp_base
    clamp_obj.Placement.Base = App.Vector(300.0, 0, 0)

    vase_obj = doc.addObject("Part::Feature", "SpiralShade_VaseMode")
    vase_obj.Shape = vase_shape
    vase_obj.Placement.Base = App.Vector(-175.0, 0, 0)

    doc.recompute()

    fcstd_path = os.path.join(OUT_DIR, "minimalist_spiral_lamp.FCStd")
    doc.saveAs(fcstd_path)
    print(f"Saved FreeCAD document: {fcstd_path}")

    # Export print-ready STLs & STEPs (all flat at Z=0!)
    export_stl(strala_base, os.path.join(OUT_DIR, "LampBase_IKEA_STRALA_E14.stl"), 0.08, 0.20)
    export_stl(ikea_e27_base, os.path.join(OUT_DIR, "LampBase_IKEA_E27_LockRing.stl"), 0.08, 0.20)
    export_stl(clamp_base, os.path.join(OUT_DIR, "LampBase.stl"), 0.08, 0.20)
    export_stl(vase_shape, os.path.join(OUT_DIR, "SpiralShade_VaseMode.stl"), 0.12, 0.22)
    export_stl(hollow_shape, os.path.join(OUT_DIR, "SpiralShade_Hollow.stl"), 0.12, 0.22)

    strala_base.exportStep(os.path.join(OUT_DIR, "LampBase_IKEA_STRALA_E14.step"))
    ikea_e27_base.exportStep(os.path.join(OUT_DIR, "LampBase_IKEA_E27_LockRing.step"))
    clamp_base.exportStep(os.path.join(OUT_DIR, "LampBase.step"))
    vase_shape.exportStep(os.path.join(OUT_DIR, "SpiralShade_VaseMode.step"))
    hollow_shape.exportStep(os.path.join(OUT_DIR, "SpiralShade_Hollow.step"))
    print("Exported STEP files successfully.")


if __name__ == "__main__":
    main()
