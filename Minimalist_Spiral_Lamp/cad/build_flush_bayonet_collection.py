"""
Parametric FreeCAD procedural Mesh.Mesh generator for the Minimalist Spiral Lamp
6-Shade Collection — unified to sit 100% FLUSH (Ø 98 mm collar, ZERO visible lock)
on the universal `Solis_FlushBase_E14` (45-deg self-supporting helical ramp bayonet +
hidden recessed M3 child-proof bottom cover + S-labyrinth cord clamp).

Shades generated (each exported as watertight `*_ClickLock.stl` + `*_SpiralVase.stl`):
  1. Shade_01_SpiralShade  : 16 primary + 16 fading secondary sculpted spiral flutes (106 deg twist)
  2. Shade_02_RibbonWave   : Bold 3-lobe diagonal pillow ribbons + 27 parallel silk striations (195 deg twist)
  3. Shade_03_BrisaWave    : Soft 5-lobe wind-swept organic waves + 15 linen sheen flutes
  4. Shade_04_LaminaBloom  : Sculptural 10-petal pleated botanical lotus bud + lower veins (46 deg twist)
  5. Shade_05_TorsionTwist : Twisted architectural 3-lobe column + 30 vertical micro-flutes (115 deg twist)
  6. Shade_06_VeloraWave   : Sweeping 360-deg helical goblet S-wave + 16/32 flowing silk ridges
"""

import math
import os
import FreeCAD as App
import Mesh

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REPO_ROOT = os.path.dirname(CAD_DIR) if os.path.basename(CAD_DIR) == "cad" else CAD_DIR
STL_DIR = os.path.join(REPO_ROOT, "stl")
os.makedirs(STL_DIR, exist_ok=True)

# Universal Flush Base Bayonet Interface (100% identical to Solis_FlushBase_E14!)
R_BOT = 49.0            # Exact Ø 98.0 mm flush edge-to-edge match with Solis_FlushBase_E14!
SHADE_BORE_R = 32.60    # Clears 32.00 mm hub ledge (+0.60 mm/side)
SHADE_TAB_INNER_R = 30.05  # Clears 29.40 mm hub core (+0.65 mm/side), wedges onto 45-deg helical ramp
SHADE_TAB_THICK = 2.20  # 11 layers at 0.20 mm
LUGS_COUNT = 3
TAB_START_DEG = 5.40    # Centered inside 0..32 deg drop-in cutout
TAB_WIDTH_DEG = 21.60   # 5.40..27.00 deg exact match with Solis & Velora!


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def catmull_rom_eval(pts, u):
    if u <= pts[0][0]:
        return pts[0][1]
    if u >= pts[-1][0]:
        return pts[-1][1]
    i = 0
    while i < len(pts) - 2 and u > pts[i + 1][0]:
        i += 1
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[i + 1]
    p3 = pts[min(len(pts) - 1, i + 2)]
    t = (u - p1[0]) / max(1e-9, p2[0] - p1[0])
    t2, t3 = t * t, t * t * t
    return 0.5 * (
        (2.0 * p1[1])
        + (-p0[1] + p2[1]) * t
        + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
        + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
    )


# =============================================================================
# 6 Flush Ø 98 mm Sculptural Shade Radius Equations r(theta, t) for t in [0, 1]
# All guarantee exact circular r(theta, 0) == 49.0 mm and max radial overhang <= 40 deg!
# =============================================================================

def r_spiral_shade(theta, t):
    """Shade_01_SpiralShade: 16 primary + 16 fading secondary spiral flutes (106 deg twist)."""
    ctrl = [
        (0.00, R_BOT),
        (0.05, R_BOT + 3.2),
        (0.16, 61.5),
        (0.32, 60.5),
        (0.55, 58.2),
        (0.75, 62.5),
        (0.86, 64.5),
        (0.94, 61.0),
        (1.00, 56.5),
    ]
    r_env = catmull_rom_eval(ctrl, t)
    s = t * t * (3.0 - 2.0 * t)
    phi = math.radians(106.0) * (0.42 * t + 0.58 * s)
    alpha = 16.0 * (theta - phi)

    fade_in = smoothstep(0.0, 0.10, t)
    top_fade = 1.0 - 0.88 * smoothstep(0.86, 1.00, t)
    a1 = 3.8 * (0.34 + 0.66 * smoothstep(0.26, 0.70, t)) * fade_in * top_fade
    a2 = 2.0 * fade_in * (1.0 - smoothstep(0.30, 0.68, t))

    primary = 0.74 * math.cos(alpha) + 0.20 * math.cos(2.0 * alpha - 0.28) + 0.06 * math.cos(3.0 * alpha - 0.56)
    secondary = 0.85 * math.cos(2.0 * alpha) + 0.15 * math.cos(4.0 * alpha)
    return r_env + a1 * primary + a2 * secondary


