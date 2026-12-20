# Recessed Ceiling Presence Sensor Enclosure (Ø 60–68 mm SDK)

Ultra-low-profile, 100% support-free 2-part twist-lock recessed drywall (SDK) ceiling enclosure engineered specifically for the **50.0 mm circular 4-layer ESP32-C6 Presence + Air Quality Sensor PCB** ([vyzirac-cz/ceiling-presence-sensor](https://github.com/vyzirac-cz/ceiling-presence-sensor)).

## Visual Gallery

| Room-Facing Trim Bezel (`Ø 76 mm × 4 mm`) | Exploded Assembly (`Bezel + 50mm PCB + SDK Body`) |
| :---: | :---: |
| ![Front Bezel Room View](renders/01_front_bezel_room_view.png) | ![Exploded Assembly](renders/04_exploded_assembly.png) |

| Front Bezel Interior (`4× M2.5 Standoffs + Bayonet Lugs`) | Recessed SDK Ceiling Body (`Ø 58.6 mm + 3× Flex Wings`) |
| :---: | :---: |
| ![Front Bezel Interior](renders/02_front_bezel_inside.png) | ![Ceiling Body](renders/03_ceiling_body_iso.png) |

---

## Ready-to-Print `.3mf` (Prusa CORE One)

| Project File | Nozzle | Filament | Parts Included | Verified Time | Filament Weight | Key Embedded Settings |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| [**Ceiling_Presence_Sensor_Enclosure_PETG_COREONE_06.3mf**](Ceiling_Presence_Sensor_Enclosure_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` *(non-HF ObXidian, `M862.1 P0.6 A0 F0`)* | `Prusament PETG @COREONE 0.6` | `Front_Bezel` + `Ceiling_Body` | **51m 20s** | **25.89 g** | `0.25mm STRUCTURAL`, `3` perimeters, `20%` infill, **`0` supports**, custom `210 °C` 5-pass brush wipe |

> **Important:** Open the `.3mf` in PrusaSlicer via **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop) — never **Import / Add geometry only**.

---

## Parts & CAD Files

- **Interactive 3D STL Previews:**
  - [`stl/Front_Bezel.stl`](stl/Front_Bezel.stl) — `76.00 × 76.00 × 14.50 mm` (`15.64 cm³`), printed room-face down at `Z = 0` for a smooth ceiling finish.
  - [`stl/Ceiling_Body.stl`](stl/Ceiling_Body.stl) — `64.37 × 64.30 × 24.00 mm` (`8.67 cm³`), printed rear-face down at `Z = 0`, drops into any `Ø 60–68 mm` drywall hole saw cutout.
- **Exact NURBS STEP:** [`step/Front_Bezel.step`](step/Front_Bezel.step) · [`step/Ceiling_Body.step`](step/Ceiling_Body.step)
- **Parametric FreeCAD Source:** [`cad/build_enclosure.py`](cad/build_enclosure.py) · [`cad/ceiling_enclosure.FCStd`](cad/ceiling_enclosure.FCStd)

---

## Key Engineering Features

- **Zero-Interference Fitment Verified (`0.0000 mm³` overlap):** mathematically checked in FreeCAD against the exact `Ø 50.0 × 1.6 mm` PCB, `U4` PIR (`EKMC1603111`), `U5` 24 GHz radar (`HLK-LD2410C`), `U6` lux (`VEML7700-TT`), optional `U7`/`U8` (`SCD41`/`SGP41`), and `J1` + removable 2×4 pass-through clamp.
- **RF-Transparent 24 GHz Radome:** solid `1.25 mm` PETG face over `HLK-LD2410C` (no visible radar cutout).
- **Precision Optical & Airflow Cutouts:** `Ø 11.6 mm` chamfered PIR dome aperture (dome sits `0.3 mm` proud), `Ø 4.5 mm` VEML7700 lux pinhole, and 3 discreet `1.8 × 18 mm` convection slots directly over `SCD41` CO₂ and `SGP41` VOC sensors.
- **Tool-Free Drywall Mounting & Twist-Lock Serviceability:** 3× `45°` support-free compliant PETG retention wings grip `12.5 mm` SDK drywall (`Ø 60–68 mm` cutout); `Front_Bezel` locks into `Ceiling_Body` with a `20°` bayonet twist, and the `Ø 48.4 mm` rear opening gives direct access to the `24 V` clamp, `J3` debug port, and `J2` `WDT_EN` jumper.

---

## Hardware BOM & Assembly

| Qty | Part | Spec |
| :-: | :--- | :--- |
| 1 | `Front_Bezel` + `Ceiling_Body` | Printed in matte/white **Prusament PETG** (`25.89 g`) |
| 4 | `M2.5 × 6 mm` screws | Self-tapping into the `Ø 2.2 mm` pilot bores (`H1`–`H4`) on `Front_Bezel` |
| 1 | 50 mm Presence Sensor PCB | [vyzirac-cz/ceiling-presence-sensor](https://github.com/vyzirac-cz/ceiling-presence-sensor) |

1. Drop the `50.0 mm` PCB face-down into `Front_Bezel` (PIR dome aligns into the `Ø 11.6 mm` recess) and fasten with `4× M2.5 × 6 mm` screws.
2. Push `Ceiling_Body` up into the `Ø 60–68 mm` SDK ceiling cutout (the 3 PETG flex wings compress and snap open behind the drywall).
3. Plug the 24 V pass-through clamp onto `J1`, feed the cable through the `Ø 48.4 mm` rear opening, align the 3 bayonet lugs, and twist `20°` clockwise until flush with the ceiling.
