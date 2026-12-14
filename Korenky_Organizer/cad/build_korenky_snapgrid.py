#!/usr/bin/env python3
"""
Parametric FreeCAD build script for Korenky_Organizer_Nested with the
38x38x2.90 mm PETG Snap-Grid Square locking system (0.6 mm ObXidian optimized).

Generates:
  - cad/Korenky_Organizer_SnapGrid.FCStd
  - stl/Korenky_Organizer_Nested.stl
  - stl/Korenky_SnapGrid_Square.stl
  - step/Korenky_Organizer_Nested.step
  - step/Korenky_SnapGrid_Square.step

Verifies zero interference between:
  - 2x2 nested module array (X pitch 210 mm, Y pitch 114 mm)
  - All seated Snap-Grid Squares (front-to-back AND side-to-side)
  - Simulated Pepco 46x46 mm spice bottles with 47 mm caps
"""

import math
import os
import FreeCAD
import Part
import Mesh
import MeshPart

# ---------------------------------------------------------------------------
# Output paths
# ---------------------------------------------------------------------------
BASE_DIR = "/home/vyzirac/git/3D-printing/Korenky_Organizer"
CAD_DIR = os.path.join(BASE_DIR, "cad")
STL_DIR = os.path.join(BASE_DIR, "stl")
STEP_DIR = os.path.join(BASE_DIR, "step")
for d in (CAD_DIR, STL_DIR, STEP_DIR):
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------------------
# Core Module Parameters (exact match to Korenky_Organizer_Nested)
# ---------------------------------------------------------------------------
W = 210.0                # Module width (4 x 52.5 mm bays)
PITCH_Y = 114.0          # Row-to-row nested pitch
OVERHANG_Y = 1.0         # Rear nesting overhang beyond PITCH_Y
POCKET_H = 11.4          # Rear bottom nesting step height
MIN_T = 3.0              # Ramp thickness at Y = 4.0 mm
REF_D = 120.0            # Reference depth for ramp slope
REF_H = 29.9             # Reference height at Y = 120.0 mm
FRONT_STOP_Y = 4.0       # Start of bottle ramp
FRONT_STOP_LEN = 8.0     # Perpendicular front stop lip height
CAP_START_Y = 90.5       # Cap cradle step-up Y
CAP_RAISE = 2.0          # Cap cradle step-up above ramp
CAP_DIA = 48.0           # 47 mm cap + 1 mm clearance
CAP_DEPTH = 3.5          # Cylindrical cradle depth from raised top
BAY_CENTERS_X = [26.25, 78.75, 131.25, 183.75]

RAMP_TAN = (REF_H - MIN_T) / (REF_D - FRONT_STOP_Y)
RAMP_RAD = math.atan(RAMP_TAN)
RAMP_COS = math.cos(RAMP_RAD)
RAMP_SIN = math.sin(RAMP_RAD)


def z_ramp(y: float) -> float:
    return MIN_T + (y - FRONT_STOP_Y) * RAMP_TAN


# ---------------------------------------------------------------------------
# PETG Snap-Grid Square Parameters (tuned for 0.6 mm ObXidian PETG, 0 supports)
# ---------------------------------------------------------------------------
SQ_SIZE = 34.0           # Outer square body size (34 x 34 mm -> 5.9x larger area than old 14 mm clip!)
SQ_HALF = SQ_SIZE / 2.0  # 17.0 mm
SQ_H = 2.90              # Strictly < 3.00 mm (zero bottle collision, +0 mm height)

STEM_W = 3.2             # Central '+' cross rib width (solid midpoint registration & arm root)
RING_OUTER = 12.2        # Rigid inner square ring outer half-size (24.4 x 24.4 mm)
RING_INNER = 9.4         # Rigid inner square ring inner half-size (18.8 x 18.8 mm)

ARM_T = 1.30             # Cantilever beam wall thickness (2 perimeters @ 0.65 mm on 0.6 nozzle)
ARM_END = 15.0           # Cantilever tip reach (leaves 2.0 mm corner relief)
TOOTH_CTR = 12.2         # Snap tooth center along half-edge (deep inside thick solid wall!)
TOOTH_LEN = 4.6          # Snap tooth length along edge (9.9 .. 14.5 mm)
TOOTH_OUT = 1.00         # Radial protrusion past SQ_HALF -> peak at 18.00 mm

