# Minimalist Spiral Lamp — Modular Twist-Lock Collection (FreeCAD + IKEA Compatible)

A parametric, modular 3D-printable table lamp collection designed in **FreeCAD 1.1.4** featuring **6 interchangeable Spiral Vase Mode shades** that all share the exact same **Lara-style 3-start coarse helical twist-lock collar** (~1/3-turn screw lock) so you can print one base and swap shades in seconds. Includes three support-free bases—including zero-screw, zero-wiring bases tailored for **IKEA** / **OBI** lamp cord sets and LED bulbs.

![Modular 6-Shade Collection Lineup](renders/shade_collection_lineup.png)

*Left to right: **01 SpiralShade** · **02 RibbonWave** · **03 BrisaWave** · **04 LaminaBloom** · **05 TorsionTwist** · **06 VeloraWave***

### Interchangeable Shade Gallery

| 02 RibbonWave (Twisted Silk Pillows) | 03 BrisaWave (Wind-Swept S-Waves) |
| :---: | :---: |
| ![Shade 02 RibbonWave](renders/shade_02_ribbonwave.png) | ![Shade 03 BrisaWave](renders/shade_03_brisawave.png) |

| 04 LaminaBloom (10-Petal Botanical Bud) | 05 TorsionTwist (115° Architectural Flutes) |
| :---: | :---: |
| ![Shade 04 LaminaBloom](renders/shade_04_laminabloom.png) | ![Shade 05 TorsionTwist](renders/shade_05_torsiontwist.png) |

| 06 VeloraWave (360° Helical Goblet) | 01 SpiralShade Front | Twist-Lock Shade Collar |
| :---: | :---: | :---: |
| ![Shade 06 VeloraWave](renders/shade_06_velorawave.png) | ![Front Assembly](renders/assembly_front.png) | ![Twist-Lock Collar](renders/shade_twistlock_collar.png) |

| IKEA STRÅLA E14 Threaded Base | 3-Start Thread Engagement (`1 mm` Grid) | Internal 45° Cutaway (Support-Free) |
| :---: | :---: | :---: |
| ![IKEA STRALA E14](renders/base_ikea_strala_top.png) | ![Thread Cross-Section](renders/twistlock_thread_section.png) | ![STRALA Cutaway](renders/base_ikea_strala_cutaway.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `HF0.4` Brass CHT & `0.6` ObXidian)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** when dragging into PrusaSlicer — do not use *Import geometry only*). Printer (`HF0.4` High Flow CHT or `0.6` standard non-HF ObXidian), filament, custom `210 °C` nozzle brush cleaning `start_gcode`, calibrated zero-buildup / zero-bowstring Spiral Vase Mode settings (`240/236 °C`, `0.94` flow, `20–30%` fan, slow concave-flute speed), per-object zero-infill guardrails, brim, bridge angle, and thumbnails are all embedded and standalone-verified.

