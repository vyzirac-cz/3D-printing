# Velora 3-Lobe Spiral Ribbed Lamp (Universal Flush `Ø 98 mm` Bayonet Click-Lock)

A parametric 3D-printable table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts) featuring a **3-lobe organic spiral ribbed shade** (`165.7 × 170.8 × 210.0 mm`) unified to a **flush circular `Ø 98.0 mm` bottom rim** so it sits **100% flush on the universal [`Solis_FlushBase_E14`](../Solis_Coil_Lamp/Solis_FlushBase_E14_PETG_COREONE_06.3mf)** (`Ø 98 × 17.4 mm`, seamless exterior, recessed child-proof M3 cover, `45°` helical ramp bayonet with `0` overhangs — shared across all 8 sculptural lamps in this repo!). Also includes an optional seamless `Ø 128 × 17.4 mm` rounded pebble saucer base (`Velora_SlimBase_E14`) with the exact same `45°` helical ramp bayonet hub and recessed M3 bottom cover.

The shade surface follows the exact 4-step harmonic equation:
- **Flush universal base rim:** `R_bot = 49.0 mm` (`Ø 98.0 mm`, smooth `smoothstep(0.0, 0.055, t)` rib fade-in for a crisp flush collar on `Solis_FlushBase_E14`) flaring linearly to `R_top = 65.0 mm` (`Ø 130.0 mm`).
- **3 asymmetric macro lobes:** `N_macro = 3`, `A_macro = 26.0 mm` modulated by `sin(π·t)^0.9` (zero at rims, bold opposing trefoil bulges in the middle).
- **54 organic varying-height ribs:** each rib `k ∈ [0..53]` has its own seeded height in `1.0–4.0 mm` (`RIB_SEED = 42`) with `C¹`-smooth raised-cosine valleys (zero seams or kinks) plus `0.8 mm` multi-frequency (`23/47/71`) silk fabric modulation.
- **200° shared twist:** macro lobes and micro ribs twist together seamlessly from bottom to top.

| Assembled 3-Angle Studio Views (Flush on Universal `Ø 98 mm` Base) | Optional `Ø 128 mm` Pebble Saucer Base (`Velora_SlimBase_E14`) |
| :---: | :---: |
| ![Velora Organic 3-Lobe Ribbed Assembly](renders/velora_assembly.png) | ![Velora Bayonet Click-Lock Base](renders/velora_slim_base.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `0.6` ObXidian & `HF0.4` Brass CHT)

