---
name: sculptural-lamp-design
description: >-
  End-to-end procedural design, FreeCAD Mesh.Mesh generation, interchangeable hidden
  3-lug bayonet click-lock bases (OBI 5585344 / IKEA STRALA E14), photo-validated
  Prusament PETG single-wall + height-range .3mf packaging, arc-decoded G-code overlap
  auditing, and inline studio rendering for 3D-printable sculptural lamps on Prusa CORE One.
  Use whenever designing, reverse-engineering from photos/Instagram reels, modifying,
  slicing, or troubleshooting any 3D-printable lamp shade or E14/E27 lamp base.
---

# Sculptural Lamp Design & Slicing Workflow (FreeCAD `Mesh.Mesh` + Prusa CORE One)

Use this skill alongside [`3d-printing-workflow`](../3d-printing-workflow/SKILL.md), [`prusaslicer-project-export`](../prusaslicer-project-export/SKILL.md), and [`lamp-lighting-simulation`](../lamp-lighting-simulation/SKILL.md) for every sculptural lamp or shade project.

---

## 0. Non-Negotiable Architecture Rules (Learned From Real Prints)

1. **ONE Universal Base Across ALL Lamps (`Nest_FlushBase_E14`):** Never create duplicate bases! Every lamp shade MUST use **`R_BOT = 49.0 mm` (`Ø 98.0 mm` flush circular collar)** with the hidden 3-lug bayonet bore (`z = 0..2.20 mm`, `R_bore = 32.60`, `R_tab = 30.05`) locking onto the single universal real-print-verified base in `~/git/3D-printing/Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_06.3mf`.
2. **Minimum Inner Bulb Throat (`>= 85 mm`):** Always verify `2 * min_r >= 85 mm` (`15 < z < H - 2`) so the `Ø 45 mm` E14 LED bulb + hand access fit cleanly with zero cramped pinch or `1/r²` glare hotspot.
3. **Organic Varying-Height Ribs + Anti-Hotspot Louvers:** Use seeded varying-height micro-ribs (`60–75` ribs, `C¹`-smooth raised-cosine valleys + `23/47/71` silk modulation, `SEGMENTS = 8 × N_RIBS` divisible by `3`). On bold 3-lobe shapes where inward troughs approach the bulb, apply adaptive optical-louver boosting (`TROUGH_BOOST = 0.75`, `BULB_BAND_BOOST = 0.30`, `LOBE_ASYMMETRY = 0.72`) and verify `P99/P50 <= 2.6×` via [`lamp-lighting-simulation`](../lamp-lighting-simulation/SKILL.md).

---

## 1. Reverse-Engineering from Photos / Reels (Zero Guessing)

Before writing FreeCAD CAD, measure the reference photo/reel mathematically:

1. **Extract pixel silhouette bounds** across height (`R_bot`, `R_top`, `R_max`, base height ratio).
2. **Determine macro symmetry (`N_macro`) and twist (`TWIST_DEG`):**
   - Left/right bulges **alternate** (bulge opposite notch) → `N_macro` is **ODD** (`3` for dramatic S-curve chalices like *Falcon*, `5` for plump stacked rope coils like *Owl*).
   - Bulges **mirror** left-to-right → `N_macro` is **EVEN** (`2`, `4`, `6`).
   - Measure vertical spacing `Δt` between adjacent bulges on one side AND front-center diagonal slope `s = Δz / Δx`:
     - `TWIST_DEG ≈ degrees(H / (R_mid * s))`
     - `N_macro ≈ round(360 / (Δt * TWIST_DEG))`
3. **Render a 3-candidate side-by-side comparison** against the cropped reference photo (3–6 seconds in numpy/PIL) and inspect via `read_file` before committing to full CAD & `.3mf` export.
4. **Always embed rendered previews inline in chat** (copy PNG to `<artifactDir>/` and link `![caption](/abs/path/to/artifact.png)`) so the user can review geometry and toolpaths immediately without leaving chat.

---

## 2. Procedural `Mesh.Mesh` Generation (Never `PartDesign` / `Part.makeLoft`)

OpenCASCADE B-spline lofts and booleans crash, time out, or self-intersect on 50+ twisted ribs. Always generate shades procedurally directly as closed watertight `Mesh.Mesh` objects in headless FreeCAD (`freecad` MCP `execute_code_headless`):

