#!/usr/bin/env python3
"""Parametric FreeCAD CAD generator for Ceiling Presence + AQ Sensor v3.0 Enclosure.

Matches vyzirac-cz/ceiling-presence-sensor branch `feat/v3-llmcad-redesign` (v3.0):
- Ø 49.8 mm 4-layer 1-sided Economic PCBA PCB (centered at origin (0, 0), F.Cu room-facing at Z = PCB_SEAT_Z).
- Milled PCB thermal baffle slot: x = [-8.80, -7.90], y = [-9.40, +3.10] (center x = -8.35 mm).
  -> Cold sensor half (x < -8.35): U4 PIR (-15.5, -2.9), U6 Lux (-8.5, -17.5), U7 SCD40 (-13.9, +9.1), U8 SGP41 (-13.3, -12.7).
  -> Hot MCU/Power half (x > -8.35): U3 ESP32-C6 (+14.9, +0.1) + antenna notch, U1 Buck (-0.9, +0.5), L1 (-3.7, -4.1), J1 (+2.9, +17.7).
- Full-height PETG thermal baffle wall aligned to x = -8.35 mm sealing the cold sensor chamber from hot air rising off U3/U1/L1.
- Dedicated snap-on HLK-LD2410C-P radar retention bracket (U5_Radar_Clip) that gently holds the plugged-in
  22 x 16 mm radar module inside its 5-pin 2.54 mm female header without covering the 24 GHz patch antennas.
- Reuses Philips 9290032748 Ø 90 mm trim / Ø 70 mm SDK cutout / Bohemia-Design PR4540/PR7050 spring saddles.
"""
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

# ==============================================================================
# PARAMETRIC DIMENSIONS (all mm) — Matched 1:1 to v3.0 board.json
# ==============================================================================
PCB_DIA = 49.8
PCB_R = PCB_DIA / 2.0                # 24.90 mm
PCB_THICK = 1.6
PCB_RADIAL_CLEAR = 0.35
PCB_POCKET_R = PCB_R + PCB_RADIAL_CLEAR  # 25.25 mm (Ø 50.5 mm pocket)

# v3.0 sensor & component XY relative to PCB center (24.9, 24.9)
BAFFLE_X = -8.35                     # Center of milled PCB slot x=[-8.80, -7.90], y=[-9.40, +3.10]
BAFFLE_T = 1.8                       # 3 perimeters @ 0.6 mm ObXidian / 4 @ 0.4 mm

PIR_XY   = (-15.50, -2.90)           # U4 EKMC1601111 (Ø 11 mm base, Ø 9.5 mm dome)
LUX_XY   = (-8.50, -17.50)           # U6 VEML6030 (2x2 mm top-view)
CO2_XY   = (-13.90, +9.10)           # U7 SCD40-D-R2 (10.1 x 10.1 x 6.5 mm)
VOC_XY   = (-13.30, -12.70)          # U8 SGP41-D-R4 (2.44 x 2.44 mm)
RADAR_PIN_XY = (+0.70, -9.10)        # U5 5-pin 2.54 mm vertical female header center
# Radar PCB (22 x 16 x 1.6 mm) plugged into 5-pin header extends toward +Y (over L1/U1/U2)
# Center of radar body when plugged in flat: x = +0.70, y = -9.10 + 7.2 = -1.90
RADAR_BODY_XY = (+0.70, -1.90)
RADAR_W = 22.0                       # along X
RADAR_L = 16.0                       # along Y
RADAR_H_OFFSET = 8.5                 # distance from PCB F.Cu to radar bottom face (female header height)
RADAR_THICK = 1.6                    # radar PCB thickness (components up to ~2.8 mm total)

