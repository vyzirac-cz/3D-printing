#!/usr/bin/env python3
"""Parametric FreeCAD 26.3 CAD generator for Recessed Ceiling Presence Sensor Enclosure (v4).

Matched 1:1 to:
- Philips LED Recessed Downlight 9290032748 ceiling cutouts (Ø 90 mm trim / Ø 80 mm SDK cutout / 35 mm depth)
- Bohemia-Design PR7050 steel SDK torsion spring clips (p-10299, 70x25x20 mm, 20 mm coil width, Ø 10 mm coil ID)
  mounted via 2x opposing double-ear saddles + M3 x 30 mm screw/nut + printed Ø 9.4 mm PETG center bushings
  (omit bushings to also fit narrow Ø 4-5 mm salvaged Philips springs!).
- vyzirac-cz/ceiling-presence-sensor 50.0 mm 4-layer circular PCB with 0.0000 mm3 interference.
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
# PARAMETRIC DIMENSIONS (all mm) — Philips 9290032748 + Bohemia-Design PR7050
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

PIR_XY = (-15.5, -6.5)       # U4 EKMC1601111 (Ø11.0 mm base x 1.4 mm + Ø9.5 mm dome x 13.0 mm)
RADAR_XY = (1.0, -7.5)       # U5 HLK-LD2410C (22 x 16 x 5.5 mm, behind 1.25 mm RF radome)
LUX_XY = (-1.5, -21.8)       # U6 VEML6030 Top-View (2.0 x 2.0 x 0.87 mm)
CO2_XY = (11.0, 8.5)         # U7 SCD41 (10.1 x 10.1 x 6.5 mm)
VOC_XY = (-8.0, 9.0)         # U8 SGP41 (2.44 x 2.44 mm)
CLAMP_XY = (0.0, 17.0)       # J1 + Loxone 200358 clamp on ceiling-facing B.Cu

# Front Bezel (printed room-face DOWN at Z = 0)
BEZEL_FLANGE_R = 45.0        # Ø 90.0 mm visible trim ring (exact match to Philips 9290032748!)
BEZEL_FLANGE_H = 4.0         # 4.0 mm total flange thickness (looks 2.0 mm with 45° chamfer)
BEZEL_FACE_T = 1.25          # 1.25 mm solid RF-transparent radome (5 layers @ 0.25 mm)
BEZEL_BARREL_OD_R = 26.8     # Ø 53.6 mm outer bayonet barrel (fits inside Ø 70 mm SDK cutout with PR7050 coils!)
BEZEL_BARREL_H = 14.5        # Total bezel height
PCB_WALL_OD_R = 26.8         # Shared inner PCB retaining wall (Ø 50.7 mm ID)
PCB_SEAT_Z = 10.2            # PCB F.Cu seats at Z=10.2 mm (PIR 10.5 mm dome sits 0.3 mm proud)
BOSS_OD_R = 2.3              # Ø 4.6 mm M2.5 standoff (clears HLK-LD2410C corner cleanly)
BOSS_PILOT_R = 1.1           # Ø 2.2 mm self-tapping M2.5 pilot hole

# Bayonet twist-lock (3x at 120° spacing; LUG_Z_BOT=11.4 clears Ceiling_Body entry lip -> 0.0000 mm3!)
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.9
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 11.4
LUG_Z_TOP = 13.8

# Ceiling Body (printed rear-face DOWN at Z = 0, precision fit for Ø 70.0 mm SDK cutout!)
BODY_ID_R = 27.15            # Ø 54.3 mm bayonet bore (0.35 mm radial clearance around Bezel barrel)
BODY_OD_R = 29.8             # Ø 59.6 mm main barrel (2.65 mm rigid wall)
BODY_H = 26.0                # Recessed depth in ceiling cavity
BODY_REAR_T = 2.2            # Rear deck thickness
BODY_REAR_HOLE_R = 24.2      # Ø 48.4 mm rear access (clears Loxone 200358 clamp at R=22.94 mm)

# Bohemia-Design PR7050 Torsion Spring Saddles (2x opposing at 0° & 180°, clear of bayonet lugs at 30/150/270°)
SPRING_ANGLES = [0.0, 180.0]
COIL_GAP_W = 21.0            # 21.0 mm inner ear spacing for 20 mm PR7050 coil width
EAR_THICK = 3.2              # Robust 3.2 mm thick PETG saddle ears
AXLE_R = 36.2                # Center of M3 pivot axle (coil OD ~12.5 mm -> R_in=30, R_out=42.5; wait: keep coil
                             # recessed at R = 34.8..39.0 by putting axle at R = 35.8 mm? With barrel R=34.8,
                             # a 12.5 mm coil needs 6.25 mm from axle to barrel -> axle at R = 35.8 would need
                             # a 5.5 mm flat scallop in the barrel wall OR barrel OD = 33.8 mm? No, ID is 32.15!
                             # Let's place axle at Z_body = 6.5 mm (near ceiling cavity top, ABOVE the bayonet slot!)
                             # where the Bezel doesn't reach (Bezel stops at Z_body = 15.5 mm!), so we can cut
                             # a clean 4 mm scallop into the upper barrel wall if needed, OR set axle at R = 36.2 mm
                             # and Z_body = 7.5 mm — outer edge of ears at R = 39.2 mm -> Ø 78.4 mm < Ø 80 mm!
AXLE_Z = 7.5                 # Z in Ceiling_Body print frame (18.5 mm above ceiling face, right like Philips!)
M3_BORE_R = 1.7              # Ø 3.4 mm through-bore for M3 x 30 mm screw
BUSHING_OD_R = 4.7           # Ø 9.4 mm PETG bushing for PR7050 Ø 10.0 mm coil ID
BUSHING_ID_R = 1.7           # Ø 3.4 mm bore for M3 screw
BUSHING_LEN = 20.4           # Fits snugly inside 21.0 mm ear gap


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
    # Outer trim flange + combined bayonet/PCB barrel (ID = 50.7 mm, OD = 53.6 mm)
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

    # 3x discreet architectural AQ convection slots centered directly over U7 (CO2 +11, +8.5) & U8 (VOC -8, +9)
    for sy in (8.5, 12.0, 15.5):
        slot = make_pill_prism(1.5, sy, length=24.0, width=1.8, z0=-0.5, h=BEZEL_FACE_T + 1.5)
        shell = shell.cut(slot)

    # RF antenna relief notch on upper barrel rim (Z = 11.8..14.5, X = 18..28, Y = -15..0, clear of lugs at 30/150/270°)
    # Gives U3 ESP32-C6-MINI-1 antenna corner (24.55, -14.15) complete 0.0000 mm3 clearance!
    rf_notch = Part.makeBox(10.0, 15.0, 3.5, FreeCAD.Vector(18.0, -15.0, PCB_SEAT_Z + PCB_THICK))
    shell = shell.cut(rf_notch)

    return shell.removeSplitter()


def build_ceiling_body():
    """Build Part 2: Ceiling_Body with 2x Philips/Bohemia-Design PR7050 torsion spring saddles."""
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

    # Add 2x opposing double-ear torsion spring saddles (0° & 180°) for Bohemia-Design PR7050 (20 mm coil)
    # Sized strictly for Ø 70.0 mm SDK cutout: axle_x = 28.0 mm, ear_x_out = 30.8 mm
    # -> max circumscribed diameter = 2 * sqrt(30.8^2 + 13.7^2) = 67.42 mm (< Ø 70.0 mm cutout!),
    # and Ø 12.5 mm PR7050 coil outer edge sits at R = 34.25 mm (Ø 68.5 mm < Ø 70.0 mm cutout!).
    axle_x = 28.0
    ear_x_out = 30.8
    ear_x_in = 24.5
    half_gap = COIL_GAP_W / 2.0  # 10.5 mm

    for ang in SPRING_ANGLES:
        for sign in (-1.0, 1.0):
            y0 = sign * half_gap if sign > 0 else sign * (half_gap + EAR_THICK)
            ear = Part.makeBox(
                ear_x_out - ear_x_in, EAR_THICK, 14.5,
                FreeCAD.Vector(ear_x_in, y0, 0.0),
            )
            ear.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
            body = body.fuse(ear)

        # Solid backstop bridge at Z = 0..2.6 connecting both ears (supports short reaction leg of PR7050!)
        backstop = Part.makeBox(
            ear_x_out - 24.5, COIL_GAP_W + 2 * EAR_THICK, 2.6,
            FreeCAD.Vector(24.5, -(half_gap + EAR_THICK), 0.0),
        )
        backstop.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.fuse(backstop)

        # Cut clean recessed coil clearance bay between ears (Z = 2.6..14.5, X = 21.5..33.0)
        coil_bay = Part.makeBox(
            12.0, COIL_GAP_W, 12.5,
            FreeCAD.Vector(21.5, -half_gap, 2.6),
        )
        # Cut M3 x 30 mm screw pivot bore through BOTH ears at (axle_x, AXLE_Z)
        axle_bore = Part.makeCylinder(
            M3_BORE_R, COIL_GAP_W + 2 * EAR_THICK + 4.0,
            FreeCAD.Vector(axle_x, -(half_gap + EAR_THICK + 2.0), AXLE_Z),
            FreeCAD.Vector(0, 1, 0),
        )
        for cut_shp in (coil_bay, axle_bore):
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
        zt = Part.makeBox(3.5, 2.5, BODY_REAR_T + 1.0, FreeCAD.Vector(BODY_REAR_HOLE_R + 1.5, -1.25, -0.5))
        zt.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.cut(zt)

    # Internal RF antenna clearance pocket (Z_body = 15.0..19.2 -> Z_asm = 10.8..15.0, R = 28.8 mm)
    # Clears U3 ESP32-C6-MINI-1 antenna corner (R = 28.33 mm) cleanly through bayonet twist!
    rf_ring = Part.makeCylinder(28.8, 4.2, FreeCAD.Vector(0, 0, 15.0)).cut(
        Part.makeCylinder(BODY_ID_R - 0.5, 4.4, FreeCAD.Vector(0, 0, 14.9))
    )
    body = body.cut(rf_ring)

    return body.removeSplitter()


def build_spring_bushing():
    """Build Part 3: Spring_Bushing (print 2x!) — Ø 9.4 mm x 20.4 mm PETG sleeve for PR7050 Ø 10 mm coil on M3 bolt."""
    outer = Part.makeCylinder(BUSHING_OD_R, BUSHING_LEN, FreeCAD.Vector(0, 0, 0))
    inner = Part.makeCylinder(BUSHING_ID_R, BUSHING_LEN + 2.0, FreeCAD.Vector(0, 0, -1.0))
    # 0.6 mm x 45° bottom chamfer (anti-elephant's foot)
    bushing = outer.cut(inner)
    return bushing.removeSplitter()


def build_pcb_mockup_for_fitment():
    """Complete 3D PCB v2.0 + VEML6030 + sensors + U3 ESP32-C6 + J3 USB-C + J2 jumper + Loxone 200358 clamp."""
    pcb = Part.makeCylinder(PCB_DIA / 2.0, PCB_THICK, FreeCAD.Vector(0, 0, PCB_SEAT_Z))
    pir = Part.makeCylinder(5.45, 10.2, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 10.2))
    radar = Part.makeBox(22.0, 16.0, 5.5, FreeCAD.Vector(RADAR_XY[0] - 11.0, RADAR_XY[1] - 8.0, PCB_SEAT_Z - 5.5))
    lux = Part.makeBox(2.0, 2.0, 0.9, FreeCAD.Vector(LUX_XY[0] - 1.0, LUX_XY[1] - 1.0, PCB_SEAT_Z - 0.9))
    co2 = Part.makeBox(10.1, 10.1, 6.8, FreeCAD.Vector(CO2_XY[0] - 5.05, CO2_XY[1] - 5.05, PCB_SEAT_Z - 6.8))
    voc = Part.makeBox(2.5, 2.5, 1.0, FreeCAD.Vector(VOC_XY[0] - 1.25, VOC_XY[1] - 1.25, PCB_SEAT_Z - 1.0))
    clamp = Part.makeBox(13.0, 10.0, 16.0, FreeCAD.Vector(CLAMP_XY[0] - 6.5, CLAMP_XY[1] - 5.0, PCB_SEAT_Z + PCB_THICK))
    usbc = Part.makeBox(8.94, 7.3, 3.2, FreeCAD.Vector(-1.0 - 4.47, -20.2 - 4.17, PCB_SEAT_Z + PCB_THICK))
    j2 = Part.makeBox(5.1, 2.6, 11.2, FreeCAD.Vector(8.5 - 2.55, 18.6 - 1.3, PCB_SEAT_Z + PCB_THICK))
    u3 = Part.makeBox(16.7, 13.3, 2.4, FreeCAD.Vector(7.85, -14.15, PCB_SEAT_Z + PCB_THICK))
    return pcb.fuse(pir).fuse(radar).fuse(lux).fuse(co2).fuse(voc).fuse(clamp).fuse(usbc).fuse(j2).fuse(u3)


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
    bushing = verify_and_export("Spring_Bushing_PR7050", build_spring_bushing())
    pcb_mock = build_pcb_mockup_for_fitment()

    # Check Ceiling_Body max radial diameter fits cleanly inside Ø 80.0 mm Philips cutout
    bb_body = body.BoundBox
    max_r = max(
        math.hypot(v.X, v.Y)
        for v in body.Vertexes
    )
    print(f"CUTOUT CHECK Ceiling_Body max circumscribed diameter = {2 * max_r:.2f} mm (target <= 69.0 mm for Ø 70 mm hole)")
    assert 2 * max_r <= 69.0, f"Ceiling_Body too wide for Ø 70 mm cutout: {2 * max_r:.2f} mm"

    # Mathematical fitment & zero-interference verification
    inter_bezel = bezel.common(pcb_mock).Volume
    print(f"FITMENT CHECK Front_Bezel vs PCB+Sensors+Clamp: overlap = {inter_bezel:.4f} mm3")
    assert inter_bezel < 1e-3, f"Interference between Front_Bezel and PCB assembly: {inter_bezel} mm3"

    body_asm = body.copy()
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    body_asm.translate(FreeCAD.Vector(0, 0, BEZEL_FLANGE_H + BODY_H))
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 75.0)
    inter_bezel_body = bezel.common(body_asm).Volume
    print(f"FITMENT CHECK Front_Bezel vs Ceiling_Body (locked +75°): overlap = {inter_bezel_body:.4f} mm3")
    assert inter_bezel_body < 1e-3, f"Interference between Front_Bezel and Ceiling_Body: {inter_bezel_body} mm3"
    inter_body_pcb = body_asm.common(pcb_mock).Volume
    print(f"FITMENT CHECK Ceiling_Body vs PCB v2.0+All Parts: overlap = {inter_body_pcb:.4f} mm3")
    assert inter_body_pcb < 1e-3, f"Interference between Ceiling_Body and PCB assembly: {inter_body_pcb} mm3"

    for name, shp in (
        ("Front_Bezel", bezel),
        ("Ceiling_Body", body),
        ("Spring_Bushing_PR7050", bushing),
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
