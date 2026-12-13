# Solis 5-Coil Spiral Lamp (Hidden Bayonet Click-Lock + Flush E14 Base)

A parametric, 100% support-free 3D-printable sculptural table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts). Five plump helical rope coils (`N_macro = 5`, `A_macro = 14.5 mm`, `245°` shared twist) wrapped in **75 organic varying-height silk striations** (`0.7–2.1 mm` seeded heights with `C¹`-smooth valleys + `0.45 mm` fabric modulation) swell organically from a flush circular `Ø 98 mm` collar to `156 × 154 × 216 mm` and taper cleanly back into a sleek `Ø 104 mm` top mouth.

The matching **universal seamless flush `Ø 98 × 17.4 mm` cylindrical base** (`Solis_FlushBase_E14`, zero visible side seam!) with a **100% flush hidden recessed child-proof M3 bottom cover** (`Solis_BottomCover_M3` bolted with `4× M3×4×5` brass inserts & recessed `ISO 4762 M3×6 / M3×8 / M3×10` screws, plus photo-calibrated `4.4 mm` S-labyrinth & `3.3/3.0 mm` cord clamp) uses the **`45°` self-supporting helical ramp bayonet hub (`0` overhangs)** shared across **ALL 8 sculptural lamps** in this repository (`Solis`, [`Velora`](../Velora_Slim_Lamp/README.md), and all 6 [`Minimalist_Spiral_Lamp`](../Minimalist_Spiral_Lamp/README.md) shades) — print one universal base and swap any of the 8 shades flush in seconds!

| 3-Angle Studio Views (Flush Base + Zero Visible Lock) | Universal Flush `Ø 98 × 17.4 mm` Hidden Bayonet E14 Base |
| :---: | :---: |
| ![Solis 5-Coil Assembly](renders/solis_assembly.png) | ![Solis Flush Bayonet E14 Base](renders/solis_flush_base.png) |

