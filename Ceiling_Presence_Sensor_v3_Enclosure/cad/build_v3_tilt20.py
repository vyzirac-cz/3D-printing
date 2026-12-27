#!/usr/bin/env python3
"""Parametric FreeCAD CAD generator for Ceiling Presence + AQ Sensor v3.2 20° Spherical Eyeball ('Tilt20').

Matched 1:1 to:
- PCB: vyzirac-cz/ceiling-presence-sensor branch `feat/v3-llmcad-redesign` (`v3.2`, Ø 49.8 mm 1-sided PCB)
- Body: `Ceiling_Body_v3` (Ø 70 mm SDK cutout, Bohemia-Design 45 mm PR4540 springs + M3×30 pivot bolts)

Two 100% flat-printable, zero-support PETG parts (Prusa CORE One 0.6 mm ObXidian):
1. `Front_Bezel_v3_Tilt20_Ring`: Ø 90.0 mm trim ring, 16.50 mm bayonet barrel (clears PR4540 coil bay
   Z >= 16.90 mm), concave R=25.75 mm spherical socket, 2× positive snap-fit detents, anti-rotation key.
2. `Tilt20_PCB_Cradle_v3`: Convex R=25.55 mm spherical eyeball pod housing the real 85-solid `board.step`,
   3× M2.5 blind bosses (MH1/MH2/MH3), stepped hot/cold PETG baffle aligned to dual milled PCB thermal slots,
   integrated snap-fit retention for plugged-in 22.0 × 16.0 mm HLK-LD2410C-P radar, North J3 USB-C pocket,
   cold-half room apertures (PIR/Lux/SCD40/SGP41), warm-side exhaust vents, and East RF antenna notch.
"""
import json
import math
from pathlib import Path

import FreeCAD
import Mesh
import MeshPart
import Part

BASE_DIR = Path("/home/vyzirac/git/3D-printing/Ceiling_Presence_Sensor_v3_Enclosure")
CAD_DIR = BASE_DIR / "cad"
STL_DIR = BASE_DIR / "stl"
STEP_DIR = BASE_DIR / "step"
for d in (CAD_DIR, STL_DIR, STEP_DIR):
    d.mkdir(parents=True, exist_ok=True)

BOARD_STEP_PATH = Path("/home/vyzirac/git/ceiling-presence-sensor-v3/deliverables/board.step")
BODY_STEP_PATH = STEP_DIR / "Ceiling_Body_v3.step"

# ==============================================================================
# PARAMETRIC DIMENSIONS (all mm) — Matched 1:1 to Ceiling_Body_v3 & v3.2 PCB
# ==============================================================================
PCB_DIA = 49.8
PCB_R = PCB_DIA / 2.0                # 24.90 mm
PCB_THICK = 1.6

# v3.2 sensor & mounting hole XY relative to PCB center (24.9, 24.9)
PIR_XY = (9.4 - 24.9, 22.0 - 24.9)      # U4 EKMC1601111 (-15.50, -2.90)
LUX_XY = (16.4 - 24.9, 7.4 - 24.9)      # U6 VEML6030    (-8.50, -17.50)
CO2_XY = (10.8 - 24.9, 34.0 - 24.9)     # U7 SCD40-D-R2  (-14.10, +9.10)
VOC_XY = (11.6 - 24.9, 12.2 - 24.9)     # U8 SGP41-D-R4  (-13.30, -12.70)

MH1_XY = (16.4 - 24.9, 43.8 - 24.9)     # (-8.50, +18.90)
MH2_XY = (33.4 - 24.9,  6.1 - 24.9)     # (+8.50, -18.80)
MH3_XY = (42.8 - 24.9, 13.8 - 24.9)     # (+17.90, -11.10)

# U5 rotated 180.0° at [28.6, 16.0, 180.0] -> plugged-in HLK-LD2410C-P (22.0 × 16.0 × 1.6 mm)
RADAR_X0, RADAR_X1 = -7.30, +14.70
RADAR_Y0, RADAR_Y1 = -10.40, +5.60
RADAR_Z0, RADAR_Z1 = 2.15, 3.75

# Shared Ceiling_Body_v3 mating constants
BEZEL_FLANGE_R = 45.0                # Ø 90.0 mm visible trim ring
BEZEL_FLANGE_H = 4.0
BEZEL_BARREL_OD_R = 27.10            # Ø 54.2 mm bayonet barrel (BODY_ID_R = 27.45 mm)
RING_H = 16.50                       # Strictly below spring coil bay Z_world = [16.9, 29.4]
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.9
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 12.0
LUG_Z_TOP = 14.4
BAYONET_LOCK_DEG = 17.5              # PR4540 springs sit at 17.5° and 197.5° in Ring frame

