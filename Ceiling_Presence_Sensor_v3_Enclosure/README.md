# Ceiling Presence + Air Quality Sensor v3.0 Enclosure (Thermal Baffle + Radar Clip)

Parametric FreeCAD enclosure matched 1:1 to `vyzirac-cz/ceiling-presence-sensor` branch **`feat/v3-llmcad-redesign` (`v3.0`, Ø 49.8 mm single-sided Economic PCBA)**.

![v3.0 Enclosure Preview](renders/v3_enclosure_preview.png)

## Key Features
- **Hot / Cold Thermal Split (`x = -8.35 mm`):** Full-height internal PETG baffle wall aligned directly to the milled PCB routing slot (`x = -8.80..-7.90, y = -9.40..+3.10`):
  - **Cold sensor chamber (`x < -8.35`):** `U4` PIR (`EKMC1601111`), `U6` Lux (`VEML6030`), `U7` CO₂ (`SCD40-D-R2`), `U8` VOC/NOx (`SGP41-D-R4`) with dedicated room-facing convection slots.
  - **Warm MCU/Power chamber (`x > -8.35`):** `U3` (`ESP32-C6-MINI-1` with free-air East antenna notch), `U1` (`LMR16006X`), `L1`, `U2`/`U9` LDOs, `J1` Degson — includes rear barrel exhaust vents so heat rises directly into the ceiling cavity.
- **Snap-In `HLK-LD2410C-P` Radar Retention:** Low-profile guide rails inside `Front_Bezel_v3` plus a separate snap-on **`U5_Radar_Clip_v3`** strap hold the plugged-in 16 × 22 mm radar firmly inside its 5-pin `2.54 mm` female header without covering the 24 GHz patch antennas.
- **Zero-Interference Verified (FreeCAD OCCT):** `0.000000 mm³` clash against all 8 components (`PCB_v3`, `U3`, `U4`, `U5`, `U6`, `U7`, `U8`, `J1`).
- **Standard Ceiling Mount:** Ø 90 mm trim ring for Ø 70 mm SDK cutouts using Bohemia-Design `PR4540`/`PR7050` steel torsion springs + `M3 × 30 mm` pivot screws.

## Ready-to-Print `.3mf` Project
Open in PrusaSlicer via **File → Open Project (`Ctrl+O`)**:

| File | Printer / Nozzle | Material | Time | Weight | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf](Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf) | Prusa CORE One `0.6 mm` ObXidian | `Prusament PETG` | `1h 9m 15s` | `35.62 g` | All 3 parts, 0 supports, `210 °C` brush wipe |

## Parts & Files
- **STL:** [Front_Bezel_v3.stl](stl/Front_Bezel_v3.stl) · [Ceiling_Body_v3.stl](stl/Ceiling_Body_v3.stl) · [U5_Radar_Clip_v3.stl](stl/U5_Radar_Clip_v3.stl)
- **STEP:** [Front_Bezel_v3.step](step/Front_Bezel_v3.step) · [Ceiling_Body_v3.step](step/Ceiling_Body_v3.step) · [U5_Radar_Clip_v3.step](step/U5_Radar_Clip_v3.step)
- **CAD:** [build_v3_enclosure.py](cad/build_v3_enclosure.py) · [ceiling_enclosure_v3.FCStd](cad/ceiling_enclosure_v3.FCStd)