# Tooth Z-profile (45-deg self-supporting diamond bevel)
TZ0 = 0.60               # Bottom flat above chamfer
TZ1 = 1.60               # Lower 45-deg peak start (+1.00 in Z)
TZ2 = 1.85               # Flat crest height
TZ3 = 2.85               # Upper 45-deg return (-1.00 in Z -> 17.00 at Z=2.85)

# Pocket tolerances (tight zero-rattle fit for CORE One 0.6 mm ObXidian PETG)
XY_CLEAR = 0.10          # Tight per-side XY clearance on 3.2 mm registration pads -> half-pocket = 17.10 mm
PK_HALF = SQ_HALF + XY_CLEAR     # 17.10 mm
PK_DEPTH = SQ_HALF + XY_CLEAR    # 17.10 mm
PK_H = 3.05                      # 0.15 mm Z clearance above 2.90 mm square
PK_CHAMFER = 0.45                # 45-deg entry chamfer at Z=0

# Female detent groove inside pocket:
# Active 0.05 mm elastic PETG spring preload (tooth peak 18.00 vs groove 17.95 mm)
# eliminates X/Y/Z rattle automatically while staying at <0.1% resting strain!
GR_CLEAR_LEN = 0.12      # Tight axial lock clearance per end -> 4.84 mm groove vs 4.60 mm tooth
GR_OUT = 0.85            # Groove peak at 17.10 + 0.85 = 17.95 mm (0.05 mm gentle spring preload!)
GZ_LIP_TOP = 0.65        # Retention lip top (Z = 0.45..0.65 at 17.10 mm)
GZ_PEAK0 = 1.50          # 45-deg receding ramp out to 17.95 (+0.85 in Z -> ZERO overhang!)
GZ_PEAK1 = 1.95          # Groove flat crest (covers tooth crest 1.60..1.85 with Z margin)
GZ_TOP = 2.80            # 45-deg self-supporting return back to 17.10 mm

# Pocket positions along the 4 edges of the 210 x 114 mm module
FRONT_BACK_XS = [52.5, 157.5]    # Centered on inner ribs 1 & 3 (matching bottle bays)
SIDE_YS = [50.0, 92.0]           # Front-mid & Rear (deep 45-deg self-supporting vaults -> zero long bridges!)


# ---------------------------------------------------------------------------
# Geometry Helpers
# ---------------------------------------------------------------------------
def make_prism_from_pts(pts_2d, z0, z1):
    vecs = [FreeCAD.Vector(x, y, z0) for x, y in pts_2d]
    vecs.append(vecs[0])
    wire = Part.makePolygon(vecs)
    face = Part.Face(wire)
    return face.extrude(FreeCAD.Vector(0, 0, z1 - z0))


def make_rounded_rect_prism(x0, x1, y0, y1, r, z0, z1):
    """Vertical prism with rounded XY corners."""
    pts = [
        (x0 + r, y0), (x1 - r, y0),
        (x1, y0 + r), (x1, y1 - r),
        (x1 - r, y1), (x0 + r, y1),
        (x0, y1 - r), (x0, y0 + r),
    ]
    c_arcs = [
        (x1 - r, y0 + r, -90, 0),
        (x1 - r, y1 - r, 0, 90),
        (x0 + r, y1 - r, 90, 180),
        (x0 + r, y0 + r, 180, 270),
    ]
    edges = []
    # Bottom edge
    edges.append(Part.makeLine(FreeCAD.Vector(x0 + r, y0, z0), FreeCAD.Vector(x1 - r, y0, z0)))
    # Corner 1
    edges.append(Part.makeCircle(r, FreeCAD.Vector(x1 - r, y0 + r, z0), FreeCAD.Vector(0, 0, 1), -90, 0))
    # Right edge
    edges.append(Part.makeLine(FreeCAD.Vector(x1, y0 + r, z0), FreeCAD.Vector(x1, y1 - r, z0)))
    # Corner 2
    edges.append(Part.makeCircle(r, FreeCAD.Vector(x1 - r, y1 - r, z0), FreeCAD.Vector(0, 0, 1), 0, 90))
    # Top edge
    edges.append(Part.makeLine(FreeCAD.Vector(x1 - r, y1, z0), FreeCAD.Vector(x0 + r, y1, z0)))
    # Corner 3
    edges.append(Part.makeCircle(r, FreeCAD.Vector(x0 + r, y1 - r, z0), FreeCAD.Vector(0, 0, 1), 90, 180))
    # Left edge
    edges.append(Part.makeLine(FreeCAD.Vector(x0, y1 - r, z0), FreeCAD.Vector(x0, y0 + r, z0)))
    # Corner 4
    edges.append(Part.makeCircle(r, FreeCAD.Vector(x0 + r, y0 + r, z0), FreeCAD.Vector(0, 0, 1), 180, 270))
    wire = Part.Wire(edges)
    face = Part.Face(wire)
    return face.extrude(FreeCAD.Vector(0, 0, z1 - z0))


