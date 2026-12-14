# Flamingo Blooming Flower Lamp Trio (`Bud`, `Crown`, `Bloom` — Symmetric `D₆` Upward Petals)

Three 100% dihedral mirror-symmetric (`D₆`, zero randomness, zero twist) procedural **FreeCAD** (`Mesh.Mesh`) blooming-flower table lamp shades featuring **6 elongated upward-pointing petals (`+68–74 mm`)** wrapped in mirror-symmetric chevron feather-vein wrinkles, unified to a **100% flush `Ø 98.0 mm` bottom rim** for the **single universal base across all bird lamps: [`Nest_FlushBase_E14`](../Owl_Lamp/README.md)**.

- **100% Mirror-Symmetric Geometry:** Every single petal is an exact mathematical mirror reflection left-to-right (`|phi_p|` V-chevron veins), smoothly fading in from the `Ø 98.0 mm` circular collar and tapering cleanly along the scalloped flower rim.
- **Zero-Hotspot Diffused Glow:** `P99/P50 = 1.88×` (*Bud*), `2.13×` (*Crown*), `2.32×` (*Bloom*) — ultra-even warm lantern illumination with **`Ø 129–142 mm` interior clearance (`+43 to +50 mm/side`)** around a real `Ø 45 × 82 mm` E14 P45 LED bulb.
- **Scalloped-Crown Print Engineering:** True normal-compensated `0.72 mm` watertight hollow shell above `z = 2.20 mm` + solid 3-lug hidden bayonet flange (`z = 0..2.20 mm`). Slices with **`ovh = 0`**, **`0` fake bridges**, **`0–1` retraction/layer** across the entire lower cup, and **6 crisp freestanding petal tips** (`Z-hop 0.4 mm`, `20 mm/s` petal-tip height range, `wipe = 1`).

![Flamingo Trio — Studio Daylight Views (Bud, Crown, Bloom on Nest_FlushBase_E14)](renders/flamingo_trio_studio.png)

![Flamingo Trio — 2700K Backlit PETG Illumination Simulation (0.68 mm Signal White)](renders/flamingo_trio_lit.png)

![E14 P45 Bulb Clearance Cutaway & Top-Down Fitment Check](renders/flamingo_bulb_fitment.png)

---

## Universal Base (One Base Fits All Bird Lamps Flush)

Print the seamless `Ø 98 × 17.4 mm` cylindrical base + 100% hidden recessed child-proof M3 bottom cover from [`Owl_Lamp/`](../Owl_Lamp/README.md):

- **`0.6 mm` ObXidian (Recommended):** [`../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_06.3mf`](../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_06.3mf) (**3h 01m**, **99.0 g** PETG)
- **`HF0.4` Brass CHT:** [`../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_04.3mf`](../Owl_Lamp/Nest_FlushBase_E14_PETG_COREONE_04.3mf) (**2h 46m**, **82.6 g** PETG)

---

## Ready-to-Print Flamingo Projects (Prusa CORE One `0.6` ObXidian & `HF0.4` Brass CHT)

Open any `.3mf` below in **PrusaSlicer** via **File → Open Project (`Ctrl+O`)** (never *Import geometry only*). All 6 `.3mf` files embed Prusa CORE One hardware profiles (`F0` / `F1`), custom `210 °C` brush-wipe `start_gcode`, solid `0–2.2 mm` bayonet range, slow `20 mm/s` petal-tip range (`156–235 mm`), `0.4 mm` Z-hop, `0.94` flow, `240/236 °C`, and `20–30%` fan, and are standalone-verified with **`ovh = 0`**, **`L1 <= 6`**, **`L300 <= 1`**, and **`L950 = 6`**.

*(Tip: Dry Prusament PETG at `65 °C` for 4–6 h before printing so the 6 separated top petal tips come out completely whisper-free!)*

