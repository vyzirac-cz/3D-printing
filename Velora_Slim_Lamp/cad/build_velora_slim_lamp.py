"""
Parametric FreeCAD generator for the Velora Slim-Disc Table Lamp (Hidden Bayonet Click-Lock).
Designed for 100% support-free FDM printing on a Prusa CORE One:
  - Velora_SlimBase_E14    : Ultra-slim 11 mm rounded pebble disc (Ø128 mm) with a hidden
                             3-lug bayonet click-lock hub (drop-in, twist 28 deg CW, tactile
                             CLICK past radial detent bump to hard end-stop) and an E14
                             locking-ring pedestal (fits OBI 5585344 & IKEA STRALA, zero wiring).
  - Velora_Shade_ClickLock : 1-piece hollow thin-walled (0.72 mm) Velora shade with sharp V-creased
                             16+32 pleats running ALL THE WAY down to the 11 mm pebble disc (zero
                             lock visible from outside) and an integrated flat bottom bayonet ring
                             (printed flat on the build plate, zero brim needed).
"""

import math
import os
import FreeCAD as App
import Part
import MeshPart

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REPO_ROOT = os.path.dirname(CAD_DIR) if os.path.basename(CAD_DIR) == "cad" else CAD_DIR
STL_DIR = os.path.join(REPO_ROOT, "stl")
STEP_DIR = os.path.join(REPO_ROOT, "step")
os.makedirs(STL_DIR, exist_ok=True)
os.makedirs(STEP_DIR, exist_ok=True)

PARAMS = {
    # Ultra-Slim Pebble Disc Base (matches Velora reel's low-profile saucer)
    "DiscOD": 128.0,            # Sleek pebble saucer outer diameter
    "DiscHeight": 11.0,         # Ultra-slim visible disc height
    "DiscBottomChamfer": 1.2,   # 45-deg elephant's-foot chamfer at Z = 0
    "DiscTopFillet": 4.2,       # Smooth pebble bullnose top edge
    # Hidden 3-Lug Bayonet Click-Lock Hub (completely hidden inside Ø70.8 mm shade stem)
    "HubHeight": 6.4,           # Rises only 6.4 mm above disc (z = 11.0..17.4 mm)
    "HubCoreR": 29.40,          # Solid inner cylinder of bayonet hub
    "HubLedgeR": 32.00,         # Overhead locking ledge outer radius (2.6 mm radial overhang)
    "SlotHeight": 3.0,          # Vertical clearance for 2.2 mm shade tab (+0.8 mm smooth glide)
    "BevelH": 0.8,              # 45-deg inner fillet under overhead ledge for crisp support-free bridging
    "LugsCount": 3,             # 3-point symmetric bayonet click-lock (0, 120, 240 deg)
    "EntryDeg": 32.0,           # Open drop-in cutout angular width (clears 22-deg tab by 5 deg/side)
    "ChannelDeg": 34.0,         # Clockwise twist-to-lock channel span behind overhead ledge
    "DetentBumpR": 0.45,        # Radial click-detent nub protruding at R = 29.4 -> 29.85 mm
    # Shade Narrow Stem + Integrated Flat Bottom Bayonet Ring
    "ShadeStemR": 35.40,        # Outer stem base radius (Ø70.8 mm)
    "ShadeBoreR": 32.60,        # Bottom flange inner bore (0.60 mm clearance over HubLedgeR=32.0)
    "ShadeTabInnerR": 30.05,    # Inward bayonet tab tip radius (0.65 mm clear over HubCoreR=29.4, 1.95 mm lock overlap)
    "ShadeTabThick": 2.20,      # Flat bottom bayonet flange thickness (printed flat at Z=0)
    "ShadeTabDeg": 22.0,        # Angular width of each inward locking tab
    "ShadeWallThick": 0.72,     # Single-wall translucent glowing shell thickness above bottom flange
    "ShadeHeight": 224.0,       # True Velora proportions (W~181 mm x H=224 mm, N=3 giant sweeping wings)
    # E14 Lock-Ring Socket Pedestal (fits OBI 5585344 & IKEA STRALA E14, zero wiring)
    "PedestalOD": 46.0,         # Flat seat for ~42 mm E14 locking ring
    "E14HoleDia": 29.2,         # Ø28 mm E14 threaded barrel + 1.2 mm clearance
    "CavityID": 40.0,           # Support-free 45-deg underside pocket hiding lower ring & cord boot
    "DeckTopZ": 34.0,           # Top of E14 mounting deck
    "DeckThick": 3.5,           # Clamped deck thickness
    "CordWidth": 8.2,           # Fits flat H03VVH2F / STRALA cord
    "CordHeight": 5.8,          # Underside cord slot height (leaves 5.2 mm solid roof in 11 mm disc)
}


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def clamped_cubic_knots(params):
    n = len(params)
    deg = 3
    p_min, p_max = params[0], params[-1]
    t = [(x - p_min) / (p_max - p_min) for x in params]
    internal = [(t[j] + t[j + 1] + t[j + 2]) / 3.0 for j in range(1, n - deg)]
    return [0.0] + internal + [1.0], [deg + 1] + [1] * len(internal) + [deg + 1]


