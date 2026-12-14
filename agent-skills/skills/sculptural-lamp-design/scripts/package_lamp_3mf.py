#!/usr/bin/env python3
"""
Package & standalone-verify all Prusa CORE One .3mf projects for a sculptural lamp
(ClickLock 06/04 with solid bayonet height-range modifier, SpiralVase 06/04, Base 06/04).

Reuses the verified Prusa CORE One hardware profiles (non-HF 0.6 ObXidian F0, HF0.4 CHT F1,
210C brush wipe, 240/236C, 0.94 flow, 20-30% fan) from Owl_Lamp templates.
"""

import argparse
import math
import os
import re
import shutil
import subprocess
import zipfile

TEMPLATE_DIR = os.environ.get("LAMP_TEMPLATE_DIR", os.path.expanduser("~/git/3D-printing/Owl_Lamp"))
PS_BIN = os.path.expanduser("~/.local/bin/prusa-slicer")


def read_cfg(path):
    with zipfile.ZipFile(path) as z:
        return z.read("Metadata/Slic3r_PE.config").decode("utf-8")


def build_range_xml(perims=4, max_z=2.2):
    """Solid 3-lug bayonet flange (0..2.2 mm): 4 clean perimeters + 100% rectilinear infill.
    Avoids concentric perimeter fragmentation on spiky ribbed bottom layers."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<objects>
 <object id="1">
  <range min_z="0.000000" max_z="{max_z:.6f}">
   <option opt_key="layer_height">0.2</option>
   <option opt_key="perimeters">{perims}</option>
   <option opt_key="fill_density">100%</option>
   <option opt_key="fill_pattern">rectilinear</option>
  </range>
 </object>
</objects>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", required=True)
    ap.add_argument("--name", required=True, help="Lamp prefix, e.g. Owl or Falcon")
    ap.add_argument("--base-name", default="", help="Base STL stem (without .stl), omit to skip base")
    ap.add_argument("--r-bot", type=float, required=True, help="Shade bottom radius [mm] to auto-size bayonet perimeters")
    ap.add_argument("--r-bore", type=float, default=32.60)
    ap.add_argument("--thumb-shade", required=True)
    ap.add_argument("--thumb-base", default="")
    args = ap.parse_args()

    stl_dir = os.path.join(args.repo_dir, "stl")
    stl_click = os.path.join(stl_dir, f"{args.name}_Shade_ClickLock.stl")
    stl_vase = os.path.join(stl_dir, f"{args.name}_Shade_SpiralVase.stl")
    thumb_shade = open(args.thumb_shade, "rb").read()

    # Clean bayonet flange: 4 perimeters + 100% rectilinear infill (avoids spiky concentric fragmentation)
    perims_06 = 4
    perims_04 = 4

    per_click = {
        "fill_density": "0%",
        "top_solid_layers": "0",
        "bottom_solid_layers": "0",
        "perimeters": "1",
        "brim_width": "0",
        "seam_position": "rear",
        "ensure_vertical_shell_thickness": "disabled",
    }
    per_vase = {
        "fill_density": "0%",
        "top_solid_layers": "0",
        "bottom_solid_layers": "0",
        "perimeters": "1",
        "brim_width": "5",
    }
    per_base = {
        "fill_density": "15%",
        "perimeters": "3",
        "bridge_angle": "0",
    }

    jobs = [
        (
            f"{args.name}_Shade_ClickLock_PETG_COREONE_06.3mf",
            stl_click,
            read_cfg(os.path.join(TEMPLATE_DIR, "Owl_Shade_ClickLock_PETG_COREONE_06.3mf")),
            per_click,
            thumb_shade,
            build_range_xml(perims_06),
            "Prusa CORE One 0.6 nozzle",
            "0",
            "M862.1 P0.6 A0 F0",
            "click",
        ),
        (
            f"{args.name}_Shade_ClickLock_PETG_COREONE_04.3mf",
            stl_click,
            read_cfg(os.path.join(TEMPLATE_DIR, "Owl_Shade_ClickLock_PETG_COREONE_04.3mf")),
            per_click,
            thumb_shade,
            build_range_xml(perims_04),
            "Prusa CORE One HF0.4 nozzle",
            "1",
            "M862.1 P0.4 A0 F1",
            "click",
        ),
        (
            f"{args.name}_Shade_SpiralVase_PETG_COREONE_06.3mf",
            stl_vase,
            read_cfg(os.path.join(TEMPLATE_DIR, "Owl_Shade_SpiralVase_PETG_COREONE_06.3mf")),
            per_vase,
            thumb_shade,
            None,
            "Prusa CORE One 0.6 nozzle",
            "0",
            "M862.1 P0.6 A0 F0",
            "vase",
        ),
        (
            f"{args.name}_Shade_SpiralVase_PETG_COREONE_04.3mf",
            stl_vase,
            read_cfg(os.path.join(TEMPLATE_DIR, "Owl_Shade_SpiralVase_PETG_COREONE_04.3mf")),
            per_vase,
            thumb_shade,
            None,
            "Prusa CORE One HF0.4 nozzle",
            "1",
            "M862.1 P0.4 A0 F1",
            "vase",
        ),
    ]

    if args.base_name:
        stl_base = os.path.join(stl_dir, f"{args.base_name}.stl")
        thumb_base = open(args.thumb_base, "rb").read() if args.thumb_base else thumb_shade
        jobs.extend([
            (
                f"{args.base_name}_PETG_COREONE_06.3mf",
                stl_base,
                read_cfg(os.path.join(TEMPLATE_DIR, "Nest_FlushBase_E14_PETG_COREONE_06.3mf")),
                per_base,
                thumb_base,
                None,
                "Prusa CORE One 0.6 nozzle",
                "0",
                "M862.1 P0.6 A0 F0",
                "base",
            ),
            (
                f"{args.base_name}_PETG_COREONE_04.3mf",
                stl_base,
                read_cfg(os.path.join(TEMPLATE_DIR, "Nest_FlushBase_E14_PETG_COREONE_04.3mf")),
                per_base,
                thumb_base,
                None,
                "Prusa CORE One HF0.4 nozzle",
                "1",
                "M862.1 P0.4 A0 F1",
                "base",
            ),
        ])

    for fname, stl, cfg_text, per_obj, thumb, range_xml, exp_printer, exp_hf, exp_m862, kind in jobs:
        out_p = os.path.join(args.repo_dir, fname)
        r1 = subprocess.run([PS_BIN, "--export-3mf", "--center", "125,110", "-o", out_p, stl], capture_output=True, text=True)
        assert r1.returncode == 0, f"export-3mf failed ({fname}): {r1.stderr}"

        tmp = out_p + ".tmp"
        with zipfile.ZipFile(out_p, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename in (
                    "Metadata/Slic3r_PE.config",
                    "Metadata/thumbnail.png",
                    "Metadata/Prusa_Slicer_layer_config_ranges.xml",
                ):
                    continue
                data = zin.read(item.filename)
                if item.filename == "Metadata/Slic3r_PE_model.config":
                    txt = data.decode("utf-8")
                    tags = "".join(f'  <metadata type="object" key="{k}" value="{v}"/>\n' for k, v in per_obj.items())
                    txt = txt.replace("  <volume ", tags + "  <volume ", 1)
                    data = txt.encode("utf-8")
                zout.writestr(item, data)
            zout.writestr("Metadata/thumbnail.png", thumb)
            zout.writestr("Metadata/Slic3r_PE.config", cfg_text.encode("utf-8"))
            if range_xml:
                zout.writestr("Metadata/Prusa_Slicer_layer_config_ranges.xml", range_xml.encode("utf-8"))
        shutil.move(tmp, out_p)

        gc = f"/tmp/verify_pkg_{fname}.gcode"
        r2 = subprocess.run([PS_BIN, "--no-binary-gcode", "--export-gcode", "-o", gc, out_p], capture_output=True, text=True)
        assert r2.returncode == 0, f"standalone verify failed ({fname}): {r2.stderr}"
        gtxt = open(gc, encoding="utf-8", errors="replace").read()
        for chk in [
            f"; printer_settings_id = {exp_printer}",
            "; filament_type = PETG",
            f"; nozzle_high_flow = {exp_hf}",
            exp_m862,
            "M109 R210",
            "M109 R170",
        ]:
            assert chk in gtxt, f"MISSING '{chk}' in {fname}"
        layers = gtxt.split(";LAYER_CHANGE")
        if kind == "click":
            above_infill = sum(L.count(";TYPE:Internal infill") for L in layers[12:])
            assert above_infill == 0, f"Internal infill leaked above Z=2.2mm in {fname}"
            assert ";TYPE:Bridge infill" not in gtxt, f"Unexpected Bridge infill in {fname}"
            l1_retr = layers[1].count("G1 E-")
            assert l1_retr <= 20, f"Messy Layer 1 detected in {fname}: L1 retracts={l1_retr} (>20)"
            assert "; temperature = 236" in gtxt
            assert "; extrusion_multiplier = 0.94" in gtxt
        elif kind == "vase":
            assert ";TYPE:Internal infill" not in gtxt, f"Unexpected Internal infill in {fname}"
            assert ";TYPE:Bridge infill" not in gtxt, f"Unexpected Bridge infill in {fname}"
            assert "; temperature = 236" in gtxt
            assert "; extrusion_multiplier = 0.94" in gtxt
            assert "; spiral_vase = 1" in gtxt

        l1_r = layers[1].count("G1 E-") if len(layers) > 1 else -1
        r200 = layers[200].count("G1 E-") if len(layers) > 200 else -1
        ovh = gtxt.count(";TYPE:Overhang perimeter")
        m_t = re.search(r"; estimated printing time \(normal mode\) = (.+)", gtxt)
        m_g = re.search(r"; total filament used \[g\] = ([0-9.]+)", gtxt)
        print(f"PASS {fname}: {m_t.group(1).strip()} | {m_g.group(1).strip()} g | L1_retr={l1_r} L200_retr={r200} | ovh={ovh} | {os.path.getsize(out_p)/1e6:.2f} MB")
        os.remove(gc)


if __name__ == "__main__":
    main()