| Variant | Size (`mm`) & Bulb Clearance | `0.6` ObXidian `.3mf` (`0.68 mm` wall) | `HF0.4` CHT `.3mf` (`0.65 mm` single-wall) | Ready-to-Print `SpiralHybrid` `.gcode` (`0.6` ObXidian, **0 retractions on cup!**) |
| :--- | :---: | :--- | :--- | :--- |
| **Flamingo Bud** *(Sevřený pupen — `1.88×` glow)* | `209.6 × 191.5 × 230.0` · `Ø 142 mm` at bulb | [`Flamingo_Bud_06.3mf`](./Flamingo_Bud_ClickLock_PETG_COREONE_06.3mf) (**8h 17m**, `101.8 g`, `ovh=0`) | [`Flamingo_Bud_04.3mf`](./Flamingo_Bud_ClickLock_PETG_COREONE_04.3mf) (**7h 17m**, `102.5 g`, `ovh=0`, `L300=0`) | [`Flamingo_Bud_SpiralHybrid_06.gcode`](./Flamingo_Bud_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode) (`26.5 MB` · bayonet `0–2.2` → **0-retract spiral `2.2–161.4 mm`** → 6 petals `161.6–230 mm`) |
| **Flamingo Crown** *(Střední rozkvět — `2.13×` glow)* | `215.0 × 194.3 × 232.0` · `Ø 138 mm` at bulb | [`Flamingo_Crown_06.3mf`](./Flamingo_Crown_ClickLock_PETG_COREONE_06.3mf) (**7h 13m**, `99.3 g`, `ovh=0`) | [`Flamingo_Crown_04.3mf`](./Flamingo_Crown_ClickLock_PETG_COREONE_04.3mf) (**6h 03m**, `99.7 g`, `ovh=0`, `L300=0`) | [`Flamingo_Crown_SpiralHybrid_06.gcode`](./Flamingo_Crown_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode) (`31.6 MB` · bayonet `0–2.2` → **0-retract spiral `2.2–157.4 mm`** → 6 petals `157.6–232 mm`) |
| **Flamingo Bloom** *(Rozevřený květ — `2.32×` glow)* | `225.0 × 204.0 × 228.0` · `Ø 129 mm` at bulb | [`Flamingo_Bloom_06.3mf`](./Flamingo_Bloom_ClickLock_PETG_COREONE_06.3mf) (**7h 00m**, `96.8 g`, `ovh=0`) | [`Flamingo_Bloom_04.3mf`](./Flamingo_Bloom_ClickLock_PETG_COREONE_04.3mf) (**5h 54m**, `97.2 g`, `ovh=0`, `L300=0`) | [`Flamingo_Bloom_SpiralHybrid_06.gcode`](./Flamingo_Bloom_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode) (`30.9 MB` · bayonet `0–2.2` → **0-retract spiral `2.2–157.4 mm`** → 6 petals `157.6–228 mm`) |

> **3-Stage `SpiralHybrid` G-code Architecture (`0.6 mm` ObXidian, Prusament PETG):**
> 1. **Stage 1 (`Z = 0.0–2.2 mm`):** Solid 3-lug hidden Click-Lock bayonet flange (`4` perimeters, `100%` rectilinear).
> 2. **Stage 2 (`Z = 2.2–157.4 / 161.4 mm`):** True **zero-retraction, zero-seam Spiral Vase Mode** (`0` retractions, `0` Z-hops, monotonic `Z`, linear `0→100%` start ramp + `100→0%` flat closing wedge so the top of the cup ends dead-level!).
> 3. **Stage 3 (`Z = 157.6 / 161.6–232 mm`):** Clean transition (`+0.4 mm` Z-hop, `0` air-wipe) into the **6 freestanding corrugated flower petals** (`20 mm/s`, `wipe = 1`, `0` overhangs).

---

## Parts & Parametric CAD

All STL files are watertight manifold `Mesh.Mesh` shells (`isSolid = True`, `nonManifold = False`) oriented flat at `Z = 0` with the 6-fold petal span aligned along Prusa CORE One's `250 mm` X-axis:

- **[`stl/Flamingo_Bud_ClickLock.stl`](./stl/Flamingo_Bud_ClickLock.stl)** — Closed-inward tulip/lotus bud (`349,440` facets).
- **[`stl/Flamingo_Crown_ClickLock.stl`](./stl/Flamingo_Crown_ClickLock.stl)** — Balanced upward flower crown (`349,440` facets).
- **[`stl/Flamingo_Bloom_ClickLock.stl`](./stl/Flamingo_Bloom_ClickLock.stl)** — Wide outward-flaring blooming lotus (`349,440` facets).
- **[`cad/build_flamingo_lamp.py`](./cad/build_flamingo_lamp.py)** — Standalone FreeCAD procedural generator building all 3 stages with normal-compensated `0.72 mm` hollow shell + hidden 3-lug bayonet.
- **[`cad/flamingo_lamp.FCStd`](./cad/flamingo_lamp.FCStd)** — FreeCAD document containing all 3 Click-Lock flower shades.