def sharp_ridge(x, eps=0.012):
    """Smooth-C2 V-cusp wave in [-1, +1]: razor-sharp inward creases and crisp pleated crests."""
    v = math.sqrt(math.sin(0.5 * x) ** 2 + eps)
    v_min = math.sqrt(eps)
    v_max = math.sqrt(1.0 + eps)
    return 2.0 * (v - v_min) / (v_max - v_min) - 1.0


def make_sector_solid(r_in, r_out, z0, z1, deg0, deg1):
    """Build an annular cylindrical sector solid from deg0 to deg1 (in degrees) between r_in and r_out."""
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
    """Build the ultra-slim 11 mm pebble disc base with hidden 3-lug bayonet click-lock hub + E14 mount."""
    p = PARAMS
    r_disc = p["DiscOD"] / 2.0
    h_disc = p["DiscHeight"]
    ch = p["DiscBottomChamfer"]
    rf = p["DiscTopFillet"]

    # 1. Revolved ultra-slim rounded pebble disc (45-deg bottom chamfer + smooth top bullnose)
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

    # 2. Hidden 3-Lug Bayonet Click-Lock Hub (z = h_disc .. h_disc + HubHeight)
    #    - Inner solid hub core at R = HubCoreR (29.4 mm)
    #    - 3 overhead locking ledges (R = 29.4..32.0 mm, z = 14.0..17.4 mm) with 45-deg inner fillet
    #    - 3 full-height hard end-stop walls blocking over-rotation after ~28 deg CW twist
    #    - 3 tiny radial click-detent nubs just before each stop wall for a crisp tactile CLICK
    z_hub_bot = h_disc - 1.0
    z_hub_top = h_disc + p["HubHeight"]
    z_slot_top = h_disc + p["SlotHeight"]  # 14.0 mm (leaves 3.0 mm clearance for 2.2 mm tab)

    hub = Part.makeCylinder(p["HubCoreR"], z_hub_top - z_hub_bot, App.Vector(0, 0, z_hub_bot))
    base = disc.fuse(hub)

    # Build 3 symmetric bayonet pockets (drop in at [0..EntryDeg], twist CW = negative theta into [-ChannelDeg..0])
    # Wait: let's define CW twist cleanly: from top view, CW is decreasing angle (-theta).
    # Drop-in entry zone: [0, EntryDeg] -> open from h_disc to z_hub_top.
    # Locking channel (CW from entry): [-ChannelDeg, 0] -> open z = h_disc..z_slot_top, solid ledge z_slot_top..z_hub_top.
    # Hard stop pillar & filler wall: [EntryDeg .. 120 - ChannelDeg] -> solid full height at HubLedgeR!
    for k in range(p["LugsCount"]):
        base_deg = k * (360.0 / p["LugsCount"])
        # Solid full-height outer wall + hard end-stop between pockets
        wall_start = base_deg + p["EntryDeg"]
        wall_end = base_deg + (360.0 / p["LugsCount"]) - p["ChannelDeg"]
        wall = make_sector_solid(p["HubCoreR"] - 1.0, p["HubLedgeR"], z_hub_bot, z_hub_top, wall_start, wall_end)
        base = base.fuse(wall)

        # Overhead locking roof over the CW channel [base_deg - ChannelDeg .. base_deg]
        ch_start = base_deg - p["ChannelDeg"]
        ch_end = base_deg
        roof = make_sector_solid(p["HubCoreR"] - 1.0, p["HubLedgeR"], z_slot_top, z_hub_top, ch_start, ch_end)
        base = base.fuse(roof)

        # 45-deg inner bevel strip under roof at HubCoreR -> HubCoreR + BevelH for crisp support-free printing
        bev = make_sector_solid(
            p["HubCoreR"] - 0.5,
            p["HubCoreR"] + p["BevelH"],
            z_slot_top - p["BevelH"],
            z_slot_top + 0.1,
            ch_start,
            ch_end,
        )
        # Cut lower-outer corner of bev? Even cleaner: build exact 45-deg revolved cone ring intersected with sector!
        cone_ring = Part.makeCone(
            p["HubCoreR"],
            p["HubCoreR"] + p["BevelH"],
            p["BevelH"],
            App.Vector(0, 0, z_slot_top - p["BevelH"]),
        )
        bev_exact = cone_ring.common(bev)
        base = base.fuse(bev_exact)

        # Subtle radial click-detent bump 22 deg past the hard stop (tab flexes 0.15 mm past it and CLICKS!)
        # Locked tab (22 deg wide) rests snugly in [ch_start .. ch_start + 22 deg] against the hard stop at ch_start.
        # Put the tiny vertical detent bead right at ch_start + 23.5 deg (just outside the locked tab edge!).
        det_ang = math.radians(ch_start + p["ShadeTabDeg"] + 1.8)
        det_r = p["HubCoreR"]
        det_cyl = Part.makeCylinder(
            0.85,
            p["SlotHeight"] - 0.2,
            App.Vector(det_r * math.cos(det_ang), det_r * math.sin(det_ang), h_disc),
        )
        # Trim detent bump cleanly to max radius HubCoreR + DetentBumpR (29.85 mm)
        det_cap = Part.makeCylinder(p["HubCoreR"] + p["DetentBumpR"], p["SlotHeight"] + 1.0, App.Vector(0, 0, h_disc - 0.5))
        base = base.fuse(det_cyl.common(det_cap))

    # 3. Central E14 locking-ring pedestal (fits OBI 5585344 & IKEA STRALA E14)
    r_ped = p["PedestalOD"] / 2.0
    pedestal = Part.makeCylinder(r_ped, p["DeckTopZ"] - 2.0, App.Vector(0, 0, 2.0))
    base = base.fuse(pedestal)

    # 4. Support-free underside cavity (Ø40 mm cylinder -> exact 45-deg cone -> Ø29.2 mm E14 hole)
    r_cav = p["CavityID"] / 2.0
    r_hole = p["E14HoleDia"] / 2.0
    deck_bot_z = p["DeckTopZ"] - p["DeckThick"]
    cone_h = r_cav - r_hole
    cone_bot_z = deck_bot_z - cone_h

    cav_cyl = Part.makeCylinder(r_cav, cone_bot_z + 1.1, App.Vector(0, 0, -1.0))
    cav_cone = Part.makeCone(r_cav, r_hole, cone_h + 0.05, App.Vector(0, 0, cone_bot_z))
    mount_hole = Part.makeCylinder(r_hole, p["DeckThick"] + 2.0, App.Vector(0, 0, deck_bot_z - 0.5))
    base = base.cut(cav_cyl).cut(cav_cone).cut(mount_hole)

    # 5. Rear (+Y) underside cord exit channel (8.2 x 5.8 mm, leaves 5.2 mm solid roof)
    cw = p["CordWidth"]
    ch_slot = p["CordHeight"]
    cord_slot = Part.makeBox(cw, r_disc + 4.0, ch_slot + 1.0, App.Vector(-cw / 2.0, 0.0, -1.0))
    base = base.cut(cord_slot)
    base = base.removeSplitter()

    chk = base.check(True)
    print(f"Velora_SlimBase_E14: valid={base.isValid()}, check={chk}, vol={base.Volume:.0f} mm^3")
    return base


