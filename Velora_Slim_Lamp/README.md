# Velora Slim-Disc Table Lamp (3-Lobe Organic Spiral Ribbed Shade + Hidden Bayonet Click-Lock)

A parametric, 100% support-free 3D-printable table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts) pairing an **ultra-slim `11 mm` rounded pebble disc base** (`Ø 128 mm`) with a **completely hidden 3-lug bayonet click-lock hub** and a **3-lobe organic spiral ribbed shade** (`155.9 × 161.6 × 210.0 mm`).

The shade surface follows the exact 4-step harmonic equation:
- **Conical base:** `R_bot = 42.0 mm` (`Ø 84 mm`) flaring linearly to `R_top = 62.0 mm` (`Ø 124 mm`), both ends circular.
- **3 asymmetric macro lobes:** `N_macro = 3`, `A_macro = 26.0 mm` modulated by `sin(π·t)^0.9` (zero at rims, bold opposing trefoil bulges in the middle).
- **54 organic varying-height ribs:** each rib `k ∈ [0..53]` has its own seeded height in `1.0–4.0 mm` (`RIB_SEED = 42`) with `C¹`-smooth raised-cosine valleys (zero seams or kinks) plus `0.8 mm` multi-frequency (`23/47/71`) silk fabric modulation.
- **200° shared twist:** macro lobes and micro ribs twist together seamlessly from bottom to top.

