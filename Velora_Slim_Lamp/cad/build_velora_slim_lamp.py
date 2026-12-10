"""
Parametric FreeCAD generator for the Velora Slim-Disc Table Lamp.
Designed for 100% support-free FDM printing on a Prusa CORE One:
  - Velora_SlimBase_E14   : Ultra-slim 11 mm rounded pebble disc (Ø128 mm) with a completely
                            hidden internal 3-start twist-lock hub (Ø68.3 mm crests) and a
                            support-free E14 locking-ring pedestal (fits OBI 5585344 & IKEA STRALA).
  - Velora_Shade_SlimLock : Narrow-stem (Ø70.8 mm) Spiral Vase Mode goblet flaring into a
                            dramatic 350-deg sweeping helical S-wave (Ø173 mm) with multi-scale
                            flowing silk striations. Twists 1/3-turn onto the hidden hub and sits
                            flush on the slim pebble disc with zero visible outer rim.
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
    # Slim Pebble Disc Base (matches Velora reel's low-profile saucer)
    "DiscOD": 128.0,            # Sleek pebble saucer outer diameter
    "DiscHeight": 11.0,         # Ultra-slim visible disc height
    "DiscBottomChamfer": 1.2,   # 45-deg elephant's-foot chamfer at Z = 0
    "DiscTopFillet": 4.2,       # Smooth pebble bullnose top edge
    # Hidden Internal 3-Start Helical Twist-Lock Hub (sits completely inside shade stem)
    "HubHeight": 10.0,          # Rises z = 11..21 mm above disc top
    "HubRootR": 32.80,          # External hub root radius (Ø65.6 mm)
    "ThreadDepth": 1.35,        # Thread crest protrudes to R = 34.15 mm (Ø68.3 mm)
    "ThreadStarts": 3,          # 3-start coarse twist-lock (~1/3 turn lock)
    "ThreadLead": 12.0,         # 12 mm helical pitch
    # Shade Narrow Stem Collar (Spiral Vase Mode: wall ~0.46-0.66 mm inside outer surface)
    "ShadeCollarOuterR": 35.40, # Outer root R = 35.40 mm -> inner root ~34.74 mm (0.59 mm clear over hub crest)
    "ShadeCollarHeight": 11.0,  # Matches HubHeight + 1 mm lead-out
    "ShadeHeight": 236.0,       # Punchy lantern-proportioned height (low bottom -> HUGE middle -> low top)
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


def thread_ridge_wave(phase):
    c = 0.5 * (1.0 + math.cos(phase))
    return c ** 2.4


def hub_thread_offset(theta, z_local):
    """External 3-start right-hand helical ridge on the base's hidden hub (z_local in 0..10 mm)."""
    z_bot = 1.6
    z_top = PARAMS["HubHeight"] - 1.6  # 8.4 mm
    if z_local <= z_bot - 1.0 or z_local >= z_top + 1.0:
        return 0.0
    env = smoothstep(z_bot - 0.9, z_bot + 0.7, z_local) * (1.0 - smoothstep(z_top - 0.7, z_top + 0.9, z_local))
    phase = PARAMS["ThreadStarts"] * (theta - 2.0 * math.pi * z_local / PARAMS["ThreadLead"])
    return PARAMS["ThreadDepth"] * env * thread_ridge_wave(phase)


def shade_thread_dip(theta, z):
    """Inward-dipping 3-start helical groove on the shade's narrow stem (engages hub thread 180 deg out of phase)."""
    z_bot = 1.6
    z_top = PARAMS["HubHeight"] - 1.6  # 8.4 mm
    if z <= z_bot - 1.0 or z >= z_top + 1.0:
        return 0.0
    env = smoothstep(z_bot - 0.9, z_bot + 0.7, z) * (1.0 - smoothstep(z_top - 0.7, z_top + 0.9, z))
    # +pi phase shift so shade inward ridges lock cleanly into base thread valleys
    phase = PARAMS["ThreadStarts"] * (theta - 2.0 * math.pi * z / PARAMS["ThreadLead"]) + math.pi
    return -PARAMS["ThreadDepth"] * env * thread_ridge_wave(phase)


