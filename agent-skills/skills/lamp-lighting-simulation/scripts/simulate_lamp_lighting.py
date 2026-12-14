#!/usr/bin/env python3
"""
Physically-based 3D backlit PETG translucency simulator for sculptural lamps.

Models single-wall (0.68 mm / 0.46 mm) Prusament PETG Signal White Beer-Lambert
wavelength-dependent optical extinction, grazing-angle rib louver path length,
E14 LED bulb (Ø45 mm at Z=92 mm) inverse-square irradiance, socket pedestal shadow,
cavity radiosity, ACES filmic tone-mapping, and 2-radius optical bloom.

Prints quantitative optical uniformity metrics (inner_throat_Ø, P99/P50 hotspot
ratio, peak linear luminance, CV) for every rendered shade.

Usage:
  ~/.local/bin/uv run --with trimesh --with numpy --with pillow python3 \
    simulate_lamp_lighting.py --mode kelvin --base Base.stl --shade Shade.stl --out out.png
"""

import argparse
import math
import os
import shutil
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFilter

KELVIN_PRESETS = {
    2200: (
        np.array([2.50, 1.38, 0.45], dtype=np.float32),
        np.array([1.00, 0.50, 0.14], dtype=np.float32),
        "2200K Amber / Candle E14 (cozy evening)",
    ),
    2700: (
        np.array([2.25, 1.68, 0.96], dtype=np.float32),
        np.array([1.00, 0.68, 0.32], dtype=np.float32),
        "2700K Warm White E14 (IKEA SOLHETTA - best)",
    ),
    4000: (
        np.array([1.95, 1.95, 1.95], dtype=np.float32),
        np.array([0.82, 0.88, 0.98], dtype=np.float32),
        "4000K Neutral White E14 (crisp modern)",
    ),
}

FILAMENT_SIGMA = {
    # Wavelength-dependent optical extinction [1/mm] for R, G, B
    "petg_white": np.array([0.82, 1.15, 1.72], dtype=np.float32),
    "pla_warm": np.array([0.95, 1.30, 1.95], dtype=np.float32),
    "petg_terracotta": np.array([0.75, 1.85, 2.75], dtype=np.float32),
}


def aces(x):
    return np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0)


