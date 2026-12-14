# Sculptural Lamp Math Catalog & CZ Hardware Reference

## 1. Universal Flush Bayonet Architecture (All 8 Lamps Share ONE Base)

- **Single Universal Base:** `Nest_FlushBase_E14` + `Nest_BottomCover_M3` (`Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_{06,04}.3mf`) — seamless `Ø 98.0 × 17.4 mm` outer cylinder (`0` visible side seam), `45°` self-supporting helical ramp bayonet (`HubCoreR = 29.40`, `HubLedgeR = 32.00`, `3.25 → 1.25 mm`, **`0` overhangs**), `4× M3×4×5` (`OD 5.0 mm`) brass inserts (`Ø 4.3 × 8.0 mm` + `45°` cone roof), `4× ISO 4762 M3×6 / M3×8 / M3×10` recessed counterbores (`Ø 6.2 × 4.2 mm`, `2.0 mm` flange), and photo-calibrated `4.4 mm` upward S-labyrinth + `3.3 / 3.0 mm` clamp for flat `H03VVH2F` cord.
- **Universal Shade Interface:** Every shade has `R_BOT = 49.0 mm` (`Ø 98.0 mm` flush circular bottom rim), hidden 3-lug bayonet bore at `z = 0..2.20 mm` (`R_bore = 32.60 mm`, `R_tab = 30.05 mm`, tabs `~5.0°..27.0°`), and `inner_throat_Ø >= 85 mm`.

---

## 2. Proven Procedural Surface Recipes

All equations use normalized height `t = z / H ∈ [0, 1]` and angle `θ ∈ [0, 2π)`, twisting along `α = (θ - t · radians(TWIST_DEG)) mod 2π`. Positive `TWIST_DEG` sweeps ribs diagonally **bottom-left → top-right** on the front face.

### A. Falcon Wide Anti-Hotspot 3-Lobe Chalice (`Falcon_Lamp` — Opt 2)
- **Silhouette:** Flush `R_BOT = 49.0 mm` (`Ø 98 mm`) swelling with `R_BELLY = 16.0 mm` shifted lower (`t^0.82`) to `R_TOP = 78.0 mm`, `H = 216 mm`, bbox `203.4 × 208.4 × 216.0 mm`, roomy **`Ø 93 mm` inner throat**.
- **Macro:** `N_MACRO = 3`, `A_MACRO = 23.0 mm`, `LOBE_ASYMMETRY = 0.72` (outward-biased plump lobes lifting inward troughs away from bulb), `TWIST_DEG = 200°`.
- **Adaptive Anti-Hotspot Louver Ribs:** `N_RIBS = 72` (`SEGMENTS = 576 = 8 × 72`), `RIB_HEIGHTS ∈ [1.0, 3.6] mm` (`RIB_SEED = 42`), `RIB_SHARP = 0.85`, `TROUGH_BOOST = 0.75`, `BULB_BAND_BOOST = 0.30` (cuts peak glare `-32%`, `P99/P50 = 2.43×`), `A_ORGANIC = 0.65 mm` (`23/47/71`), `rib_env = smoothstep(0.0, 0.055, t)`.
- **Verified print (`0.6` ObXidian):** ClickLock `8h 08m / 114.2 g` (`ovh = 0`) | SpiralHybrid `8h 02m / ~105 g` (`0` retracts, `0.069 mm` splice).

### B. Owl 5-Coil Plump Rope Barrel (`Owl_Lamp`)
- **Silhouette:** Flush `R_BOT = 49.0 mm`, `R_TOP = 52.0 mm`, `R_BELLY = 12.0 mm`, `H = 216 mm`, bbox `156.0 × 153.8 × 216.0 mm`, `inner_throat_Ø = 96.2 mm`.
- **Macro:** `N_MACRO = 5`, `A_MACRO = 14.5 mm`, `env = sin(π·t)^1.30`, `TWIST_DEG = 245°`, plump rope cushion exponent `P_SHAPE = 0.68`, `CUSP_EPS = 0.03`.
- **Micro:** `N_RIBS = 75` (`SEGMENTS = 600`), `RIB_HEIGHTS ∈ [0.7, 2.1] mm` (`RIB_SEED = 17`), `A_ORGANIC = 0.45 mm` (`29/53/83`).
- **Verified print (`0.6` ObXidian):** ClickLock `5h 40m / 81.4 g` (`ovh = 0`) | SpiralHybrid `5h 28m / 71.5 g` (`0` retracts).

