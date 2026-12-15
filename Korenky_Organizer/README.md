# Korenky Organizer — Nested Modular Spice Drawer System (`34 × 34 mm` PETG Snap-Grid Lock)

Space-saving modular drawer organizer for **Pepco square glass spice jars (`46 × 46 mm` body, `Ø 47 mm` bamboo cap)** with nested `114 mm` row-to-row pitch (`210 mm` wide, 4 jars per module) and a redesigned **support-free `34 × 34 × 2.90 mm` PETG Snap-Grid Square** locking system (`+0.0 mm` added height, positive X + Y + Z click-lock with active spring preload).

---

## Visual Gallery

| 1. `34 × 34 × 2.90 mm` PETG Snap-Grid Square | 2. Underside Pockets & Exploded Snap-In |
| :---: | :---: |
| ![PETG Snap-Grid Square](./renders/01_snapgrid_square_detail.png) | ![Underside Pockets & Snap-In](./renders/02_underside_pockets_and_snap.png) |

| 3. `45°` Z-Lock Cross-Section (0 Supports) | 4. `2×2` Modular Array (`16` Pepco Jars) |
| :---: | :---: |
| ![45° Z-Lock Cross-Section](./renders/03_cross_section_latch_mechanism.png) | ![2x2 Modular Array](./renders/04_assembly_2x2_and_bottles.png) |

| 5. Modular Width Family (`4-Slot` + `2-Slot` + `1-Slot` Side-Only) |
| :---: |
| ![Modular Width Family 4+2+1](./renders/05_modular_family_4_2_1.png) |

---

## Why the Snap-Grid Square Lock Replaces the Old `14 mm` T-Slot Clip

- **One universal `90°`-symmetric PETG connector:** [`Korenky_SnapGrid_Square.stl`](./stl/Korenky_SnapGrid_Square.stl) (`34 × 34 × 2.90 mm`, `5.9×` larger footprint than the legacy `14 × 14 × 2 mm` bowtie) locks both **front-to-back (`114 mm` pitch)** and **side-to-side (`210 mm` pitch)** seams in any rotation.
- **Positive X, Y, and Z retention (zero rattle):** `8` cantilevered PETG spring arms (`1.30 mm` wall = exact `2` perimeters on a `0.6 mm` nozzle, `~1.48%` snap strain — nearly `3×` below PETG yield) engage `45°` V-detent grooves with `+0.85 mm` undercut and **`0.05 mm` active spring preload** (`0.10 mm` XY pocket clearance). Connectors never fall out when lifting the rack from a drawer.
- **100% support-free (`0` overhangs > 45°, `0` long bridges):** Open-top front pockets eliminate front-lip bridging completely (still keeping `30 mm` = `65%` front-stop support per jar), while rear and side pockets use `45°` self-supporting vaulted ceilings (`12–21 mm` max bridge span, `7–11 mm` clear above the connector).
- **`+0.0 mm` drawer height penalty:** `2.90 mm` square thickness stays strictly below the `3.00 mm` minimum ramp height with `0.0000 mm³` collision against all 4 Pepco jars.

---

## Ready-to-Print `.3mf` Projects (`Prusa CORE One` — `0.6 mm ObXidian`, PETG)

> [!IMPORTANT]
> Open every `.3mf` in PrusaSlicer via **File → Open Project (`Ctrl+O`)** (or select **Open as project** on drag-and-drop) — never **Import / Add geometry only** — so the embedded non-HF `0.6 mm` ObXidian nozzle, `Prusament PETG`, zero-support, and custom `210 °C` nozzle brush cleaning settings load automatically.

