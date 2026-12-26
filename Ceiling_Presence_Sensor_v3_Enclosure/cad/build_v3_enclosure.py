#!/usr/bin/env python3
"""Parametric FreeCAD CAD generator for Ceiling Presence + AQ Sensor v3.1 Enclosure.

Matches vyzirac-cz/ceiling-presence-sensor branch `feat/v3-llmcad-redesign` (v3.1):
- Ø 49.8 mm 4-layer 1-sided Economic PCBA PCB (centered at origin (0, 0), F.Cu room-facing at Z = PCB_SEAT_Z).
- Dual-segment milled PCB thermal isolation slots:
    * Upper slot: x_pcb = [16.1, 17.0], y_pcb = [15.0, 27.6] -> x_rel = [-8.80, -7.90], y_rel = [-9.90, +2.70]
    * Lower slot: x_pcb = [16.5, 17.4], y_pcb = [30.2, 38.6] -> x_rel = [-8.40, -7.50], y_rel = [+5.30, +13.70]
  -> Cold sensor half: U4 PIR (-15.5, -2.9), U6 Lux (-8.5, -17.5), U7 SCD40 (-14.1, +9.1), U8 SGP41 (-13.3, -12.7).
  -> Hot MCU/Power half: U3 ESP32-C6 (+14.9, +0.1) + East antenna notch, U1 Buck (-0.3, +0.5), L1 (-4.5, -3.6),
     Q1/Q2 radar switch, J3 USB-C (0.0, -21.05), J1 Degson (+2.9, +17.7).
- 3× M2.5 self-tapping PCB standoff bosses matching v3.1 mounting holes MH1, MH2, MH3.
- Stepped thermal baffle wall clearing F.Cu passives by 1.65 mm across the routing bridge while sealing
  into both milled PCB slots via raised bare-FR4 sealing tongues.
- Integrated snap-fit retention posts + corner Z-rest pads for plugged-in 22.0 × 16.0 mm HLK-LD2410C-P
  radar module (U5 rotated 180° at (+3.70, -8.90), body extends +Y over x=[-7.30, +14.70], y=[-10.40, +5.60]).
- Verified against real exported `deliverables/board.step` + plugged-in radar + locked `Ceiling_Body_v3`
  with strict 0.000000 mm³ OCCT collision assertion across all solids.
- Reuses Philips 9290032748 Ø 90 mm trim / Ø 70 mm SDK cutout / Bohemia-Design 45 mm (PR4540, p-10298) springs.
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
# PARAMETRIC DIMENSIONS (all mm) — Matched 1:1 to v3.1 board.json
# ==============================================================================
PCB_DIA = 49.8
PCB_R = PCB_DIA / 2.0                # 24.90 mm
PCB_THICK = 1.6
PCB_RADIAL_CLEAR = 0.35
PCB_POCKET_R = PCB_R + PCB_RADIAL_CLEAR  # 25.25 mm (Ø 50.5 mm pocket)

# v3.1 sensor & mounting hole XY relative to PCB center (24.9, 24.9)
PIR_XY   = (9.4 - 24.9, 22.0 - 24.9)      # U4 EKMC1601111 (-15.50, -2.90)
LUX_XY   = (16.4 - 24.9, 7.4 - 24.9)      # U6 VEML6030    (-8.50, -17.50)
CO2_XY   = (10.8 - 24.9, 34.0 - 24.9)     # U7 SCD40-D-R2  (-14.10, +9.10)
VOC_XY   = (11.6 - 24.9, 12.2 - 24.9)     # U8 SGP41-D-R4  (-13.30, -12.70)

# 3× M2.5 mounting holes in v3.1 board.json
MH1_XY   = (16.4 - 24.9, 43.8 - 24.9)     # (-8.50, +18.90)
MH2_XY   = (33.4 - 24.9,  6.1 - 24.9)     # (+8.50, -18.80)
MH3_XY   = (42.8 - 24.9, 13.8 - 24.9)     # (+17.90, -11.10)

# U5 rotated 180.0° at [28.6, 16.0, 180.0] -> header center (+3.70, -8.90)
# Plugged-in HLK-LD2410C-P (22.0 X × 16.0 Y × 1.6 Z mm) extends +Y:
RADAR_X0, RADAR_X1 = -7.30, +14.70
RADAR_Y0, RADAR_Y1 = -10.40, +5.60
RADAR_Z0, RADAR_Z1 = 2.15, 3.75           # Bottom face at Z=2.15 mm (0.90 mm above radome!)

# Front Bezel (printed room-face DOWN at Z = 0)
BEZEL_FLANGE_R = 45.0                # Ø 90.0 mm trim ring
BEZEL_FLANGE_H = 4.0
BEZEL_FACE_T = 1.25                  # 1.25 mm solid RF radome
BEZEL_BARREL_OD_R = 27.1             # Ø 54.2 mm outer bayonet barrel
BEZEL_BARREL_H = 16.5
PCB_SEAT_Z = 12.2                    # F.Cu solder-mask rests at Z=12.25 mm (boss top Z=12.20 mm)

# Bayonet lugs (Z_bezel = [10.10, 14.40] -> when mated into Ceiling_Body_v3, Z_body = 32.0 - Z_bezel = [17.60, 21.90])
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
COIL_GAP_W = 21.0                    # Bohemia-Design 45 mm (PR4540, p-10298) coil bay
EAR_THICK = 3.2
AXLE_Z = 7.5
M3_BORE_R = 1.7
BAYONET_LOCK_DEG = 17.5              # Locked rotation angle of Ceiling_Body_v3 relative to Front_Bezel_v3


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


def build_front_bezel_v3():
    """Front_Bezel_v3: Ø 90 mm trim, 3× M2.5 bosses, stepped thermal baffle, USB-C pocket, integrated radar snap posts."""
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

    # 1. 3× M2.5 self-tapping PCB standoff bosses at MH1, MH2, MH3 (blind pilot hole Ø 2.2 mm)
    boss_h = PCB_SEAT_Z - BEZEL_FACE_T
    for mx, my in (MH1_XY, MH2_XY, MH3_XY):
        boss = Part.makeCylinder(2.25, boss_h, FreeCAD.Vector(mx, my, BEZEL_FACE_T))
        bore = Part.makeCylinder(1.10, 9.0, FreeCAD.Vector(mx, my, 3.50))
        shell = shell.fuse(boss.common(pocket_cyl)).cut(bore)

    # 2. Stepped thermal baffle wall aligned to v3.1 dual milled PCB slots (X = [-8.75, -7.65])
    # Main wall stays 1.65 mm below F.Cu (Z_max = 10.55 mm) to clear routing-bridge passives (0603/0805/SOT-23).
    baffle_base = Part.makeBox(1.10, 37.5, PCB_SEAT_Z - 1.65 - BEZEL_FACE_T,
                               FreeCAD.Vector(-8.75, -13.5, BEZEL_FACE_T))
    shell = shell.fuse(baffle_base.common(pocket_cyl))

    # Two raised bare-FR4 sealing tongues rising into the milled thermal slots only (Z = 10.55..12.15 mm)
    upper_tongue = Part.makeBox(0.60, 12.2, 1.60, FreeCAD.Vector(-8.65, -9.70, 10.55))
    lower_tongue = Part.makeBox(0.60, 8.0, 1.60, FreeCAD.Vector(-8.25, +5.50, 10.55))
    shell = shell.fuse(upper_tongue.common(pocket_cyl)).fuse(lower_tongue.common(pocket_cyl))

    # 3. Integrated snap-fit retention for HLK-LD2410C-P (22.0 × 16.0 × 1.6 mm at Z = 2.15..3.75 mm)
    # Corner Z-rest pads (away from central 24 GHz patch antennas)
    for px, py in ((RADAR_X0 + 0.4, RADAR_Y0 + 0.4), (RADAR_X1 - 2.4, RADAR_Y0 + 0.4), (RADAR_X1 - 2.4, RADAR_Y1 - 2.4)):
        pad = Part.makeBox(2.0, 2.0, RADAR_Z0 - 0.15 - BEZEL_FACE_T, FreeCAD.Vector(px, py, BEZEL_FACE_T))
        shell = shell.fuse(pad)

    # Right lateral guide + snap-catch post at X = [+14.95, +16.35], Y = [-4.50, +3.50]
    r_post = Part.makeBox(1.40, 8.00, 5.10 - BEZEL_FACE_T, FreeCAD.Vector(RADAR_X1 + 0.25, -4.50, BEZEL_FACE_T))
    r_nib = Part.makeBox(0.40, 6.00, 0.60, FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 3.95))
    r_lead = Part.Face(Part.makePolygon([
        FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 4.55),
        FreeCAD.Vector(RADAR_X1 + 0.25, -3.50, 4.55),
        FreeCAD.Vector(RADAR_X1 + 0.25, -3.50, 5.10),
        FreeCAD.Vector(RADAR_X1 - 0.15, -3.50, 4.55),
    ])).extrude(FreeCAD.Vector(0, 6.00, 0))
    shell = shell.fuse(r_post).fuse(r_nib).fuse(r_lead)

    # Far-end (+Y) anti-pullout snap post at X = [+1.00, +6.40], Y = [+5.85, +7.25]
    y_post = Part.makeBox(5.40, 1.40, 5.10 - BEZEL_FACE_T, FreeCAD.Vector(+1.00, RADAR_Y1 + 0.25, BEZEL_FACE_T))
    y_nib = Part.makeBox(4.00, 0.40, 0.60, FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 3.95))
    y_lead = Part.Face(Part.makePolygon([
        FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 4.55),
        FreeCAD.Vector(+1.70, RADAR_Y1 + 0.25, 4.55),
        FreeCAD.Vector(+1.70, RADAR_Y1 + 0.25, 5.10),
        FreeCAD.Vector(+1.70, RADAR_Y1 - 0.15, 4.55),
    ])).extrude(FreeCAD.Vector(4.00, 0, 0))
    shell = shell.fuse(y_post).fuse(y_nib).fuse(y_lead)

    # 4. North J3 USB-C overhang relief pocket (leaves >= 1.25 mm outer wall behind 270° lug)
    usbc_pocket = Part.makeBox(10.8, 9.2, 8.4, FreeCAD.Vector(-5.4, -25.85, 8.2))
    shell = shell.cut(usbc_pocket)

    # 5. Cold-half room-facing apertures (ONLY on cold sensor side!)
    pir_r = 5.8
    pir_hole = Part.makeCylinder(pir_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], -0.5))
    pir_bevel = Part.makeCone(pir_r + 0.8, pir_r, 0.8, FreeCAD.Vector(PIR_XY[0], PIR_XY[1], 0.0))
    shell = shell.cut(pir_hole).cut(pir_bevel)

    lux_r = 2.25
    lux_hole = Part.makeCylinder(lux_r, BEZEL_FACE_T + 2.0, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], -0.5))
    lux_bevel = Part.makeCone(lux_r + 0.6, lux_r, 0.6, FreeCAD.Vector(LUX_XY[0], LUX_XY[1], 0.0))
    shell = shell.cut(lux_hole).cut(lux_bevel)

    # AQ convection slots over U7 SCD40 (-14.1, +9.1) & U8 SGP41 (-13.3, -12.7)
    for sy in (+6.5, +9.5, +12.5):
        slot = make_pill_prism(-14.5, sy, length=10.0, width=1.8, z0=-0.5, h=BEZEL_FACE_T + 1.5)
        shell = shell.cut(slot)
    for sy in (-13.5, -10.8):
        slot = make_pill_prism(-14.0, sy, length=8.0, width=1.6, z0=-0.5, h=BEZEL_FACE_T + 1.5)
        shell = shell.cut(slot)

    # 6. Warm-side exhaust vents on rear barrel rim (x > 10 mm) so ESP32-C6 / Buck heat escapes straight UP
    for ang_deg in (-22.0, +22.0, +48.0):
        vent = Part.makeBox(8.0, 4.5, 4.0, FreeCAD.Vector(23.0, -2.25, BEZEL_BARREL_H - 3.5))
        vent.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang_deg)
        shell = shell.cut(vent)

    # 7. RF antenna relief notch aligned with v3.1 East PCB antenna notch (y = -7.0..+7.0)
    rf_notch = Part.makeBox(9.0, 14.4, 7.8, FreeCAD.Vector(20.0, -7.2, PCB_SEAT_Z - 2.9))
    shell = shell.cut(rf_notch)

    return shell.removeSplitter()


def build_ceiling_body_v3():
    """Ceiling_Body_v3 with Bohemia-Design 45 mm (PR4540) spring saddles & aligned bayonet L-slots."""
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

    # Bayonet L-slots matched strictly to Z_body = 32.0 - Z_bezel (lug Z_body = [17.60, 21.90])
    slot_z_bot = 17.1
    slot_z_top = 22.4
    entry_arc_deg = LUG_ARC_DEG + 3.0
    sweep_deg = 22.5 + entry_arc_deg
    entry_r_in = BODY_ID_R - 0.5
    entry_r_out = BODY_ID_R + 4.5
    for lug_ang in LUG_ANGLES:
        # Body is flipped (rotate_X 180 deg) during assembly, which mirrors angles: body phi -> bezel -phi.
        # Entry chute sits at -lug_ang; smooth revolved arc sweeps [ang - entry_arc/2 .. ang + 22.5 + entry_arc/2].
        ang = -lug_ang
        chute_prof = Part.Face(Part.makePolygon([
            FreeCAD.Vector(entry_r_in, 0.0, slot_z_bot),
            FreeCAD.Vector(entry_r_out, 0.0, slot_z_bot),
            FreeCAD.Vector(entry_r_out, 0.0, BODY_H + 1.0),
            FreeCAD.Vector(entry_r_in, 0.0, BODY_H + 1.0),
            FreeCAD.Vector(entry_r_in, 0.0, slot_z_bot),
        ]))
        chute = chute_prof.revolve(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), entry_arc_deg)
        chute.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang - entry_arc_deg / 2.0)
        body = body.cut(chute)

        track_prof = Part.Face(Part.makePolygon([
            FreeCAD.Vector(entry_r_in, 0.0, slot_z_bot),
            FreeCAD.Vector(entry_r_out, 0.0, slot_z_bot),
            FreeCAD.Vector(entry_r_out, 0.0, slot_z_top),
            FreeCAD.Vector(entry_r_in, 0.0, slot_z_top),
            FreeCAD.Vector(entry_r_in, 0.0, slot_z_bot),
        ]))
        track = track_prof.revolve(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), sweep_deg)
        track.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), ang - entry_arc_deg / 2.0)
        body = body.cut(track)

    return body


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


def build_spring_bushing_v3():
    """Spring_Bushing_v3 (print 2x): Ø 9.4 x 20.4 mm PETG sleeve centering PR4540/PR7050 Ø 10 mm coil on M3x30 bolt."""
    bushing_od_r = 4.70   # Ø 9.4 mm (fits Ø 10 mm steel spring center bore with 0.3 mm radial clearance)
    bushing_id_r = 1.70   # Ø 3.4 mm (M3 bolt clearance)
    bushing_len = 20.4    # Fits 21.0 mm double-ear saddle gap (0.6 mm axial play)
    ch = 0.40
    prof = [
        FreeCAD.Vector(bushing_id_r, 0.0, 0.0),
        FreeCAD.Vector(bushing_od_r - ch, 0.0, 0.0),
        FreeCAD.Vector(bushing_od_r, 0.0, ch),
        FreeCAD.Vector(bushing_od_r, 0.0, bushing_len - ch),
        FreeCAD.Vector(bushing_od_r - ch, 0.0, bushing_len),
        FreeCAD.Vector(bushing_id_r, 0.0, bushing_len),
        FreeCAD.Vector(bushing_id_r, 0.0, 0.0),
    ]
    return Part.Face(Part.makePolygon(prof)).revolve(
        FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360.0
    )


def main():
    doc = FreeCAD.newDocument("Ceiling_Enclosure_v3")
    bezel   = export_part(doc, "Front_Bezel_v3", build_front_bezel_v3())
    body    = export_part(doc, "Ceiling_Body_v3", build_ceiling_body_v3())
    bushing = export_part(doc, "Spring_Bushing_v3", build_spring_bushing_v3())
    doc.recompute()
    fcstd_path = CAD_DIR / "ceiling_enclosure_v3.FCStd"
    doc.saveAs(str(fcstd_path))

    # ==========================================================================
    # STRICT REAL-STEP OCCT 3D INTERFERENCE CHECK (board.step + radar + body)
    # ==========================================================================
    print("\n=== REAL-STEP OCCT 3D INTERFERENCE CHECK (v3.1) ===")
    assert BOARD_STEP_PATH.exists(), f"Missing real board STEP: {BOARD_STEP_PATH}"
    raw_board = Part.read(str(BOARD_STEP_PATH))

    # Exact det=+1 rigid transform: translate(-24.9, +24.9, -1.51) -> rotate_X(180°) -> translate(0, 0, PCB_SEAT_Z + 0.05)
    board_placed = raw_board.copy()
    board_placed.translate(FreeCAD.Vector(-24.90, +24.90, -1.51))
    board_placed.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    board_placed.translate(FreeCAD.Vector(0.0, 0.0, PCB_SEAT_Z + 0.05))

    total_board_clash = 0.0
    worst_solids = []
    for idx, s in enumerate(board_placed.Solids):
        vol = bezel.common(s).Volume
        if vol > 1e-6:
            total_board_clash += vol
            worst_solids.append((idx, vol, s.BoundBox))
    print(f"  board.step ({len(board_placed.Solids)} solids) vs Front_Bezel_v3: total_clash={total_board_clash:.6f} mm3")
    for idx, vol, bb in sorted(worst_solids, key=lambda t: -t[1])[:10]:
        print(f"    CLASH solid[{idx:2d}]: {vol:.6f} mm3 bbox=X[{bb.XMin:.2f},{bb.XMax:.2f}] Y[{bb.YMin:.2f},{bb.YMax:.2f}] Z[{bb.ZMin:.2f},{bb.ZMax:.2f}]")

    # Plugged-in HLK-LD2410C-P (22.0 × 16.0 × 1.6 mm)
    radar_solid = Part.makeBox(
        RADAR_X1 - RADAR_X0,
        RADAR_Y1 - RADAR_Y0,
        RADAR_Z1 - RADAR_Z0,
        FreeCAD.Vector(RADAR_X0, RADAR_Y0, RADAR_Z0),
    )
    radar_clash = bezel.common(radar_solid).Volume
    radar_gap = bezel.distToShape(radar_solid)[0]
    print(f"  HLK-LD2410C-P (22×16×1.6) vs Front_Bezel_v3: clash={radar_clash:.6f} mm3 | min_gap={radar_gap:.3f} mm")

    # Locked assembly: Ceiling_Body_v3 rotated X=180°, translated Z=+32.0, locked Z=+17.5°
    body_assembled = body.copy()
    body_assembled.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    body_assembled.translate(FreeCAD.Vector(0.0, 0.0, 32.0))
    body_assembled.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), BAYONET_LOCK_DEG)
    asm_clash = bezel.common(body_assembled).Volume
    print(f"  Ceiling_Body_v3 (locked @ {BAYONET_LOCK_DEG}°) vs Front_Bezel_v3: clash={asm_clash:.6f} mm3")

    # Board solids vs assembled Ceiling_Body_v3
    body_board_clash = 0.0
    for idx, s in enumerate(board_placed.Solids):
        vol = body_assembled.common(s).Volume
        if vol > 1e-6:
            body_board_clash += vol
            print(f"    BODY CLASH solid[{idx:2d}]: {vol:.6f} mm3")
    print(f"  board.step ({len(board_placed.Solids)} solids) vs Ceiling_Body_v3: total_clash={body_board_clash:.6f} mm3")

    grand_total = total_board_clash + radar_clash + asm_clash + body_board_clash
    print(f"  GRAND TOTAL CLASH = {grand_total:.6f} mm3")
    assert grand_total < 1e-5, f"FAIL: Non-zero 3D clash detected: {grand_total:.6f} mm3"


if __name__ == "__main__":
    main()
