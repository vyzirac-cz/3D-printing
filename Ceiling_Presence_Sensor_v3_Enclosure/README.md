# Ceiling Presence + Air Quality Sensor v4.1 Enclosure (`0°` Flat + `20°` Tilt20, `1× PR4540` U-Bridge)

Parametric FreeCAD enclosure matched 1:1 to `vyzirac-cz/ceiling-presence-sensor` branch **`feat/v4.1` (`v4.1`, Ø 49.8 mm single-sided Economic PCBA, 287-solid `board.step`)**, upgraded with a local **`0.60 mm` recessed PETG radome window**, a **`14.0 × 14.0 mm` cold-zone `SCD40/SCD41` cradle**, and **`Phoenix Contact MC 1,5/ 4-ST-3,5` (`1840382`)** plug clearance.

![0° vs 20° Variants](renders/v3_studio_variants_0_vs_20.png)

> **PDF Montážní návod (4× A4, studiové 50% řezy & šroubky):** [Assembly_Guide_v3.pdf](Assembly_Guide_v3.pdf) *(Str. 1: `0°` vs `20°` & BOM · Str. 2: `20° Tilt20` & `3× M2.5×6` · Str. 3: `1× PR4540` & `M5` · Str. 4: tepelné dělení & pokrytí)*

## `v4.1` Enclosure Upgrades
- **`0.60 mm` Recessed 24 GHz Radome Window:** Local thin window over the `HLK-LD2410C` patch array (`X = [-4.4, +12.0] mm`, `Y = [-7.8, +4.6] mm`, `Z = [0.60..1.30] mm`) cuts 2-way `24.125 GHz` PETG attenuation from **`2.00 dB → 0.72 dB`** (verified by `openEMS` 3D FDTD sweep).
- **Decoupled Cold-Zone `SCD40/SCD41` PETG Cradle:** Open-corner L-stop retention cradle (`14.0 × 14.0 mm` clearance, `Z = 1.25..4.65 mm`, `0.6 mm` airflow standoffs over 3 pill vents) lets you wire the purple/blue AliExpress CO₂ breakout off-PCB via 4 flexible leads to `J2` (`GND-3V3-SCL-SDA`) for near-zero PCB self-heating — while leaving `Z > 5.0 mm` open for direct `J2` header mounting!
- **Boss Clearance Fix (`2.25 → 2.05 mm` radius):** Eliminated the `0.058 mm³` brush against 3 bottom 0603 resistors near `MH1`/`MH2` while preserving solid `0.95 mm` PETG wall around the `Ø 2.2 mm` M2.5 self-tapping pilot bore.
- **`Phoenix Contact MC 1,5/ 4-ST-3,5` (`1840382`) Plug Support:** Mates 1:1 to `J1` (`MCV 1,5/ 4-G-3,5` / `15EDGVC-3.5-04P`), smaller profile than `TFMC 1,5`, certified for `2× 0.5 mm²` solid Loxone Tree wires under one screw (no WAGO), saves `~150 Kč/pc`.