1. **Surface equation family** (full catalog in [lamp_catalog_math.md](./references/lamp_catalog_math.md)):
   ```python
   r_base = R_BOT + (R_TOP - R_BOT) * t + R_BELLY * (math.sin(math.pi * t) ** 1.15)
   env = math.sin(math.pi * t) ** ENV_POW
   phi = math.radians(TWIST_DEG) * t
   alpha = (theta - phi) % (2.0 * math.pi)
   r_macro = A_MACRO * env * macro_wave(N_MACRO * alpha)
   # Organic varying-height ribs with C1-smooth zero-slope valleys (zero seams/kinks):
   u = (alpha / (2.0 * math.pi)) * N_RIBS
   k = int(u) % N_RIBS
   f = u - int(u)
   r_ribs = rib_env(t) * RIB_HEIGHTS[k] * 0.5 * (1.0 - math.cos(2.0 * math.pi * f))
   r_org = rib_env(t) * A_ORGANIC * (0.55*math.cos(23*alpha+0.3) + 0.30*math.cos(47*alpha+1.7) + 0.15*math.cos(71*alpha+2.5))
   ```
2. **Choose `SEGMENTS` as an exact multiple** of `N_RIBS` (`8–10` segments/rib prevents aliasing), `N_MACRO`, and `3` (for 3-lug bayonet symmetry). Examples: `54 ribs → 432`, `75 ribs → 600`.
3. **Always export BOTH shade meshes** (plus verify `mesh.isSolid()`, `not mesh.hasNonManifolds()`, `mesh.Volume > 0`, `mesh.harmonizeNormals()`):
   - **`<Lamp>_Shade_SpiralVase.stl`:** Pure closed solid (`z = 0` bottom cap to `(0,0,0)`, `z = H` top cap to `(0,0,H)`) for pure **Spiral Vase Mode**.
   - **`<Lamp>_Shade_ClickLock.stl`:** Closed solid body with ONLY the **3-lug hidden bayonet bore carved at `z = 0..2.2 mm`** (`R_bore = 32.60 mm`, 3 inward tabs to `R_tab = 30.05 mm`, closed internal recess cap at `z = 2.2 mm`). Never build a thin hollow 2-wall shell for deep ribs — see Section 4!

---

## 3. Standard Interchangeable Hidden 3-Lug Bayonet Ecosystem & E14 Hardware

Keep **every** new shade and base 100% cross-compatible with the existing *Falcon* and *Owl* lamps by locking these exact bayonet and E14 socket dimensions (zero lock visible from outside; drop-in, twist `~28–38°` CW past radial detent bump → tactile click against hard stop):

| Interface | Constant | Exact Value | Notes |
| :--- | :--- | :---: | :--- |
| Bayonet hub core | `HubCoreR` | `29.40 mm` | Generous `+0.65 mm` radial clearance to shade tab tip (`30.05 mm`) — immune to Layer 1 elephant foot |
| Bayonet overhead ledge | `HubLedgeR` | `32.00 mm` | Generous `+0.60 mm` radial clearance to `ShadeBoreR = 32.60 mm` (`1.95 mm` solid radial lock shelf) |
| Bayonet 45° helical ramp | `RampInnerEntryZ` → `LockZ` / `HubHeight` | `2.60` → `0.60` / `8.0 mm` | 18-step **exact `45°` self-supporting conical helical ramp** (**`0` overhang perimeters in PrusaSlicer!** — eliminates `90°` curved PETG overhang droop that jammed flat slots!); entry mouth at `R=30.05` is `3.25 mm` (`+1.05 mm` air gap), wedges smoothly to `1.25 mm` across `42°` |
| Bayonet sectors (×3) | `EntryDeg` / `ChannelDeg` | `32.0°` / `42.0°` | Long smooth clockwise lock; always also export a ~30-min / `15 g` `Bayonet_TestHub` STL/`.3mf` for quick fit check on existing shades |
| Shade bottom flange | `ShadeBoreR` / `ShadeTabInnerR` / `Thick` | `32.60` / `30.05` / `2.20 mm` | Tab width `~21.6–22.0°` centered in `32°` drop-in cutout |
| E14 socket mount | `E14HoleDia` / `PedestalOD` / `DeckTopZ` | `29.2` / `52.0` / `50.4 mm` | `44 mm` above closed recessed cover (`Z = 6.4 mm`) — full socket + `Ø 42 mm` ring + wire bend enclosed inside |
| Hidden recessed M3 cover | `BaseHeight` / `PocketDepth` / `CoverThick` | `17.4` / `6.4` / `6.2 mm` | 100% seamless single-piece exterior (**ZERO visible side seam!**); cover sits `0.2 mm` recessed above table (`Z = 0.2..6.4 mm`) in `Ø 92.6` / `Ø 86.6 mm` pocket; `4× M3×4×5` (`OD 5.0 mm`) brass inserts (`Ø 4.3 × 8.0 mm` pilot hole + `45°` drill-point roof, `0` support pillars in holes!), `4× ISO 4762 M3×6 / M3×8 / M3×10` recessed counterbores (`Ø 6.2 × 4.2 mm`, `2.0 mm` flange, `0.20 mm` Prusa bridge steps, **0 supports on cover**); base uses build-plate-only `snug` support (`threshold = 35°`, `0.25 mm` gap) strictly in `Z <= 6.2 mm` pocket |
| Upward S-labyrinth + clamp | `CordChannelW` / `CoverFloorH` / `ClampFloorH` | `6.6` / `1.8` / `2.9 mm` | Photo-calibrated for plump `H03VVH2F 2×0.75 mm²` (`~5.8 × 3.8–4.0 mm`): `4.4 mm` tall upward S-labyrinth (`2` rounded baffles, `>= 6.6 mm` corridor) + `6.0 mm` rear tongue tucked `1.8 mm` inside outer rim with 2 rounded `R=0.35` grip ribs (`3.3 mm` flat / `3.0 mm` crest pinch → grips rock-solid AND shuts 100% flush with zero bottom bulge!) |