### C. Bird Lamp Collection 6-Shade Flush-Bayonet Collection (`Bird_Lamp_Collection`)
All 6 shades upgraded to `R_BOT = 49.0 mm` flush bayonet + organic varying-height ribs (`eval_organic_ribs`, `C¹` raised-cosine valleys + `23/47/71` silk modulation, `SEGMENTS = 8 × N_RIBS`, `ovh = 0` on both `0.6` and `HF0.4`):
1. **01 Swift** (`H = 228 mm`, `60` ribs `0.8–2.8 mm`, `106°` twist, `inner_throat_Ø = 103.8 mm`)
2. **02 Heron** (`H = 206 mm`, `63` ribs `0.7–2.4 mm`, 3-lobe `195°` twist, `inner_throat_Ø = 97.0 mm`)
3. **03 Albatross** (`H = 218 mm`, `60` wind-following ribs `0.7–2.3 mm`, 5-lobe S-sway, `inner_throat_Ø = 97.8 mm`)
4. **04 Swan** (`H = 212 mm`, `60` botanical veins `0.6–2.2 mm`, 10-petal `46°` bud, `inner_throat_Ø = 99.7 mm`)
5. **05 Crane** (`H = 224 mm`, `66` architectural ribs `0.8–2.9 mm`, 3-lobe `115°` twist, `inner_throat_Ø = 100.4 mm`)
6. **06 Osprey** (`H = 226 mm`, `60` flowing silk ribs `0.7–2.5 mm`, `360°` helical goblet, `inner_throat_Ø = 84.8 mm`)

---

## 3. Verified Czech Lighting & Enclosure Hardware (Ostrava / CZ)

| Hardware | Spec & Fit | Where to Buy (CZ) |
| :--- | :--- | :--- |
| **OBI E14 Complete Cord Set (`5585344`)** | *Kompletní sada pro osvětlení E14 bílá* — `2 m` flat EU cord, inline switch, threaded `Ø 28 mm` E14 barrel + `Ø 42 mm` locking ring. Fits `Ø 29.2 mm` deck + `Ø 46 mm` cavity (`44 mm` headroom). | OBI (`obi.cz`, art. `5585344`) |
| **IKEA STRÅLA (E14)** | `4 m` ready-wired E14 cord set with `Ø 28 mm` socket & locking ring. | IKEA Ostrava |
| **DIY Bare E14 + `H03VVH2F 2×0.75 mm²`** | Flat double-insulated cord (`~5.8 × 3.8–4.0 mm`); keep outer PVC jacket past the `4.4 mm` S-labyrinth into the central cavity, crimp ferrules (*dutinky*) on copper strands. | Local elektro / Hornbach / OBI |
| **Child-Proof Recessed Fasteners** | **4× `M3×4×5` (`OD 5.0 mm`) brass heat-set inserts** (`Ø 4.3 mm` pilot holes) + **4× `ISO 4762 M3×6`, `M3×8`, or `M3×10`** socket-head screws (`Ø 5.5 × 3.0 mm` head). | Prusa / Czech 3D e-shops |
| **Recommended Bulbs** | **Cool-running E14 LED ONLY** (`3–6 W`, `2700K` warm white — IKEA SOLHETTA E14 or `2200K` amber candle LED). Never incandescent/halogen inside PETG/PLA shades. | IKEA / OBI / Alza |

---

## 4. Print & Optical Defect Troubleshooting Cheatsheet

| Observed Defect | Root Cause | Verified Fix |
| :--- | :--- | :--- |
| Blobs / filament buildup on nozzle | Over-extrusion + high temp (`245–250 °C`, `1.0` flow) | `240/236 °C`, `extrusion_multiplier = 0.94`, `210 °C` brush wipe |
| Concave-flute straight bowstringing | Too cold (`232 °C`) + high fan (`70%`) + fast perimeter (`50 mm/s`) | `236 °C`, fan **`20–29%`**, speed **`30 mm/s` (`0.6`) / `40 mm/s` (`0.4`)**, `0.20 mm` layers |
| Bayonet jamming on printed PETG base | Flat `90°` curved lug overhang (`400+` segments) droops into `2.2 mm` slot | `45°` self-supporting conical helical ramp (`3.25 → 1.25 mm`, **`0` overhangs**) |
| Recessed cover bulging at cable exit | Plump `3.8–4.0 mm` flat `H03VVH2F` cable in tight `2.4 mm` clamp | `PocketDepth = 6.4 mm`, `CoverThick = 6.2 mm`, `4.4 mm` S-labyrinth, `3.3/3.0 mm` clamp tucked `1.8 mm` inside outer rim |
| Skinny support pillars inside M3 insert holes | Flat blind-hole roofs trigger build-plate supports | Add `45°` drill-point cone tips (`Part.makeCone(r_ins, 0.2, r_ins - 0.2)`) above `35°` threshold |
| Bright glare hotspot on side of lamp | Inward macro trough too close to E14 bulb (`1/r²`) + perpendicular rib valleys | Dense `72` adaptive louver ribs (`TROUGH_BOOST = 0.75`, `LOBE_ASYMMETRY = 0.72`, `inner_throat_Ø >= 85 mm`) |
| PrusaSlicer CLI exit `139` (SIGSEGV) on `.3mf` | `<range>` in `Prusa_Slicer_layer_config_ranges.xml` missing `layer_height` | Always include `<option opt_key="layer_height">0.2</option>` |
