"""
Parametric FreeCAD procedural Mesh.Mesh generator for the Minimalist Spiral Lamp
6-Shade Collection — unified to sit 100% FLUSH (Ø 98 mm collar, ZERO visible lock)
on the universal `Solis_FlushBase_E14` (45-deg self-supporting helical ramp bayonet +
hidden recessed M3 child-proof bottom cover + S-labyrinth cord clamp), upgraded with
our signature organic varying-height rib equation (C1 raised-cosine valleys + seeded
per-rib heights + multi-frequency 23/47/71 silk fabric modulation, identical family
to Solis & Velora).

Shades generated (each exported as watertight `*_ClickLock.stl` + `*_SpiralVase.stl`):
  1. Shade_01_SpiralShade  : Sculpted 106-deg spiral vase + 60 organic varying-height ribs (0.8-2.8 mm)
  2. Shade_02_RibbonWave   : Bold 3-lobe 195-deg diagonal ribbons + 63 organic varying-height ribs (0.7-2.4 mm)
  3. Shade_03_BrisaWave    : Billowing 5-lobe wind-sway S-waves + 60 wind-following organic ribs (0.7-2.3 mm)
  4. Shade_04_LaminaBloom  : 10-petal pleated botanical lotus bud + 60 organic varying-height veins (0.6-2.2 mm)
  5. Shade_05_TorsionTwist : Twisted 3-lobe 115-deg column + 66 architectural organic ribs (0.8-2.9 mm)
  6. Shade_06_VeloraWave   : Sweeping 360-deg helical S-wave goblet + 60 flowing organic ribs (0.7-2.5 mm)
"""

import math
import os
import random
import FreeCAD as App
import Mesh

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REPO_ROOT = os.path.dirname(CAD_DIR) if os.path.basename(CAD_DIR) == "cad" else CAD_DIR
STL_DIR = os.path.join(REPO_ROOT, "stl")
os.makedirs(STL_DIR, exist_ok=True)

# Universal Flush Base Bayonet Interface (100% identical to Solis_FlushBase_E14!)
R_BOT = 49.0               # Exact Ø 98.0 mm flush edge-to-edge match with Solis_FlushBase_E14!
SHADE_BORE_R = 32.60       # Clears 32.00 mm hub ledge (+0.60 mm/side)
SHADE_TAB_INNER_R = 30.05  # Clears 29.40 mm hub core (+0.65 mm/side), wedges onto 45-deg helical ramp
SHADE_TAB_THICK = 2.20     # 11 layers at 0.20 mm
LUGS_COUNT = 3
TAB_START_DEG = 5.40       # Centered inside 0..32 deg drop-in cutout
TAB_WIDTH_DEG = 21.60      # 5.40..27.00 deg exact match with Solis & Velora!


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


def make_rib_heights(n_ribs, a_min, a_max, seed):
    rng = random.Random(seed)
    return [rng.uniform(a_min, a_max) for _ in range(n_ribs)]


def eval_organic_ribs(alpha_mod, t, rib_heights, a_organic, top_keep=0.45):
    """
    Signature organic varying-height rib equation (`sculptural-lamp-design` / Solis & Velora):
      - Per-rib deterministic varying heights with C1-smooth zero-slope raised-cosine valleys
      - Multi-frequency (23 / 47 / 71) silk fabric modulation
      - Smooth collar fade-in from 0 at t=0 so the bottom rim is a 100% flush Ø 98.0 mm circle
    """
    n_ribs = len(rib_heights)
    u = (alpha_mod / (2.0 * math.pi)) * n_ribs
    k = int(u) % n_ribs
    f = u - int(u)

    rib_env = smoothstep(0.0, 0.065, t) * (top_keep + (1.0 - top_keep) * (math.sin(math.pi * t) ** 0.75))
    r_ribs = rib_env * rib_heights[k] * 0.5 * (1.0 - math.cos(2.0 * math.pi * f))
    r_org = rib_env * a_organic * (
        0.55 * math.cos(23.0 * alpha_mod + 0.3)
        + 0.30 * math.cos(47.0 * alpha_mod + 1.7)
        + 0.15 * math.cos(71.0 * alpha_mod + 2.5)
    )
    return r_ribs + r_org


