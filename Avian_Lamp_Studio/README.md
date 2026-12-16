# Avian Lamp Studio — Browser-Based Parametric E14 Lamp & SpiralHybrid G-code Generator

**Live Web App:** [https://avian-lamp-studio.pages.dev/](https://avian-lamp-studio.pages.dev/)

Design custom 3D-printable sculptural E14 table lamps directly in your browser at 60 FPS — with **zero CAD skills**, **zero installation**, and **100% client-side watertight STL & Prusa CORE One `SpiralHybrid` G-code export**!

## Features
- **3 Print-Validated Procedural Engines & 11 Presets:**
  - **Spiral & Silk:** `Owl`, `Swift`, `Heron`, `Albatross`, `Swan`, `Crane`, `Osprey` (organic varying-height `C¹` raised-cosine silk ribs + multi-frequency modulation)
  - **Anti-Hotspot Louvers:** `Falcon` (`72` adaptive louver ribs cutting mid-height bulb glare by `-32%`)
  - **Flower Petals:** `Flamingo Bud`, `Flamingo Crown`, `Flamingo Bloom` (mirror-symmetric `D_n` blooming petals with chevron feather veins)
- **Live Beer-Lambert Backlit PETG Glow Simulation:** Toggle `2700K Warm`, `2200K Amber`, `4000K Neutral`, `Studio Clay`, `Overhang Audit` (true surface-normal heatmap), and `50% Cutaway` showing the E14 LED bulb throat & hidden bayonet hub.
- **Universal Ø98 mm Flush Bayonet:** Every generated shade fits 100% flush onto the single universal [`Nest_FlushBase_E14`](../Owl_Lamp/README.md) (`Ø 98 × 17.4 mm`, `45°` self-supporting helical ramp bayonet + child-proof recessed M3 bottom cover).
- **Direct Client-Side Exports:**
  - **Watertight `ClickLock.stl`** (hidden 3-lug bayonet bore at `z = 0..2.2 mm`; hollow `0.72 mm` normal-compensated shell for flower shades)
  - **Watertight `SpiralVase.stl`** (pure closed solid for Vase Mode on any printer)
  - **Prusa CORE One `SpiralHybrid` `.gcode`** (`0.6 mm` ObXidian `F0` & `HF0.4` CHT `F1`, Prusament PETG, `210 °C` brush wipe): solid 3-lug bayonet (`0–2.2 mm`, Archimedes spiral infill) → true `0`-retraction Spiral Vase (`2.2 mm → top`) → clean `0.0%` flow-step freestanding flower petals, with automatic `0.82 mm` Wide-Bead Rescue for steep overhangs!

## Local Run
```bash
cd Avian_Lamp_Studio
python3 -m http.server 8787
# Open http://127.0.0.1:8787/
```
