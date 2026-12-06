"""
Parametric FreeCAD generator for the Sony WH-1000XM5 Single-Earcup Desktop Dock (v2).
Faithfully engineered after reel De9IXMiDpSN (@cybermake.3d) for Sony WH-1000XM5:
  - Compact palm-sized block (98 x 112 x 76 mm) with 42-deg sloped front ramp and
    support-free sculpted rear undercut (<= 24 deg rear belly overhang).
  - ONE contoured rear cradle bowl tailored to the Sony WH-1000XM5 right earcup
    (102 H x 80 W x 45 T mm) tilted back at 36 deg, while the left earcup rests
    naturally against the smooth sloped front frame.
  - Two clean vertical front weight-saving cutouts flanking ONE narrow central
    front-to-back USB-C cable slot (4.6 mm wide, 45-deg peaked underside channel).
  - Precision modular USB-C collar bay at the bottom of the right-earcup bowl
    aligned with the WH-1000XM5 outer-shell USB-C port (~11 mm from back shell),
    paired with 3 tiny (~3 g) swappable snap-in inserts:
      1. WH1000XM5_Insert_USBC_Slim      (11.0 x 6.5 mm slim USB-C boot)
      2. WH1000XM5_Insert_USBC_Braided   (12.5 x 7.2 mm thick braided USB-C boot)
      3. WH1000XM5_Insert_Open_PassThru  (open manual plug / magnetic tip sleeve)
  - Four recessed bottom corner spots (dia 12.5 x 1.2 mm) for stick-on rubber feet.
  - Full virtual Sony WH-1000XM5 (both earcups + headband + USB-C plug) fitment check.

Run via FreeCAD headless: freecadcmd build_wh1000xm5_stand.py
"""

import math
import os
import FreeCAD
import Part
import Mesh
import MeshPart

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/home/vyzirac/git/3D-printing/WH1000XM5_Cradle_Stand/cad"
PROJ_DIR = os.path.dirname(SCRIPT_DIR)
CAD_DIR = os.path.join(PROJ_DIR, "cad")
STL_DIR = os.path.join(PROJ_DIR, "stl")
STEP_DIR = os.path.join(PROJ_DIR, "step")
RENDER_DIR = os.path.join(PROJ_DIR, "renders")
for d in (CAD_DIR, STL_DIR, STEP_DIR, RENDER_DIR):
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------------------
# Parametric Dimensions (all in mm)
# Verified against Crutchfield measured Sony WH-1000XM5 external earcup specs:
#   Height: 102.0 mm (4.014") | Width: 80.7 mm (3.176") | Depth/Thickness: 51.4 mm (2.023")
# ---------------------------------------------------------------------------
WIDTH_X = 99.0           # Left (-49.5) to Right (+49.5) -> holds 80.7 mm wide WH-1000XM5 cup
DEPTH_Y = 118.0          # Rear (-59) to Front (+59) -> 54.5 mm deep bowl + 42-deg front ramp
HEIGHT_Z = 78.0          # Peak rear crown height
PLAN_CORNER_R = 18.0     # Vertical corner rounding

# Sony WH-1000XM5 right earcup bowl (centered on X = 0, tilted back by CUP_TILT_DEG)
BOWL_W = 85.0            # Inner bowl width (X) for 80.7 mm wide earcup (+2.15 mm ease/side)
BOWL_T = 54.5            # Inner bowl thickness (tilted Y_local) for 51.4 mm earcup (+1.55 mm/side)
CUP_TILT_DEG = 28.0      # Ergonomic backward lean (+X rotation: top leans toward -Y rear)
BOWL_FLOOR_Z = 25.0      # Lowest Z of earcup bowl floor (leaves 25 mm vertical drop for USB-C)
BOWL_ORIGIN_Y = -2.5     # Keeps a closed >= 7 mm rear cradle wall wrapping fully around the back
BOWL_DRAFT_DEG = 2.0     # Gentle outward flare toward upper rim

# Single central USB-C cable slot (front entry -> insert bay -> underside rear exit)
CABLE_SLOT_W = 4.6       # Fits standard & braided USB-C cable jackets (3.5-4.4 mm)
REAR_CH_W = 6.4          # Underside rear exit channel width
REAR_CH_WALL_H = 5.0     # Vertical side height before 45-deg self-supporting peaked roof (peak 8.2 mm)

# Modular swappable USB-C collar bay (aligned along CUP_TILT_DEG at right earcup bottom)
# WH-1000XM5 USB-C port sits on the outer plastic shell rim (~11.5 mm forward of back shell surface)
PORT_SHELL_OFFSET = 11.5 # Distance from rear inner bowl wall (back shell) to USB-C center
BAY_W = 16.4             # Insert pocket width (X)
BAY_T = 12.4             # Insert pocket thickness (tilted Y_local)
BAY_DEPTH = 20.0         # Depth of modular insert along tilted axis
INSERT_CLEARANCE = 0.20  # Per-side slip/friction fit clearance for inserts