# Pre-generated reproducible organic rib height tables (one unique seed per lamp)
RIBS_01 = make_rib_heights(60, 0.8, 2.8, seed=101)
RIBS_02 = make_rib_heights(63, 0.7, 2.4, seed=202)
RIBS_03 = make_rib_heights(60, 0.7, 2.3, seed=303)
RIBS_04 = make_rib_heights(60, 0.6, 2.2, seed=404)
RIBS_05 = make_rib_heights(66, 0.8, 2.9, seed=505)
RIBS_06 = make_rib_heights(60, 0.7, 2.5, seed=606)


# =============================================================================
# 6 Flush Ø 98 mm Sculptural Shade Radius Equations r(theta, t) for t in [0, 1]
# All guarantee exact circular r(theta, 0) == 49.0 mm and 0 PrusaSlicer overhangs!
# =============================================================================

def r_spiral_shade(theta, t):
    """Shade_01_SpiralShade: Sculpted waist-and-shoulder spiral vase + 60 organic varying ribs (106 deg twist)."""
    ctrl = [
        (0.00, R_BOT),
        (0.05, R_BOT + 3.0),
        (0.16, 61.0),
        (0.32, 60.0),
        (0.55, 57.8),
        (0.75, 62.0),
        (0.86, 64.0),
        (0.94, 60.8),
        (1.00, 56.5),
    ]
    r_env = catmull_rom_eval(ctrl, t)
    s = t * t * (3.0 - 2.0 * t)
    phi = math.radians(106.0) * (0.42 * t + 0.58 * s)
    alpha_mod = (theta - phi) % (2.0 * math.pi)

    # Gentle 8-flute macro spiral undulation + 60 organic varying-height silk ribs
    fade_in = smoothstep(0.0, 0.12, t)
    top_fade = 1.0 - 0.70 * smoothstep(0.86, 1.00, t)
    r_macro = 2.8 * fade_in * top_fade * (
        0.82 * math.cos(8.0 * alpha_mod) + 0.18 * math.cos(16.0 * alpha_mod - 0.25)
    )
    return r_env + r_macro + eval_organic_ribs(alpha_mod, t, RIBS_01, a_organic=0.55, top_keep=0.45)


def r_ribbon_wave(theta, t):
    """Shade_02_RibbonWave: Bold 3-lobe diagonal pillow ribbons + 63 organic varying ribs (195 deg twist)."""
    r_env = R_BOT + (14.5 * math.sin(math.pi * (t ** 0.90)) + 4.5 * t) * smoothstep(0.0, 0.24, t)
    taper = smoothstep(0.76, 1.0, t)
    r_env = r_env * (1.0 - 0.12 * taper) + 54.0 * (0.12 * taper)

    amp_env = smoothstep(0.0, 0.24, t) * (1.0 - 0.72 * smoothstep(0.82, 1.0, t))
    twist = math.radians(195.0) * (0.38 * t + 0.62 * (t * t * (3.0 - 2.0 * t)))
    alpha_mod = (theta - twist) % (2.0 * math.pi)
    a3 = 3.0 * alpha_mod

    wave_main = 8.4 * amp_env * (
        0.82 * math.cos(a3) + 0.14 * math.cos(2.0 * a3 - 0.30) + 0.04 * math.cos(3.0 * a3 - 0.60)
    )
    return r_env + wave_main + eval_organic_ribs(alpha_mod, t, RIBS_02, a_organic=0.50, top_keep=0.45)


def r_brisa_wave(theta, t):
    """Shade_03_BrisaWave: Billowing 5-lobe wind-sway organic waves + 60 wind-flowing organic ribs."""
    r_env = (
        R_BOT
        + 16.0 * math.sin(math.pi * (t ** 0.86)) * smoothstep(0.0, 0.26, t)
        + 4.5 * smoothstep(0.0, 0.38, t) * (1.0 - 0.35 * smoothstep(0.76, 1.0, t))
    )
    amp_env = smoothstep(0.0, 0.22, t) * (1.0 - 0.55 * smoothstep(0.86, 1.0, t))
    sway = 0.50 * math.sin(1.65 * math.pi * t - 0.35) + 0.30 * t
    alpha_mod = (theta - sway) % (2.0 * math.pi)

    lobe5 = 5.4 * amp_env * math.cos(5.0 * alpha_mod)
    ripple = 1.9 * amp_env * math.sin(2.5 * math.pi * t + 0.85 * math.cos(2.0 * theta - 0.7 * t))
    return r_env + lobe5 + ripple + eval_organic_ribs(alpha_mod, t, RIBS_03, a_organic=0.45, top_keep=0.45)


