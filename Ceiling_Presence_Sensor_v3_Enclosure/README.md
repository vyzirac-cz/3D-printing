# Ceiling Presence + Air Quality Sensor v3.2 Enclosure (`0°` Flat + `20°` Tilt20, `1× PR4540` U-Bridge)

Parametric FreeCAD enclosure matched 1:1 to `vyzirac-cz/ceiling-presence-sensor` branch **`feat/v3-llmcad-redesign` (`v3.2`, Ø 49.8 mm single-sided Economic PCBA)**.

![0° vs 20° Variants](renders/v3_studio_variants_0_vs_20.png)

> **PDF Montážní návod (4× A4, studiové 50% řezy & šroubky):** [Assembly_Guide_v3.pdf](Assembly_Guide_v3.pdf) *(Str. 1: `0°` vs `20°` & BOM · Str. 2: `20° Tilt20` & `3× M2.5×6` · Str. 3: `1× PR4540` & `M5` · Str. 4: tepelné dělení & pokrytí)*

## Real One-Piece `1× PR4540` Ceiling Mount (`Ø 70 mm` SDK)
![PR4540 Studio Manual](renders/v3_studio_pr4540_manual.png)
`Ceiling_Body_v3` accepts the **real, unmodified one-piece galvanized steel U-bridge** [**Bohemia-Design `PR4540` (`45 × 24 × 19 mm`, `p-10298`, `24.90 Kč`)**](https://www.bohemia-design.com/p-10298/pruzina-pro-uchyceni-svitidla-do-sadrokartonu-45-mm) — **no spring disassembly and no extra PETG bushings required!**
- **Single-screw mounting:** `Ø 9.5 × 0.9 mm` centering boss drops into `PR4540`'s `Ø 10.0 mm` center hole; clamped rock-solid by **`1× M5 × 12 mm` screw + `M5 DIN 9021 Ø 15 mm` wide fender washer** into a recessed `M5` hex nut pocket (with `0.25 mm` sacrificial bridge film).
- **Offset bridge clears `TFMC 1,5/4-ST-3,5` plug:** Bridge runs East–West (`0.0°`) offset **`-3.2 mm` South**, leaving 100% open sky above `J1` + full `15.4 × 15.7 × 26 mm` mating plug (`0.000000 mm³` clash on BOTH `0°` and `20° Tilt20`!).
- **Cutout fit & depth:** `PR4540` coils fit inside **`Ø 68.3 mm < Ø 70 mm` SDK cutout**; `~27 mm` arm overlap per side on `12.5 mm` SDK; **`55.2 mm` resting depth** (`~76 mm` insertion clearance); effortless straight-down service pull-out.
- **Zero-Interference & RF Verified (FreeCAD OCCT, real 85-solid `board.step` + `TFMC 1,5` + `3× M2.5` screws):**
  - **`0°` flat:** `GRAND TOTAL CLASH = 0.000000 mm³` (10/10 checks), `U3` Wi-Fi antenna → `PR4540` steel = **`22.40 mm`** (`≥ 15.0 mm`).
  - **`20° Tilt20`:** `GRAND TOTAL CLASH = 0.000000 mm³` (16/16 checks), `U3` Wi-Fi antenna → `PR4540` steel = **`15.28 mm`** (`≥ 15.0 mm`), `0.00%` PIR / `0.00%` Radar / `0.01%` Lux shadowing.
- **Zero-Wobble Mechanical `20°` Snap-Lock ("CVAK!"):** `1×` rigid `180°` (`-X`) catch ledge physically blocks the eyeball from tilting back toward `0°` (mathematically verified: `0.25 mm³ @ 15°`, **`4.64 mm³ @ 10° / 5° / 0°`**), while `2×` `±90°` **slotted cantilevered PETG snap-hooks** (`9 mm` flexing tongues) lock the `+X` rim down from above!

## 20° Spherical Eyeball Variant (`Tilt20`, "20° Balón")
Drop-in angled eyeball replacing `Front_Bezel_v3` while reusing the exact same **`Ceiling_Body_v3`**. Ideal for corner-mounted rooms (Hrabová `Pokoj 104/105`, `3.47 × 4.01 m`, `H = 2.50 m`): boosts `1.0 m` coverage from **`60.6%` Radar / `25.1%` PIR (`0°`)** to **`100.0%` Radar / `61.8%` PIR (`20°`)**.

![v3.2 Tilt20 Studio Manual](renders/v3_studio_tilt20_manual.png)
![v3.2 Tilt20 Cross-Section & Room Coverage](renders/v3_tilt20_cross_section.png)

## Key Features (Shared `0°` & `20°`)
- **3-Point `M2.5` PCB Mounting:** Blind self-tapping standoff bosses (`OD 4.5 mm`, pilot `Ø 2.2 mm`) aligned to `v3.2` mounting holes `MH1 (-8.50, +18.90)`, `MH2 (+8.50, -18.80)`, and `MH3 (+17.90, -11.10)`. Use `3× M2.5 × 6 mm` screws.
- **Stepped Hot / Cold Thermal Split:** Main PETG baffle wall (`X = -8.75..-7.65 mm`) leaves `1.65 mm` clearance over `F.Cu` passives across the routing bridge while two raised bare-FR4 tongues seal directly into the dual milled PCB thermal slots:
  - **Cold sensor chamber:** `U4` PIR (`EKMC1601111`), `U6` Lux (`VEML6030`), `U7` CO₂ (`SCD40-D-R2`, firmware `0x241D = 2.50 °C` offset), `U8` VOC/NOx (`SGP41-D-R4`).
  - **Warm MCU/Power chamber:** `U3` (`ESP32-C6-MINI-1` with free-air East antenna notch), `0`-via `U1` (`LMR16006X` buck), `L1`, `U2`/`U9` LDOs, `Q1`/`Q2`, `J3` USB-C relief pocket, `J1` Degson (cable exits free side beside the `24 mm` `PR4540` bridge).
- **Integrated Snap-Fit `HLK-LD2410C-P` Retention:** Corner Z-rest pads (`min_gap = 0.150 mm`) + right-side and `+Y` anti-pullout snap posts hold the plugged-in **`22.0 × 16.0 mm`** radar module (`U5` rotated `180°` at `(+3.70, -8.90)`).

## Ready-to-Print `.3mf` Projects
Open in PrusaSlicer via **File → Open Project (`Ctrl+O`)**:

| File | Printer / Nozzle | Material | Time | Weight | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian | `Prusament PETG @COREONE 0.6` | `1h 26m 6s` | `38.78 g` | `0°` flat: 2 parts (`Front_Bezel_v3` + `Ceiling_Body_v3`), 0 supports, `210 °C` brush wipe |
| [Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian | `Prusament PETG @COREONE 0.6` | `1h 30m 39s` | `40.31 g` | `20°` Tilt20: 3 parts (`Front_Bezel_v3_Tilt20_Ring` + `Tilt20_PCB_Cradle_v3` + `Ceiling_Body_v3`), 0 supports, `210 °C` brush wipe |

## Parts & Files
- **Assembly PDF:** [Assembly_Guide_v3.pdf](Assembly_Guide_v3.pdf)
- **0° Flat STL:** [Front_Bezel_v3.stl](stl/Front_Bezel_v3.stl) · [Ceiling_Body_v3.stl](stl/Ceiling_Body_v3.stl)
- **0° Flat STEP:** [Front_Bezel_v3.step](step/Front_Bezel_v3.step) · [Ceiling_Body_v3.step](step/Ceiling_Body_v3.step)
- **0° Flat CAD:** [build_v3_enclosure.py](cad/build_v3_enclosure.py) · [ceiling_enclosure_v3.FCStd](cad/ceiling_enclosure_v3.FCStd)
- **20° Tilt20 STL:** [Front_Bezel_v3_Tilt20_Ring.stl](stl/Front_Bezel_v3_Tilt20_Ring.stl) · [Tilt20_PCB_Cradle_v3.stl](stl/Tilt20_PCB_Cradle_v3.stl)
- **20° Tilt20 STEP:** [Front_Bezel_v3_Tilt20_Ring.step](step/Front_Bezel_v3_Tilt20_Ring.step) · [Tilt20_PCB_Cradle_v3.step](step/Tilt20_PCB_Cradle_v3.step)
- **20° Tilt20 CAD:** [build_v3_tilt20.py](cad/build_v3_tilt20.py) · [ceiling_enclosure_v3_tilt20.FCStd](cad/ceiling_enclosure_v3_tilt20.FCStd)