# Two sleek front weight-saving through-cutouts flanking the center cable spine
WINDOW_X_IN = 7.5        # Leaves 15 mm center spine split by 4.6 mm front cable slot
WINDOW_X_OUT = 41.0      # Leaves crisp 8.5 mm solid outer side rails
WINDOW_Y_BACK = 26.5     # Stays ~7 mm clear of front rim of deeper 54.5 mm earcup bowl
WINDOW_Y_FRONT = 45.5    # Leaves 13.5 mm solid front rail -> fits 10 mm rubber pads cleanly
WINDOW_R = 7.5           # Smooth corner rounding matching reel silhouette

# Bottom recessed rubber feet (4 corners, clear of front windows & center slot)
FOOT_DIA = 10.6          # Fits standard 10 mm stick-on rubber bumper pads / adhesive dots
FOOT_DEPTH = 1.2
FOOT_POSITIONS = [
    (-34.5, -39.0), (+34.5, -39.0),   # Rear left & right corners
    (-24.0, +51.8), (+24.0, +51.8),   # Front left & right pads (centered on 13.5 mm front deck)
]

BOTTOM_CHAMFER = 1.0     # 45-deg bottom chamfer against elephant's foot
RIM_FILLET_R = 2.0       # Smooth lip rounding on upper exterior & bowl rim


def make_rounded_rect_wire(cx: float, cy: float, w: float, h: float, r: float, z: float) -> Part.Wire:
    """Create a closed XY rounded-rectangle wire with consistent 8-edge topology."""
    r = min(r, w * 0.49, h * 0.49)
    hw, hh = w / 2.0, h / 2.0
    p1 = FreeCAD.Vector(cx - hw + r, cy - hh, z)
    p2 = FreeCAD.Vector(cx + hw - r, cy - hh, z)
    p3 = FreeCAD.Vector(cx + hw, cy - hh + r, z)
    p4 = FreeCAD.Vector(cx + hw, cy + hh - r, z)
    p5 = FreeCAD.Vector(cx + hw - r, cy + hh, z)
    p6 = FreeCAD.Vector(cx - hw + r, cy + hh, z)
    p7 = FreeCAD.Vector(cx - hw, cy + hh - r, z)
    p8 = FreeCAD.Vector(cx - hw, cy - hh + r, z)

    d = r * (1.0 - math.sqrt(0.5))
    m_br = FreeCAD.Vector(cx + hw - d, cy - hh + d, z)
    m_tr = FreeCAD.Vector(cx + hw - d, cy + hh - d, z)
    m_tl = FreeCAD.Vector(cx - hw + d, cy + hh - d, z)
    m_bl = FreeCAD.Vector(cx - hw + d, cy - hh + d, z)

    edges = [
        Part.makeLine(p1, p2),
        Part.Arc(p2, m_br, p3).toShape(),
        Part.makeLine(p3, p4),
        Part.Arc(p4, m_tr, p5).toShape(),
        Part.makeLine(p5, p6),
        Part.Arc(p6, m_tl, p7).toShape(),
        Part.makeLine(p7, p8),
        Part.Arc(p8, m_bl, p1).toShape(),
    ]
    return Part.Wire(edges)


def build_outer_body() -> Part.Shape:
    """
    Build the sculpted monolithic wedge block matching reel De9IXMiDpSN:
    flat base, vertical front nose, crisp ~42-deg sloped front ramp, high rounded
    rear crown, smooth support-free convex rear belly (<= 23 deg overhang),
    and recessed rear undercut notch above a 12 mm rear foot.
    """
    hy = DEPTH_Y / 2.0   # 56.0
    hx = WIDTH_X / 2.0   # 49.0

    p_foot_rear = FreeCAD.Vector(0, -hy, 0.0)
    p_foot_front = FreeCAD.Vector(0, hy, 0.0)
    p_front_v = FreeCAD.Vector(0, hy, 18.0)

    # Smooth rounded front nose transitioning cleanly into ~42-deg sloped front ramp
    bz_nose = Part.BezierCurve()
    bz_nose.setPoles([
        FreeCAD.Vector(0, hy, 18.0),
        FreeCAD.Vector(0, hy, 25.0),
        FreeCAD.Vector(0, hy - 5.0, 29.5),
        FreeCAD.Vector(0, hy - 12.0, 35.5),
    ])

    # Crisp sloped front ramp sweeping smoothly up to high rear crown (Z = HEIGHT_Z = 78.0)
    bz_ramp = Part.BezierCurve()
    bz_ramp.setPoles([
        FreeCAD.Vector(0, hy - 12.0, 35.5),
        FreeCAD.Vector(0, 25.0, 55.5),
        FreeCAD.Vector(0, 4.0, 72.5),
        FreeCAD.Vector(0, -18.0, HEIGHT_Z),
    ])

    # Top-rear crown gently arching to rear lip (Z <= HEIGHT_Z)
    bz_crown = Part.BezierCurve()
    bz_crown.setPoles([
        FreeCAD.Vector(0, -18.0, HEIGHT_Z),
        FreeCAD.Vector(0, -36.0, HEIGHT_Z),
        FreeCAD.Vector(0, -52.0, 76.5),
        FreeCAD.Vector(0, -hy + 1.5, 67.0),
    ])

    # Smooth convex rear belly sloping down-and-in to undercut waist (-hy+13, 19)
    # Outward angle from (-46, 19) up to (-59, 50) is atan(13/31) = 22.7 deg (100% support-free!)
    bz_rear_belly = Part.BezierCurve()
    bz_rear_belly.setPoles([
        FreeCAD.Vector(0, -hy + 1.5, 67.0),
        FreeCAD.Vector(0, -hy, 50.0),
        FreeCAD.Vector(0, -hy + 6.0, 31.0),
        FreeCAD.Vector(0, -hy + 13.0, 19.0),
    ])

    p_waist_top = FreeCAD.Vector(0, -hy + 13.0, 19.0)
    p_waist_bot = FreeCAD.Vector(0, -hy + 13.0, 15.5)
    p_foot_ledge = FreeCAD.Vector(0, -hy, 12.5)

    yz_edges = [
        Part.makeLine(p_foot_rear, p_foot_front),
        Part.makeLine(p_foot_front, p_front_v),
        bz_nose.toShape(),
        bz_ramp.toShape(),
        bz_crown.toShape(),
        bz_rear_belly.toShape(),
        Part.makeLine(p_waist_top, p_waist_bot),
        Part.makeLine(p_waist_bot, p_foot_ledge),
        Part.makeLine(p_foot_ledge, p_foot_rear),
    ]
    yz_face = Part.Face(Part.Wire(yz_edges))
    side_solid = yz_face.extrude(FreeCAD.Vector(WIDTH_X + 20.0, 0, 0))
    side_solid.translate(FreeCAD.Vector(-(hx + 10.0), 0, 0))

    # XY plan-view rounded prism with built-in 45-deg bottom chamfer
    w_bot = make_rounded_rect_wire(0, 0, WIDTH_X - 2 * BOTTOM_CHAMFER, DEPTH_Y - 2 * BOTTOM_CHAMFER,
                                   PLAN_CORNER_R - BOTTOM_CHAMFER, 0.0)
    w_ch = make_rounded_rect_wire(0, 0, WIDTH_X, DEPTH_Y, PLAN_CORNER_R, BOTTOM_CHAMFER)
    plan_chamfer = Part.makeLoft([w_bot, w_ch], True, True)
    plan_upper = Part.Face(w_ch).extrude(FreeCAD.Vector(0, 0, HEIGHT_Z + 10.0))
    plan_solid = plan_chamfer.fuse(plan_upper).removeSplitter()

    return side_solid.common(plan_solid)