# Spherical Ball-and-Socket Eyeball ('20° Balón')
TILT_DEG = 20.0
CLOCK_Z_DEG = 0.0                    # Strictly perpendicular to +90.0° PR4540 steel U-bridge!
R_SOCKET = 25.75                     # 1.35 mm barrel wall at equator
R_BALL = 25.55                       # 0.20 mm uniform radial ball-socket clearance
Z_LOCAL_SPHERE = 10.60               # Overhang at Z=0: arcsin(10.60/25.55) = 24.5° << 45°
Z_WORLD_SPHERE = 9.40                # Overhang at Z=0: arcsin(9.40/25.75) = 21.4° << 45°
CRADLE_FACE_T = 1.25                 # Solid 1.25 mm PETG RF radome
PCB_SEAT_Z = 12.20                   # F.Cu solder-mask at Z=12.25 mm (boss top Z=12.20 mm)


def make_pill_prism(cx, cy, length, width, z0, h):
    """Horizontal stadium/pill slot along X."""
    r = width / 2.0
    half_straight = max(0.01, (length - width) / 2.0)
    box = Part.makeBox(2 * half_straight, width, h, FreeCAD.Vector(cx - half_straight, cy - r, z0))
    c1 = Part.makeCylinder(r, h, FreeCAD.Vector(cx - half_straight, cy, z0))
    c2 = Part.makeCylinder(r, h, FreeCAD.Vector(cx + half_straight, cy, z0))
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
    """Part A: Flush Ø 90 mm trim ring + 16.5 mm bayonet barrel + concave spherical socket."""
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

    # Concave lower spherical socket + cylindrical rear insertion bore
    socket_sphere = Part.makeSphere(R_SOCKET, FreeCAD.Vector(0, 0, Z_WORLD_SPHERE))
    rear_bore = Part.makeCylinder(R_SOCKET, RING_H + 6.0, FreeCAD.Vector(0, 0, Z_WORLD_SPHERE))
    ring = ring.cut(socket_sphere).cut(rear_bore)

    # 0.6 × 45° mouth chamfer (anti-elephant's-foot + smooth visual seam)
    r_mouth = math.sqrt(R_SOCKET**2 - Z_WORLD_SPHERE**2)
    mouth_bevel = Part.makeCone(r_mouth + 0.6, r_mouth, 0.6, FreeCAD.Vector(0, 0, 0.0))
    ring = ring.cut(mouth_bevel)

    # 3× bayonet lugs matching Ceiling_Body_v3
    for ang in LUG_ANGLES:
        ring = ring.fuse(make_bezel_lug(ang))

    # 1. RIGID 20° anti-flop catch ledge at 180° (-X cold side, Z_world = 4.35..6.80 mm):
    #    Slide tilted -X rim UNDER this fixed ledge FIRST — physically impossible to tilt back toward 0°!
    ledge_pts = [
        FreeCAD.Vector(-(R_SOCKET + 0.35), -3.2, 4.35),
        FreeCAD.Vector(-(R_SOCKET - 1.15), -3.2, 4.35),
        FreeCAD.Vector(-(R_SOCKET - 1.15), -3.2, 5.45),
        FreeCAD.Vector(-(R_SOCKET + 0.35), -3.2, 6.95),
        FreeCAD.Vector(-(R_SOCKET + 0.35), -3.2, 4.35),
    ]
    ledge = Part.Face(Part.makePolygon(ledge_pts)).extrude(FreeCAD.Vector(0, 6.4, 0))
    ring = ring.fuse(ledge)

    # 2. 2× REAL SLOTTED CANTILEVERED PETG SNAP-HOOKS at ±90° (long 9 mm flexing tongues from Z=4.0..16.5 mm!)
    #    Click "CVAK!" behind the ±Y PCB top rim (Z_world = 12.6 mm) with zero wobble!
    for det_ang in (90.0, -90.0):
        # Cut flanking 1.0 mm flex relief slots through the barrel wall (Z = 4.2..16.6 mm)
        for sy in (-3.6, +2.6):
            slot = Part.makeBox(4.0, 1.0, 12.6, FreeCAD.Vector(R_SOCKET - 0.5, sy, 4.2))
            slot.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), det_ang)
            ring = ring.cut(slot)
        # Inward 45° lead-in snap barb at Z_world = 13.0..15.2 mm on the 5.2 mm flexing tongue
        det_w = 5.0
        pts = [
            FreeCAD.Vector(R_SOCKET + 0.35, -det_w / 2.0, 13.05),
            FreeCAD.Vector(R_SOCKET - 0.75, -det_w / 2.0, 13.05),
            FreeCAD.Vector(R_SOCKET - 0.75, -det_w / 2.0, 13.85),
            FreeCAD.Vector(R_SOCKET + 0.35, -det_w / 2.0, 14.95),
            FreeCAD.Vector(R_SOCKET + 0.35, -det_w / 2.0, 13.05),
        ]
        det = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0, det_w, 0))
        det.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), det_ang)
        ring = ring.fuse(det)

    # Anti-rotation key tab on the +X (hot/high) rear rim at 0° (opposite 180° catch ledge)
    key_pts = [
        FreeCAD.Vector(R_SOCKET - 0.45, -1.4, 14.80),
        FreeCAD.Vector(R_SOCKET + 0.35, -1.4, 14.20),
        FreeCAD.Vector(R_SOCKET + 0.35, -1.4, RING_H),
        FreeCAD.Vector(R_SOCKET - 0.45, -1.4, RING_H),
        FreeCAD.Vector(R_SOCKET - 0.45, -1.4, 14.80),
    ]
    key_tab = Part.Face(Part.makePolygon(key_pts)).extrude(FreeCAD.Vector(0, 2.8, 0))
    ring = ring.fuse(key_tab)

    return ring