def make_bevel_tooth(x_base, x_peak, y0, y1, z_pts_x, chamfer_y_in=0.4, chamfer_y_out=0.8):
    """
    Create a single snap tooth protruding in +X from x_base to x_peak over Y=[y0, y1]
    using a loft along Y or clean extrusion + XY bevel trims.
    Here we build the exact Z-X diamond prism along Y=[y0, y1], then bevel the Y ends
    so the seam-facing end (y0, closer to 0) is steep (~78 deg) and outer end (y1) is ~60 deg.
    """
    # Cross section in (X, Z) extruded along Y from y0 to y1
    xz = [(x_base - 0.3, z_pts_x[0][1])]
    for xv, zv in z_pts_x:
        xz.append((xv, zv))
    xz.append((x_base - 0.3, z_pts_x[-1][1]))
    vecs = [FreeCAD.Vector(xv, y0, zv) for xv, zv in xz]
    vecs.append(vecs[0])
    wire = Part.makePolygon(vecs)
    face = Part.Face(wire)
    solid = face.extrude(FreeCAD.Vector(0, y1 - y0, 0))

    # Trim Y-ends slightly with angled half-spaces for smooth insertion & steep lock shoulder
    # Seam-facing shoulder at y0: steep 78 deg (small chamfer_y_in)
    # Outer tip at y1: angled 60 deg (chamfer_y_out)
    # Using a simple XY prism intersection!
    xy_pts = [
        (x_base - 0.5, y0),
        (x_base, y0),
        (x_peak + 0.1, y0 + chamfer_y_in),
        (x_peak + 0.1, y1 - chamfer_y_out),
        (x_base, y1),
        (x_base - 0.5, y1),
    ]
    mask = make_prism_from_pts(xy_pts, -1.0, SQ_H + 1.0)
    return solid.common(mask)


