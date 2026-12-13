# Solis 5-Coil Spiral Lamp (Hidden Bayonet Click-Lock + Flush E14 Base)

A parametric, 100% support-free 3D-printable sculptural table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts). Five plump helical rope coils (`N_macro = 5`, `A_macro = 14.5 mm`, `245°` shared twist) wrapped in **75 organic varying-height silk striations** (`0.7–2.1 mm` seeded heights with `C¹`-smooth valleys + `0.45 mm` fabric modulation) swell organically from a flush circular `Ø 98 mm` collar to `156 × 154 × 216 mm` and taper cleanly back into a sleek `Ø 104 mm` top mouth.

The matching **2-piece child-proof enclosed flush `Ø 98 × 15 mm` cylindrical base** (`Solis_FlushBase_E14` + `Solis_BottomCover_M3` bolted with `4× M3×4 mm` brass inserts & recessed `ISO 4762 M3×10` screws, plus integrated S-labyrinth & serrated cord clamp) uses the **exact same hidden 3-lug bayonet click-lock hub** as [`Velora_Slim_Lamp`](../Velora_Slim_Lamp/README.md) — shades and bases are **100% interchangeable** across both lamps (zero lock visible from outside, fits both bare wired E14 sockets and ready-wired **OBI `5585344`** / **IKEA STRÅLA** cord sets).

| 3-Angle Studio Views (Flush Base + Zero Visible Lock) | Flush `Ø 98 × 15 mm` Hidden Bayonet E14 Base |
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
| **[`Solis_FlushBase_E14_PETG_COREONE_06.3mf`](./Solis_FlushBase_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | **2-Part Plate:** Enclosed Base + M3 Cover | **2h 29m** | **81.4 g** | Both parts on 1 plate (`0.20mm`, `HF=0`), snug click-lock (fits already-printed shades!), `Ø 46 mm` cavity, `49 mm` total deck, `4× M3×4` insert holes, S-labyrinth + serrated cord clamp, `bridge_angle = 0`, **0 supports** |
| **[`Solis_FlushBase_E14_PETG_COREONE_04.3mf`](./Solis_FlushBase_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | **2-Part Plate:** Enclosed Base + M3 Cover | **2h 14m** | **69.3 g** | Both parts on 1 plate (`0.20mm BALANCED`), snug click-lock, `Ø 46 mm` cavity, `49 mm` total deck, `4× M3×4` insert holes, S-labyrinth + serrated cord clamp, `bridge_angle = 0`, **0 supports** |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0` for immediate support-free slicing.

- **[`stl/Solis_Shade_ClickLock.stl`](./stl/Solis_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`156.0 × 153.8 × 216.0 mm`, `219,600` facets) with the 3-lug hidden bayonet bore carved cleanly at `z = 0..2.2 mm` (interchangeable on both `Solis_FlushBase_E14` and `Velora_SlimBase_E14`).
- **[`stl/Solis_Shade_SpiralVase.stl`](./stl/Solis_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`156.0 × 153.8 × 216.0 mm`, `217,200` facets) built for **Spiral Vase Mode**.
- **[`stl/Solis_FlushBase_E14.stl`](./stl/Solis_FlushBase_E14.stl)** — Upper half of the child-proof flush `Ø 98 × 15 mm` base (`10 mm` cylinder + internal E14 tower, `44 mm` above split plane / `49 mm` above table) with snug hidden 3-lug bayonet click-lock hub (`2.45 mm` slot, `+0.25 mm` radial play, `+0.25 mm` elastic snap detent; 100% compatible with already-printed Solis/Velora shades), `Ø 29.2 mm` E14 lock-ring deck, `Ø 46 mm` underside cavity, **2-baffle S-labyrinth cord anchor** (`6.4 × 4.0 mm` planar channel for flat `H03VVH2F 2×0.75 mm²` cord), and **4× `Ø 4.0 × 8.6 mm` pilot holes for `M3×4 mm` brass heat-set inserts**.
- **[`stl/Solis_BottomCover_M3.stl`](./stl/Solis_BottomCover_M3.stl)** — Flush `Ø 98 × 5.0 mm` child-proof bottom cover sealing the entire 230 V underside cavity, with **4× support-free recessed counterbores** for `ISO 4762 M3×10` screws (heads sit `0.2 mm` below table, Prusa `0.20 mm` bridge steps) and an **integrated upward serrated clamping block** (`2.8 mm` flat gap / `2.4 mm` at 2 rounded grip ribs).
- **[`cad/solis_coil_lamp.FCStd`](./cad/solis_coil_lamp.FCStd)** — Full FreeCAD assembly containing the bottom cover, flush base, locked Click-Lock shade, and Spiral Vase shade.
- **[`cad/build_solis_coil_lamp.py`](./cad/build_solis_coil_lamp.py)** — Standalone FreeCAD procedural macro & generator with automated bayonet, cover, screw, and swept-cord interference checks.
- **[`step/Solis_FlushBase_E14.step`](./step/Solis_FlushBase_E14.step)** & **[`step/Solis_BottomCover_M3.step`](./step/Solis_BottomCover_M3.step)** — Exact B-rep STEP exports of the 2-piece enclosed base.

---

## Hardware & Bill of Materials (CZ)

- **E14 Socket & Cord:**
  - Either a ready-wired cord set: **OBI `5585344`** (*Kompletní sada pro osvětlení E14 bílá*) or **IKEA STRÅLA (E14)**, **OR**
  - A **bare threaded E14 socket** (`Ø 28 mm` thread + `Ø 42 mm` locking ring) wired with flat **double-insulated `H03VVH2F 2×0.75 mm²`** (`~5.5 × 3.5 mm`) cord + EU plug/inline switch.
- **Child-Proof Bottom Enclosure Fasteners:**
  - **4× `M3×4 mm` brass heat-set inserts** + **4× `ISO 4762 M3×10`** socket-head cap screws (`2.5 mm` hex key).
- **LED Bulb:** Warm-white (`2700K`) **E14 LED bulb** (`3–6 W`, e.g., IKEA SOLHETTA E14 or OBI E14 LED).

> **230 V Electrical & Thermal Safety Note:**
> - Always unplug before wiring or opening the base. When wiring a bare E14 socket yourself, keep the **outer PVC jacket intact all the way past the S-labyrinth into the central cavity**, crimp **ferrules / dutinky** onto stranded copper conductors, and never power the lamp without the M3 bottom cover bolted tight. Use cool-running **LED bulbs only**.

---

## Assembly

1. **Heat-set inserts:** Melt **4× `M3×4 mm` brass inserts** flush (`0.2 mm` recessed) into the four `Ø 4.0 mm` holes on the underside of `Solis_FlushBase_E14`.
2. **Mount E14 socket:** Push the wired E14 socket up through the `Ø 29.2 mm` deck hole and tighten the `Ø 42 mm` locking ring inside the `Ø 46 mm` cavity.
3. **Route cord through S-labyrinth:** Lay the flat `H03VVH2F` cable flat around both rounded S-baffles and straight out the centered `6.4 mm` rear exit slot.
4. **Close & bolt child-proof cover:** Drop `Solis_BottomCover_M3` on so its clamping block keys into the rear exit slot and tighten all **4× `ISO 4762 M3×10`** screws evenly until flush. Tug-test the cord to confirm zero pull reaches the socket terminals.
5. **Bulb & Click-Lock shade:** Screw in the warm-white E14 LED bulb, drop the Click-Lock Solis shade onto the flush base (or onto `Velora_SlimBase_E14`), and twist **clockwise ~28°** until it **clicks** solidly against the stop.