def r_ribbon_wave(theta, t):
    """Shade_02_RibbonWave: 3-lobe diagonal ribbon pillows + 27 parallel silk striations (195 deg twist)."""
    r_env = R_BOT + (15.0 * math.sin(math.pi * (t ** 0.90)) + 4.5 * t) * smoothstep(0.0, 0.24, t)
    taper = smoothstep(0.76, 1.0, t)
    r_env = r_env * (1.0 - 0.12 * taper) + 54.0 * (0.12 * taper)

    amp_env = smoothstep(0.0, 0.24, t) * (1.0 - 0.72 * smoothstep(0.82, 1.0, t))
    twist = math.radians(195.0) * (0.38 * t + 0.62 * (t * t * (3.0 - 2.0 * t)))
    alpha = 3.0 * (theta - twist)

    wave_main = 8.6 * amp_env * (
        0.82 * math.cos(alpha) + 0.14 * math.cos(2.0 * alpha - 0.30) + 0.04 * math.cos(3.0 * alpha - 0.60)
    )
    striation_env = smoothstep(0.02, 0.18, t) * (1.0 - 0.50 * smoothstep(0.88, 1.0, t))
    wave_fine = 0.95 * striation_env * math.cos(27.0 * (theta - twist))
    return r_env + wave_main + wave_fine


def r_brisa_wave(theta, t):
    """Shade_03_BrisaWave: Soft billowing 5-lobe wind-sway organic waves + 15 linen flutes."""
    r_env = (
        R_BOT
        + 16.5 * math.sin(math.pi * (t ** 0.86)) * smoothstep(0.0, 0.26, t)
        + 4.5 * smoothstep(0.0, 0.38, t) * (1.0 - 0.35 * smoothstep(0.76, 1.0, t))
    )
    amp_env = smoothstep(0.0, 0.22, t) * (1.0 - 0.55 * smoothstep(0.86, 1.0, t))
    sway = 0.50 * math.sin(1.65 * math.pi * t - 0.35) + 0.30 * t
    lobe5 = 5.4 * amp_env * math.cos(5.0 * (theta - sway))
    ripple = 2.0 * amp_env * math.sin(2.5 * math.pi * t + 0.85 * math.cos(2.0 * theta - 0.7 * t))
    silk = 0.55 * amp_env * math.cos(15.0 * (theta - sway))
    return r_env + lobe5 + ripple + silk


def r_lamina_bloom(theta, t):
    """Shade_04_LaminaBloom: 10 overlapping folded lotus petal pleats + lower veins (46 deg twist)."""
    bloom_curve = math.sin(math.pi * (t ** 0.78))
    r_env = R_BOT + 18.0 * bloom_curve * smoothstep(0.0, 0.26, t) + 4.0 * smoothstep(0.0, 0.32, t)
    amp_env = smoothstep(0.0, 0.22, t) * (1.0 - 0.40 * smoothstep(0.86, 1.0, t))
    twist = math.radians(46.0) * (t ** 1.20)
    alpha = 10.0 * (theta - twist)

    petals = 5.6 * amp_env * (
        0.70 * math.cos(alpha) + 0.23 * math.cos(2.0 * alpha - 0.62) + 0.07 * math.cos(3.0 * alpha - 1.24)
    )
    vein_env = smoothstep(0.08, 0.26, t) * (1.0 - smoothstep(0.50, 0.85, t))
    veins = 1.4 * vein_env * math.cos(2.0 * alpha + 0.2)
    return r_env + petals + veins