> **Universal Base:** Print **[`Solis_FlushBase_E14_PETG_COREONE_06.3mf`](../Solis_Coil_Lamp/Solis_FlushBase_E14_PETG_COREONE_06.3mf)** (`0.6` ObXidian) or **[`Solis_FlushBase_E14_PETG_COREONE_04.3mf`](../Solis_Coil_Lamp/Solis_FlushBase_E14_PETG_COREONE_04.3mf)** (`HF0.4` CHT) for the seamless flush `Ø 98 mm` cylinder look shown above, or use the optional `Ø 128 mm` pebble saucer `Velora_SlimBase_E14` below — both share the exact same `45°` helical ramp bayonet.

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). All projects embed exact Prusa CORE One hardware profiles (`0.6` non-HF ObXidian `F0` or `HF0.4` CHT `F1`), custom `210 °C` nozzle brush cleaning `start_gcode`, per-object guardrails, and thumbnails, and are standalone-verified with **0 overhang warnings**.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`Velora_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode`](./Velora_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode)** *(Zero-Seam Best)* | `0.6` (ObXidian) | Hybrid Click-Lock + True Spiral Vase G-code | **5h 35m** | **~77 g** | Ready-to-print Prusa CORE One G-code: solid 3-lug bayonet (`0–2.2 mm`) + **true Spiral Vase Mode** (`2.2–210 mm`, **`0` retractions, `0` seam, `0` Z-hops**, `0.057 mm` splice) |
| **[`Velora_Shade_ClickLock_PETG_COREONE_06.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_06.3mf)** *(Recommended `.3mf`)* | `0.6` (ObXidian) | Click-Lock Velora Shade (`Ø 98 mm` flush) | **5h 54m** | **87.2 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), solid 3-lug bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous glowing outer wall** above (`2.4–210 mm`), `0.68 mm` width, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Velora_Shade_ClickLock_PETG_COREONE_04.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Click-Lock Velora Shade (`Ø 98 mm` flush) | **4h 38m** | **61.0 g** | `0.20mm BALANCED`, solid bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous outer wall** above (`2.4–210 mm`), `0.46 mm` width, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Velora_Shade_SpiralVase_PETG_COREONE_06.3mf`](./Velora_Shade_SpiralVase_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Pure Spiral Vase Shade | **5h 35m** | **77.1 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Velora_Shade_SpiralVase_PETG_COREONE_04.3mf`](./Velora_Shade_SpiralVase_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Pure Spiral Vase Shade | **4h 16m** | **50.6 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Velora_SlimBase_E14_PETG_COREONE_06.3mf`](./Velora_SlimBase_E14_PETG_COREONE_06.3mf)** *(Optional Saucer)* | `0.6` (ObXidian) | **2-Part Plate:** `Ø 128 mm` Pebble Base + Recessed M3 Cover | **3h 48m** | **132.0 g** | Both parts side-by-side on 1 plate (`0.20mm`, `HF=0`), **`45°` self-supporting helical ramp bayonet (`0` overhangs, `3.25 → 1.25 mm`)** (fits already-printed shades!), **100% flush invisible cover** (`4.4 mm` S-labyrinth + `3.3/3.0 mm` clamp), `M3×4×5` (`Ø 4.3 mm`) + `M3×6/8/10`, `snug` support strictly in `Z <= 6.2 mm` pocket |
| **[`Velora_SlimBase_E14_PETG_COREONE_04.3mf`](./Velora_SlimBase_E14_PETG_COREONE_04.3mf)** *(Optional Saucer)* | `HF0.4` (CHT) | **2-Part Plate:** `Ø 128 mm` Pebble Base + Recessed M3 Cover | **3h 43m** | **112.8 g** | Both parts side-by-side on 1 plate (`0.20mm BALANCED`), **`45°` self-supporting helical ramp bayonet (`0` overhangs)**, **100% flush invisible cover**, `M3×4×5` + `M3×6/8/10`, `snug` support strictly in `Z <= 6.2 mm` pocket |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0`.

- **[`stl/Velora_Shade_ClickLock.stl`](./stl/Velora_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`165.7 × 170.8 × 210.0 mm`, `Ø 98.0 mm` flush bottom rim) with the 3-lug hidden bayonet bore carved cleanly at `z = 0..2.2 mm`; locks flush onto the universal `Solis_FlushBase_E14` or optional `Velora_SlimBase_E14`.
- **[`stl/Velora_Shade_SpiralVase.stl`](./stl/Velora_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`165.7 × 170.8 × 210.0 mm`, flat bottom `z = 0` & flat top `z = 210 mm`) built strictly for **Spiral Vase Mode**.
- **[`stl/Velora_SlimBase_E14.stl`](./stl/Velora_SlimBase_E14.stl)** — Optional seamless `Ø 128 × 17.4 mm` pebble disc (`50.4 mm` total height including internal E14 tower) with **zero visible side seam**, `Ø 92.6 × 6.4 mm` hidden underside recess + `6.8 mm` rear cord notch, **`45°` self-supporting helical ramp bayonet (`0` overhangs)**, `Ø 29.2 mm` E14 deck, `Ø 46 mm` cavity for `Ø 42 mm` locking ring, and **4× `Ø 4.3 × 8.0 mm` (`+45°` cone roof) brass insert holes calibrated for `M3×4×5` (`OD 5.0 mm`) inserts** (`0` support pillars in holes!).
- **[`stl/Velora_BottomCover_M3.stl`](./stl/Velora_BottomCover_M3.stl)** — **100% support-free** recessed `Ø 92.0 × 6.2 mm` child-proof bottom cover (`0.2 mm` recessed, invisible from the side), featuring the **upward-printed `4.4 mm` 2-baffle S-labyrinth**, a **self-aligning `6.0 mm` rear clamping tongue** tucked `1.8 mm` inside the outer rim (`3.3 mm` flat / `3.0 mm` crest pinch), and **4× recessed `Ø 6.2 × 4.2 mm` counterbores** (`2.0 mm` flange + Prusa `0.20 mm` bridge steps — fits **`M3×6`, `M3×8`, and `M3×10`** flush!).
- **[`cad/velora_slim_lamp.FCStd`](./cad/velora_slim_lamp.FCStd)** — Full FreeCAD assembly containing the recessed bottom cover, seamless base, locked Click-Lock shade, and Spiral Vase shade.
- **[`cad/build_velora_slim_lamp.py`](./cad/build_velora_slim_lamp.py)** — Standalone FreeCAD procedural macro & generator with automated bayonet, recessed-cover, screw (`M3×6`/`8`/`10`), and swept-cord interference checks.
- **[`step/Velora_SlimBase_E14.step`](./step/Velora_SlimBase_E14.step)** & **[`step/Velora_BottomCover_M3.step`](./step/Velora_BottomCover_M3.step)** — Exact B-rep STEP exports of the seamless base and recessed cover.

---

## Hardware & Bill of Materials (CZ)

- **E14 Socket & Cord:**
  - Either a ready-wired cord set: **OBI `5585344`** (*Kompletní sada pro osvětlení E14 bílá*) or **IKEA STRÅLA (E14)**, **OR**
  - A **bare threaded E14 socket** (`Ø 28 mm` thread + `Ø 42 mm` locking ring) wired with flat **double-insulated `H03VVH2F 2×0.75 mm²`** (`~5.5 × 3.5 mm`) cord + EU plug/inline switch.
- **Child-Proof Recessed Enclosure Fasteners:**
  - **4× `M3×4×5` (`OD 5.0 mm`) brass heat-set inserts** (installed into the `Ø 4.3 mm` chamfered holes inside the base pocket ceiling).
  - **4× `ISO 4762 M3×6`, `M3×8`, or `M3×10`** socket-head cap screws (`Ø 5.5 × 3.0 mm` head, `2.5 mm` hex key; `M3×6` engages 100% of the `4.0 mm` brass insert, `M3×8` & `M3×10` also fit cleanly with zero bottoming!).
- **LED Bulb:** Warm-white (`2700K`) **E14 LED bulb** (`3–6 W`, e.g., IKEA SOLHETTA E14 or OBI E14 LED).

> **230 V Electrical & Thermal Safety Note:**
> - Always unplug the cord before wiring or opening the base. If wiring a bare E14 socket yourself, keep the **outer PVC jacket intact all the way past the S-labyrinth into the central cavity** (strip outer sheath only inside the `Ø 46 mm` cavity, use **ferrules / dutinky** on stranded copper ends, and leave zero exposed bare copper outside the socket terminals).
> - Never energize the lamp with the recessed M3 bottom cover removed, and use cool-running **LED bulbs only** (never incandescent or halogen).

---

## Assembly

1. **Remove hidden pocket support puck & melt inserts:** Pop out the single `6.2 mm` snug support donut from inside the base's hidden underside pocket (comes off cleanly in one piece with pliers; zero supports inside the 4 M3 holes), then heat-set **4× `M3×4×5` (`OD 5.0 mm`) brass inserts** flush (`0.2 mm` recessed) into the four `Ø 4.3 mm` chamfered holes (`~210–220 °C`).
2. **Mount E14 socket:** Push the wired E14 socket up through the `Ø 29.2 mm` deck hole and tighten the `Ø 42 mm` locking ring inside the `Ø 46 mm` cavity.
3. **Lay cord into cover's S-labyrinth:** Press the flat `H03VVH2F` cable into the upward-printed `4.4 mm` S-labyrinth on the recessed bottom cover (around both rounded baffles and straight along the rear clamping tongue).
4. **Drop recessed cover in & bolt tight:** Tuck the short wire slack gently into the `Ø 46 mm` cavity, slide the cover straight up into the recessed pocket (the rear tongue keys into the `6.8 mm` notch automatically), and tighten all **4× `ISO 4762 M3×6`, `M3×8`, or `M3×10`** screws evenly until seated flush. Tug-test the cord to confirm zero movement at the socket terminals.
5. **Bulb & Click-Lock shade:** Screw in the warm-white E14 LED bulb, drop the Click-Lock Velora shade onto the universal `Solis_FlushBase_E14` (or optional `Velora_SlimBase_E14`), and twist **clockwise ~28°** until it locks snugly on the helical ramp.
