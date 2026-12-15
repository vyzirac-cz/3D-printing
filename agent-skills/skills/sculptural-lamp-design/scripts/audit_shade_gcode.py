#!/usr/bin/env python3
"""
Standalone G2/G3 arc-decoded G-code overlap audit and clipped 4-panel slice preview
for sculptural lamp shade .3mf files.

Usage:
  ~/.local/bin/uv run --with numpy --with pillow python3 audit_shade_gcode.py \
    --threemf /path/to/Shade_ClickLock_PETG_COREONE_06.3mf \
    --out-png /path/to/renders/slice_check.png \
    --copy-png /path/to/artifacts/slice_check.png
"""

import argparse
import math
import os
import re
import shutil
import subprocess
import numpy as np
from PIL import Image, ImageDraw

PS_BIN = os.path.expanduser("~/.local/bin/prusa-slicer")


def parse_layer_full(txt):
    m = re.search(r";Z:([0-9.]+)", txt)
    z = float(m.group(1)) if m else -1.0
    ext_segs = []
    cx, cy = None, None
    for line in txt.splitlines():
        if line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            cmd = line[:2]
            mx = re.search(r"X([-0-9.]+)", line)
            my = re.search(r"Y([-0-9.]+)", line)
            me = re.search(r"E([-0-9.]+)", line)
            mi = re.search(r"I([-0-9.]+)", line)
            mj = re.search(r"J([-0-9.]+)", line)
            e = float(me.group(1)) if me else 0.0
            nx = float(mx.group(1)) if mx else cx
            ny = float(my.group(1)) if my else cy
            if cx is not None and nx is not None and (nx != cx or ny != cy):
                if e > 0:
                    if cmd in ("G2", "G3") and (mi or mj):
                        ii = float(mi.group(1)) if mi else 0.0
                        jj = float(mj.group(1)) if mj else 0.0
                        ox, oy = cx + ii, cy + jj
                        r = math.hypot(ii, jj)
                        a0 = math.atan2(cy - oy, cx - ox)
                        a1 = math.atan2(ny - oy, nx - ox)
                        da = a1 - a0
                        if cmd == "G2":
                            while da >= 0:
                                da -= 2.0 * math.pi
                        else:
                            while da <= 0:
                                da += 2.0 * math.pi
                        steps = max(4, int(math.ceil(abs(da) * r / 0.25)))
                        px, py = cx, cy
                        for s in range(1, steps + 1):
                            ang = a0 + da * (s / steps)
                            qx, qy = ox + r * math.cos(ang), oy + r * math.sin(ang)
                            ext_segs.append((px, py, qx, qy))
                            px, py = qx, qy
                    else:
                        ext_segs.append((cx, cy, nx, ny))
            cx, cy = nx, ny
    return z, ext_segs


def densify(segs, step=0.15):
    pts = []
    for x0, y0, x1, y1 in segs:
        d = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(math.ceil(d / step)))
        for k in range(n):
            u = k / n
            pts.append((x0 + u * (x1 - x0), y0 + u * (y1 - y0)))
    return np.array(pts)


def make_panel(layers_raw, title, layer_idx, extr_width, zoom_box=None, prev_layer_idx=None):
    p = Image.new("RGB", (400, 440), (24, 26, 30))
    draw = ImageDraw.Draw(p)
    z, ext = parse_layer_full(layers_raw[layer_idx])
    if zoom_box is None:
        scale, mx, my = 352.0 / 180.0, 125.0, 110.0
    else:
        mx, my, half_w = zoom_box
        scale = 352.0 / (2.0 * half_w)

    def to_px(x, y):
        return (200.0 + (x - mx) * scale, 232.0 - (y - my) * scale)

    if prev_layer_idx is not None:
        _, ext_prev = parse_layer_full(layers_raw[prev_layer_idx])
        pw = max(2, int(round(extr_width * scale)))
        for x0, y0, x1, y1 in ext_prev:
            draw.line([to_px(x0, y0), to_px(x1, y1)], fill=(65, 145, 255), width=pw)

    ew = max(2, int(round(extr_width * scale))) if zoom_box else 2
    col = (255, 110, 60) if zoom_box else (255, 185, 75)
    for x0, y0, x1, y1 in ext:
        draw.line([to_px(x0, y0), to_px(x1, y1)], fill=col, width=ew)

    # Strict panel clipping frame
    draw.rectangle([0, 0, 400, 41], fill=(24, 26, 30))
    draw.rectangle([0, 425, 400, 440], fill=(24, 26, 30))
    draw.rectangle([0, 0, 11, 440], fill=(24, 26, 30))
    draw.rectangle([389, 0, 400, 440], fill=(24, 26, 30))
    draw.rectangle([12, 42, 388, 424], outline=(60, 64, 72), width=1)
    draw.text((16, 14), f"{title} (Z={z:.1f}mm)", fill=(235, 238, 242))
    return p