**Mandatory mathematical fitment checks** inside every FreeCAD build script:
- `drop_in_interference < 0.01 mm³` (`rot = 0°`, seated on base top)
- `locked_interference < 0.01 mm³` (`rot = -38°` CW)
- `pull_up_lock_engagement > 50.0 mm³` (locked pose shifted `+3.5 mm` in `+Z`)
- `cover_to_base_interference < 0.01 mm³` & `m3_screw_interference < 0.01 mm³` (`z = 0.2..13.2` inside `15 mm` disc)
- `cord_path_interference < 0.01 mm³` (continuous `5.5 × 3.5 mm` swept flat cord through S-labyrinth + exit channel)

---

## 4. Photo-Validated PETG Shade Print Settings & The Solid-Body Height-Range Trick

### Why hollow `0.72 mm` shells fail on deep ribs — and the permanent fix
A hollow double-walled `0.72 mm` mesh over `2–4 mm` steep ribs varies in horizontal wall thickness, causing Arachne to break into `5–125` retractions/layer (blobs, slow prints). Instead:
1. Keep `<Lamp>_Shade_ClickLock.stl` **solid above `z = 2.2 mm`** with the 3-lug bayonet bore carved at `z = 0..2.2 mm`.
2. Set object & global settings to: `perimeters = 1`, `fill_density = 0%`, `top_solid_layers = 0`, `bottom_solid_layers = 0`, `brim_width = 0`, `seam_position = rear`, `ensure_vertical_shell_thickness = disabled`.
3. Inject **`Metadata/Prusa_Slicer_layer_config_ranges.xml`** for `0.0..2.2 mm` using **`perimeters = 4` + `fill_density = 100%` + `fill_pattern = rectilinear`** (NEVER `perimeters = 18–38` concentric — concentric offsets into 54+ spiky ribs fragment into 50+ dot-retractions and messy Layer 1 travel hops!):
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <objects>
    <object id="1">
     <range min_z="0.000000" max_z="2.200000">
      <option opt_key="layer_height">0.2</option>
      <option opt_key="perimeters">4</option>
      <option opt_key="fill_density">100%</option>
      <option opt_key="fill_pattern">rectilinear</option>
     </range>
    </object>
   </objects>
   ```
   > **CRITICAL TRAP:** PrusaSlicer CLI (`--export-gcode`) **segfaults (exit 139)** if `<option opt_key="layer_height">0.2</option>` is omitted inside `<range>`. Always include `layer_height`!
4. Result: `L1–L11` (`0–2.2 mm`) prints a **100% solid, ultra-clean 3-lug bayonet ring** (`<= 15` retractions, zero concentric pinholes), `L12` (`2.4 mm`) opens cleanly with **zero bridge/ceiling/infill over the bore**, and `L12..top` prints **1 unbroken glowing wall/layer** (`0–1` retract/layer, `0` overhang warnings).

### Exception: Scalloped / Non-Flat Crowned Flower Rims (e.g., *Flamingo* `Bud / Crown / Bloom`)
When the top rim waves up/down into freestanding upward petals (`z_top(theta)` non-flat), a solid mesh would create fake horizontal internal bridges across the sloped top cap. Instead:
1. Generate a **true watertight normal-compensated hollow shell** (`WALL_THICK = 0.72 mm`, `r_in = r_out - WALL_THICK * min(1.35, sqrt(1 + (dr/(r·dθ))²))`) above `z = 2.20 mm`, joined cleanly into the solid `0..2.20 mm` bayonet flange.
2. For freestanding petal retraction hygiene (PETG `0.6 mm` non-HF): keep uniform body speed (`22–24 mm/s`, NO abrupt mid-shade speed drop!) and set `retract_length = 1.2` (`1.0` on `HF0.4`), `filament_retract_before_wipe = 50%`, `retract_lift = 0.4`, `travel_ramping_lift = 0` (crisp vertical lift, no diagonal smear), `wipe = 1`, `avoid_crossing_perimeters = 1`, `seam_gap_distance = 0%`, `gap_fill_enabled = 0`.
3. **Critical `HF0.4` Arachne trap:** In PrusaSlicer Arachne, `min_bead_width` is a percentage of **`nozzle_diameter`** (`0.4 mm`), NOT `extrusion_width`! Leaving `min_bead_width = 85%` on `HF0.4` splits a `0.72 mm` hollow shell into `90–180` retractions/layer (`15 h`!). Setting **`extrusion_width = 0.65` + `min_bead_width = 130%` (`0.52 mm`)** forces Arachne into **1 unbroken bead (`L300 = 0`, `L950 = 6`, `~6 h`, `ovh = 0`)**!

### Photo-validated Prusament PETG shade baseline (CORE One)
Solved real printed defects (nozzle buildup at `240/1.0`, concave bowstringing at `232/70% fan`):
- **Layer height:** `0.20 mm` (maximizes overlap on curved/inward-tapered flutes)
- **Temperatures:** `240 °C` first layer / `236 °C` other layers, bed `85 °C`
- **Flow:** `extrusion_multiplier = 0.94` (clean nozzle, zero clumps)
- **Cooling:** `min_fan_speed = 20%`, `max_fan_speed = 29–30%` (prevents concave bowstringing!)
- **Speed & width:** `0.6` non-HF ObXidian (`F0`): `30 mm/s`, `0.68 mm` width | `HF0.4` CHT (`F1`): `40 mm/s`, `0.46 mm` width
- **Nozzle brush wipe:** `210 °C` 5-pass brush wipe in `start_gcode` (from `prusaslicer-project-export`)

---

## 5. Automated Packaging, Arc-Decoded G-Code Audit & Studio Rendering

Use the bundled helper scripts for every new lamp project:

1. **Render 3-angle open-top studio preview, base dual-view, and `.3mf` thumbnails:**
   ```bash
   ~/.local/bin/uv run --with trimesh --with numpy --with pillow python3 \
     ~/.gemini/config/skills/sculptural-lamp-design/scripts/render_lamp_studio.py \
     --base <repo>/stl/<Base>.stl --shade <repo>/stl/<Shade>_ClickLock.stl \
     --base-height 15.0 --shade-top-z 216.0 --out-dir <repo>/renders \
     --artifact-dir <artifactDir> --prefix <lamp>
   ```
2. **Package & standalone-verify all `.3mf` files (`ClickLock`, `SpiralVase`, `Base` for `06` & `04`):**
   ```bash
   python3 ~/.gemini/config/skills/sculptural-lamp-design/scripts/package_lamp_3mf.py \
     --repo-dir <repo> --name <Lamp> --base-name <Base> --r-bot 49.0 \
     --thumb-shade /tmp/thumb_<lamp>_shade.png --thumb-base /tmp/thumb_<lamp>_base.png
   ```
3. **Run full True-Mesh Overhang + `G2/G3` arc-decoded G-code audit & clipped 4-panel slice inspection image:**
   ```bash
   ~/.local/bin/uv run --with numpy --with trimesh --with pillow python3 \
     ~/.gemini/config/skills/sculptural-lamp-design/scripts/audit_shade_gcode.py \
     --stl <repo>/stl/<Lamp>_Shade_ClickLock.stl \
     --threemf <repo>/<Lamp>_Shade_ClickLock_PETG_COREONE_06.3mf \
     --out-png <repo>/renders/<lamp>_slice_check.png \
     --copy-png <artifactDir>/<lamp>_slice_check.png
   ```
   **Mandatory pass criteria before pushing to GitHub (ZERO exceptions!):**
   - **True outer-wall mesh overhang (`--stl`):** **`max_outward <= 50°`** (hard ceiling **`<= 55°`**, `P99.5 <= 48°`, bead overlap **`>= 62%`** on `0.68 mm` width at `0.20 mm` LH). **CRITICAL LESSONS:**
     - PrusaSlicer's `;TYPE:Overhang perimeter` only triggers around `~65°` on `0.68 mm` extrusion width and will **MISS** `56–62°` outward flares where single-wall PETG ripples/pillows (especially where bottom belly flare stacks with chevron/rib crests at `Z = 15–40 mm`!). Always check raw mesh normals across `Z = 3..top` AND densify G-code layer-overlap checks across `Z = 10, 15, 20, 25, 30, 35, 45 mm`.
     - **Zero-shape-change overhang rescue:** If a dramatic sculptural silhouette (like `Falcon`'s `200°` twist / `23 mm` lobes at `61.7°`) would lose its visual drama by flattening the mesh, keep the exact STL and widen `external_perimeter_extrusion_width` on the `0.6 mm` nozzle to **`0.82 mm`** (`137%` nozzle diameter, textbook Vase Mode) — this jumps `P99` outward overlap from `45%` → **`62%`** with zero geometry compromise!
   - **Zero optical opacity step & zero pinhole across height-range or 3-stage SpiralHybrid transitions:**
     - Never apply an abrupt mid-shade speed drop (e.g., `30 → 20 mm/s` height-range) — on translucent white PETG a `-35%` speed step causes a visible dark horizontal opacity/matte band ("hull line"). Use **one uniform body speed** (`22–24 mm/s`, `|ΔF| <= 2.0 mm/s` across any splice).
     - On 3-stage scalloped-petal hybrids (`Bayonet → Spiral Cup → Freestanding Petals`):
       1. **Strip ALL `G0`, `G1`, `G2`, AND `G3` moves before `;AFTER_LAYER_CHANGE` in Bridge 2** (summing negative `E-` from `G2/G3` wipe arcs too!) and hard-assert **zero** motion lines remain before `;AFTER_LAYER_CHANGE` — a single leaked `G3` arc causes a pinhole at the splice!
       2. **Auto-detect the exact first multi-petal split layer** (`wipes == N_petals`) and run Stage 2 Spiral Vase all the way up to `z_top = z_resume - 0.20 mm` (**0 unnecessary closed-ring seam layers** below the petals) with an exact volume-conserving `100% → 0%` closing wedge (`integral = 0.50`, no `+18%` ridge!).
       3. **Calibrate Stage 2 `spiral_width` from TRUE arc-decoded `E/mm`** of Stage 3's first petal layers (`|Δ(E/mm)| <= 4%`, NOT unweighted `;WIDTH:` comments!).
   - `overhang_segs == 0`, zero `;TYPE:Bridge infill`, zero `;TYPE:Internal infill` above `Z = 2.2 mm`.
   - Clean Layer 1 bayonet flange: `L1 retracts <= 20` (no fragmented concentric dot mess).
   - `min_overlap >= 55%` on `0.68 mm` width across all audited heights including `Z = 10–45 mm` (max horizontal step `<= 0.30 mm`).
   - Visually inspect BOTH `<lamp>_assembly.png` and `<lamp>_slice_check.png` with `read_file` and embed them inline in the chat reply!
4. **Optional Zero-Retraction / Zero-Seam Hybrid G-code (`ClickLock` bayonet `0–2.2 mm` + True `SpiralVase` `2.2–top`):**
   ```bash
   python3 ~/.gemini/config/skills/sculptural-lamp-design/scripts/build_hybrid_gcode.py \
     --click-3mf <repo>/<Lamp>_Shade_ClickLock_PETG_COREONE_06.3mf \
     --vase-3mf  <repo>/<Lamp>_Shade_SpiralVase_PETG_COREONE_06.3mf \
     --out-gcode <repo>/<Lamp>_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode
   ```
   - Sets `filament_retract_length=0`, `filament_wipe=0`, `filament_retract_lift=0`, `brim_width=0` on the Spiral Vase half, applies PrusaSlicer's exact linear `0 → 100%` E-ramp on the single transition turn `Z = 2.2 → 2.4 mm`, and asserts `0` retractions, monotonic `Z`, and `< 0.35 mm` XY splice precision. Certify with `prusaslicer` MCP `get_gcode_metrics` + `find_print_risks` (`risks == []`).