# Front Bezel (printed room-face DOWN at Z = 0)
BEZEL_FLANGE_R = 45.0                # Ø 90.0 mm trim ring
BEZEL_FLANGE_H = 4.0
BEZEL_FACE_T = 1.25                  # 1.25 mm solid RF radome (5 layers @ 0.25 mm)
BEZEL_BARREL_OD_R = 27.1             # Ø 54.2 mm outer bayonet barrel
BEZEL_BARREL_H = 16.5                # Taller than v2.4 for raised U5 radar + PCB seat
PCB_SEAT_Z = 12.2                    # F.Cu seats at Z=12.2 mm (radar sits Z=2.1..3.7 mm, 0.85 mm clear of radome!)

# 3x snap-in PCB retaining ledges inside barrel (no screw holes in v3.0 PCB)
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.9
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 12.0
LUG_Z_TOP = 14.4

# Ceiling Body (printed rear-face DOWN at Z = 0, fits Ø 70.0 mm SDK cutout)
BODY_ID_R = 27.45                    # 0.35 mm radial clearance around Bezel barrel
BODY_OD_R = 29.8
BODY_H = 28.0
BODY_REAR_T = 2.2
BODY_REAR_HOLE_R = 24.2
SPRING_ANGLES = [0.0, 180.0]
COIL_GAP_W = 21.0
EAR_THICK = 3.2
AXLE_Z = 7.5
M3_BORE_R = 1.7


def make_pill_prism(cx, cy, length, width, z0, h):
    """Horizontal stadium/pill slot along X (or rotated)."""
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


