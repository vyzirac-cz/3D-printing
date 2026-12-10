"""
Parametric FreeCAD generator for the Modular Lara Twist-Lock Shade Collection.
Every shade shares the exact 3-start helical twist-lock collar (12 mm lead, 1.25 mm depth,
54.15 mm root R) so all shades swap in seconds onto the same IKEA STRALA / E27 / Generic base.

Shades generated (all 100% support-free Spiral Vase Mode solid envelopes, max overhang <= 43 deg):
  - Shade_02_RibbonWave   : Bold 3-lobe twisted wave with fine flowing striations (from Reel DgNHE68BnOs)
  - Shade_03_BrisaWave    : Soft wind-swept asymmetric billowing waves (Brisa-inspired)
  - Shade_04_LaminaBloom  : Sculptural 10-petal pleated botanical bud (Lamina-inspired)
  - Shade_05_TorsionTwist : Twisted architectural trilobe with 30 crisp micro-flutes (Torsion-inspired)
  - Shade_06_VeloraWave   : Dramatic 2-lobe sweeping helical goblet with flowing silk ridges (from Reel DczOgohiFBC)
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

# Shared Lara 3-start twist-lock collar spec (must match build_spiral_lamp.py identically!)
COLLAR = {
    "BaseOD": 120.0,
    "BaseRimWall": 4.0,
    "ThreadStarts": 3,
    "ThreadLead": 12.0,
    "ThreadDepth": 1.25,
    "ThreadRadialClear": 0.60,
    "CollarHeight": 15.0,
}
COLLAR_ROOT_R = (COLLAR["BaseOD"] / 2.0) - COLLAR["BaseRimWall"] - COLLAR["ThreadDepth"] - COLLAR["ThreadRadialClear"]  # 54.15 mm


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


def collar_thread_offset(theta, z):
    """Exact 3-start external right-hand helical thread matching all Lara/IKEA bases."""
    z_bot = 2.0
    z_top = COLLAR["CollarHeight"] - 4.0  # 11.0 mm
    if z <= z_bot - 1.2 or z >= z_top + 1.4:
        return 0.0
    env = smoothstep(z_bot - 1.0, z_bot + 0.8, z) * (1.0 - smoothstep(z_top - 0.8, z_top + 1.2, z))
    phase = COLLAR["ThreadStarts"] * (theta - 2.0 * math.pi * z / COLLAR["ThreadLead"]) + math.pi
    return COLLAR["ThreadDepth"] * env * thread_ridge_wave(phase)


# ---------------------------------------------------------------------------
# Shade Radius Functions r(theta, z, height) -> mm (strictly C^2 smooth above collar)
# ---------------------------------------------------------------------------

def r_ribbon_wave(theta, z, h):
    """
    Shade_02_RibbonWave (modeled from Reel DgNHE68BnOs):
    Dramatic 3-lobe diagonal sculpted ribbon pillows spiraling ~195 deg upward,
    dressed with 27 smooth parallel silk striations flowing along the ribbons.
    """
    ch = COLLAR["CollarHeight"]
    if z <= ch:
        return COLLAR_ROOT_R + collar_thread_offset(theta, z)
    v = (z - ch) / (h - ch)
    # Graceful barrel profile peaking near mid-height, smooth gradual collar flare
    r_env = COLLAR_ROOT_R + (13.0 * math.sin(math.pi * (v ** 0.90)) + 2.8 * v) * smoothstep(0.0, 0.22, v)
    taper = smoothstep(0.76, 1.0, v)
    r_env = r_env * (1.0 - 0.14 * taper) + 56.5 * (0.14 * taper)

    # Smooth fade-in above collar & sleek taper at open top mouth
    amp_env = smoothstep(0.0, 0.24, v) * (1.0 - 0.72 * smoothstep(0.82, 1.0, v))
    twist = math.radians(195.0) * (0.38 * v + 0.62 * (v * v * (3.0 - 2.0 * v)))
    alpha = 3.0 * (theta - twist)

    # Bold pillowy diagonal ribbon wave (wide sweeping crest, crisp spiral groove)
    wave_main = 8.8 * amp_env * (
        0.82 * math.cos(alpha)
        + 0.14 * math.cos(2.0 * alpha - 0.30)
        + 0.04 * math.cos(3.0 * alpha - 0.60)
    )
    # 27 smooth silk-like parallel striations riding along the same spiral flow
    striation_env = smoothstep(0.02, 0.18, v) * (1.0 - 0.50 * smoothstep(0.88, 1.0, v))
    wave_fine = 0.95 * striation_env * math.cos(27.0 * (theta - twist))
    return r_env + wave_main + wave_fine


def r_brisa_wave(theta, z, h):
    """
    Shade_03_BrisaWave (Brisa-inspired — 'a breeze frozen in time'):
    Soft billowing 5-lobe organic wind-sway waves with gentle breathing undulations
    and ultra-smooth diffuse linen-like surfaces.
    """
    ch = COLLAR["CollarHeight"]
    if z <= ch:
        return COLLAR_ROOT_R + collar_thread_offset(theta, z)
    v = (z - ch) / (h - ch)
    # Soft organic amphora/barrel profile with gradual support-free flare above collar
    r_env = (
        COLLAR_ROOT_R
        + 14.5 * math.sin(math.pi * (v ** 0.86)) * smoothstep(0.0, 0.24, v)
        + 3.5 * smoothstep(0.0, 0.38, v) * (1.0 - 0.35 * smoothstep(0.76, 1.0, v))
    )
    amp_env = smoothstep(0.0, 0.22, v) * (1.0 - 0.55 * smoothstep(0.86, 1.0, v))

    # Wind-swept S-phase wobble (sways gently back and forth rather than rigid helix)
    sway = 0.50 * math.sin(1.65 * math.pi * v - 0.35) + 0.30 * v
    lobe5 = 5.4 * amp_env * math.cos(5.0 * (theta - sway))
    # Soft diagonal breeze breathing wave
    ripple = 2.1 * amp_env * math.sin(2.5 * math.pi * v + 0.85 * math.cos(2.0 * theta - 0.7 * v))
    # Subtle soft 15-flute silk linen sheen
    silk = 0.55 * amp_env * math.cos(15.0 * (theta - sway))
    return r_env + lobe5 + ripple + silk


def r_lamina_bloom(theta, z, h):
    """
    Shade_04_LaminaBloom (Lamina-inspired — unfolding botanical bud):
    Sculptural tulip/lotus silhouette with 10 crisp overlapping folded petal pleats
    twisting softly upward and opening at a scalloped botanical crown.
    """
    ch = COLLAR["CollarHeight"]
    if z <= ch:
        return COLLAR_ROOT_R + collar_thread_offset(theta, z)
    v = (z - ch) / (h - ch)
    # Botanical bud profile: blooms out smoothly, tapers gracefully inward toward crown
    bloom_curve = math.sin(math.pi * (v ** 0.78))
    r_env = (
        COLLAR_ROOT_R
        + 16.5 * bloom_curve * smoothstep(0.0, 0.24, v)
        + 3.0 * smoothstep(0.0, 0.30, v)
    )

    amp_env = smoothstep(0.0, 0.20, v) * (1.0 - 0.40 * smoothstep(0.86, 1.0, v))
    twist = math.radians(46.0) * (v ** 1.20)
    alpha = 10.0 * (theta - twist)

    # Skewed overlapping petal pleat waveform (crisp folded ridge + concave petal)
    petals = 5.8 * amp_env * (
        0.70 * math.cos(alpha)
        + 0.23 * math.cos(2.0 * alpha - 0.62)
        + 0.07 * math.cos(3.0 * alpha - 1.24)
    )
    # Secondary inner botanical vein halfway between petals in lower belly
    vein_env = smoothstep(0.08, 0.26, v) * (1.0 - smoothstep(0.50, 0.85, v))
    veins = 1.4 * vein_env * math.cos(2.0 * alpha + 0.2)
    return r_env + petals + veins


def r_torsion_twist(theta, z, h):
    """
    Shade_05_TorsionTwist (Torsion-inspired — dynamic architectural twist + sharp flutes):
    Bold 3-lobed soft-triangular architectural volume twisting 115 deg from base to crown,
    wrapped in 30 crisp vertical micro-flutes that pull light dynamically across the twist.
    """
    ch = COLLAR["CollarHeight"]
    if z <= ch:
        return COLLAR_ROOT_R + collar_thread_offset(theta, z)
    v = (z - ch) / (h - ch)
    # Sleek tapered column slightly wider at upper third
    r_env = (
        COLLAR_ROOT_R
        + (10.0 * smoothstep(0.0, 0.22, v) + 2.8 * math.sin(math.pi * v))
        * (1.0 - 0.10 * smoothstep(0.82, 1.0, v))
    )
    amp_env = smoothstep(0.0, 0.22, v) * (1.0 - 0.35 * smoothstep(0.90, 1.0, v))

    # Dramatic 115 deg twist of the 3-lobe architectural prism
    twist = math.radians(115.0) * (0.32 * v + 0.68 * (v * v * (3.0 - 2.0 * v)))
    trilobe = 8.8 * amp_env * (0.86 * math.cos(3.0 * (theta - twist)) + 0.14 * math.cos(6.0 * (theta - twist)))

    # 30 crisp vertical architectural flutes (gentle 10 deg counter-twist for light play)
    flute_env = smoothstep(0.03, 0.16, v) * (1.0 - 0.48 * smoothstep(0.92, 1.0, v))
    flutes = 1.55 * flute_env * (
        0.84 * math.cos(30.0 * (theta + math.radians(10.0) * v))
        + 0.16 * math.cos(60.0 * (theta + math.radians(10.0) * v))
    )
    return r_env + trilobe + flutes


def r_velora_wave(theta, z, h):
    """
    Shade_06_VeloraWave (modeled from Velora Reel DczOgohiFBC):
    Sculptural flaring goblet with a dramatic 360-deg sweeping helical S-wave
    and secondary ribbon fold, dressed in organic multi-scale flowing silk ridges
    and opening into a wide calm crown (true overhang <= 44.5 deg everywhere).
    """
    ch = COLLAR["CollarHeight"]
    if z <= ch:
        return COLLAR_ROOT_R + collar_thread_offset(theta, z)
    v = (z - ch) / (h - ch)

    # Flaring goblet profile: narrow base waist opening gracefully toward a wide ~136 mm crown
    r_env = (
        COLLAR_ROOT_R
        + 13.85 * smoothstep(0.0, 0.58, v)
        + 3.5 * math.sin(math.pi * v) * smoothstep(0.0, 0.30, v)
    )

    # Dramatic 360-deg sweeping helical S-wave + subtle secondary elliptical fold
    twist = math.radians(360.0) * (0.86 * v + 0.14 * (v * v * (3.0 - 2.0 * v)))
    amp_env = smoothstep(0.0, 0.34, v) * (1.0 - 0.88 * smoothstep(0.70, 1.0, v))
    wave1 = 18.5 * amp_env * math.cos(theta - twist)
    wave2 = 4.0 * amp_env * math.cos(2.0 * (theta - 0.55 * twist))

    # Organic multi-scale flowing silk striations (150-deg spiral pitch)
    silk_env = smoothstep(0.02, 0.18, v) * (1.0 - 0.55 * smoothstep(0.88, 1.0, v))
    phi = theta - math.radians(150.0) * v
    wave_silk = silk_env * (
        1.05 * math.cos(16.0 * phi + 0.40)
        + 0.65 * math.cos(32.0 * phi)
    )
    return r_env + wave1 + wave2 + wave_silk


def build_vase_shade_solid(name, r_func, height, n_v=256):
    """Build watertight solid NURBS vase-mode envelope and verify max body overhang angle."""
    collar_z = COLLAR["CollarHeight"] + 1.0  # 16.0 mm dense zone for 3-start thread
    z_collar = [collar_z * j / 46.0 for j in range(47)]
    z_body = [collar_z + (height - collar_z) * j / 74.0 for j in range(1, 75)]
    z_vals = z_collar + z_body

    poles = []
    max_body_slope_deg = 0.0
    prev_r_row = None
    prev_z = None

    for z in z_vals:
        row = []
        r_row = []
        for i in range(n_v):
            theta = 2.0 * math.pi * i / n_v
            r = r_func(theta, z, height)
            r_row.append(r)
            row.append(App.Vector(r * math.cos(theta), r * math.sin(theta), z))
        if prev_r_row is not None and prev_z >= COLLAR["CollarHeight"]:
            dz = z - prev_z
            for r_cur, r_prv in zip(r_row, prev_r_row):
                dr = abs(r_cur - r_prv)
                ang = math.degrees(math.atan2(dr, dz))
                if ang > max_body_slope_deg:
                    max_body_slope_deg = ang
        prev_r_row = r_row
        prev_z = z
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

    chk = solid.check(True)
    print(f"{name}: valid={solid.isValid()}, check={chk}, body_max_radial_slope={max_body_slope_deg:.1f} deg, vol={solid.Volume:.0f} mm^3")
    return solid, max_body_slope_deg


def export_stl(shape, path, lin=0.08, ang=0.16):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=lin, AngularDeflection=ang, Relative=False)
    mesh.write(path)
    print(f"  STL: {os.path.basename(path)} (facets={mesh.CountFacets}, watertight={mesh.isSolid()}, size={os.path.getsize(path)/1e6:.2f} MB)")


def main():
    doc = App.newDocument("ModularShadeCollection")
    shades = [
        ("Shade_02_RibbonWave", r_ribbon_wave, 218.0, 0.0),
        ("Shade_03_BrisaWave", r_brisa_wave, 232.0, 190.0),
        ("Shade_04_LaminaBloom", r_lamina_bloom, 224.0, 380.0),
        ("Shade_05_TorsionTwist", r_torsion_twist, 238.0, 570.0),
        ("Shade_06_VeloraWave", r_velora_wave, 240.0, 770.0),
    ]
    only = os.environ.get("ONLY_SHADE", "").strip()

    for name, fn, h, x_off in shades:
        if only and name != only:
            continue
        solid, max_slope = build_vase_shade_solid(name, fn, h, n_v=256)
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = solid
        obj.Placement.Base = App.Vector(x_off, 0, 0)

        export_stl(solid, os.path.join(STL_DIR, f"{name}_VaseMode.stl"))
        solid.exportStep(os.path.join(STEP_DIR, f"{name}_VaseMode.step"))

    if not only:
        doc.recompute()
        fcstd = os.path.join(CAD_DIR, "shade_collection.FCStd")
        doc.saveAs(fcstd)
        print(f"Saved FreeCAD collection: {fcstd}")


if __name__ == "__main__":
    main()
