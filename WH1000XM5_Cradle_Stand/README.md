# Sony WH-1000XM5 Single-Earcup Desktop Dock (FreeCAD + Swappable USB-C Inserts)

A compact, sculptural, support-free desktop dock for the **Sony WH-1000XM5** designed in **FreeCAD 1.1.4** after the single-earcup cradle form factor (`De9IXMiDpSN`), calibrated to Crutchfield's lab-measured WH-1000XM5 earcup dimensions (`102.0 × 80.7 × 51.4 mm`). One contoured rear bowl (`85.0 × 54.5 mm`) cradles the **right (charging) earcup** upright at a `28°` ergonomic lean without pinching the cushion while the **left earcup** rests naturally against the smooth `42°` sloped front ramp.

A single narrow center cable slot (`4.6 mm`) lets you slide a normal USB-C cable sideways into a **modular swappable USB-C collar bay** at the bottom of the earcup bowl — so you can test or swap cable boot sizes in a 10-minute (~2 g) insert without ever reprinting the main stand.

| Front-Right Isometric (with Insert) | Rear Undercut & Peaked Cable Exit | Right Side Profile |
| :---: | :---: | :---: |
| ![Hero Iso](renders/01_hero_iso.png) | ![Rear Undercut](renders/02_rear_undercut_iso.png) | ![Side Profile](renders/03_side_profile.png) |

| Top View (Single Bowl & Swappable Bay) | Bottom View (Channel, Windows & Feet) | Virtual Sony WH-1000XM5 Docked Check |
| :---: | :---: | :---: |
| ![Top Bowl](renders/04_top_bowl_and_insert.png) | ![Bottom View](renders/05_bottom_channel_feet.png) | ![Docked Fitment](renders/06_fitment_xm5_docked.png) |

---

## Ready-to-Print PrusaSlicer Projects (`.3mf` — Prusa CORE One `HF0.4` CHT & `0.6` ObXidian)

Each `.3mf` plate includes the **main stand + all 3 swappable USB-C inserts** arranged together on the CORE One bed (printing all 3 inserts alongside the stand adds only ~6 g / ~12 min, or delete any insert you do not need).

Open via **File → Open Project (`Ctrl+O`)** (or choose **Open as project** on drag-and-drop — never *Import geometry only*). Printer (`HF0.4` High Flow CHT or `0.6` standard non-HF ObXidian), filament, per-object guardrails (`3` perimeters, `15%` gyroid, rear Z-seam, zero supports), custom `210 °C` nozzle brush cleaning G-code, and thumbnail are all embedded and verified standalone via `prusa-slicer`.

| Project File (Stand + All 3 Inserts) | Nozzle | Material | Print Time | Weight | Embedded Key Settings |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **[`WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_04.3mf`](./WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_04.3mf)** | `HF0.4` (CHT) | Alzament Basic PLA | **5h 18m** | **167.1 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, rear seam, no supports, `210 °C` brush wipe |
| **[`WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_06.3mf`](./WH1000XM5_Cradle_Stand_AlzamentPLA_COREONE_06.3mf)** | `0.6` (ObXidian) | Alzament Basic PLA | **4h 54m** | **203.5 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, rear seam, no supports |
| **[`WH1000XM5_Cradle_Stand_PETG_COREONE_04.3mf`](./WH1000XM5_Cradle_Stand_PETG_COREONE_04.3mf)** | `HF0.4` (CHT) | Prusament PETG | **5h 29m** | **168.4 g** | `0.20mm BALANCED`, `3` perimeters, `15%` gyroid, rear seam, no supports, `210 °C` brush wipe |
| **[`WH1000XM5_Cradle_Stand_PETG_COREONE_06.3mf`](./WH1000XM5_Cradle_Stand_PETG_COREONE_06.3mf)** | `0.6` (ObXidian) | Prusament PETG | **4h 55m** | **205.1 g** | `0.25mm STRUCTURAL @COREONE 0.6` (`HF=0`), `3` perimeters, `15%` gyroid, rear seam, no supports |

*(For **Alzament Basic PLA** on the Prusa CORE One, open the top chamber vent. Matte black PLA or Matte PETG matches the black Sony WH-1000XM5 finish best.)*

---

## Parts & Interactive 3D Previews

All `.stl` and `.step` files are watertight and oriented flat on `Z = 0` for immediate support-free printing. Click any **STL** link to open GitHub's interactive 3D viewer.

| Part | 3D Preview | Precision CAD | Dimensions (mm) | Purpose |
| :--- | :---: | :---: | :---: | :--- |
| **Main Dock Body** | [STL](stl/WH1000XM5_Cradle_Stand.stl) | [STEP](step/WH1000XM5_Cradle_Stand.step) | `99.0 × 118.0 × 78.0` | Single WH-1000XM5 right-earcup cradle (`85.0 × 54.5 mm`) + `42°` front ramp + modular USB-C bay |
| **USB-C Insert — Slim (`11 × 6.5 mm`)** | [STL](stl/WH1000XM5_Insert_USBC_Slim.stl) | [STEP](step/WH1000XM5_Insert_USBC_Slim.step) | `16.0 × 12.0 × 19.5` | Press-fit drop-in collar for slim USB-C boots (Sony / Apple / Anker) with friction ribs |
| **USB-C Insert — Braided (`12.5 × 7.2 mm`)** | [STL](stl/WH1000XM5_Insert_USBC_Braided.stl) | [STEP](step/WH1000XM5_Insert_USBC_Braided.step) | `16.0 × 12.0 × 19.5` | Press-fit drop-in collar for thicker braided USB-C cable boots |
| **USB-C Insert — Open Pass-Through** | [STL](stl/WH1000XM5_Insert_Open_PassThru.stl) | [STEP](step/WH1000XM5_Insert_Open_PassThru.step) | `16.0 × 12.0 × 19.5` | Wide `13.6 × 9.2 mm` sleeve for manual plug-in or magnetic USB-C adapters |

### Parametric Source
- **[`cad/WH1000XM5_Cradle_Stand.FCStd`](./cad/WH1000XM5_Cradle_Stand.FCStd)** — FreeCAD 1.1.4 document with main body and all 3 inserts.
- **[`cad/build_wh1000xm5_stand.py`](./cad/build_wh1000xm5_stand.py)** — Self-contained FreeCAD generator with virtual Sony WH-1000XM5 + USB-C plug zero-interference check (`0.0000 mm³`). If you have a non-standard USB-C boot, edit `build_swappable_insert(boot_w, boot_t)` and reprint only the ~2 g insert.

---

## Assembly & Cable Installation

1. **Pick the matching insert:** Test-fit your USB-C plug into the **Slim (`11 × 6.5 mm`)** or **Braided (`12.5 × 7.2 mm`)** collar (or use **Open Pass-Through** for manual plugging).
2. **Thread the cable:** Slide your USB-C cable sideways through the `4.6 mm` front center slot, seat the cable into the insert's side slit, and press the insert down flush into the modular bay until it stops on the bottom retention ledge.
3. **Route the tail:** Press the cable neatly into the underside `6.4 mm` rear exit groove so it exits out the back notch.
4. **Add anti-slip feet (optional):** Stick four `Ø 10 mm` silicone/rubber bumper pads or double-sided dots into the four recessed bottom corner pockets (`Ø 10.6 × 1.2 mm`).
5. **Dock your WH-1000XM5:** Drop the **right earcup** into the contoured rear bowl; the left earcup rests naturally against the sloped front ramp.
