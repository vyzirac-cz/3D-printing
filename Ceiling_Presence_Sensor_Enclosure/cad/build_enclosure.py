#!/usr/bin/env python3
"""Parametric FreeCAD 26.3 CAD generator for Recessed Ceiling Presence Sensor Enclosure.

Matches vyzirac-cz/ceiling-presence-sensor 50.0 mm 4-layer circular PCB:
- Recessed drywall (SDK) cutout: Ø 60-68 mm (body barrel Ø 58.6 mm, 3x compliant PETG retention wings Ø 70 mm)
- Ultra-low architectural visible bezel: Ø 76.0 mm x 4.0 mm (2.0 mm x 45° rim chamfer)
- 100% support-free 2-part twist-lock bayonet design (Front_Bezel + Ceiling_Body)
- Zero-interference mathematical fitment verification against modeled PCB + sensors + Loxone 200358 clamp.
"""
import math
import os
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
RADAR_XY = (1.0, -7.5)       # U5 HLK-LD2410C (22 x 16 x 5.5 mm, behind 1.2 mm RF radome)
LUX_XY = (-1.5, -21.8)       # U6 VEML7700-TT (6.8 x 2.35 mm)
CO2_XY = (11.0, 8.5)         # U7 SCD41 (10.1 x 10.1 x 6.5 mm)
VOC_XY = (-8.0, 9.0)         # U8 SGP41 (2.44 x 2.44 mm)
CLAMP_XY = (0.0, 17.0)       # J1 + Loxone 200358 clamp on ceiling-facing B.Cu

# Front Bezel (printed room-face DOWN at Z = 0)
BEZEL_FLANGE_R = 38.0        # Ø 76.0 mm visible trim ring
BEZEL_FLANGE_H = 4.0         # 4.0 mm total flange thickness (looks 2.0 mm with 45° chamfer)
BEZEL_FACE_T = 1.25          # 1.25 mm solid RF-transparent radome (5 layers @ 0.25 mm)
BEZEL_BARREL_OD_R = 27.2     # Ø 54.4 mm outer barrel
BEZEL_BARREL_H = 14.5        # Total bezel height
PCB_SEAT_Z = 10.2            # PCB F.Cu seats at Z=10.2 mm (PIR 10.5 mm dome sits 0.3 mm proud)
BOSS_OD_R = 2.3              # Ø 4.6 mm M2.5 standoff (clears HLK-LD2410C corner cleanly)
BOSS_PILOT_R = 1.1           # Ø 2.2 mm self-tapping M2.5 pilot hole

# Bayonet twist-lock (3x at 120° spacing)
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.9  # R = 27.2 -> 29.1 mm
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 10.5
LUG_Z_TOP = 13.5

# Ceiling Body (printed rear-face DOWN at Z = 0, fits Ø 60-68 mm SDK cutout)
BODY_OD_R = 29.3             # Ø 58.6 mm barrel (drops into 60 mm or 68 mm hole saw)
BODY_ID_R = 27.55            # Ø 55.1 mm bore (0.35 mm radial clearance around Bezel barrel)
BODY_H = 24.0                # Recessed depth in ceiling cavity
BODY_REAR_T = 2.2            # Rear deck thickness
BODY_REAR_HOLE_R = 24.2      # Ø 48.4 mm rear access (clears Loxone 200358 clamp at R=22.94 mm)
WING_ANGLES = [90.0, 210.0, 330.0]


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
    # Build in local frame (+X = radial outward, Y = tangential, Z = up) then rotate
    r_in = BEZEL_BARREL_OD_R - 0.8
    r_out = BEZEL_BARREL_OD_R + LUG_RADIAL_PROTRUSION
    w = 2.0 * BEZEL_BARREL_OD_R * math.sin(math.radians(LUG_ARC_DEG / 2.0))
    ramp_h = LUG_RADIAL_PROTRUSION  # 45° overhang ramp
    pts = [
        FreeCAD.Vector(r_in, -w / 2.0, LUG_Z_BOT - ramp_h),
        FreeCAD.Vector(r_out, -w / 2.0, LUG_Z_BOT),
        FreeCAD.Vector(r_out, -w / 2.0, LUG_Z_TOP),
        FreeCAD.Vector(r_in, -w / 2.0, LUG_Z_TOP),
        FreeCAD.Vector(r_in, -w / 2.0, LUG_Z_BOT - ramp_h),
    ]
    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    solid = face.extrude(FreeCAD.Vector(0, w, 0))
    solid.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), angle_deg)
    return solid