def r_lamina_bloom(theta, t):
    """Shade_04_LaminaBloom: 10 overlapping folded lotus petal pleats + 60 organic varying veins (46 deg twist)."""
    bloom_curve = math.sin(math.pi * (t ** 0.78))
    r_env = R_BOT + 17.5 * bloom_curve * smoothstep(0.0, 0.26, t) + 4.0 * smoothstep(0.0, 0.32, t)
    amp_env = smoothstep(0.0, 0.22, t) * (1.0 - 0.40 * smoothstep(0.86, 1.0, t))
    twist = math.radians(46.0) * (t ** 1.20)
    alpha_mod = (theta - twist) % (2.0 * math.pi)
    a10 = 10.0 * alpha_mod

    petals = 5.4 * amp_env * (
        0.70 * math.cos(a10) + 0.23 * math.cos(2.0 * a10 - 0.62) + 0.07 * math.cos(3.0 * a10 - 1.24)
    )
    return r_env + petals + eval_organic_ribs(alpha_mod, t, RIBS_04, a_organic=0.45, top_keep=0.45)


def r_torsion_twist(theta, t):
    """Shade_05_TorsionTwist: Twisted architectural 3-lobe column + 66 architectural organic ribs (115 deg twist)."""
    r_env = (
        R_BOT
        + (12.2 * smoothstep(0.0, 0.26, t) + 3.0 * math.sin(math.pi * t))
        * (1.0 - 0.10 * smoothstep(0.82, 1.0, t))
    )
    amp_env = smoothstep(0.0, 0.22, t) * (1.0 - 0.35 * smoothstep(0.90, 1.0, t))
    twist = math.radians(115.0) * (0.32 * t + 0.68 * (t * t * (3.0 - 2.0 * t)))
    trilobe = 8.2 * amp_env * (0.86 * math.cos(3.0 * (theta - twist)) + 0.14 * math.cos(6.0 * (theta - twist)))

    # Counter-twisted crisp architectural ribs sweeping cleanly across the twisted trilobe!
    alpha_ribs = (theta + math.radians(12.0) * t) % (2.0 * math.pi)
    return r_env + trilobe + eval_organic_ribs(alpha_ribs, t, RIBS_05, a_organic=0.55, top_keep=0.50)


def r_velora_wave(theta, t):
    """Shade_06_VeloraWave: Dramatic 360-deg sweeping helical S-wave goblet + 60 flowing organic ribs."""
    r_env = (
        R_BOT
        + 16.0 * smoothstep(0.0, 0.58, t)
        + 3.5 * math.sin(math.pi * t) * smoothstep(0.0, 0.30, t)
    )
    twist = math.radians(360.0) * (0.86 * t + 0.14 * (t * t * (3.0 - 2.0 * t)))
    amp_env = smoothstep(0.0, 0.34, t) * (1.0 - 0.88 * smoothstep(0.70, 1.0, t))
    wave1 = 17.0 * amp_env * math.cos(theta - twist)
    wave2 = 3.6 * amp_env * math.cos(2.0 * (theta - 0.55 * twist))

    alpha_ribs = (theta - math.radians(180.0) * t) % (2.0 * math.pi)
    return r_env + wave1 + wave2 + eval_organic_ribs(alpha_ribs, t, RIBS_06, a_organic=0.50, top_keep=0.45)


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
    # SEGMENTS = 8 * N_RIBS (all divisible by 3 for symmetric bayonet lugs!)
    shades = [
        ("Shade_01_SpiralShade",  r_spiral_shade,  228.0, 480,   0.0),
        ("Shade_02_RibbonWave",   r_ribbon_wave,   206.0, 504, 190.0),
        ("Shade_03_BrisaWave",    r_brisa_wave,    218.0, 480, 380.0),
        ("Shade_04_LaminaBloom",  r_lamina_bloom,  212.0, 480, 570.0),
        ("Shade_05_TorsionTwist", r_torsion_twist, 224.0, 528, 760.0),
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