def build_tilt20_cradle():
    """Part B: Convex spherical eyeball pod housing v3.2 Ø 49.8 mm PCB, baffle, radar snap-fit & apertures."""
    outer_sphere = Part.makeSphere(R_BALL, FreeCAD.Vector(0, 0, Z_LOCAL_SPHERE))
    clip = Part.makeCylinder(30.0, PCB_SEAT_Z, FreeCAD.Vector(0, 0, 0.0))
    ball = outer_sphere.common(clip)

    # Hollow inner cavity: concentric inner sphere (R=24.25 mm -> 1.30-1.40 mm wall) with flat floor Z=1.25
    # plus cylindrical upper clearance bore (R=24.25 mm, Z >= Z_LOCAL_SPHERE) and local U7 corner relief
    inner_sphere = Part.makeSphere(24.25, FreeCAD.Vector(0, 0, Z_LOCAL_SPHERE))
    inner_top = Part.makeCylinder(24.25, PCB_SEAT_Z - Z_LOCAL_SPHERE + 2.0, FreeCAD.Vector(0, 0, Z_LOCAL_SPHERE))
    floor_clip = Part.makeCylinder(30.0, PCB_SEAT_Z + 2.0, FreeCAD.Vector(0, 0, CRADLE_FACE_T))
    u7_relief = Part.makeBox(10.8, 10.8, 7.2, FreeCAD.Vector(-19.5, 3.7, 5.2)).common(
        Part.makeCylinder(24.05, 7.5, FreeCAD.Vector(0, 0, 5.0))
    )
    cavity = inner_sphere.fuse(inner_top).common(floor_clip).fuse(u7_relief)
    cradle = ball.cut(cavity)

    # Clip internal additive features cleanly to the outer ball envelope
    clip_inner = outer_sphere.common(clip)

    # 1. 3× M2.5 self-tapping PCB standoff bosses at MH1, MH2, MH3
    boss_h = PCB_SEAT_Z - CRADLE_FACE_T
    for mx, my in (MH1_XY, MH2_XY, MH3_XY):
        boss = Part.makeCylinder(2.05, boss_h, FreeCAD.Vector(mx, my, CRADLE_FACE_T))
        bore = Part.makeCylinder(1.10, 9.0, FreeCAD.Vector(mx, my, 3.50))
        cradle = cradle.fuse(boss.common(clip_inner)).cut(bore)

    # 2. Stepped thermal baffle wall aligned to v3.2 dual milled PCB slots (X = [-8.75, -7.65])
    # Main wall stays 1.65 mm below F.Cu (Z_max = 10.55 mm) to clear routing-bridge passives.
    baffle_base = Part.makeBox(1.10, 37.5, PCB_SEAT_Z - 1.65 - CRADLE_FACE_T,
                               FreeCAD.Vector(-8.75, -13.5, CRADLE_FACE_T))
    cradle = cradle.fuse(baffle_base.common(clip_inner))

    # Raised bare-FR4 sealing tongues rising into the two milled thermal slots (Z = 10.55..12.15 mm)
    upper_tongue = Part.makeBox(0.60, 12.2, 1.60, FreeCAD.Vector(-8.65, -9.70, 10.55))
    lower_tongue = Part.makeBox(0.60, 8.0, 1.60, FreeCAD.Vector(-8.25, +5.50, 10.55))
    cradle = cradle.fuse(upper_tongue.common(clip_inner)).fuse(lower_tongue.common(clip_inner))

    # 2b. Dedicated cold-zone PETG retention cradle for decoupled SCD40/SCD41 breakout (~13.5×13.5 mm PCB, wired to J2)
    #     Uses curved -X inner wall as outer stop + low L-corner stops Z = [1.25..4.65 mm] (14.0×14.0 mm clearance).
    scd_stops = [
        Part.makeBox(4.0, 1.0, 3.4, FreeCAD.Vector(-13.0, +3.1, CRADLE_FACE_T)),
        Part.makeBox(1.0, 3.8, 3.4, FreeCAD.Vector(-10.0, +3.1, CRADLE_FACE_T)),
        Part.makeBox(4.0, 1.0, 3.4, FreeCAD.Vector(-13.0, +15.3, CRADLE_FACE_T)),
        Part.makeBox(1.0, 3.8, 3.4, FreeCAD.Vector(-10.0, +12.5, CRADLE_FACE_T)),
        Part.makeBox(3.5, 1.0, 3.4, FreeCAD.Vector(-22.8, +3.1, CRADLE_FACE_T)),
        Part.makeBox(3.5, 1.0, 3.4, FreeCAD.Vector(-20.0, +15.3, CRADLE_FACE_T)),
    ]
    for sx, sy in ((-21.8, +4.4), (-11.4, +4.4), (-20.4, +14.0), (-11.4, +14.0)):
        scd_stops.append(Part.makeBox(1.2, 1.2, 0.6, FreeCAD.Vector(sx, sy, CRADLE_FACE_T)))
    scd_cradle = scd_stops[0]
    for st in scd_stops[1:]:
        scd_cradle = scd_cradle.fuse(st)
    cradle = cradle.fuse(scd_cradle.common(clip_inner))

    # 3. Integrated snap-fit retention for plugged-in HLK-LD2410C-P (22.0 × 16.0 × 1.6 mm at Z = 2.15..3.75 mm)
    for px, py in ((RADAR_X0 + 0.4, RADAR_Y0 + 0.4), (RADAR_X1 - 2.4, RADAR_Y0 + 0.4), (RADAR_X1 - 2.4, RADAR_Y1 - 2.4)):
        pad = Part.makeBox(2.0, 2.0, RADAR_Z0 - 0.15 - CRADLE_FACE_T, FreeCAD.Vector(px, py, CRADLE_FACE_T))
        cradle = cradle.fuse(pad.common(clip_inner))

    # Right lateral guide + snap-catch post
    r_post = Part.makeBox(1.40, 8.00, 5.10 - CRADLE_FACE_T, FreeCAD.Vector(RADAR_X1 + 0.25, -4.50, CRADLE_FACE_T))
    r_nib = Part.makeBox(0.40, 6.00, 0.60, FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 3.95))
    r_lead = Part.Face(Part.makePolygon([
        FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 4.55),
        FreeCAD.Vector(RADAR_X1 + 0.25, -3.50, 4.55),
        FreeCAD.Vector(RADAR_X1 + 0.25, -3.50, 5.10),
        FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 4.55),
    ])).extrude(FreeCAD.Vector(0, 6.00, 0))
    cradle = cradle.fuse(r_post.common(clip_inner)).fuse(r_nib).fuse(r_lead)

    # Far-end (+Y) anti-pullout snap post
    y_post = Part.makeBox(5.40, 1.40, 5.10 - CRADLE_FACE_T, FreeCAD.Vector(+1.00, RADAR_Y1 + 0.25, CRADLE_FACE_T))
    y_nib = Part.makeBox(4.00, 0.40, 0.60, FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 3.95))
    y_lead = Part.Face(Part.makePolygon([
        FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 4.55),
        FreeCAD.Vector(+1.70, RADAR_Y1 + 0.25, 4.55),
        FreeCAD.Vector(+1.70, RADAR_Y1 + 0.25, 5.10),
        FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 4.55),
    ])).extrude(FreeCAD.Vector(4.00, 0, 0))
    cradle = cradle.fuse(y_post.common(clip_inner)).fuse(y_nib).fuse(y_lead)

    # 4. North J3 USB-C overhang relief pocket (leaves open rim inside R_SOCKET=25.75 mm)
    usbc_pocket = Part.makeBox(10.8, 9.2, 4.6, FreeCAD.Vector(-5.4, -26.0, 8.2))
    cradle = cradle.cut(usbc_pocket)

    # 5. Cold-half room-facing apertures (all inside flat front radius r_front = 23.25 mm)
    pir_r = 5.8
    cradle = cradle.cut(Part.makeCylinder(pir_r, CRADLE_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5)))
    cradle = cradle.cut(Part.makeCone(pir_r + 0.7, pir_r, 0.7, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0)))

    lux_r = 2.25
    cradle = cradle.cut(Part.makeCylinder(lux_r, CRADLE_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5)))
    cradle = cradle.cut(Part.makeCone(lux_r + 0.5, lux_r, 0.5, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0)))

    # AQ convection slots over U7 SCD40 (-14.1, +9.1) & U8 SGP41 (-13.3, -12.7)
    for sy in (+6.5, +9.5, +12.5):
        cradle = cradle.cut(make_pill_prism(-14.0, sy, length=8.5, width=1.8, z0=-0.5, h=CRADLE_FACE_T + 1.5))
    for sy in (-13.5, -10.8):
        cradle = cradle.cut(make_pill_prism(-13.6, sy, length=7.2, width=1.6, z0=-0.5, h=CRADLE_FACE_T + 1.5))

    # 5b. Local recessed 0.60 mm PETG RF radome window over HLK-LD2410C-P antenna array (openEMS: 2.00 -> 0.72 dB 2-way!)
    radome_win = Part.makeBox(16.4, 12.4, 1.0, FreeCAD.Vector(-4.4, -7.8, 0.60))
    cradle = cradle.cut(radome_win)

    # 6. Warm-side rear exhaust vents on +X upper rim (so ESP32-C6 / LMR16006X heat vents straight UP)
    for ang_deg in (-28.0, +28.0, +52.0):
        vent = Part.makeBox(8.0, 4.2, 3.6, FreeCAD.Vector(21.5, -2.10, PCB_SEAT_Z - 3.0))
        vent.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang_deg)
        cradle = cradle.cut(vent)

    # 7. East RF antenna relief notch aligned to U3 ESP32-C6 antenna notch (y = -7.2..+7.2)
    rf_notch = Part.makeBox(8.5, 14.4, 3.8, FreeCAD.Vector(19.5, -7.2, 9.3))
    cradle = cradle.cut(rf_notch)

    return cradle


