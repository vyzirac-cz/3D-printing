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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--threemf", required=True)
    ap.add_argument("--extr-width", type=float, default=0.68)
    ap.add_argument("--out-png", required=True)
    ap.add_argument("--copy-png", default="")
    args = ap.parse_args()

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

    sample_idxs = [15, int(0.15 * n_layers), int(0.35 * n_layers), int(0.50 * n_layers), int(0.70 * n_layers), int(0.90 * n_layers)]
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