def build_front_bezel():
    """Build Part 1: Front_Bezel (room-face down at Z=0, 100% support-free)."""
    # 1. Outer architectural trim flange with 2.0 mm x 45° room-facing chamfer + 0.5 mm bed chamfer
    # Profile revolved around Z axis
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

    # 2. Add 3x support-free bayonet lugs
    for ang in LUG_ANGLES:
        shell = shell.fuse(make_bezel_lug(ang))

    # 3. Add 4x M2.5 PCB standoffs at H1..H4 (seating PCB F.Cu at Z = PCB_SEAT_Z)
    for hx, hy in HOLES_XY:
        boss = Part.makeCylinder(
            BOSS_OD_R, PCB_SEAT_Z - BEZEL_FACE_T + 0.2,
            FreeCAD.Vector(hx, hy, BEZEL_FACE_T - 0.2),
        )
        shell = shell.fuse(boss)

    # 4. Cut M2.5 pilot bores (starting at Z=2.2 so room-face stays spotless!)
    for hx, hy in HOLES_XY:
        pilot = Part.makeCylinder(
            BOSS_PILOT_R, PCB_SEAT_Z - 2.2 + 0.5,
            FreeCAD.Vector(hx, hy, 2.2),
        )
        shell = shell.cut(pilot)

    # 5. Cut PIR aperture (U4 at PIR_XY, Ø 11.6 mm + 0.8 mm x 45° bevel on room face)
    pir_r = 5.8
    pir_hole = Part.makeCylinder(pir_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5))
    pir_bevel = Part.makeCone(pir_r + 0.8, pir_r, 0.8, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0))
    shell = shell.cut(pir_hole).cut(pir_bevel)

    # 6. Cut VEML7700 Lux aperture (U6 at LUX_XY, Ø 4.5 mm + 0.6 mm x 45° bevel)
    lux_r = 2.25
    lux_hole = Part.makeCylinder(lux_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5))
    lux_bevel = Part.makeCone(lux_r + 0.6, lux_r, 0.6, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0))
    shell = shell.cut(lux_hole).cut(lux_bevel)

    # 7. Cut 4x discreet architectural AQ convection slots over U7 (CO2) & U8 (VOC)
    # Located in y = +7.5..+18.5, x = -11..+15 (completely clear of radar U5, PIR U4, and H3/H4)
    for sy in (8.5, 12.0, 15.5):
        slot = make_pill_prism(1.5, sy, length=18.0, width=1.8, z0=-0.5, h=BEZEL_FACE_T + 1.5)
        shell = shell.cut(slot)

    return shell.removeSplitter()


def make_retention_wing(angle_deg):
    """Support-free 45° compliant PETG retention wing for 60-68 mm SDK drywall."""
    # Sweeps outward at 45° from Z=3.0 (R=29.0) to R=35.0 (Z=9.0), then tapers back to R=31.0 at Z=17.5
    w = 7.5
    t = 1.9  # 3 perimeters on 0.6 mm nozzle for springy PETG flex
    pts = [
        FreeCAD.Vector(BODY_OD_R - 0.8, -w / 2.0, 2.5),
        FreeCAD.Vector(BODY_OD_R + 5.7, -w / 2.0, 9.0),
        FreeCAD.Vector(BODY_OD_R + 5.7, -w / 2.0, 11.0),
        FreeCAD.Vector(BODY_OD_R + 2.5, -w / 2.0, 17.5),
        FreeCAD.Vector(BODY_OD_R + 2.5 - t, -w / 2.0, 17.5),
        FreeCAD.Vector(BODY_OD_R + 5.7 - t, -w / 2.0, 10.6),
        FreeCAD.Vector(BODY_OD_R + 5.7 - t, -w / 2.0, 9.4),
        FreeCAD.Vector(BODY_OD_R - 0.8, -w / 2.0, 2.5 + t),
        FreeCAD.Vector(BODY_OD_R - 0.8, -w / 2.0, 2.5),
    ]
    solid = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0, w, 0))
    solid.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), angle_deg)
    return solid


