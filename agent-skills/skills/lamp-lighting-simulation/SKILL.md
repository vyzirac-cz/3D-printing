---
name: lamp-lighting-simulation
description: >-
  Physically-based 3D backlit translucency simulation, Beer-Lambert optical path-length
  attenuation for single-wall PETG/PLA lamp shades, E14 LED Kelvin color comparison
  (2200K / 2700K / 4000K), quantitative anti-hotspot luminance uniformity auditing
  (P99/P50, peak glare, CV, inner bulb throat clearance), and adaptive optical-louver
  rib optimization directly from watertight STL meshes. Use whenever simulating how
  3D-printed lamps glow, comparing bulb color temperatures, diagnosing bright hotspots,
  or optimizing rib geometry for even diffusion.
---

# Lamp Lighting Simulation & Anti-Hotspot Optical Optimization

Use this skill alongside [`sculptural-lamp-design`](../sculptural-lamp-design/SKILL.md) whenever evaluating, showcasing, or optically optimizing how 3D-printed sculptural lamp shades illuminate in real life.

---

## 1. Physical Optical Model (Calibrated to Real Printed PETG Photos)

Never fake illumination with flat shading or AI image generation — always simulate directly from the **exact 3D STL meshes** (shade + universal `Nest_FlushBase_E14` + `Ø 45 mm` E14 LED bulb centered at `Z = 92 mm`):

1. **Inverse-Square Bulb Irradiance + Socket Pedestal Shadow:**
   - The `Ø 45 mm` E14 LED bulb sits at `(0, 0, 92 mm)` (`42 mm` above the `Z = 50.4 mm` E14 deck).
   - The opaque black socket tower (`R = 26 mm`, `Z = 17.4..50.4 mm`) softens lower-collar irradiance (`ped_shadow`), while multi-bounce white cavity radiosity (`cavity_bounce`) lifts upper/lower walls naturally.
2. **Beer-Lambert Wavelength-Dependent Transmittance (`0.68 mm` Prusament PETG Signal White):**
   - Effective path length through a single-perimeter wall of extrusion width `w` (`0.68 mm` for `0.6` nozzle, `0.46 mm` for `HF0.4`):
     ```python
     t_eff = 0.55 * (w / max(0.24 + 0.76 * cos_in, 0.24)) + 0.45 * (w / max(0.22 + 0.78 * cos_view, 0.22))
     trans = np.exp(-t_eff[:, None] * sigma_petg[None, :])
     ```
   - `sigma_petg = [0.82, 1.15, 1.72] mm⁻¹` (R, G, B): blue absorbs strongest, so facing thin walls (`t_eff ≈ 0.68 mm`) glow creamy white-gold while steep grazing rib flanks (`t_eff ≈ 2–3 mm`) shift physically to rich warm caramel-amber striations!
3. **Evening Room Backdrop + Filmic ACES Tone-Mapping + Optical Bloom:**
   - Warm upward `2700K` light cone spilling out of the open top onto the back wall, soft tabletop pool + contact shadow around the dark `Ø 98 mm` base, ACES filmic curve (zero harsh highlight clipping), and 2-radius Gaussian bloom.

---

## 2. Quantitative Hotspot & Bulb-Clearance Audit

Always check **two** optical-geometry metrics before approving any sculptural shade:

| Metric | Target | Why It Matters |
| :--- | :---: | :--- |
| **`inner_throat_Ø`** (`2 * min_r` for `15 < z < H-2`) | **`>= 85 mm`** (ideal `90–105 mm`) | Narrower than `~65 mm` crowds the `Ø 45 mm` E14 bulb & `Ø 52 mm` pedestal, prevents hand access for bulb swaps, and causes severe `1/r²` glare hotspots. |
| **Hotspot Ratio (`P99 / P50`)** | **`<= 2.6×`** (ideal `<= 2.45×`) | Ratios `> 3.2×` produce a visibly glaring white-hot streak where an inward macro trough sits close to the bulb. |

### Proven Anti-Hotspot Adaptive Optical-Louver Recipe (`Falcon Opt 2`)
If a shade exhibits a bright mid-height hotspot (`P99/P50 > 3.0×`), eliminate it purely via geometry (zero supports, `ovh = 0` preserved):
1. **Increase rib density (`N_RIBS = 66–72`, `SEGMENTS = 8 × N_RIBS`):** eliminates flat perpendicular windows facing the bulb so rays pass obliquely through frosted PETG louvers.
2. **Adaptive trough & bulb-band louver boost:** deepen ribs selectively inside inward macro troughs (`trough_w = max(0, -cos(N_macro * alpha))`) around bulb height (`t ≈ 0.35`):
   ```python
   bulb_band = math.exp(-((t - 0.35) / 0.24) ** 2)
   loc_boost = 1.0 + 0.30 * bulb_band + 0.75 * max(0.0, -c3) * (0.35 + 0.65 * bulb_band)
   prof = (0.5 * (1.0 - math.cos(2.0 * math.pi * f))) ** 0.85
   ```
3. **Outward-biased plump trough lift (`LOBE_ASYMMETRY = 0.72`, `BELLY_SHIFT = 0.82`):** lifts inward troughs `+3–6 mm` away from the bulb while preserving bold outer sculptural waves (`-32%` peak glare on *Falcon Opt 2*: `3.41× → 2.43×`, `ovh = 0` on both `0.6` and `HF0.4`).

---

## 3. Production CLI Script (`scripts/simulate_lamp_lighting.py`)

Run directly via `uv run` (zero permanent environment setup needed):

1. **Multi-Lamp 2700K Evening Gallery + Uniformity Metrics:**
   ```bash
   ~/.local/bin/uv run --with trimesh --with numpy --with pillow python3 \
     ~/.gemini/config/skills/lamp-lighting-simulation/scripts/simulate_lamp_lighting.py \
     --mode gallery \
     --base ~/git/3D-printing/Owl_Lamp/stl/Nest_FlushBase_E14.stl \
     --shades "Owl:/path/Owl.stl" "Falcon:/path/Falcon.stl" ... \
     --out /path/all_8_lit_simulation.png \
     --copy /artifact/dir/all_8_lit_simulation.png
   ```
2. **2200K vs 2700K vs 4000K Bulb Color-Temperature Comparison:**
   ```bash
   ~/.local/bin/uv run --with trimesh --with numpy --with pillow python3 \
     ~/.gemini/config/skills/lamp-lighting-simulation/scripts/simulate_lamp_lighting.py \
     --mode kelvin \
     --base ~/git/3D-printing/Owl_Lamp/stl/Nest_FlushBase_E14.stl \
     --shade /path/Shade_ClickLock.stl \
     --out /path/kelvin_simulation.png \
     --copy /artifact/dir/kelvin_simulation.png
   ```
3. **Single Shade Lit Hero Preview + Metrics:**
   ```bash
   ~/.local/bin/uv run --with trimesh --with numpy --with pillow python3 \
     ~/.gemini/config/skills/lamp-lighting-simulation/scripts/simulate_lamp_lighting.py \
     --mode single --kelvin 2700 \
     --base ~/git/3D-printing/Owl_Lamp/stl/Nest_FlushBase_E14.stl \
     --shade /path/Shade_ClickLock.stl --title "Lamp Name" \
     --out /path/lit.png --copy /artifact/dir/lit.png
   ```

Always visually inspect rendered simulations via `read_file` and embed them inline in chat (`![caption](/abs/path/to/artifact.png)`).