| Project File | Nozzle | Part | Print Time | PETG | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`SpiralShade_VaseMode_PETG_COREONE_04.3mf`](./SpiralShade_VaseMode_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | 01 SpiralShade | **4h 16m** | **52.8 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`SpiralShade_VaseMode_PETG_COREONE_06.3mf`](./SpiralShade_VaseMode_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | 01 SpiralShade | **5h 31m** | **77.7 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_02_RibbonWave_PETG_COREONE_04.3mf`](./Shade_02_RibbonWave_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | 02 RibbonWave | **3h 25m** | **42.4 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_02_RibbonWave_PETG_COREONE_06.3mf`](./Shade_02_RibbonWave_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | 02 RibbonWave | **4h 37m** | **62.5 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_03_BrisaWave_PETG_COREONE_04.3mf`](./Shade_03_BrisaWave_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | 03 BrisaWave | **3h 37m** | **46.6 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_03_BrisaWave_PETG_COREONE_06.3mf`](./Shade_03_BrisaWave_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | 03 BrisaWave | **4h 57m** | **68.6 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_04_LaminaBloom_PETG_COREONE_04.3mf`](./Shade_04_LaminaBloom_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | 04 LaminaBloom | **3h 52m** | **49.3 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_04_LaminaBloom_PETG_COREONE_06.3mf`](./Shade_04_LaminaBloom_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | 04 LaminaBloom | **5h 09m** | **72.6 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_05_TorsionTwist_PETG_COREONE_04.3mf`](./Shade_05_TorsionTwist_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | 05 TorsionTwist | **3h 50m** | **49.3 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_05_TorsionTwist_PETG_COREONE_06.3mf`](./Shade_05_TorsionTwist_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | 05 TorsionTwist | **5h 06m** | **72.6 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_06_VeloraWave_PETG_COREONE_04.3mf`](./Shade_06_VeloraWave_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | 06 VeloraWave | **3h 56m** | **48.4 g** | `0.20mm BALANCED`, Spiral Vase (`0.46 mm` wall, `40 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
| **[`Shade_06_VeloraWave_PETG_COREONE_06.3mf`](./Shade_06_VeloraWave_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | 06 VeloraWave | **5h 13m** | **71.3 g** | `0.20mm STRUCTURAL @COREONE 0.6` (`HF=0`), Spiral Vase (`0.66 mm` wall, `30 mm/s`, `0.94` flow, `240/236 °C`, `20–30%` fan, `5 mm` brim) |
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

### Shades (All Share the Exact 3-Start Lara Twist-Lock Collar)
- **[`stl/SpiralShade_VaseMode.stl`](./stl/SpiralShade_VaseMode.stl)** — **01 SpiralShade** (`145.9 × 145.9 × 244.0 mm`): sculpted 16-flute spiral shade with 16 fading lower secondary ribs (Spiral Vase Mode).
- **[`stl/Shade_02_RibbonWave_VaseMode.stl`](./stl/Shade_02_RibbonWave_VaseMode.stl)** — **02 RibbonWave** (`153.7 × 152.8 × 218.0 mm`): bold 3-lobe diagonal pillowy ribbons spiraling `195°` upward with 27 smooth flowing silk striations (Spiral Vase Mode).
- **[`stl/Shade_03_BrisaWave_VaseMode.stl`](./stl/Shade_03_BrisaWave_VaseMode.stl)** — **03 BrisaWave** (`150.2 × 152.9 × 232.0 mm`): soft billowing 5-lobe wind-swept S-waves with gentle horizontal breathing undulations (`<= 39.2°` max overhang, Spiral Vase Mode).
- **[`stl/Shade_04_LaminaBloom_VaseMode.stl`](./stl/Shade_04_LaminaBloom_VaseMode.stl)** — **04 LaminaBloom** (`155.6 × 160.4 × 224.0 mm`): sculptural botanical tulip/lotus silhouette with 10 overlapping folded petal pleats opening to a scalloped crown (`<= 38.1°` max overhang, Spiral Vase Mode).
- **[`stl/Shade_05_TorsionTwist_VaseMode.stl`](./stl/Shade_05_TorsionTwist_VaseMode.stl)** — **05 TorsionTwist** (`150.7 × 153.1 × 238.0 mm`): dynamic `115°` twisted architectural trilobe wrapped in 30 crisp vertical micro-flutes (`<= 38.3°` max overhang, Spiral Vase Mode).
- **[`stl/Shade_06_VeloraWave_VaseMode.stl`](./stl/Shade_06_VeloraWave_VaseMode.stl)** — **06 VeloraWave** (`166.8 × 174.0 × 240.0 mm`): *Velora*-inspired sculptural flaring goblet with a dramatic `360°` sweeping helical S-wave and multi-scale silk striations (`<= 43.5°` max overhang, Spiral Vase Mode).
- **[`stl/SpiralShade_Hollow.stl`](./stl/SpiralShade_Hollow.stl)** — Pre-shelled `1.4 mm` wall hollow version of 01 SpiralShade for standard multi-perimeter printing.

### Modular Bases (All Fit Every Shade Above)
1. **[`stl/LampBase_IKEA_STRALA_E14.stl`](./stl/LampBase_IKEA_STRALA_E14.stl)** *(Recommended — Easiest IKEA Build)*
   - `Ø29.2 mm` locking-ring mount (`3.5 mm` deck) with a `Ø40 mm` support-free 45° internal cavity and `8.2 × 6.2 mm` rear cord exit channel.
   - **IKEA BOM:** **STRÅLA** cord set (E14, ready-wired with EU plug, inline switch, and plastic locking ring) + **SOLHETTA E14** or **TRÅDFRI E14** LED bulb.
2. **[`stl/LampBase_IKEA_E27_LockRing.stl`](./stl/LampBase_IKEA_E27_LockRing.stl)**
   - `Ø40.6 mm` locking-ring mount (`3.5 mm` deck) with a `Ø50 mm` support-free 45° internal cavity and `8.2 × 6.2 mm` rear channel (fits braided textile cords).
   - **IKEA BOM:** **HEMMA** or **SEKOND** E27 cord set + **SOLHETTA E27** or **TRÅDFRI E27** LED bulb.
3. **[`stl/LampBase.stl`](./stl/LampBase.stl)** *(Generic Smooth E27 Clamp)*
   - `Ø40.5 mm` split-clamp socket cup with 45°-gusseted M3/zip-tie clamping ears and rear cable slot for smooth hardware-store E27 sockets.

### Parametric CAD
- **[`cad/minimalist_spiral_lamp.FCStd`](./cad/minimalist_spiral_lamp.FCStd)** — Base + 01 SpiralShade FreeCAD assembly with documented `Params` spreadsheet.
- **[`cad/build_spiral_lamp.py`](./cad/build_spiral_lamp.py)** — Self-contained FreeCAD Python script for all 3 bases and 01 SpiralShade.
- **[`cad/shade_collection.FCStd`](./cad/shade_collection.FCStd)** — Full FreeCAD collection document for Shades 02–05 (`RibbonWave`, `BrisaWave`, `LaminaBloom`, `TorsionTwist`).
- **[`cad/build_shade_collection.py`](./cad/build_shade_collection.py)** — Self-contained FreeCAD Python script regenerating Shades 02–05 with the exact shared 3-start Lara twist-lock collar.
- **`step/`** — Exact NURBS STEP exports of every base and shade.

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
