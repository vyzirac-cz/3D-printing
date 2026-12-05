"""
Parametric FreeCAD generator for the Minimalist Spiral Lamp (Lara Twist-Lock Edition)
Modeled from Instagram reels DghtgENhckA & DgNHE68BnOs (kraken.decor):
  - Lara-style 3-start coarse helical twist-lock bayonet mount (~1/3 turn to lock)
    built seamlessly into both the base inner rim and the vase-mode shade collar.
  - Three interchangeable support-free modular bases (all fit the exact same shade):
      1. LampBase_IKEA_STRALA_E14     (zero-screw IKEA STRALA E14 lock-ring mount)
      2. LampBase_IKEA_E27_LockRing   (zero-screw IKEA HEMMA/SEKOND E27 lock-ring mount)
      3. LampBase                     (generic smooth E27 split-clamp + open rear cord slot)
  - Sculpted spiral lamp shade with 16 primary + 16 fading secondary spiral flutes,
    organic waisted barrel silhouette, and vase-mode printable 3-start threaded collar.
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
    # Modular Saucer Base & Lara Twist-Lock Thread (front is -Y, rear cord exit is +Y)
    "BaseOD": 120.0,            # Outer diameter of saucer base
    "BaseHeight": 21.0,         # Total height of outer rim (fits 13.0 mm threaded pocket)
    "BaseFloor": 6.0,           # Floor thickness for generic E27 clamp base
    "BaseRimWall": 4.0,         # Nominal outer rim wall -> pocket major ID = 112.0 mm (R = 56.0)
    # 3-Start Coarse Helical Twist-Lock Thread (support-free ~43 deg flanks)
    "ThreadStarts": 3,          # 3-start twist-lock (1/3 turn engages fully)
    "ThreadLead": 12.0,         # Axial travel per full turn -> 4.0 mm spacing between starts
    "ThreadDepth": 1.25,        # Radial protrusion of both base inner ridge and shade outer ridge
    "ThreadRadialClear": 0.60,  # Radial clearance between mating crest and root
    "ThreadMarginBot": 1.8,     # Smooth lead-out above pocket floor
    "ThreadMarginTop": 1.6,     # Smooth lead-in below top of base rim
    # Generic E27 Split-Clamp Base (Reel DgNHE68BnOs style)
    "SocketID": 40.5,           # Smooth cylindrical E27 socket inner diameter
    "SocketWall": 3.0,          # Socket holder wall thickness -> OD = 46.5 mm
    "SocketHeight": 38.0,       # Height of socket cup above base floor
    "CableSlotWidth": 9.0,      # Vertical cord/clamp slot width on rear (+Y) of socket cup
    "ClampEarHeight": 9.0,      # Height of top split-clamp ears
    "ClampEarProtrusion": 8.5,  # Radial protrusion of rounded ears beyond socket OD
    "ClampEarThick": 3.2,       # Thickness of each clamp ear
    "ClampHoleDia": 3.2,        # M3 screw or zip-tie hole diameter
    "CordChannelWidth": 7.5,    # Rear cord exit slot/channel width
    "CordChannelHeight": 4.5,   # Rear underside cord channel height (generic base)
    # IKEA Lock-Ring Bases (STRALA E14 + HEMMA/SEKOND E27)
    "IkeaBaseHeight": 21.0,     # Outer rim height (8 mm floor + 13 mm threaded shade pocket)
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
    "CollarHeight": 15.0,       # Cylindrical twist-lock collar height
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


def clamped_cubic_knots(params):
    """Build Greville-averaged clamped cubic knot vector for arbitrary non-uniform params."""
    n = len(params)
    deg = 3
    p_min, p_max = params[0], params[-1]
    t = [(x - p_min) / (p_max - p_min) for x in params]
    internal = [(t[j] + t[j + 1] + t[j + 2]) / 3.0 for j in range(1, n - deg)]
    uknots = [0.0] + internal + [1.0]
    umults = [deg + 1] + [1] * len(internal) + [deg + 1]
    return uknots, umults


def thread_ridge_wave(phase):
    """
    Smooth support-free thread crest profile in [0, 1] peaking at phase = 0 (mod 2*pi).
    Width at half-height is ~38% of pitch (~1.5 mm of 4.0 mm pitch) with ~43 deg flanks,
    leaving generous axial clearance (~0.8 mm) between mating 3D-printed threads.
    """
    c = 0.5 * (1.0 + math.cos(phase))  # in [0, 1]
    return c ** 2.4


def build_threaded_saucer(p, base_h, floor_h):
    """
    Build the Lara-style modular saucer outer ring with a 3-start coarse internal
    right-hand helical twist-lock thread directly on the pocket inner wall.
    Constructed via exact periodic NURBS pocket cut for zero OCCT errors.
    """
    base_r = p["BaseOD"] / 2.0
    major_r = base_r - p["BaseRimWall"]  # 56.0 mm pocket major radius
    depth = p["ThreadDepth"]             # 1.25 mm inward thread ridge -> minor R = 54.75 mm
    starts = int(p["ThreadStarts"])
    lead = p["ThreadLead"]

    z_start = floor_h
    z_end = base_h + 1.0  # extend 1 mm above rim for clean boolean cut
    z_th_bot = floor_h + p["ThreadMarginBot"]
    z_th_top = base_h - p["ThreadMarginTop"]

    # Dense Z sampling inside pocket for crisp 43-deg thread profile
    n_u = 52
    z_vals = [z_start + (z_end - z_start) * j / float(n_u - 1) for j in range(n_u)]
    n_v = 192
    poles = []
    for z in z_vals:
        # Smooth envelope fades thread ridges out near pocket floor & rim top lead-in
        env = smoothstep(z_th_bot - 1.2, z_th_bot + 0.6, z) * (1.0 - smoothstep(z_th_top - 0.6, z_th_top + 1.0, z))
        # Relative Z above pocket floor for exact phase matching with shade collar
        z_rel = z - floor_h
        row = []
        for i in range(n_v):
            theta = 2.0 * math.pi * i / n_v
            # Right-hand helix: phase = starts * (theta - 2*pi*z_rel / lead)
            # Base inner wall ridges sit at phase = 0 (so shade peaks sit at phase = pi!)
            phase = starts * (theta - 2.0 * math.pi * z_rel / lead)
            r = major_r - depth * env * thread_ridge_wave(phase)
            row.append(App.Vector(r * math.cos(theta), r * math.sin(theta), z))
        poles.append(row)

    uknots, umults = clamped_cubic_knots(z_vals)
    vknots = [k / float(n_v) for k in range(n_v + 1)]
    vmults = [1] * (n_v + 1)

    surf = Part.BSplineSurface()
    surf.buildFromPolesMultsKnots(poles, umults, vmults, uknots, vknots, False, True, 3, 3)
    pocket_face = surf.toShape()
    f_bot = Part.Face(Part.Wire([surf.uIso(0.0).toShape()]))
    f_top = Part.Face(Part.Wire([surf.uIso(1.0).toShape()]))
    pocket_shell = Part.makeShell([pocket_face, f_bot, f_top])
    pocket_shell.sewShape()
    pocket_solid = Part.makeSolid(pocket_shell)
    if pocket_solid.Volume < 0:
        pocket_solid.reverse()

    outer_cyl = Part.makeCylinder(base_r, base_h)
    saucer = outer_cyl.cut(pocket_solid)
    return saucer


def build_base(p):
    """
    Build the Lara-style modular saucer lamp base (Reel DgNHE68BnOs) with:
      - 3-start internal twist-lock shade thread
      - Central smooth E27 split-clamp socket cup with 45-deg gusseted ears
      - Open-top rear (+Y) outer rim cord slot so a pre-wired lamp cord drops right in
    """
    base_r = p["BaseOD"] / 2.0
    base_h = p["BaseHeight"]
    floor_h = p["BaseFloor"]
    inner_r = base_r - p["BaseRimWall"]

    sock_ir = p["SocketID"] / 2.0
    sock_or = sock_ir + p["SocketWall"]
    sock_h = p["SocketHeight"]
    slot_w = p["CableSlotWidth"]

    # 1. Lara threaded saucer
    saucer = build_threaded_saucer(p, base_h, floor_h)

    # 2. Central E27 socket holder cup
    sock_outer = Part.makeCylinder(sock_or, sock_h, App.Vector(0, 0, floor_h))
    sock_inner = Part.makeCylinder(sock_ir, sock_h + 2.0, App.Vector(0, 0, floor_h + 1.2))
    socket_cup = sock_outer.cut(sock_inner)

    # 3. Rounded, support-free split-clamp ears at top rear (+Y) of socket cup
    ear_h = p["ClampEarHeight"]
    ear_r = ear_h / 2.0
    ear_pro = p["ClampEarProtrusion"]
    ear_t = p["ClampEarThick"]
    ear_top_z = floor_h + sock_h
    ear_mid_z = ear_top_z - ear_r
    ear_tip_y = sock_or + ear_pro - ear_r
    ear_root_y = sock_or - 3.0

    gusset_drop = max(0.0, ear_tip_y - sock_or + 1.5)
    p1 = App.Vector(0, ear_root_y, ear_top_z)
    p2 = App.Vector(0, ear_tip_y, ear_top_z)
    p_arc_mid = App.Vector(0, ear_tip_y + ear_r, ear_mid_z)
    p3 = App.Vector(0, ear_tip_y, ear_top_z - ear_h)
    p4 = App.Vector(0, sock_or - 1.0, ear_top_z - ear_h - gusset_drop)
    p5 = App.Vector(0, ear_root_y, ear_top_z - ear_h - gusset_drop)

    ear_face_template = Part.Face(Part.Wire([
        Part.makeLine(p1, p2),
        Part.Arc(p2, p_arc_mid, p3).toShape(),
        Part.makeLine(p3, p4),
        Part.makeLine(p4, p5),
        Part.makeLine(p5, p1),
    ]))

    ears = None
    for side in (-1.0, 1.0):
        x0 = (slot_w / 2.0) if side > 0 else -(slot_w / 2.0 + ear_t)
        f_copy = ear_face_template.copy()
        f_copy.translate(App.Vector(x0, 0, 0))
        ear_solid = f_copy.extrude(App.Vector(ear_t, 0, 0))
        ears = ear_solid if ears is None else ears.fuse(ear_solid)

    base = saucer.fuse(socket_cup).fuse(ears)

    # 4. Vertical cable / clamp slot along rear (+Y) of socket cup
    slot_box = Part.makeBox(
        slot_w,
        sock_or + ear_pro + 6.0,
        sock_h + 6.0,
        App.Vector(-slot_w / 2.0, 0.0, floor_h - 0.5),
    )
    base = base.cut(slot_box)

    # 5. Horizontal M3 / zip-tie hole through clamp ears
    clamp_hole = Part.makeCylinder(
        p["ClampHoleDia"] / 2.0,
        slot_w + 2.0 * ear_t + 6.0,
        App.Vector(-(slot_w / 2.0 + ear_t + 3.0), ear_tip_y, ear_mid_z),
        App.Vector(1, 0, 0),
    )
    base = base.cut(clamp_hole)

    # 6. Open-top rear (+Y) outer rim cord drop-in slot (Reel DgNHE68BnOs style)
    # Lets a pre-wired cord with plug & switch drop straight in without cutting
    cw = p["CordChannelWidth"]
    rim_drop_slot = Part.makeBox(
        cw,
        p["BaseRimWall"] + 6.0,
        base_h - floor_h + 4.0,
        App.Vector(-cw / 2.0, inner_r - 2.0, floor_h - 0.5),
    )
    base = base.cut(rim_drop_slot)

    base = base.removeSplitter()

    # 7. Subtle outer rim & socket top fillets
    fillet_edges = []
    for e in base.Edges:
        if isinstance(e.Curve, Part.Circle):
            r = e.Curve.Radius
            z = e.Curve.Center.z
            if abs(r - base_r) < 0.2 and abs(z - base_h) < 0.2:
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
    Build a 100% support-free, zero-screw Lara twist-lock saucer base for IKEA threaded
    cord sets (STRALA E14 or HEMMA / SEKOND E27) using IKEA's included plastic locking ring.
    Features the exact same 3-start coarse internal twist-lock thread so shades lock with
    a quick ~1/3-turn twist!
    """
    base_r = p["BaseOD"] / 2.0
    base_h = p["IkeaBaseHeight"]
    floor_h = p["IkeaBaseFloor"]
    deck_t = p["IkeaDeckThick"]

    ped_r = pedestal_od / 2.0
    r_cav = cavity_id / 2.0
    r_hole = hole_dia / 2.0

    # 1. Lara 3-start internally threaded saucer
    saucer = build_threaded_saucer(p, base_h, floor_h)

    # 2. Central lock-ring mounting pedestal
    pedestal = Part.makeCylinder(ped_r, deck_top_z)
    base = saucer.fuse(pedestal)

    # 3. Support-free underside cavity with exact 45-deg internal transition cone
    deck_bot_z = deck_top_z - deck_t
    cone_h = max(0.5, r_cav - r_hole)
    cone_bot_z = deck_bot_z - cone_h

    cav_cyl = Part.makeCylinder(r_cav, cone_bot_z + 1.1, App.Vector(0, 0, -1.0))
    cav_cone = Part.makeCone(r_cav, r_hole, cone_h + 0.05, App.Vector(0, 0, cone_bot_z))
    mount_hole = Part.makeCylinder(r_hole, deck_t + 2.0, App.Vector(0, 0, deck_bot_z - 0.5))

    base = base.cut(cav_cyl)
    base = base.cut(cav_cone)
    base = base.cut(mount_hole)

    # 4. Rear (+Y) underside cord exit channel (fits flat STRALA & braided SEKOND cords)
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

    # 5. Clean fillets on rim outer top edge and pedestal outer top edge
    fillet_edges = []
    for e in base.Edges:
        if isinstance(e.Curve, Part.Circle):
            r = e.Curve.Radius
            z = e.Curve.Center.z
            if abs(r - base_r) < 0.2 and abs(z - base_h) < 0.2:
                fillet_edges.append(e)
            elif abs(r - ped_r) < 0.2 and abs(z - deck_top_z) < 0.2:
                fillet_edges.append(e)
    if fillet_edges:
        try:
            base = base.makeFillet(0.6, fillet_edges)
        except Exception as exc:
            print("Note: skipped optional IKEA base fillet:", exc)

    return base