def get_cup_transform_params() -> tuple[float, float]:
    """
    Compute exact placement (y_origin, z_shift) of the tilted single earcup bowl so:
      - Lowest bowl floor sits at BOWL_FLOOR_Z
      - Rear inner bowl wall stays ~6.5 mm inside the rear outer body wall
    """
    return BOWL_ORIGIN_Y, 0.0  # z_shift computed dynamically from rotated bowl BoundBox


def build_single_earcup_bowl() -> tuple[Part.Shape, float, FreeCAD.Vector]:
    """
    Build ONE contoured cradle bowl for the Sony WH-1000XM5 right earcup
    (80 mm wide along X, 45 mm thick along tilted Y_local, 102 mm tall along tilted Z_local).
    Returns (bowl_cutter, z_shift, port_local_origin_world).
    """
    draft_tan = math.tan(math.radians(BOWL_DRAFT_DEG))
    bowl_h = 22.0

    # Smooth oval-bottomed cradle matching WH-1000XM5 lower earcup contour (wide along X, curved bottom)
    # Local coords: X = earcup width (84 mm), Y = earcup thickness (48 mm, -Y is outer back shell, +Y is earpad)
    profile_specs = [
        (0.0,    0.58, 0.62, 0.46),
        (2.5,    0.76, 0.78, 0.45),
        (6.5,    0.89, 0.90, 0.44),
        (12.0,   0.96, 0.97, 0.43),
        (17.0,   0.99, 0.99, 0.42),
        (bowl_h, 1.00, 1.00, 0.42),
    ]
    bowl_wires = []
    for zl, sx, sy, cr in profile_specs:
        w = BOWL_W * sx
        t = BOWL_T * sy
        r = min(w, t) * cr
        bowl_wires.append(make_rounded_rect_wire(0.0, 0.0, w, t, r, zl))

    # Upper drafted clearance shaft along the tilted insertion axis
    shaft_wires = [bowl_wires[-1]]
    for zl in (58.0, 120.0):
        dz = zl - bowl_h
        w = BOWL_W + 2.0 * dz * draft_tan
        t = BOWL_T + 2.0 * dz * draft_tan
        r = min(w, t) * 0.42
        shaft_wires.append(make_rounded_rect_wire(0.0, 0.0, w, t, r, zl))

    bowl_solid = Part.makeLoft(bowl_wires, True, False)
    shaft_solid = Part.makeLoft(shaft_wires, True, True)
    cutter = bowl_solid.fuse(shaft_solid)

    # Rotate around +X by +CUP_TILT_DEG (top leans back toward -Y rear)
    cutter.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), CUP_TILT_DEG)
    bb = cutter.BoundBox
    z_shift = BOWL_FLOOR_Z - bb.ZMin
    cutter.translate(FreeCAD.Vector(0.0, BOWL_ORIGIN_Y, z_shift))

    # Compute world point of the WH-1000XM5 USB-C port center at bottom of the bowl:
    # Local Y = -BOWL_T/2 + PORT_SHELL_OFFSET (11.5 mm forward of back shell wall), Local Z = 0
    rad = math.radians(CUP_TILT_DEG)
    y_loc = -BOWL_T / 2.0 + PORT_SHELL_OFFSET  # -24.0 + 11.5 = -12.5 mm (slightly toward outer shell)
    # Wait: at z_local=0, bottom oval has half-thickness = BOWL_T*0.62/2 = 14.88 mm,
    # so y_loc = -6.0 mm sits comfortably inside the flat lower cradle near the shell rim!
    y_loc = -6.0
    p_rot = FreeCAD.Vector(0.0, y_loc * math.cos(rad), y_loc * math.sin(rad))
    port_world = FreeCAD.Vector(0.0, BOWL_ORIGIN_Y + p_rot.y, z_shift + p_rot.z)
    return cutter, z_shift, port_world


