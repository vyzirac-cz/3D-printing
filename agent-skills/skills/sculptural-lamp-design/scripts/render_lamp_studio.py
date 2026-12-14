#!/usr/bin/env python3
"""
Render crisp solid-polygon 3-angle open-top studio views, base dual-view, and 320x320 .3mf
thumbnails for any sculptural lamp (base STL + shade STL).

Usage:
  ~/.local/bin/uv run --with trimesh --with numpy --with pillow python3 render_lamp_studio.py \
    --base /path/to/Base.stl --shade /path/to/Shade_ClickLock.stl \
    --base-height 15.0 --shade-top-z 216.0 --out-dir /path/to/renders \
    --artifact-dir /path/to/artifacts --prefix owl
"""

import argparse
import math
import os
import numpy as np
import trimesh
from PIL import Image, ImageDraw


def parse_rgb(s):
    return [int(x) for x in s.split(",")]


def render_solid_panel(
    meshes_cols,
    azim_deg,
    elev_deg,
    W=600,
    H=760,
    scale=2.75,
    z_center=115.0,
    y_off=20,
    double_sided_idx=None,
):
    im = Image.new("RGB", (W, H), (244, 243, 240))
    draw = ImageDraw.Draw(im)
    az, el = math.radians(azim_deg), math.radians(elev_deg)
    ca, sa = math.cos(az), math.sin(az)
    ce, se = math.cos(el), math.sin(el)
    R_az = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]], dtype=np.float32)
    R_el = np.array([[1, 0, 0], [0, ce, -se], [0, se, ce]], dtype=np.float32)
    l1 = np.array([-0.40, -0.78, 0.48], dtype=np.float32)
    l1 /= np.linalg.norm(l1)
    l2 = np.array([0.55, -0.60, 0.25], dtype=np.float32)
    l2 /= np.linalg.norm(l2)

    polys = []
    for m_idx, (m, col_rgb) in enumerate(meshes_cols):
        v = (m.vertices.astype(np.float32) - np.array([0, 0, z_center], dtype=np.float32)) @ R_az.T @ R_el.T
        f = m.faces
        v0, v1, v2 = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        n = np.cross(v1 - v0, v2 - v0)
        nlen = np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
        nu = n / nlen
        if double_sided_idx == m_idx:
            back = nu[:, 1] > 0.0
            nu[back] = -nu[back]
            vis = np.ones(len(f), dtype=bool)
        else:
            vis = nu[:, 1] < 0.05
            back = np.zeros(len(f), dtype=bool)

        v0, v1, v2, nu, back = v0[vis], v1[vis], v2[vis], nu[vis], back[vis]
        depth = -(v0[:, 1] + v1[:, 1] + v2[:, 1]) / 3.0
        d1 = np.clip(nu @ l1, 0.0, 1.0)
        d2 = np.clip(nu @ l2, 0.0, 1.0)
        sh = 0.28 + 0.58 * d1 + 0.20 * d2
        sh[back] *= 0.72
        cols = np.clip(np.array(col_rgb, dtype=np.float32)[None, :] * sh[:, None], 0, 255).astype(np.uint8)

        x0 = W * 0.5 + v0[:, 0] * scale
        y0 = H * 0.5 - v0[:, 2] * scale + y_off
        x1 = W * 0.5 + v1[:, 0] * scale
        y1 = H * 0.5 - v1[:, 2] * scale + y_off
        x2 = W * 0.5 + v2[:, 0] * scale
        y2 = H * 0.5 - v2[:, 2] * scale + y_off
        for i in range(len(depth)):
            polys.append(
                (
                    float(depth[i]),
                    (float(x0[i]), float(y0[i]), float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i])),
                    (int(cols[i, 0]), int(cols[i, 1]), int(cols[i, 2])),
                )
            )

    polys.sort(key=lambda t: t[0])
    for _, pts, c in polys:
        draw.polygon(pts, fill=c)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--shade", required=True)
    ap.add_argument("--base-height", type=float, default=15.0)
    ap.add_argument("--shade-top-z", type=float, default=216.0)
    ap.add_argument("--lock-rot-deg", type=float, default=-38.0)
    ap.add_argument("--base-color", default="196,108,96")
    ap.add_argument("--shade-color", default="242,224,208")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--artifact-dir", default="")
    ap.add_argument("--prefix", required=True)
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    base = trimesh.load(args.base)
    shade = trimesh.load(args.shade)

    # Strip flat top cap triangles ONLY for realistic open-top lamp preview
    verts, faces = shade.vertices, shade.faces
    fz = verts[faces][:, :, 2]
    keep = ~np.all(fz > args.shade_top_z - 0.1, axis=1)
    shade_open = trimesh.Trimesh(vertices=verts, faces=faces[keep], process=False)
    shade_open.apply_transform(trimesh.transformations.rotation_matrix(math.radians(args.lock_rot_deg), [0, 0, 1]))
    shade_open.apply_translation([0, 0, args.base_height])

    b_col = parse_rgb(args.base_color)
    s_col = parse_rgb(args.shade_color)
    z_mid = 0.5 * (args.shade_top_z + args.base_height)

    m_cols = [(base, b_col), (shade_open, s_col)]
    p1 = render_solid_panel(m_cols, 15, 6, z_center=z_mid, double_sided_idx=1)
    p2 = render_solid_panel(m_cols, 135, 6, z_center=z_mid, double_sided_idx=1)
    p3 = render_solid_panel(m_cols, 245, 22, z_center=z_mid, double_sided_idx=1)

    combo = Image.new("RGB", (1800, 760), (244, 243, 240))
    combo.paste(p1, (0, 0))
    combo.paste(p2, (600, 0))
    combo.paste(p3, (1200, 0))
    asm_path = os.path.join(args.out_dir, f"{args.prefix}_assembly.png")
    combo.save(asm_path)
    if args.artifact_dir:
        os.makedirs(args.artifact_dir, exist_ok=True)
        combo.save(os.path.join(args.artifact_dir, f"{args.prefix}_assembly.png"))

    b1 = render_solid_panel([(base, b_col)], 35, 32, W=520, H=480, scale=3.4, z_center=args.base_height, y_off=25)
    b2 = render_solid_panel([(base, b_col)], 210, -28, W=520, H=480, scale=3.4, z_center=args.base_height, y_off=-20)
    b_combo = Image.new("RGB", (1040, 480), (244, 243, 240))
    b_combo.paste(b1, (0, 0))
    b_combo.paste(b2, (520, 0))
    b_combo.save(os.path.join(args.out_dir, f"{args.prefix}_base.png"))

    t1 = p1.copy()
    t1.thumbnail((320, 320))
    t1.save(f"/tmp/thumb_{args.prefix}_shade.png")
    t2 = b1.copy()
    t2.thumbnail((320, 320))
    t2.save(f"/tmp/thumb_{args.prefix}_base.png")
    print(f"Rendered: {asm_path} + {args.prefix}_base.png + /tmp/thumb_{args.prefix}_*.png")


if __name__ == "__main__":
    main()
