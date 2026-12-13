# Velora Slim-Disc Table Lamp (3-Lobe Organic Spiral Ribbed Shade + Hidden Bayonet Click-Lock)

A parametric, 100% support-free 3D-printable table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts) pairing a **2-piece child-proof enclosed `15 mm` rounded pebble disc base** (`Ø 128 mm` — `10 mm` upper base + `5 mm` bolted bottom cover with `4× M3×4 mm` brass heat-set inserts, recessed `ISO 4762 M3×10` screws, and dual S-labyrinth + serrated compression strain relief) with a **completely hidden 3-lug bayonet click-lock hub** and a **3-lobe organic spiral ribbed shade** (`155.9 × 161.6 × 210.0 mm`).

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
| **[`Velora_SlimBase_E14_PETG_COREONE_06.3mf`](./Velora_SlimBase_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | **2-Part Plate:** Enclosed Base + M3 Cover | **3h 20m** | **117.6 g** | Both parts on 1 plate (`0.20mm`, `HF=0`), snug click-lock (fits already-printed shades!), `Ø 46 mm` cavity, `49 mm` total deck, `4× M3×4` insert holes, S-labyrinth + serrated cord clamp, `bridge_angle = 0`, **0 supports** |
| **[`Velora_SlimBase_E14_PETG_COREONE_04.3mf`](./Velora_SlimBase_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | **2-Part Plate:** Enclosed Base + M3 Cover | **3h 11m** | **102.7 g** | Both parts on 1 plate (`0.20mm BALANCED`), snug click-lock, `Ø 46 mm` cavity, `49 mm` total deck, `4× M3×4` insert holes, S-labyrinth + serrated cord clamp, `bridge_angle = 0`, **0 supports** |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0` for immediate support-free slicing.

- **[`stl/Velora_Shade_ClickLock.stl`](./stl/Velora_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`155.9 × 161.6 × 210.0 mm`, `158,112` facets) with the 3-lug hidden bayonet bore carved cleanly at `z = 0..2.2 mm`; paired with the embedded height-range modifier in `.3mf` it prints a 100% solid concentric bayonet flange at `0–2.2 mm` and a single unbroken glowing wall from `2.4–210 mm` (zero visible lock from outside, zero brim).
- **[`stl/Velora_Shade_SpiralVase.stl`](./stl/Velora_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`155.9 × 161.6 × 210.0 mm`, `156,384` facets, flat bottom `z = 0` & flat top `z = 210 mm`) built strictly for **Spiral Vase Mode**.
- **[`stl/Velora_SlimBase_E14.stl`](./stl/Velora_SlimBase_E14.stl)** — Upper half of the child-proof `Ø 128 × 15 mm` pebble disc (`10 mm` disc + internal E14 tower, `44 mm` above split plane / `49 mm` above table) with snug hidden 3-lug bayonet click-lock hub (`2.45 mm` slot, `+0.25 mm` radial play, `+0.25 mm` elastic snap detent; 100% compatible with already-printed Velora/Solis shades), `Ø 29.2 mm` E14 lock-ring deck, `Ø 46 mm` underside cavity for `Ø 42 mm` locking ring, **2-baffle S-labyrinth cord anchor** (`6.4 × 4.0 mm` planar channel for flat `H03VVH2F 2×0.75 mm²` cord), and **4× `Ø 4.0 × 8.6 mm` pilot holes for `M3×4 mm` brass heat-set inserts** (`>= 12 mm` solid PETG clearance from live cavity).
- **[`stl/Velora_BottomCover_M3.stl`](./stl/Velora_BottomCover_M3.stl)** — Flush `Ø 128 × 5.0 mm` child-proof bottom cover sealing the entire 230 V underside cavity, with **4× support-free recessed counterbores** for `ISO 4762 M3×10` screws (heads sit `0.2 mm` below table, Prusa `0.20 mm` bridge steps) and an **integrated upward serrated clamping block** (`2.8 mm` flat gap / `2.4 mm` at 2 rounded grip ribs) that self-aligns the cover and clamps the cord's outer PVC jacket.
- **[`cad/velora_slim_lamp.FCStd`](./cad/velora_slim_lamp.FCStd)** — Full FreeCAD assembly containing the bottom cover, upper base, locked Click-Lock shade, and Spiral Vase shade.
- **[`cad/build_velora_slim_lamp.py`](./cad/build_velora_slim_lamp.py)** — Standalone FreeCAD procedural macro & generator with automated bayonet, cover, screw, and swept-cord interference checks.
- **[`step/Velora_SlimBase_E14.step`](./step/Velora_SlimBase_E14.step)** & **[`step/Velora_BottomCover_M3.step`](./step/Velora_BottomCover_M3.step)** — Exact B-rep STEP exports of the 2-piece enclosed base.

---

## Hardware & Bill of Materials (CZ)

- **E14 Socket & Cord:**
  - Either a ready-wired cord set: **OBI `5585344`** (*Kompletní sada pro osvětlení E14 bílá*) or **IKEA STRÅLA (E14)**, **OR**
  - A **bare threaded E14 socket** (`Ø 28 mm` thread + `Ø 42 mm` locking ring) wired with flat **double-insulated `H03VVH2F 2×0.75 mm²`** (`~5.5 × 3.5 mm`) cord + EU plug/inline switch.
- **Child-Proof Bottom Enclosure Fasteners:**
  - **4× `M3×4 mm` brass heat-set inserts** (installed into the `Ø 4.0 mm` holes in the underside of `Velora_SlimBase_E14`).
  - **4× `ISO 4762 M3×10`** socket-head cap screws (`2.5 mm` hex key; sit `0.2 mm` recessed beneath the bottom cover).
- **LED Bulb:** Warm-white (`2700K`) **E14 LED bulb** (`3–6 W`, e.g., IKEA SOLHETTA E14 or OBI E14 LED).

> **230 V Electrical & Thermal Safety Note:**
> - Always unplug the cord before wiring or opening the base. If wiring a bare E14 socket yourself, keep the **outer PVC jacket intact all the way past the S-labyrinth into the central cavity** (strip outer sheath only inside the `Ø 46 mm` cavity, use **ferrules / dutinky** on stranded copper ends, and leave zero exposed bare copper outside the socket terminals).
> - Never energize the lamp with the M3 bottom cover removed, and use cool-running **LED bulbs only** (never incandescent or halogen).

---

## Assembly

1. **Heat-set inserts:** Melt **4× `M3×4 mm` brass inserts** flush (`0.2 mm` recessed) into the four `Ø 4.0 mm` chamfered holes on the underside of `Velora_SlimBase_E14` using a soldering iron at `~210–220 °C`.
2. **Mount E14 socket:** Push the wired E14 socket up through the `Ø 29.2 mm` deck hole and tighten the `Ø 42 mm` locking ring inside the `Ø 46 mm` cavity.
3. **Route cord through S-labyrinth:** Lay the flat `H03VVH2F` cable flat around both rounded S-baffles (first right of Baffle 1, then left of Baffle 2) and straight out the centered `6.4 mm` rear exit slot.
4. **Close & bolt child-proof cover:** Align the clamping block on `Velora_BottomCover_M3` with the rear exit slot (it drops in as a self-centering key and presses firmly onto the outer PVC jacket) and tighten all **4× `ISO 4762 M3×10`** screws evenly until flush. Give the cord a firm tug test to verify zero movement at the socket terminals.
5. **Bulb & Click-Lock shade:** Screw in the warm-white E14 LED bulb, drop the Click-Lock Velora shade onto the base aligning the 3 bottom tabs with the 3 cutouts, and twist **clockwise ~28°** until it **clicks** solidly against the stop.