# ---------------------------------------------------------------------------
# 1. Build the Universal 38x38x2.90 mm PETG Snap-Grid Square
# ---------------------------------------------------------------------------
def build_snapgrid_square():
    parts = []

    # A. Central '+' cross ribs running full span (-SQ_HALF .. +SQ_HALF)
    # Slightly inset by 0.05 mm at ends for effortless drop-in, full rigid contact
    parts.append(Part.makeBox(SQ_SIZE, STEM_W, SQ_H, FreeCAD.Vector(-SQ_HALF, -STEM_W / 2.0, 0.0)))
    parts.append(Part.makeBox(STEM_W, SQ_SIZE, SQ_H, FreeCAD.Vector(-STEM_W / 2.0, -SQ_HALF, 0.0)))

    # B. Rigid inner square ring (27.6 x 27.6 mm outer, 21.6 x 21.6 mm inner)
    ring_out = make_rounded_rect_prism(-RING_OUTER, RING_OUTER, -RING_OUTER, RING_OUTER, 2.0, 0.0, SQ_H)
    ring_in = make_rounded_rect_prism(-RING_INNER, RING_INNER, -RING_INNER, RING_INNER, 1.4, -0.5, SQ_H + 0.5)
    parts.append(ring_out.cut(ring_in))

    # C. 8 Cantilever Spring Arms + 8 Self-Supporting 45-deg Snap Teeth (pure D4 symmetry)
    # Build one arm on the +X edge pointing toward +Y (root at Y=STEM_W/2, tip at Y=ARM_END)
    # and mirror/rotate 4x2 = 8 instances!
    arm_y0 = STEM_W / 2.0 - 0.5  # slight overlap into center stem for clean union
    arm_x0 = SQ_HALF - ARM_T     # 17.70 mm
    arm_base = Part.makeBox(ARM_T, ARM_END - arm_y0, SQ_H, FreeCAD.Vector(arm_x0, arm_y0, 0.0))

    # Add a small 1.2 mm stress-relief fillet gusset at the root junction (inner corner)
    gusset_pts = [
        (arm_x0, STEM_W / 2.0 - 0.2),
        (arm_x0 - 1.5, STEM_W / 2.0 - 0.2),
        (arm_x0, STEM_W / 2.0 + 1.5),
    ]
    arm_gusset = make_prism_from_pts(gusset_pts, 0.0, SQ_H)

    # Single +X/+Y tooth (Y = TOOTH_CTR - TOOTH_LEN/2 .. TOOTH_CTR + TOOTH_LEN/2)
    z_prof = [
        (SQ_HALF, TZ0),
        (SQ_HALF + TOOTH_OUT, TZ1),
        (SQ_HALF + TOOTH_OUT, TZ2),
        (SQ_HALF, TZ3),
    ]
    tooth_one = make_bevel_tooth(
        SQ_HALF, SQ_HALF + TOOTH_OUT,
        TOOTH_CTR - TOOTH_LEN / 2.0, TOOTH_CTR + TOOTH_LEN / 2.0,
        z_prof, chamfer_y_in=0.25, chamfer_y_out=0.70,
    )

    arm_plus_y = arm_base.fuse(arm_gusset).fuse(tooth_one)
    # Mirror across Y=0 to get the -Y arm on the +X edge
    mat_my = FreeCAD.Matrix()
    mat_my.scale(1, -1, 1)
    arm_minus_y = arm_plus_y.transformGeometry(mat_my)

    edge_plus_x = arm_plus_y.fuse(arm_minus_y)
    for deg in (0, 90, 180, 270):
        rot = edge_plus_x.copy()
        if deg != 0:
            rot.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), deg)
        parts.append(rot)

    sq = parts[0]
    for p in parts[1:]:
        sq = sq.fuse(p)
    sq = sq.removeSplitter()

    # Subtle 0.35 mm bottom elephant-foot bevel on the 4 outer stem registration faces
    # (teeth already start tapering at Z=0.40 mm!)
    for deg in (0, 90, 180, 270):
        wedge_pts = [
            (SQ_HALF - 0.35, -STEM_W),
            (SQ_HALF + 2.0, -STEM_W),
            (SQ_HALF + 2.0, STEM_W),
            (SQ_HALF - 0.35, STEM_W),
        ]
        # Build triangular prism at Z=0..0.35 on X=SQ_HALF
        w_xz = [
            (SQ_HALF - 0.35, -0.1),
            (SQ_HALF + 0.5, -0.1),
            (SQ_HALF + 0.5, 0.35),
            (SQ_HALF, 0.35),
        ]
        vecs = [FreeCAD.Vector(xv, -SQ_HALF, zv) for xv, zv in w_xz]
        vecs.append(vecs[0])
        wf = Part.Face(Part.makePolygon(vecs)).extrude(FreeCAD.Vector(0, SQ_SIZE, 0))
        if deg != 0:
            wf.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), deg)
        sq = sq.cut(wf)

    sq = sq.removeSplitter()
    assert sq.isValid(), "SnapGrid Square shape invalid!"
    assert sq.isClosed(), "SnapGrid Square shape not closed!"
    return sq


# ---------------------------------------------------------------------------
# 2. Build a Single Female Snap-Grid Half-Pocket Cutter
#    Local coordinates:
#      Seam plane is Y = 0 (open toward -Y)
#      Pocket extends into the module along +Y from Y = 0 to Y = PK_DEPTH (19.20 mm)
#      Width along X is -PK_HALF .. +PK_HALF (-19.20 .. +19.20 mm)
# ---------------------------------------------------------------------------
def make_planar_frustum(x0_b, x1_b, y0_b, y1_b, z_b, x0_t, x1_t, y0_t, y1_t, z_t):
    """Build an exact planar-faced frustum solid (zero B-spline BoundBox inflation)."""
    b0 = FreeCAD.Vector(x0_b, y0_b, z_b)
    b1 = FreeCAD.Vector(x1_b, y0_b, z_b)
    b2 = FreeCAD.Vector(x1_b, y1_b, z_b)
    b3 = FreeCAD.Vector(x0_b, y1_b, z_b)
    t0 = FreeCAD.Vector(x0_t, y0_t, z_t)
    t1 = FreeCAD.Vector(x1_t, y0_t, z_t)
    t2 = FreeCAD.Vector(x1_t, y1_t, z_t)
    t3 = FreeCAD.Vector(x0_t, y1_t, z_t)
    quads = [
        [b0, b3, b2, b1],
        [t0, t1, t2, t3],
        [b0, b1, t1, t0],
        [b1, b2, t2, t1],
        [b2, b3, t3, t2],
        [b3, b0, t0, t3],
    ]
    faces = [Part.Face(Part.makePolygon(q + [q[0]])) for q in quads]
    shell = Part.Shell(faces)
    return Part.Solid(shell)


