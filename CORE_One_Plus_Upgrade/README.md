# Prusa CORE One to CORE One+ Upgrade (Magnetic Top Cover `#1226383` Compatible)

Ready-to-print **Prusa CORE One** plates, interactive STL previews, and assembly notes combining the official [**Prusa CORE One to CORE One+ Community Upgrade (`#1486513`)**](https://www.printables.com/model/1486513-prusa-core-one-to-core-one-upgrade-community-versi) with `dteng`'s drop-in [**CORE One+ Magnetic Top Cover Vent Slide & Handle (`#1559172`)**](https://www.printables.com/model/1559172-prusa-core-one-magnetic-top-cover-vent-slide-and-h).

Because the magnetic top cover ([`#1226383`](https://www.printables.com/model/1226383-prusa-core-one-magnetic-top-cover-with-integrated)) raises the acrylic top panel and ventilation grille by ~`10 mm`, Prusa's stock `C1+_UPG_VENT_BLOCK_R1-B.stl` cannot reach the Nextruder lever. `dteng`'s `Slide3_C1_Plus_Vent_Slide.stl` replaces **both** the old `#1226383` manual slide **and** Prusa's stock vent block in a single drop-in PETG part — keeping your existing magnetic frame intact and reusing the stock `M3x10` grille screws and plastic spacers.

| All 8 Printable Parts Overview (`~103 g` PETG Total) | Plate 1: Auto-Vent Drop-In (`21.4 g`) |
| :---: | :---: |
| ![All Parts Overview](renders/01_all_parts_overview.png) | ![Plate 1 Auto-Vent](renders/02_auto_vent_magnetic_cover.png) |

| Plate 2 & 3: TPU Side Filament Sensor (`23.4 g`) | Plate 4: Bayonet Spoolholder & Puck (`59.0 g`) |
| :---: | :---: |
| ![Plate 2 & 3 Side Filament Sensor](renders/03_side_filament_sensor.png) | ![Plate 4 Bayonet Spoolholder](renders/04_bayonet_spoolholder.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One)

Open any `.3mf` via **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). Every file embeds the exact **Prusa CORE One** printer profile (`HF0.4` CHT brass or non-HF `0.6` ObXidian), filament preset, per-object strength guardrails, zero supports, thumbnail, and your custom `210 °C` 5-pass nozzle brush cleaning sequence — all verified standalone via `prusa-slicer`.

| Project File | Nozzle | Material | Parts Included | Verified Time | Verified Weight | Embedded Key Settings |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- |
| **[`Plate1_AutoVent_PETG_COREONE_04.3mf`](./Plate1_AutoVent_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Prusament PETG | `Slide3_C1_Plus_Vent_Slide` + `Printhead_Cover_Right_Lever` | **1h 06m** | **21.4 g** | `0.20mm STRUCTURAL`, Lever `3` perimeters / `50%` grid, Slide `2` perimeters / `15%` grid, no supports, `210 °C` brush wipe |
| **[`Plate2_FilamentSensor_Body_PETG_COREONE_04.3mf`](./Plate2_FilamentSensor_Body_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Prusament PETG | `Filament_Sensor_Body` + `Cover` + `Lever` | **1h 01m** | **22.0 g** | `0.20mm BALANCED`, `20%` grid, no supports, `210 °C` brush wipe |
| **[`Plate3_FilamentSensor_Switch_PETG_COREONE_04.3mf`](./Plate3_FilamentSensor_Switch_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Prusament PETG | `Filament_Sensor_Switch` *(bright/orange recommended)* | **10m** | **1.4 g** | `0.20mm BALANCED`, `20%` grid, no supports, `210 °C` brush wipe |
| **[`Plate4_Spoolholder_PETG_COREONE_04.3mf`](./Plate4_Spoolholder_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Prusament PETG | `Spoolholder_Static` + `Puck_Universal` | **2h 23m** | **59.0 g** | `0.20mm BALANCED`, `20%` grid, no supports, `210 °C` brush wipe |
| **[`All_PETG_FullUpgrade_COREONE_04.3mf`](./All_PETG_FullUpgrade_COREONE_04.3mf)** | `HF0.4` (CHT) | Prusament PETG | **All 8 parts on ONE bed** *(full upgrade in Jet Black PETG)* | **4h 20m** | **103.0 g** | `0.20mm BALANCED`, per-object `3` perimeters / `50%` grid on Lever, `15%` on Slide, `20%` on rest, `210 °C` brush wipe |
| **[`Plate1b_PrintheadLever_PCCF_COREONE_06.3mf`](./Plate1b_PrintheadLever_PCCF_COREONE_06.3mf)** | `0.6` (ObXidian) | Prusament PCCF | `Printhead_Cover_Right_Lever` *(optional high-temp reprint)* | **16m** | **8.5 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`, `A1`), `3` perimeters, `50%` grid, `3 mm` brim, `210 °C` brush wipe |

### Filament & Thermal Guidance
- **Prusament PETG Jet Black** is Prusa's and `dteng`'s exact recommended material for **7 of the 8 parts** (and you need ~`103 g` total, or just `21.4 g` for the auto-vent alone).
- **Nextruder lever heat note (`C1Plus_Printhead_Cover_Right_Lever`):** Printing this single `~7 g` part in PETG works reliably when printing **PLA, PETG, or TPU** (the chamber stays below `50 °C` with the vent open). Before running enclosed high-temperature filaments (**ASA, ABS, PC, PA** at `55–60 °C` chamber temperature), reprint just this lever in **Prusament PC Blend Carbon Fiber** using [`Plate1b_PrintheadLever_PCCF_COREONE_06.3mf`](./Plate1b_PrintheadLever_PCCF_COREONE_06.3mf) on your hardened **`0.6 mm` ObXidian nozzle** (never print abrasive PCCF through the brass `0.4 mm` CHT nozzle).
- **Filament sensor switch (`1.4 g`):** Black PETG works mechanically, though printing just `Plate3` in a contrasting bright/orange PETG makes the TPU bypass switch ON/OFF state immediately visible.

---

## Parts & Interactive 3D Previews

Every `.stl` is watertight and oriented flat on `Z = 0` in its verified print orientation. Click any **STL** link to inspect the part interactively in GitHub's 3D viewer.

| Sub-Upgrade | Part | 3D Preview | Dimensions (mm) | Source | Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **1. Auto-Vent** | **Magnetic Cover Vent Slide & Handle** | [STL](stl/Slide3_C1_Plus_Vent_Slide.stl) | `113.0 × 84.0 × 19.0` | dteng `#1559172` | Drop-in replacement for `#1226383` slide **and** Prusa's stock `C1+_UPG_VENT_BLOCK_R1-B` |
| **1. Auto-Vent** | **Printhead Cover Right Lever** | [STL](stl/C1Plus_Printhead_Cover_Right_Lever.stl) | `112.5 × 50.0 × 5.5` | Prusa `#1486513` | Replaces right Nextruder cover (`2× M3x6`); physically actuates vent tab |
| **2. Side Sensor** | **Filament Sensor Body R2** | [STL](stl/C1Plus_Filament_Sensor_Body.stl) | `86.9 × 51.0 × 11.8` | Prusa `#1486513` | TPU-friendly side filament sensor main housing |
| **2. Side Sensor** | **Filament Sensor Cover** | [STL](stl/C1Plus_Filament_Sensor_Cover.stl) | `85.4 × 47.2 × 4.9` | Prusa `#1486513` | Side filament sensor cover plate |
| **2. Side Sensor** | **Filament Sensor Lever** | [STL](stl/C1Plus_Filament_Sensor_Lever.stl) | `43.1 × 10.0 × 8.0` | Prusa `#1486513` | Internal lever (reuses steel ball, pins & screws from stock sensor) |
| **2. Side Sensor** | **Filament Sensor Switch** | [STL](stl/C1Plus_Filament_Sensor_Switch.stl) | `26.1 × 12.7 × 14.1` | Prusa `#1486513` | Hardware ON/OFF bypass switch for snag-free TPU feeding |
| **3. Spoolholder** | **Spoolholder Static** | [STL](stl/C1Plus_Spoolholder_Static.stl) | `50.6 × 50.6 × 86.7` | Prusa `#1486513` | Bayonet spool holder spindle |
| **3. Spoolholder** | **Puck Universal** | [STL](stl/C1Plus_Puck_Universal.stl) | `60.2 × 60.2 × 32.0` | Prusa `#1486513` | Universal bayonet mount puck (uses `25 × 3.5 mm` O-ring) |

*(Prusa's stock `C1+_UPG_VENT_BLOCK_R1-B.stl` is intentionally omitted because `Slide3_C1_Plus_Vent_Slide.stl` replaces it for `#1226383` magnetic top covers.)*

---

## Hardware BOM & Assembly Notes

### Non-Printed Hardware
- **Auto-vent (Plate 1):** Reuses all existing `M3x10` grille screws, plastic spacers, and the two `M3x6` right printhead cover screws — **zero extra hardware needed**.
- **Side filament sensor (Plates 2 & 3):** Harvests the steel ball, pins, magnet, sensor board, and screws from your existing CORE One side filament sensor.
- **Bayonet spoolholder (Plate 4):** Requires one **`25 × 3.5 mm` EPDM/rubber O-ring** (or a printable TPU 95A ring substitute).

### Key Assembly Steps
1. **Follow Prusa's official guide** for Nextruder lever, side sensor, and spoolholder installation: [Prusa CORE One to CORE One+ Upgrade (Community Version) — Article `979820`](https://help.prusa3d.com/article/prusa-core-one-to-core-one-upgrade-community-version_979820).
2. **Flip the top ventilation grille `180°` (important!):** On the CORE One+, the vent **opens to the left** (opposite the original CORE One). Remove the three grille screws (keep all three `M3x10` screws and plastic spacers), flip the grille left-to-right, and re-attach the right end with one screw, spacer, and nut (snug, then back off ~1 turn so it slides freely).
3. **Install `Slide3_C1_Plus_Vent_Slide` into your existing `#1226383` front frame:** Pop off the old slide cover, drop in `Slide3_C1_Plus_Vent_Slide`, snap the cover back on, re-mount the magnetic frame, and thread the left and center `M3x10` screws + spacers into the self-tapping holes on the new slide (snug, then loosen ~1 turn; confirm smooth friction-free travel by both the handle and the underside actuator tab).
4. **Test auto-vent actuation:** Run `M870 O` (open) and `M870 C` (close) after updating firmware / selecting CORE One+ vent support.
5. **Optional Start/End G-code (recommended by `dteng`):** Add immediately after `G28` in Start G-code to guarantee vent state on every print regardless of prior manual adjustment:
   ```gcode
   M870 {if chamber_minimal_temperature[initial_tool] == 0} O {else} C {endif}
   ```
   Optionally add `M870 C` (or `M870 O`) right before `M104` in End G-code to close for dust protection or open for cooldown.

---

## Credits & Licenses

- **Automatic Vent Slide & Handle (`Slide3_C1_Plus_Vent_Slide.stl`):** Designed by **dteng (`@dteng_185446`)** — [Printables `#1559172`](https://www.printables.com/model/1559172-prusa-core-one-magnetic-top-cover-vent-slide-and-h) (companion to [`#1226383`](https://www.printables.com/model/1226383-prusa-core-one-magnetic-top-cover-with-integrated)), licensed under **CC-BY-NC-SA**.
- **CORE One+ Upgrade Parts (`Printhead Cover Right Lever`, `Side Filament Sensor`, `Spoolholder`):** Designed by **Prusa Research (`@Prusa3D`)** — [Printables `#1486513`](https://www.printables.com/model/1486513-prusa-core-one-to-core-one-upgrade-community-versi), licensed under **GNU GPL v2.0**.