## Real One-Piece `1× PR4540` Ceiling Mount (`Ø 70 mm` SDK)
![PR4540 Studio Manual](renders/v3_studio_pr4540_manual.png)
`Ceiling_Body_v3` accepts the **real, unmodified one-piece galvanized steel U-bridge** [**Bohemia-Design `PR4540` (`45 × 24 × 19 mm`, `p-10298`, `24.90 Kč`)**](https://www.bohemia-design.com/p-10298/pruzina-pro-uchyceni-svitidla-do-sadrokartonu-45-mm) — **no spring disassembly and no extra PETG bushings required!**
- **Single-screw mounting:** `Ø 9.5 × 0.9 mm` centering boss drops into `PR4540`'s `Ø 10.0 mm` center hole; clamped rock-solid by **`1× M5 × 12 mm` screw + `M5 DIN 9021 Ø 15 mm` wide fender washer** into a recessed `M5` hex nut pocket (with `0.25 mm` sacrificial bridge film).
- **Offset bridge clears `MC 1,5/ 4-ST-3,5` plug:** Bridge runs East–West (`0.0°`) offset **`-3.2 mm` South**, leaving 100% open sky above `J1` + full `14.8 × 11.1 × 22.5 mm` mating plug (`0.000000 mm³` clash on BOTH `0°` and `20° Tilt20`!).
- **Cutout fit & depth:** `PR4540` coils fit inside **`Ø 68.3 mm < Ø 70 mm` SDK cutout**; `~27 mm` arm overlap per side on `12.5 mm` SDK; **`55.2 mm` resting depth** (`~76 mm` insertion clearance); effortless straight-down service pull-out.
- **Zero-Interference & RF Verified (FreeCAD OCCT, real 287-solid `v4.1` `board.step` + `MC 1,5` + `3× M2.5` screws):**
  - **`0°` flat:** `GRAND TOTAL CLASH = 0.000000 mm³` (10/10 checks), `U3` Wi-Fi antenna → `PR4540` steel = **`22.40 mm`** (`≥ 15.0 mm`).
  - **`20° Tilt20`:** `GRAND TOTAL CLASH = 0.000000 mm³` (16/16 checks), `U3` Wi-Fi antenna → `PR4540` steel = **`15.28 mm`** (`≥ 15.0 mm`), `0.00%` PIR / `0.00%` Radar / `0.01%` Lux shadowing.
- **Zero-Wobble Mechanical `20°` Snap-Lock ("CVAK!"):** `1×` rigid `180°` (`-X`) catch ledge physically blocks the eyeball from tilting back toward `0°` (mathematically verified: `0.25 mm³ @ 15°`, **`4.64 mm³ @ 10° / 5° / 0°`**), while `2×` `±90°` **slotted cantilevered PETG snap-hooks** (`9 mm` flexing tongues) lock the `+X` rim down from above!

## 20° Spherical Eyeball Variant (`Tilt20`, "20° Balón")
Drop-in angled eyeball replacing `Front_Bezel_v3` while reusing the exact same **`Ceiling_Body_v3`**. Ideal for corner-mounted rooms (Hrabová `Pokoj 104/105`, `3.47 × 4.01 m`, `H = 2.50 m`): boosts `1.0 m` coverage from **`60.6%` Radar / `25.1%` PIR (`0°`)** to **`100.0%` Radar / `61.8%` PIR (`20°`)**.

![v3.2 Tilt20 Studio Manual](renders/v3_studio_tilt20_manual.png)
![v3.2 Tilt20 Cross-Section & Room Coverage](renders/v3_tilt20_cross_section.png)

## Key Features (Shared `0°` & `20°`)
- **3-Point `M2.5` PCB Mounting:** Blind self-tapping standoff bosses (`OD 4.1 mm`, pilot `Ø 2.2 mm`, `0.95 mm` PETG wall) aligned to `v4.1` mounting holes `MH1 (-8.50, +18.90)`, `MH2 (+8.50, -18.80)`, and `MH3 (+17.90, -11.10)`. Use `3× M2.5 × 6 mm` screws.
- **Stepped Hot / Cold Thermal Split:** Main PETG baffle wall (`X = -8.75..-7.65 mm`) leaves `1.65 mm` clearance over `F.Cu` passives across the routing bridge while two raised bare-FR4 tongues seal directly into the dual milled PCB thermal slots:
  - **Cold sensor chamber:** `U4` PIR (`EKMC1601111`), `U6` Lux (`VEML6030`), `SW1` `BOOT` (`0 mW`), and the **`14.0 × 14.0 mm` PETG `SCD40/SCD41` cradle** (wired to `J2`).
  - **Warm MCU/Power chamber:** `U3` (`ESP32-C6-WROOM-1-N8` with free-air East antenna notch), `0`-via `U1` (`LMR16006X` buck), `L1`, `L2` Pi-filter, relocated `U2` (`AP7361C-33E-13` w/ 3 GND thermal vias), `Q1`–`Q4`, `J3` USB-C relief pocket, `J1` `MCV 1,5/ 4-G-3,5` (cable exits free side beside the `24 mm` `PR4540` bridge).
- **Integrated Snap-Fit `HLK-LD2410C-P` Retention:** Corner Z-rest pads (`min_gap = 0.150 mm`) + right-side and `+Y` anti-pullout snap posts hold the plugged-in **`22.0 × 16.0 mm`** radar module (`U5` rotated `180°` at `(+3.70, -8.90)`).

## Ready-to-Print `.3mf` Projects
Open in PrusaSlicer via **File → Open Project (`Ctrl+O`)**:

| File | Printer / Nozzle | Material | Time | Weight | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian (`nozzle_high_flow = 0`) | `Prusament PETG @COREONE 0.6` | `1h 26m 15s` | `38.65 g` | `0°` flat: 2 parts (`Front_Bezel_v3` + `Ceiling_Body_v3`), 0 supports, `210 °C` brush wipe |
| [Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian (`nozzle_high_flow = 0`) | `Prusament PETG @COREONE 0.6` | `1h 30m 34s` | `40.18 g` | `20°` Tilt20: 3 parts (`Front_Bezel_v3_Tilt20_Ring` + `Tilt20_PCB_Cradle_v3` + `Ceiling_Body_v3`), 0 supports, `210 °C` brush wipe |

## Parts & Files
- **Assembly PDF:** [Assembly_Guide_v3.pdf](Assembly_Guide_v3.pdf)
- **0° Flat STL:** [Front_Bezel_v3.stl](stl/Front_Bezel_v3.stl) · [Ceiling_Body_v3.stl](stl/Ceiling_Body_v3.stl)
- **0° Flat STEP:** [Front_Bezel_v3.step](step/Front_Bezel_v3.step) · [Ceiling_Body_v3.step](step/Ceiling_Body_v3.step)
- **0° Flat CAD:** [build_v3_enclosure.py](cad/build_v3_enclosure.py) · [ceiling_enclosure_v3.FCStd](cad/ceiling_enclosure_v3.FCStd)
- **20° Tilt20 STL:** [Front_Bezel_v3_Tilt20_Ring.stl](stl/Front_Bezel_v3_Tilt20_Ring.stl) · [Tilt20_PCB_Cradle_v3.stl](stl/Tilt20_PCB_Cradle_v3.stl)
- **20° Tilt20 STEP:** [Front_Bezel_v3_Tilt20_Ring.step](step/Front_Bezel_v3_Tilt20_Ring.step) · [Tilt20_PCB_Cradle_v3.step](step/Tilt20_PCB_Cradle_v3.step)
- **20° Tilt20 CAD:** [build_v3_tilt20.py](cad/build_v3_tilt20.py) · [ceiling_enclosure_v3_tilt20.FCStd](cad/ceiling_enclosure_v3_tilt20.FCStd)
