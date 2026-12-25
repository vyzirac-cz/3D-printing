# Ceiling Presence + Air Quality Sensor v3.1 Enclosure (Thermal Baffle + Integrated Radar Snap-Fit)

Parametric FreeCAD enclosure matched 1:1 to `vyzirac-cz/ceiling-presence-sensor` branch **`feat/v3-llmcad-redesign` (`v3.1`, Ø 49.8 mm single-sided Economic PCBA)**.

![v3.1 Enclosure Preview](renders/v3_enclosure_preview.png)

## Key Features
- **3-Point `M2.5` PCB Mounting:** Blind self-tapping standoff bosses (`OD 4.5 mm`, pilot `Ø 2.2 mm`) aligned to `v3.1` mounting holes `MH1 (-8.50, +18.90)`, `MH2 (+8.50, -18.80)`, and `MH3 (+17.90, -11.10)`. Use `3× M2.5 × 6 mm` screws.
- **Stepped Hot / Cold Thermal Split:** Main PETG baffle wall (`X = -8.75..-7.65 mm`) leaves `1.65 mm` clearance over `F.Cu` passives across the routing bridge while two raised bare-FR4 tongues seal directly into the dual milled PCB thermal slots:
  - **Cold sensor chamber:** `U4` PIR (`EKMC1601111`), `U6` Lux (`VEML6030`), `U7` CO₂ (`SCD40-D-R2`), `U8` VOC/NOx (`SGP41-D-R4`) with dedicated room-facing convection slots.
  - **Warm MCU/Power chamber:** `U3` (`ESP32-C6-MINI-1` with free-air East antenna notch), `U1` (`LMR16006X`), `L1`, `U2`/`U9` LDOs, `Q1`/`Q2`, `J3` USB-C (with internal overhang relief pocket), `J1` Degson — includes rear barrel exhaust vents so heat rises directly into the ceiling cavity.
- **Integrated Snap-Fit `HLK-LD2410C-P` Retention:** Three corner Z-rest pads plus right-side and `+Y` anti-pullout snap posts built directly into `Front_Bezel_v3` hold the plugged-in **`22.0 × 16.0 mm`** radar module (`U5` rotated `180°` at `(+3.70, -8.90)`, extending `+Y` over `x = [-7.30, +14.70], y = [-10.40, +5.60]`) without covering the 24 GHz patch antennas or requiring a separate clip piece.
- **Zero-Interference Verified (FreeCAD OCCT):** **`0.000000 mm³` GRAND TOTAL CLASH** against the real exported **85-solid `deliverables/board.step`**, plugged-in `HLK-LD2410C-P` (`min_gap = 0.150 mm` on Z-rest pads), and locked `Ceiling_Body_v3` (`+17.5°` smooth revolved bayonet L-slots).
- **Standard Ceiling Mount:** Ø 90 mm trim ring for Ø 70 mm SDK cutouts using **Bohemia-Design `45 mm` (`PR4540`, `p-10298`)** steel torsion springs + `M3 × 30 mm` pivot screws.

## Ready-to-Print `.3mf` Project
Open in PrusaSlicer via **File → Open Project (`Ctrl+O`)**:

| File | Printer / Nozzle | Material | Time | Weight | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian | `Prusament PETG @COREONE 0.6` | `1h 8m 37s` | `35.22 g` | 2 parts (`Front_Bezel_v3` + `Ceiling_Body_v3`), 0 supports, `210 °C` brush wipe |

## Parts & Files
- **STL:** [Front_Bezel_v3.stl](stl/Front_Bezel_v3.stl) · [Ceiling_Body_v3.stl](stl/Ceiling_Body_v3.stl)
- **STEP:** [Front_Bezel_v3.step](step/Front_Bezel_v3.step) · [Ceiling_Body_v3.step](step/Ceiling_Body_v3.step)
- **CAD:** [build_v3_enclosure.py](cad/build_v3_enclosure.py) · [ceiling_enclosure_v3.FCStd](cad/ceiling_enclosure_v3.FCStd)