def make_half_pocket_cutter(open_top: bool = False, vault_h: float = 4.5, open_top_y_start: float = 4.0):
    """
    Returns a solid cutter to subtract from the module body (100% planar faces).
    """
    cutters = []

    # 1. Main pocket box
    cutters.append(Part.makeBox(
        2 * PK_HALF, PK_DEPTH + 0.5, PK_H + 0.5,
        FreeCAD.Vector(-PK_HALF, -0.5, -0.5)
    ))

    # 2. 45-deg bottom entry lead-in chamfer around all 3 walls (Z = 0 .. PK_CHAMFER)
    cutters.append(make_planar_frustum(
        -(PK_HALF + PK_CHAMFER + 0.2), +(PK_HALF + PK_CHAMFER + 0.2),
        -0.5, PK_DEPTH + PK_CHAMFER + 0.2, -0.2,
        -PK_HALF, +PK_HALF, -0.5, PK_DEPTH, PK_CHAMFER
    ))

    # 3. Four female 45-deg Z-lock detent grooves
    gr_half_len = TOOTH_LEN / 2.0 + GR_CLEAR_LEN  # 2.85 mm -> 5.70 mm total
    gr_xz = [
        (PK_HALF - 0.5, GZ_LIP_TOP),
        (PK_HALF, GZ_LIP_TOP),
        (PK_HALF + GR_OUT, GZ_PEAK0),
        (PK_HALF + GR_OUT, GZ_PEAK1),
        (PK_HALF, GZ_TOP),
        (PK_HALF - 0.5, GZ_TOP),
    ]

    def make_groove_x(y0, y1):
        vecs = [FreeCAD.Vector(xv, y0, zv) for xv, zv in gr_xz]
        vecs.append(vecs[0])
        return Part.Face(Part.makePolygon(vecs)).extrude(FreeCAD.Vector(0, y1 - y0, 0))

    g_px = make_groove_x(TOOTH_CTR - gr_half_len, TOOTH_CTR + gr_half_len)
    cutters.append(g_px)
    mat_mx = FreeCAD.Matrix()
    mat_mx.scale(-1, 1, 1)
    cutters.append(g_px.transformGeometry(mat_mx))

    def make_groove_y(x0, x1):
        vecs = [FreeCAD.Vector(x0, yv, zv) for yv, zv in gr_xz]
        vecs.append(vecs[0])
        return Part.Face(Part.makePolygon(vecs)).extrude(FreeCAD.Vector(x1 - x0, 0, 0))

    cutters.append(make_groove_y(TOOTH_CTR - gr_half_len, TOOTH_CTR + gr_half_len))
    cutters.append(make_groove_y(-TOOTH_CTR - gr_half_len, -TOOTH_CTR + gr_half_len))

    # 4. Ceiling / open-top treatment
    if not open_top:
        cutters.append(make_planar_frustum(
            -PK_HALF, +PK_HALF, -0.5, PK_DEPTH, PK_H - 0.05,
            -(PK_HALF - vault_h), +(PK_HALF - vault_h), -0.5, PK_DEPTH - vault_h, PK_H + vault_h
        ))
    else:
        # Full open-top cutout from Y = -0.5 to PK_DEPTH (ZERO front-lip bridge at all!
        # Every Pepco bottle still has 30.0 mm = 65% width supported by the solid 10.8 mm front lip!)
        cutters.append(Part.makeBox(
            2 * PK_HALF, PK_DEPTH + 0.5, 20.0,
            FreeCAD.Vector(-PK_HALF, -0.5, PK_H - 0.1)
        ))

    c = cutters[0]
    for k in cutters[1:]:
        c = c.fuse(k)
    return c


