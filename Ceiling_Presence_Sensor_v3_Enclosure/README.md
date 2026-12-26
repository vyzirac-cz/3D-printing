# Ceiling Presence + Air Quality Sensor v3.2 Enclosure (0° Flat + 20° Tilt20 Eyeball)

Parametric FreeCAD enclosure matched 1:1 to `vyzirac-cz/ceiling-presence-sensor` branch **`feat/v3-llmcad-redesign` (`v3.2`, Ø 49.8 mm single-sided Economic PCBA)**.

![v3.1/v3.2 Flat 0° Enclosure Preview](renders/v3_enclosure_preview.png)

## 20° Spherical Eyeball Variant (`Tilt20`, "20° Balón")
Drop-in angled eyeball replacing `Front_Bezel_v3` while reusing the exact same **`Ceiling_Body_v3`** (`Ø 70 mm` SDK cutout + **Bohemia-Design `45 mm` `PR4540`** torsion springs + `M3 × 30 mm` pivot bolts). Ideal for corner-mounted rooms (e.g., Hrabová `Pokoj 104/105`, `3.47 × 4.01 m`, `H = 2.50 m`): boosts `1.0 m` coverage from **`60.6%` Radar / `25.1%` PIR (`0°`)** to **`100.0%` Radar / `61.8%` PIR (`20°`)**.

![v3.2 Tilt20 Preview](renders/v3_tilt20_preview.png)
![v3.2 Tilt20 Cross-Section & Room Coverage](renders/v3_tilt20_cross_section.png)

- **True Ball-and-Socket Geometry:** `R_ball = 25.55 mm` inside `R_socket = 25.75 mm` (`0.20 mm` radial clearance), `2×` positive snap-fit detents, anti-rotation key, `24.5° / 21.4°` max overhangs (**zero supports**).
- **RF & FOV Clearances (FreeCAD OCCT):** Clocked `+107.5°` (strictly perpendicular to `PR4540` steel springs at `17.5° / 197.5°`), giving **`U3` Wi-Fi antenna → steel springs = `17.08 mm`** (`≥ 15.0 mm` Espressif spec), **`0.00%` PIR shadowing**, **`0.00%` Radar shadowing**, **`0.01%` Lux shadowing**, and **`0.00 mm³` spring metal in sensor beams**.
- **Zero-Interference Verified:** **`0.000000 mm³` GRAND TOTAL CLASH** across all 11 real-STEP OCCT checks (`85`-solid `board.step` + `HLK-LD2410C-P` + locked `Ceiling_Body_v3` + `PR4540` springs + `Ø 70 mm` SDK).

## Key Features (Shared `0°` & `20°`)
- **3-Point `M2.5` PCB Mounting:** Blind self-tapping standoff bosses (`OD 4.5 mm`, pilot `Ø 2.2 mm`) aligned to `v3.2` mounting holes `MH1 (-8.50, +18.90)`, `MH2 (+8.50, -18.80)`, and `MH3 (+17.90, -11.10)`. Use `3× M2.5 × 6 mm` screws.
- **Stepped Hot / Cold Thermal Split:** Main PETG baffle wall (`X = -8.75..-7.65 mm`) leaves `1.65 mm` clearance over `F.Cu` passives across the routing bridge while two raised bare-FR4 tongues seal directly into the dual milled PCB thermal slots:
  - **Cold sensor chamber:** `U4` PIR (`EKMC1601111`), `U6` Lux (`VEML6030`), `U7` CO₂ (`SCD40-D-R2`, firmware `0x241D = 2.50 °C` offset), `U8` VOC/NOx (`SGP41-D-R4`) with dedicated room-facing convection slots.
  - **Warm MCU/Power chamber:** `U3` (`ESP32-C6-MINI-1` with free-air East antenna notch), `0`-via `U1` (`LMR16006X` buck), `L1`, `U2`/`U9` LDOs, `Q1`/`Q2`, `J3` USB-C (with internal overhang relief pocket), `J1` Degson — includes rear barrel exhaust vents so heat rises directly into the ceiling cavity.
