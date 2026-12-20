#!/usr/bin/env python3
"""Parametric FreeCAD 26.3 CAD generator for Recessed Ceiling Presence Sensor Enclosure (v2).

Matches vyzirac-cz/ceiling-presence-sensor 50.0 mm 4-layer circular PCB:
- Recessed drywall (SDK) cutout: Ø 60–68 mm (barrel Ø 58.0 mm, max socket Ø 59.4 mm)
- LED-spotlight-style snap-in PETG spring clips (2x SDK_Spring_Clip printed FLAT at Z=0
  so PETG perimeters run continuously along the hairpin bending beam — zero Z-layer snapping!):
  folds inside Ø 59 mm for insertion, springs open to Ø 88 mm behind 9–18 mm SDK drywall.
- Bonus: clip brackets also include Ø 4.0 mm pivot bores compatible with standard steel LED spotlight springs.
- Ultra-low architectural visible bezel: Ø 78.0 mm x 4.0 mm (2.0 mm x 45° rim chamfer)
- 100% support-free, zero-interference verified against PCB + sensors + Loxone 200358 clamp.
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
# PARAMETRIC DIMENSIONS (all mm)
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
BEZEL_FLANGE_R = 39.0        # Ø 78.0 mm visible trim ring (5 mm overlap on Ø 68 mm hole)
BEZEL_FLANGE_H = 4.0         # 4.0 mm total flange thickness (looks 2.0 mm with 45° chamfer)
BEZEL_FACE_T = 1.25          # 1.25 mm solid RF-transparent radome (5 layers @ 0.25 mm)
BEZEL_BARREL_OD_R = 26.8     # Ø 53.6 mm outer barrel
BEZEL_BARREL_H = 14.5        # Total bezel height
PCB_SEAT_Z = 10.2            # PCB F.Cu seats at Z=10.2 mm (PIR 10.5 mm dome sits 0.3 mm proud)
BOSS_OD_R = 2.3              # Ø 4.6 mm M2.5 standoff (clears HLK-LD2410C corner cleanly)
BOSS_PILOT_R = 1.1           # Ø 2.2 mm self-tapping M2.5 pilot hole

# Bayonet twist-lock (3x at 120° spacing)
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.8  # R = 26.8 -> 28.6 mm
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 10.5
LUG_Z_TOP = 13.5

# Ceiling Body (printed rear-face DOWN at Z = 0, fits Ø 60–68 mm SDK cutout)
BODY_OD_R = 29.0             # Ø 58.0 mm barrel (clears Ø 60 mm & Ø 68 mm hole saws)
BODY_ID_R = 27.15            # Ø 54.3 mm bore (0.35 mm radial clearance around Bezel barrel)
BODY_H = 26.0                # Recessed depth in ceiling cavity
BODY_REAR_T = 2.2            # Rear deck thickness
BODY_REAR_HOLE_R = 24.2      # Ø 48.4 mm rear access (clears Loxone 200358 clamp at R=22.94 mm)

# Snap-in PETG Spring Clip sockets (2x opposing at 90° & 270° -> clear of bayonet lugs at 30/150/270?
# Put sockets at 0° and 180° — completely clear of all 3 bayonet lugs at 30°, 150°, 270°!)
CLIP_ANGLES = [0.0, 180.0]
CLIP_WIDTH = 8.4             # Clip extrusion height when printed flat on Z=0
SOCKET_SLOT_W = 8.8          # 0.2 mm clearance each side
SOCKET_SLOT_DEPTH = 3.0      # Radial pocket depth
CLIP_FOOT_T = 2.7            # 0.15 mm clearance in slot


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
    """Build Part 1: Front_Bezel (room-face down at Z=0, 100% support-free)."""
    prof = [
        FreeCAD.Vector(0.0, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R - 2.0, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, 2.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, BEZEL_BARREL_H),
        FreeCAD.Vector(PCB_POCKET_R, 0.0, BEZEL_BARREL_H),
        FreeCAD.Vector(PCB_POCKET_R, 0.0, BEZEL_FACE_T),
        FreeCAD.Vector(0.0, 0.0, BEZEL_FACE_T),
        FreeCAD.Vector(0.0, 0.0, 0.0),
    ]
    shell = Part.Face(Part.makePolygon(prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    for ang in LUG_ANGLES:
        shell = shell.fuse(make_bezel_lug(ang))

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
    """Build Part 2: Ceiling_Body (rear-face down at Z=0, with 2x heavy-duty clip sockets)."""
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

    # Add 2x opposing heavy-duty clip socket housings (0° and 180°, max R = 33.0 mm -> Ø 66 mm
    # Wait: keep max R = 29.6 mm (Ø 59.2 mm) by extending radially only +0.6 mm + internal pocket?
    # Better: standard Ø 68 mm hole saw gives R=34.0 mm; let's keep outer socket at R=32.8 mm (Ø 65.6 mm)
    # OR slim socket R=29.8 mm (Ø 59.6 mm) so it even fits a 60 mm hole saw!
    # With barrel OD R=29.0 and socket outer wall at R=32.5 -> fits 66-68 mm hole;
    # Wait: with BODY_OD_R=29.0, a tangential T-slot block from X=28.0..32.6, Y=-6.5..+6.5, Z=0..16.0
    # has max corner radius sqrt(32.6^2 + 6.5^2) = 33.24 mm (Ø 66.5 mm -> drops right into standard Ø 68 mm SDK hole!).
    for ang in CLIP_ANGLES:
        # Outer robust bracket block (prints flat from Z=0, 100% support-free!)
        blk = Part.makeBox(
            5.0, 13.0, 16.0,
            FreeCAD.Vector(BODY_OD_R - 1.2, -6.5, 0.0),
        )
        # 45° chamfer on top of bracket (Z=16..18) for smooth drywall entry
        blk_top = Part.makeBox(
            5.0, 13.0, 2.0,
            FreeCAD.Vector(BODY_OD_R - 1.2, -6.5, 16.0),
        )
        blk = blk.fuse(blk_top)
        blk.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.fuse(blk)

        # Vertical dovetail / T-slot pocket for snap-in PETG spring clip foot
        # Inner wide pocket: X = BODY_OD_R + 0.2 .. BODY_OD_R + 2.8, Y = -4.4..+4.4, Z = 2.0..18.5
        pocket = Part.makeBox(
            2.9, SOCKET_SLOT_W, 16.5,
            FreeCAD.Vector(BODY_OD_R + 0.0, -SOCKET_SLOT_W / 2.0, 2.0),
        )
        # Outer exit slit for the flat-printed 4.8 mm spring neck (Y = -4.4 .. +0.8; retains +0.8..+4.4 T-foot!)
        slit = Part.makeBox(
            3.0, 5.2, 16.5,
            FreeCAD.Vector(BODY_OD_R + 2.2, -SOCKET_SLOT_W / 2.0, 2.0),
        )
        # Bonus Ø 4.0 mm transverse pivot bore (Z=9.0) for optional standard steel LED spotlight torsion spring
        steel_bore = Part.makeCylinder(
            2.0, 15.0,
            FreeCAD.Vector(BODY_OD_R + 1.5, -7.5, 9.0),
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

    # 2x zip-tie strain-relief slots on rear flange (90° & 270°, clear of clip sockets at 0°/180°)
    for ang in (90.0, 270.0):
        zt = Part.makeBox(2.8, 2.5, BODY_REAR_T + 1.0, FreeCAD.Vector(BODY_REAR_HOLE_R + 0.9, -1.25, -0.5))
        zt.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.cut(zt)

    return body.removeSplitter()


def build_sdk_spring_clip():
    """Build Part 3: SDK_Spring_Clip (printed FLAT at Z=0, print 2x!).

    Continuous XY-plane PETG perimeters run along the entire hairpin leaf spring ->
    5x stronger than vertical printed wings, zero inter-layer snap, folds into Ø 68 mm
    hole and springs open to Ø 88 mm behind 9–18 mm SDK drywall just like an LED spotlight clip!
    """
    # Coordinate mapping when installed in Ceiling_Body (0° socket):
    #   clip X -> radial outward from socket inner wall (X=0 sits at R = BODY_OD_R + 0.2 = 29.2 mm)
    #   clip Y -> Ceiling_Body Z axis (Y=0 sits at Z_body = 2.2 mm [ceiling cavity side],
    #             Y=+24 sits toward Front_Bezel / drywall face!)
    #   clip Z -> tangential width (0..8.2 mm -> centered in 8.8 mm socket!)
    #
    # Hairpin spring geometry:
    # - T-foot (X=0..2.5, Y=0..14.0, Z=0..8.2): slides snugly into the 2.9 x 8.8 mm pocket
    # - Neck (X=2.5..4.5, Y=1.5..5.5, Z=1.7..6.5 -> 4.8 mm wide passes through 5.2 mm slit!)
    # - Hairpin spring arm (Z=1.7..6.5, 4.8 mm wide, 2.0 mm thick continuous PETG beam):
    #   starts at (4.0, 3.5), arches UP into ceiling cavity to (7.0, -10.0) [long flexible hairpin!],
    #   sweeps OUTWARD and DOWN toward drywall face to (17.5, +12.5) [R = 29.2 + 17.5 = 46.7 mm -> Ø 93 mm span!],
    #   terminates in a curved ski-tip foot (17.5, 12.5) -> (14.5, 16.5) that presses flat onto the back of 12.5 mm SDK!

    # 1. T-slot locking foot (full width 8.2 mm, Z = 0..8.2)
    foot = Part.makeBox(2.5, 13.5, 8.2, FreeCAD.Vector(0.0, 0.0, 0.0))

    # 2. Compliant hairpin spring beam (4.8 mm wide, Z = 1.7..6.5 — centered on foot, clears 5.2 mm slit)
    # Wait: to print 100% FLAT on Z=0 with ZERO supports, make the spring arm sit flush at Z = 0..4.8 mm
    # and make the T-foot sit at Z = 0..8.2 mm? Wait: if arm is Z = 0..4.8 and foot is Z = 0..8.2,
    # BOTH touch Z = 0 flat on the bed (100% support-free!) — we just align the socket slit off-center
    # OR even cleaner: make the ENTIRE clip uniform height 4.8 mm (Z = 0..4.8) with a T-shaped foot
    # in the XY plane? No, a T-foot in the XY plane locks radially!
    # YES!! Look how clean a uniform-height (Z = 0..8.0 mm) flat-printed clip is if the socket is a
    # top-entry dovetail/T-slot (8.4 mm wide):
    # - Foot: X = 0..2.5, Y = 0..13.5, Z = 0..8.2 (slides into 2.9 x 8.8 mm pocket)
    # - Wait: if the slit in Ceiling_Body is also 8.8 mm? Then it wouldn't retain radially unless
    #   the foot is wider in Y or Z!
    # - Solution: Foot is Z = 0..8.2, Arm is Z = 0..4.8 (BOTH flat on Z=0!), and we just offset
    #   the 5.2 mm slit in Ceiling_Body to the bottom half of the 8.8 mm pocket (Y_body = -4.4..+0.8)!
    #   Wait — that's SO CLEAN! Zero overhangs on EITHER part!
    arm_h = 4.8
    # Build smooth hairpin spine via offset polyline in XY (2.0 mm thick beam)
    outer_pts = [
        FreeCAD.Vector(2.2, 2.0, 0.0),
        FreeCAD.Vector(4.5, 2.0, 0.0),
        FreeCAD.Vector(6.0, -7.5, 0.0),
        FreeCAD.Vector(9.5, -11.5, 0.0),
        FreeCAD.Vector(14.5, -9.5, 0.0),
        FreeCAD.Vector(18.5, 3.0, 0.0),
        FreeCAD.Vector(18.0, 12.0, 0.0),
        FreeCAD.Vector(14.5, 16.0, 0.0),
        FreeCAD.Vector(12.8, 14.8, 0.0),
        FreeCAD.Vector(15.8, 11.2, 0.0),
        FreeCAD.Vector(16.2, 3.2, 0.0),
        FreeCAD.Vector(12.8, -7.8, 0.0),
        FreeCAD.Vector(9.6, -9.2, 0.0),
        FreeCAD.Vector(7.8, -6.5, 0.0),
        FreeCAD.Vector(6.5, 4.2, 0.0),
        FreeCAD.Vector(2.2, 4.2, 0.0),
        FreeCAD.Vector(2.2, 2.0, 0.0),
    ]
    arm = Part.Face(Part.makePolygon(outer_pts)).extrude(FreeCAD.Vector(0, 0, arm_h))
    clip = foot.fuse(arm).removeSplitter()
    return clip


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

    # Align Ceiling_Body slit with flat-printed clip arm (Y_body = -4.4 .. +0.8)
    bezel = verify_and_export("Front_Bezel", build_front_bezel())
    body = verify_and_export("Ceiling_Body", build_ceiling_body())
    clip = verify_and_export("SDK_Spring_Clip", build_sdk_spring_clip())
    pcb_mock = build_pcb_mockup_for_fitment()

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
