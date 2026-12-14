# Velora Wide 3-Lobe Spiral Ribbed Lamp (Universal Flush `Ø 98 mm` Bayonet Click-Lock)

A parametric 3D-printable sculptural table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts) featuring our **Wide (Option B) 3-lobe organic spiral ribbed shade** (`204.1 × 211.2 × 216.0 mm`, roomy **`Ø 89 mm` inner bulb throat**) unified to a **100% flush circular `Ø 98.0 mm` bottom rim** for the **single universal base across all 8 sculptural lamps in this repository: [`Solis_FlushBase_E14`](../Solis_Coil_Lamp/README.md)** (`Ø 98 × 17.4 mm`, seamless exterior, recessed child-proof M3 bottom cover, `45°` self-supporting helical ramp bayonet with `0` overhangs).

The shade surface follows the exact 4-step organic harmonic equation:
- **Flush universal base rim + wide sculptural body:** `R_bot = 49.0 mm` (`Ø 98.0 mm`, smooth `smoothstep(0.0, 0.055, t)` rib fade-in) swelling with `R_belly = +15.0 mm` to a generous `R_top = 78.0 mm` (`Ø 156 mm`) rim — giving a roomy **`Ø 89 mm` inner throat** around the E14 LED bulb (`+37 mm` wider than the original narrow version).
- **3 asymmetric macro lobes:** `N_macro = 3`, `A_macro = 25.0 mm` modulated by `sin(π·t)^0.9` (zero at rims, bold opposing trefoil bulges in the middle).
- **54 organic varying-height ribs:** each rib `k ∈ [0..53]` has its own seeded height in `1.0–4.0 mm` (`RIB_SEED = 42`) with `C¹`-smooth raised-cosine valleys (zero seams or kinks) plus `0.8 mm` multi-frequency (`23/47/71`) silk fabric modulation.
- **200° shared twist:** macro lobes and micro ribs twist together seamlessly from bottom to top.

![Velora Wide 3-Lobe Assembly on Universal Ø 98 mm Base](renders/velora_assembly.png)

---

## Universal Base (One Base Fits All 8 Lamps Flush)

Print the seamless `Ø 98 × 17.4 mm` cylindrical base + 100% hidden recessed child-proof M3 bottom cover from [`Solis_Coil_Lamp/`](../Solis_Coil_Lamp/README.md):

- **`0.6 mm` ObXidian (Recommended):** [`../Solis_Coil_Lamp/Solis_FlushBase_E14_PETG_COREONE_06.3mf`](../Solis_Coil_Lamp/Solis_FlushBase_E14_PETG_COREONE_06.3mf) (**3h 01m**, **99.0 g** PETG)
- **`HF0.4` Brass CHT:** [`../Solis_Coil_Lamp/Solis_FlushBase_E14_PETG_COREONE_04.3mf`](../Solis_Coil_Lamp/Solis_FlushBase_E14_PETG_COREONE_04.3mf) (**2h 46m**, **82.6 g** PETG)

---

## Ready-to-Print Velora Shade Projects (Prusa CORE One `0.6` ObXidian & `HF0.4` Brass CHT)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). All projects embed exact Prusa CORE One hardware profiles (`0.6` non-HF ObXidian `F0` or `HF0.4` CHT `F1`), custom `210 °C` nozzle brush cleaning `start_gcode`, per-object guardrails, and thumbnails, and are standalone-verified with **0 overhang warnings (`ovh = 0`)**.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`Velora_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode`](./Velora_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode)** *(Zero-Seam Best)* | `0.6` (ObXidian) | Hybrid Click-Lock + True Spiral Vase G-code | **6h 30m** | **~91 g** | Ready-to-print Prusa CORE One G-code: solid 3-lug bayonet (`0–2.2 mm`) + **true Spiral Vase Mode** (`2.2–216 mm`, **`0` retractions, `0` seam, `0` Z-hops**, `0.050 mm` splice) |
| **[`Velora_Shade_ClickLock_PETG_COREONE_06.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_06.3mf)** *(Recommended `.3mf`)* | `0.6` (ObXidian) | Click-Lock Wide Velora Shade (`Ø 98 mm` flush) | **6h 51m** | **101.1 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), solid 3-lug bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous glowing outer wall** above (`2.4–216 mm`), `0.68 mm` width, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Velora_Shade_ClickLock_PETG_COREONE_04.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Click-Lock Wide Velora Shade (`Ø 98 mm` flush) | **5h 24m** | **70.1 g** | `0.20mm BALANCED`, solid bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous outer wall** above (`2.4–216 mm`), `0.46 mm` width, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Velora_Shade_SpiralVase_PETG_COREONE_06.3mf`](./Velora_Shade_SpiralVase_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Pure Spiral Vase Wide Shade | **6h 30m** | **90.8 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Velora_Shade_SpiralVase_PETG_COREONE_04.3mf`](./Velora_Shade_SpiralVase_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Pure Spiral Vase Wide Shade | **5h 00m** | **59.6 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0`.

- **[`stl/Velora_Shade_ClickLock.stl`](./stl/Velora_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`204.1 × 211.2 × 216.0 mm`, `158,112` facets, `Ø 98.0 mm` flush bottom rim, `Ø 89 mm` inner throat) with the hidden 3-lug bayonet bore carved at `z = 0..2.2 mm` for the universal `Solis_FlushBase_E14`.
- **[`stl/Velora_Shade_SpiralVase.stl`](./stl/Velora_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`204.1 × 211.2 × 216.0 mm`, `156,384` facets) built strictly for **Spiral Vase Mode**.
- **[`cad/velora_slim_lamp.FCStd`](./cad/velora_slim_lamp.FCStd)** — FreeCAD shade document containing both Click-Lock and Spiral Vase meshes.
- **[`cad/build_velora_slim_lamp.py`](./cad/build_velora_slim_lamp.py)** — Standalone FreeCAD procedural generator + analytical `45°` helical ramp bayonet fitment check.

---

## Assembly

1. Assemble the single universal [`Solis_FlushBase_E14`](../Solis_Coil_Lamp/README.md#assembly) with your E14 socket, flat `H03VVH2F` cord routed through the `4.4 mm` S-labyrinth, `4× M3×4×5` brass inserts, and `4× ISO 4762 M3×6/8/10` screws.
2. Screw in a cool-running warm-white **E14 LED bulb** (`3–6 W`, `2700K`).
3. Drop the Click-Lock Wide Velora shade onto `Solis_FlushBase_E14` aligning the 3 bottom tabs with the 3 cutouts, and twist **clockwise ~28°** until it seats snugly on the helical ramp.