def r_torsion_twist(theta, t):
    """Shade_05_TorsionTwist: Twisted architectural 3-lobe column + 30 vertical micro-flutes (115 deg twist)."""
    r_env = (
        R_BOT
        + (12.5 * smoothstep(0.0, 0.26, t) + 3.0 * math.sin(math.pi * t))
        * (1.0 - 0.10 * smoothstep(0.82, 1.0, t))
    )
    amp_env = smoothstep(0.0, 0.22, t) * (1.0 - 0.35 * smoothstep(0.90, 1.0, t))
    twist = math.radians(115.0) * (0.32 * t + 0.68 * (t * t * (3.0 - 2.0 * t)))
    trilobe = 8.4 * amp_env * (0.86 * math.cos(3.0 * (theta - twist)) + 0.14 * math.cos(6.0 * (theta - twist)))

    flute_env = smoothstep(0.03, 0.16, t) * (1.0 - 0.48 * smoothstep(0.92, 1.0, t))
    flutes = 1.50 * flute_env * (
        0.84 * math.cos(30.0 * (theta + math.radians(10.0) * t))
        + 0.16 * math.cos(60.0 * (theta + math.radians(10.0) * t))
    )
    return r_env + trilobe + flutes


def r_velora_wave(theta, t):
    """Shade_06_VeloraWave: Dramatic 360-deg sweeping helical S-wave goblet + 16/32 silk ridges."""
    r_env = (
        R_BOT
        + 16.5 * smoothstep(0.0, 0.58, t)
        + 3.5 * math.sin(math.pi * t) * smoothstep(0.0, 0.30, t)
    )
    twist = math.radians(360.0) * (0.86 * t + 0.14 * (t * t * (3.0 - 2.0 * t)))
    amp_env = smoothstep(0.0, 0.34, t) * (1.0 - 0.88 * smoothstep(0.70, 1.0, t))
    wave1 = 17.5 * amp_env * math.cos(theta - twist)
    wave2 = 3.8 * amp_env * math.cos(2.0 * (theta - 0.55 * twist))

    silk_env = smoothstep(0.02, 0.18, t) * (1.0 - 0.55 * smoothstep(0.88, 1.0, t))
    phi = theta - math.radians(150.0) * t
    wave_silk = silk_env * (1.05 * math.cos(16.0 * phi + 0.40) + 0.65 * math.cos(32.0 * phi))
    return r_env + wave1 + wave2 + wave_silk