def audit_stl_overhangs(stl_path, extr_width=0.68, layer_height=0.20, max_allowed_deg=55.0):
    """Audit EVERY outer-wall triangle of a shade STL for true outward overhang & bead overlap.
    Catches 56-62 deg single-wall PETG rippling/pillowing that PrusaSlicer's ~65 deg overhang flag misses!
    """
    import trimesh
    m = trimesh.load(stl_path, force="mesh")
    v = m.vertices
    zmax = float(v[:, 2].max())
    fc = v[m.faces].mean(axis=1)
    fn = m.face_normals
    rxy = np.hypot(fc[:, 0], fc[:, 1])
    radial_dot = fn[:, 0] * (fc[:, 0] / np.maximum(rxy, 1e-6)) + fn[:, 1] * (fc[:, 1] / np.maximum(rxy, 1e-6))
    mask = (fc[:, 2] > 3.0) & (fc[:, 2] < zmax - 1.0) & (np.abs(fn[:, 2]) < 0.95) & (radial_dot > 0.05)

    n_horiz = np.hypot(fn[mask, 0], fn[mask, 1])
    nz = fn[mask, 2]
    z_m = fc[mask, 2]
    out_mask = nz < 0
    in_mask = nz > 0
    out_angs = np.degrees(np.arctan2(-nz[out_mask], np.maximum(n_horiz[out_mask], 1e-6))) if np.any(out_mask) else np.array([0.0])
    in_angs = np.degrees(np.arctan2(nz[in_mask], np.maximum(n_horiz[in_mask], 1e-6))) if np.any(in_mask) else np.array([0.0])

    max_out = float(out_angs.max())
    p995_out = float(np.percentile(out_angs, 99.5))
    worst_z = float(z_m[out_mask][np.argmax(out_angs)]) if np.any(out_mask) else 0.0
    max_in = float(in_angs.max())
    step_xy = layer_height * math.tan(math.radians(max_out))
    overlap_pct = max(0.0, (extr_width - step_xy) / extr_width * 100.0)
    print(
        f"STL Overhang Audit ({os.path.basename(stl_path)}): "
        f"max_out={max_out:.1f} deg (P99.5={p995_out:.1f} deg @ Z={worst_z:.1f}mm) | "
        f"max_in={max_in:.1f} deg | min_overlap@{extr_width:.2f}mm={overlap_pct:.0f}%"
    )
    if max_out > 50.0:
        print(f"  WARNING: Outward overhang {max_out:.1f} deg > 50 deg target (risk of single-wall PETG rippling near Z={worst_z:.1f}mm)!")
    assert max_out <= max_allowed_deg, (
        f"FAIL: Outward overhang {max_out:.1f} deg @ Z={worst_z:.1f}mm exceeds {max_allowed_deg:.1f} deg ceiling "
        f"(overlap={overlap_pct:.0f}% on {extr_width:.2f}mm bead)!"
    )
    return max_out, p995_out, worst_z, overlap_pct


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--threemf", required=True)
    ap.add_argument("--stl", default="", help="Optional shade STL path for full outer-mesh overhang angle audit")
    ap.add_argument("--max-overhang-deg", type=float, default=55.0)
    ap.add_argument("--extr-width", type=float, default=0.68)
    ap.add_argument("--out-png", required=True)
    ap.add_argument("--copy-png", default="")
    args = ap.parse_args()

    if args.stl:
        audit_stl_overhangs(args.stl, extr_width=args.extr_width, max_allowed_deg=args.max_overhang_deg)

    gc = "/tmp/audit_shade_tmp.gcode"
    r = subprocess.run([PS_BIN, "--no-binary-gcode", "--export-gcode", "-o", gc, args.threemf], capture_output=True, text=True)
    assert r.returncode == 0, f"Slice failed: {r.stderr}"

    gcode = open(gc, encoding="utf-8", errors="replace").read()
    layers_raw = gcode.split(";LAYER_CHANGE")
    n_layers = len(layers_raw) - 1
    ovh = gcode.count(";TYPE:Overhang perimeter")
    arcs = gcode.count("\nG2 ") + gcode.count("\nG3 ")
    l1_retr = layers_raw[1].count("G1 E-") if n_layers >= 1 else -1
    l12_retr = layers_raw[12].count("G1 E-") if n_layers >= 12 else -1
    above_infill = sum(L.count(";TYPE:Internal infill") for L in layers_raw[12:])
    bridges = gcode.count(";TYPE:Bridge infill")
    print(f"Layers: {n_layers} | G2/G3 arcs: {arcs} | overhang_segs: {ovh} | L1_retr: {l1_retr} | L12_retr: {l12_retr} | above_infill: {above_infill} | bridges: {bridges}")
    assert l1_retr <= 20, f"Messy Layer 1 detected (L1_retr={l1_retr} > 20)!"
    assert above_infill == 0, f"Internal infill leaked above Z=2.2mm ({above_infill})!"
    assert bridges == 0, f"Unexpected bridge infill ({bridges})!"

    # Dense lower-belly sampling (Z=10..45mm where outward flare peaks!) + mid/upper heights
    lower_idxs = [k for k in [15, 50, 75, 100, 125, 150, 175, 225] if k + 1 < n_layers]
    upper_idxs = [int(f * n_layers) for f in (0.35, 0.50, 0.70, 0.90) if int(f * n_layers) + 1 < n_layers]
    sample_idxs = sorted(set(lower_idxs + upper_idxs))
    min_ov_all = 100.0
    for idx in sample_idxs:
        z0, seg0 = parse_layer_full(layers_raw[idx])
        z1, seg1 = parse_layer_full(layers_raw[idx + 1])
        p0, p1 = densify(seg0), densify(seg1)
        dists = []
        for k in range(0, len(p1), 300):
            diff = p1[k : k + 300, None, :] - p0[None, :, :]
            dists.append(np.sqrt(np.min(np.sum(diff * diff, axis=-1), axis=-1)))
        dists = np.concatenate(dists)
        ov = np.maximum(0.0, (args.extr_width - dists) / args.extr_width * 100.0)
        min_ov_all = min(min_ov_all, float(ov.min()))
        print(
            f"  Z={z0:5.1f}->{z1:5.1f}mm | shift p50={np.percentile(dists,50):.3f} p95={np.percentile(dists,95):.3f} "
            f"MAX={dists.max():.3f}mm | min_overlap={ov.min():.0f}% (p05={np.percentile(ov,5):.0f}%)"
        )

    mid_idx = int(0.50 * n_layers)
    _, ext_mid = parse_layer_full(layers_raw[mid_idx])
    best_pt = max([(s[2], s[3]) for s in ext_mid], key=lambda q: math.hypot(q[0] - 125.0, q[1] - 110.0))

    combo = Image.new("RGB", (1600, 440), (24, 26, 30))
    combo.paste(make_panel(layers_raw, "L1: Bayonet Ring", 1, args.extr_width), (0, 0))
    combo.paste(make_panel(layers_raw, "L12: Open Transition", 12, args.extr_width), (400, 0))
    combo.paste(make_panel(layers_raw, f"L{mid_idx}: Mid Cross-Section", mid_idx, args.extr_width), (800, 0))
    combo.paste(
        make_panel(
            layers_raw,
            f"ZOOM L{mid_idx-1}(blue)->L{mid_idx}(orange)",
            mid_idx,
            args.extr_width,
            zoom_box=(best_pt[0], best_pt[1], 14.0),
            prev_layer_idx=mid_idx - 1,
        ),
        (1200, 0),
    )
    os.makedirs(os.path.dirname(args.out_png), exist_ok=True)
    combo.save(args.out_png)
    if args.copy_png:
        os.makedirs(os.path.dirname(args.copy_png), exist_ok=True)
        shutil.copy2(args.out_png, args.copy_png)
    os.remove(gc)
    print(f"Audit complete (overall min_overlap={min_ov_all:.0f}%). Saved: {args.out_png}")


if __name__ == "__main__":
    main()