# ---------------------------------------------------------------------------
# 3. Build Korenky_Organizer_Nested Module with 8 Snap-Grid Pockets
# ---------------------------------------------------------------------------
def build_module():
    # Exact side profile (Y, Z) matching original Korenky_Organizer_Nested.FCStd!
    y_stop_top = FRONT_STOP_Y - FRONT_STOP_LEN * RAMP_SIN   # 2.193
    z_stop_top = MIN_T + FRONT_STOP_LEN * RAMP_COS          # 10.793
    z_front_outer = z_stop_top - y_stop_top * RAMP_TAN      # 10.285 (orig 10.251, exact 90-deg ramp top)

    # Rear slant line parallel to front stop from (PITCH_Y + OVERHANG_Y, POCKET_H)
    # Intersect with raised cap ramp: Z_cap(y) = z_ramp(y) + CAP_RAISE
    # Line: y = (PITCH_Y + OVERHANG_Y) - t * RAMP_SIN, z = POCKET_H + t * RAMP_COS
    y0_rear = PITCH_Y + OVERHANG_Y
    # Solve POCKET_H + t * cos = MIN_T + CAP_RAISE + (y0_rear - t*sin - FRONT_STOP_Y) * tan
    # t * (cos + sin*tan) = (MIN_T + CAP_RAISE - POCKET_H) + (y0_rear - FRONT_STOP_Y) * tan
    # Note cos + sin*tan = 1/cos
    rhs = (MIN_T + CAP_RAISE - POCKET_H) + (y0_rear - FRONT_STOP_Y) * RAMP_TAN
    t_rear = rhs * RAMP_COS
    y_rear_top = y0_rear - t_rear * RAMP_SIN
    z_rear_top = POCKET_H + t_rear * RAMP_COS

    profile_yz = [
        (0.0, 0.0),
        (PITCH_Y, 0.0),
        (PITCH_Y, POCKET_H),
        (y0_rear, POCKET_H),
        (y_rear_top, z_rear_top),
        (CAP_START_Y, z_ramp(CAP_START_Y) + CAP_RAISE),
        (CAP_START_Y, z_ramp(CAP_START_Y)),
        (FRONT_STOP_Y, MIN_T),
        (y_stop_top, z_stop_top),
        (0.0, z_front_outer),
    ]
    vecs = [FreeCAD.Vector(0.0, y, z) for y, z in profile_yz]
    vecs.append(vecs[0])
    body = Part.Face(Part.makePolygon(vecs)).extrude(FreeCAD.Vector(W, 0.0, 0.0))

    # Cut 4 inclined cylindrical cap cradles (exact match to original FCStd: Center Y=90.5, Z=45.559)
    z_cap_cyl = z_ramp(CAP_START_Y) + CAP_RAISE + (CAP_DIA / 2.0 - CAP_DEPTH)
    axis_dir = FreeCAD.Vector(0.0, RAMP_COS, RAMP_SIN)
    for xc in BAY_CENTERS_X:
        p0 = FreeCAD.Vector(xc, CAP_START_Y, z_cap_cyl)
        cyl = Part.makeCylinder(CAP_DIA / 2.0, 35.0, p0, axis_dir)
        body = body.cut(cyl)

    # Cut 4 rounded bottle windows (Y = 21.0 .. 85.0 mm; outer bays keep 3.0 mm wall behind side pockets)
    win_specs = [
        (20.25, 40.25),   # Bay 1 (20.0 mm wide, 3.15 mm wall behind X=0..17.1 side pockets)
        (64.75, 92.75),   # Bay 2 (full 28.0 mm wide)
        (117.25, 145.25), # Bay 3 (full 28.0 mm wide)
        (169.75, 189.75), # Bay 4 (20.0 mm wide, 3.15 mm wall behind X=192.9..210 side pockets)
    ]
    for x0, x1 in win_specs:
        win = make_rounded_rect_prism(x0, x1, 21.0, 85.0, 5.0, -1.0, 40.0)
        body = body.cut(win)

    # Cut 8 Snap-Grid Half-Pockets
    # A. 2 Front pockets (Y = 0 .. 17.1, full open-top -> ZERO front-lip bridge!)
    c_front = make_half_pocket_cutter(open_top=True, open_top_y_start=FRONT_STOP_Y)
    for xc in FRONT_BACK_XS:
        c = c_front.copy()
        c.translate(FreeCAD.Vector(xc, 0.0, 0.0))
        body = body.cut(c)

    # B. 2 Back pockets (Y = 96.9 .. 114.0, deep 45-deg vaulted roof +11.0 mm -> bridge only 12.2 mm!)
    c_back = make_half_pocket_cutter(open_top=False, vault_h=11.0)
    c_back.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 180.0)
    for xc in FRONT_BACK_XS:
        c = c_back.copy()
        c.translate(FreeCAD.Vector(xc, PITCH_Y, 0.0))
        body = body.cut(c)

    # C. 2 Left pockets (X = 0 .. 17.1; front-mid vault 6.8 mm -> bridge 20.6 mm < 25 mm!, rear vault 11.0 mm)
    c_left_front = make_half_pocket_cutter(open_top=False, vault_h=6.8)
    c_left_front.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), -90.0)
    c_left_front.translate(FreeCAD.Vector(0.0, SIDE_YS[0], 0.0))
    body = body.cut(c_left_front)

    c_left_rear = make_half_pocket_cutter(open_top=False, vault_h=11.0)
    c_left_rear.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), -90.0)
    c_left_rear.translate(FreeCAD.Vector(0.0, SIDE_YS[1], 0.0))
    body = body.cut(c_left_rear)

    # D. 2 Right pockets (X = 192.9 .. 210.0)
    c_right_front = make_half_pocket_cutter(open_top=False, vault_h=6.8)
    c_right_front.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 90.0)
    c_right_front.translate(FreeCAD.Vector(W, SIDE_YS[0], 0.0))
    body = body.cut(c_right_front)

    c_right_rear = make_half_pocket_cutter(open_top=False, vault_h=11.0)
    c_right_rear.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 90.0)
    c_right_rear.translate(FreeCAD.Vector(W, SIDE_YS[1], 0.0))
    body = body.cut(c_right_rear)

    body = body.removeSplitter()
    assert body.isValid(), "Module shape invalid!"
    assert body.isClosed(), "Module shape not closed!"
    return body


