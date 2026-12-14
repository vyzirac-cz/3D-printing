---
name: 3d-printing-workflow
description: >-
  End-to-end 3D-printing workflow for the user's Prusa CORE One and GitHub
  repository (vyzirac-cz/3D-printing): reference intake (reels/products),
  parametric FreeCAD CAD with interference checks, multi-angle renders,
  verified load-and-print PrusaSlicer .3mf packaging, README documentation,
  and GitHub publishing. Use whenever designing, modifying, checking
  printability of, or packaging any 3D-printable project.
---

# End-to-End 3D-Printing Workflow (FreeCAD + Prusa CORE One + GitHub)

Follow this established pipeline for every 3D-printing project so work is reproducible, print-verified, and immediately browsable and printable from GitHub without starting from scratch.

---

## 1. User Hardware, Filaments & Local Sourcing Defaults

- **Printer:** **Prusa CORE One** (`250 × 220 × 270 mm` build volume).
- **Physical Nozzles (Prusa Order `1765842606`):**
  - **`0.4 mm`:** `Prusa Nozzle brass CHT - 0.4 mm` → use **`Prusa CORE One HF0.4 nozzle`** (`nozzle_high_flow = 1`, `M862.1 P0.4 A0 F1`, default print profile `0.20mm BALANCED @COREONE HF0.4`).
  - **`0.6 mm`:** `Prusa Nozzle ObXidian - 0,6 mm` (standard **non-HF**) → use **`Prusa CORE One 0.6 nozzle`** (`nozzle_high_flow = 0`, `M862.1 P0.6 A0 F0`, default print profile `0.25mm STRUCTURAL @COREONE 0.6`). Because `PrusaSlicer.ini` lists `HF0.4;HF0.6`, slice non-HF `0.6` via a temporary `--datadir` copying `vendor/PrusaResearch.ini` with `model:COREONE = HF0.4;0.6;HF0.6`. ObXidian's copper-alloy body needs no temperature boost over brass.
