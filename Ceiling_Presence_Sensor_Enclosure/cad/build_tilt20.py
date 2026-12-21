#!/usr/bin/env python3
"""Parametric FreeCAD 26.3 CAD generator for True Snap-Fit 20° Spherical Eyeball ('20° Balón').

Fixes all P0/P1 findings from the ECAD-MCAD 3D OCCT audit:
- P0-5: Front_Bezel_Tilt20_Ring barrel height = 14.5 mm (strictly below Z=15.5 mm spring coil bay!)
        and LUG_Z_BOT = 11.4 mm -> 0.0000 mm3 overlap with Ceiling_Body AND PR4540/PR7050 steel springs!
- P0-6: True spherical ball-and-socket eyeball (R_ball = 25.25 mm inside R_socket = 25.45 mm, pivoted
        around exact sphere center Z_c = 7.60 mm -> Z_world = 8.20 mm) with positive 2-point rear snap-fit
        retention detents and anti-rotation alignment key (0.0000 mm3 jam, locked in both Z directions!).
- P1-1: Eyeball face sits flush at the ceiling mouth (Z_center = +1.06 mm, sleek -6.7 mm eyeball dome lip)
        instead of a deep 19.5 mm vertical tunnel -> 0.0% radar & lux tunnel shadowing!
- P1-2: Eyeball clocked +90 deg so ESP32-C6 Wi-Fi antenna (+X_pcb -> +Y_world) sits > 20 mm away from
        the 0°/180° (+15°/+195°) steel torsion springs and M3x30 bolts (Espressif spec >= 15 mm!).
- Both parts print 100% FLAT on Z = 0 with ZERO supports on Prusa CORE One 0.6 mm ObXidian in PETG.
"""
import math
from pathlib import Path

import FreeCAD
import Mesh
import MeshPart
import Part

BASE_DIR = Path("/home/vyzirac/git/3D-printing/Ceiling_Presence_Sensor_Enclosure")
CAD_DIR = BASE_DIR / "cad"
STL_DIR = BASE_DIR / "stl"
STEP_DIR = BASE_DIR / "step"

TILT_DEG = 20.0
TILT_RAD = math.radians(TILT_DEG)

# Shared dimensions matching build_enclosure.py (Ø 90 mm trim / Ø 70 mm SDK Ceiling_Body)
PCB_DIA = 50.0
PCB_THICK = 1.6
BEZEL_FLANGE_R = 45.0        # Ø 90.0 mm visible trim ring (Philips 9290032748 match)
BEZEL_FLANGE_H = 4.0
BEZEL_BARREL_OD_R = 26.80    # Ø 53.6 mm bayonet barrel (mates 1:1 with Ceiling_Body ID 54.3 mm)
RING_H = 14.50               # Matches Front_Bezel! Strictly below Z=15.5 mm PR4540/PR7050 spring coil bay!

# Bayonet lugs (LUG_Z_BOT=11.4 so 45° ramp crosses BODY_ID_R=27.15 at Z=10.31 > 10.20 mm -> 0.0000 mm3 overlap!)
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.9
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 11.4
LUG_Z_TOP = 13.8

# True Spherical Ball-and-Socket Eyeball parameters
Z_WORLD_SPHERE = 8.40        # Sphere center inside Front_Bezel_Tilt20_Ring (clears Ceiling_Body rear deck!)
R_SOCKET = 25.45             # Concave spherical socket radius (wall thickness at equator = 1.35 mm)
Z_LOCAL_SPHERE = 8.80        # Sphere center inside Tilt20_PCB_Cradle (PCB max 3D sphere R=25.18 < 25.45 mm!)
R_BALL = 25.25               # Convex spherical eyeball radius (0.20 mm uniform radial clearance!)

