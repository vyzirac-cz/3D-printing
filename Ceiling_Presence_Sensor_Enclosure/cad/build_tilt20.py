#!/usr/bin/env python3
"""Parametric FreeCAD 26.3 CAD generator for 20° Tilted Eyeball Bezel (Corner-by-Door Rooms).

Designed specifically for corner-by-door rooms (e.g., Hrabová Pokoj 104 & 105: 3.47 x 4.01 m, H = 2.50 m):
- 100% support-free 2-piece eyeball design (both parts printed FLAT on Z = 0!):
  1. Front_Bezel_Tilt20_Ring: Flush Ø 90.0 mm Philips-matched ceiling trim + vertical Ø 53.6 mm bayonet barrel
     (locks 1:1 into the exact same Ø 70 mm Ceiling_Body + PR4540 steel springs!) with an internal 20° seating shelf.
  2. Tilt20_PCB_Cradle: Flat-printed 1.25 mm RF radome + PIR/Lux/24mm AQ cutouts + 4x M2.5 PCB standoffs;
     drops into Front_Bezel_Tilt20_Ring from the rear at an exact 20° tilt (tilting PIR + 24 GHz radar + Lux + AQ together!).
- Zero-interference mathematically verified against the 20°-tilted 50.0 mm PCB + sensors + Loxone 200358 clamp.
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
BEZEL_FLANGE_R = 45.0        # Ø 90.0 mm trim ring
BEZEL_FLANGE_H = 4.0
BEZEL_BARREL_OD_R = 26.8     # Ø 53.6 mm bayonet barrel (mates 1:1 with Ceiling_Body!)
RING_ID_R = 25.45            # Ø 50.9 mm inner bore (clears 20°-tilted 50 mm PCB & cradle!)
RING_H = 22.0                # Taller barrel to cleanly house the 20° tilted cradle

LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.9
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 10.5
LUG_Z_TOP = 13.5

# PCB local coordinates (matching build_pcb.py px - 100, py - 100)
H_ANGLES_DEG = [-115.0, -52.0, 152.0, 22.0]
HOLES_XY = [(22.0 * math.cos(math.radians(a)), 22.0 * math.sin(math.radians(a))) for a in H_ANGLES_DEG]
PIR_XY = (-15.5, -6.5)
RADAR_XY = (1.0, -7.5)
LUX_XY = (-1.5, -21.8)
CO2_XY = (11.0, 8.5)
VOC_XY = (-8.0, 9.0)
CLAMP_XY = (0.0, 17.0)

CRADLE_FACE_T = 1.25
CRADLE_OD_R = 24.85          # Ø 49.7 mm (clears Ø 50.9 mm ring at 20° around Z=5.1 mm midplane!)
CRADLE_WALL_T = 1.35
PCB_SEAT_Z = 10.2
BOSS_OD_R = 2.3
BOSS_PILOT_R = 1.1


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
    """Part A: Flush Ø 90 mm trim ring + Ø 53.6 mm bayonet barrel with 20° internal eyeball seat (Z=0 flat!)."""
    # Revolve outer flange + vertical barrel + 45°-chamfered inner eyeball aperture (no beam shadowing!)
    prof = [
        FreeCAD.Vector(RING_ID_R - 1.4, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R - 2.0, 0.0, 0.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, 2.0),
        FreeCAD.Vector(BEZEL_FLANGE_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, BEZEL_FLANGE_H),
        FreeCAD.Vector(BEZEL_BARREL_OD_R, 0.0, RING_H),
        FreeCAD.Vector(RING_ID_R, 0.0, RING_H),
        FreeCAD.Vector(RING_ID_R, 0.0, 1.4),
        FreeCAD.Vector(RING_ID_R - 1.4, 0.0, 0.0),
    ]
    ring = Part.Face(Part.makePolygon(prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    for ang in LUG_ANGLES:
        ring = ring.fuse(make_bezel_lug(ang))

    # Add 20° inclined internal stop ledge (1.8 mm wide radial lip around inner bore)
    # Constructed by intersecting a solid cylinder (R=RING_ID_R+0.5) with a tilted slab at 20°,
    # then cutting a clean 45°-ramped central opening so it prints 100% support-free!
    ledge_cyl = Part.makeCylinder(RING_ID_R + 0.4, 30.0, FreeCAD.Vector(0, 0, 0))
    inner_cut = Part.makeCylinder(RING_ID_R - 2.2, 40.0, FreeCAD.Vector(0, 0, -5))
    ledge_annulus = ledge_cyl.cut(inner_cut)

    # Tilt plane pivoted around Z = 7.0 mm (so PCB top Z=11.8 stays strictly inside Ø 50.9 mm!)
    cut_above = Part.makeBox(80, 80, 40, FreeCAD.Vector(-40, -40, 0))
    cut_above.rotate(FreeCAD.Vector(0, 0, 7.0), FreeCAD.Vector(0, 1, 0), -TILT_DEG)
    cut_above.translate(FreeCAD.Vector(0, 0, 10.6))
    ledge = ledge_annulus.cut(cut_above)

    # Ensure flat bottom at Z=0
    cut_below = Part.makeBox(120, 120, 20, FreeCAD.Vector(-60, -60, -20))
    ring = ring.fuse(ledge).cut(cut_below)
    return ring.removeSplitter()


def build_tilt20_cradle():
    """Part B: Flat-printed (Z=0) 50 mm PCB sensor cradle that seats at 20° inside Front_Bezel_Tilt20_Ring."""
    # Circular disc + thin outer retaining rim (100% support-free!)
    disc = Part.makeCylinder(CRADLE_OD_R, CRADLE_FACE_T, FreeCAD.Vector(0, 0, 0))
    rim_out = Part.makeCylinder(CRADLE_OD_R, PCB_SEAT_Z + PCB_THICK, FreeCAD.Vector(0, 0, 0))
    rim_in = Part.makeCylinder(CRADLE_OD_R - CRADLE_WALL_T, PCB_SEAT_Z + PCB_THICK + 1.0, FreeCAD.Vector(0, 0, CRADLE_FACE_T))
    # Wait: PCB is Ø 50.0 mm (R = 25.0), so cradle inner pocket needs R >= 25.15 mm -> make outer rim step
    # at R = 25.15..26.2? No, cradle fits INSIDE RING_ID_R = 25.45 mm when tilted!
    # Look at the ellipse of a Ø 50.4 mm disc tilted 20°: X_half = 25.2*cos(20°) = 23.68 mm, Y_half = 25.2 mm < 25.45 mm!
    # And the PCB itself is held securely by the 4x M2.5 screws at R=22.0 mm (no thick outer wall needed around PCB!)
    # Just a crisp 2.0 mm alignment rim below the PCB (Z = 0..5.0 mm) + 4x M2.5 standoffs up to Z = 10.2 mm!
    rim_low = Part.makeCylinder(CRADLE_OD_R, 4.5, FreeCAD.Vector(0, 0, 0)).cut(
        Part.makeCylinder(CRADLE_OD_R - 1.6, 5.5, FreeCAD.Vector(0, 0, CRADLE_FACE_T))
    )
    cradle = disc.fuse(rim_low)

    # 4x M2.5 PCB standoffs at H1..H4
    for hx, hy in HOLES_XY:
        boss = Part.makeCylinder(BOSS_OD_R, PCB_SEAT_Z - CRADLE_FACE_T + 0.2, FreeCAD.Vector(hx, hy, CRADLE_FACE_T - 0.2))
        cradle = cradle.fuse(boss)
    for hx, hy in HOLES_XY:
        pilot = Part.makeCylinder(BOSS_PILOT_R, PCB_SEAT_Z - 2.2 + 0.5, FreeCAD.Vector(hx, hy, 2.2))
        cradle = cradle.cut(pilot)

    # PIR aperture (Ø 11.6 mm + 0.8 mm bevel)
    pir_r = 5.8
    cradle = cradle.cut(Part.makeCylinder(pir_r, CRADLE_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5)))
    cradle = cradle.cut(Part.makeCone(pir_r + 0.8, pir_r, 0.8, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0)))

    # VEML7700 Lux aperture (Ø 4.5 mm + 0.6 mm bevel)
    lux_r = 2.25
    cradle = cradle.cut(Part.makeCylinder(lux_r, CRADLE_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5)))
    cradle = cradle.cut(Part.makeCone(lux_r + 0.6, lux_r, 0.6, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0)))

    # 3x 24 mm AQ convection slots over U7 (CO2) & U8 (VOC)
    for sy in (8.5, 12.0, 15.5):
        cradle = cradle.cut(make_pill_prism(1.5, sy, length=24.0, width=1.8, z0=-0.5, h=CRADLE_FACE_T + 1.5))

    return cradle.removeSplitter()


def build_pcb_mockup():
    pcb = Part.makeCylinder(PCB_DIA / 2.0, PCB_THICK, FreeCAD.Vector(0, 0, PCB_SEAT_Z))
    pir = Part.makeCylinder(5.45, 10.2, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], PCB_SEAT_Z - 10.2))
    radar = Part.makeBox(22.0, 16.0, 5.5, FreeCAD.Vector(RADAR_XY[0] - 11.0, RADAR_XY[1] - 8.0, PCB_SEAT_Z - 5.5))
    lux = Part.makeBox(6.8, 2.35, 1.2, FreeCAD.Vector(LUX_XY[0] - 3.4, LUX_XY[1] - 1.175, PCB_SEAT_Z - 1.2))
    co2 = Part.makeBox(10.1, 10.1, 6.5, FreeCAD.Vector(CO2_XY[0] - 5.05, CO2_XY[1] - 5.05, PCB_SEAT_Z - 6.5))
    voc = Part.makeBox(2.5, 2.5, 1.0, FreeCAD.Vector(VOC_XY[0] - 1.25, VOC_XY[1] - 1.25, PCB_SEAT_Z - 1.0))
    clamp = Part.makeBox(13.0, 10.0, 16.0, FreeCAD.Vector(CLAMP_XY[0] - 6.5, CLAMP_XY[1] - 5.0, PCB_SEAT_Z + PCB_THICK))
    return pcb.fuse(pir).fuse(radar).fuse(lux).fuse(co2).fuse(voc).fuse(clamp)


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
    pcb = build_pcb_mockup()

    # Verify zero interference between cradle and PCB+sensors+clamp
    ov_cradle = cradle.common(pcb).Volume
    print(f"FITMENT Tilt20_PCB_Cradle vs PCB+Sensors+Clamp: overlap = {ov_cradle:.4f} mm3")
    assert ov_cradle < 1e-3, f"Overlap cradle/pcb: {ov_cradle}"

    # Verify 20°-tilted cradle+PCB fits cleanly inside Front_Bezel_Tilt20_Ring (pivoted around Z=7.0 mm)
    pcb_tilted = pcb.copy()
    pcb_tilted.rotate(FreeCAD.Vector(0, 0, 7.0), FreeCAD.Vector(0, 1, 0), -TILT_DEG)
    pcb_tilted.translate(FreeCAD.Vector(0, 0, 10.6))
    ov_ring = ring.common(pcb_tilted).Volume
    print(f"FITMENT Front_Bezel_Tilt20_Ring vs 20°-Tilted PCB+Sensors+Clamp: overlap = {ov_ring:.4f} mm3")
    assert ov_ring < 1e-3, f"Overlap ring/tilted_pcb: {ov_ring}"

    for name, shp in (("Front_Bezel_Tilt20_Ring", ring), ("Tilt20_PCB_Cradle", cradle)):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shp
    doc.recompute()
    doc.saveAs(str(CAD_DIR / "ceiling_enclosure_tilt20.FCStd"))
    print("Saved ceiling_enclosure_tilt20.FCStd")


if __name__ == "__main__":
    main()