def load_open_shade(path, base_height=17.4):
    sm = trimesh.load(path, force="mesh")
    v = sm.vertices
    zmax = float(v[:, 2].max())
    # Measure inner throat clearance and outer max diameter above bayonet
    mask = (v[:, 2] > 15.0) & (v[:, 2] < zmax - 2.0)
    rr = np.hypot(v[mask, 0], v[mask, 1])
    throat_d = float(2.0 * rr.min())
    outer_d = float(2.0 * rr.max())

    fz = v[sm.faces][:, :, 2]
    fc = v[sm.faces].mean(axis=1)
    # Strip flat top caps, internal bayonet bore cap, AND inner shell walls (for thin-walled hollow STLs)
    # so double-sided transmittance renders identically cleanly on both solid AND hollow-shell shades!
    v0, v1, v2 = v[sm.faces[:, 0]], v[sm.faces[:, 1]], v[sm.faces[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    radial_dot = fn[:, 0] * fc[:, 0] + fn[:, 1] * fc[:, 1]
    is_inner_shell = (radial_dot < -1e-4) & (fc[:, 2] > 2.3)
    keep = (~np.all(fz > zmax - 0.1, axis=1)) & ~(
        (np.abs(fc[:, 2] - 2.2) < 0.08) & (np.hypot(fc[:, 0], fc[:, 1]) < 33.5)
    ) & (~is_inner_shell)
    sm_open = trimesh.Trimesh(vertices=v, faces=sm.faces[keep], process=False)
    sm_open.apply_translation([0, 0, base_height])
    return sm_open, zmax, throat_d, outer_d


def render_lit_panel(
    shade_m,
    base_m,
    bulb_m,
    zmax,
    bulb_rgb,
    wall_tint,
    title="",
    W=460,
    H=540,
    azim_deg=26.0,
    elev_deg=14.0,
    scale=1.74,
    base_height=17.4,
    bulb_z=92.0,
    wall_w=0.68,
    sigma_petg=None,
    show_metrics=False,
):
    if sigma_petg is None:
        sigma_petg = FILAMENT_SIGMA["petg_white"]

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hy = int(H * 0.78)
    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:hy] = (
        np.array([0.036, 0.032, 0.030], dtype=np.float32)
        * np.clip(1.0 - (yy[:hy] / hy) * 0.32, 0.4, 1.0)[:, :, None]
    )
    dt = np.clip((yy[hy:] - hy) / max(1, H - hy), 0.0, 1.0)
    bg[hy:] = np.array([0.028, 0.025, 0.023], dtype=np.float32) * (1.0 - 0.35 * dt[:, :, None])

    cx, y_off = W * 0.5, 18.0
    z_center = 0.5 * (zmax + base_height)
    top_y = H * 0.5 - (zmax + base_height - z_center) * scale + y_off
    mid_y = H * 0.5 + y_off
    bot_y = H * 0.5 + z_center * scale + y_off

    dy_up = np.maximum(0.0, (top_y + 26.0) - yy)
    wall_cone = (
        np.exp(-0.5 * ((xx - cx) / (88.0 + 0.82 * dy_up)) ** 2)
        * np.exp(-dy_up / 215.0)
        * (yy < hy)
        * np.clip((top_y + 60.0 - yy) / 80.0, 0.0, 1.0)
    )
    side_halo = np.exp(-(((xx - cx) / 175.0) ** 2 + ((yy - mid_y) / 185.0) ** 2)) * (yy < hy)
    desk_pool = np.exp(-(((xx - cx) / 170.0) ** 2 + ((yy - (bot_y - 10.0)) / 58.0) ** 2)) * (yy >= hy)
    contact = np.exp(-(((xx - cx) / 96.0) ** 2 + ((yy - (bot_y - 4.0)) / 18.0) ** 2)) * (yy >= hy)

    bg += (0.50 * wall_cone[:, :, None] + 0.22 * side_halo[:, :, None]) * wall_tint
    bg += 0.32 * desk_pool[:, :, None] * wall_tint
    bg *= 1.0 - 0.82 * contact[:, :, None]

    im = Image.fromarray((np.power(aces(bg), 1.0 / 2.2) * 255.0).astype(np.uint8))
    draw = ImageDraw.Draw(im)
    bloom_im = Image.new("RGB", (W, H), (0, 0, 0))
    bdraw = ImageDraw.Draw(bloom_im)

    az, el = math.radians(azim_deg), math.radians(elev_deg)
    R_az = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]], dtype=np.float32)
    R_el = np.array([[1, 0, 0], [0, math.cos(el), -math.sin(el)], [0, math.sin(el), math.cos(el)]], dtype=np.float32)
    R_cam = R_az.T @ R_el.T
    bulb_pos = np.array([0.0, 0.0, bulb_z], dtype=np.float32)
    l_room = np.array([-0.45, -0.75, 0.48], dtype=np.float32)
    l_room /= np.linalg.norm(l_room)

    metrics = {}
    polys = []
    for m, kind in [(base_m, "base"), (bulb_m, "bulb"), (shade_m, "shade")]:
        vw = m.vertices.astype(np.float32)
        f = m.faces
        v0w, v1w, v2w = vw[f[:, 0]], vw[f[:, 1]], vw[f[:, 2]]
        cw = (v0w + v1w + v2w) / 3.0
        nw = np.cross(v1w - v0w, v2w - v0w)
        nw /= np.maximum(np.linalg.norm(nw, axis=1, keepdims=True), 1e-8)

        vc = (vw - np.array([0, 0, z_center], dtype=np.float32)) @ R_cam
        v0, v1, v2 = vc[f[:, 0]], vc[f[:, 1]], vc[f[:, 2]]
        nc = np.cross(v1 - v0, v2 - v0)
        nc /= np.maximum(np.linalg.norm(nc, axis=1, keepdims=True), 1e-8)

        if kind == "shade":
            back = nc[:, 1] > 0.0
            nc_eff = nc.copy()
            nc_eff[back] = -nc_eff[back]
            vis = np.ones(len(f), dtype=bool)
        else:
            vis = nc[:, 1] < 0.04
            back = np.zeros(len(f), dtype=bool)
            nc_eff = nc

        v0, v1, v2 = v0[vis], v1[vis], v2[vis]
        cw, nw, nc_eff, back = cw[vis], nw[vis], nc_eff[vis], back[vis]
        depth = -(v0[:, 1] + v1[:, 1] + v2[:, 1]) / 3.0

        if kind == "bulb":
            lin = np.tile(bulb_rgb * 2.2, (len(depth), 1))
        elif kind == "base":
            d_r = np.clip(nc_eff @ l_room, 0.0, 1.0)
            up_b = np.clip(nw[:, 2], 0.0, 1.0) * np.clip((cw[:, 2] - 8.0) / 12.0, 0.0, 1.0)
            lin = (0.015 + 0.022 * d_r[:, None]) * np.array([0.9, 0.9, 0.95], dtype=np.float32) + 0.12 * up_b[:, None] * wall_tint
        else:
            tb = bulb_pos[None, :] - cw
            dist = np.maximum(np.linalg.norm(tb, axis=1), 18.0)
            ld = tb / dist[:, None]
            ped_sh = np.clip((cw[:, 2] - 24.0) / 40.0, 0.24, 1.0)
            irrad = (5400.0 / (dist ** 2 + 1600.0)) * ped_sh
            zn = np.clip((cw[:, 2] - base_height) / zmax, 0.0, 1.0)
            cav = 0.42 + 0.52 * np.sin(math.pi * np.clip(zn * 0.92 + 0.06, 0.0, 1.0))
            cos_in = np.clip(np.sum((-nw) * ld, axis=1), 0.0, 1.0)
            cos_v = np.clip(-nc_eff[:, 1], 0.10, 1.0)
            t_eff = 0.55 * (wall_w / np.maximum(0.24 + 0.76 * cos_in, 0.24)) + 0.45 * (
                wall_w / np.maximum(0.22 + 0.78 * cos_v, 0.22)
            )
            trans = np.exp(-t_eff[:, None] * sigma_petg[None, :])
            tot = irrad * (0.38 + 0.62 * cos_in) + 0.28 * cav
            lin_out = tot[:, None] * trans * bulb_rgb + (
                0.020 + 0.038 * np.clip(nc_eff @ l_room, 0.0, 1.0)[:, None]
            ) * np.array([1.0, 0.94, 0.88], dtype=np.float32)
            lin_in = (irrad * (0.30 + 0.70 * cos_in) + 0.36 * cav)[:, None] * (bulb_rgb * 0.66) * (
                0.65 + 0.35 * cos_in[:, None]
            )
            lin = np.where(back[:, None], lin_in, lin_out)

            ext_lum = 0.2126 * lin_out[~back, 0] + 0.7152 * lin_out[~back, 1] + 0.0722 * lin_out[~back, 2]
            p50, p98, p99 = np.percentile(ext_lum, [50, 98, 99])
            metrics = {
                "p99_p50": float(p99 / max(p50, 1e-6)),
                "p98_p50": float(p98 / max(p50, 1e-6)),
                "peak": float(p99),
                "cv": float(ext_lum.std() / max(ext_lum.mean(), 1e-6)),
            }

        srgb = (np.power(aces(lin), 1.0 / 2.2) * 255.0).astype(np.uint8)
        brgb = (np.clip(np.maximum(lin - 0.72, 0.0) * 0.36, 0.0, 1.0) * 255.0).astype(np.uint8)
        x0, y0 = W * 0.5 + v0[:, 0] * scale, H * 0.5 - v0[:, 2] * scale + y_off
        x1, y1 = W * 0.5 + v1[:, 0] * scale, H * 0.5 - v1[:, 2] * scale + y_off
        x2, y2 = W * 0.5 + v2[:, 0] * scale, H * 0.5 - v2[:, 2] * scale + y_off
        for i in range(len(depth)):
            polys.append(
                (
                    float(depth[i]),
                    (float(x0[i]), float(y0[i]), float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i])),
                    (int(srgb[i, 0]), int(srgb[i, 1]), int(srgb[i, 2])),
                    (int(brgb[i, 0]), int(brgb[i, 1]), int(brgb[i, 2])),
                )
            )

    polys.sort(key=lambda t: t[0])
    for _, pts, c, bc in polys:
        draw.polygon(pts, fill=c)
        if bc[0] > 4 or bc[2] > 4:
            bdraw.polygon(pts, fill=bc)

    b1 = bloom_im.filter(ImageFilter.GaussianBlur(radius=9))
    b2 = bloom_im.filter(ImageFilter.GaussianBlur(radius=24))
    out = Image.fromarray(
        np.clip(
            np.asarray(im, dtype=np.float32) + 0.22 * np.asarray(b1, dtype=np.float32) + 0.28 * np.asarray(b2, dtype=np.float32),
            0,
            255,
        ).astype(np.uint8)
    )
    d = ImageDraw.Draw(out)
    if title:
        d.text((14, 12), title, fill=(238, 226, 206))
    if show_metrics and metrics:
        d.text((14, 28), f"Hotspot P99/P50={metrics['p99_p50']:.2f}x | Peak={metrics['peak']:.2f}", fill=(205, 190, 165))
    return out, metrics


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["single", "kelvin", "gallery"], required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--shade", default="")
    ap.add_argument("--shades", nargs="*", default=[], help="List of 'Label:/abs/path/to/shade.stl' for gallery mode")
    ap.add_argument("--title", default="")
    ap.add_argument("--kelvin", type=int, default=2700, choices=[2200, 2700, 4000])
    ap.add_argument("--filament", default="petg_white", choices=list(FILAMENT_SIGMA.keys()))
    ap.add_argument("--wall-width", type=float, default=0.68)
    ap.add_argument("--base-height", type=float, default=17.4)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--show-metrics", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--copy", default="")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    base_m = trimesh.load(args.base, force="mesh")
    bulb_m = trimesh.creation.icosphere(subdivisions=2, radius=21.5)
    bulb_m.apply_translation([0, 0, 90.0])
    sigma = FILAMENT_SIGMA[args.filament]

    if args.mode == "single":
        sm, zm, td, od = load_open_shade(args.shade, args.base_height)
        brgb, wt, _ = KELVIN_PRESETS[args.kelvin]
        im, met = render_lit_panel(
            sm, base_m, bulb_m, zm, brgb, wt,
            title=args.title or os.path.basename(args.shade),
            W=540, H=640, scale=2.05, base_height=args.base_height,
            wall_w=args.wall_width, sigma_petg=sigma, show_metrics=args.show_metrics,
        )
        print(f"LIT {args.title or args.shade}: throat=O{td:.1f}mm | outer=O{od:.1f}mm | P99/P50={met['p99_p50']:.2f}x | peak={met['peak']:.2f} | cv={met['cv']:.3f}")
        im.save(args.out)

    elif args.mode == "kelvin":
        sm, zm, td, od = load_open_shade(args.shade, args.base_height)
        panels = []
        for k in (2200, 2700, 4000):
            brgb, wt, lbl = KELVIN_PRESETS[k]
            im, met = render_lit_panel(
                sm, base_m, bulb_m, zm, brgb, wt,
                title=lbl, W=520, H=620, scale=2.02, base_height=args.base_height,
                wall_w=args.wall_width, sigma_petg=sigma, show_metrics=args.show_metrics,
            )
            panels.append(im)
            if k == 2700:
                print(f"KELVIN 2700K: throat=O{td:.1f}mm | outer=O{od:.1f}mm | P99/P50={met['p99_p50']:.2f}x | peak={met['peak']:.2f} | cv={met['cv']:.3f}")
        combo = Image.new("RGB", (520 * 3, 620), (16, 14, 12))
        for i, p in enumerate(panels):
            combo.paste(p, (i * 520, 0))
        combo.save(args.out)

    elif args.mode == "gallery":
        brgb, wt, _ = KELVIN_PRESETS[args.kelvin]
        tiles = []
        for spec in args.shades:
            lbl, path = spec.split(":", 1)
            sm, zm, td, od = load_open_shade(path, args.base_height)
            im, met = render_lit_panel(
                sm, base_m, bulb_m, zm, brgb, wt,
                title=lbl, W=460, H=540, scale=1.74, base_height=args.base_height,
                wall_w=args.wall_width, sigma_petg=sigma, show_metrics=args.show_metrics,
            )
            print(f"GALLERY {lbl:32s} | throat=O{td:5.1f}mm | outer=O{od:5.1f}mm | P99/P50={met['p99_p50']:.2f}x | peak={met['peak']:.2f}")
            tiles.append(im)
        cols = min(args.cols, len(tiles))
        rows = math.ceil(len(tiles) / cols)
        grid = Image.new("RGB", (460 * cols, 540 * rows), (16, 14, 12))
        for i, t in enumerate(tiles):
            grid.paste(t, ((i % cols) * 460, (i // cols) * 540))
        grid.save(args.out)

    if args.copy:
        os.makedirs(os.path.dirname(os.path.abspath(args.copy)), exist_ok=True)
        shutil.copy2(args.out, args.copy)
    print("SAVED:", args.out)


if __name__ == "__main__":
    main()
