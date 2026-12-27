#!/usr/bin/env python3
"""Parametric FreeCAD CAD generator for Ceiling Presence + AQ Sensor v3.2 Enclosure.

Matched 1:1 to:
- PCB: vyzirac-cz/ceiling-presence-sensor branch `feat/v3-llmcad-redesign` (`v3.2`, Ø 49.8 mm 1-sided PCB)
- Spring: **1× real one-piece Bohemia-Design `PR4540` (`45 × 24 × 19 mm`, `p-10298`, `Ø 10 mm` center hole)**
  galvanized steel U-bridge with integrated side torsion coils (NO disassembly needed!).
- Mount: `1× M5 × 12 mm` screw + `M5 DIN 9021 Ø 15 mm` wide fender washer + `M5` hex nut in recessed pocket.

Two 100% flat-printable, zero-support PETG parts (Prusa CORE One 0.6 mm ObXidian):
1. `Front_Bezel_v3`: Ø 90 mm trim, 3× M2.5 bosses, stepped hot/cold thermal baffle, USB-C pocket,
   integrated snap-fit retention for plugged-in 22.0 × 16.0 mm HLK-LD2410C-P radar.
2. `Ceiling_Body_v3`: Printed bayonet-rim DOWN at Z_print = 0 (`Z_world = Z_print + 4.0`, locked at
   `BAYONET_LOCK_DEG = +17.5°` — zero X-flip!), zero-support 45° arch rising to a narrow `41.4 × 24.0 mm`
   top bridge sized strictly inside the 45 mm `PR4540` U-bracket (`~60 mm` total width < `Ø 70 mm` SDK cutout).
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

BOARD_STEP_PATH = Path("/home/vyzirac/git/ceiling-presence-sensor-v3/deliverables/board.step")

# ==============================================================================
# PARAMETRIC DIMENSIONS (all mm) — Matched 1:1 to v3.2 board.json & PR4540
# ==============================================================================
PCB_DIA = 49.8
PCB_R = PCB_DIA / 2.0                # 24.90 mm
PCB_THICK = 1.6
PCB_RADIAL_CLEAR = 0.35
PCB_POCKET_R = PCB_R + PCB_RADIAL_CLEAR  # 25.25 mm (Ø 50.5 mm pocket)

# v3.2 sensor & mounting hole XY relative to PCB center (24.9, 24.9)
PIR_XY   = (9.4 - 24.9, 22.0 - 24.9)      # U4 EKMC1601111 (-15.50, -2.90)
LUX_XY   = (16.4 - 24.9, 7.4 - 24.9)      # U6 VEML6030    (-8.50, -17.50)
CO2_XY   = (10.8 - 24.9, 34.0 - 24.9)     # U7 SCD40-D-R2  (-14.10, +9.10)
VOC_XY   = (11.6 - 24.9, 12.2 - 24.9)     # U8 SGP41-D-R4  (-13.30, -12.70)

MH1_XY   = (16.4 - 24.9, 43.8 - 24.9)     # (-8.50, +18.90)
MH2_XY   = (33.4 - 24.9,  6.1 - 24.9)     # (+8.50, -18.80)
MH3_XY   = (42.8 - 24.9, 13.8 - 24.9)     # (+17.90, -11.10)

# U5 rotated 180.0° at [28.6, 16.0, 180.0] -> HLK-LD2410C-P (22.0 × 16.0 × 1.6 mm)
RADAR_X0, RADAR_X1 = -7.30, +14.70
RADAR_Y0, RADAR_Y1 = -10.40, +5.60
RADAR_Z0, RADAR_Z1 = 2.15, 3.75

# Front Bezel (printed room-face DOWN at Z = 0)
BEZEL_FLANGE_R = 45.0                # Ø 90.0 mm trim ring
BEZEL_FLANGE_H = 4.0
BEZEL_FACE_T = 1.25                  # 1.25 mm solid RF radome
BEZEL_BARREL_OD_R = 27.1             # Ø 54.2 mm outer bayonet barrel
BEZEL_BARREL_H = 16.5
PCB_SEAT_Z = 12.2                    # F.Cu solder-mask rests at Z=12.25 mm

# Bayonet lugs (Z_world = [10.10..14.40] -> Z_print in Ceiling_Body_v3 = Z_world - 4.0 = [6.10..10.40])
LUG_ANGLES = [30.0, 150.0, 270.0]
LUG_RADIAL_PROTRUSION = 1.9
LUG_ARC_DEG = 12.0
LUG_Z_BOT = 12.0
LUG_Z_TOP = 14.4

# Ceiling Body v3 (printed bayonet-rim DOWN at Z_print = 0; Z_world = Z_print + 4.0)
BODY_ID_R = 27.45                    # 0.35 mm radial clearance around Bezel barrel
BODY_OD_R = 29.8
BODY_CYL_H = 13.0                    # Bayonet cylinder Z_print = [0.0..13.0] -> Z_world = [4.0..17.0] (> 16.5 bezel!)
BAYONET_LOCK_DEG = 17.5              # Positive Z twist locks lugs cleanly into tracks
BRIDGE_BODY_DEG = -17.5              # World angle = -17.5 + 17.5 = 0.0° (East-West, perpendicular to J1 at +Y!)
BRIDGE_OFF_Y = -3.2                  # Shift bridge -3.2 mm South -> 100% open sky above J1 + TFMC 1,5/4-ST-3,5 plug!
BRIDGE_Z_TOP = 50.0                  # Z_world = 54.0 mm (PR4540 legs end at 36.2 mm -> U3 RF >= 15.0 mm on 20°!)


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


def make_real_pr4540_solid(world_angle_deg=None, off_y=None):
    """Exact 3D envelope of 1× Bohemia-Design PR4540 (45 × 24 × 19 mm, p-10298, Ø 10 mm hole).

    Seated on top of Ceiling_Body_v3 offset bridge deck (Z_world = 54.0 mm, Y_offset = -3.2 mm).
    """
    if world_angle_deg is None:
        world_angle_deg = BRIDGE_BODY_DEG + BAYONET_LOCK_DEG  # 0.0°
    if off_y is None:
        off_y = BRIDGE_OFF_Y
    z_deck = BRIDGE_Z_TOP + BEZEL_FLANGE_H  # 54.0 mm
    t = 1.2
    w_x = 45.0
    w_y = 24.0
    leg_h = 19.0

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

    pr = top_plate.fuse(leg_l).fuse(leg_r).fuse(coil_l).fuse(coil_r).fuse(washer).fuse(screw_hd)
    pr.translate(FreeCAD.Vector(0.0, off_y, 0.0))
    pr.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), world_angle_deg)
    return pr


def build_front_bezel_v3():
    """Front_Bezel_v3: Ø 90 mm trim, 3× M2.5 bosses, stepped thermal baffle, USB-C pocket, radar snap-fit."""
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

    pocket_cyl = Part.makeCylinder(PCB_POCKET_R + 0.05, BEZEL_BARREL_H, FreeCAD.Vector(0, 0, 0))

    # 1. 3× M2.5 self-tapping PCB standoff bosses at MH1, MH2, MH3
    boss_h = PCB_SEAT_Z - BEZEL_FACE_T
    for mx, my in (MH1_XY, MH2_XY, MH3_XY):
        boss = Part.makeCylinder(2.05, boss_h, FreeCAD.Vector(mx, my, BEZEL_FACE_T))
        bore = Part.makeCylinder(1.10, 9.0, FreeCAD.Vector(mx, my, 3.50))
        shell = shell.fuse(boss.common(pocket_cyl)).cut(bore)

    # 2. Stepped thermal baffle wall aligned to v3.2 dual milled PCB slots (X = [-8.75, -7.65])
    baffle_base = Part.makeBox(1.10, 37.5, PCB_SEAT_Z - 1.65 - BEZEL_FACE_T,
                               FreeCAD.Vector(-8.75, -13.5, BEZEL_FACE_T))
    shell = shell.fuse(baffle_base.common(pocket_cyl))

    upper_tongue = Part.makeBox(0.60, 12.2, 1.60, FreeCAD.Vector(-8.65, -9.70, 10.55))
    lower_tongue = Part.makeBox(0.60, 8.0, 1.60, FreeCAD.Vector(-8.25, +5.50, 10.55))
    shell = shell.fuse(upper_tongue.common(pocket_cyl)).fuse(lower_tongue.common(pocket_cyl))

    # 2b. Dedicated cold-zone PETG retention cradle for decoupled SCD40/SCD41 breakout (~13.5×13.5 mm PCB, wired to J2)
    #     Uses curved -X inner barrel wall as outer stop + low L-corner stops Z = [1.25..4.65 mm] (14.0×14.0 mm clearance).
    #     Leaves Z > 5.0 mm open so direct J2 header mounting ALSO stays 100% compatible!
    scd_stops = [
        # Bottom-right L-stop (clear of PIR R=5.8 at Y<=2.9 and thermal baffle at X=-8.75)
        Part.makeBox(4.0, 1.0, 3.4, FreeCAD.Vector(-13.0, +3.1, BEZEL_FACE_T)),
        Part.makeBox(1.0, 3.8, 3.4, FreeCAD.Vector(-10.0, +3.1, BEZEL_FACE_T)),
        # Top-right L-stop (clear of MH1 boss Y>=16.65 and baffle X=-8.75)
        Part.makeBox(4.0, 1.0, 3.4, FreeCAD.Vector(-13.0, +15.3, BEZEL_FACE_T)),
        Part.makeBox(1.0, 3.8, 3.4, FreeCAD.Vector(-10.0, +12.5, BEZEL_FACE_T)),
        # Left top/bottom retaining tabs (keeps SCD40 flush against curved cold wall)
        Part.makeBox(3.5, 1.0, 3.4, FreeCAD.Vector(-22.8, +3.1, BEZEL_FACE_T)),
        Part.makeBox(3.5, 1.0, 3.4, FreeCAD.Vector(-20.0, +15.3, BEZEL_FACE_T)),
    ]
    # 0.6 mm corner airflow standoff ribs over the 3 front convection pill slots (Y=+6.5/+9.5/+12.5)
    for sx, sy in ((-21.8, +4.4), (-11.4, +4.4), (-20.4, +14.0), (-11.4, +14.0)):
        scd_stops.append(Part.makeBox(1.2, 1.2, 0.6, FreeCAD.Vector(sx, sy, BEZEL_FACE_T)))
    scd_cradle = scd_stops[0]
    for st in scd_stops[1:]:
        scd_cradle = scd_cradle.fuse(st)
    shell = shell.fuse(scd_cradle.common(pocket_cyl))

    # 3. Integrated snap-fit retention for HLK-LD2410C-P (22.0 × 16.0 × 1.6 mm at Z = 2.15..3.75 mm)
    for px, py in ((RADAR_X0 + 0.4, RADAR_Y0 + 0.4), (RADAR_X1 - 2.4, RADAR_Y0 + 0.4), (RADAR_X1 - 2.4, RADAR_Y1 - 2.4)):
        pad = Part.makeBox(2.0, 2.0, RADAR_Z0 - 0.15 - BEZEL_FACE_T, FreeCAD.Vector(px, py, BEZEL_FACE_T))
        shell = shell.fuse(pad)

    r_post = Part.makeBox(1.40, 8.00, 5.10 - BEZEL_FACE_T, FreeCAD.Vector(RADAR_X1 + 0.25, -4.50, BEZEL_FACE_T))
    r_nib = Part.makeBox(0.40, 6.00, 0.60, FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 3.95))
    r_lead = Part.Face(Part.makePolygon([
        FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 4.55),
        FreeCAD.Vector(RADAR_X1 + 0.25, -3.50, 4.55),
        FreeCAD.Vector(RADAR_X1 + 0.25, -3.50, 5.10),
        FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 4.55),
    ])).extrude(FreeCAD.Vector(0, 6.00, 0))
    shell = shell.fuse(r_post).fuse(r_nib).fuse(r_lead)

    y_post = Part.makeBox(5.40, 1.40, 5.10 - BEZEL_FACE_T, FreeCAD.Vector(+1.00, RADAR_Y1 + 0.25, BEZEL_FACE_T))
    y_nib = Part.makeBox(4.00, 0.40, 0.60, FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 3.95))
    y_lead = Part.Face(Part.makePolygon([
        FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 4.55),
        FreeCAD.Vector(+1.70, RADAR_Y1 + 0.25, 4.55),
        FreeCAD.Vector(+1.70, RADAR_Y1 + 0.25, 5.10),
        FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 4.55),
    ])).extrude(FreeCAD.Vector(4.00, 0, 0))
    shell = shell.fuse(y_post).fuse(y_nib).fuse(y_lead)

    # 4. North J3 USB-C overhang relief pocket
    usbc_pocket = Part.makeBox(10.8, 9.2, 8.4, FreeCAD.Vector(-5.4, -25.85, 8.2))
    shell = shell.cut(usbc_pocket)

    # 5. Cold-half room-facing apertures
    pir_r = 5.8
    shell = shell.cut(Part.makeCylinder(pir_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5)))
    shell = shell.cut(Part.makeCone(pir_r + 0.8, pir_r, 0.8, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0)))

    lux_r = 2.25
    shell = shell.cut(Part.makeCylinder(lux_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5)))
    shell = shell.cut(Part.makeCone(lux_r + 0.6, lux_r, 0.6, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0)))

    for sy in (+6.5, +9.5, +12.5):
        shell = shell.cut(make_pill_prism(-14.5, sy, length=10.0, width=1.8, z0=-0.5, h=BEZEL_FACE_T + 1.5))
    for sy in (-13.5, -10.8):
        shell = shell.cut(make_pill_prism(-14.0, sy, length=8.0, width=1.6, z0=-0.5, h=BEZEL_FACE_T + 1.5))

    # 5b. Local recessed 0.60 mm PETG RF radome window over HLK-LD2410C-P antenna array (openEMS: 2.00 -> 0.72 dB 2-way!)
    #     Flush exterior (Z=0.0..0.60 solid = 3 layers @ 0.20mm); clears all 3 Z-rest pads, baffle & snap posts.
    radome_win = Part.makeBox(16.4, 12.4, 1.0, FreeCAD.Vector(-4.4, -7.8, 0.60))
    shell = shell.cut(radome_win)

    # 6. Warm-side exhaust vents
    for ang_deg in (-22.0, +22.0, +48.0):
        vent = Part.makeBox(8.0, 4.5, 4.0, FreeCAD.Vector(23.0, -2.25, BEZEL_BARREL_H - 3.5))
        vent.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang_deg)
        shell = shell.cut(vent)

    # 7. East RF antenna relief notch
    rf_notch = Part.makeBox(9.0, 14.4, 7.8, FreeCAD.Vector(20.0, -7.2, PCB_SEAT_Z - 2.9))
    shell = shell.cut(rf_notch)

    return shell.removeSplitter()


def build_ceiling_body_v3():
    """Ceiling_Body_v3 for 1× real one-piece Bohemia-Design PR4540 (45×24×19 mm, Ø 10 mm hole).

    Printed bayonet-rim DOWN at Z_print = 0 (Z_world = Z_print + 4.0, zero X-flip, 0 supports!).
    """
    # 1. Bayonet cylinder (Z_print = 0.0 .. 13.5 mm -> Z_world = 4.0 .. 17.5 mm)
    prof = [
        FreeCAD.Vector(BODY_ID_R, 0.0, 0.0),
        FreeCAD.Vector(BODY_OD_R, 0.0, 0.0),
        FreeCAD.Vector(BODY_OD_R, 0.0, BODY_CYL_H),
        FreeCAD.Vector(BODY_ID_R, 0.0, BODY_CYL_H),
        FreeCAD.Vector(BODY_ID_R, 0.0, 0.0),
    ]
    body = Part.Face(Part.makePolygon(prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )

    # Smooth revolved bayonet L-slots matched strictly to Z_print = Z_world - 4.0 (lug = [6.10..10.40])
    # Rotated +BAYONET_LOCK_DEG (+17.5°) during assembly -> track sweeps [lug_ang - 22.5 - half_e .. lug_ang + half_e]
    slot_z_bot = 5.6
    slot_z_top = 10.9
    entry_arc_deg = LUG_ARC_DEG + 3.0   # 15.0°
    half_e = entry_arc_deg / 2.0        # 7.5°
    sweep_deg = 22.5 + entry_arc_deg    # 37.5°
    r_in = BODY_ID_R - 0.5
    r_out = BODY_OD_R + 1.5
    for lug_ang in LUG_ANGLES:
        chute_prof = Part.Face(Part.makePolygon([
            FreeCAD.Vector(r_in, 0.0, 0.0),
            FreeCAD.Vector(r_out, 0.0, 0.0),
            FreeCAD.Vector(r_out, 0.0, slot_z_top),
            FreeCAD.Vector(r_in, 0.0, slot_z_top),
            FreeCAD.Vector(r_in, 0.0, 0.0),
        ]))
        chute = chute_prof.revolve(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), entry_arc_deg)
        chute.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), lug_ang - half_e)
        body = body.cut(chute)

        track_prof = Part.Face(Part.makePolygon([
            FreeCAD.Vector(r_in, 0.0, slot_z_bot),
            FreeCAD.Vector(r_out, 0.0, slot_z_bot),
            FreeCAD.Vector(r_out, 0.0, slot_z_top),
            FreeCAD.Vector(r_in, 0.0, slot_z_top),
            FreeCAD.Vector(r_in, 0.0, slot_z_bot),
        ]))
        track = track_prof.revolve(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), sweep_deg)
        track.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), lug_ang + half_e - sweep_deg)
        body = body.cut(track)

    # 2. Zero-support 45° arch offset -3.2 mm South (Y=[-15.2, +8.8]) along East-West (0.0° locked world angle)
    # -> Leaves 100% open sky above J1 + full 15.4×15.7×26 mm TFMC 1,5/4-ST-3,5 plug at Y=[+9.85, +25.55]!
    arch_pts = [
        FreeCAD.Vector(-25.5, 0.0, 12.6),
        FreeCAD.Vector(-25.5, 0.0, 17.8),
        FreeCAD.Vector(-20.7, 0.0, 22.6),
        FreeCAD.Vector(-20.7, 0.0, BRIDGE_Z_TOP),
        FreeCAD.Vector(+20.7, 0.0, BRIDGE_Z_TOP),
        FreeCAD.Vector(+20.7, 0.0, 22.6),
        FreeCAD.Vector(+25.5, 0.0, 17.8),
        FreeCAD.Vector(+25.5, 0.0, 12.6),
        FreeCAD.Vector(+23.4, 0.0, 12.6),
        FreeCAD.Vector(+23.4, 0.0, 17.8),
        FreeCAD.Vector(+17.0, 0.0, 24.2),
        FreeCAD.Vector(+17.0, 0.0, 33.2),
        FreeCAD.Vector(+7.0,  0.0, 43.2),   # Exact 45° vaulted inner gusset (0 supports!)
        FreeCAD.Vector(-7.0,  0.0, 43.2),   # Short 14.0 mm flat center ceiling
        FreeCAD.Vector(-17.0, 0.0, 33.2),
        FreeCAD.Vector(-17.0, 0.0, 24.2),
        FreeCAD.Vector(-23.4, 0.0, 17.8),
        FreeCAD.Vector(-23.4, 0.0, 12.6),
        FreeCAD.Vector(-25.5, 0.0, 12.6),
    ]
    arch = Part.Face(Part.makePolygon(arch_pts)).translated(FreeCAD.Vector(0.0, -12.0, 0.0)).extrude(
        FreeCAD.Vector(0.0, 24.0, 0.0)
    )
    # Trim cylinder inner overhang so nothing protrudes inside BODY_ID_R=27.45 below Z_print=13.0
    # Wait: at Y=-15.2, cylinder wall spans X=[22.86..25.63]; fuse a solid base collar ring on Z=[12.6..13.6]!
    arch.translate(FreeCAD.Vector(0.0, BRIDGE_OFF_Y, 0.0))
    arch = arch.cut(Part.makeCylinder(BODY_ID_R, 12.95, FreeCAD.Vector(0, 0, 0.0)))

    # Anti-rotation guide lips fused solid into top deck (local +Y edge kept <= 12.9 -> world Y <= +9.7 < 9.85 TFMC!)
    for sgn in (-1.0, 1.0):
        outer_y = 12.9 if sgn > 0 else 13.4
        pts_lip = [
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * 11.4, BRIDGE_Z_TOP - 2.2),
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * 12.0, BRIDGE_Z_TOP - 2.2),
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * outer_y, BRIDGE_Z_TOP - 0.8),
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * outer_y, BRIDGE_Z_TOP + 1.2),
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * 12.2, BRIDGE_Z_TOP + 1.2),
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * 12.2, BRIDGE_Z_TOP),
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * 11.4, BRIDGE_Z_TOP),
            FreeCAD.Vector(-12.0, BRIDGE_OFF_Y + sgn * 11.4, BRIDGE_Z_TOP - 2.2),
        ]
        if sgn < 0:
            pts_lip = list(reversed(pts_lip))
        lip = Part.Face(Part.makePolygon(pts_lip)).extrude(FreeCAD.Vector(24.0, 0.0, 0.0))
        arch = arch.fuse(lip)

    # Centering boss (Ø 9.5 mm × 0.9 mm — strictly < 1.2 mm steel plate so M5 washer clamps STEEL, not plastic!)
    boss = Part.makeCylinder(4.75, 0.9, FreeCAD.Vector(0.0, BRIDGE_OFF_Y, BRIDGE_Z_TOP))
    arch = arch.fuse(boss)

    # Central M5 clearance bore (Ø 5.4 mm) + recessed M5 hex nut pocket (8.4 mm AF, Z=43.0..47.4 -> 2.6 mm clamp roof!)
    # Includes 0.25 mm sacrificial bridge film at Z=47.40..47.65 (pop out cleanly with M5 screw).
    m5_bore_bot = Part.makeCylinder(2.70, 5.4, FreeCAD.Vector(0.0, BRIDGE_OFF_Y, 42.0))
    m5_bore_top = Part.makeCylinder(2.70, 5.0, FreeCAD.Vector(0.0, BRIDGE_OFF_Y, 47.65))
    r_hex = 8.4 / math.sqrt(3.0)
    hex_pts = [
        FreeCAD.Vector(r_hex * math.cos(math.radians(60 * k)),
                       BRIDGE_OFF_Y + r_hex * math.sin(math.radians(60 * k)), 43.0)
        for k in range(6)
    ]
    hex_pts.append(hex_pts[0])
    nut_pocket = Part.Face(Part.makePolygon(hex_pts)).extrude(FreeCAD.Vector(0.0, 0.0, 4.4))
    arch = arch.cut(m5_bore_bot).cut(m5_bore_top).cut(nut_pocket)

    # Rotate arch to BRIDGE_BODY_DEG (-17.5°) so locked world angle = 0.0° (East-West, clear of J1!)
    arch.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), BRIDGE_BODY_DEG)
    body = body.fuse(arch)

    return body


def export_part(doc, name, shape):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    assert shape.isValid(), f"{name} B-Rep is invalid!"
    assert shape.isClosed(), f"{name} B-Rep is not closed!"
    bb = shape.BoundBox
    assert abs(bb.ZMin) < 0.05, f"{name} not flat on Z=0 (ZMin={bb.ZMin:.3f})"
    step_path = STEP_DIR / f"{name}.step"
    stl_path = STL_DIR / f"{name}.stl"
    shape.exportStep(str(step_path))
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.06, AngularDeflection=0.12)
    assert m.isSolid() and not m.hasNonManifolds(), f"{name} STL not watertight!"
    assert m.countComponents() == 1, f"{name} STL has {m.countComponents()} disconnected components!"
    m.write(str(stl_path))
    print(
        f"Exported {name}: bbox=({bb.XLength:.2f}×{bb.YLength:.2f}×{bb.ZLength:.2f} mm), "
        f"vol={shape.Volume / 1000:.2f} cm³, facets={m.CountFacets}, watertight=True"
    )
    return shape


def main():
    doc = FreeCAD.newDocument("Ceiling_Enclosure_v3")
    bezel = export_part(doc, "Front_Bezel_v3", build_front_bezel_v3())
    body  = export_part(doc, "Ceiling_Body_v3", build_ceiling_body_v3())
    doc.recompute()
    doc.saveAs(str(CAD_DIR / "ceiling_enclosure_v3.FCStd"))

    # ==========================================================================
    # STRICT REAL-STEP OCCT 3D INTERFERENCE & RF CHECK (v3.2 0° + 1× PR4540)
    # ==========================================================================
    print("\n=== REAL-STEP OCCT 3D INTERFERENCE CHECK (v3.2 0° + 1× PR4540) ===")
    assert BOARD_STEP_PATH.exists(), f"Missing real board STEP: {BOARD_STEP_PATH}"
    raw_board = Part.read(str(BOARD_STEP_PATH))

    board_placed = raw_board.copy()
    board_placed.translate(FreeCAD.Vector(-24.90, +24.90, -1.51))
    board_placed.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    board_placed.translate(FreeCAD.Vector(0.0, 0.0, PCB_SEAT_Z + 0.05))

    radar_solid = Part.makeBox(
        RADAR_X1 - RADAR_X0,
        RADAR_Y1 - RADAR_Y0,
        RADAR_Z1 - RADAR_Z0,
        FreeCAD.Vector(RADAR_X0, RADAR_Y0, RADAR_Z0),
    )

    # Assembled Ceiling_Body_v3 (bayonet-rim DOWN -> simply translate Z+4.0 & rotate Z+17.5°!)
    body_asm = body.copy()
    body_asm.translate(FreeCAD.Vector(0.0, 0.0, BEZEL_FLANGE_H))
    body_asm.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), BAYONET_LOCK_DEG)

    # Real 1× PR4540 steel U-bridge seated on offset bridge deck (Z_world = 54.0 mm, Y_off = -3.2 mm, world angle = 0.0°)
    pr4540 = make_real_pr4540_solid()
    # Phoenix Contact MC 1,5/ 4-ST-3,5 (1840382) screw-clamp mating plug + cable exit envelope above J1
    # (14.8 mm W × 11.1 mm D × 22.5 mm H above B.Cu; replaces discontinued-MOQ50 TFMC 1,5 1772634, saves ~150 Kč/unit!)
    mc15_plug = Part.makeBox(14.8, 11.1, 22.5, FreeCAD.Vector(2.9 - 7.4, 17.7 - 5.55, 17.2))
    screws = Part.makeCompound([Part.makeCylinder(2.25, 2.0, FreeCAD.Vector(mx, my, 13.85)) for mx, my in (MH1_XY, MH2_XY, MH3_XY)])
    sdk_sheet = Part.makeCylinder(60.0, 12.5, FreeCAD.Vector(0, 0, 4.0)).cut(
        Part.makeCylinder(35.0, 14.0, FreeCAD.Vector(0, 0, 3.5))
    )

    def sum_clash(solids, target, label):
        tot = 0.0
        for idx, s in enumerate(solids):
            v = target.common(s).Volume
            if v > 1e-6:
                tot += v
                bb = s.BoundBox
                print(f"    CLASH {label} solid[{idx:2d}]: {v:.6f} mm³ X[{bb.XMin:.2f},{bb.XMax:.2f}] Y[{bb.YMin:.2f},{bb.YMax:.2f}] Z[{bb.ZMin:.2f},{bb.ZMax:.2f}]")
        return tot

    n_sol = len(board_placed.Solids)
    c_bb = sum_clash(board_placed.Solids, bezel, "Board-Bezel")
    c_rad = bezel.common(radar_solid).Volume
    radar_gap = bezel.distToShape(radar_solid)[0]
    c_asm = bezel.common(body_asm).Volume
    c_body_b = sum_clash(board_placed.Solids, body_asm, "Board-Body")
    c_pr_body = body_asm.common(pr4540).Volume
    c_pr_b = sum_clash(board_placed.Solids, pr4540, "Board-PR4540")
    c_pr_sdk = pr4540.common(sdk_sheet).Volume
    c_mc15_body = body_asm.common(mc15_plug).Volume
    c_mc15_pr = pr4540.common(mc15_plug).Volume
    c_scr_body = body_asm.common(screws).Volume

    checks = [
        (f"board.step ({n_sol}) vs Front_Bezel_v3", c_bb),
        ("HLK-LD2410C-P vs Front_Bezel_v3", c_rad),
        (f"Ceiling_Body_v3 (+{BAYONET_LOCK_DEG}°) vs Front_Bezel_v3", c_asm),
        (f"board.step ({n_sol}) vs Ceiling_Body_v3", c_body_b),
        ("PR4540 (1× U-bridge) vs Ceiling_Body_v3", c_pr_body),
        (f"board.step ({n_sol}) vs PR4540", c_pr_b),
        ("PR4540 vs Ø70mm SDK (12.5 mm)", c_pr_sdk),
        ("MC 1,5/4-ST-3,5 plug+wires vs Ceiling_Body_v3", c_mc15_body),
        ("MC 1,5/4-ST-3,5 plug+wires vs PR4540", c_mc15_pr),
        ("3× M2.5 screw heads vs Ceiling_Body_v3", c_scr_body),
    ]
    grand = 0.0
    for lbl, v in checks:
        grand += v
        print(f"  FITMENT {lbl:46s}: {v:.6f} mm³")
    print(f"  HLK-LD2410C-P min_gap to Z-rest pads          : {radar_gap:.3f} mm")
    print(f"  GRAND TOTAL CLASH                             : {grand:.6f} mm³")

    # RF check: U3 East PCB antenna zone -> PR4540 steel U-bridge
    u3_ant = Part.makeBox(6.9, 13.0, 4.1, FreeCAD.Vector(18.0, -6.5, PCB_SEAT_Z - 2.5))
    dist_ant = u3_ant.distToShape(pr4540)[0]
    print(f"  RF CHECK U3 ESP32-C6 antenna -> PR4540 steel  : {dist_ant:.2f} mm (spec >= 15.0 mm)")

    assert grand < 1e-5, f"FAIL: Non-zero 3D clash: {grand:.6f} mm³"
    assert dist_ant >= 15.0, f"FAIL: U3 antenna too close to PR4540: {dist_ant:.2f} mm"
    print("ALL 0° FITMENT & RF CHECKS PASSED!")


if __name__ == "__main__":
    main()