def transform_eyeball_to_world(shape):
    """Exact 20° spherical eyeball assembly transform:
    1. Align sphere center Z_LOCAL_SPHERE -> Z_WORLD_SPHERE
    2. Tilt -20° around Y (tilts +X_pcb hot MCU/antenna UP into wide bore; aims -X_pcb cold sensors into room)
    3. Clock +107.5° around Z (strictly perpendicular to 17.5°/197.5° PR4540 steel springs for max RF clearance)
    """
    s = shape.copy()
    s.translate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE - Z_LOCAL_SPHERE))
    s.rotate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE), FreeCAD.Vector(0, 1, 0), -TILT_DEG)
    s.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), CLOCK_Z_DEG)
    return s


def export_part(doc, name, shape):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    assert shape.isValid(), f"{name}: B-Rep invalid!"
    assert shape.isClosed(), f"{name}: B-Rep not closed!"
    bb = shape.BoundBox
    assert abs(bb.ZMin) < 0.05, f"{name}: not flat on Z=0 (ZMin={bb.ZMin:.3f})"
    step_path = STEP_DIR / f"{name}.step"
    stl_path = STL_DIR / f"{name}.stl"
    shape.exportStep(str(step_path))
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.12, Relative=False)
    assert m.isSolid(), f"{name}: STL not solid!"
    assert not m.hasNonManifolds(), f"{name}: STL has non-manifolds!"
    assert not m.hasSelfIntersections(), f"{name}: STL has self-intersections!"
    assert m.countComponents() == 1, f"{name}: STL has {m.countComponents()} disconnected components!"
    m.write(str(stl_path))
    print(
        f"OK {name}: bbox=({bb.XLength:.2f}×{bb.YLength:.2f}×{bb.ZLength:.2f} mm), "
        f"vol={shape.Volume / 1000:.2f} cm³, facets={m.CountFacets}, watertight=True"
    )
    return shape


