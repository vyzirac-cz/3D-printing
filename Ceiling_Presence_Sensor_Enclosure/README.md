# Recessed Ceiling Presence Sensor Enclosure (Ø 90 mm Trim / Ø 70 mm SDK Cutout)

Ultra-low-profile, 100% support-free recessed drywall (SDK) ceiling enclosure combining a **Philips `Ø 90 mm` architectural ceiling bezel** (`9290032748` visual match) with a **`Ø 67.4 mm` body for `Ø 70 mm` SDK cutouts** and **Bohemia-Design steel torsion spring saddles (`PR4540` 45 mm / `PR7050` 70 mm)** for the **50.0 mm circular 4-layer ESP32-C6 Presence + Air Quality Sensor PCB** ([vyzirac-cz/ceiling-presence-sensor](https://github.com/vyzirac-cz/ceiling-presence-sensor)).

## Visual Gallery

| Room-Facing Trim Bezel (`Ø 90 mm × 4 mm`) | Exploded Assembly (`Bezel + 50mm PCB + Body + 2× Bushings`) |
| :---: | :---: |
| ![Front Bezel Room View](renders/01_front_bezel_room_view.png) | ![Exploded Assembly](renders/04_exploded_assembly.png) |

| Front Bezel Interior (`4× M2.5 Standoffs + Bayonet Lugs`) | `Ø 70 mm` SDK Body with Steel Torsion Springs (`PR4540` / `PR7050`, `M3×30`) |
| :---: | :---: |
| ![Front Bezel Interior](renders/02_front_bezel_inside.png) | ![Assembled Springs](renders/03_ceiling_body_iso.png) |

---

## Ready-to-Print `.3mf` (Prusa CORE One)

| Project File | Nozzle | Filament | Parts Included | Verified Time | Filament Weight | Key Embedded Settings |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| [**Ceiling_Presence_Sensor_Enclosure_PETG_COREONE_06.3mf**](Ceiling_Presence_Sensor_Enclosure_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` *(non-HF ObXidian, `M862.1 P0.6 A0 F0`)* | `Prusament PETG @COREONE 0.6` | **Flat `0°`:** `Front_Bezel` + `Ceiling_Body` + `2× Bushings` | **1h 7m 29s** | **35.58 g** | `0.25mm STRUCTURAL`, `3` perimeters, `20%` infill, **`0` supports**, `210 °C` brush wipe |
| [**Ceiling_Presence_Sensor_Tilt20_PETG_COREONE_06.3mf**](Ceiling_Presence_Sensor_Tilt20_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` *(non-HF ObXidian, `M862.1 P0.6 A0 F0`)* | `Prusament PETG @COREONE 0.6` | **True Snap-Fit `20°` Spherical Eyeball:** `Tilt20_Ring` + `Tilt20_Cradle` + `Ceiling_Body` + `2× Bushings` | **1h 14m 34s** | **39.22 g** | `0.25mm STRUCTURAL`, `3` perimeters, `20%` infill, **`0` supports**, `210 °C` brush wipe |

> **Important:** Open the `.3mf` in PrusaSlicer via **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop) — never **Import / Add geometry only**.

---

## Parts & CAD Files

- **Interactive 3D STL Previews:**
  - [`stl/Front_Bezel.stl`](stl/Front_Bezel.stl) — `90.00 × 90.00 × 14.50 mm` (`22.14 cm³`), exact `Ø 90 mm` match to Philips downlights, printed room-face down at `Z = 0`.
  - [`stl/Ceiling_Body.stl`](stl/Ceiling_Body.stl) — `61.60 × 59.60 × 26.00 mm` (`Ø 67.42 mm` max circumscribed, `11.82 cm³`), drops cleanly into **`Ø 70 mm`** SDK cutouts with 2× double-ear steel spring saddles (`21.0 mm` gap, `M3` pivot bore).
  - [`stl/Spring_Bushing_PR7050.stl`](stl/Spring_Bushing_PR7050.stl) — `Ø 9.4 × 20.4 mm` (`1.23 cm³`, print `2×`), centers the `Ø 10 mm` steel spring coil on an `M3 × 30 mm` screw (omit if using narrow `Ø 4–5 mm` salvaged Philips springs).
  - [`stl/Front_Bezel_Tilt20_Ring.stl`](stl/Front_Bezel_Tilt20_Ring.stl) + [`stl/Tilt20_PCB_Cradle.stl`](stl/Tilt20_PCB_Cradle.stl) — **True Snap-Fit `20°` Spherical Eyeball („20° Balón“)** for corner-by-door rooms (`Pokoj 104/105`, `3.47 × 4.01 m`, `H = 2.50 m`): `14.5 mm` bayonet barrel clears `PR4540`/`PR7050` steel springs with **`0.0000 mm³`** overlap, positive 2-point snap-fit retention + anti-rotation key, `15.63 mm` Wi-Fi antenna clearance to steel springs, and `0.00%` PIR / `0.18%` Radar / `1.48%` `VEML6030` Lux shadowing! Both parts print flat on `Z = 0` with `0` supports.
- **Exact NURBS STEP:** [`step/Front_Bezel.step`](step/Front_Bezel.step) · [`step/Ceiling_Body.step`](step/Ceiling_Body.step) · [`step/Spring_Bushing_PR7050.step`](step/Spring_Bushing_PR7050.step) · [`step/Front_Bezel_Tilt20_Ring.step`](step/Front_Bezel_Tilt20_Ring.step) · [`step/Tilt20_PCB_Cradle.step`](step/Tilt20_PCB_Cradle.step)
- **Engineering Assembly & Airflow Drawing (PDF):** [`Assembly_Guide.pdf`](Assembly_Guide.pdf) *(2-page A4 vector cross-section, airflow/thermal separation diagram, and exact mm PCB-to-Bezel sensor alignment map)*
- **Parametric FreeCAD Source:** [`cad/build_enclosure.py`](cad/build_enclosure.py) · [`cad/ceiling_enclosure.FCStd`](cad/ceiling_enclosure.FCStd)

---

## Key Engineering Features

- **Zero-Interference Fitment Verified (`0.0000 mm³` overlap):** mathematically checked in FreeCAD OCCT B-Rep against the exact `Ø 50.0 × 1.6 mm` PCB, `U4` PIR (`EKMC1601111`, `Ø 11.0 mm` base / `Ø 9.5 mm` white dome), `U5` 24 GHz radar (`HLK-LD2410C`), `U6` top-view lux (`VEML6030`), optional `U7`/`U8` (`SCD41`/`SGP41`), `J3` USB-C (`TYPE-C-31-M-12`), `J2` WDT jumper, `J1` + removable 2×4 pass-through clamp, `Ceiling_Body`, `PR4540`/`PR7050` steel torsion springs, and `Ø 70 mm` SDK drywall cutout.
- **RF-Transparent 24 GHz Radome:** solid `1.25 mm` PETG face over `HLK-LD2410C` (no visible radar cutout).
- **Precision Optical & Airflow Cutouts:** `Ø 11.6 mm` chamfered PIR dome aperture, `Ø 3.6–4.5 mm` `VEML6030` top-view lux pinhole, and 3 discreet `1.8 × 22–24 mm` convection slots centered directly over `SCD41` CO₂ and `SGP41` VOC sensors.
- **Real Steel LED Downlight Torsion Springs (`Bohemia-Design PR4540` / `PR7050`):** 2× opposing double-ear saddles (`21.0 mm` coil bay, `Ø 3.4 mm` `M3` pivot bore, solid reaction backstop) accept **both** [`PR4540` (45 mm, 24.90 Kč, recommended for `Ø 70 mm` holes)](https://www.bohemia-design.com/p-10298/pruzina-pro-uchyceni-svitidla-do-sadrokartonu-45-mm) and [`PR7050` (70 mm, 29 Kč)](https://www.bohemia-design.com/p-10299/pruzina-pro-uchyceni-svitidla-do-sadrokartonu-70-mm) using the printed `Ø 9.4 mm` PETG center bushings (`M3 × 30 mm` screw + nut). Zero plastic creep, effortless pull-out without damaging drywall!

---

## Hardware BOM & Assembly

| Qty | Part | Spec |
| :-: | :--- | :--- |
| 1 | `Front_Bezel` + `Ceiling_Body` + `2× Spring_Bushing_PR7050` | Printed in matte/white **Prusament PETG** (`36.88 g`) |
| 2 | Steel SDK torsion springs | **Bohemia-Design [`PR4540` (45 mm, 24.90 Kč)](https://www.bohemia-design.com/p-10298/pruzina-pro-uchyceni-svitidla-do-sadrokartonu-45-mm)** *(recommended)* or [`PR7050` (70 mm)](https://www.bohemia-design.com/p-10299/pruzina-pro-uchyceni-svitidla-do-sadrokartonu-70-mm) |
| 2 | `M3 × 30 mm` screws + `M3` nuts | Pivot axles for the 2 steel torsion springs |
| 4 | `M2.5 × 6 mm` screws | Self-tapping into the `Ø 2.2 mm` pilot bores (`H1`–`H4`) on `Front_Bezel` |
| 1 | 50 mm Presence Sensor PCB | [vyzirac-cz/ceiling-presence-sensor](https://github.com/vyzirac-cz/ceiling-presence-sensor) |

1. Drop the `50.0 mm` PCB face-down into `Front_Bezel` (PIR dome aligns into the `Ø 11.6 mm` recess) and fasten with `4× M2.5 × 6 mm` screws.
2. Place a printed `Spring_Bushing_PR7050` inside each `PR4540`/`PR7050` steel coil, seat it in the double-ear saddle on `Ceiling_Body`, and secure with an `M3 × 30 mm` screw + nut (omit bushing if using salvaged narrow `Ø 4–5 mm` Philips springs).
3. Plug the 24 V pass-through clamp onto `J1`, lock `Front_Bezel` onto `Ceiling_Body` with a `20°` bayonet twist, fold both steel spring arms upward, and push straight into the **`Ø 70 mm`** SDK ceiling cutout until flush!
