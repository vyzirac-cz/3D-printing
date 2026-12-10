# Velora Slim-Disc Table Lamp (Hidden Twist-Lock + OBI / IKEA E14 Compatible)

A parametric, 100% support-free 3D-printable table lamp designed in **FreeCAD 1.1.4** pairing an **ultra-slim `11 mm` rounded pebble disc base** (`Ø 128 mm`) with a **completely hidden internal 3-start helical twist-lock hub** (`Ø 68.3 mm`) and a narrow-stem (`Ø 70.8 mm`) **Spiral Vase Mode** bellied shade (`236 mm` tall) that swells dramatically through the middle (`Ø 173.8 mm`) with two aggressive `215°` helical ribbon waves and razor-sharp `16 + 32` V-creased silk pleats (`~4.8 mm` peak-to-valley) before tapering back into a sleek `Ø 108 mm` crown. With zero outer bucket rim, the shade twists ~1/3 turn onto the internal hub and rests flush on top of the slim pebble disc.

| Assembled Front & Isometric Views | Ultra-Slim `11 mm` Pebble Base (Hidden Hub & Underside Cord Slot) |
| :---: | :---: |
| ![Velora Slim Lamp Assembly](renders/velora_assembly.png) | ![Velora Slim Base E14](renders/velora_slim_base.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `HF0.4` Brass CHT & `0.6` ObXidian)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). All projects embed exact Prusa CORE One hardware profiles (`HF0.4` CHT `F1` or non-HF `0.6` ObXidian `F0`), custom `210 °C` nozzle brush cleaning `start_gcode`, per-object guardrails, and thumbnails, and are standalone-verified.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`Velora_Shade_SlimLock_PETG_COREONE_04.3mf`](./Velora_Shade_SlimLock_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Narrow-Stem Velora Shade | **3h 41m** | **44.2 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Velora_Shade_SlimLock_PETG_COREONE_06.3mf`](./Velora_Shade_SlimLock_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Narrow-Stem Velora Shade | **5h 07m** | **65.1 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Velora_SlimBase_E14_PETG_COREONE_04.3mf`](./Velora_SlimBase_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Ultra-Slim `11 mm` E14 Base | **2h 01m** | **65.0 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, `bridge_angle = 0`, no supports |
| **[`Velora_SlimBase_E14_PETG_COREONE_06.3mf`](./Velora_SlimBase_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Ultra-Slim `11 mm` E14 Base | **1h 45m** | **75.8 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, `bridge_angle = 0`, no supports |

---

## Parts & Files

All STL and STEP files are oriented flat at `Z = 0` for immediate support-free slicing.

- **[`stl/Velora_Shade_SlimLock_VaseMode.stl`](./stl/Velora_Shade_SlimLock_VaseMode.stl)** — Watertight solid outer envelope (`156.4 × 173.8 × 236.0 mm`, `p95 = 39.5°` / `p99 = 44.4°` overhang) featuring a narrow `Ø 70.8 mm` stem, bold `215°` 2-lobe bellied middle, razor-sharp `16 + 32` V-creased pleats (`~4.8 mm` depth), and sleek `Ø 108 mm` crown for **Spiral Vase Mode**.
- **[`stl/Velora_SlimBase_E14.stl`](./stl/Velora_SlimBase_E14.stl)** — Ultra-slim `Ø 128 × 11 mm` rounded pebble disc (`34 mm` total height including internal socket tower) with hidden `Ø 68.3 mm` 3-start twist-lock hub (`0.64 mm` radial clearance, `0.66 mm` lock overlap on `0.6` wall), `Ø 29.2 mm` E14 lock-ring deck (`3.5 mm` thick), support-free `45°` underside pocket (`Ø 40 mm`), and `8.2 × 5.8 mm` rear cord slot.
- **[`cad/velora_slim_lamp.FCStd`](./cad/velora_slim_lamp.FCStd)** — Full parametric FreeCAD 1.1.4 assembly.
- **[`cad/build_velora_slim_lamp.py`](./cad/build_velora_slim_lamp.py)** — Self-contained FreeCAD Python build script.
- **`step/`** — Exact NURBS STEP exports of both parts.

---

## Compatible Zero-Wiring Hardware (CZ)

- **OBI E14 Complete Cord Set (`5585344`):** *Kompletní sada pro osvětlení E14 bílá* (`2 m` flat EU cord, inline switch, threaded `Ø 28 mm` E14 socket + locking rings) — drops straight into the `Ø 29.2 mm` base deck.
- **IKEA STRÅLA (E14):** `4 m` ready-wired cord set with EU plug, inline switch, and plastic locking ring.
- **LED Bulb:** Warm-white (`2700K`) **E14 LED bulb** (e.g., IKEA SOLHETTA E14 `250–470 lm` or OBI E14 LED, `3–6 W`).

> **Safety Note:** Use cool-running **LED bulbs only**. Do not use incandescent or halogen bulbs inside 3D-printed shades.

---

## Assembly

1. Unscrew the locking ring(s) from your OBI `5585344` or IKEA STRÅLA E14 socket.
2. Push the socket up from underneath the slim base through the `Ø 29.2 mm` hole (plug stays outside), screw the locking ring down tight onto the `Ø 46 mm` deck, and press the power cord into the rear underside channel.
3. Screw in your warm-white E14 LED bulb.
4. Drop the narrow-stem Velora shade over the hidden hub and twist **clockwise ~1/3 turn** until it locks flush onto the `11 mm` pebble disc.