- **Standard Filaments & Verified Baselines:**
  - **Alzament Basic PLA** (rigid desk parts & test prints): `Alzament Basic PLA @COREONE HF0.4` (`230/220 °C`, bed `60 °C`, `MVS 21`) or `@COREONE 0.6` (`MVS 15.5`). Remind user to open the CORE One top chamber vent for PLA.
  - **Prusament PETG / Ultrafuse PET** (functional or heat-exposed parts): `Prusament PETG @COREONE HF0.4` / `0.6` (`250 °C`, bed `85 °C`, `MVS 17` on non-HF `0.6`) or `Ultrafuse PET @COREONE HF0.4` (often active in user's `PrusaSlicer.ini`).
  - **TPU `85A`** (flexible parts): `Snug` supports (never Organic), `0.28–0.30 mm` top contact Z distance, `0.9 mm` XY separation, `0–1` interface layers, slow `15–25 mm/s` speeds, `filament_max_volumetric_speed = 2.0`.
- **Custom Nozzle Brush Cleaning:** Every `.3mf` must embed the user's `210 °C` 5-pass nozzle brush cleaning sequence (with automatic MBL temperature restore) in `start_gcode` per `~/.gemini/config/skills/prusaslicer-project-export/SKILL.md`.
- **Local Czech Hardware Preferences (Ostrava):** Prefer off-the-shelf components available at **IKEA Ostrava** (`ikea.com/cz/cs`), **Alza.cz**, **Prusa3d.com**, or standard metric hardware (e.g., `Ø 10–12 mm` stick-on rubber feet, Unimagnet `Ø 10 × 2 mm` neodymium discs in `Ø 10.15 × 2.15 mm` pockets + `0.4 mm × 45°` entry bevel, `2.0 mm` aluminum bonsai wire).

---

## 2. Standard Repository Layout

All projects live in `~/git/3D-printing` (remote `git@github.com:vyzirac-cz/3D-printing.git`, SSH configured as `vyzirac-cz`):

```text
~/git/3D-printing/
├── README.md                                  # Root catalog (add one bullet per project)
└── <Project_Name>/                            # PascalCase_With_Underscores
    ├── README.md                              # Visual gallery, .3mf table, STL/STEP links, BOM & print notes
    ├── cad/
    │   ├── build_<project>.py                 # Self-contained parametric FreeCAD Python script
    │   └── <project>.FCStd                    # Saved FreeCAD document with named solids / Params
    ├── stl/
    │   └── <Part>.stl                         # Watertight meshes oriented flat at Z = 0
    ├── step/
    │   └── <Part>.step                        # Exact NURBS STEP exports
    ├── renders/
    │   └── *.png                              # Individual multi-angle studio & fitment/section renders
    └── <Part>_<Material>_COREONE_<04|06>.3mf  # Verified load-and-print PrusaSlicer projects
```

Never commit `.FCBak`, `__pycache__`, temporary G-code, or scratch files.

---

## 3. End-to-End 6-Phase Process

### Phase 1 — Reference Intake & Spec Lock
1. **Download and watch full video references — never guess from a static thumbnail:** For Instagram reels or video URLs, always download the full video using `~/.local/bin/uvx yt-dlp -o "<scratch>/reel.%(ext)s" "<url>"`, view it directly with `read_file`, and extract key frames with `~/.local/bin/uv run --with opencv-python-headless` so you observe the exact mounting, docking, cable routing, and hidden geometry in motion.
2. **Verify real-world mating dimensions:** Search for exact millimeter dimensions of target products (headphones, USB-C plugs, IKEA lamp sockets, bulbs, magnets, cables). For precision press-fit ports (like fixed drop-in USB-C docks), either confirm caliper measurements with the user or design a small replaceable tolerance insert so they never have to reprint the main body.
3. **Clarify only open design choices:** Ask concise multiple-choice questions only for genuinely ambiguous preferences (e.g., cable routing style, mounting hardware, material/nozzle variants). Do not ask things already established above (printer model, repo location, `.3mf` format).

### Phase 2 — Parametric FreeCAD CAD & Mathematical Fitment Check
1. **Run heavy OCCT work headless:** Prefer `freecad` MCP `execute_code_headless` (`freecadcmd`) for lofts, sweeps, helical threads, and complex booleans so GUI sessions never hang or crash.
2. **Design for support-free FDM printing by default:**
   - Orient every part flat on `Z = 0` in its final print orientation.
   - Keep overhangs `≤ 45°`, use 45°-peaked roofs on underside cable tunnels/channels, and add a `1.0 mm × 45°` bottom perimeter chamfer to eliminate elephant's foot.
   - Check thin walls against extrusion width (`wall >= 2 × extrusion_width`) so Arachne does not drop from 2 perimeters to 1 (or design solid for Spiral Vase Mode).
   - Guard all `makeFillet` calls with bounding-box and volume sanity checks so OCCT never produces runaway B-spline spikes.
3. **Mandatory geometry & fitment verification:**
   - Assert `shape.isValid()`, `shape.isClosed()`, `mesh.isSolid()`, `not mesh.hasNonManifolds()`, and `not mesh.hasSelfIntersections()`.
   - Model approximate mating parts (earcups, USB-C plug, socket flange, wire, magnet) inside the build script and assert `stand.common(mating_part).Volume == 0.0` (zero interference).
4. **Export cleanly:** Save `.FCStd` to `cad/`, `.step` to `step/`, and finely tessellated `.stl` (`LinearDeflection <= 0.08`, `AngularDeflection <= 0.15`) to `stl/`.

### Phase 3 — Visual Verification & Gallery Renders
1. Generate crisp individual PNG renders into `renders/` (typically: hero front-right iso, rear/undercut iso, side profile, top/bottom detail, and cutaway or mating-part fitment overlay) plus a `256 × 256` thumbnail PNG for `.3mf` embedding.
2. Visually inspect the renders with `read_file`. Fix any proportion, wall-thickness, alignment, or visual defect and regenerate before slicing.

### Phase 4 — PrusaSlicer Slicing, Risk Audit & `.3mf` Packaging
1. Follow `~/.gemini/config/skills/prusaslicer-project-export/SKILL.md` in full:
   - Clean plate, audit `verification.checked_keys`, and `reset_setting` any stale keys from earlier MCP jobs.
   - Run `find_print_risks` and resolve any genuine overhang, bridge, flow, or adhesion issue.
   - Package `.3mf` with `; `-prefixed `Metadata/Slic3r_PE.config`, `210 °C` custom nozzle brush cleaning in `start_gcode`, `default_filament_profile` override, per-object guardrails in `Metadata/Slic3r_PE_model.config`, and `Metadata/thumbnail.png`.
   - Run the mandatory standalone verification gate (`prusa-slicer --no-binary-gcode --export-gcode -o /tmp/verify.gcode <file>.3mf` with zero CLI profile flags) and assert exact printer, nozzle `M862.1`, filament, overrides, and brush-wipe lines.
2. Name `.3mf` files consistently: `<Part>_<Material>_COREONE_04.3mf` (`HF0.4` CHT) and/or `<Part>_<Material>_COREONE_06.3mf` (non-HF `0.6` ObXidian).

### Phase 5 — Documentation (`README.md`)
1. Write `<Project_Name>/README.md` with:
   - Brief overview and rendered image gallery table (`renders/*.png`).
   - Ready-to-print `.3mf` table (filename link, nozzle, part, verified print time, filament weight, embedded key settings) plus the **File → Open Project (`Ctrl+O`)** instruction.
   - Parts & Files section with relative links to `stl/` (GitHub interactive 3D preview), `step/`, and `cad/`.
   - Print settings table, BOM (with local CZ links/specs where helpful), and assembly notes.
2. Add a concise project bullet to `~/git/3D-printing/README.md`.

### Phase 6 — Commit, Push & Deliver
1. Verify `git status` inside `~/git/3D-printing` is clean of temporary/backup files.
2. Commit with a clear message and push to `origin main` (`git@github.com:vyzirac-cz/3D-printing.git`).
3. Present the user with:
   - Direct GitHub links to the project page, interactive `.stl` previews, and `.3mf` project files.
   - Exact printer/nozzle, filament preset, verified print time, and filament weight.
   - Reminder to open `.3mf` via **File → Open Project (`Ctrl+O`)** (never **Import / Add geometry only**).