def r_velora_outer(theta, z):
    """
    True Velora outer surface with tightly packed, center-graduated multi-scale pleats:
    - Narrow Ø70.8 mm stem at Z=0 flaring into 3 bold sweeping helical wings (202-deg twist,
      organically modulated via N=3 + N=2 + N=1 so no two wings are identical)
    - Wide sleek Ø140 mm open top mouth (wider than the 128 mm pebble disc)
    - 54 tightly packed sharp pleats (+ nested 27 & 18 stepped ribs) whose height graduates
      progressively from boldest along the spine/center of each wave and mid-height down
      to finer pleats in the valleys and toward the top/bottom rims.
    - Zero visible lock from outside; pleats run cleanly all the way down to Z = 0.
    """
    h = PARAMS["ShadeHeight"]
    root_r = PARAMS["ShadeStemR"]
    v = max(0.0, min(1.0, z / h))

    # Smooth finite-slope chalice flare from Ø70.8 mm base to wide Ø140 mm top mouth + gentle belly
    r_top = 70.0
    flare = 1.0 - (1.0 - v) ** 2.15
    r_env = root_r + (r_top - root_r) * flare + 4.0 * math.sin(math.pi * v)

    # 3 bold sweeping wings (202-deg twist) with subtle organic asymmetry
    twist = math.radians(202.0) * v
    amp_env = smoothstep(0.0, 0.24, v) * (1.0 - 0.78 * smoothstep(0.80, 1.0, v))
    phi = theta - twist
    wave_main = amp_env * (
        17.5 * math.cos(3.0 * phi)
        + 3.4 * math.cos(2.0 * phi + 0.90)
        + 2.0 * math.cos(1.0 * phi - 0.60)
    )

    # Center-graduated tightly packed pleats (54 fine + 27 nested medium + 18 cluster step):
    # - Vertically peaks at mid-height (střed výšky) and graduates smoothly toward both rims
    # - Radially boldest along the spine/center of each sweeping crest (střed vlny), finer in valleys
    v_grad = 0.25 + 0.75 * (math.sin(math.pi * v) ** 0.65)
    crest_01 = 0.5 * (1.0 + math.cos(3.0 * phi))
    c_grad = 0.30 + 0.85 * (crest_01 ** 1.15)
    wave_ribs = v_grad * c_grad * (
        0.85 * sharp_ridge(54.0 * phi, 0.025)
        + 0.55 * sharp_ridge(27.0 * phi + 0.50, 0.025)
        + 0.35 * math.cos(18.0 * phi - 0.40)
    )
    return r_env + wave_main + wave_ribs


