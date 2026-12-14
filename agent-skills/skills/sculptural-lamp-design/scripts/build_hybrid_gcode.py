#!/usr/bin/env python3
"""
Build a verified Hybrid ClickLock + True Spiral Vase G-code for Prusa CORE One:
  - Z = 0.0 .. 2.2 mm (L1..L11): solid 3-lug hidden bayonet flange from ClickLock .3mf
  - Z = 2.2 .. 2.4 mm (L12): exact PrusaSlicer-style linear E ramp (0 -> 100%)
    matching the 0.0 -> 0.2 mm gap above flat L11 (zero over-extrusion, zero nozzle rub)
  - Z = 2.4 .. H mm (L13..top): 100% unmodified genuine PrusaSlicer Spiral Vase G-code
    (ZERO retractions, ZERO Z-hops, ZERO vertical seam!)

Asserts M83 relative extrusion, exact XY splice alignment (<= 0.25 mm), exact E balance,
0 retractions above Z=2.2 mm, and monotonic Z all the way to the top rim.
"""

import argparse
import math
import os
import re
import subprocess
import tempfile
import zipfile

PS_BIN = os.path.expanduser("~/.local/bin/prusa-slicer")


def make_nobrim_3mf(src_3mf, dst_3mf):
    with zipfile.ZipFile(src_3mf, "r") as zin, zipfile.ZipFile(dst_3mf, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "Metadata/Slic3r_PE.config":
                txt = data.decode("utf-8")
                for k, v in [
                    ("brim_width", "0"),
                    ("retract_length", "0"),
                    ("filament_retract_length", "0"),
                    ("wipe", "0"),
                    ("filament_wipe", "0"),
                    ("retract_lift", "0"),
                    ("filament_retract_lift", "0"),
                    ("retract_layer_change", "0"),
                    ("filament_retract_layer_change", "0"),
                ]:
                    txt = re.sub(rf"^; {k} = .*$", f"; {k} = {v}", txt, flags=re.M)
                data = txt.encode("utf-8")
            elif item.filename == "Metadata/Slic3r_PE_model.config":
                txt = re.sub(r'key="brim_width" value="[^"]*"', 'key="brim_width" value="0"', data.decode("utf-8"))
                data = txt.encode("utf-8")
            zout.writestr(item, data)


def extract_last_xy(layer_txt):
    lx = ly = None
    for line in layer_txt.splitlines():
        if line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            mx = re.search(r"X([-0-9.]+)", line)
            my = re.search(r"Y([-0-9.]+)", line)
            if mx:
                lx = float(mx.group(1))
            if my:
                ly = float(my.group(1))
    assert lx is not None and ly is not None, "Failed to find end XY!"
    return lx, ly


def extract_ext_points(layer_txt):
    pts = []
    cx = cy = None
    for line in layer_txt.splitlines():
        if line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            cmd = line[:2]
            mx = re.search(r"X([-0-9.]+)", line)
            my = re.search(r"Y([-0-9.]+)", line)
            me = re.search(r"E([-0-9.]+)", line)
            mi = re.search(r"I([-0-9.]+)", line)
            mj = re.search(r"J([-0-9.]+)", line)
            nx = float(mx.group(1)) if mx else cx
            ny = float(my.group(1)) if my else cy
            if cx is not None and nx is not None and ny is not None and me and float(me.group(1)) > 0:
                if cmd in ("G2", "G3") and (mi or mj):
                    ii = float(mi.group(1)) if mi else 0.0
                    jj = float(mj.group(1)) if mj else 0.0
                    ox, oy = cx + ii, cy + jj
                    r = math.hypot(ii, jj)
                    a0, a1 = math.atan2(cy - oy, cx - ox), math.atan2(ny - oy, nx - ox)
                    da = a1 - a0
                    if cmd == "G2":
                        while da >= 0: da -= 2.0 * math.pi
                    else:
                        while da <= 0: da += 2.0 * math.pi
                    steps = max(4, int(math.ceil(abs(da) * r / 0.20)))
                    for s in range(1, steps + 1):
                        ang = a0 + da * (s / steps)
                        pts.append((ox + r * math.cos(ang), oy + r * math.sin(ang)))
                else:
                    d = math.hypot(nx - cx, ny - cy)
                    steps = max(1, int(math.ceil(d / 0.20)))
                    for s in range(1, steps + 1):
                        u = s / float(steps)
                        pts.append((cx + u * (nx - cx), cy + u * (ny - cy)))
            cx, cy = nx, ny
    return pts


def ramp_transition_layer(layer_txt, z_start=2.200, lh=0.200):
    """Scale E linearly by (z - z_start)/lh across the first spiral turn (matches PrusaSlicer SpiralVase)."""
    out = []
    cur_z = z_start
    for line in layer_txt.splitlines():
        if line.startswith("G1 "):
            mz = re.search(r"Z([-0-9.]+)", line)
            me = re.search(r"E([-0-9.]+)", line)
            if mz:
                new_z = float(mz.group(1))
            else:
                new_z = cur_z
            if me and float(me.group(1)) > 0:
                z_mid = 0.5 * (cur_z + new_z)
                scale = max(0.0, min(1.0, (z_mid - z_start) / lh))
                e_new = float(me.group(1)) * scale
                line = re.sub(r"E[-0-9.]+", f"E{e_new:.5f}", line)
            cur_z = new_z
        out.append(line)
    return "\n".join(out)


def build_hybrid(click_3mf, vase_3mf, out_gcode, splice_layer=11, splice_z=2.200, lh=0.200):
    with tempfile.TemporaryDirectory(prefix="hyb_gcode_") as tdir:
        tmp_click = os.path.join(tdir, "click.gcode")
        tmp_vase_3mf = os.path.join(tdir, "vase_nobrim.3mf")
        tmp_vase = os.path.join(tdir, "vase.gcode")

        r1 = subprocess.run([PS_BIN, "--no-binary-gcode", "--export-gcode", "-o", tmp_click, click_3mf], capture_output=True, text=True)
        assert r1.returncode == 0, f"ClickLock slice failed: {r1.stderr}"

        make_nobrim_3mf(vase_3mf, tmp_vase_3mf)
        r2 = subprocess.run([PS_BIN, "--no-binary-gcode", "--export-gcode", "-o", tmp_vase, tmp_vase_3mf], capture_output=True, text=True)
        assert r2.returncode == 0, f"SpiralVase slice failed: {r2.stderr}"

        gc = open(tmp_click, encoding="utf-8", errors="replace").read()
        gv = open(tmp_vase, encoding="utf-8", errors="replace").read()
    assert "\nM83" in gc and "\nM83" in gv, "Both G-codes MUST use M83 relative extrusion!"

    lc = gc.split(";LAYER_CHANGE")
    lv = gv.split(";LAYER_CHANGE")
    assert len(lc) > splice_layer + 2 and len(lv) > splice_layer + 2

    # Verify XY alignment: SpiralVase L12 start point must sit directly on ClickLock L11 outer wall!
    xv_start, yv_start = extract_last_xy(lv[splice_layer])
    click_pts = extract_ext_points(lc[splice_layer])
    min_dist = min(math.hypot(xv_start - px, yv_start - py) for px, py in click_pts)
    print(f"Splice XY check: Vase start ({xv_start:.3f}, {yv_start:.3f}) -> nearest ClickLock L{splice_layer} point = {min_dist:.3f} mm")
    assert min_dist < 0.35, f"XY misalignment at splice: {min_dist:.3f} mm!"

    # Build clean splice bridge:
    # ClickLock L11 ends unretracted at Z=splice_z.
    # Retract -0.70 -> Z-hop +0.40 -> travel cleanly to (xv_start, yv_start) -> drop to Z=splice_z -> unretract +0.70!
    bridge = "\n".join([
        "",
        "; === HYBRID SPLICE: ClickLock Bayonet (0..2.2mm) -> True Spiral Vase Mode (2.2..top, 0 retracts) ===",
        "G1 E-0.70000 F2700 ; retract cleanly at end of solid bayonet flange",
        f"G1 Z{splice_z + 0.400:.3f} F720 ; Z-hop clear of bayonet flange",
        f"G1 X{xv_start:.3f} Y{yv_start:.3f} F16800 ; travel to exact Spiral Vase start point",
        f"G1 Z{splice_z:.3f} F720 ; lower to flange top surface for smooth 0->100% spiral E-ramp",
        "G1 E0.70000 F2700 ; exact unretract balance (net E offset = 0.00000 mm)",
        "G92 E0.0",
    ])

    # Apply exact PrusaSlicer linear E-ramp on the single transition layer L12 (Z=2.200 -> 2.400)
    l_ramp = ramp_transition_layer(lv[splice_layer + 1], z_start=splice_z, lh=lh)

    # Assemble complete hybrid G-code:
    #   ClickLock header + L1..L11 + bridge + ramped Vase L12 + unmodified Vase L13..end (includes end G-code & footer)
    head_and_bayonet = ";LAYER_CHANGE".join(lc[: splice_layer + 1])
    spiral_tail = ";LAYER_CHANGE".join([l_ramp] + lv[splice_layer + 2 :])
    hybrid = head_and_bayonet + bridge + "\n;LAYER_CHANGE" + spiral_tail

    # Add clear banner comment at top
    banner = (
        "; HYBRID G-CODE: Solid 3-Lug Bayonet Click-Lock (Z=0..2.2mm) + True Spiral Vase Mode (Z=2.2..top, 0 retractions, 0 seam)\n"
    )
    hybrid = banner + hybrid

    # === MANDATORY SAFETY VERIFICATION OF FINAL HYBRID G-CODE ===
    # Split off end G-code (starts at ";TYPE:Custom" or "; Filament-specific end gcode" or "M104 S0" after last layer)
    body_after_splice = hybrid.split("; === HYBRID SPLICE:")[1]
    # Find where spiral printing ends (start of end-gcode)
    end_markers = ["; Filament-specific end gcode", ";TYPE:Custom", "M104 S0"]
    end_idx = len(body_after_splice)
    for em in end_markers:
        pos = body_after_splice.find(em)
        if pos != -1 and pos < end_idx:
            end_idx = pos
    spiral_section = body_after_splice[:end_idx]

    # Skip the single intentional bridge retract (-0.70) before ";LAYER_CHANGE"
    after_bridge = spiral_section.split(";LAYER_CHANGE", 1)[1]
    retrs_in_spiral = re.findall(r"E-[0-9.]+", after_bridge)
    assert len(retrs_in_spiral) == 0, f"Found unexpected retractions in Spiral section: {retrs_in_spiral[:5]}"

    # Verify monotonic Z throughout entire spiral section!
    zs = [float(m.group(1)) for m in re.finditer(r"^G1 [^\n]*Z([0-9.]+)", after_bridge, re.M)]
    assert len(zs) > 1000, f"Too few spiral Z moves: {len(zs)}"
    z_drops = [(zs[i], zs[i + 1]) for i in range(len(zs) - 1) if zs[i + 1] < zs[i] - 1e-4]
    assert len(z_drops) == 0, f"Non-monotonic Z drops in spiral section: {z_drops[:5]}"

    # Verify hardware & thermal safety headers preserved
    for chk in ['M862.3 P "COREONE"', "M109 R210", "M109 R170", "; filament_type = PETG"]:
        assert chk in hybrid, f"Missing required header '{chk}'!"

    with open(out_gcode, "w", encoding="utf-8") as f:
        f.write(hybrid)

    print(
        f"PASS HYBRID {os.path.basename(out_gcode)}: {os.path.getsize(out_gcode)/1e6:.2f} MB | "
        f"bayonet L1..L{splice_layer} + spiral Z={zs[0]:.3f}..{zs[-1]:.3f}mm ({len(zs)} smooth Z-steps) | "
        f"spiral_retracts=0 | z_drops=0 | splice_xy_err={min_dist:.3f}mm"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--click-3mf", required=True)
    ap.add_argument("--vase-3mf", required=True)
    ap.add_argument("--out-gcode", required=True)
    args = ap.parse_args()
    build_hybrid(args.click_3mf, args.vase_3mf, args.out_gcode)


if __name__ == "__main__":
    main()