def shade_collar_root_r(p):
    """Shade collar root radius leaving ThreadRadialClear inside base thread tips."""
    base_minor_r = (p["BaseOD"] / 2.0) - p["BaseRimWall"] - p["ThreadDepth"]
    return base_minor_r - p["ThreadRadialClear"]  # 56.0 - 1.25 - 0.60 = 54.15 mm


def shade_profile_radius(u, p):
    """
    Smooth vertical base radius profile R(u) for u in [0, 1].
    Collar (z = 0..CollarHeight) sits at shade_collar_root_r (54.15 mm) with the 3-start
    external twist-lock thread protruding to 55.40 mm (engaging 0.65 mm radially inside
    the base's 54.75 mm internal thread tips with 0.60 mm clearance all around).
    """
    collar_r = shade_collar_root_r(p)
    collar_u = p["CollarHeight"] / p["ShadeHeight"]

    if u <= collar_u:
        return collar_r

    v = (u - collar_u) / (1.0 - collar_u)

    ctrl = [
        (0.00, collar_r),
        (0.03, collar_r + 1.8),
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
    """Smooth S-curve spiral twist phi(u) in radians for the decorative flutes above collar."""
    collar_u = p["CollarHeight"] / p["ShadeHeight"]
    if u <= collar_u * 0.90:
        return 0.0
    v = (u - collar_u * 0.90) / (1.0 - collar_u * 0.90)
    s = v * v * (3.0 - 2.0 * v)
    t_curve = 0.42 * v + 0.58 * s
    return math.radians(p["TwistDeg"]) * t_curve


def shade_collar_thread_offset(theta, z, p):
    """
    3-start coarse external right-hand helical twist-lock thread on the shade lower collar.
    Matches build_threaded_saucer's internal thread phase + pi so crests nest in valleys.
    Vase-mode friendly (~42 deg overhang flanks, flat circular bottom 0..2.0 mm for clean brim).
    """
    z_bot = 2.0
    z_top = p["CollarHeight"] - 4.0  # 11.0 mm -> engages cleanly inside 13 mm pocket
    if z <= z_bot - 1.2 or z >= z_top + 1.4:
        return 0.0

    env = smoothstep(z_bot - 1.0, z_bot + 0.8, z) * (1.0 - smoothstep(z_top - 0.8, z_top + 1.2, z))
    starts = int(p["ThreadStarts"])
    lead = p["ThreadLead"]
    # Offset by +pi so shade thread peaks lock cleanly into base thread grooves
    phase = starts * (theta - 2.0 * math.pi * z / lead) + math.pi
    return p["ThreadDepth"] * env * thread_ridge_wave(phase)


def shade_flute_offset(alpha, u, p):
    """Sculpted 16 primary + 16 fading secondary spiral flutes above the threaded collar."""
    collar_u = p["CollarHeight"] / p["ShadeHeight"]
    if u <= collar_u:
        return 0.0

    v = (u - collar_u) / (1.0 - collar_u)

    fade_in = smoothstep(0.0, 0.09, v)
    top_fade = 1.0 - 0.88 * smoothstep(0.86, 1.00, v)

    a1_env = (0.34 + 0.66 * smoothstep(0.26, 0.70, v)) * fade_in * top_fade
    a1 = p["PrimaryAmpMax"] * a1_env

    a2_env = fade_in * (1.0 - smoothstep(0.30, 0.68, v))
    a2 = p["SecondaryAmpMax"] * a2_env

    primary_wave = (
        0.74 * math.cos(alpha)
        + 0.20 * math.cos(2.0 * alpha - 0.28)
        + 0.06 * math.cos(3.0 * alpha - 0.56)
    )
    secondary_wave = 0.85 * math.cos(2.0 * alpha) + 0.15 * math.cos(4.0 * alpha)
    return a1 * primary_wave + a2 * secondary_wave


def build_bspline_surface(u_vals, p, radial_shrink=0.0, n_v=256):
    """
    Build an exact periodic-in-V (angle), clamped-in-U (height) cubic BSplineSurface
    using Greville-averaged non-uniform knots for razor-sharp 3-start twist-lock threads
    on the bottom 15 mm collar and silky helical flutes above.
    """
    n_ribs = int(p["PrimaryRibs"])
    shade_h = p["ShadeHeight"]
    poles = []
    for u in u_vals:
        z = u * shade_h
        r_base = shade_profile_radius(u, p) - radial_shrink
        phi = shade_twist_rad(u, p)
        row = []
        for i in range(n_v):
            dtheta = 2.0 * math.pi * i / n_v
            theta = phi + dtheta
            alpha = n_ribs * dtheta
            r = (
                r_base
                + shade_collar_thread_offset(theta, z, p)
                + shade_flute_offset(alpha, u, p)
            )
            row.append(App.Vector(r * math.cos(theta), r * math.sin(theta), z))
        poles.append(row)

    uknots, umults = clamped_cubic_knots(u_vals)
    vknots = [k / float(n_v) for k in range(n_v + 1)]
    vmults = [1] * (n_v + 1)

    surf = Part.BSplineSurface()
    surf.buildFromPolesMultsKnots(poles, umults, vmults, uknots, vknots, False, True, 3, 3)
    return surf


def build_shades(p):
    """
    Build both:
      1. SpiralShade_VaseMode: Watertight solid outer envelope for Spiral Vase Mode printing
      2. SpiralShade_Hollow:   Watertight hollow shell (WallThick) open at top and bottom
    """
    shade_h = p["ShadeHeight"]
    collar_z = p["CollarHeight"] + 1.0  # dense zone up to 16.0 mm for crisp 3-start threads

    # Dense Z rows (~0.35 mm) through threaded collar, smooth rows (~3.6 mm) through upper body
    z_collar = [collar_z * j / 46.0 for j in range(47)]
    z_body = [collar_z + (shade_h - collar_z) * j / 64.0 for j in range(1, 65)]
    u_vals = [z / shade_h for z in (z_collar + z_body)]
    print(f"Building NURBS threaded shade surfaces ({len(u_vals)} x 256 poles)...")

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
        unit = "deg" if "Deg" in key else ("count" if any(k in key for k in ("Count", "Ribs", "Starts")) else "mm")
        sheet.set(f"C{row}", unit)
        sheet.setAlias(f"B{row}", key)
        row += 1
    doc.recompute()
    return sheet


def export_stl(shape, path, linear_deflection=0.10, angular_deflection=0.22):
    mesh = MeshPart.meshFromShape(
        Shape=shape,
        LinearDeflection=linear_deflection,
        AngularDeflection=angular_deflection,
        Relative=False,
    )
    mesh.write(path)
    print(f"Exported STL: {path} (facets={mesh.CountFacets}, watertight={mesh.isSolid()})")


def main():
    # Output into project root (parent of cad/ when run from repo/cad/)
    repo_root = os.path.dirname(OUT_DIR) if os.path.basename(OUT_DIR) == "cad" else OUT_DIR
    stl_dir = os.path.join(repo_root, "stl") if os.path.basename(OUT_DIR) == "cad" else OUT_DIR
    step_dir = os.path.join(repo_root, "step") if os.path.basename(OUT_DIR) == "cad" else OUT_DIR
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(step_dir, exist_ok=True)

    doc = App.newDocument("MinimalistSpiralLamp")
    populate_spreadsheet(doc, PARAMS)

    print("Building LampBase_IKEA_STRALA_E14 (Lara Twist-Lock)...")
    strala_base = build_ikea_lockring_base(
        PARAMS,
        hole_dia=PARAMS["StralaHoleDia"],
        pedestal_od=PARAMS["StralaPedestalOD"],
        cavity_id=PARAMS["StralaCavityID"],
        deck_top_z=PARAMS["StralaDeckTopZ"],
    )
    print(f"LampBase_IKEA_STRALA_E14: valid={strala_base.isValid()}, check={strala_base.check(True)}, vol={strala_base.Volume:.1f} mm^3")

    print("Building LampBase_IKEA_E27_LockRing (Lara Twist-Lock)...")
    ikea_e27_base = build_ikea_lockring_base(
        PARAMS,
        hole_dia=PARAMS["IkeaE27HoleDia"],
        pedestal_od=PARAMS["IkeaE27PedestalOD"],
        cavity_id=PARAMS["IkeaE27CavityID"],
        deck_top_z=PARAMS["IkeaE27DeckTopZ"],
    )
    print(f"LampBase_IKEA_E27_LockRing: valid={ikea_e27_base.isValid()}, check={ikea_e27_base.check(True)}, vol={ikea_e27_base.Volume:.1f} mm^3")

    print("Building LampBase (Generic E27 Clamp + Lara Twist-Lock)...")
    clamp_base = build_base(PARAMS)
    print(f"LampBase: valid={clamp_base.isValid()}, check={clamp_base.check(True)}, vol={clamp_base.Volume:.1f} mm^3")

    print("Building SpiralShade (VaseMode + Hollow with 3-Start Twist-Lock Collar)...")
    vase_shape, hollow_shape = build_shades(PARAMS)
    print(f"SpiralShade_VaseMode: valid={vase_shape.isValid()}, vol={vase_shape.Volume:.1f} mm^3")
    print(f"SpiralShade_Hollow: valid={hollow_shape.isValid()}, vol={hollow_shape.Volume:.1f} mm^3")

    # Assemble at origin: IKEA STRALA base + threaded shade seated cleanly at Z = IkeaBaseFloor
    strala_obj = doc.addObject("Part::Feature", "LampBase_IKEA_STRALA_E14")
    strala_obj.Shape = strala_base

    seat_z = PARAMS["IkeaBaseFloor"]
    hollow_obj = doc.addObject("Part::Feature", "SpiralShade_Hollow")
    hollow_obj.Shape = hollow_shape
    hollow_obj.Placement.Base = App.Vector(0, 0, seat_z)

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
    export_stl(strala_base, os.path.join(stl_dir, "LampBase_IKEA_STRALA_E14.stl"), 0.08, 0.20)
    export_stl(ikea_e27_base, os.path.join(stl_dir, "LampBase_IKEA_E27_LockRing.stl"), 0.08, 0.20)
    export_stl(clamp_base, os.path.join(stl_dir, "LampBase.stl"), 0.08, 0.20)
    export_stl(vase_shape, os.path.join(stl_dir, "SpiralShade_VaseMode.stl"), 0.12, 0.22)
    export_stl(hollow_shape, os.path.join(stl_dir, "SpiralShade_Hollow.stl"), 0.12, 0.22)

    strala_base.exportStep(os.path.join(step_dir, "LampBase_IKEA_STRALA_E14.step"))
    ikea_e27_base.exportStep(os.path.join(step_dir, "LampBase_IKEA_E27_LockRing.step"))
    clamp_base.exportStep(os.path.join(step_dir, "LampBase.step"))
    vase_shape.exportStep(os.path.join(step_dir, "SpiralShade_VaseMode.step"))
    hollow_shape.exportStep(os.path.join(step_dir, "SpiralShade_Hollow.step"))
    print("Exported STEP files successfully.")


if __name__ == "__main__":
    main()