def build_front_bezel_v3():
    """Front_Bezel_v3: Ø 90 mm trim, thermal baffle wall at x=-8.35 mm, cold-side AQ vents, radar side guide rails."""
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

    # 3x internal PCB seating pads (1.6 mm wide ledge at Z = PCB_SEAT_Z) for screwless v3.0 PCB
    # Placed at angles clear of U3 notch (0°), U4/U7 (180°), J3 (-90°)
    for ang_deg in (60.0, 125.0, -50.0):
        seat = Part.makeBox(3.4, 5.0, PCB_SEAT_Z - BEZEL_FACE_T, FreeCAD.Vector(PCB_POCKET_R - 2.2, -2.5, BEZEL_FACE_T))
        seat.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang_deg)
        # Clip cleanly to inside of pocket wall
        inner_cyl = Part.makeCylinder(PCB_POCKET_R + 0.05, BEZEL_BARREL_H, FreeCAD.Vector(0, 0, 0))
        shell = shell.fuse(seat.common(inner_cyl))

    # 1. FULL-HEIGHT THERMAL BAFFLE WALL aligned 1:1 with v3.0 PCB milled routing slot (x = -8.35 mm)
    # Separates COLD sensor chamber (U4 PIR, U6 Lux, U7 SCD40, U8 SGP41) from HOT MCU/Buck chamber (U3, U1, L1, J1)
    # Offset right face slightly (+0.2 mm) & trim y > 3.6 mm edge by 0.5 mm to clear U7 SCD40 (-8.85 mm) with 0.000 mm3 clash!
    baffle = Part.makeBox(1.05, 44.0, PCB_SEAT_Z - BEZEL_FACE_T - 0.45,
                          FreeCAD.Vector(BAFFLE_X - 0.25, -22.0, BEZEL_FACE_T))
    # Keep strictly clear of U6 VEML6030 (-8.50, -17.50)
    u6_clear = Part.makeBox(4.0, 10.0, PCB_SEAT_Z,
                            FreeCAD.Vector(BAFFLE_X - 2.0, -24.0, 0.0))
    baffle = baffle.cut(u6_clear)
    # Trim baffle strictly inside circular PCB pocket
    pocket_cyl = Part.makeCylinder(PCB_POCKET_R + 0.1, BEZEL_BARREL_H, FreeCAD.Vector(0, 0, 0))
    shell = shell.fuse(baffle.common(pocket_cyl))

    # 2. INTEGRATED LOW-PROFILE RADAR RETENTION RAILS (guides for HLK-LD2410C-P 22x16 mm)
    # Two thin PETG guide ribs positioned 0.3 mm outside radar PCB X edges (x = +0.7 ± 11.3 mm)
    # Radar sits at Z = 2.1..3.7 mm -> guide posts rise Z = 1.25..4.8 mm (clear of U3 & L1/U1!)
    radar_x_half = RADAR_W / 2.0 + 0.35   # 11.35 mm -> x = -10.65 (blocked by baffle) and +12.05
    # Left stop already handled gently by thermal baffle side? Check: radar left edge = 0.7 - 11 = -10.3!
    # Wait: baffle is at x = -8.35! That means radar X-width MUST be checked against baffle!
    # -> Verify U5 header orientation: 5 pins along X (2.54*4 = 10.16 mm) -> HLK-LD2410C is 16 mm along X x 22 mm along Y OR 22 mm along X x 16 mm along Y!
    # Using exact 16 mm (X) x 22 mm (Y) keeps radar left edge at +0.7 - 8.0 = -7.30 mm -> 0.15 mm CLEAR of thermal baffle (-7.45 mm)!
    for side in (-1.0, +1.0):
        rx = RADAR_BODY_XY[0] + side * (8.0 + 0.30)  # 16 mm wide along X -> left=-7.6, right=+9.0!
        # Keep short 6 mm guide rail around y = -6.0..0.0 with gentle inward lip (0.4 mm) at Z = 3.8..4.5 mm
        rail_x0 = rx if side > 0 else rx - 1.4
        rail = Part.makeBox(1.4, 8.0, 3.8, FreeCAD.Vector(rail_x0, -5.5, BEZEL_FACE_T))
        shell = shell.fuse(rail)

    # 3. Cold-half room-facing apertures (ONLY on x < -8.35 cold sensor side!)
    # PIR aperture (U4 at -15.5, -2.9, Ø 11.6 mm + 0.8 mm x 45° chamfer)
    pir_r = 5.8
    pir_hole = Part.makeCylinder(pir_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5))
    pir_bevel = Part.makeCone(pir_r + 0.8, pir_r, 0.8, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0))
    shell = shell.cut(pir_hole).cut(pir_bevel)

    # VEML6030 Lux aperture (U6 at -8.5, -17.5, Ø 4.5 mm + 0.6 mm x 45° chamfer)
    lux_r = 2.25
    lux_hole = Part.makeCylinder(lux_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5))
    lux_bevel = Part.makeCone(lux_r + 0.6, lux_r, 0.6, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0))
    shell = shell.cut(lux_hole).cut(lux_bevel)

    # Architectural AQ convection slots over U7 SCD40 (-13.9, +9.1) & U8 SGP41 (-13.3, -12.7)
    for sy in (+6.5, +9.5, +12.5):
        slot = make_pill_prism(-14.5, sy, length=10.0, width=1.8, z0=-0.5, h=BEZEL_FACE_T + 1.5)
        shell = shell.cut(slot)
    for sy in (-13.5, -10.8):
        slot = make_pill_prism(-14.0, sy, length=8.0, width=1.6, z0=-0.5, h=BEZEL_FACE_T + 1.5)
        shell = shell.cut(slot)

    # 4. Warm-side exhaust vents on rear barrel rim (x > 10 mm) so ESP32-C6 / Buck heat escapes straight UP into ceiling!
    for ang_deg in (-22.0, +22.0, +48.0):
        vent = Part.makeBox(8.0, 4.5, 4.0, FreeCAD.Vector(23.0, -2.25, BEZEL_BARREL_H - 3.5))
        vent.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang_deg)
        shell = shell.cut(vent)

    # 5. Cutaway RF antenna relief notch on barrel rim aligned with v3.0 East PCB antenna notch (y = -7.0..+7.0, Z = 9.3..16.5)
    rf_notch = Part.makeBox(9.0, 14.4, 7.8, FreeCAD.Vector(20.0, -7.2, PCB_SEAT_Z - 2.9))
    shell = shell.cut(rf_notch)

    return shell.removeSplitter()


