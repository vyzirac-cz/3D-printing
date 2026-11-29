# Lash Lift 3D Printing Training Kit (Giant 5.5× Shields, Teaching Lashes & Silicone Mold)

A complete, parametric **FreeCAD** 3D-printing kit for teaching and demonstrating **lash lift techniques** (classic C-curl, D-curl/Teardrop, L-curl/Flat Korean, and Hybrid L/M lift). Designed and print-tested on a **Prusa CORE One** (`0.4 mm` and `0.6 mm` nozzles).

> **Quick tip for browsing on GitHub:** Click any **`.stl`** link in the tables below to open GitHub's **interactive 3D viewer** right in your browser. Download the **`.step`** files for maximum curve precision in PrusaSlicer, or grab the ready-to-slice **`.3mf`** project.

---

## Visual Overview

| 4 Exact Cross-Section Profiles | 5 Giant Curved-Arch Shields (5.5×) |
| :---: | :---: |
| ![4 Exact Profiles](renders/03_shields_profiles.png) | ![Curved Shields](renders/02_shields_iso.png) |

| Magnetic Split-in-Half Shields (Live Cross-Section Demo) | Engraved Curved-Flap Logo (`0.8 mm` Deboss) |
| :---: | :---: |
| ![Magnetic Split](renders/06_magnetic_split_closeup.png) | ![Logo Close-Up](renders/05_logo_closeup.png) |

| Teaching Lashes (C-Curl + L/M-Curl) | Zero-Undercut 2-Part Silicone Mold |
| :---: | :---: |
| ![Lashes](renders/01_lashes_closeup.png) | ![Mold](renders/04_mold_closeup.png) |

---

## What You Need (Bill of Materials)

| Component | Recommended Spec | Quantity | Notes |
| :--- | :--- | :--- | :--- |
| **Shields & Static Lashes** | **Matte PLA** | ~300–500 g | Matte finish avoids glare under salon/classroom lights |
| **Bendable Teaching Lash** | **TPU `85A`** | ~7 g / lash | `85A` bends effortlessly with wire; `96A` is stiffer and tends to spring back |
| **Magnets (Split Shields)** | **Neodymium disc `Ø 10 × 2 mm`** (`~1.3 kg` pull, e.g. Unimagnet `KT-10-02-N`) | 4 per shield (16 for all 4) | Fits the snug `Ø 10.15 × 2.15 mm` pockets |
| **Wire Core (TPU Lash)** | **`2.0 mm` aluminum bonsai/craft wire** *(best)* or stripped **`2.5 mm²` solid copper (`CY 2,5`, `Ø 1.78 mm`)** | ~100 mm / lash | Avoid steel wire (springs back instead of holding curl) |
| **Split PLA Lash Pins** | Standard **`1.75 mm` filament** snippets + CA superglue | 3 short pins / lash | Fits the `1.85 mm` alignment holes |
| **Silicone Casting (Optional)** | 2-part platinum silicone (Shore `10A–20A`) + mold release spray + clamps | ~160 ml / shield | For casting soft, realistic giant silicone shields |

---

## Files & Interactive 3D Previews

### 1. Giant 5.5× Curved-Arch Shields (Solid, Upright `Z = 0` Base)
All shields follow a concave eyelid arch (`135 mm` radius) with a crisp `6 mm` upper flap and `0.8 mm` engraved logo.

| Profile | 3D Preview | Precision Slicing | Dimensions (mm) | Curl / Use Case |
| :--- | :---: | :---: | :---: | :--- |
| **Classic Round** | [STL](stl/Shield_Round.stl) | [STEP](step/Shield_Round.step) | `204.7 × 61.1 × 85.0` | Semicircular barrel — classic C-curl |
| **Teardrop** | [STL](stl/Shield_Teardrop.stl) | [STEP](step/Shield_Teardrop.step) | `196.2 × 53.2 × 85.0` | Tall, slim semi-ellipse — lifted D-curl |
| **Flat (Korean / L-curl)** | [STL](stl/Shield_Flat_Korean.stl) | [STEP](step/Shield_Flat_Korean.step) | `200.3 × 55.2 × 85.0` | Vertical flat front with rounded shoulders |
| **Hybrid (Slanted Ramp)** | [STL](stl/Shield_Hybrid.stl) | [STEP](step/Shield_Hybrid.step) | `207.0 × 61.2 × 85.0` | Wide base + straight slanted inward ramp — L/M lift |
| **Compensator Strip** | [STL](stl/Shield_Compensator.stl) | [STEP](step/Shield_Compensator.step) | `170.5 × 29.5 × 30.0` | Arch-matched demonstration strip with end grip tabs |

