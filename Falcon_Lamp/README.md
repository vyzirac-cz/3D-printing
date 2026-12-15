# Falcon Wide Anti-Hotspot 3-Lobe Lamp (72 Adaptive Louver Ribs + Universal Flush `Ø 98 mm` Bayonet)

A parametric 3D-printable sculptural table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts) featuring our **Opt 2 Wide Anti-Hotspot 3-lobe shade** (`203.4 × 208.4 × 216.0 mm`, roomy **`Ø 93 mm` inner bulb throat**) unified to a **100% flush circular `Ø 98.0 mm` bottom rim** for the **single universal base across all 8 sculptural lamps in this repository: [`Nest_FlushBase_E14`](../Owl_Lamp/README.md)** (`Ø 98 × 17.4 mm`, seamless exterior, recessed child-proof M3 bottom cover, `45°` self-supporting helical ramp bayonet with `0` overhangs).

The shade surface is optically tuned to **eliminate the mid-height bulb hotspot (`-32%` peak glare, `3.41× → 2.43×` `P99/P50` luminance ratio)**:
- **Flush universal base rim + wide plump body:** `R_bot = 49.0 mm` (`Ø 98.0 mm`, smooth `smoothstep(0.0, 0.055, t)` rib fade-in) swelling with `R_belly = +16.0 mm` shifted lower (`t^0.82`) toward the E14 bulb (`Z ≈ 92 mm`) up to `R_top = 78.0 mm` (`Ø 156 mm`).
- **3 outward-biased plump macro lobes:** `N_macro = 3`, `A_macro = 23.0 mm`, `LOBE_ASYMMETRY = 0.72` lifts the inward troughs away from the E14 bulb (`Ø 93 mm` clear throat) while keeping bold sculptural outer waves.
- **72 adaptive optical-louver varying-height ribs:** each rib `k ∈ [0..71]` has its own seeded height (`1.0–3.6 mm`, `RIB_SEED = 42`, `RIB_SHARP = 0.85`) dynamically boosted (`+75%` in near-bulb troughs, `+30%` in the equatorial bulb band `t ≈ 0.35`) so light rays pass obliquely through frosted PETG slats instead of blasting straight through a flat window, plus `0.65 mm` multi-frequency (`23/47/71`) silk modulation.
- **200° shared twist:** macro lobes and adaptive micro louvers twist together seamlessly from bottom to top.

![Falcon Wide Anti-Hotspot 72-Rib Assembly on Universal Ø 98 mm Base](renders/falcon_assembly.png)

### Physically-Based Backlit PETG Illumination & Anti-Hotspot Study (`0.68 mm` Prusament PETG Signal White)

![Falcon Opt 2 — 2200K vs 2700K vs 4000K E14 LED Simulation](renders/falcon_kelvin_simulation.png)

![Anti-Hotspot Rib Optimization Study — Before (54 ribs) vs Opt 1 / Opt 2 / Opt 3 (72 adaptive louvers)](renders/falcon_antihotspot_compare.png)

---

## Universal Base (One Base Fits All 8 Lamps Flush)

Print the seamless `Ø 98 × 17.4 mm` cylindrical base + 100% hidden recessed child-proof M3 bottom cover from [`Owl_Lamp/`](../Owl_Lamp/README.md):

- **`0.6 mm` ObXidian (Recommended):** [`../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_06.3mf`](../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_06.3mf) (**3h 01m**, **99.0 g** PETG)
- **`HF0.4` Brass CHT:** [`../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_04.3mf`](../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_04.3mf) (**2h 46m**, **82.6 g** PETG)

---

