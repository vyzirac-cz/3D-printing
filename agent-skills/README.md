# AI Agent Skills for End-to-End 3D Printing & Sculptural Lamp Engineering

This folder contains the **4 reusable AI Agent Skills**, **helper Python scripts**, and **auto-activation rule** used to procedurally design, optically simulate, slice, audit, and package every 3D-printable model in this repository (FreeCAD + PrusaSlicer + Prusa CORE One).

Works out of the box with **Google Antigravity (AGY)**, **Claude Code**, **Gemini CLI**, **Codex**, and any agent supporting the open `SKILL.md` standard.

---

## Included Skills & Scripts

| Skill | Purpose | Included Scripts / References |
| :--- | :--- | :--- |
| [**`3d-printing-workflow`**](./skills/3d-printing-workflow/SKILL.md) | Master end-to-end 3D printing pipeline: reference intake, parametric FreeCAD CAD with clearance/interference checks, multi-angle renders, verified `.3mf` packaging, and GitHub publishing. | `SKILL.md` |
| [**`sculptural-lamp-design`**](./skills/sculptural-lamp-design/SKILL.md) | Procedural watertight `Mesh.Mesh` lamp shade generation (`C¹` raised-cosine varying-height ribs, `D₆` scalloped hollow petals), universal `Ø 98 mm` hidden 3-lug flush bayonet (`Nest_FlushBase_E14`), `.3mf` height-range packaging, arc-decoded G-code auditing, and zero-retraction **SpiralHybrid** G-code splicing. | `references/lamp_catalog_math.md`<br>`scripts/package_lamp_3mf.py`<br>`scripts/build_hybrid_gcode.py`<br>`scripts/audit_shade_gcode.py`<br>`scripts/render_lamp_studio.py` |
| [**`lamp-lighting-simulation`**](./skills/lamp-lighting-simulation/SKILL.md) | Physically-based **Beer-Lambert backlit translucency simulator** for single-wall PETG/PLA shades directly from STL meshes: `2200K / 2700K / 4000K` LED Kelvin comparison, quantitative anti-hotspot luminance audit (`P99/P50`, CV, peak glare), bulb throat clearance, and adaptive optical-louver optimization. | `scripts/simulate_lamp_lighting.py` |
| [**`prusaslicer-project-export`**](./skills/prusaslicer-project-export/SKILL.md) | Guaranteed load-and-print PrusaSlicer `.3mf` packaging & standalone CLI verification so projects open with exact printer, nozzle (`0.6` non-HF / `HF0.4`), filament, height-range modifiers, and custom `210 °C` brush-wipe `start_gcode` — never reverting to generic PLA defaults. | `SKILL.md` |
| [**`rules/3d-printing.md`**](./rules/3d-printing.md) | Optional always-on rule that auto-activates the skills above whenever you ask your agent to design, simulate, slice, or publish a 3D-printable model. | `3d-printing.md` |

---

## Quick Installation

Clone the repository and copy the skills into your AI agent's global skills directory:

```bash
git clone https://github.com/vyzirac-cz/3D-printing.git
cd 3D-printing
```

### Option A — Google Antigravity (AGY)
```bash
mkdir -p ~/.gemini/config/skills ~/.gemini/config/rules
cp -r agent-skills/skills/* ~/.gemini/config/skills/
cp agent-skills/rules/3d-printing.md ~/.gemini/config/rules/
```

### Option B — Claude Code / Codex / Gemini CLI / OpenCode
```bash
# Claude Code
mkdir -p ~/.claude/skills
cp -r agent-skills/skills/* ~/.claude/skills/

# Or workspace-local (works across Antigravity, Cursor, Codex, etc.)
mkdir -p .agents/skills
cp -r agent-skills/skills/* .agents/skills/
```

> **Tip:** Edit `rules/3d-printing.md` to match your own local repo path and printer/nozzle defaults (by default it targets **Prusa CORE One** with `0.6 mm` ObXidian non-HF and `HF0.4` brass CHT nozzles).

---

## Prerequisites