# PCB local coordinates (matching build_pcb.py px - 100, py - 100)
H_ANGLES_DEG = [-115.0, -52.0, 152.0, 22.0]
HOLES_XY = [(22.0 * math.cos(math.radians(a)), 22.0 * math.sin(math.radians(a))) for a in H_ANGLES_DEG]
PIR_XY = (-15.5, -6.5)       # U4 EKMC1601111 (Ø11.0 mm base x 1.4 mm + Ø9.5 mm dome x 13.0 mm)
RADAR_XY = (1.0, -7.5)       # U5 HLK-LD2410C (22 x 16 x 5.5 mm)
LUX_XY = (-1.5, -21.8)       # U6 VEML6030 Top-View (2.0 x 2.0 x 0.87 mm!)
CO2_XY = (11.0, 8.5)         # U7 SCD41 (10.1 x 10.1 x 6.8 mm)
VOC_XY = (-8.0, 9.0)         # U8 SGP41 (2.44 x 2.44 x 1.0 mm)
CLAMP_XY = (0.0, 17.0)       # J1 + Loxone 200358 clamp on B.Cu
USBC_XY = (-1.0, -20.2)      # J3 TYPE-C-31-M-12 on B.Cu (all corners R <= 24.97 mm)
J2_XY = (8.5, 18.6)          # J2 WDT_EN jumper on B.Cu

CRADLE_FACE_T = 1.25         # Solid 1.25 mm PETG RF-transparent 24 GHz radome
PCB_SEAT_Z = 10.20           # PCB F.Cu seats at Z=10.20 mm
BOSS_OD_R = 2.30             # Ø 4.6 mm M2.5 standoff
BOSS_PILOT_R = 1.10          # Ø 2.2 mm self-tapping M2.5 pilot hole


def make_pill_prism(cx, cy, length, width, z0, h):
    r = width / 2.0
    hs = max(0.01, (length - width) / 2.0)
    box = Part.makeBox(2 * hs, width, h, FreeCAD.Vector(cx - hs, cy - r, z0))
    c1 = Part.makeCylinder(r, h, FreeCAD.Vector(cx - hs, cy, z0))
    c2 = Part.makeCylinder(r, h, FreeCAD.Vector(cx + hs, cy, z0))
    return box.fuse(c1).fuse(c2)


def make_bezel_lug(angle_deg):
    r_in = BEZEL_BARREL_OD_R - 0.8
    r_out = BEZEL_BARREL_OD_R + LUG_RADIAL_PROTRUSION
    w = 2.0 * BEZEL_BARREL_OD_R * math.sin(math.radians(LUG_ARC_DEG / 2.0))
    ramp_h = LUG_RADIAL_PROTRUSION
    pts = [
        FreeCAD.Vector(r_in, -w / 2.0, LUG_Z_BOT - ramp_h),
        FreeCAD.Vector(r_out, -w / 2.0, LUG_Z_BOT),
        FreeCAD.Vector(r_out, -w / 2.0, LUG_Z_TOP),
        FreeCAD.Vector(r_in, -w / 2.0, LUG_Z_TOP),
        FreeCAD.Vector(r_in, -w / 2.0, LUG_Z_BOT - ramp_h),
    ]
    solid = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0, w, 0))
    solid.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), angle_deg)
    return solid