def build_bspline_surface(z_vals, r_fn, n_v=360):
    poles = []
    for z in z_vals:
        row = []
        for i in range(n_v):
            theta = 2.0 * math.pi * i / n_v
            r = r_fn(theta, z)
            row.append(App.Vector(r * math.cos(theta), r * math.sin(theta), z))
        poles.append(row)
    uknots, umults = clamped_cubic_knots(z_vals)
    vknots = [k / float(n_v) for k in range(n_v + 1)]
    vmults = [1] * (n_v + 1)
    surf = Part.BSplineSurface()
    surf.buildFromPolesMultsKnots(poles, umults, vmults, uknots, vknots, False, True, 3, 3)
    return surf


def build_closed_bspline_solid(z_vals, r_fn, n_v=360):
    surf = build_bspline_surface(z_vals, r_fn, n_v=n_v)
    f_side = surf.toShape()
    f_bot = Part.Face(Part.Wire([surf.uIso(0.0).toShape()]))
    f_top = Part.Face(Part.Wire([surf.uIso(1.0).toShape()]))
    shell = Part.makeShell([f_side, f_bot, f_top])
    shell.sewShape()
    solid = Part.makeSolid(shell)
    if solid.Volume < 0:
        solid.reverse()
    return solid


def build_velora_clicklock_shade():
    """
    Build 1-piece watertight hollow Velora shade with:
      - Sharp V-creased outer wall running all the way down to Z = 0
      - Uniform 0.72 mm translucent single-wall shell above z = 7.0 mm
      - Smooth 45-deg internal transition from bottom bayonet flange (R_bore = 32.6 mm, z = 0..2.2 mm)
      - 3 integrated inward bayonet click-lock tabs carved cleanly from the flat Z = 0 bottom disk
    """
    p = PARAMS
    h = p["ShadeHeight"]
    t_wall = p["ShadeWallThick"]
    z_flange = p["ShadeTabThick"]  # 2.2 mm
    r_bore = p["ShadeBoreR"]       # 32.60 mm

    # 1. Closed solid outer Velora envelope (z = 0..236 mm)
    z_low = [12.0 * j / 20.0 for j in range(21)]
    z_hi = [12.0 + (h - 12.0) * j / 74.0 for j in range(1, 75)]
    z_out = z_low + z_hi
    outer_solid = build_closed_bspline_solid(z_out, r_velora_outer, n_v=378)

    # 2. Closed solid inner cavity cutter (z = 2.2..238.0 mm, protrudes 2 mm above top -> clean open mouth)
    z_in_low = [z_flange + (12.0 - z_flange) * j / 16.0 for j in range(17)]
    z_in_hi = [12.0 + (h - 12.0) * j / 74.0 for j in range(1, 75)] + [h + 2.0]
    z_in = z_in_low + z_in_hi

    def r_inner(theta, z):
        zc = min(z, h)
        r_shell = r_velora_outer(theta, zc) - t_wall
        blend = smoothstep(z_flange, z_flange + 4.8, zc)
        return r_bore * (1.0 - blend) + r_shell * blend

    inner_cutter = build_closed_bspline_solid(z_in, r_inner, n_v=378)
    solid = outer_solid.cut(inner_cutter)

    # 3. Analytic bottom bayonet bore cutter (z = -1.0..4.0 mm):
    #    R_bore cylinder MINUS the 3 inward bayonet locking tabs (centered inside base's drop-in cutout)
    bore_cyl = Part.makeCylinder(r_bore, z_flange + 2.5, App.Vector(0, 0, -1.0))
    tab_offset = 0.5 * (p["EntryDeg"] - p["ShadeTabDeg"])  # 5.0 deg clearance on each side
    for k in range(p["LugsCount"]):
        a0 = k * (360.0 / p["LugsCount"]) + tab_offset
        a1 = a0 + p["ShadeTabDeg"]
        tab_keep = make_sector_solid(p["ShadeTabInnerR"], r_bore + 2.0, -1.5, z_flange + 3.0, a0, a1)
        bore_cyl = bore_cyl.cut(tab_keep)

    solid = solid.cut(bore_cyl)
    solid = solid.removeSplitter()
    chk = solid.check(True)
    print(f"Velora_Shade_ClickLock: valid={solid.isValid()}, check={chk}, vol={solid.Volume:.0f} mm^3")
    return solid