def build_shade_meshes(name, r_func, height, layers=180, segments=480):
    """Generate both watertight SpiralVase and ClickLock (hidden 3-lug bayonet) Mesh.Mesh objects."""
    rings = []
    max_slope_deg = 0.0
    prev_r = None
    dz = height / float(layers)

    for i in range(layers + 1):
        t = i / float(layers)
        z = t * height
        row = []
        r_row = []
        for j in range(segments):
            th = 2.0 * math.pi * j / float(segments)
            r = r_func(th, t)
            r_row.append(r)
            row.append((r * math.cos(th), r * math.sin(th), z))
        if prev_r is not None:
            for r0, r1 in zip(prev_r, r_row):
                ang = math.degrees(math.atan2(abs(r1 - r0), dz))
                if ang > max_slope_deg:
                    max_slope_deg = ang
        prev_r = r_row
        rings.append(row)

    # 1. Pure SpiralVase solid mesh
    facets_v = []
    for i in range(layers):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(segments):
            jn = (j + 1) % segments
            p00, p01, p10, p11 = r0[j], r0[jn], r1[j], r1[jn]
            facets_v.append((p00, p01, p11))
            facets_v.append((p00, p11, p10))
    c_bot, c_top = (0.0, 0.0, 0.0), (0.0, 0.0, height)
    for j in range(segments):
        jn = (j + 1) % segments
        facets_v.append((c_bot, rings[0][jn], rings[0][j]))
        facets_v.append((c_top, rings[-1][j], rings[-1][jn]))

    m_vase = Mesh.Mesh(facets_v)
    m_vase.harmonizeNormals()
    if m_vase.Volume < 0:
        m_vase.flipNormals()
    assert m_vase.isSolid() and not m_vase.hasNonManifolds(), f"{name}_SpiralVase invalid mesh!"

    # 2. ClickLock solid mesh (hidden 3-lug bayonet bore carved at z = 0..2.20 mm)
    r_tab_prof = []
    for j in range(segments):
        deg_mod = (360.0 * j / float(segments)) % (360.0 / LUGS_COUNT)
        if TAB_START_DEG <= deg_mod < TAB_START_DEG + TAB_WIDTH_DEG:
            r_tab_prof.append(SHADE_TAB_INNER_R)
        else:
            r_tab_prof.append(SHADE_BORE_R)

    bore_bot, bore_top = [], []
    for j in range(segments):
        th = 2.0 * math.pi * j / float(segments)
        rb = r_tab_prof[j]
        bore_bot.append((rb * math.cos(th), rb * math.sin(th), 0.0))
        bore_top.append((rb * math.cos(th), rb * math.sin(th), SHADE_TAB_THICK))

    facets_c = []
    for i in range(layers):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(segments):
            jn = (j + 1) % segments
            p00, p01, p10, p11 = r0[j], r0[jn], r1[j], r1[jn]
            facets_c.append((p00, p01, p11))
            facets_c.append((p00, p11, p10))
    c_rec = (0.0, 0.0, SHADE_TAB_THICK)
    for j in range(segments):
        jn = (j + 1) % segments
        facets_c.append((c_top, rings[-1][j], rings[-1][jn]))
        facets_c.append((bore_bot[j], rings[0][jn], rings[0][j]))
        facets_c.append((bore_bot[j], bore_bot[jn], rings[0][jn]))
        facets_c.append((bore_bot[j], bore_top[jn], bore_bot[jn]))
        facets_c.append((bore_bot[j], bore_top[j], bore_top[jn]))
        facets_c.append((c_rec, bore_top[jn], bore_top[j]))

    m_click = Mesh.Mesh(facets_c)
    m_click.harmonizeNormals()
    if m_click.Volume < 0:
        m_click.flipNormals()
    assert m_click.isSolid() and not m_click.hasNonManifolds(), f"{name}_ClickLock invalid mesh!"

    bb = m_click.BoundBox
    print(
        f"{name}: solid=True, max_slope={max_slope_deg:.1f} deg, "
        f"bbox={bb.XLength:.1f}x{bb.YLength:.1f}x{bb.ZLength:.1f} mm, "
        f"facets={m_click.CountFacets}"
    )
    return m_click, m_vase


def main():
    doc = App.newDocument("FlushBayonetShadeCollection")
    shades = [
        ("Shade_01_SpiralShade",  r_spiral_shade,  228.0, 480,   0.0),
        ("Shade_02_RibbonWave",   r_ribbon_wave,   206.0, 540, 190.0),
        ("Shade_03_BrisaWave",    r_brisa_wave,    218.0, 540, 380.0),
        ("Shade_04_LaminaBloom",  r_lamina_bloom,  212.0, 540, 570.0),
        ("Shade_05_TorsionTwist", r_torsion_twist, 224.0, 540, 760.0),
        ("Shade_06_VeloraWave",   r_velora_wave,   226.0, 480, 950.0),
    ]

    for name, fn, h, segs, x_off in shades:
        m_click, m_vase = build_shade_meshes(name, fn, h, layers=180, segments=segs)
        obj = doc.addObject("Mesh::Feature", f"{name}_ClickLock")
        obj.Mesh = m_click
        obj.Placement = App.Placement(App.Vector(x_off, 0, 0), App.Rotation())

        p_click = os.path.join(STL_DIR, f"{name}_ClickLock.stl")
        p_vase = os.path.join(STL_DIR, f"{name}_SpiralVase.stl")
        m_click.write(p_click)
        m_vase.write(p_vase)
        print(f"  Exported {os.path.basename(p_click)} ({os.path.getsize(p_click)/1e6:.2f} MB) + SpiralVase")

    doc.recompute()
    fcstd = os.path.join(CAD_DIR, "shade_collection_flush_bayonet.FCStd")
    doc.saveAs(fcstd)
    print(f"Saved FreeCAD collection: {fcstd}")


if __name__ == "__main__":
    main()