| Project File | Nozzle / Profile | Filament | Contents | Verified Time | Filament Weight | Key Embedded Settings |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| [**`Korenky_Organizer_Nested_PETG_COREONE_06.3mf`**](./Korenky_Organizer_Nested_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` (non-HF `F0`) / `0.25mm STRUCTURAL` | `Prusament PETG @COREONE 0.6` | `1×` 4-slot module (`210 × 115 × 29.75 mm`, `8×` pockets) | `2h 44m` | `113.9 g` | `2` perimeters, `15%` Gyroid, `0` supports, `0.15 mm` elephant-foot comp., `210 °C` brush wipe |
| [**`Korenky_Organizer_Nested_2Slot_PETG_COREONE_06.3mf`**](./Korenky_Organizer_Nested_2Slot_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` (non-HF `F0`) / `0.25mm STRUCTURAL` | `Prusament PETG @COREONE 0.6` | `1×` 2-slot module (`105 × 115 × 29.75 mm`, `6×` pockets: `1` front/back @ `X=52.5`, `2` left/right) | `1h 32m` | `60.1 g` | `2` perimeters, `15%` Gyroid, `0` supports, `0.15 mm` elephant-foot comp., `210 °C` brush wipe |
| [**`Korenky_Organizer_Nested_1Slot_PETG_COREONE_06.3mf`**](./Korenky_Organizer_Nested_1Slot_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` (non-HF `F0`) / `0.25mm STRUCTURAL` | `Prusament PETG @COREONE 0.6` | `1×` 1-slot module (`52.5 × 115 × 29.75 mm`, **`4×` side-only pockets**: left & right edges only) | `59m` | `35.5 g` | `2` perimeters, `15%` Gyroid, `0` supports, `0.15 mm` elephant-foot comp., `210 °C` brush wipe |
| [**`Korenky_SnapGrid_Squares_8x_PETG_COREONE_06.3mf`**](./Korenky_SnapGrid_Squares_8x_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` (non-HF `F0`) / `0.25mm STRUCTURAL` | `Prusament PETG @COREONE 0.6` | `8×` Snap-Grid Squares (`34 × 34 × 2.90 mm`) | `42m` | `16.3 g` | `3` perimeters (100% solid springs/ribs), `0` supports, `0.15 mm` elephant-foot comp., `210 °C` brush wipe |
| [**`Korenky_Combo_1xModule_4xSquares_PETG_COREONE_06.3mf`**](./Korenky_Combo_1xModule_4xSquares_PETG_COREONE_06.3mf) | `Prusa CORE One 0.6 nozzle` (non-HF `F0`) / `0.25mm STRUCTURAL` | `Prusament PETG @COREONE 0.6` | `1×` 4-slot Module + `4×` Snap-Grid Squares (single plate) | `3h 05m` | `122.0 g` | Per-object guardrails (`2` perims module, `3` perims squares), `0` supports, `210 °C` brush wipe |

---

## Parts & Source Files

- **Watertight STLs (GitHub 3D preview):**
  - [`stl/Korenky_Organizer_Nested.stl`](./stl/Korenky_Organizer_Nested.stl) — `4-slot` (`210 mm` wide) nested module with `8×` Snap-Grid pockets
  - [`stl/Korenky_Organizer_Nested_2Slot.stl`](./stl/Korenky_Organizer_Nested_2Slot.stl) — `2-slot` (`105 mm` wide) nested module with `6×` Snap-Grid pockets (`1` front/back @ `X=52.5` + `2` left/right)
  - [`stl/Korenky_Organizer_Nested_1Slot.stl`](./stl/Korenky_Organizer_Nested_1Slot.stl) — `1-slot` (`52.5 mm` wide) nested module with `4×` **side-only** Snap-Grid pockets (left & right edges only, intact continuous front/back)
  - [`stl/Korenky_SnapGrid_Square.stl`](./stl/Korenky_SnapGrid_Square.stl) — Universal `34 × 34 × 2.90 mm` PETG Snap-Grid Square connector
- **Exact NURBS STEP Exports:**
  - [`step/Korenky_Organizer_Nested.step`](./step/Korenky_Organizer_Nested.step)
  - [`step/Korenky_Organizer_Nested_2Slot.step`](./step/Korenky_Organizer_Nested_2Slot.step)
  - [`step/Korenky_Organizer_Nested_1Slot.step`](./step/Korenky_Organizer_Nested_1Slot.step)
  - [`step/Korenky_SnapGrid_Square.step`](./step/Korenky_SnapGrid_Square.step)
- **Parametric FreeCAD CAD & Studio Renderer:**
  - [`cad/build_korenky_snapgrid.py`](./cad/build_korenky_snapgrid.py) — Self-contained parametric FreeCAD build + mathematical zero-interference verification
  - [`cad/Korenky_Organizer_SnapGrid.FCStd`](./cad/Korenky_Organizer_SnapGrid.FCStd) — FreeCAD document containing both solids
  - [`cad/render_snapgrid_studio.py`](./cad/render_snapgrid_studio.py) — Per-pixel Z-buffered studio gallery renderer

---

## Recommended Print Settings & Assembly

| Setting | Value |
| :--- | :--- |
| **Material** | **PETG** (required for elastic snap-fit spring arms; PLA is too brittle for repeated flexing) |
| **Nozzle** | `0.6 mm` ObXidian (standard non-HF, `M862.1 P0.6 A0 F0`) — also prints cleanly on `0.4 mm` |
| **Layer Height** | `0.25 mm` (`STRUCTURAL`) |
| **Perimeters** | `2` (module), `3` (Snap-Grid Squares so `1.30 mm` spring beams are 100% solid loops) |
| **Infill** | `15%` Gyroid |
| **Supports / Brim** | **None (`0`)** |
| **Elephant-Foot Comp.** | `0.15 mm` (keeps `Z = 0` entry chamfers crisp) |

### Assembly
1. Place two modules flat on a table (either front-to-back nested at `114 mm` pitch, or side-by-side at `210 mm` pitch), or flip them upside down.
2. Align a `34 × 34 mm` PETG Snap-Grid Square over the shared `34.2 × 34.2 mm` pocket (any `90°` rotation works).
3. Press straight in with your thumb until all `8` spring teeth **click** flush at `Z = 0`.
4. To reconfigure, push the front squares out from above through the open front pocket or hook a finger/tool through the `2×2` center grid windows.