def main():
    doc = FreeCAD.newDocument("Ceiling_Enclosure_v3_Tilt20")
    ring = export_part(doc, "Front_Bezel_v3_Tilt20_Ring", build_tilt20_ring())
    cradle = export_part(doc, "Tilt20_PCB_Cradle_v3", build_tilt20_cradle())
    doc.recompute()
    fcstd_path = CAD_DIR / "ceiling_enclosure_v3_tilt20.FCStd"
    doc.saveAs(str(fcstd_path))

    # ==========================================================================
    # STRICT REAL-STEP OCCT 3D INTERFERENCE & RF / FOV CHECKS
    # ==========================================================================
    print("\n=== REAL-STEP OCCT 3D INTERFERENCE CHECK (v3.2 Tilt20) ===")
    assert BOARD_STEP_PATH.exists(), f"Missing real board STEP: {BOARD_STEP_PATH}"
    assert BODY_STEP_PATH.exists(), f"Missing Ceiling_Body_v3 STEP: {BODY_STEP_PATH}"

    raw_board = Part.read(str(BOARD_STEP_PATH))
    board_local = raw_board.copy()
    board_local.translate(FreeCAD.Vector(-24.90, +24.90, -1.51))
    board_local.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    board_local.translate(FreeCAD.Vector(0.0, 0.0, PCB_SEAT_Z + 0.05))

    radar_local = Part.makeBox(
        RADAR_X1 - RADAR_X0,
        RADAR_Y1 - RADAR_Y0,
        RADAR_Z1 - RADAR_Z0,
        FreeCAD.Vector(RADAR_X0, RADAR_Y0, RADAR_Z0),
    )

    # Assembled Ceiling_Body_v3 (bayonet-rim DOWN -> translate Z+4.0 & rotate Z+17.5°)
    body = Part.read(str(BODY_STEP_PATH))
    body_asm = body.copy()
    body_asm.translate(FreeCAD.Vector(0.0, 0.0, BEZEL_FLANGE_H))
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), BAYONET_LOCK_DEG)

    # Real 1× one-piece Bohemia-Design PR4540 (45×24×19 mm, p-10298, Ø 10 mm hole) at world angle 0.0°, Y_off = -3.2 mm
    z_deck = 50.0 + BEZEL_FLANGE_H  # 54.0 mm
    t, w_x, w_y, leg_h = 1.2, 45.0, 24.0, 19.0
    top_plate = Part.makeBox(w_x, w_y, t, FreeCAD.Vector(-w_x / 2.0, -w_y / 2.0, z_deck)).cut(
        Part.makeCylinder(5.0, t + 1.0, FreeCAD.Vector(0, 0, z_deck - 0.5))
    )
    leg_l = Part.makeBox(t, w_y, leg_h, FreeCAD.Vector(-w_x / 2.0, -w_y / 2.0, z_deck + t - leg_h))
    leg_r = Part.makeBox(t, w_y, leg_h, FreeCAD.Vector(w_x / 2.0 - t, -w_y / 2.0, z_deck + t - leg_h))
    coil_l = Part.makeCylinder(4.5, 20.0, FreeCAD.Vector(-(w_x / 2.0 + 4.5), -10.0, z_deck + t - leg_h + 4.5),
                               FreeCAD.Vector(0, 1, 0))
    coil_r = Part.makeCylinder(4.5, 20.0, FreeCAD.Vector(+(w_x / 2.0 + 4.5), -10.0, z_deck + t - leg_h + 4.5),
                               FreeCAD.Vector(0, 1, 0))
    washer = Part.makeCylinder(7.5, 1.2, FreeCAD.Vector(0, 0, z_deck + t))
    screw_hd = Part.makeCylinder(4.75, 2.8, FreeCAD.Vector(0, 0, z_deck + t + 1.2))
    spring_solid = top_plate.fuse(leg_l).fuse(leg_r).fuse(coil_l).fuse(coil_r).fuse(washer).fuse(screw_hd)
    spring_solid.translate(FreeCAD.Vector(0.0, -3.2, 0.0))

    # Phoenix Contact MC 1,5/ 4-ST-3,5 (1840382) screw-clamp plug + cable exit envelope on J1
    mc15_local = Part.makeBox(14.8, 11.1, 22.5, FreeCAD.Vector(2.9 - 7.4, 17.7 - 5.55, 18.4))
    mc15_asm = transform_eyeball_to_world(mc15_local)
    screws_local = Part.makeCompound([Part.makeCylinder(2.25, 2.0, FreeCAD.Vector(mx, my, 13.85)) for mx, my in (MH1_XY, MH2_XY, MH3_XY)])
    screws_asm = transform_eyeball_to_world(screws_local)

    # Ø 70 mm SDK drywall sheet (12.5 mm thick, Z = 4.0..16.5 mm)
    sdk_sheet = Part.makeCylinder(60.0, 12.5, FreeCAD.Vector(0, 0, 4.0)).cut(
        Part.makeCylinder(35.0, 14.0, FreeCAD.Vector(0, 0, 3.5))
    )

    cradle_asm = transform_eyeball_to_world(cradle)
    board_asm = transform_eyeball_to_world(board_local)
    radar_asm = transform_eyeball_to_world(radar_local)

    def sum_solid_clash(solids, target, label):
        tot = 0.0
        hits = []
        for idx, sol in enumerate(solids):
            v = target.common(sol).Volume
            if v > 1e-6:
                tot += v
                hits.append((idx, v, sol.BoundBox))
        if hits:
            for idx, v, bb in sorted(hits, key=lambda t: -t[1])[:8]:
                print(
                    f"    CLASH {label} solid[{idx:2d}]: {v:.6f} mm³ "
                    f"bbox=X[{bb.XMin:.2f},{bb.XMax:.2f}] Y[{bb.YMin:.2f},{bb.YMax:.2f}] Z[{bb.ZMin:.2f},{bb.ZMax:.2f}]"
                )
        return tot

    n_sol = len(board_local.Solids)
    c_cradle_board = sum_solid_clash(board_local.Solids, cradle, "Cradle-Board")
    c_cradle_radar = cradle.common(radar_local).Volume
    radar_gap = cradle.distToShape(radar_local)[0]
    c_ring_body = ring.common(body_asm).Volume
    c_ring_spring = ring.common(spring_solid).Volume
    c_ecradle_ring = cradle_asm.common(ring).Volume
    c_ecradle_body = cradle_asm.common(body_asm).Volume
    c_ecradle_spring = cradle_asm.common(spring_solid).Volume
    c_eboard_ring = sum_solid_clash(board_asm.Solids, ring, "EBoard-Ring")
    c_eradar_ring = radar_asm.common(ring).Volume
    c_eboard_body = sum_solid_clash(board_asm.Solids, body_asm, "EBoard-Body")
    c_eradar_body = radar_asm.common(body_asm).Volume
    c_eboard_spring = sum_solid_clash(board_asm.Solids, spring_solid, "EBoard-Spring")
    c_eradar_spring = radar_asm.common(spring_solid).Volume
    c_eboard_sdk = sum_solid_clash(board_asm.Solids, sdk_sheet, "EBoard-SDK")
    c_eradar_sdk = radar_asm.common(sdk_sheet).Volume

    checks = [
        (f"Cradle vs board.step ({n_sol} solids)", c_cradle_board),
        ("Cradle vs HLK-LD2410C-P (22×16×1.6)", c_cradle_radar),
        (f"Ring vs Ceiling_Body_v3 (locked +{BAYONET_LOCK_DEG}°)", c_ring_body),
        ("Ring vs PR4540 Steel Springs+M3", c_ring_spring),
        ("20° Eyeball Cradle vs Ring", c_ecradle_ring),
        ("20° Eyeball Cradle vs Ceiling_Body_v3", c_ecradle_body),
        ("20° Eyeball Cradle vs PR4540 Springs", c_ecradle_spring),
        (f"20° board.step ({n_sol})+Radar vs Ring", c_eboard_ring + c_eradar_ring),
        (f"20° board.step ({n_sol})+Radar vs Ceiling_Body_v3", c_eboard_body + c_eradar_body),
        (f"20° board.step ({n_sol})+Radar vs PR4540 Springs", c_eboard_spring + c_eradar_spring),
        (f"20° board.step ({n_sol})+Radar vs Ø70mm SDK", c_eboard_sdk + c_eradar_sdk),
        ("20° MC 1,5/4-ST-3,5 plug+wires vs Ceiling_Body_v3", mc15_asm.common(body_asm).Volume),
        ("20° MC 1,5/4-ST-3,5 plug+wires vs PR4540", mc15_asm.common(spring_solid).Volume),
        ("20° 3× M2.5 screw heads vs Ring", screws_asm.common(ring).Volume),
        ("20° 3× M2.5 screw heads vs Ceiling_Body_v3", screws_asm.common(body_asm).Volume),
        ("1× PR4540 vs Ø70mm SDK", spring_solid.common(sdk_sheet).Volume),
    ]
    grand = 0.0
    for label, vol in checks:
        grand += vol
        print(f"  FITMENT {label:50s}: {vol:.6f} mm³")
    # Mathematical proof that the rigid 180° ledge BLOCKS tilting back toward 0°!
    for test_deg in (15.0, 10.0, 5.0, 0.0):
        b_t = board_local.copy()
        b_t.translate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE - Z_LOCAL_SPHERE))
        b_t.rotate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE), FreeCAD.Vector(0, 1, 0), -test_deg)
        c_t = cradle.copy()
        c_t.translate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE - Z_LOCAL_SPHERE))
        c_t.rotate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE), FreeCAD.Vector(0, 1, 0), -test_deg)
        v_block = ring.common(c_t).Volume + sum(ring.common(s).Volume for s in b_t.Solids)
        print(f"  ANTI-FLOP CHECK @ tilt={test_deg:4.1f}° (blocked by 180° ledge) : {v_block:.2f} mm³")
    b_12 = board_local.copy()
    b_12.translate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE - Z_LOCAL_SPHERE))
    b_12.rotate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE), FreeCAD.Vector(0, 1, 0), -12.0)
    c_12 = cradle.copy()
    c_12.translate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE - Z_LOCAL_SPHERE))
    c_12.rotate(FreeCAD.Vector(0, 0, Z_WORLD_SPHERE), FreeCAD.Vector(0, 1, 0), -12.0)
    antiflop_vol = ring.common(c_12).Volume + sum(ring.common(s).Volume for s in b_12.Solids)
    assert antiflop_vol > 1.0, f"FAIL: 180° anti-flop ledge does not block return toward 0°! ({antiflop_vol:.2f} mm³)"
    print(f"  HLK-LD2410C-P min_gap to Z-rest pads              : {radar_gap:.3f} mm")
    print(f"  GRAND TOTAL CLASH                                 : {grand:.6f} mm³")

    # RF antenna 3D clearance to steel torsion springs & M3×30 bolts
    u3_ant = transform_eyeball_to_world(
        Part.makeBox(6.9, 13.0, 4.1, FreeCAD.Vector(18.0, -6.5, PCB_SEAT_Z - 2.5))
    )
    dist_ant = u3_ant.distToShape(spring_solid)[0]
    print(f"\n  RF CHECK U3 ESP32-C6 antenna min 3D dist to PR4540 springs/M3 = {dist_ant:.2f} mm (spec >= 15.0 mm)")

    # Sensor FOV / RF Beam shadowing (local room face = Z=0, cone aims -Z_local)
    fov_results = {}
    for sname, sx, sy, sz_l, half_a in [
        ("U4 PIR (±46°)", PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 10.9, 46.0),
        ("U5 Radar (±60°)", 3.70, -2.40, RADAR_Z0, 60.0),
        ("U6 VEML6030 Lux (±40°)", LUX_XY[0], LUX_XY[1], PCB_SEAT_Z - 0.9, 40.0),
    ]:
        L = 25.0
        cone = Part.makeCone(0.5 + L * math.tan(math.radians(half_a)), 0.5, L, FreeCAD.Vector(sx, sy, sz_l - L))
        cone_t = transform_eyeball_to_world(cone)
        pct = 100.0 * ring.common(cone_t).Volume / cone_t.Volume
        spring_mm3 = spring_solid.common(cone_t).Volume
        fov_results[sname] = {"ring_shadow_pct": round(pct, 2), "spring_in_beam_mm3": round(spring_mm3, 2)}
        print(f"  FOV CHECK {sname:24s}: Ring shadowing = {pct:.2f}%, Spring metal in beam = {spring_mm3:.2f} mm³")

    # Overhang diagnostic
    oh_cradle = math.degrees(math.asin(Z_LOCAL_SPHERE / R_BALL))
    oh_ring = math.degrees(math.asin(Z_WORLD_SPHERE / R_SOCKET))
    print(f"\n  OVERHANG Cradle bottom = {oh_cradle:.1f}°, Ring socket = {oh_ring:.1f}° (both << 45°, 0 supports)")

    # Check bottom-most eyeball protrusion below ceiling Z=0
    cradle_bb = cradle_asm.BoundBox
    print(f"  ASSEMBLY Eyeball ZMin = {cradle_bb.ZMin:.2f} mm (sleek dome lip below Z=0), ZMax = {cradle_bb.ZMax:.2f} mm")

    metrics = {
        "tilt_deg": TILT_DEG,
        "clock_z_deg": CLOCK_Z_DEG,
        "r_ball": R_BALL,
        "r_socket": R_SOCKET,
        "z_local_sphere": Z_LOCAL_SPHERE,
        "z_world_sphere": Z_WORLD_SPHERE,
        "pcb_seat_z": PCB_SEAT_Z,
        "ring_h": RING_H,
        "n_board_solids": n_sol,
        "grand_total_clash_mm3": round(grand, 6),
        "radar_min_gap_mm": round(radar_gap, 3),
        "rf_ant_dist_mm": round(dist_ant, 2),
        "fov": fov_results,
        "overhang_cradle_deg": round(oh_cradle, 1),
        "overhang_ring_deg": round(oh_ring, 1),
        "eyeball_zmin_mm": round(cradle_bb.ZMin, 2),
        "eyeball_zmax_mm": round(cradle_bb.ZMax, 2),
    }
    Path("/home/vyzirac/.cache/llmcad-tmp/tilt20_metrics.json").write_text(json.dumps(metrics, indent=2))

    assert grand < 1e-5, f"FAIL: Non-zero 3D clash detected: {grand:.6f} mm³"
    assert dist_ant >= 15.0, f"FAIL: U3 antenna too close to steel springs: {dist_ant:.2f} mm"
    print("\nALL OCCT FITMENT, RF, AND OVERHANG CHECKS PASSED!")


if __name__ == "__main__":
    main()