| Assembled 3-Angle Studio Views (Zero Visible Lock) | Hidden 3-Lug Bayonet Click-Lock Hub & Base |
| :---: | :---: |
| ![Velora Organic 3-Lobe Ribbed Assembly](renders/velora_assembly.png) | ![Velora Bayonet Click-Lock Base](renders/velora_slim_base.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `0.6` ObXidian & `HF0.4` Brass CHT)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). All projects embed exact Prusa CORE One hardware profiles (`0.6` non-HF ObXidian `F0` or `HF0.4` CHT `F1`), custom `210 °C` nozzle brush cleaning `start_gcode`, per-object guardrails, and thumbnails, and are standalone-verified with **0 overhang warnings**.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`Velora_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode`](./Velora_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode)** *(Zero-Seam Best)* | `0.6` (ObXidian) | Hybrid Click-Lock + True Spiral Vase G-code | **5h 23m** | **73.8 g** | Ready-to-print Prusa CORE One G-code: solid 3-lug bayonet (`0–2.2 mm`) + **true Spiral Vase Mode** (`2.2–210 mm`, **`0` retractions, `0` seam, `0` Z-hops**, `0.046 mm` splice, MCP `risks = []`) |
| **[`Velora_Shade_ClickLock_PETG_COREONE_06.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_06.3mf)** *(Recommended `.3mf`)* | `0.6` (ObXidian) | Click-Lock Velora Shade | **5h 38m** | **79.7 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), solid 3-lug bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous glowing outer wall** above (`2.4–210 mm`), `0.68 mm` width, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Velora_Shade_ClickLock_PETG_COREONE_04.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Click-Lock Velora Shade | **4h 26m** | **54.6 g** | `0.20mm BALANCED`, solid bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous outer wall** above (`2.4–210 mm`), `0.46 mm` width, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Velora_Shade_SpiralVase_PETG_COREONE_06.3mf`](./Velora_Shade_SpiralVase_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Pure Spiral Vase Shade | **5h 24m** | **74.1 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Velora_Shade_SpiralVase_PETG_COREONE_04.3mf`](./Velora_Shade_SpiralVase_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Pure Spiral Vase Shade | **4h 10m** | **48.7 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Velora_SlimBase_E14_PETG_COREONE_06.3mf`](./Velora_SlimBase_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Ultra-Slim `11 mm` Bayonet E14 Base | **2h 14m** | **79.2 g** | `0.20mm` layers (`HF=0`), snug click-lock (`2.45 mm` slot, `+0.25 mm` snap detent), `Ø 46 mm` cavity for `Ø 42 mm` OBI `5585344` ring, `44 mm` deck, `bridge_angle = 0`, no supports |
| **[`Velora_SlimBase_E14_PETG_COREONE_04.3mf`](./Velora_SlimBase_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Ultra-Slim `11 mm` Bayonet E14 Base | **2h 05m** | **68.3 g** | `0.20mm BALANCED`, snug click-lock, `Ø 46 mm` cavity for `Ø 42 mm` OBI `5585344` ring, `44 mm` deck, `bridge_angle = 0`, no supports |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0` for immediate support-free slicing.

- **[`stl/Velora_Shade_ClickLock.stl`](./stl/Velora_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`155.9 × 161.6 × 210.0 mm`, `158,112` facets) with the 3-lug hidden bayonet bore carved cleanly at `z = 0..2.2 mm`; paired with the embedded height-range modifier in `.3mf` it prints a 100% solid concentric bayonet flange at `0–2.2 mm` and a single unbroken glowing wall from `2.4–210 mm` (zero visible lock from outside, zero brim).
- **[`stl/Velora_Shade_SpiralVase.stl`](./stl/Velora_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`155.9 × 161.6 × 210.0 mm`, `156,384` facets, flat bottom `z = 0` & flat top `z = 210 mm`) built strictly for **Spiral Vase Mode**.
- **[`stl/Velora_SlimBase_E14.stl`](./stl/Velora_SlimBase_E14.stl)** — Ultra-slim `Ø 128 × 11 mm` rounded pebble disc (`44 mm` total height including internal E14 socket tower) with snug hidden 3-lug bayonet click-lock hub (`2.45 mm` slot, `+0.25 mm` radial play, `+0.25 mm` elastic snap detent bump; compatible with already-printed Velora/Solis shades), `Ø 29.2 mm` E14 lock-ring deck, support-free `45°` underside cavity (`Ø 46 mm` for `Ø 42 mm` OBI `5585344` ring), and `8.4 × 6.2 mm` rear cord slot.
- **[`cad/velora_slim_lamp.FCStd`](./cad/velora_slim_lamp.FCStd)** — Full FreeCAD assembly containing the base, locked Click-Lock shade, and Spiral Vase shade.
- **[`cad/build_velora_slim_lamp.py`](./cad/build_velora_slim_lamp.py)** — Standalone FreeCAD procedural macro & generator with all tunable constants (`H`, `R_BOT`, `R_TOP`, `N_MACRO`, `A_MACRO`, `N_RIBS`, `A_RIB_MIN`, `A_RIB_MAX`, `A_ORGANIC`, `RIB_SEED`, `TWIST_DEG`, `LAYERS`, `SEGMENTS`) at the top.
- **[`step/Velora_SlimBase_E14.step`](./step/Velora_SlimBase_E14.step)** — Exact B-rep STEP export of the slim pebble disc base.

---

## Compatible Zero-Wiring Hardware (CZ)

- **OBI E14 Complete Cord Set (`5585344`):** *Kompletní sada pro osvětlení E14 bílá* (`2 m` flat EU cord, inline switch, threaded `Ø 28 mm` E14 socket + locking rings) — drops straight into the `Ø 29.2 mm` base deck.
- **IKEA STRÅLA (E14):** `4 m` ready-wired cord set with EU plug, inline switch, and plastic locking ring.
- **LED Bulb:** Warm-white (`2700K`) **E14 LED bulb** (`3–6 W`, e.g., IKEA SOLHETTA E14 or OBI E14 LED).

> **Safety Note:** Use cool-running **LED bulbs only**. Do not use incandescent or halogen bulbs inside 3D-printed shades.

---

## Assembly

1. Unscrew the locking ring(s) from your OBI `5585344` or IKEA STRÅLA E14 socket.
2. Push the socket up from underneath the slim base through the `Ø 29.2 mm` hole (plug stays outside), screw the locking ring down tight onto the `Ø 46 mm` deck, and press the power cord into the rear underside channel.
3. Screw in your warm-white E14 LED bulb.
4. Drop the Click-Lock Velora shade onto the slim pebble disc aligning the 3 bottom tabs with the 3 cutouts, and twist **clockwise ~28°** until it **clicks** solidly against the stop — zero lock visible from outside.