def build_periodic_solid(z_vals, r_fn, n_v=256):
    """Build a watertight degree-3 periodic-in-V clamped-in-U NURBS solid from z_vals and r_fn(theta, z)."""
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
    face = surf.toShape()
    f_bot = Part.Face(Part.Wire([surf.uIso(0.0).toShape()]))
    f_top = Part.Face(Part.Wire([surf.uIso(1.0).toShape()]))
    shell = Part.makeShell([face, f_bot, f_top])
    shell.sewShape()
    solid = Part.makeSolid(shell)
    if solid.Volume < 0:
        solid.reverse()
    return solid


def build_slim_base_e14():
    """Build the ultra-slim 11 mm pebble disc base with hidden internal 3-start twist-lock hub + E14 mount."""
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
    edges = [
        Part.makeLine(pts[0], pts[1]),
        Part.makeLine(pts[1], pts[2]),
        Part.makeLine(pts[2], pts[3]),
    ]
    # Quarter-circle bullnose arc from (r_disc, h_disc - rf) to (r_disc - rf, h_disc)
    p_arc_mid = App.Vector(
        r_disc - rf + rf * math.cos(math.radians(45.0)),
        0.0,
        h_disc - rf + rf * math.sin(math.radians(45.0)),
    )
    p_arc_end = App.Vector(r_disc - rf, 0.0, h_disc)
    edges.append(Part.Arc(pts[3], p_arc_mid, p_arc_end).toShape())
    edges.append(Part.makeLine(p_arc_end, App.Vector(0.0, 0.0, h_disc)))
    edges.append(Part.makeLine(App.Vector(0.0, 0.0, h_disc), pts[0]))

    wire = Part.Wire(edges)
    disc = Part.Face(wire).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    # 2. Hidden internal 3-start helical twist-lock hub (z = h_disc - 1.0 .. h_disc + HubHeight)
    z0_hub = h_disc - 1.0
    z1_hub = h_disc + p["HubHeight"]
    z_hub = [z0_hub + (z1_hub - z0_hub) * j / 42.0 for j in range(43)]

    def r_hub(theta, z):
        zl = z - h_disc
        # Subtle 0.8 mm top chamfer for effortless shade entry
        lead_in = 0.8 * smoothstep(p["HubHeight"] - 1.2, p["HubHeight"], zl)
        return p["HubRootR"] + hub_thread_offset(theta, zl) - lead_in

    hub = build_periodic_solid(z_hub, r_hub, n_v=192)
    base = disc.fuse(hub)

    # 3. Central E14 locking-ring pedestal (fits OBI 5585344 & IKEA STRALA E14)
    r_ped = p["PedestalOD"] / 2.0
    pedestal = Part.makeCylinder(r_ped, p["DeckTopZ"] - 2.0, App.Vector(0, 0, 2.0))
    base = base.fuse(pedestal)

    # 4. Support-free underside cavity (Ø40 mm cylinder -> exact 45-deg cone -> Ø29.2 mm E14 hole)
    r_cav = p["CavityID"] / 2.0
    r_hole = p["E14HoleDia"] / 2.0
    deck_bot_z = p["DeckTopZ"] - p["DeckThick"]  # 30.5 mm
    cone_h = r_cav - r_hole  # 5.4 mm
    cone_bot_z = deck_bot_z - cone_h  # 25.1 mm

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


def sharp_ridge(x, eps=0.012):
    """Smooth-C2 V-cusp wave in [-1, +1]: razor-sharp inward creases and crisp pleated crests."""
    v = math.sqrt(math.sin(0.5 * x) ** 2 + eps)
    v_min = math.sqrt(eps)
    v_max = math.sqrt(1.0 + eps)
    return 2.0 * (v - v_min) / (v_max - v_min) - 1.0


