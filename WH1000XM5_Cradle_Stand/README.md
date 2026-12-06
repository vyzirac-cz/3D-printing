# Sony WH-1000XM5 Desktop Cradle Stand (FreeCAD + USB-C Cable Routing)

A compact, sculptural, support-free desktop earcup cradle designed specifically for the **Sony WH-1000XM5** in **FreeCAD 1.1.4**. Unlike tall headband hangers that compress the XM5's soft cushion or stress its sliding arms, this low-profile dock cradles both earcups upright at a gentle `6°` ergonomic lean with symmetric underside USB-C / 3.5 mm cable routing and recessed corner spots for stick-on rubber feet.

| Front-Right Isometric | Rear Undercut & Cable Exits | Right Side Profile |
| :---: | :---: | :---: |
| ![Hero Iso](renders/01_hero_iso.png) | ![Rear Undercut](renders/02_rear_undercut_iso.png) | ![Side Profile](renders/03_side_profile.png) |

| Top View (Pockets & Plug Wells) | Bottom View (Channels & Feet) | Virtual XM5 + USB-C Fitment Check |
| :---: | :---: | :---: |
| ![Top Pockets](renders/04_top_pockets.png) | ![Bottom Channels](renders/05_bottom_channels_feet.png) | ![Fitment Check](renders/06_fitment_xm5_usbc.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `HF0.4` Brass CHT & `0.6` ObXidian)

Open any `.3mf` below in **PrusaSlicer** using **File → Open Project (`Ctrl+O`)** (or choose **Open as project** when dragging into PrusaSlicer — do not use *Import geometry only*). Printer (`HF0.4` High Flow CHT or `0.6` standard non-HF ObXidian), filament, per-object guardrails (`3` perimeters, `15%` gyroid, rear Z-seam, zero supports), custom `210 °C` nozzle brush cleaning G-code, and thumbnails are all embedded and verified standalone via `prusa-slicer`.

| Project File | Nozzle | Material | Print Time | Weight | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_04.3mf`](./WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_04.3mf)** | `HF0.4` (CHT) | Alzament Basic PLA | **5h 01m** | **157.0 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, rear seam, no supports, `210 °C` brush wipe |
| **[`WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_06.3mf`](./WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_06.3mf)** | `0.6` (ObXidian) | Alzament Basic PLA | **4h 22m** | **189.2 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, rear seam, no supports |
| **[`WH1000XM5_Cradle_Stand_PETG_COREONE_04.3mf`](./WH1000XM5_Cradle_Stand_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Prusament PETG | **5h 09m** | **158.3 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, rear seam, no supports, `210 °C` brush wipe |
| **[`WH1000XM5_Cradle_Stand_PETG_COREONE_06.3mf`](./WH1000XM5_Cradle_Stand_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Prusament PETG | **4h 21m** | **190.7 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, rear seam, no supports |

*(For **Alzament Basic PLA** on the Prusa CORE One, open the top chamber vent. Matte black PLA or Matte PETG gives the closest match to the black Sony WH-1000XM5 finish.)*

---

## Parts & Files

- **[`stl/WH1000XM5_Cradle_Stand.stl`](./stl/WH1000XM5_Cradle_Stand.stl)** — Watertight mesh (`47,336` facets, `114.0 × 106.0 × 76.0 mm`), oriented flat at `Z = 0` for immediate slicing (click to open GitHub's interactive 3D viewer).
- **[`step/WH1000XM5_Cradle_Stand.step`](./step/WH1000XM5_Cradle_Stand.step)** — Exact NURBS STEP export for maximum curve fidelity in PrusaSlicer or CAD.
- **[`cad/WH1000XM5_Cradle_Stand.FCStd`](./cad/WH1000XM5_Cradle_Stand.FCStd)** — FreeCAD 1.1.4 solid document.
- **[`cad/build_wh1000xm5_stand.py`](./cad/build_wh1000xm5_stand.py)** — Self-contained parametric FreeCAD generator with built-in virtual WH-1000XM5 + USB-C plug zero-interference verification (`0.0000 mm³`).

---

## Design & Fitment Details

- **Compact Footprint:** `114.0 × 106.0 × 76.0 mm` with `1.0 mm × 45°` bottom perimeter chamfer (prevents elephant's foot) and a sculpted support-free rear undercut (`≤ 18.1°` rear belly overhang).
- **Sony WH-1000XM5 Pockets:** Dual contoured earcup cavities (`47.5 mm` wide × `85.0 mm` long for `~102 × 80 × 44.5 mm` earcups, `6°` backward lean, `2°` upward draft, `6.0 mm` center septum, `4.2 mm` signature front vertical split) with smooth filleted upper rims.
- **USB-C Charging Pass-Through (Symmetric):** Both pockets include a `16.0 × 32.0 mm` vertical plug relief well (`30.0 mm` vertical drop from earcup floor to desk — fits straight or 90° USB-C plugs without stressing the port) flowing into `8.0 mm` wide × `10.0 mm` tall 45°-peaked rear exit channels (100% support-free). Headphones can be docked facing either direction, and wired 3.5 mm audio cables fit the opposite side cleanly.
- **Anti-Slip Rubber Feet (Optional BOM):** Four corner underside recesses (`Ø 12.5 mm × 1.2 mm` deep) sized for standard stick-on `Ø 10–12 mm` silicone/rubber bumper pads (widely available at IKEA, Alza, Hornbach, or hardware stores).

---

## Manual Print Settings (If Slicing from STL/STEP)

- **Orientation:** Upright, flat base on `Z = 0`.
- **Supports:** **None** (rear belly `≤ 18.1°`, underside cable channels have 45° peaked roofs).
- **Layers & Shells:** `0.20 mm` (`0.4 mm` nozzle) or `0.25 mm` (`0.6 mm` nozzle), **3 perimeters**, **15% Gyroid infill**, **Seam position: Rear**.
- **Optional Finish:** Enable **Fuzzy Skin** (outside walls only, `0.2 mm` point distance / `0.1 mm` thickness) on PLA/PETG for a subtle matte grip texture matching the WH-1000XM5 matte black shell.