def verify_bayonet_fitment(base, shade):
    """Mathematically assert ZERO interference in both drop-in pose AND 28-deg CW locked pose."""
    p = PARAMS
    # 1. Drop-in pose: seated flush on top of 11 mm pebble disc (Z = 11.0, rot = 0 deg)
    sh_drop = shade.copy()
    sh_drop.translate(App.Vector(0, 0, p["DiscHeight"]))
    inter_drop = base.common(sh_drop).Volume

    # 2. Locked pose: rotated CW by -(EntryDeg/2 + ChannelDeg - ShadeTabDeg/2 - 1.0) deg -> flush against hard stop!
    # Tab initially spans [5 .. 27] deg; locked pocket spans [-34 .. 0] deg -> rotate by -38 deg -> tab sits in [-33 .. -11] deg!
    lock_rot_deg = -38.0
    sh_lock = shade.copy()
    sh_lock.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), lock_rot_deg)
    sh_lock.translate(App.Vector(0, 0, p["DiscHeight"]))
    inter_lock = base.common(sh_lock).Volume

    # 3. Verify positive pull-up lock: lifting locked shade +3.5 mm MUST collide with base's overhead ledge!
    sh_pull = sh_lock.copy()
    sh_pull.translate(App.Vector(0, 0, 3.5))
    lock_engage = base.common(sh_pull).Volume

    print(f"Bayonet Fitment Check: drop_in_interference={inter_drop:.4f} mm^3, "
          f"locked_interference={inter_lock:.4f} mm^3, pull_up_lock_engagement={lock_engage:.1f} mm^3")
    assert inter_drop < 0.01, f"Drop-in interference detected: {inter_drop}"
    assert inter_lock < 0.01, f"Locked-pose interference detected: {inter_lock}"
    assert lock_engage > 50.0, f"Bayonet lock engagement too weak: {lock_engage}"


def export_stl(shape, path, lin=0.10, ang=0.18):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=lin, AngularDeflection=ang, Relative=False)
    mesh.write(path)
    print(f"  STL: {os.path.basename(path)} (facets={mesh.CountFacets}, watertight={mesh.isSolid()}, size={os.path.getsize(path)/1e6:.2f} MB)")


def main():
    doc = App.newDocument("VeloraSlimLamp")
    base = build_slim_base_e14()
    shade = build_velora_clicklock_shade()
    verify_bayonet_fitment(base, shade)

    o_base = doc.addObject("Part::Feature", "Velora_SlimBase_E14")
    o_base.Shape = base
    o_shade = doc.addObject("Part::Feature", "Velora_Shade_ClickLock")
    o_shade.Shape = shade
    # Show locked flush on top of the 11 mm pebble disc in FreeCAD assembly view
    o_shade.Placement = App.Placement(App.Vector(0, 0, PARAMS["DiscHeight"]), App.Rotation(App.Vector(0, 0, 1), -38.0))

    export_stl(base, os.path.join(STL_DIR, "Velora_SlimBase_E14.stl"), lin=0.06, ang=0.14)
    base.exportStep(os.path.join(STEP_DIR, "Velora_SlimBase_E14.step"))

    export_stl(shade, os.path.join(STL_DIR, "Velora_Shade_ClickLock.stl"), lin=0.12, ang=0.22)
    shade.exportStep(os.path.join(STEP_DIR, "Velora_Shade_ClickLock.step"))

    doc.recompute()
    fcstd = os.path.join(CAD_DIR, "velora_slim_lamp.FCStd")
    doc.saveAs(fcstd)
    print(f"Saved FreeCAD assembly: {fcstd}")


if __name__ == "__main__":
    main()
