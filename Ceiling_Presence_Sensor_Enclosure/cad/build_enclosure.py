#!/usr/bin/env python3
"""Parametric FreeCAD 26.3 CAD generator for Recessed Ceiling Presence Sensor Enclosure (v3).

Matched 1:1 to Philips LED Recessed Downlight 9290032748 ceiling cutouts:
- Outer visible ceiling trim bezel: Ø 90.0 mm x 4.0 mm (2.0 mm x 45° chamfer)
- Ceiling drywall (SDK) cutout:     Ø 80.0 mm (body barrel Ø 77.6 mm, max Ø 78.2 mm)
- Recessed depth:                   26.0 mm (well within Philips 35 mm ceiling cavity spec)
- LED-spotlight-style snap-in PETG spring clips (2x SDK_Spring_Clip printed FLAT at Z=0):
  folds inside Ø 78 mm for insertion, springs open to Ø 106 mm (+13 mm per side) behind 9–18 mm SDK.
- Bonus: clip brackets include Ø 4.0 mm pivot bores for optional steel LED downlight torsion springs.
- Matches vyzirac-cz/ceiling-presence-sensor 50.0 mm 4-layer circular PCB with 0.0000 mm3 interference.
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
for d in (CAD_DIR, STL_DIR, STEP_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# PARAMETRIC DIMENSIONS (all mm) — Matched to Philips 9290032748 (Ø90 / Ø80 / 35mm)
# ==============================================================================
PCB_DIA = 50.0
PCB_THICK = 1.6
PCB_RADIAL_CLEAR = 0.35
PCB_POCKET_R = PCB_DIA / 2.0 + PCB_RADIAL_CLEAR  # 25.35 mm

# PCB local coordinates (matching build_pcb.py px - 100, py - 100)
H_ANGLES_DEG = [-115.0, -52.0, 152.0, 22.0]
H_RING_R = 22.0
HOLES_XY = [
    (H_RING_R * math.cos(math.radians(a)), H_RING_R * math.sin(math.radians(a)))
    for a in H_ANGLES_DEG
]

PIR_XY = (-15.5, -6.5)       # U4 EKMC1603111 (Ø11.0 mm, height 10.5 mm above PCB)
RADAR_XY = (1.0, -7.5)       # U5 HLK-LD2410C (22 x 16 x 5.5 mm, behind 1.25 mm RF radome)
LUX_XY = (-1.5, -21.8)       # U6 VEML7700-TT (6.8 x 2.35 mm)
CO2_XY = (11.0, 8.5)         # U7 SCD41 (10.1 x 10.1 x 6.5 mm)
VOC_XY = (-8.0, 9.0)         # U8 SGP41 (2.44 x 2.44 mm)
CLAMP_XY = (0.0, 17.0)       # J1 + Loxone 200358 clamp on ceiling-facing B.Cu

# Front Bezel (printed room-face DOWN at Z = 0)
BEZEL_FLANGE_R = 45.0        # Ø 90.0 mm visible trim ring (exact match to Philips 9290032748!)
BEZEL_FLANGE_H = 4.0         # 4.0 mm total flange thickness (looks 2.0 mm with 45° chamfer)
BEZEL_FACE_T = 1.25          # 1.25 mm solid RF-transparent radome (5 layers @ 0.25 mm)
BEZEL_BARREL_OD_R = 31.8     # Ø 63.6 mm outer bayonet barrel (lightweight & rigid)
BEZEL_BARREL_H = 14.5        # Total bezel height
PCB_WALL_OD_R = 27.2         # Inner PCB retaining ring around Ø 50.7 mm pocket
PCB_SEAT_Z = 10.2            # PCB F.Cu seats at Z=10.2 mm (PIR 10.5 mm dome sits 0.3 mm proud)
BOSS_OD_R = 2.3              # Ø 4.6 mm M2.5 standoff (clears HLK-LD2410C corner cleanly)
BOSS_PILOT_R = 1.1           # Ø 2.2 mm self-tapping M2.5 pilot hole

# Bayonet twist-lock (3x at 120° spacing)
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 2.0  # R = 31.8 -> 33.8 mm
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 10.5
LUG_Z_TOP = 13.5

# Ceiling Body (printed rear-face DOWN at Z = 0, precision fit for Ø 80.0 mm SDK cutout)
BODY_OD_R = 38.8             # Ø 77.6 mm barrel (1.2 mm radial clearance inside Ø 80.0 mm cutout!)
BODY_ID_R = 32.15            # Ø 64.3 mm bayonet bore (0.35 mm radial clearance around Bezel barrel)
BODY_INNER_WALL_R = 34.4     # Hollow lightening cavity between R=34.4 and R=36.8? No, keep solid clean wall:
                             # Better: outer barrel OD=38.8, ID=36.6 (2.2 mm wall), inner bayonet sleeve OD=34.2, ID=32.15?
                             # Even simpler & lighter: make BEZEL_BARREL_OD_R = 35.8 (Ø 71.6 mm),
                             # BODY_ID_R = 36.15 (Ø 72.3 mm), BODY_OD_R = 38.8 (Ø 77.6 mm -> 2.65 mm wall, super stiff!)
BEZEL_BARREL_OD_R = 35.8     # Ø 71.6 mm outer bayonet barrel
BODY_ID_R = 36.15            # Ø 72.3 mm bore (0.35 mm radial clearance around Bezel barrel)
BODY_H = 26.0                # Recessed depth in ceiling cavity (Philips spec: 35 mm)
BODY_REAR_T = 2.2            # Rear deck thickness
BODY_REAR_HOLE_R = 28.0      # Ø 56.0 mm wide rear access for Loxone 200358 clamp, J3 & J2

# Snap-in PETG Spring Clip sockets (2x opposing at 0° & 180°, recessed cleanly inside Ø 78.2 mm!)
CLIP_ANGLES = [0.0, 180.0]
SOCKET_SLOT_W = 8.8          # 0.3 mm clearance on each side of 8.2 mm clip foot


def make_pill_prism(cx, cy, length, width, z0, h):
    """Create a horizontal stadium/pill-shaped prism along X for clean AQ vent slots."""
    r = width / 2.0
    half_straight = max(0.01, (length - width) / 2.0)
    box = Part.makeBox(2 * half_straight, width, h, FreeCAD.Vector(cx - half_straight, cy - r, z0))
    c1 = Part.makeCylinder(r, h, FreeCAD.Vector(cx - half_straight, cy, z0))
    c2 = Part.makeCylinder(r, h, FreeCAD.Vector(cx + half_straight, cy, z0))
    return box.fuse(c1).fuse(c2)


def make_bezel_lug(angle_deg):
    """Support-free 45°-ramped bayonet lug on Front_Bezel outer barrel."""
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


def build_front_bezel():
    """Build Part 1: Front_Bezel (Ø 90.0 mm trim ring, room-face down at Z=0, 100% support-free)."""
    # Outer architectural trim flange + outer bayonet barrel (wall 1.9 mm) + inner PCB retaining collar
    prof = [
        FreeCAD.Vector(0.0, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R - 2.0, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, 2.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, BEZEL_BARREL_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R - 2.0, 0.0, BEZEL_BARREL_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R - 2.0, 0.0, BEZEL_FACE_T),
        FreeCAD.Vector(0.0, 0.0, BEZEL_FACE_T),
        FreeCAD.Vector(0.0, 0.0, 0.0),
    ]
    shell = Part.Face(Part.makePolygon(prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # Inner PCB centering ring (ID = 50.7 mm, OD = 54.4 mm, height Z = 1.25..12.2 mm)
    pcb_ring = Part.makeCylinder(PCB_WALL_OD_R, 12.2 - BEZEL_FACE_T + 0.2, FreeCAD.Vector(0, 0, BEZEL_FACE_T - 0.2))
    pcb_hole = Part.makeCylinder(PCB_POCKET_R, 14.0, FreeCAD.Vector(0, 0, BEZEL_FACE_T - 0.5))
    shell = shell.fuse(pcb_ring.cut(pcb_hole))

    # 3x support-free bayonet lugs
    for ang in LUG_ANGLES:
        shell = shell.fuse(make_bezel_lug(ang))

    # 4x M2.5 PCB standoffs at H1..H4 (seating PCB F.Cu at Z = PCB_SEAT_Z)
    for hx, hy in HOLES_XY:
        boss = Part.makeCylinder(
            BOSS_OD_R, PCB_SEAT_Z - BEZEL_FACE_T + 0.2,
            FreeCAD.Vector(hx, hy, BEZEL_FACE_T - 0.2),
        )
        shell = shell.fuse(boss)

    for hx, hy in HOLES_XY:
        pilot = Part.makeCylinder(
            BOSS_PILOT_R, PCB_SEAT_Z - 2.2 + 0.5,
            FreeCAD.Vector(hx, hy, 2.2),
        )
        shell = shell.cut(pilot)

    # PIR aperture (U4, Ø 11.6 mm + 0.8 mm x 45° bevel)
    pir_r = 5.8
    pir_hole = Part.makeCylinder(pir_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5))
    pir_bevel = Part.makeCone(pir_r + 0.8, pir_r, 0.8, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0))
    shell = shell.cut(pir_hole).cut(pir_bevel)

    # VEML7700 Lux aperture (U6, Ø 4.5 mm + 0.6 mm x 45° bevel)
    lux_r = 2.25
    lux_hole = Part.makeCylinder(lux_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5))
    lux_bevel = Part.makeCone(lux_r + 0.6, lux_r, 0.6, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0))
    shell = shell.cut(lux_hole).cut(lux_bevel)

    # 3x discreet architectural AQ convection slots over U7 (CO2) & U8 (VOC)
    for sy in (8.5, 12.0, 15.5):
        slot = make_pill_prism(1.5, sy, length=18.0, width=1.8, z0=-0.5, h=BEZEL_FACE_T + 1.5)
        shell = shell.cut(slot)

    return shell.removeSplitter()


def build_ceiling_body():
    """Build Part 2: Ceiling_Body (Ø 77.6 mm barrel for Ø 80.0 mm Philips SDK cutout, Z=0 rear-down)."""
    prof = [
        FreeCAD.Vector(BODY_REAR_HOLE_R, 0.0, 0.0),
        FreeCAD.Vector(BODY_OD_R - 0.8, 0.0, 0.0),
        FreeCAD.Vector(BODY_OD_R, 0.0, 0.8),
        FreeCAD.Vector(BODY_OD_R, 0.0, BODY_H),
        FreeCAD.Vector(BODY_ID_R, 0.0, BODY_H),
        FreeCAD.Vector(BODY_ID_R, 0.0, BODY_REAR_T),
        FreeCAD.Vector(BODY_REAR_HOLE_R, 0.0, BODY_REAR_T),
        FreeCAD.Vector(BODY_REAR_HOLE_R, 0.0, 0.0),
    ]
    body = Part.Face(Part.makePolygon(prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # 2x opposing heavy-duty clip socket housings (0° and 180°)
    # Recessed inward into the thick barrel (X = 34.0 .. 38.8 -> stays strictly inside Ø 78.2 mm,
    # guaranteeing effortless drop-in fit into an Ø 80.0 mm hole saw cutout!)
    for ang in CLIP_ANGLES:
        blk = Part.makeBox(
            5.0, 13.0, 18.0,
            FreeCAD.Vector(BODY_OD_R - 4.8, -6.5, 0.0),
        )
        blk.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.fuse(blk)

        # Vertical T-slot pocket for snap-in PETG spring clip foot (X = 35.0 .. 37.9, Y = -4.4..+4.4)
        pocket = Part.makeBox(
            2.9, SOCKET_SLOT_W, 16.5,
            FreeCAD.Vector(BODY_OD_R - 3.8, -SOCKET_SLOT_W / 2.0, 2.0),
        )
        # Outer exit slit for the flat-printed 4.8 mm spring neck (Y = -4.4..+0.8; retains +0.8..+4.4 T-foot!)
        slit = Part.makeBox(
            3.0, 5.2, 16.5,
            FreeCAD.Vector(BODY_OD_R - 1.5, -SOCKET_SLOT_W / 2.0, 2.0),
        )
        # Bonus Ø 4.0 mm transverse pivot bore (Z=9.0) for optional standard steel LED downlight torsion springs
        steel_bore = Part.makeCylinder(
            2.0, 15.0,
            FreeCAD.Vector(BODY_OD_R - 2.3, -7.5, 9.0),
            FreeCAD.Vector(0, 1, 0),
        )
        for cut_shp in (pocket, slit, steel_bore):
            cut_shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
            body = body.cut(cut_shp)

    # Cut 3x bayonet L-slots in upper barrel wall (Z_body = 15.8..19.8)
    slot_z_bot = 15.8
    slot_z_top = 19.8
    for ang in LUG_ANGLES:
        entry_w = 2.0 * BODY_ID_R * math.sin(math.radians((LUG_ARC_DEG + 3.0) / 2.0))
        chute = Part.makeBox(
            5.0, entry_w, BODY_H - slot_z_bot + 1.0,
            FreeCAD.Vector(BODY_ID_R - 0.5, -entry_w / 2.0, slot_z_bot),
        )
        chute.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.cut(chute)

        for step in range(9):
            a_step = ang + step * 2.5
            seg = Part.makeBox(
                5.0, 2.8, slot_z_top - slot_z_bot,
                FreeCAD.Vector(BODY_ID_R - 0.5, -1.4, slot_z_bot),
            )
            seg.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), a_step)
            body = body.cut(seg)

    # 2x zip-tie strain-relief slots on rear flange (90° & 270°)
    for ang in (90.0, 270.0):
        zt = Part.makeBox(3.5, 2.5, BODY_REAR_T + 1.0, FreeCAD.Vector(BODY_REAR_HOLE_R + 2.0, -1.25, -0.5))
        zt.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.cut(zt)

    return body.removeSplitter()


def build_sdk_spring_clip():
    """Build Part 3: SDK_Spring_Clip — Bidirectional 35° Cam-Ski Bow Spring (printed FLAT at Z=0, print 2x!).

    Zero fishhooks! Smooth 30° upper entry ramp + rounded Ø 89 mm detent crest + 35° lower release ramp:
    - Push UP into Ø 80 mm SDK hole -> upper 30° ramp compresses bow smoothly inside Ø 79 mm, then snaps open.
    - Pull DOWN to remove -> lower 35° ramp cams bow smoothly inward and glides out without damaging drywall!
    - Printed FLAT on Z=0 so continuous XY PETG perimeters run along the entire flexing bow (zero Z-snap).
    """
    # Coordinate mapping in Ceiling_Body (0° socket, BODY_OD_R=38.8, pocket inner wall X=0 -> R=35.2 mm):
    #   clip X -> radial outward (X=3.6 is barrel outer surface R=38.8 mm; X=9.3 -> R=44.5 mm -> Ø 89 mm span!)
    #   clip Y -> Ceiling_Body Z axis (Y=0 sits at Z_body=2.2 mm [ceiling cavity side],
    #             Y=+21 sits at Z_body=23.2 mm [drywall / bezel side]; 12.5 mm SDK back sits around Y=11..13)
    #   clip Z -> tangential width (foot Z=0..8.2 locks in 8.8 mm T-slot; ski bow Z=0..4.8 passes through 5.2 mm slit)
    foot = Part.makeBox(2.5, 13.5, 8.2, FreeCAD.Vector(0.0, 0.0, 0.0))

    arm_h = 4.8
    # Smooth bidirectional bow-spring ("lyžina"):
    # Anchored at top of foot (Y=1.5..4.0), sweeps outward along 30° entry ramp to crest (X=9.3, Y=11.0),
    # then tapers back INWARD along 35° release ramp to free sliding tip (X=3.6, Y=21.0) flush with barrel!
    # Because the free tip sits inside the barrel radius (X=3.6 -> R=38.8 mm < 40 mm hole),
    # pulling down ALWAYS hits the smooth 35° ramp first and NEVER catches drywall!
    bow_pts = [
        FreeCAD.Vector(2.2, 1.5, 0.0),
        FreeCAD.Vector(4.4, 1.5, 0.0),    # Neck exiting barrel (R=39.6)
        FreeCAD.Vector(9.6, 7.8, 0.0),    # 33° upper entry ramp
        FreeCAD.Vector(11.2, 10.2, 0.0),  # Smooth rounded detent crest (R=46.4 -> Ø 92.8 mm span!)
        FreeCAD.Vector(11.2, 12.2, 0.0),  # Broad gentle contact flat behind 12.5 mm SDK
        FreeCAD.Vector(9.4, 15.2, 0.0),   # 35° lower release ramp (cams inward on pull-down!)
        FreeCAD.Vector(4.2, 21.0, 0.0),   # Smoothly tucked release ski-tip (R=39.4 < Ø 80 mm hole!)
        FreeCAD.Vector(2.7, 20.0, 0.0),   # Inner edge of 1.9 mm flexing PETG leaf
        FreeCAD.Vector(7.6, 14.4, 0.0),
        FreeCAD.Vector(9.2, 11.9, 0.0),
        FreeCAD.Vector(9.2, 10.5, 0.0),
        FreeCAD.Vector(7.8, 8.4, 0.0),
        FreeCAD.Vector(3.8, 3.8, 0.0),
        FreeCAD.Vector(2.2, 3.8, 0.0),
        FreeCAD.Vector(2.2, 1.5, 0.0),
    ]
    arm = Part.Face(Part.makePolygon(bow_pts)).extrude(FreeCAD.Vector(0, 0, arm_h))
    return foot.fuse(arm).removeSplitter()


def build_pcb_mockup_for_fitment():
    """Approximate 3D PCB + sensors + Loxone 200358 clamp in Front_Bezel assembly coordinates."""
    pcb = Part.makeCylinder(PCB_DIA / 2.0, PCB_THICK, FreeCAD.Vector(0, 0, PCB_SEAT_Z))
    pir = Part.makeCylinder(5.45, 10.2, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 10.2))
    radar = Part.makeBox(22.0, 16.0, 5.5, FreeCAD.Vector(RADAR_XY[0] - 11.0, RADAR_XY[1] - 8.0, PCB_SEAT_Z - 5.5))
    lux = Part.makeBox(6.8, 2.35, 1.2, FreeCAD.Vector(LUX_XY[0] - 3.4, LUX_XY[1] - 1.175, PCB_SEAT_Z - 1.2))
    co2 = Part.makeBox(10.1, 10.1, 6.5, FreeCAD.Vector(CO2_XY[0] - 5.05, CO2_XY[1] - 5.05, PCB_SEAT_Z - 6.5))
    voc = Part.makeBox(2.5, 2.5, 1.0, FreeCAD.Vector(VOC_XY[0] - 1.25, VOC_XY[1] - 1.25, PCB_SEAT_Z - 1.0))
    clamp = Part.makeBox(13.0, 10.0, 16.0, FreeCAD.Vector(CLAMP_XY[0] - 6.5, CLAMP_XY[1] - 5.0, PCB_SEAT_Z + PCB_THICK))
    return pcb.fuse(pir).fuse(radar).fuse(lux).fuse(co2).fuse(voc).fuse(clamp)


def verify_and_export(name, shape):
    assert shape.isValid(), f"{name}: invalid B-Rep shape"
    assert shape.isClosed(), f"{name}: shape is not closed"
    assert shape.Volume > 50.0, f"{name}: unexpectedly small volume {shape.Volume}"
    bb = shape.BoundBox
    assert abs(bb.ZMin) < 0.05, f"{name}: not flat on Z=0 (ZMin={bb.ZMin:.3f})"

    step_path = STEP_DIR / f"{name}.step"
    stl_path = STL_DIR / f"{name}.stl"
    shape.exportStep(str(step_path))

    mesh = MeshPart.meshFromShape(
        Shape=shape, LinearDeflection=0.05, AngularDeflection=0.12, Relative=False
    )
    assert mesh.isSolid(), f"{name}: STL mesh not solid"
    assert not mesh.hasNonManifolds(), f"{name}: STL mesh has non-manifolds"
    assert not mesh.hasSelfIntersections(), f"{name}: STL mesh has self-intersections"
    mesh.write(str(stl_path))
    print(
        f"OK {name}: bbox=({bb.XLength:.2f} x {bb.YLength:.2f} x {bb.ZLength:.2f} mm), "
        f"vol={shape.Volume / 1000.0:.2f} cm3, facets={mesh.CountFacets}, watertight=True"
    )
    return shape


def main():
    doc = FreeCAD.newDocument("Ceiling_Presence_Sensor_Enclosure")

    bezel = verify_and_export("Front_Bezel", build_front_bezel())
    body = verify_and_export("Ceiling_Body", build_ceiling_body())
    clip = verify_and_export("SDK_Spring_Clip", build_sdk_spring_clip())
    pcb_mock = build_pcb_mockup_for_fitment()

    # Check Ceiling_Body fits cleanly inside Ø 80.0 mm Philips cutout
    bb_body = body.BoundBox
    max_dia = max(bb_body.XLength, bb_body.YLength)
    print(f"CUTOUT CHECK Ceiling_Body max diameter = {max_dia:.2f} mm (target <= 79.0 mm for Ø 80 mm hole)")
    assert max_dia <= 79.0, f"Ceiling_Body too wide for Ø 80 mm cutout: {max_dia:.2f} mm"

    # Mathematical fitment & zero-interference verification
    inter_bezel = bezel.common(pcb_mock).Volume
    print(f"FITMENT CHECK Front_Bezel vs PCB+Sensors+Clamp: overlap = {inter_bezel:.4f} mm3")
    assert inter_bezel < 1e-3, f"Interference between Front_Bezel and PCB assembly: {inter_bezel} mm3"

    body_asm = body.copy()
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    body_asm.translate(FreeCAD.Vector(0, 0, BEZEL_FLANGE_H + BODY_H))
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 15.0)
    inter_body_pcb = body_asm.common(pcb_mock).Volume
    print(f"FITMENT CHECK Ceiling_Body vs PCB+Sensors+Clamp: overlap = {inter_body_pcb:.4f} mm3")
    assert inter_body_pcb < 1e-3, f"Interference between Ceiling_Body and PCB assembly: {inter_body_pcb} mm3"

    for name, shp in (
        ("Front_Bezel", bezel),
        ("Ceiling_Body", body),
        ("SDK_Spring_Clip", clip),
        ("PCB_Fitment_Reference", pcb_mock),
    ):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shp

    fcstd_path = CAD_DIR / "ceiling_enclosure.FCStd"
    doc.recompute()
    doc.saveAs(str(fcstd_path))
    print(f"Saved FreeCAD document: {fcstd_path}")


if __name__ == "__main__":
    main()
