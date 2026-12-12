# Solis 5-Coil Spiral Lamp (Hidden Bayonet Click-Lock + Flush E14 Base)

A parametric, 100% support-free 3D-printable sculptural table lamp generated procedurally in **FreeCAD** (`Mesh.Mesh`, zero `PartDesign`/`Loft` artifacts). Five plump helical rope coils (`N_macro = 5`, `A_macro = 14.5 mm`, `245°` shared twist) wrapped in **75 organic varying-height silk striations** (`0.7–2.1 mm` seeded heights with `C¹`-smooth valleys + `0.45 mm` fabric modulation) swell organically from a flush circular `Ø 98 mm` collar to `156 × 154 × 216 mm` and taper cleanly back into a sleek `Ø 104 mm` top mouth.

The matching **flush `Ø 98 × 15 mm` straight cylindrical base** (`Solis_FlushBase_E14`) uses the **exact same hidden 3-lug bayonet click-lock hub** as [`Velora_Slim_Lamp`](../Velora_Slim_Lamp/README.md) — shades and bases are **100% interchangeable** across both lamps (zero lock visible from outside, fits **OBI `5585344`** & **IKEA STRÅLA** E14 cord sets with zero wiring).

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
| **[`Solis_FlushBase_E14_PETG_COREONE_06.3mf`](./Solis_FlushBase_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Flush `Ø 98 × 15 mm` E14 Base | **1h 55m** | **64.3 g** | `0.20mm` layers (`HF=0`), snug click-lock (`2.45 mm` slot, `+0.25 mm` snap detent), `Ø 46 mm` cavity for `Ø 42 mm` OBI `5585344` ring, `46 mm` deck, `bridge_angle = 0`, no supports |
| **[`Solis_FlushBase_E14_PETG_COREONE_04.3mf`](./Solis_FlushBase_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Flush `Ø 98 × 15 mm` E14 Base | **1h 41m** | **53.9 g** | `0.20mm BALANCED`, snug click-lock, `Ø 46 mm` cavity for `Ø 42 mm` OBI `5585344` ring, `46 mm` deck, `bridge_angle = 0`, no supports |

---

## Parts & Files

All STL files are watertight manifold meshes (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0` for immediate support-free slicing.

- **[`stl/Solis_Shade_ClickLock.stl`](./stl/Solis_Shade_ClickLock.stl)** — Watertight procedural `Mesh.Mesh` (`156.0 × 153.8 × 216.0 mm`, `219,600` facets) with the 3-lug hidden bayonet bore carved cleanly at `z = 0..2.2 mm` (interchangeable on both `Solis_FlushBase_E14` and `Velora_SlimBase_E14`).
- **[`stl/Solis_Shade_SpiralVase.stl`](./stl/Solis_Shade_SpiralVase.stl)** — Pure closed-solid manifold `Mesh.Mesh` (`156.0 × 153.8 × 216.0 mm`, `217,200` facets) built for **Spiral Vase Mode**.
- **[`stl/Solis_FlushBase_E14.stl`](./stl/Solis_FlushBase_E14.stl)** — Flush `Ø 98 × 15 mm` straight cylindrical base (`46 mm` total height including internal E14 socket tower) with snug hidden 3-lug bayonet click-lock hub (`2.45 mm` slot, `+0.25 mm` radial play, `+0.25 mm` elastic snap detent bump; compatible with already-printed Solis/Velora shades), `Ø 29.2 mm` E14 lock-ring deck, support-free `45°` underside cavity (`Ø 46 mm` for `Ø 42 mm` OBI `5585344` ring), and `8.4 × 6.2 mm` rear cord exit channel.
- **[`cad/solis_coil_lamp.FCStd`](./cad/solis_coil_lamp.FCStd)** — Full FreeCAD assembly containing the flush base, locked Click-Lock shade, and Spiral Vase shade.
- **[`cad/build_solis_coil_lamp.py`](./cad/build_solis_coil_lamp.py)** — Standalone FreeCAD procedural macro & generator with all tunable constants at the top.
- **[`step/Solis_FlushBase_E14.step`](./step/Solis_FlushBase_E14.step)** — Exact B-rep STEP export of the flush cylindrical base.

---

## Compatible Zero-Wiring Hardware (CZ)

- **OBI E14 Complete Cord Set (`5585344`):** *Kompletní sada pro osvětlení E14 bílá* (`2 m` flat EU cord, inline switch, threaded `Ø 28 mm` E14 socket + locking rings) — drops straight into the `Ø 29.2 mm` base deck.
- **IKEA STRÅLA (E14):** `4 m` ready-wired cord set with EU plug, inline switch, and plastic locking ring.
- **LED Bulb:** Warm-white (`2700K`) **E14 LED bulb** (`3–6 W`, e.g., IKEA SOLHETTA E14 or OBI E14 LED).

> **Safety Note:** Use cool-running **LED bulbs only**. Do not use incandescent or halogen bulbs inside 3D-printed shades.

---

## Assembly

1. Unscrew the locking ring(s) from your OBI `5585344` or IKEA STRÅLA E14 socket.
2. Push the socket up from underneath the flush base through the `Ø 29.2 mm` hole (plug stays outside), screw the locking ring down tight onto the `Ø 46 mm` deck, and press the power cord into the rear underside slot.
3. Screw in your warm-white E14 LED bulb.
4. Drop the Click-Lock Solis shade onto the flush base (or onto `Velora_SlimBase_E14`) aligning the 3 bottom tabs with the 3 cutouts, and twist **clockwise ~28°** until it **clicks** solidly against the stop — zero lock visible from outside.
