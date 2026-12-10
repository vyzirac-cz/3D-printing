# Velora Slim-Disc Table Lamp (Hidden Bayonet Click-Lock + OBI / IKEA E14)

A parametric, 100% support-free 3D-printable table lamp designed in **FreeCAD 1.1.4** pairing an **ultra-slim `11 mm` rounded pebble disc base** (`Ø 128 mm`) with a **completely hidden 3-lug bayonet click-lock hub** and a **1-piece thin-walled (`0.72 mm`) sculptural shade** (`172.5 × 177.8 × 224.0 mm`). Three organically varying `202°` sweeping wings (asymmetrically modulated so no two bulges are identical) wrapped in **54 tightly packed sharp pleats** (`+27/18` nested steps) whose depth graduates smoothly from the center spine of each wave and mid-height down into the valleys and rims rise straight from the narrow `Ø 70.8 mm` stem to a wide `Ø 140 mm` crown. Because the bayonet click-lock is built flat inside the shade's bottom rim, **zero lock is visible from outside**. Drop the shade onto the base, twist clockwise ~28°, and feel it **click** past the radial detent against the hard stop.

| Assembled Front & Isometric Views (Zero Visible Lock) | Hidden 3-Lug Bayonet Click-Lock Hub & Shade Bottom Ring |
| :---: | :---: |
| ![Velora Click-Lock Assembly](renders/velora_assembly.png) | ![Velora Bayonet Click-Lock Base and Shade Ring](renders/velora_slim_base.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `HF0.4` Brass CHT & `0.6` ObXidian)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). All projects embed exact Prusa CORE One hardware profiles (`HF0.4` CHT `F1` or non-HF `0.6` ObXidian `F0`), custom `210 °C` nozzle brush cleaning `start_gcode`, per-object guardrails, and thumbnails, and are standalone-verified.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`Velora_Shade_ClickLock_PETG_COREONE_06.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_06.3mf)** *(Recommended)* | `0.6` (ObXidian) | 1-Piece Click-Lock Velora Shade | **5h 40m** | **71.4 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), single `0.72 mm` glowing wall (`0.68 mm` width, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `seam = rear`, no brim, no supports) |
| **[`Velora_Shade_ClickLock_PETG_COREONE_04.3mf`](./Velora_Shade_ClickLock_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | 1-Piece Click-Lock Velora Shade | **8h 00m** | **70.5 g** | `0.20mm BALANCED`, `0.72 mm` shell (`0.46 mm` width, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `seam = rear`, no brim, no supports) |
| **[`Velora_SlimBase_E14_PETG_COREONE_06.3mf`](./Velora_SlimBase_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Ultra-Slim `11 mm` Bayonet E14 Base | **1h 43m** | **72.9 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, `bridge_angle = 0`, no supports |
| **[`Velora_SlimBase_E14_PETG_COREONE_04.3mf`](./Velora_SlimBase_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Ultra-Slim `11 mm` Bayonet E14 Base | **1h 57m** | **62.7 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, `bridge_angle = 0`, no supports |

---

## Parts & Files

All STL and STEP files are oriented flat at `Z = 0` for immediate support-free slicing.

- **[`stl/Velora_Shade_ClickLock.stl`](./stl/Velora_Shade_ClickLock.stl)** — Watertight 1-piece hollow Velora shade (`172.5 × 177.8 × 224.0 mm`) with `0.72 mm` glowing single wall, narrow `Ø 70.8 mm` stem → 3 asymmetrically varying `202°` sweeping wings wrapped in **54 tightly packed sharp pleats** (`+27/18` nested steps) graduating smoothly from the wave center and mid-height → wide `Ø 140 mm` crown, and 3 integrated flat-bottom bayonet locking tabs (`2.2 mm` thick, zero overhangs, zero brim).
- **[`stl/Velora_SlimBase_E14.stl`](./stl/Velora_SlimBase_E14.stl)** — Ultra-slim `Ø 128 × 11 mm` rounded pebble disc (`34 mm` total height including internal E14 socket tower) with hidden `6.4 mm` 3-lug bayonet click-lock hub (drop-in cutouts, `45°`-beveled locking roofs, radial click-detent bumps, hard end-stops; mathematically verified `0.000 mm³` drop-in & locked interference), `Ø 29.2 mm` E14 lock-ring deck, support-free `45°` underside cavity (`Ø 40 mm`), and `8.2 × 5.8 mm` rear cord slot.
- **[`cad/velora_slim_lamp.FCStd`](./cad/velora_slim_lamp.FCStd)** — Full parametric FreeCAD 1.1.4 assembly (shown locked flush on the disc).
- **[`cad/build_velora_slim_lamp.py`](./cad/build_velora_slim_lamp.py)** — Self-contained FreeCAD Python build script with automated drop-in, locked, and pull-up engagement checks.
- **`step/`** — Exact NURBS STEP exports of both parts.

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
4. Drop the Velora shade onto the slim pebble disc aligning the 3 bottom tabs with the 3 cutouts, and twist **clockwise ~28°** until it **clicks** solidly against the stop — zero lock visible from outside.
