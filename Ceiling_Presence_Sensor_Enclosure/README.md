# Recessed Ceiling Presence Sensor Enclosure (Philips Ø 90 mm / Ø 80 mm SDK)

Ultra-low-profile, 100% support-free recessed drywall (SDK) ceiling enclosure matched 1:1 to **Philips LED Recessed Downlight (`9290032748`, `Ø 90 mm` trim / `Ø 80 mm` cutout / `35 mm` depth)** for the **50.0 mm circular 4-layer ESP32-C6 Presence + Air Quality Sensor PCB** ([vyzirac-cz/ceiling-presence-sensor](https://github.com/vyzirac-cz/ceiling-presence-sensor)).

## Visual Gallery

| Room-Facing Trim Bezel (`Ø 90 mm × 4 mm`) | Exploded Assembly (`Bezel + 50mm PCB + Body + 2× Clips`) |
| :---: | :---: |
| ![Front Bezel Room View](renders/01_front_bezel_room_view.png) | ![Exploded Assembly](renders/04_exploded_assembly.png) |

| Front Bezel Interior (`4× M2.5 Standoffs + Bayonet Lugs`) | Assembled Bidirectional `35°` PETG Cam-Skis (`Ø 93 mm` Span, Easy Pull-Out) |
| :---: | :---: |
| ![Front Bezel Interior](renders/02_front_bezel_inside.png) | ![Assembled Clips](renders/03_ceiling_body_iso.png) |

---

## Ready-to-Print `.3mf` (Prusa CORE One)

| Project File | Nozzle | Filament | Parts Included | Verified Time | Filament Weight | Key Embedded Settings |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| [**Ceiling_Presence_Sensor_Enclosure_PETG_COREONE_06.3mf**](Ceiling_Presence_Sensor_Enclosure_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` *(non-HF ObXidian, `M862.1 P0.6 A0 F0`)* | `Prusament PETG @COREONE 0.6` | `Front_Bezel` + `Ceiling_Body` + `2× SDK_Spring_Clip` | **1h 25m 54s** | **47.64 g** | `0.25mm STRUCTURAL`, `3` perimeters, `20%` infill, **`0` supports**, custom `210 °C` 5-pass brush wipe |

> **Important:** Open the `.3mf` in PrusaSlicer via **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop) — never **Import / Add geometry only**.

---

## Parts & CAD Files

- **Interactive 3D STL Previews:**
  - [`stl/Front_Bezel.stl`](stl/Front_Bezel.stl) — `90.00 × 90.00 × 14.50 mm` (`23.32 cm³`), exact `Ø 90 mm` match to Philips downlights, printed room-face down at `Z = 0`.
  - [`stl/Ceiling_Body.stl`](stl/Ceiling_Body.stl) — `78.00 × 77.60 × 26.00 mm` (`18.44 cm³`), drops cleanly into `Ø 80 mm` Philips hole saw cutouts (`26 mm` depth < `35 mm` spec).
  - [`stl/SDK_Spring_Clip.stl`](stl/SDK_Spring_Clip.stl) — `11.20 × 21.00 × 8.20 mm` (`0.49 cm³`, print `2×`), bidirectional `35°` PETG cam-ski printed **flat on `Z = 0`** (continuous XY perimeters along the bow, zero hooks).
- **Exact NURBS STEP:** [`step/Front_Bezel.step`](step/Front_Bezel.step) · [`step/Ceiling_Body.step`](step/Ceiling_Body.step) · [`step/SDK_Spring_Clip.step`](step/SDK_Spring_Clip.step)
- **Parametric FreeCAD Source:** [`cad/build_enclosure.py`](cad/build_enclosure.py) · [`cad/ceiling_enclosure.FCStd`](cad/ceiling_enclosure.FCStd)

---

## Key Engineering Features

- **Zero-Interference Fitment Verified (`0.0000 mm³` overlap):** mathematically checked in FreeCAD against the exact `Ø 50.0 × 1.6 mm` PCB, `U4` PIR (`EKMC1603111`), `U5` 24 GHz radar (`HLK-LD2410C`), `U6` lux (`VEML7700-TT`), optional `U7`/`U8` (`SCD41`/`SGP41`), and `J1` + removable 2×4 pass-through clamp.
- **RF-Transparent 24 GHz Radome:** solid `1.25 mm` PETG face over `HLK-LD2410C` (no visible radar cutout).
- **Precision Optical & Airflow Cutouts:** `Ø 11.6 mm` chamfered PIR dome aperture (dome sits `0.3 mm` proud), `Ø 4.5 mm` VEML7700 lux pinhole, and 3 discreet `1.8 × 18 mm` convection slots directly over `SCD41` CO₂ and `SGP41` VOC sensors.
- **Bidirectional `35°` PETG Cam-Ski Clips (Easy Pull-Out, Zero Hooks):** 2× flat-printed `SDK_Spring_Clip` bow springs lock into recessed T-slot sockets on `Ceiling_Body` (continuous XY perimeters along the bow → zero Z-layer snapping). Push UP into an `Ø 80 mm` SDK hole and the `33°` upper ramp compresses smoothly inside `Ø 79 mm`, snapping open to **`Ø 93 mm`** behind `12.5 mm` drywall. Pull DOWN to service and the smooth `35°` lower release ramp (tucked tip inside `Ø 79 mm`) cams the bows gently inward so the sensor glides out without ever catching or crumbling drywall! Bonus: `Ø 4.0 mm` pivot bores are retained for optional steel downlight springs.

---

## Hardware BOM & Assembly

| Qty | Part | Spec |
| :-: | :--- | :--- |
| 1 | `Front_Bezel` + `Ceiling_Body` + `2× SDK_Spring_Clip` | Printed in matte/white **Prusament PETG** (`47.64 g`) |
| 4 | `M2.5 × 6 mm` screws | Self-tapping into the `Ø 2.2 mm` pilot bores (`H1`–`H4`) on `Front_Bezel` |
| 1 | 50 mm Presence Sensor PCB | [vyzirac-cz/ceiling-presence-sensor](https://github.com/vyzirac-cz/ceiling-presence-sensor) |

1. Drop the `50.0 mm` PCB face-down into `Front_Bezel` (PIR dome aligns into the `Ø 11.6 mm` recess) and fasten with `4× M2.5 × 6 mm` screws.
2. Slide the 2 flat-printed `SDK_Spring_Clip` feet into the opposing T-slot sockets on `Ceiling_Body`.
3. Plug the 24 V pass-through clamp onto `J1`, lock `Front_Bezel` onto `Ceiling_Body` with a `20°` bayonet twist, and push straight up into the `Ø 80 mm` SDK ceiling cutout until flush. To remove later, simply pull gently downward — the `35°` lower ramps compress smoothly and release cleanly!
