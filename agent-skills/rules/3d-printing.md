---
trigger: always_on
---

# Auto-Activate Established 3D-Printing Process

1. **Automatic activation:** Whenever the user asks to design, adapt, verify printability for, slice, simulate lighting for, or publish a 3D-printable model (including from an Instagram reel, photo, product name, or Drive spec), automatically load and follow `~/.gemini/config/skills/3d-printing-workflow/SKILL.md` and `~/.gemini/config/skills/prusaslicer-project-export/SKILL.md`. For any sculptural lamp, shade, or E14/E27 lamp base, also load `~/.gemini/config/skills/sculptural-lamp-design/SKILL.md`, and for any backlit glow simulation, bulb Kelvin comparison, or anti-hotspot rib optimization, load `~/.gemini/config/skills/lamp-lighting-simulation/SKILL.md`.
2. **Use the existing repository — never start from scratch:** Always create and maintain 3D-printing projects inside `~/git/3D-printing/<Project_Name>/` (GitHub: `vyzirac-cz/3D-printing`) using the standard `cad/`, `stl/`, `step/`, `renders/`, `README.md`, and `<Part>_<Material>_COREONE_<04|06>.3mf` layout — not in `~/.gemini/antigravity/scratch/`.
3. **Match the user's Prusa CORE One hardware by default:** Target **Prusa CORE One** with the user's actual nozzles (`Prusa CORE One HF0.4 nozzle` for the `0.4 mm` brass CHT nozzle, or `Prusa CORE One 0.6 nozzle` non-HF for the `0.6 mm` ObXidian nozzle), include the custom `210 °C` nozzle brush cleaning sequence in `start_gcode`, and verify every `.3mf` standalone via `prusa-slicer`.
4. **Always deliver visual inline previews & GitHub-ready outputs:** Copy rendered previews into the conversation artifact directory and embed them directly inline in chat (`![caption](/abs/path/to/image.png)`) for immediate review, update project and root `README.md`, commit, and push to `origin main` (unless the user explicitly asks to keep changes local only).