def build_front_weight_windows() -> Part.Shape:
    """
    Build the two sleek vertical front weight-saving cutouts (left & right of center cable spine),
    faithfully matching reel De9IXMiDpSN while keeping 100% support-free vertical walls.
    """
    cx = (WINDOW_X_IN + WINDOW_X_OUT) / 2.0
    w = WINDOW_X_OUT - WINDOW_X_IN
    cy = (WINDOW_Y_BACK + WINDOW_Y_FRONT) / 2.0
    h = WINDOW_Y_FRONT - WINDOW_Y_BACK

    w_l = make_rounded_rect_wire(-cx, cy, w, h, WINDOW_R, -1.0)
    w_r = make_rounded_rect_wire(+cx, cy, w, h, WINDOW_R, -1.0)
    cut_l = Part.Face(w_l).extrude(FreeCAD.Vector(0, 0, HEIGHT_Z + 10.0))
    cut_r = Part.Face(w_r).extrude(FreeCAD.Vector(0, 0, HEIGHT_Z + 10.0))
    return cut_l.fuse(cut_r)


def build_cable_slot_and_insert_bay(port_world: FreeCAD.Vector) -> Part.Shape:
    """
    Build:
      1. Precision modular swappable USB-C collar bay centered on port_world along CUP_TILT_DEG
         (with a bottom seating step so inserts drop in flush from above and stop cleanly).
      2. Narrow front-entry vertical cable slot (4.6 mm wide) from front nose (+56) into the bay
         so any USB-C cable slides in sideways without unplugging the charger end.
      3. Support-free 45-deg peaked underside cable exit channel running from the bay straight
         out the back notch (-56).
    """
    hy = DEPTH_Y / 2.0

    # 1. Modular insert bay (aligned with earcup tilt axis, descending BAY_DEPTH below bowl floor)
    bay_w = make_rounded_rect_wire(0.0, 0.0, BAY_W, BAY_T, 2.5, -BAY_DEPTH)
    bay_upper = Part.Face(bay_w).extrude(FreeCAD.Vector(0, 0, BAY_DEPTH + 10.0))

    # Narrower clearance hole below the bay (creates a 2.0 mm seating stop shelf for the insert!)
    pass_w = make_rounded_rect_wire(0.0, 0.0, BAY_W - 4.0, BAY_T - 4.0, 2.0, -45.0)
    bay_pass = Part.Face(pass_w).extrude(FreeCAD.Vector(0, 0, 45.0))
    bay_combined = bay_upper.fuse(bay_pass)
    bay_combined.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), CUP_TILT_DEG)
    bay_combined.translate(port_world)

    # 2. Front vertical side-entry cable slot (X in [-2.3, +2.3], from port_world.y to front nose +60)
    hw_slot = CABLE_SLOT_W / 2.0
    y_start = port_world.y - 4.0
    front_slot = Part.makeBox(
        CABLE_SLOT_W, (hy + 6.0) - y_start, HEIGHT_Z + 10.0,
        FreeCAD.Vector(-hw_slot, y_start, -1.0)
    )

    # 3. Underside rear-exiting peaked cable channel (from front nose all the way out rear foot!)
    hw_ch = REAR_CH_W / 2.0
    z_peak = REAR_CH_WALL_H + hw_ch  # 5.0 + 3.2 = 8.2 mm (< 12.5 mm rear foot height, zero supports!)
    ch_pts = [
        FreeCAD.Vector(-hw_ch, -hy - 6.0, -1.0),
        FreeCAD.Vector(+hw_ch, -hy - 6.0, -1.0),
        FreeCAD.Vector(+hw_ch, -hy - 6.0, REAR_CH_WALL_H),
        FreeCAD.Vector(0.0,    -hy - 6.0, z_peak),
        FreeCAD.Vector(-hw_ch, -hy - 6.0, REAR_CH_WALL_H),
        FreeCAD.Vector(-hw_ch, -hy - 6.0, -1.0),
    ]
    ch_face = Part.Face(Part.makePolygon(ch_pts))
    rear_ch = ch_face.extrude(FreeCAD.Vector(0, (port_world.y + 12.0) - (-hy - 6.0), 0))

    return bay_combined.fuse(front_slot).fuse(rear_ch)