def build_ceiling_body():
    """Build Part 2: Ceiling_Body (rear-face down at Z=0, recessed in Ø 60-68 mm SDK hole)."""
    # 1. Main recessed cup with 0.8 mm x 45° bottom chamfer (anti-elephant's foot)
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

    # 2. Add 3x compliant PETG drywall retention wings (45° support-free)
    for ang in WING_ANGLES:
        body = body.fuse(make_retention_wing(ang))

    # 3. Cut 3x bayonet L-slots in upper barrel wall (receives Front_Bezel lugs when flipped onto Body)
    # When Front_Bezel (Z_bezel=0..14.5) mates into Ceiling_Body (Z_body=24 down to 9.5):
    # Bezel lug Z_bezel=10.5..13.5 sits at Z_body = (BODY_H + BEZEL_FLANGE_H) - Z_bezel = 28.0 - Z_bezel -> 14.5..17.5
    slot_z_bot = 13.8
    slot_z_top = 17.8
    for ang in LUG_ANGLES:
        # Vertical entry chute from top rim Z=BODY_H down to slot_z_bot
        entry_w = 2.0 * BODY_ID_R * math.sin(math.radians((LUG_ARC_DEG + 3.0) / 2.0))
        chute = Part.makeBox(
            5.0, entry_w, BODY_H - slot_z_bot + 1.0,
            FreeCAD.Vector(BODY_ID_R - 0.5, -entry_w / 2.0, slot_z_bot),
        )
        chute.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.cut(chute)

        # Horizontal locking channel (20° clockwise) with 45° peaked roof for support-free printing
        for step in range(9):
            a_step = ang + step * 2.5
            seg = Part.makeBox(
                5.0, 2.8, slot_z_top - slot_z_bot,
                FreeCAD.Vector(BODY_ID_R - 0.5, -1.4, slot_z_bot),
            )
            seg.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), a_step)
            body = body.cut(seg)

    # 4. Cut 2x zip-tie strain-relief slots on rear flange (opposite sides)
    for ang in (0.0, 180.0):
        zt = Part.makeBox(2.8, 2.5, BODY_REAR_T + 1.0, FreeCAD.Vector(BODY_REAR_HOLE_R + 0.9, -1.25, -0.5))
        zt.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang)
        body = body.cut(zt)

    return body.removeSplitter()


def build_pcb_mockup_for_fitment():
    """Approximate 3D PCB + sensors + Loxone 200358 clamp in Front_Bezel assembly coordinates."""
    # PCB sits at Z = PCB_SEAT_Z .. PCB_SEAT_Z + PCB_THICK
    pcb = Part.makeCylinder(PCB_DIA / 2.0, PCB_THICK, FreeCAD.Vector(0, 0, PCB_SEAT_Z))
    # Subtract the 4 M2.5 mounting holes so standoffs don't count as collisions (standoffs stop at PCB_SEAT_Z anyway)
    # Top-side (room-facing, -Z from PCB_SEAT_Z) sensors:
    pir = Part.makeCylinder(5.45, 10.2, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 10.2))
    radar = Part.makeBox(22.0, 16.0, 5.5, FreeCAD.Vector(RADAR_XY[0] - 11.0, RADAR_XY[1] - 8.0, PCB_SEAT_Z - 5.5))
    lux = Part.makeBox(6.8, 2.35, 1.2, FreeCAD.Vector(LUX_XY[0] - 3.4, LUX_XY[1] - 1.175, PCB_SEAT_Z - 1.2))
    co2 = Part.makeBox(10.1, 10.1, 6.5, FreeCAD.Vector(CO2_XY[0] - 5.05, CO2_XY[1] - 5.05, PCB_SEAT_Z - 6.5))
    voc = Part.makeBox(2.5, 2.5, 1.0, FreeCAD.Vector(VOC_XY[0] - 1.25, VOC_XY[1] - 1.25, PCB_SEAT_Z - 1.0))
    # Bottom-side (ceiling-facing, +Z above PCB_SEAT_Z + PCB_THICK): Loxone 200358 clamp on J1
    clamp = Part.makeBox(13.0, 10.0, 16.0, FreeCAD.Vector(CLAMP_XY[0] - 6.5, CLAMP_XY[1] - 5.0, PCB_SEAT_Z + PCB_THICK))
    return pcb.fuse(pir).fuse(radar).fuse(lux).fuse(co2).fuse(voc).fuse(clamp)


def verify_and_export(name, shape):
    assert shape.isValid(), f"{name}: invalid B-Rep shape"
    assert shape.isClosed(), f"{name}: shape is not closed"
    assert shape.Volume > 100.0, f"{name}: unexpectedly small volume {shape.Volume}"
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
    pcb_mock = build_pcb_mockup_for_fitment()

    # Mathematical fitment & zero-interference verification
    inter_bezel = bezel.common(pcb_mock).Volume
    print(f"FITMENT CHECK Front_Bezel vs PCB+Sensors+Clamp: overlap = {inter_bezel:.4f} mm3")
    assert inter_bezel < 1e-3, f"Interference between Front_Bezel and PCB assembly: {inter_bezel} mm3"

    # Assemble Ceiling_Body onto Front_Bezel (flipped 180° around X, seated at Z = BEZEL_FLANGE_H + BODY_H)
    body_asm = body.copy()
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    body_asm.translate(FreeCAD.Vector(0, 0, BEZEL_FLANGE_H + BODY_H))
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 15.0)  # Locked bayonet position
    inter_body_pcb = body_asm.common(pcb_mock).Volume
    print(f"FITMENT CHECK Ceiling_Body vs PCB+Sensors+Clamp: overlap = {inter_body_pcb:.4f} mm3")
    assert inter_body_pcb < 1e-3, f"Interference between Ceiling_Body and PCB assembly: {inter_body_pcb} mm3"

    for name, shp in (
        ("Front_Bezel", bezel),
        ("Ceiling_Body", body),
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
