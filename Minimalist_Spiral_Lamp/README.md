# Minimalist Spiral Lamp (FreeCAD + Lara Twist-Lock + IKEA Compatible)

A parametric, modular 3D-printable table lamp designed in **FreeCAD 1.1.4** featuring a sculpted 16-flute spiral shade (with 16 lower secondary ribs fading smoothly through mid-height), a **Lara-style 3-start coarse helical twist-lock mount** (~1/3-turn screw lock built directly into both the base rim and vase-mode shade collar), and three interchangeable support-free bases—including zero-screw, zero-wiring bases tailored for **IKEA** lamp cord sets and LED bulbs.

| Front View | Isometric View | Twist-Lock Shade Collar |
| :---: | :---: | :---: |
| ![Front Assembly](renders/assembly_front.png) | ![Isometric Assembly](renders/assembly_iso.png) | ![Twist-Lock Collar](renders/shade_twistlock_collar.png) |

| IKEA STRÅLA E14 Threaded Base | 3-Start Thread Engagement (`1 mm` Grid) | Internal 45° Cutaway (Support-Free) |
| :---: | :---: | :---: |
| ![IKEA STRALA E14](renders/base_ikea_strala_top.png) | ![Thread Cross-Section](renders/twistlock_thread_section.png) | ![STRALA Cutaway](renders/base_ikea_strala_cutaway.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `HF0.4` Brass CHT & `0.6` ObXidian)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** when dragging into PrusaSlicer — do not use *Import geometry only*). Printer (`HF0.4` High Flow CHT or `0.6` standard non-HF ObXidian), filament, Spiral Vase Mode, per-object zero-infill guardrails, brim, bridge angle, and thumbnails are all embedded and verified.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`SpiralShade_VaseMode_PETG_COREONE_04.3mf`](./SpiralShade_VaseMode_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Spiral Shade | **3h 05m** | **52.2 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `0.93` flow, `240/232 °C`, `45–70%` fan, `5 mm` brim) |
| **[`SpiralShade_VaseMode_PETG_COREONE_06.3mf`](./SpiralShade_VaseMode_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Spiral Shade | **5h 07m** | **76.9 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `0.93` flow, `240/232 °C`, `45–70%` fan, `5 mm` brim) |
| **[`LampBase_IKEA_STRALA_E14_PETG_COREONE_04.3mf`](./LampBase_IKEA_STRALA_E14_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | IKEA STRÅLA E14 Base | **1h 53m** | **64.6 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, `bridge_angle = 0`, no supports |
| **[`LampBase_IKEA_STRALA_E14_PETG_COREONE_06.3mf`](./LampBase_IKEA_STRALA_E14_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | IKEA STRÅLA E14 Base | **1h 50m** | **77.7 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, `bridge_angle = 0` |
| **[`LampBase_IKEA_E27_LockRing_PETG_COREONE_04.3mf`](./LampBase_IKEA_E27_LockRing_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | IKEA E27 Base | **1h 59m** | **67.7 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, `bridge_angle = 0`, no supports |
| **[`LampBase_IKEA_E27_LockRing_PETG_COREONE_06.3mf`](./LampBase_IKEA_E27_LockRing_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | IKEA E27 Base | **1h 58m** | **83.8 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, `bridge_angle = 0` |

#### Test Print Projects — Alzament Basic PLA (Prusa CORE One `HF0.4` CHT & `0.6` ObXidian)

| Project File | Nozzle | Part | Print Time | PLA | Embedded Profile |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`SpiralShade_VaseMode_AlzamentPLA_COREONE_04.3mf`](./SpiralShade_VaseMode_AlzamentPLA_COREONE_04.3mf)** | `HF0.4` (CHT) | Spiral Shade | **2h 46m** | **61.1 g** | `Alzament Basic PLA @COREONE HF0.4`, Spiral Vase (`0.52 mm` wall, `0.96` flow, `210/205 °C`, `5 mm` brim) |
| **[`SpiralShade_VaseMode_AlzamentPLA_COREONE_06.3mf`](./SpiralShade_VaseMode_AlzamentPLA_COREONE_06.3mf)** | `0.6` (ObXidian) | Spiral Shade | **4h 05m** | **85.0 g** | `Alzament Basic PLA @COREONE 0.6` (`HF=0`), Spiral Vase (`0.72 mm` wall, `0.96` flow, `210/205 °C`, `5 mm` brim) |
| **[`LampBase_IKEA_STRALA_E14_AlzamentPLA_COREONE_04.3mf`](./LampBase_IKEA_STRALA_E14_AlzamentPLA_COREONE_04.3mf)** | `HF0.4` (CHT) | IKEA STRÅLA E14 Base | **1h 49m** | **64.0 g** | `Alzament Basic PLA @COREONE HF0.4`, `3` perimeters, `15%` gyroid, `bridge_angle = 0` |
| **[`LampBase_IKEA_STRALA_E14_AlzamentPLA_COREONE_06.3mf`](./LampBase_IKEA_STRALA_E14_AlzamentPLA_COREONE_06.3mf)** | `0.6` (ObXidian) | IKEA STRÅLA E14 Base | **1h 49m** | **77.1 g** | `Alzament Basic PLA @COREONE 0.6` (`HF=0`, `230/220 °C`), `3` perimeters, `15%` gyroid, `bridge_angle = 0` |

*(Recommended PETG: **Prusament PETG Signal White** for a warm creamy glow; dry PETG at `65 °C` for 4–6 h before printing vase mode. For **Alzament Basic PLA** on the CORE One, open the top chamber vent and use cool **LED bulbs only**.)*

---

## Parts & Files

All STL and STEP files are oriented flat at `Z = 0` for immediate slicing.

### Shades (Choose One)
- **[`stl/SpiralShade_VaseMode.stl`](./stl/SpiralShade_VaseMode.stl)** *(Recommended)* — Watertight solid outer envelope (`145.9 × 145.9 × 244.0 mm`) designed for **Spiral Vase Mode** printing with a seamless, glowing finish.
- **[`stl/SpiralShade_Hollow.stl`](./stl/SpiralShade_Hollow.stl)** — Pre-shelled `1.4 mm` wall hollow shade for standard multi-perimeter printing.

### Modular Bases (All Fit the Same Shade)
1. **[`stl/LampBase_IKEA_STRALA_E14.stl`](./stl/LampBase_IKEA_STRALA_E14.stl)** *(Recommended — Easiest IKEA Build)*
   - `Ø29.2 mm` locking-ring mount (`3.5 mm` deck) with a `Ø40 mm` support-free 45° internal cavity and `8.2 × 6.2 mm` rear cord exit channel.
   - **IKEA BOM:** **STRÅLA** cord set (E14, ready-wired with EU plug, inline switch, and plastic locking ring) + **SOLHETTA E14** or **TRÅDFRI E14** LED bulb.
2. **[`stl/LampBase_IKEA_E27_LockRing.stl`](./stl/LampBase_IKEA_E27_LockRing.stl)**
   - `Ø40.6 mm` locking-ring mount (`3.5 mm` deck) with a `Ø50 mm` support-free 45° internal cavity and `8.2 × 6.2 mm` rear channel (fits braided textile cords).
   - **IKEA BOM:** **HEMMA** or **SEKOND** E27 cord set + **SOLHETTA E27** or **TRÅDFRI E27** LED bulb.
3. **[`stl/LampBase.stl`](./stl/LampBase.stl)** *(Generic Smooth E27 Clamp)*
   - `Ø40.5 mm` split-clamp socket cup with 45°-gusseted M3/zip-tie clamping ears and rear cable slot for smooth hardware-store E27 sockets.

### Parametric CAD
- **[`cad/minimalist_spiral_lamp.FCStd`](./cad/minimalist_spiral_lamp.FCStd)** — Full FreeCAD assembly with documented `Params` spreadsheet, all three bases, and both shades.
- **[`cad/build_spiral_lamp.py`](./cad/build_spiral_lamp.py)** — Self-contained FreeCAD Python script to regenerate all solids, STLs, and STEPs with custom dimensions.
- **`step/`** — Exact NURBS STEP exports of every part.

---

## Print Settings

| Part | Orientation | Supports | Recommended Material & Settings |
| :--- | :--- | :--- | :--- |
| **Spiral Shade (Vase Mode)** | Upright (`Z = 0` collar on bed) | None | White / natural PLA or translucent PETG; **Spiral Vase Mode**, `0` bottom layers, `0` top layers, `0.6–0.8 mm` extrusion width (works great with a `0.4 mm` or `0.6 mm` nozzle). |
| **Spiral Shade (Hollow)** | Upright | None | `0.20 mm` layers, `2` perimeters, `0%` infill, `0` top/bottom layers. |
| **IKEA / Generic Bases** | Upright (`Z = 0` flat on bed) | **None** | **PETG** (recommended near bulb socket) or PLA (LED bulbs only), `0.20 mm` layers, `3` perimeters, `15%` gyroid infill. Optional: enable **Fuzzy Skin** on outer walls for a ceramic matte texture. |

> **Safety Note:** Use cool-running **LED bulbs only** (e.g., IKEA SOLHETTA or TRÅDFRI). Do not use incandescent or halogen bulbs inside 3D-printed shades.

---

## Assembly (IKEA Lock-Ring Bases)

1. Unscrew the plastic locking ring from your IKEA STRÅLA (E14) or HEMMA/SEKOND (E27) socket.
2. Push the socket up from underneath the base through the central hole until its lower flange seats against the deck.
3. Screw IKEA's locking ring down from above to clamp the socket solidly onto the `3.5 mm` deck, then tuck the power cord into the rear underside exit channel.
4. Screw in your IKEA LED bulb, set the spiral shade into the base rim, and twist **clockwise ~1/3 turn** to lock the 3-start helical twist-lock threads solidly into the base.