## Ready-to-Print Falcon Shade Projects (Prusa CORE One `0.6` ObXidian & `HF0.4` Brass CHT)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). All projects embed exact Prusa CORE One hardware profiles (`0.6` non-HF ObXidian `F0` or `HF0.4` CHT `F1`), custom `210 °C` nozzle brush cleaning `start_gcode`, per-object guardrails, and thumbnails, and are standalone-verified with **0 overhang warnings (`ovh = 0`)**.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`Falcon_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode`](./Falcon_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode)** *(Zero-Seam Best)* | `0.6` (ObXidian) | Hybrid Click-Lock + True Spiral Vase G-code | **8h 03m** | **~129 g** | Ready-to-print Prusa CORE One G-code: solid 3-lug bayonet (`0–2.2 mm`) + **true Spiral Vase Mode** (`2.2–216 mm`, **`0.82 mm` bead width** for `>= 55%` overhang overlap on lower lobes, **`0` retractions, `0` seam, `0` Z-hops**) |
| **[`Falcon_Shade_ClickLock_PETG_COREONE_06.3mf`](./Falcon_Shade_ClickLock_PETG_COREONE_06.3mf)** *(Recommended `.3mf`)* | `0.6` (ObXidian) | Click-Lock Anti-Hotspot Falcon Shade (`Ø 98 mm` flush) | **8h 04m** | **136.6 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), solid 3-lug bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous glowing outer wall** above (`2.4–216 mm`), **`0.82 mm` width** (`>= 55%` overlap), `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Falcon_Shade_ClickLock_PETG_COREONE_04.3mf`](./Falcon_Shade_ClickLock_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Click-Lock Anti-Hotspot Falcon Shade (`Ø 98 mm` flush) | **6h 27m** | **79.0 g** | `0.20mm BALANCED`, solid bayonet ring (`0–2.2 mm`, `4` perimeters + `100%` rectilinear) + **1 continuous outer wall** above (`2.4–216 mm`), `0.46 mm` width, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `0` overhangs |
| **[`Falcon_Shade_SpiralVase_PETG_COREONE_06.3mf`](./Falcon_Shade_SpiralVase_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Pure Spiral Vase Anti-Hotspot Shade | **8h 03m** | **128.7 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, `0.82 mm` width, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |
| **[`Falcon_Shade_SpiralVase_PETG_COREONE_04.3mf`](./Falcon_Shade_SpiralVase_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Pure Spiral Vase Anti-Hotspot Shade | **6h 11m** | **68.9 g** | Pure **Spiral Vase Mode** (`spiral_vase = 1`, open bottom, `5 mm` brim), `0` retracts, `0` overhangs |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0`.

- **[`stl/Falcon_Shade_ClickLock.stl`](./stl/Falcon_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`203.4 × 208.4 × 216.0 mm`, `210,816` facets, `Ø 98.0 mm` flush bottom rim, `Ø 93 mm` inner throat, `72` adaptive louver ribs) with the hidden 3-lug bayonet bore carved at `z = 0..2.2 mm` for the universal `Nest_FlushBase_E14`.
- **[`stl/Falcon_Shade_SpiralVase.stl`](./stl/Falcon_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`203.4 × 208.4 × 216.0 mm`, `208,512` facets) built strictly for **Spiral Vase Mode**.
- **[`cad/falcon_lamp.FCStd`](./cad/falcon_lamp.FCStd)** — FreeCAD shade document containing both Click-Lock and Spiral Vase meshes.
- **[`cad/build_falcon_lamp.py`](./cad/build_falcon_lamp.py)** — Standalone FreeCAD procedural generator + analytical `45°` helical ramp bayonet fitment check.

---

## Assembly

1. Assemble the single universal [`Nest_FlushBase_E14`](../Owl_Lamp/README.md#assembly) with your E14 socket, flat `H03VVH2F` cord routed through the `4.4 mm` S-labyrinth, `4× M3×4×5` brass inserts, and `4× ISO 4762 M3×6/8/10` screws.
2. Screw in a cool-running warm-white **E14 LED bulb** (`3–6 W`, `2700K`).
3. Drop the Click-Lock Wide Falcon shade onto `Nest_FlushBase_E14` aligning the 3 bottom tabs with the 3 cutouts, and twist **clockwise ~28°** until it seats snugly on the helical ramp.