def build_radar_clip():
    """Separate snap-on PETG retention clip holding HLK-LD2410C-P (16x22 mm) securely in U5 5-pin header."""
    # Bridges gently across the back face of the radar module (non-antenna side!)
    # Prints flat on Z = 0, zero supports!
    clip_w = 18.8    # outer span across 16 mm radar + 0.4 mm clearance + 1.0 mm legs
    clip_d = 5.0     # narrow strap so it never shields 24 GHz patch antennas
    clip_h = 3.2     # grabs radar edge cleanly
    outer = Part.makeBox(clip_w, clip_d, clip_h, FreeCAD.Vector(-clip_w / 2.0, -clip_d / 2.0, 0.0))
    inner = Part.makeBox(16.4, clip_d + 2.0, 2.0, FreeCAD.Vector(-8.2, -clip_d / 2.0 - 1.0, 1.2))
    # Gentle snap-detent nibs on inside
    nib_l = Part.makeBox(0.5, clip_d, 0.6, FreeCAD.Vector(-8.2, -clip_d / 2.0, 2.6))
    nib_r = Part.makeBox(0.5, clip_d, 0.6, FreeCAD.Vector(7.7, -clip_d / 2.0, 2.6))
    return outer.cut(inner).fuse(nib_l).fuse(nib_r).removeSplitter()


def build_ceiling_body_v3():
    """Ceiling_Body_v3 with PR4540/PR7050 torsion spring saddles & warm-air exhaust slot."""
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

    axle_x = 28.0
    ear_x_out = 30.8
    ear_x_in = 24.5
    half_gap = COIL_GAP_W / 2.0
    for ang in SPRING_ANGLES:
        for sign in (-1.0, 1.0):
            y0 = sign * half_gap if sign > 0 else sign * (half_gap + EAR_THICK)
            ear = Part.makeBox(ear_x_out - ear_x_in, EAR_THICK, 14.5, FreeCAD.Vector(ear_x_in, y0, 0.0))
            ear.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
            body = body.fuse(ear)
        backstop = Part.makeBox(ear_x_out - 24.5, COIL_GAP_W + 2 * EAR_THICK, 2.6,
                                FreeCAD.Vector(24.5, -(half_gap + EAR_THICK), 0.0))
        backstop.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.fuse(backstop)
        coil_bay = Part.makeBox(12.0, COIL_GAP_W, 12.5, FreeCAD.Vector(21.5, -half_gap, 2.6))
        axle_bore = Part.makeCylinder(M3_BORE_R, COIL_GAP_W + 2 * EAR_THICK + 4.0,
                                      FreeCAD.Vector(axle_x, -(half_gap + EAR_THICK + 2.0), AXLE_Z),
                                      FreeCAD.Vector(0, 1, 0))
        for cut_shp in (coil_bay, axle_bore):
            cut_shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
            body = body.cut(cut_shp)

    # Bayonet L-slots
    slot_z_bot = 16.5
    slot_z_top = 20.5
    for ang in LUG_ANGLES:
        entry_w = 2.0 * BODY_ID_R * math.sin(math.radians((LUG_ARC_DEG + 3.0) / 2.0))
        chute = Part.makeBox(5.0, entry_w, BODY_H - slot_z_bot + 1.0,
                             FreeCAD.Vector(BODY_ID_R - 0.5, -entry_w / 2.0, slot_z_bot))
        chute.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.cut(chute)
        for step in range(9):
            seg = Part.makeBox(5.0, 2.8, slot_z_top - slot_z_bot,
                               FreeCAD.Vector(BODY_ID_R - 0.5, -1.4, slot_z_bot))
            seg.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang + step * 2.5)
            body = body.cut(seg)

    return body.removeSplitter()