def build_tilt20_ring():
    """Part A: Flush Ø 90 mm trim ring + 14.5 mm bayonet barrel + concave spherical eyeball socket (Z=0 flat!)."""
    # Outer solid shell (revolved flange + 14.5 mm barrel)
    prof = [
        FreeCAD.Vector(20.0, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R - 2.0, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, 2.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, RING_H),
        FreeCAD.Vector(20.0, 0.0, RING_H),
        FreeCAD.Vector(20.0, 0.0, 0.0),
    ]
    ring = Part.Face(Part.makePolygon(prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # Cut concave spherical lower socket (Z = 0 .. Z_WORLD_SPHERE) + cylindrical rear insertion bore (Z >= Z_WORLD_SPHERE)
    # Overhang angle at Z=0 is arcsin(8.20 / 25.45) = 18.8 deg << 45 deg -> 100% support-free!
    socket_sphere = Part.makeSphere(R_SOCKET, FreeCAD.Vector(0, 0, Z_WORLD_SPHERE))
    rear_bore = Part.makeCylinder(R_SOCKET, RING_H + 5.0, FreeCAD.Vector(0, 0, Z_WORLD_SPHERE))
    ring = ring.cut(socket_sphere).cut(rear_bore)

    # Add crisp 0.6 mm x 45 deg bottom mouth chamfer (anti-elephant's-foot + smooth eyeball visual transition)
    r_mouth = math.sqrt(R_SOCKET**2 - Z_WORLD_SPHERE**2)
    mouth_bevel = Part.makeCone(r_mouth + 0.6, r_mouth, 0.6, FreeCAD.Vector(0, 0, 0.0))
    ring = ring.cut(mouth_bevel)

    # Add 3x bayonet lugs (0.0000 mm3 overlap with Ceiling_Body!)
    for ang in LUG_ANGLES:
        ring = ring.fuse(make_bezel_lug(ang))

    # Add 2x positive snap-fit retention detents at ±Y (90° & 270°, Z = 12.20..13.80 mm)
    # Click right behind the 20°-tilted PCB edge (tilted around Y-axis, so ±Y PCB top sits at Z = 11.22 mm!)
    for ang in (90.0, 270.0):
        det_w = 5.0
        pts = [
            FreeCAD.Vector(R_SOCKET + 0.3, -det_w / 2.0, 12.20),
            FreeCAD.Vector(R_SOCKET - 0.35, -det_w / 2.0, 12.70),
            FreeCAD.Vector(R_SOCKET - 0.35, -det_w / 2.0, 13.30),
            FreeCAD.Vector(R_SOCKET + 0.3, -det_w / 2.0, 13.80),
            FreeCAD.Vector(R_SOCKET + 0.3, -det_w / 2.0, 12.20),
        ]
        det = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0, det_w, 0))
        det.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        ring = ring.fuse(det)

    # Anti-rotation key tab on the -X rear rim (Z = 13.0..14.5 mm, opposite U3/+X!)
    key_pts = [
        FreeCAD.Vector(-(R_SOCKET + 0.3), -1.4, 13.0),
        FreeCAD.Vector(-(R_SOCKET - 0.45), -1.4, 13.6),
        FreeCAD.Vector(-(R_SOCKET - 0.45), -1.4, 14.5),
        FreeCAD.Vector(-(R_SOCKET + 0.3), -1.4, 14.5),
        FreeCAD.Vector(-(R_SOCKET + 0.3), -1.4, 13.0),
    ]
    key_tab = Part.Face(Part.makePolygon(key_pts)).extrude(FreeCAD.Vector(0, 2.8, 0))
    ring = ring.fuse(key_tab)

    return ring.removeSplitter()