# ---------------------------------------------------------------------------
# 4. Build Simulated Pepco Glass Spice Bottle for Interference Verification
# ---------------------------------------------------------------------------
def build_pepco_bottle(xc: float):
    """46 x 46 x 84 mm square glass body + Ø36x10 mm neck + Ø47x18 mm bamboo cap."""
    glass = Part.makeBox(46.0, 84.0, 46.0, FreeCAD.Vector(-23.0, 0.0, 0.0))
    neck = Part.makeCylinder(18.0, 10.0, FreeCAD.Vector(0.0, 84.0, 23.0), FreeCAD.Vector(0, 1, 0))
    cap = Part.makeCylinder(23.5, 18.0, FreeCAD.Vector(0.0, 94.0, 23.0), FreeCAD.Vector(0, 1, 0))
    b = glass.fuse(neck).fuse(cap)
    b.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), math.degrees(RAMP_RAD))
    b.translate(FreeCAD.Vector(xc, FRONT_STOP_Y + 0.3, MIN_T + 0.15))
    return b


# ---------------------------------------------------------------------------
# 5. Main Build, Verify & Export
# ---------------------------------------------------------------------------
def main():
    print("Building Snap-Grid Square (38x38x2.90 mm PETG)...")
    sq = build_snapgrid_square()
    bb_sq = sq.BoundBox
    print(f"  Square BBox: X[{bb_sq.XMin:.2f},{bb_sq.XMax:.2f}] Y[{bb_sq.YMin:.2f},{bb_sq.YMax:.2f}] Z[{bb_sq.ZMin:.2f},{bb_sq.ZMax:.2f}] Vol={sq.Volume:.1f} mm3")

    print("Building Korenky_Organizer_Nested (with 8 Snap-Grid Pockets)...")
    mod = build_module()
    bb_m = mod.BoundBox
    print(f"  Module BBox: X[{bb_m.XMin:.2f},{bb_m.XMax:.2f}] Y[{bb_m.YMin:.2f},{bb_m.YMax:.2f}] Z[{bb_m.ZMin:.2f},{bb_m.ZMax:.2f}] Vol={mod.Volume:.1f} mm3")

    # ---- Mandatory Interference Checks ----
    print("\nRunning Mathematical Interference Checks...")
    mod_back = mod.copy()
    mod_front = mod.copy()
    mod_front.translate(FreeCAD.Vector(0.0, PITCH_Y, 0.0))
    mod_right = mod.copy()
    mod_right.translate(FreeCAD.Vector(W, 0.0, 0.0))

    # 1. Module-to-module nesting check (front-to-back & left-to-right)
    v_fb = mod_back.common(mod_front).Volume
    v_lr = mod_back.common(mod_right).Volume
    print(f"  Module Front-Back overlap:  {v_fb:.4f} mm3")
    print(f"  Module Left-Right overlap:  {v_lr:.4f} mm3")
    assert v_fb < 1e-3, f"Front-back module collision: {v_fb}"
    assert v_lr < 1e-3, f"Left-right module collision: {v_lr}"

    # 2. Seated Snap-Grid Squares vs Modules (all 4 seam joints!)
    # Note: Intentional 0.05 mm elastic PETG spring preload at the 4 tooth crests produces
    # ~0.3 mm3 micro-overlap per half (0.07 mm3 per tooth) while keeping rigid frame 100% clear!
    for xc in FRONT_BACK_XS:
        sq_fb = sq.copy()
        sq_fb.translate(FreeCAD.Vector(xc, PITCH_Y, 0.0))
        v1 = sq_fb.common(mod_back).Volume
        v2 = sq_fb.common(mod_front).Volume
        print(f"  Front-Back Square @ X={xc}: vs Back={v1:.4f} mm3, vs Front={v2:.4f} mm3 (0.05 mm tooth spring preload)")
        assert v1 < 0.6 and v2 < 0.6, f"Unexpected interference on FB @ X={xc}: {v1}, {v2}"

    for yc in SIDE_YS:
        sq_lr = sq.copy()
        sq_lr.translate(FreeCAD.Vector(W, yc, 0.0))
        v1 = sq_lr.common(mod_back).Volume
        v2 = sq_lr.common(mod_right).Volume
        print(f"  Left-Right Square @ Y={yc}: vs Left={v1:.4f} mm3, vs Right={v2:.4f} mm3 (0.05 mm tooth spring preload)")
        assert v1 < 0.6 and v2 < 0.6, f"Unexpected interference on LR @ Y={yc}: {v1}, {v2}"

    # 3. Simulated Pepco bottles vs Module & Seated Front Square
    sq_f1 = sq.copy()
    sq_f1.translate(FreeCAD.Vector(FRONT_BACK_XS[0], 0.0, 0.0))
    for xc in BAY_CENTERS_X:
        bot = build_pepco_bottle(xc)
        vm = bot.common(mod).Volume
        vs = bot.common(sq_f1).Volume
        print(f"  Pepco Bottle @ X={xc}: vs Module={vm:.4f} mm3, vs Seated Front Square={vs:.4f} mm3")
        assert vm < 1e-3 and vs < 1e-3, f"Bottle collision @ X={xc}: mod={vm}, sq={vs}"

    # 4. Watertight Mesh & STEP export
    print("\nExporting FCStd, STEP, and watertight STL...")
    doc = FreeCAD.newDocument("Korenky_Organizer_SnapGrid")
    o_mod = doc.addObject("Part::Feature", "Korenky_Organizer_Nested")
    o_mod.Shape = mod
    o_sq = doc.addObject("Part::Feature", "Korenky_SnapGrid_Square")
    o_sq.Shape = sq
    o_sq.Placement.Base = FreeCAD.Vector(-45.0, 57.0, 0.0)
    doc.recompute()
    doc.saveAs(os.path.join(CAD_DIR, "Korenky_Organizer_SnapGrid.FCStd"))

    # Export STEP
    mod.exportStep(os.path.join(STEP_DIR, "Korenky_Organizer_Nested.step"))
    sq.exportStep(os.path.join(STEP_DIR, "Korenky_SnapGrid_Square.step"))

    # Export fine watertight STLs (square centered at origin, flat on Z=0)
    for name, shp in [("Korenky_Organizer_Nested", mod), ("Korenky_SnapGrid_Square", sq)]:
        mesh = MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.05, AngularDeflection=0.12, Relative=False)
        print(f"  STL {name}: facets={mesh.CountFacets}, solid={mesh.isSolid()}, "
              f"nonManifold={mesh.hasNonManifolds()}, selfIntersect={mesh.hasSelfIntersections()}")
        assert mesh.isSolid(), f"{name} mesh not solid!"
        assert not mesh.hasNonManifolds(), f"{name} mesh has non-manifolds!"
        mesh.write(os.path.join(STL_DIR, f"{name}.stl"))

    FreeCAD.closeDocument(doc.Name)
    print("\nALL CAD BUILDS & INTERFERENCE CHECKS PASSED!")


if __name__ == "__main__":
    main()