def build_rubber_foot_recesses() -> Part.Shape:
    """Build 4 shallow circular bottom recesses for stick-on rubber feet."""
    recesses = []
    for fx, fy in FOOT_POSITIONS:
        cyl = Part.makeCylinder(
            FOOT_DIA / 2.0,
            FOOT_DEPTH + 1.0,
            FreeCAD.Vector(fx, fy, -1.0),
            FreeCAD.Vector(0, 0, 1)
        )
        recesses.append(cyl)
    res = recesses[0]
    for c in recesses[1:]:
        res = res.fuse(c)
    return res


def build_swappable_insert(boot_w: float, boot_t: float, is_open: bool = False) -> Part.Shape:
    """
    Build a tiny (~3 g, 10-min print) swappable USB-C collar insert that drops into the
    stand's modular bay and prints upright flat on Z=0 with zero supports.
      - Outer dimensions: (BAY_W - 2*INSERT_CLEARANCE) x (BAY_T - 2*INSERT_CLEARANCE) x BAY_DEPTH
      - Inner cavity: snug press-fit for USB-C plug boot (boot_w x boot_t) with a narrow
        front side-entry cable slit (CABLE_SLOT_W) so the cable slides in sideways.
      - Top flange chamfer guides the USB-C plug/earcup smoothly.
    """
    ow = BAY_W - 2.0 * INSERT_CLEARANCE   # 16.0 mm
    ot = BAY_T - 2.0 * INSERT_CLEARANCE   # 12.0 mm
    h = BAY_DEPTH - 0.5                   # 19.5 mm (sits slightly below bowl floor so rim stays flush)

    outer_w = make_rounded_rect_wire(0.0, 0.0, ow, ot, 2.2, 0.0)
    body = Part.Face(outer_w).extrude(FreeCAD.Vector(0, 0, h))

    # Inner USB-C boot pocket (full height through-bore for open sleeve, or stepped shoulder for press-fit!)
    iw = min(boot_w, ow - 2.2)
    it = min(boot_t, ot - 2.2)
    inner_r = min(iw, it) * 0.42
    inner_w = make_rounded_rect_wire(0.0, 0.0, iw, it, inner_r, -1.0)
    inner_cut = Part.Face(inner_w).extrude(FreeCAD.Vector(0, 0, h + 2.0))
    body = body.cut(inner_cut)

    # Front side-entry cable slit (+Y face of insert) so cable threads in sideways without unplugging!
    slit = Part.makeBox(
        CABLE_SLOT_W, ot, h + 2.0,
        FreeCAD.Vector(-CABLE_SLOT_W / 2.0, 0.0, -1.0)
    )
    body = body.cut(slit)

    if not is_open:
        # Subtle internal retention ribs (0.25 mm) on left & right walls to grip the USB-C boot firmly
        for sx in (-1.0, 1.0):
            rib = Part.makeCylinder(
                0.45, h - 3.0,
                FreeCAD.Vector(sx * (iw / 2.0 + 0.2), 0.0, 1.5),
                FreeCAD.Vector(0, 0, 1)
            )
            body = body.fuse(rib)

    return body.removeSplitter()


def build_virtual_wh1000xm5_assembly(z_shift: float, port_world: FreeCAD.Vector) -> tuple[Part.Shape, Part.Shape, Part.Shape]:
    """
    Build a full realistic virtual Sony WH-1000XM5 (right earcup seated in bowl +
    left earcup resting naturally against the sloped front ramp + headband arch + USB-C plug)
    to verify exact docking posture and zero interference!
    """
    def make_earcup_solid() -> Part.Shape:
        # Exact Crutchfield-measured WH-1000XM5 earcup: 80.7 mm W (X) x 51.4 mm T (Y) x 102.0 mm H (Z)
        w0 = make_rounded_rect_wire(0, 0, 48.0, 30.0, 13.0, 0.0)
        w1 = make_rounded_rect_wire(0, 0, 68.5, 44.0, 19.0, 6.0)
        w2 = make_rounded_rect_wire(0, 0, 78.5, 50.0, 21.5, 16.0)
        w3 = make_rounded_rect_wire(0, 0, 80.7, 51.4, 22.0, 34.0)
        w4 = make_rounded_rect_wire(0, 0, 80.7, 51.4, 22.0, 68.0)
        w5 = make_rounded_rect_wire(0, 0, 78.5, 50.0, 21.5, 86.0)
        w6 = make_rounded_rect_wire(0, 0, 68.5, 44.0, 19.0, 96.0)
        w7 = make_rounded_rect_wire(0, 0, 48.0, 30.0, 13.0, 102.0)
        return Part.makeLoft([w0, w1, w2, w3, w4, w5, w6, w7], True, True)

    # 1. Right earcup seated inside the single rear cradle bowl (+1.5 mm nominal cushion ease)
    right_cup = make_earcup_solid()
    right_cup.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), CUP_TILT_DEG)
    right_cup.translate(FreeCAD.Vector(0.0, BOWL_ORIGIN_Y, z_shift + 1.5))

    # 2. Left earcup hanging naturally in front, leaning lightly against the sloped front ramp
    left_cup = make_earcup_solid()
    left_cup.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), -36.0)
    left_cup.translate(FreeCAD.Vector(0.0, +52.0, 46.0))

    # 3. Slim cylindrical headband arch connecting top of right cup to top of left cup
    arc_edge = Part.Arc(
        FreeCAD.Vector(0.0, -48.0, 120.0),
        FreeCAD.Vector(0.0, +27.0, 206.0),
        FreeCAD.Vector(0.0, +100.0, 134.0),
    ).toShape()
    hb_wire = Part.Wire([arc_edge])
    prof_circle = Part.Wire([Part.makeCircle(7.0, FreeCAD.Vector(0.0, -48.0, 120.0), FreeCAD.Vector(0.0, 0.5, 0.86))])
    try:
        headband = hb_wire.makePipeShell([prof_circle], True, True)
    except Exception:
        headband = Part.makeCylinder(6.5, 10.0, FreeCAD.Vector(0, 0, 180))

    # 4. USB-C plug seated in the modular bay pointing straight up into right earcup port
    plug_w = make_rounded_rect_wire(0.0, 0.0, 10.5, 6.2, 2.5, -18.0)
    plug_body = Part.Face(plug_w).extrude(FreeCAD.Vector(0, 0, 18.0))
    tip_w = make_rounded_rect_wire(0.0, 0.0, 8.2, 2.5, 1.1, 0.0)
    plug_tip = Part.Face(tip_w).extrude(FreeCAD.Vector(0, 0, 6.5))
    plug = plug_body.fuse(plug_tip)
    plug.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), CUP_TILT_DEG)
    plug.translate(port_world)

    return right_cup, Part.makeCompound([left_cup, headband]), plug