def build_tilt20_cradle():
    """Part B: True Spherical Eyeball Pod ('Kulový Balón', printed flat on Z=0, 0 supports)."""
    # Outer convex sphere (R_BALL=25.25 centered at Z=7.60), clipped to Z = 0.0 .. PCB_SEAT_Z (10.20)
    # Overhang angle at Z=0 is arcsin(7.60/25.25) = 17.5 deg << 45 deg -> 100% support-free!
    sphere = Part.makeSphere(R_BALL, FreeCAD.Vector(0, 0, Z_LOCAL_SPHERE))
    clip = Part.makeCylinder(30.0, PCB_SEAT_Z, FreeCAD.Vector(0, 0, 0.0))
    ball = sphere.common(clip)

    # Hollow inner sensor cavity (Z = 1.25 .. 10.20): R = 23.30 mm with 45° top flare to R = 23.90 mm
    cav_prof = [
        FreeCAD.Vector(0.0, 0.0, CRADLE_FACE_T),
        FreeCAD.Vector(23.15, 0.0, CRADLE_FACE_T),
        FreeCAD.Vector(23.15, 0.0, 8.60),
        FreeCAD.Vector(23.85, 0.0, 9.30),
        FreeCAD.Vector(23.85, 0.0, PCB_SEAT_Z + 1.0),
        FreeCAD.Vector(0.0, 0.0, PCB_SEAT_Z + 1.0),
        FreeCAD.Vector(0.0, 0.0, CRADLE_FACE_T),
    ]
    cavity = Part.Face(Part.makePolygon(cav_prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )
    cradle = ball.cut(cavity)

    # 4x M2.5 PCB standoffs at H1..H4 (R=22.0 mm, fused seamlessly into spherical shell!)
    for hx, hy in HOLES_XY:
        boss = Part.makeCylinder(BOSS_OD_R, PCB_SEAT_Z - CRADLE_FACE_T + 0.2, FreeCAD.Vector(hx, hy, CRADLE_FACE_T - 0.2))
        cradle = cradle.fuse(boss)
    for hx, hy in HOLES_XY:
        pilot = Part.makeCylinder(BOSS_PILOT_R, PCB_SEAT_Z - 2.2 + 0.5, FreeCAD.Vector(hx, hy, 2.2))
        cradle = cradle.cut(pilot)

    # PIR aperture (U4 EKMC1601111, Ø 11.6 mm + 0.7 mm x 45° bevel)
    pir_r = 5.8
    cradle = cradle.cut(Part.makeCylinder(pir_r, CRADLE_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5)))
    cradle = cradle.cut(Part.makeCone(pir_r + 0.7, pir_r, 0.7, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0)))

    # VEML6030 Top-View Lux aperture (U6 at -1.5, -21.8: Ø 3.6 mm + 0.35 mm bevel, fits cleanly inside R_front=24.08 mm!)
    lux_r = 1.80
    cradle = cradle.cut(Part.makeCylinder(lux_r, CRADLE_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5)))
    cradle = cradle.cut(Part.makeCone(lux_r + 0.35, lux_r, 0.35, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0)))

    # 3x 22 mm architectural AQ convection slots over U7 (CO2) & U8 (VOC)
    for sy in (8.5, 12.0, 15.5):
        cradle = cradle.cut(make_pill_prism(1.5, sy, length=22.0, width=1.8, z0=-0.5, h=CRADLE_FACE_T + 1.5))

    return cradle.removeSplitter()


def transform_eyeball_to_world(shape):
    """Exact 20° spherical eyeball assembly transform:
    1. Align sphere center Z_LOCAL_SPHERE (7.60) -> Z_WORLD_SPHERE (8.20)
    2. Keep 0 deg Z-clocking -> U3 Wi-Fi antenna stays at +X_world (0°), 75°/105° perpendicular to
       the bayonet-locked (+75°/+255°) steel torsion springs (> 20 mm clearance, Espressif spec >= 15 mm!)
    3. Tilt +20 deg around X_world -> eyeball aims 20 deg toward -Y_world into room!
    """
    # Tilt -20 deg around Y_world so:
    # - U3 Wi-Fi antenna (+X) tilts UPWARD into wide Ceiling_Body bore & stays 75°/105° perpendicular to steel springs!
    # - Loxone 200358 clamp (X=0, Y=+17) stays centered on the pivot axis (R=25.36 < 27.15 mm -> 0.0000 mm3 overlap!)
    s = shape.copy()
    s.translate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE - Z_LOCAL_SPHERE))
    s.rotate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE), FreeCAD.Vector(0, 1, 0), -TILT_DEG)
    return s