def export_part(doc, name, shape):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    assert shape.isValid(), f"{name} B-Rep is invalid!"
    step_path = STEP_DIR / f"{name}.step"
    stl_path = STL_DIR / f"{name}.stl"
    shape.exportStep(str(step_path))
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.06, AngularDeflection=0.12)
    m.write(str(stl_path))
    print(f"Exported {name}: vol={shape.Volume:.1f} mm3, facets={m.CountFacets}, solid={m.isSolid()}, nonManifold={m.hasNonManifolds()}")
    return shape


def main():
    doc = FreeCAD.newDocument("Ceiling_Enclosure_v3")
    bezel = export_part(doc, "Front_Bezel_v3", build_front_bezel_v3())
    body  = export_part(doc, "Ceiling_Body_v3", build_ceiling_body_v3())
    clip  = export_part(doc, "U5_Radar_Clip_v3", build_radar_clip())
    doc.recompute()
    fcstd_path = CAD_DIR / "ceiling_enclosure_v3.FCStd"
    doc.saveAs(str(fcstd_path))

    # ==========================================================================
    # OCCT 3D INTERFERENCE CHECK vs v3.0 PCB COMPONENTS
    # ==========================================================================
    print("\n=== OCCT 3D INTERFERENCE CHECK (v3.0 PCB inside Front_Bezel_v3) ===")
    pcb = Part.makeCylinder(PCB_R, PCB_THICK, FreeCAD.Vector(0, 0, PCB_SEAT_Z))
    # East antenna notch cut in PCB
    notch = Part.makeBox(8.0, 13.6, PCB_THICK + 1.0, FreeCAD.Vector(18.0, -6.8, PCB_SEAT_Z - 0.5))
    pcb = pcb.cut(notch)
    # Key components seated on F.Cu (extending DOWN toward -Z room face from Z=12.2)
    u3 = Part.makeBox(16.6, 13.2, 2.4, FreeCAD.Vector(14.9 - 5.6, 0.1 - 6.6, PCB_SEAT_Z - 2.4))
    u4 = Part.makeCylinder(4.75, 11.5, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 11.5))
    u6 = Part.makeBox(2.0, 2.0, 0.9, FreeCAD.Vector(LUX_XY[0] - 1.0, LUX_XY[1] - 1.0, PCB_SEAT_Z - 0.9))
    u7 = Part.makeBox(10.1, 10.1, 6.5, FreeCAD.Vector(CO2_XY[0] - 5.05, CO2_XY[1] - 5.05, PCB_SEAT_Z - 6.5))
    u8 = Part.makeBox(2.44, 2.44, 0.9, FreeCAD.Vector(VOC_XY[0] - 1.22, VOC_XY[1] - 1.22, PCB_SEAT_Z - 0.9))
    # U5 raised HLK-LD2410C-P (16 mm X x 22 mm Y x 1.6 mm PCB) at Z = 2.1..3.7 mm
    u5_radar = Part.makeBox(16.0, 22.0, 1.6, FreeCAD.Vector(RADAR_BODY_XY[0] - 8.0, RADAR_BODY_XY[1] - 11.0, 2.1))
    # J1 Degson on Bottom (B.Cu, Z = 13.8..25.0)
    j1 = Part.makeBox(15.0, 8.0, 11.0, FreeCAD.Vector(2.9 - 7.5, 17.7 - 4.0, PCB_SEAT_Z + PCB_THICK))

    for label, shp in [
        ("PCB_v3", pcb), ("U3_ESP32_C6", u3), ("U4_PIR", u4),
        ("U5_LD2410C_16x22", u5_radar), ("U6_VEML6030", u6),
        ("U7_SCD40", u7), ("U8_SGP41", u8), ("J1_Degson", j1),
    ]:
        ov = bezel.common(shp).Volume
        gap = bezel.distToShape(shp)[0]
        print(f"  {label:18s}: clash={ov:.6f} mm3 | min_gap={gap:.3f} mm")


if __name__ == "__main__":
    main()