def fillet_clean_rims(shape: Part.Shape, radius: float) -> Part.Shape:
    """Fillet verified upper perimeter & bowl lip edges with strict OCCT check(True) & bbox guards."""
    orig_bb = shape.BoundBox
    cur = shape

    def is_sane(candidate: Part.Shape, ref: Part.Shape) -> bool:
        if not candidate.isValid() or not candidate.isClosed():
            return False
        try:
            candidate.check(True)
        except Exception:
            return False
        cbb = candidate.BoundBox
        if (cbb.ZMax > orig_bb.ZMax + 0.3 or cbb.ZMin < orig_bb.ZMin - 0.1 or
                cbb.XMax > orig_bb.XMax + 0.2 or cbb.XMin < orig_bb.XMin - 0.2 or
                cbb.YMax > orig_bb.YMax + 0.2 or cbb.YMin < orig_bb.YMin - 0.2):
            return False
        dv = ref.Volume - candidate.Volume
        return 0.0 < dv < ref.Volume * 0.05

    # 1. Outer sloped top perimeter edges (clear of bottom chamfer and narrow center slot)
    outer_cand = [
        e for e in cur.Edges
        if e.BoundBox.ZMin > 20.0 and e.Length > 4.0 and
        not (abs(e.BoundBox.XMin) < 3.5 and abs(e.BoundBox.XMax) < 3.5) and (
            abs(e.BoundBox.XMin) > 46.5 or abs(e.BoundBox.XMax) > 46.5 or
            e.BoundBox.YMax > 53.0 or e.BoundBox.YMin < -50.0
        )
    ]
    for r in (radius, radius * 0.7, radius * 0.5):
        try:
            res = cur.makeFillet(r, outer_cand)
            if is_sane(res, cur):
                print(f"   Filleted outer_top_rim ({len(outer_cand)} edges) at R={r:.2f} mm")
                cur = res
                break
        except Exception:
            pass

    # 2. Clean upper bowl lip & front window top edges (strictly clear of bay & center slot!)
    inner_cand = [
        e for e in cur.Edges
        if e.BoundBox.ZMin > 34.0 and e.Length > 4.0 and
        (abs(e.BoundBox.XMin) > 5.0 or abs(e.BoundBox.XMax) > 5.0) and
        abs(e.BoundBox.XMin) < 46.0 and abs(e.BoundBox.XMax) < 46.0 and
        e.BoundBox.YMax < 51.0 and e.BoundBox.YMin > -50.0
    ]
    for r in (radius * 0.75, radius * 0.55):
        try:
            res = cur.makeFillet(r, inner_cand)
            if is_sane(res, cur):
                print(f"   Filleted inner_rims ({len(inner_cand)} edges) at R={r:.2f} mm")
                cur = res
                break
        except Exception:
            pass
    return cur