### 2. Magnetic Split-in-Half Shields (For Live Cross-Section Demos)
Split cleanly down the center (`X = 0`, between letters so no character is sliced) with **2 × `Ø 10.15 × 2.15 mm` pockets per half** (`0.4 mm × 45°` entry bevel). Pop open to show students the exact side profile, then snap back together!

| Profile | Left Half (`STL` / `STEP`) | Right Half (`STL` / `STEP`) |
| :--- | :---: | :---: |
| **Classic Round** | [STL](stl/Shield_Round_Split_L.stl) · [STEP](step/Shield_Round_Split_L.step) | [STL](stl/Shield_Round_Split_R.stl) · [STEP](step/Shield_Round_Split_R.step) |
| **Teardrop** | [STL](stl/Shield_Teardrop_Split_L.stl) · [STEP](step/Shield_Teardrop_Split_L.step) | [STL](stl/Shield_Teardrop_Split_R.stl) · [STEP](step/Shield_Teardrop_Split_R.step) |
| **Flat (Korean / L-curl)** | [STL](stl/Shield_Flat_Korean_Split_L.stl) · [STEP](step/Shield_Flat_Korean_Split_L.step) | [STL](stl/Shield_Flat_Korean_Split_R.stl) · [STEP](step/Shield_Flat_Korean_Split_R.step) |
| **Hybrid (Slanted Ramp)** | [STL](stl/Shield_Hybrid_Split_L.stl) · [STEP](step/Shield_Hybrid_Split_L.step) | [STL](stl/Shield_Hybrid_Split_R.stl) · [STEP](step/Shield_Hybrid_Split_R.step) |

### 3. Enlarged Teaching Lashes (`150 mm` Arc, `12.0 → 1.8 mm`)
| Part | 3D Preview | Precision Slicing | Ready Project | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Flexible C-Curl (TPU `85A`)** | [STL](stl/Lash_Flexible_TPU.stl) | [STEP](step/Lash_Flexible_TPU.step) | [3MF (CORE One HF0.6)](Lash_Flexible_TPU_85A_COREONE_06.3mf) | `2.4 mm` internal wire channel (`≥ 1.2 mm` wall) |
| **Split C-Curl Half A (PLA)** | [STL](stl/Lash_Solid_Half_A.stl) | [STEP](step/Lash_Solid_Half_A.step) | — | Flat cut face on `Z = 0`, 3 × `1.85 mm` pin holes |
| **Split C-Curl Half B (PLA)** | [STL](stl/Lash_Solid_Half_B.stl) | [STEP](step/Lash_Solid_Half_B.step) | — | Mirror half, support-free |
| **Split L/M-Curl Half A (PLA)** | [STL](stl/Lash_LM_Curl_Half_A.stl) | [STEP](step/Lash_LM_Curl_Half_A.step) | — | Flat root bend + upright shaft (pairs with Hybrid shield) |
| **Split L/M-Curl Half B (PLA)** | [STL](stl/Lash_LM_Curl_Half_B.stl) | [STEP](step/Lash_LM_Curl_Half_B.step) | — | Mirror half, support-free |

### 4. 2-Part PLA Silicone Casting Mold (Hybrid Shield)
Zero-undercut 2-part mold (`239.0 × 93.2 × 91.0 mm`, fits Prusa CORE One bed) with 4 corner alignment keys (`6.0 / 6.2 mm`), `8 mm` pour funnel, and 2 × `2.5 mm` air vents.

| Part | 3D Preview | Precision Slicing |
| :--- | :---: | :---: |
| **Mold Part A (Cavity Block)** | [STL](stl/Shield_Mold_PartA.stl) | [STEP](step/Shield_Mold_PartA.step) |
| **Mold Part B (Flat Keyed Lid)** | [STL](stl/Shield_Mold_PartB.stl) | [STEP](step/Shield_Mold_PartB.step) |

---

## Tested Print Settings (PrusaSlicer / Prusa CORE One)