![G-code Slice Verification (L1 Bayonet, L12 Open Transition, L540 5-Coil Mid-Height, Zoom Overlap)](renders/solis_slice_check.png)

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `0.6` ObXidian & `HF0.4` Brass CHT)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). All projects embed exact Prusa CORE One hardware profiles (`0.6` non-HF ObXidian `F0` or `HF0.4` CHT `F1`), custom `210 °C` nozzle brush cleaning `start_gcode`, per-object guardrails, and thumbnails, and are standalone-verified with **0 overhang warnings** (`>= 57%` minimum layer-to-layer overlap everywhere).

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`Solis_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode`](./Solis_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode)** *(Zero-Seam Best)* | `0.6` (ObXidian) | Hybrid Click-Lock + True Spiral Vase G-code | **5h 28m** | **71.5 g** | Ready-to-print Prusa CORE One G-code: solid 3-lug bayonet (`0–2.2 mm`) + **true Spiral Vase Mode** (`2.2–216 mm`, **`0` retractions, `0` seam, `0` Z-hops**, `0.018 mm` splice, MCP `risks = []`) |
| **[`Solis_Shade_ClickLock_PETG_COREONE_06.3mf`](./Solis_Shade_ClickLock_PETG_COREONE_06.3mf)** *(Recommended `.3mf`)* | `0.6` (ObXidian) | Click-Lock Solis Shade | **5h 40m** | **81.4 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), solid 3-lug bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous glowing outer wall** above (`2.4–216 mm`), `0.68 mm` width, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Solis_Shade_ClickLock_PETG_COREONE_04.3mf`](./Solis_Shade_ClickLock_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Click-Lock Solis Shade | **4h 24m** | **57.3 g** | `0.20mm BALANCED`, solid bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous outer wall** above (`2.4–216 mm`), `0.46 mm` width, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Solis_Shade_SpiralVase_PETG_COREONE_06.3mf`](./Solis_Shade_SpiralVase_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Pure Spiral Vase Shade | **5h 28m** | **71.5 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Solis_Shade_SpiralVase_PETG_COREONE_04.3mf`](./Solis_Shade_SpiralVase_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Pure Spiral Vase Shade | **4h 07m** | **47.0 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Solis_FlushBase_E14_PETG_COREONE_06.3mf`](./Solis_FlushBase_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | **2-Part Plate:** Seamless Base + Recessed M3 Cover | **3h 01m** | **99.0 g** | Both parts side-by-side on 1 plate (`0.20mm`, `HF=0`), **`45°` self-supporting helical ramp bayonet (`0` overhangs, `3.25 → 1.25 mm`)** (fits already-printed shades!), **100% flush invisible cover** (`4.4 mm` S-labyrinth + `3.3/3.0 mm` clamp), `M3×4×5` (`Ø 4.3 mm`) + `M3×6/8/10`, `snug` support strictly in `Z <= 6.2 mm` pocket |
| **[`Solis_FlushBase_E14_PETG_COREONE_04.3mf`](./Solis_FlushBase_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | **2-Part Plate:** Seamless Base + Recessed M3 Cover | **2h 46m** | **82.6 g** | Both parts side-by-side on 1 plate (`0.20mm BALANCED`), **`45°` self-supporting helical ramp bayonet (`0` overhangs)**, **100% flush invisible cover**, `M3×4×5` + `M3×6/8/10`, `snug` support strictly in `Z <= 6.2 mm` pocket |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0`.

- **[`stl/Solis_Shade_ClickLock.stl`](./stl/Solis_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`156.0 × 153.8 × 216.0 mm`, `219,600` facets) with the 3-lug hidden bayonet bore carved cleanly at `z = 0..2.2 mm` (interchangeable on both `Solis_FlushBase_E14` and `Velora_SlimBase_E14`).
- **[`stl/Solis_Shade_SpiralVase.stl`](./stl/Solis_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`156.0 × 153.8 × 216.0 mm`, `217,200` facets) built for **Spiral Vase Mode**.
- **[`stl/Solis_FlushBase_E14.stl`](./stl/Solis_FlushBase_E14.stl)** — **Universal** seamless `Ø 98 × 17.4 mm` flush cylindrical base (`50.4 mm` total height including internal E14 tower) for **all 8 sculptural lamps** with **zero visible side seam**, `Ø 86.6 × 6.4 mm` hidden underside recess + `6.8 mm` rear cord notch, **`45°` self-supporting helical ramp bayonet hub (`0` overhangs, `3.25 → 1.25 mm` wedge)**, `Ø 29.2 mm` E14 deck, `Ø 46 mm` cavity, and **4× `Ø 4.3 × 8.0 mm` (`+45°` cone roof) brass insert holes calibrated for `M3×4×5` (`OD 5.0 mm`) inserts** (`0` support pillars in holes!).
- **[`stl/Solis_BottomCover_M3.stl`](./stl/Solis_BottomCover_M3.stl)** — **100% support-free** recessed `Ø 86.0 × 6.2 mm` child-proof bottom cover that drops `0.2 mm` recessed inside the base pocket (completely invisible from the side!), featuring the **upward-printed `4.4 mm` 2-baffle S-labyrinth**, a **self-aligning `6.0 mm` rear clamping tongue** tucked `1.8 mm` inside the outer rim with 2 rounded grip ribs (`3.3 mm` flat / `3.0 mm` crest pinch against the flat `Z = 6.4 mm` pocket ceiling — closes 100% flush on real `~3.8–4.0 mm` flat `H03VVH2F` cord), and **4× recessed `Ø 6.2 × 4.2 mm` counterbores** (`2.0 mm` flange + Prusa `0.20 mm` bridge steps — fits **`M3×6`, `M3×8`, and `M3×10`** with `Ø 5.5 × 3.0 mm` heads flush!).
- **[`cad/solis_coil_lamp.FCStd`](./cad/solis_coil_lamp.FCStd)** — Full FreeCAD assembly containing the recessed bottom cover, seamless flush base, locked Click-Lock shade, and Spiral Vase shade.
- **[`cad/build_solis_coil_lamp.py`](./cad/build_solis_coil_lamp.py)** — Standalone FreeCAD procedural macro & generator with automated bayonet, recessed-cover, screw (`M3×6`/`8`/`10`), and swept-cord interference checks.
- **[`step/Solis_FlushBase_E14.step`](./step/Solis_FlushBase_E14.step)** & **[`step/Solis_BottomCover_M3.step`](./step/Solis_BottomCover_M3.step)** — Exact B-rep STEP exports of the seamless base and recessed cover.

---

## Hardware & Bill of Materials (CZ)

- **E14 Socket & Cord:**
  - Either a ready-wired cord set: **OBI `5585344`** (*Kompletní sada pro osvětlení E14 bílá*) or **IKEA STRÅLA (E14)**, **OR**
  - A **bare threaded E14 socket** (`Ø 28 mm` thread + `Ø 42 mm` locking ring) wired with flat **double-insulated `H03VVH2F 2×0.75 mm²`** (`~5.5 × 3.5 mm`) cord + EU plug/inline switch.
- **Child-Proof Recessed Enclosure Fasteners:**
  - **4× `M3×4×5` (`OD 5.0 mm`) brass heat-set inserts** + **4× `ISO 4762 M3×6`, `M3×8`, or `M3×10`** socket-head cap screws (`Ø 5.5 × 3.0 mm` head, `2.5 mm` hex key).
- **LED Bulb:** Warm-white (`2700K`) **E14 LED bulb** (`3–6 W`, e.g., IKEA SOLHETTA E14 or OBI E14 LED).

> **230 V Electrical & Thermal Safety Note:**
> - Always unplug before wiring or opening the base. When wiring a bare E14 socket yourself, keep the **outer PVC jacket intact all the way past the S-labyrinth into the central cavity**, crimp **ferrules / dutinky** onto stranded copper conductors, and never power the lamp without the recessed M3 bottom cover bolted tight. Use cool-running **LED bulbs only**.

---

## Assembly

1. **Remove hidden pocket support puck & melt inserts:** Pop out the single `6.2 mm` snug support donut from inside the base's hidden underside pocket (comes off cleanly in one piece with pliers; zero supports inside the 4 M3 holes), then heat-set **4× `M3×4×5` (`OD 5.0 mm`) brass inserts** flush (`0.2 mm` recessed) into the four `Ø 4.3 mm` chamfered holes.
2. **Mount E14 socket:** Push the wired E14 socket up through the `Ø 29.2 mm` deck hole and tighten the `Ø 42 mm` locking ring inside the `Ø 46 mm` cavity.
3. **Lay cord into cover's S-labyrinth:** Press the flat `H03VVH2F` cable into the upward-printed `4.4 mm` S-labyrinth on `Solis_BottomCover_M3` and straight along the rear clamping tongue.
4. **Drop recessed cover in & bolt tight:** Tuck the short wire slack gently into the `Ø 46 mm` cavity, slide the cover straight up into the recessed pocket (the rear tongue keys into the `6.8 mm` notch automatically), and tighten all **4× `ISO 4762 M3×6`, `M3×8`, or `M3×10`** screws evenly until seated flush. Tug-test the cord to confirm zero pull reaches the socket terminals.
5. **Bulb & Click-Lock shade:** Screw in the warm-white E14 LED bulb, drop any of the **8 universal `Ø 98 mm` Click-Lock shades** (`Solis`, `Velora`, or `Shade 01–06`) onto the seamless base, and twist **clockwise ~28°** until it locks snugly on the helical ramp.