- **Integrated Snap-Fit `HLK-LD2410C-P` Retention:** Three corner Z-rest pads (`min_gap = 0.150 mm`) plus right-side and `+Y` anti-pullout snap posts hold the plugged-in **`22.0 × 16.0 mm`** radar module (`U5` rotated `180°` at `(+3.70, -8.90)`, extending `+Y` over `x = [-7.30, +14.70], y = [-10.40, +5.60]`) without covering the 24 GHz patch antennas or requiring a separate clip piece.
- **Zero-Interference Verified (FreeCAD OCCT):** **`0.000000 mm³` GRAND TOTAL CLASH** against the real exported **85-solid `deliverables/board.step`**, plugged-in `HLK-LD2410C-P`, and locked `Ceiling_Body_v3` (`+17.5°` smooth revolved bayonet L-slots).
- **Standard Ceiling Mount:** Ø 90 mm trim ring for Ø 70 mm SDK cutouts using **Bohemia-Design `45 mm` (`PR4540`, `p-10298`, `45×24×19 mm`)** OR **`70 mm` (`PR7050`, `p-10299`, `70×25×20 mm`)** steel torsion springs — **both share the exact same `Ø 10 mm` center bore** and mount into the `21.0 mm` double-ear saddles on `Ceiling_Body_v3` using `2× Spring_Bushing_v3` (`Ø 9.4 × 20.4 mm` PETG sleeve) + `M3 × 30 mm` screws & nuts.

![PR4540 / PR7050 Spring Mounting Detail](renders/v3_spring_mounting_detail.png)

## Ready-to-Print `.3mf` Projects
Open in PrusaSlicer via **File → Open Project (`Ctrl+O`)**:

| File | Printer / Nozzle | Material | Time | Weight | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian | `Prusament PETG @COREONE 0.6` | `1h 14m 25s` | `38.11 g` | `0°` flat: 4 parts (`Front_Bezel_v3` + `Ceiling_Body_v3` + `2× Spring_Bushing_v3`), 0 supports, `210 °C` brush wipe |
| [Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian | `Prusament PETG @COREONE 0.6` | `1h 18m 5s` | `39.71 g` | `20°` Tilt20: 5 parts (`Front_Bezel_v3_Tilt20_Ring` + `Tilt20_PCB_Cradle_v3` + `Ceiling_Body_v3` + `2× Spring_Bushing_v3`), 0 supports, `210 °C` brush wipe |

## Parts & Files
- **0° Flat STL:** [Front_Bezel_v3.stl](stl/Front_Bezel_v3.stl) · [Ceiling_Body_v3.stl](stl/Ceiling_Body_v3.stl) · [Spring_Bushing_v3.stl](stl/Spring_Bushing_v3.stl)
- **0° Flat STEP:** [Front_Bezel_v3.step](step/Front_Bezel_v3.step) · [Ceiling_Body_v3.step](step/Ceiling_Body_v3.step) · [Spring_Bushing_v3.step](step/Spring_Bushing_v3.step)
- **0° Flat CAD:** [build_v3_enclosure.py](cad/build_v3_enclosure.py) · [ceiling_enclosure_v3.FCStd](cad/ceiling_enclosure_v3.FCStd)
- **20° Tilt20 STL:** [Front_Bezel_v3_Tilt20_Ring.stl](stl/Front_Bezel_v3_Tilt20_Ring.stl) · [Tilt20_PCB_Cradle_v3.stl](stl/Tilt20_PCB_Cradle_v3.stl)
- **20° Tilt20 STEP:** [Front_Bezel_v3_Tilt20_Ring.step](step/Front_Bezel_v3_Tilt20_Ring.step) · [Tilt20_PCB_Cradle_v3.step](step/Tilt20_PCB_Cradle_v3.step)
- **20° Tilt20 CAD:** [build_v3_tilt20.py](cad/build_v3_tilt20.py) · [ceiling_enclosure_v3_tilt20.FCStd](cad/ceiling_enclosure_v3_tilt20.FCStd)