def build_all():
    print("1. Building compact sculpted wedge body (98 x 112 x 76 mm)...")
    body = build_outer_body()

    print("2. Cutting single contoured Sony WH-1000XM5 right-earcup bowl...")
    bowl, z_shift, port_world = build_single_earcup_bowl()
    print(f"   USB-C port bay center: ({port_world.x:.1f}, {port_world.y:.1f}, {port_world.z:.1f})")
    body = body.cut(bowl)

    print("3. Cutting sleek front weight-saving windows...")
    body = body.cut(build_front_weight_windows())

    print("4. Cutting modular USB-C insert bay + center slot + peaked rear exit...")
    body = body.cut(build_cable_slot_and_insert_bay(port_world))

    print("5. Cutting 4 bottom rubber-foot recesses...")
    body = body.cut(build_rubber_foot_recesses())
    body = body.removeSplitter()

    print("6. Smoothing outer & inner upper rims...")
    body = fillet_clean_rims(body, RIM_FILLET_R)
    assert body.isValid() and body.isClosed(), "Main stand solid invalid!"

    # Build the 3 swappable snap-in USB-C inserts
    inserts = {
        "WH1000XM5_Insert_USBC_Slim": build_swappable_insert(11.2, 6.7, is_open=False),
        "WH1000XM5_Insert_USBC_Braided": build_swappable_insert(12.7, 7.4, is_open=False),
        "WH1000XM5_Insert_Open_PassThru": build_swappable_insert(13.6, 9.2, is_open=True),
    }
    for name, shp in inserts.items():
        assert shp.isValid() and shp.isClosed(), f"Insert {name} invalid!"

    # Verify virtual Sony WH-1000XM5 docking (zero interference with right earcup & USB-C plug!)
    right_cup, left_and_hb, plug = build_virtual_wh1000xm5_assembly(z_shift, port_world)
    rc_inter = body.common(right_cup).Volume
    lc_inter = body.common(left_and_hb).Volume
    plug_inter = body.common(plug).Volume
    print(f"FITMENT CHECK -> Right cup inter: {rc_inter:.4f} mm^3, "
          f"Left cup/HB inter: {lc_inter:.4f} mm^3, USB-C plug inter: {plug_inter:.4f} mm^3")
    assert rc_inter < 1e-3 and plug_inter < 1e-3, "Right earcup or USB-C plug interference!"

    return body, inserts, right_cup, left_and_hb, plug, port_world


def render_gallery(stand_mesh, insert_mesh, right_cup_mesh, left_hb_mesh, plug_mesh) -> None:
    """Render clean individual gallery PNGs into renders/ and a 256x256 3MF thumbnail."""
    import numpy as np
    from PIL import Image, ImageDraw

    def mesh_to_arrays(m):
        facets = m.Facets
        tris = np.array([[[p[0], p[1], p[2]] for p in f.Points] for f in facets], dtype=np.float32)
        norms = np.array([[f.Normal[0], f.Normal[1], f.Normal[2]] for f in facets], dtype=np.float32)
        norms /= np.maximum(np.linalg.norm(norms, axis=1, keepdims=True), 1e-8)
        return tris, norms

    t_stand, n_stand = mesh_to_arrays(stand_mesh)
    t_ins, n_ins = mesh_to_arrays(insert_mesh)
    t_rc, n_rc = mesh_to_arrays(right_cup_mesh)
    t_lh, n_lh = mesh_to_arrays(left_hb_mesh)
    t_pl, n_pl = mesh_to_arrays(plug_mesh)

    def render_scene(meshes_with_cols, elev_deg, azim_deg, size=720, bg=(245, 246, 248)):
        all_t = np.concatenate([m[0] for m in meshes_with_cols], axis=0)
        all_n = np.concatenate([m[1] for m in meshes_with_cols], axis=0)
        all_c = np.concatenate([
            np.tile(np.array(m[2], dtype=np.float32), (len(m[0]), 1))
            for m in meshes_with_cols
        ], axis=0)

        center = (all_t.min(axis=(0, 1)) + all_t.max(axis=(0, 1))) * 0.5
        tc = all_t - center

        el, az = math.radians(elev_deg), math.radians(azim_deg)
        cam_dir = np.array([
            math.cos(el) * math.cos(az),
            math.cos(el) * math.sin(az),
            math.sin(el)
        ], dtype=np.float32)
        up_world = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        if abs(np.dot(cam_dir, up_world)) > 0.99:
            up_world = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        right = np.cross(up_world, cam_dir)
        right /= np.linalg.norm(right)
        up = np.cross(cam_dir, right)

        x2d = np.tensordot(tc, right, axes=([2], [0]))
        y2d = np.tensordot(tc, up, axes=([2], [0]))
        z2d = np.tensordot(tc, cam_dir, axes=([2], [0]))

        facing = np.dot(all_n, cam_dir)
        vis = facing > -0.05
        x2d, y2d, z2d = x2d[vis], y2d[vis], z2d[vis]
        n_vis, c_vis = all_n[vis], all_c[vis]

        light1 = cam_dir * 0.68 + up * 0.58 - right * 0.45
        light1 /= np.linalg.norm(light1)
        light2 = cam_dir * 0.42 - up * 0.25 + right * 0.87
        light2 /= np.linalg.norm(light2)

        span = max(float(x2d.max() - x2d.min()), float(y2d.max() - y2d.min()), 1.0)
        scale = (size * 0.82) / span
        px = (x2d - 0.5 * (x2d.max() + x2d.min())) * scale + size * 0.5
        py = size * 0.5 - (y2d - 0.5 * (y2d.max() + y2d.min())) * scale

        d1 = np.clip(np.dot(n_vis, light1), 0.0, 1.0)
        d2 = np.clip(np.dot(n_vis, light2), 0.0, 1.0)
        h1 = light1 + cam_dir
        h1 /= np.linalg.norm(h1)
        spec = np.power(np.clip(np.dot(n_vis, h1), 0.0, 1.0), 20.0) * 0.25
        intensity = 0.24 + 0.62 * d1 + 0.22 * d2

        order = np.argsort(z2d.mean(axis=1))
        img = Image.new("RGB", (size, size), bg)
        draw = ImageDraw.Draw(img)
        for idx in order:
            c = np.clip(c_vis[idx] * intensity[idx] + 255.0 * spec[idx] * 0.35, 0, 255).astype(int)
            pts = [(float(px[idx, 0]), float(py[idx, 0])),
                   (float(px[idx, 1]), float(py[idx, 1])),
                   (float(px[idx, 2]), float(py[idx, 2]))]
            draw.polygon(pts, fill=(int(c[0]), int(c[1]), int(c[2])))
        return img

    stand_col = (84, 89, 98)
    ins_col = (225, 115, 45)    # Highlight orange modular insert
    hp_col = (40, 43, 50)       # Matte black WH-1000XM5 headphones
    plug_col = (210, 214, 220)  # Metallic USB-C plug

    specs = [
        ("01_hero_iso.png", [(t_stand, n_stand, stand_col), (t_ins, n_ins, ins_col)], 28, 48),
        ("02_rear_undercut_iso.png", [(t_stand, n_stand, stand_col)], 22, -138),
        ("03_side_profile.png", [(t_stand, n_stand, stand_col)], 2, 0),
        ("04_top_bowl_and_insert.png", [(t_stand, n_stand, stand_col), (t_ins, n_ins, ins_col)], 85, 90),
        ("05_bottom_channel_feet.png", [(t_stand, n_stand, stand_col)], -86, 90),
        ("06_fitment_xm5_docked.png", [
            (t_stand, n_stand, stand_col),
            (t_ins, n_ins, ins_col),
            (t_rc, n_rc, hp_col),
            (t_lh, n_lh, hp_col),
            (t_pl, n_pl, plug_col),
        ], 14, 24),
    ]
    for fname, scene, el, az in specs:
        out_p = os.path.join(RENDER_DIR, fname)
        render_scene(scene, el, az, size=720).save(out_p)
        print("Saved render:", out_p)

    # Also build a compact 2x3 overview sheet in scratch for quick inspection + 256x256 3MF thumbnail
    thumb_p = os.path.join(RENDER_DIR, "thumbnail_256.png")
    render_scene([(t_stand, n_stand, (54, 57, 62))], 28, 48, size=256, bg=(255, 255, 255)).save(thumb_p)
    print("Saved thumbnail:", thumb_p)