def r_velora_slim_shade(theta, z):
    """
    Narrow-stem (R = 35.40 mm) Velora Spiral Vase Mode shade (sharp pleated silk creases):
    - z in 0..11 mm: hidden 3-start inward-dipping twist-lock collar (Ø70.8 mm stem)
    - z in 11..236 mm: low-volume bottom -> HIGH-volume middle (Ø176 mm) -> low-volume crown (Ø108 mm),
      driven by two aggressive 215-deg helical ribbon wings and razor-sharp 16+32 V-creased pleats.
    """
    ch = PARAMS["ShadeCollarHeight"]
    root_r = PARAMS["ShadeCollarOuterR"]
    if z <= ch:
        return root_r + shade_thread_dip(theta, z)

    h = PARAMS["ShadeHeight"]
    v = (z - ch) / (h - ch)

    # Low volume bottom (R=35.4) -> HIGH volume middle belly -> low volume top crown (R=54.0, Ø108 mm)
    r_top = 54.0
    base_to_top = root_r + (r_top - root_r) * smoothstep(0.0, 0.72, v)
    belly = 21.5 * (math.sin(math.pi * (v ** 0.88)) ** 1.15)
    r_env = base_to_top + belly

    # Aggressive linear 215-deg 2-lobe helical ribbon wings concentrated through the big middle belly
    twist = math.radians(215.0) * v
    amp_env = (
        (math.sin(math.pi * (v ** 0.90)) ** 1.05)
        * smoothstep(0.0, 0.14, v)
        * (1.0 - 0.76 * smoothstep(0.76, 1.0, v))
    )
    alpha = 2.0 * (theta - twist)
    wave_main = 16.0 * amp_env * (0.94 * math.cos(alpha) + 0.06 * math.cos(2.0 * alpha))

    # Razor-sharp multi-scale V-creased silk pleats (~4.8 mm peak-to-valley):
    # +16 sharp inward V-grooves combined with -32 knife-crisp outward pleated fins
    silk_env = smoothstep(0.02, 0.14, v) * (1.0 - 0.55 * smoothstep(0.86, 1.0, v))
    phi = theta - twist
    wave_silk = silk_env * (
        1.55 * sharp_ridge(16.0 * phi + 0.40, 0.012)
        - 0.85 * sharp_ridge(32.0 * phi, 0.012)
    )
    return r_env + wave_main + wave_silk


def build_velora_slim_shade():
    ch = PARAMS["ShadeCollarHeight"]
    h = PARAMS["ShadeHeight"]
    # Dense collar rows for crisp hidden 3-start groove + smooth body rows; n_v=360 for crisp V-creases
    z_collar = [(ch + 1.0) * j / 44.0 for j in range(45)]
    z_body = [(ch + 1.0) + (h - (ch + 1.0)) * j / 78.0 for j in range(1, 79)]
    solid = build_periodic_solid(z_collar + z_body, r_velora_slim_shade, n_v=360)
    chk = solid.check(True)
    print(f"Velora_Shade_SlimLock: valid={solid.isValid()}, check={chk}, vol={solid.Volume:.0f} mm^3")
    return solid


def export_stl(shape, path, lin=0.08, ang=0.16):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=lin, AngularDeflection=ang, Relative=False)
    mesh.write(path)
    print(f"  STL: {os.path.basename(path)} (facets={mesh.CountFacets}, watertight={mesh.isSolid()}, size={os.path.getsize(path)/1e6:.2f} MB)")


def main():
    doc = App.newDocument("VeloraSlimLamp")
    base = build_slim_base_e14()
    shade = build_velora_slim_shade()

    o_base = doc.addObject("Part::Feature", "Velora_SlimBase_E14")
    o_base.Shape = base
    o_shade = doc.addObject("Part::Feature", "Velora_Shade_SlimLock")
    o_shade.Shape = shade
    # Show shade seated flush on top of the 11 mm pebble disc in FreeCAD assembly view
    o_shade.Placement.Base = App.Vector(0, 0, PARAMS["DiscHeight"])

    export_stl(base, os.path.join(STL_DIR, "Velora_SlimBase_E14.stl"), lin=0.06, ang=0.14)
    base.exportStep(os.path.join(STEP_DIR, "Velora_SlimBase_E14.step"))

    export_stl(shade, os.path.join(STL_DIR, "Velora_Shade_SlimLock_VaseMode.stl"), lin=0.08, ang=0.16)
    shade.exportStep(os.path.join(STEP_DIR, "Velora_Shade_SlimLock_VaseMode.step"))

    doc.recompute()
    fcstd = os.path.join(CAD_DIR, "velora_slim_lamp.FCStd")
    doc.saveAs(fcstd)
    print(f"Saved FreeCAD assembly: {fcstd}")


if __name__ == "__main__":
    main()