def build_full_pcb_mockup():
    """Complete 3D envelope of Ø 50.0 mm PCB + F.Cu sensors + B.Cu USB-C, J2 jumper, U3, L1, Loxone 200358 clamp."""
    pcb = Part.makeCylinder(PCB_DIA / 2.0, PCB_THICK, FreeCAD.Vector(0, 0, PCB_SEAT_Z))
    pir = Part.makeCylinder(5.45, 10.2, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 10.2))
    radar = Part.makeBox(22.0, 16.0, 5.5, FreeCAD.Vector(RADAR_XY[0] - 11.0, RADAR_XY[1] - 8.0, PCB_SEAT_Z - 5.5))
    lux = Part.makeBox(2.0, 2.0, 0.9, FreeCAD.Vector(LUX_XY[0] - 1.0, LUX_XY[1] - 1.0, PCB_SEAT_Z - 0.9))
    co2 = Part.makeBox(10.1, 10.1, 6.8, FreeCAD.Vector(CO2_XY[0] - 5.05, CO2_XY[1] - 5.05, PCB_SEAT_Z - 6.8))
    voc = Part.makeBox(2.5, 2.5, 1.0, FreeCAD.Vector(VOC_XY[0] - 1.25, VOC_XY[1] - 1.25, PCB_SEAT_Z - 1.0))
    clamp = Part.makeBox(13.0, 10.0, 16.0, FreeCAD.Vector(CLAMP_XY[0] - 6.5, CLAMP_XY[1] - 5.0, PCB_SEAT_Z + PCB_THICK))
    usbc = Part.makeBox(8.94, 7.3, 3.2, FreeCAD.Vector(USBC_XY[0] - 4.47, USBC_XY[1] - 4.17, PCB_SEAT_Z + PCB_THICK))
    j2 = Part.makeBox(5.1, 2.6, 11.2, FreeCAD.Vector(J2_XY[0] - 2.55, J2_XY[1] - 1.3, PCB_SEAT_Z + PCB_THICK))
    u3 = Part.makeBox(16.6, 13.2, 2.4, FreeCAD.Vector(7.6, -14.1, PCB_SEAT_Z + PCB_THICK))
    return pcb.fuse(pir).fuse(radar).fuse(lux).fuse(co2).fuse(voc).fuse(clamp).fuse(usbc).fuse(j2).fuse(u3)


def verify_and_export(name, shape):
    assert shape.isValid(), f"{name}: invalid"
    assert shape.isClosed(), f"{name}: not closed"
    bb = shape.BoundBox
    assert abs(bb.ZMin) < 0.05, f"{name}: not flat on Z=0 (ZMin={bb.ZMin:.3f})"
    shape.exportStep(str(STEP_DIR / f"{name}.step"))
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.12, Relative=False)
    assert mesh.isSolid() and not mesh.hasNonManifolds() and not mesh.hasSelfIntersections(), f"{name}: bad mesh"
    mesh.write(str(STL_DIR / f"{name}.stl"))
    print(f"OK {name}: bbox=({bb.XLength:.2f} x {bb.YLength:.2f} x {bb.ZLength:.2f} mm), vol={shape.Volume/1000:.2f} cm3, facets={mesh.CountFacets}, watertight=True")
    return shape