### Giant Shields & Magnetic Split Shields (Matte PLA)
- **Orientation:** Stand upright on the flat `Z = 0` base (`5 mm` brim optional).
- **Layer height:** `0.15–0.20 mm` (or `0.25 mm` on a `0.6 mm` nozzle; *Variable Layer Height* makes the curved barrel extra smooth).
- **Perimeters & Infill:** **3 perimeters**, **10–15% Gyroid**, **4 top / 4 bottom layers**.
- **Perimeter generator:** **Arachne** (keeps the `0.8 mm` engraved logo crisp even on a `0.6 mm` nozzle).
- **Z-Seam placement (Important for Split Shields!):** Use **Seam Painting (`P`)** to paint a vertical **Enforce (green)** line down the outer back corner and **Blocker (red)** on the flat `X = 0` magnet mating face so zero seam blobs interfere with the magnetic snap.

### Bendable Lash (`85A` TPU — Ready-to-Print `.3mf` Included!)
Open [Lash_Flexible_TPU_85A_COREONE_06.3mf](Lash_Flexible_TPU_85A_COREONE_06.3mf) directly in PrusaSlicer, or apply these settings manually:
- **Bed prep (Critical):** Apply a thin layer of **Kores glue stick or Magigoo** on smooth/satin PEI before printing TPU so it doesn't bond permanently to the sheet.
- **Orientation:** **Flat on its side** (`X rotation = 90°`, only `60 layers` / `12 mm` tall — eliminates tall-tower wobble).
- **Supports:** **Snug**, **On build plate only** *(never inside the wire channel!)*, **Top contact Z distance = `0.28 mm`**, **XY separation = `0.9 mm`**, **Top interface layers = `0`** so supports peel off cleanly with flush cutters.
- **Speeds (`85A` must print slow & steady):** `15 mm/s` first layer, `18–25 mm/s` perimeters/infill/supports, **Max volumetric speed = `2.0 mm³/s`**.
- **Structure:** `2` perimeters, `15%` Gyroid, `5 mm` brim (~45 min, ~7 g). *(Printing 2 copies at once improves tip cooling.)*

### Split Matte PLA Lashes & 2-Part Silicone Mold
- **Split PLA Lashes:** Already oriented flat cut-face down on `Z = 0`, zero supports, `0.12 mm` layers.
- **Silicone Mold (PLA):** `0.10–0.12 mm` layers, **3–4 perimeters** against leaks; clamp firmly and apply mold-release spray before pouring silicone.

---

## Assembly Guide

1. **Gluing Magnets into Split Shields (Self-Aligning Polarity Trick):**
   - Put a small drop of CA superglue into the 2 pockets of the **Left half** and press two `Ø 10 × 2 mm` magnets flush using a flat block of wood/plastic (flip the polarity of the top magnet vs. the bottom magnet so the shield can never snap together upside-down!).
   - Once cured, snap the 2 mating magnets onto the Left half, mark their outward-facing sides with a permanent marker, then glue them (marked side inward into the pocket) into the **Right half**.
2. **Inserting Wire into the `85A` TPU Lash:**
   - Cut **`2.0 mm` aluminum bonsai wire** (or stripped `2.5 mm²` copper wire) to **`~100 mm`**.
   - Round the tip slightly with pliers/sandpaper so it won't snag the TPU, add a tiny drop of dish soap if snug, push it in from the open base until it hits the internal stop, and seal the base with a drop of superglue or hot glue.
3. **Assembling Split PLA Lashes:**
   - Cut 3 tiny pieces of `1.75 mm` filament (`~4–5 mm` long for the base hole, `~3 mm` middle, `~1.5 mm` upper), dry-fit both halves together, then bond with CA superglue.

---

## Customizing in FreeCAD (Swap Logo or Dimensions)

Everything is generated parametrically from [cad/generate_models.py](cad/generate_models.py) and saved in [cad/LaLume_Lash_Training_Kit.FCStd](cad/LaLume_Lash_Training_Kit.FCStd):

- **Change dimensions / magnet size / arch radius:** Edit the `PARAMS` dictionary at the top of [cad/generate_models.py](cad/generate_models.py).
- **Use your own logo (or remove it):** Replace [cad/klash_logo_bold.svg](cad/klash_logo_bold.svg) with your own vector SVG (or remove/rename it to generate clean unbranded shields).
- **Regenerate all `.step`, `.stl`, and `.FCStd` files headless:**
  ```bash
  freecadcmd cad/generate_models.py
  # or with Flatpak FreeCAD:
  flatpak run --command=FreeCADCmd org.freecad.FreeCAD cad/generate_models.py
  ```