- **FreeCAD** (headless or GUI + optional [FreeCAD MCP](https://github.com/neka-nat/freecad-mcp) for interactive CAD inspection)
- **PrusaSlicer CLI** (`prusa-slicer` on `PATH` or `~/.local/bin/prusa-slicer`, plus optional PrusaSlicer MCP)
- **Python 3.10+** + [`uv`](https://docs.astral.sh/uv/) (for zero-setup execution of rendering & optical simulation scripts with `numpy`, `trimesh`, `pillow`, `matplotlib`)

---

## How to Use

### 1. Prompting Your AI Agent
Once installed, just ask naturally — the skills guide the agent through exact math, clearances, optical checks, and slicer verification automatically:

- *"Design a new sculptural table lamp inspired by a spiral shell that sits flush on `Nest_FlushBase_E14`, simulate how it glows with a 2700K E14 LED bulb, optimize ribs to remove hotspots, and package verified `.3mf` + zero-retraction `SpiralHybrid` `.gcode`."*
- *"Compare 2200K, 2700K, and 4000K E14 LED bulbs inside `Falcon_Shade_ClickLock.stl` and check if there is a bright hotspot."*
- *"Audit `MyShade_ClickLock_PETG_COREONE_06.3mf` for overhangs, L1 retraction fragmentation, and nozzle/filament profile mismatches."*

### 2. Running the Included Scripts Directly (Standalone CLI)

#### A. Backlit Glow & Kelvin Color Comparison (`lamp-lighting-simulation`)
```bash
# Compare 2200K / 2700K / 4000K on any lamp shade STL + print P99/P50 hotspot metrics
uv run --with numpy --with trimesh --with pillow --with matplotlib \
  python3 agent-skills/skills/lamp-lighting-simulation/scripts/simulate_lamp_lighting.py \
  kelvin --stl Falcon_Lamp/stl/Falcon_Shade_ClickLock.stl \
  --base Owl_Lamp/stl/Nest_FlushBase_E14.stl \
  --title "Falcon Anti-Hotspot" --out /tmp/falcon_kelvin.png

# Side-by-side 2700K gallery comparing multiple shades
uv run --with numpy --with trimesh --with pillow --with matplotlib \
  python3 agent-skills/skills/lamp-lighting-simulation/scripts/simulate_lamp_lighting.py \
  gallery --stls Flamingo_Lamp/stl/Flamingo_Bud_ClickLock.stl \
                 Flamingo_Lamp/stl/Flamingo_Crown_ClickLock.stl \
                 Flamingo_Lamp/stl/Flamingo_Bloom_ClickLock.stl \
  --labels "Bud" "Crown" "Bloom" \
  --base Owl_Lamp/stl/Nest_FlushBase_E14.stl \
  --out /tmp/flamingo_lit.png
```

#### B. Build Zero-Retraction `SpiralHybrid` G-code (`sculptural-lamp-design`)
Combines a solid 3-lug Click-Lock bayonet (`Z = 0..2.2 mm`) with **100% unmodified True Spiral Vase Mode (`Z = 2.2 mm → top`, 0 retractions, 0 Z-hops, 0 vertical seam)** and enforces automated XY alignment, E-balance, and monotonic-Z assertions:
```bash
python3 agent-skills/skills/sculptural-lamp-design/scripts/build_hybrid_gcode.py \
  --click-3mf Owl_Lamp/Owl_Shade_ClickLock_PETG_COREONE_06.3mf \
  --vase-3mf  Owl_Lamp/Owl_Shade_SpiralVase_PETG_COREONE_06.3mf \
  --out-gcode Owl_Lamp/Owl_Shade_ClickLock_SpiralHybrid_PETG_COREONE_06.gcode
```

#### C. Audit Any Lamp `.3mf` for Overhangs & Retraction Fragmentation
```bash
python3 agent-skills/skills/sculptural-lamp-design/scripts/audit_shade_gcode.py \
  Owl_Lamp/Owl_Shade_ClickLock_PETG_COREONE_06.3mf
```

#### D. Package Verified `.3mf` Plates (`0.6` ObXidian & `HF0.4` CHT)
```bash
LAMP_TEMPLATE_DIR=./Owl_Lamp \
python3 agent-skills/skills/sculptural-lamp-design/scripts/package_lamp_3mf.py \
  --repo-dir ./MyNewLamp \
  --name MyNewLamp \
  --r-bot 49.0 \
  --thumb-shade ./MyNewLamp/renders/thumb_shade.png
```

#### E. Render 3-Angle Studio Previews + `.3mf` Thumbnails
```bash
uv run --with trimesh --with numpy --with pillow \
  python3 agent-skills/skills/sculptural-lamp-design/scripts/render_lamp_studio.py \
  --base Owl_Lamp/stl/Nest_FlushBase_E14.stl \
  --shade Owl_Lamp/stl/Owl_Shade_ClickLock.stl \
  --base-height 17.4 --shade-top-z 216.0 \
  --out-dir /tmp/renders --artifact-dir /tmp/renders --prefix owl
```

---

## License

All skills, rules, and automation scripts in `agent-skills/` are open-source and free to adapt for your own 3D-printing workflows.