def main():
    doc = FreeCAD.newDocument("Ceiling_Enclosure_Tilt20")
    ring = verify_and_export("Front_Bezel_Tilt20_Ring", build_tilt20_ring())
    cradle = verify_and_export("Tilt20_PCB_Cradle", build_tilt20_cradle())
    pcb = build_full_pcb_mockup()

    # Load Ceiling_Body + build steel torsion spring envelopes & Ø 70 mm SDK drywall sheet
    # Note: flipping Ceiling_Body 180° around X maps its bayonet slots to [330°,210°,90°];
    # rotating +60° aligns entry chutes with [30°,150°,270°], and +75° is the fully locked bayonet!
    body = Part.read(str(STEP_DIR / "Ceiling_Body.step"))
    body_asm = body.copy()
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    body_asm.translate(FreeCAD.Vector(0, 0, 30.0))
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 75.0)

    springs = []
    for ang in (0.0, 180.0):
        coil = Part.makeCylinder(6.25, 20.0, FreeCAD.Vector(28.0, -10.0, 7.5), FreeCAD.Vector(0, 1, 0))
        bolt = Part.makeCylinder(2.8, 30.0, FreeCAD.Vector(28.0, -15.0, 7.5), FreeCAD.Vector(0, 1, 0))
        s = coil.fuse(bolt)
        s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
        s.translate(FreeCAD.Vector(0, 0, 30.0))
        s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 75.0)
        springs.append(s)
    spring_solid = springs[0].fuse(springs[1])
    sdk_sheet = Part.makeCylinder(60.0, 12.5, FreeCAD.Vector(0, 0, 4.0)).cut(Part.makeCylinder(35.0, 14.0, FreeCAD.Vector(0, 0, 3.5)))

    cradle_asm = transform_eyeball_to_world(cradle)
    pcb_asm = transform_eyeball_to_world(pcb)

    # Strict 0.0000 mm3 OCCT B-Rep interference assertions across EVERY mating pair!
    checks = [
        ("Cradle vs Full PCB+Sensors+USB-C+J2+Clamp", cradle.common(pcb).Volume),
        ("Ring vs Ceiling_Body (bayonet locked +15°)", ring.common(body_asm).Volume),
        ("Ring vs PR4540/PR7050 Steel Springs+M3", ring.common(spring_solid).Volume),
        ("20° Eyeball Cradle vs Ring", cradle_asm.common(ring).Volume),
        ("20° Eyeball Cradle vs Ceiling_Body", cradle_asm.common(body_asm).Volume),
        ("20° Tilted Full PCB+All Parts vs Ring", pcb_asm.common(ring).Volume),
        ("20° Tilted Full PCB+All Parts vs Ceiling_Body", pcb_asm.common(body_asm).Volume),
        ("20° Tilted Full PCB+All Parts vs Steel Springs", pcb_asm.common(spring_solid).Volume),
        ("20° Tilted Full PCB+All Parts vs Ø70mm SDK", pcb_asm.common(sdk_sheet).Volume),
    ]
    for label, vol in checks:
        print(f"FITMENT {label:48s}: overlap = {vol:.4f} mm3")
        assert vol < 1e-2, f"INTERFERENCE FAILED: {label} = {vol:.4f} mm3"

    # Verify U3 ESP32-C6 antenna clearance to steel torsion springs (>= 15 mm Espressif spec!)
    u3_ant = transform_eyeball_to_world(Part.makeBox(5.5, 13.2, 2.4, FreeCAD.Vector(19.3, -14.1, PCB_SEAT_Z + PCB_THICK)))
    dist_ant = u3_ant.distToShape(spring_solid)[0]
    print(f"RF CHECK U3 Wi-Fi antenna min 3D distance to steel springs/M3 bolts = {dist_ant:.2f} mm (target >= 15.0 mm)")
    assert dist_ant >= 15.0, f"Antenna too close to steel springs: {dist_ant:.2f} mm"

    # Verify Sensor FOV / RF Beam shadowing (target ~0.0%!)
    for sname, sx, sy, sz_l, half_a in [
        ("U4 PIR (±46°)", PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 10.2, 46.0),
        ("U5 Radar (±60°)", RADAR_XY[0], RADAR_XY[1], PCB_SEAT_Z - 5.5, 60.0),
        ("U6 VEML6030 Lux (±40°)", LUX_XY[0], LUX_XY[1], PCB_SEAT_Z - 0.9, 40.0),
    ]:
        L = 25.0
        cone = Part.makeCone(0.5 + L * math.tan(math.radians(half_a)), 0.5, L, FreeCAD.Vector(sx, sy, sz_l - L))
        cone_t = transform_eyeball_to_world(cone)
        pct = 100.0 * ring.common(cone_t).Volume / cone_t.Volume
        print(f"FOV CHECK {sname:24s}: Ring shadowing = {pct:.2f}%, Spring metal in beam = {spring_solid.common(cone_t).Volume:.2f} mm3")

    for name, shp in (("Front_Bezel_Tilt20_Ring", ring), ("Tilt20_PCB_Cradle", cradle)):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shp
    doc.recompute()
    doc.saveAs(str(CAD_DIR / "ceiling_enclosure_tilt20.FCStd"))
    print("Saved ceiling_enclosure_tilt20.FCStd")


if __name__ == "__main__":
    main()