if __name__ == "__main__":
    doc = FreeCAD.newDocument("WH1000XM5_Cradle_Stand")
    stand_shape, inserts, right_cup, left_hb, plug, port_world = build_all()

    feat_main = doc.addObject("Part::Feature", "WH1000XM5_Cradle_Stand")
    feat_main.Shape = stand_shape

    # Place inserts neatly beside the stand in the FreeCAD document (while exporting centered at Z=0!)
    for i, (name, shp) in enumerate(inserts.items()):
        f = doc.addObject("Part::Feature", name)
        disp = shp.copy()
        disp.translate(FreeCAD.Vector(75.0 + i * 24.0, 0.0, 0.0))
        f.Shape = disp

    doc.recompute()
    doc.saveAs(os.path.join(CAD_DIR, "WH1000XM5_Cradle_Stand.FCStd"))

    # Export main stand STEP & STL
    stand_shape.exportStep(os.path.join(STEP_DIR, "WH1000XM5_Cradle_Stand.step"))
    stand_mesh = MeshPart.meshFromShape(Shape=stand_shape, LinearDeflection=0.06, AngularDeflection=0.12, Relative=False)
    stand_mesh.write(os.path.join(STL_DIR, "WH1000XM5_Cradle_Stand.stl"))
    assert stand_mesh.isSolid() and not stand_mesh.hasNonManifolds() and not stand_mesh.hasSelfIntersections()
    mbb = stand_mesh.BoundBox
    print(f"Main stand STL ({stand_mesh.CountFacets} facets, vol={stand_shape.Volume/1000:.1f} cm^3): "
          f"{mbb.XLength:.2f} x {mbb.YLength:.2f} x {mbb.ZLength:.2f} mm")

    # Export each swappable insert STEP & STL (upright at Z=0)
    for name, shp in inserts.items():
        shp.exportStep(os.path.join(STEP_DIR, f"{name}.step"))
        m = MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.04, AngularDeflection=0.10, Relative=False)
        m.write(os.path.join(STL_DIR, f"{name}.stl"))
        assert m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections()
        print(f"Insert {name}: {m.CountFacets} facets, vol={shp.Volume/1000:.2f} cm^3")

    # Position one copy of the Slim insert seated inside the bay for the studio renders!
    ins_seated = inserts["WH1000XM5_Insert_USBC_Slim"].copy()
    ins_seated.translate(FreeCAD.Vector(0, 0, -BAY_DEPTH + 0.5))
    ins_seated.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), CUP_TILT_DEG)
    ins_seated.translate(port_world)

    ins_mesh = MeshPart.meshFromShape(Shape=ins_seated, LinearDeflection=0.08, AngularDeflection=0.15, Relative=False)
    rc_mesh = MeshPart.meshFromShape(Shape=right_cup, LinearDeflection=0.25, AngularDeflection=0.25, Relative=False)
    lh_mesh = MeshPart.meshFromShape(Shape=left_hb, LinearDeflection=0.35, AngularDeflection=0.30, Relative=False)
    pl_mesh = MeshPart.meshFromShape(Shape=plug, LinearDeflection=0.15, AngularDeflection=0.20, Relative=False)

    render_gallery(stand_mesh, ins_mesh, rc_mesh, lh_mesh, pl_mesh)
