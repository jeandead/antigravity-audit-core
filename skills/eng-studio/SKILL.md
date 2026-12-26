---
name: eng-studio
description: >-
  Practical multidisciplinary engineering workbench (Windows, Linux, macOS) for designing,
  simulating, and diagnosing mechanical/CAD assemblies, electrical circuits (LTspice/ngspice),
  control systems, automotive troubleshooting/repairs, and any practical/empirical field guide
  (ownership/maintenance guides, runbooks, do/don't operating rules). Enforces Single-Script Truth via
  uv/Python, state persistence, parallel visual auditing, offline-first Semantic HTML
  Workbenches (checklists with persistent localStorage, diagnostic decision trees, BOM/torque
  tables, base64 300 DPI figures), and LaTeX PDFs (latexmk/tectonic) strictly for formal
  submissions. Do NOT trigger for studying university STEM problem sets/guides (use stem-reel)
  or formal lab homework templates (use tarea-ingenieria).
---

# Engineering Studio v2.0 (`eng-studio`)

High-density execution protocol for practical mechanical, electrical, control, software, and automotive engineering across Windows and Linux/macOS hosts. Separates verified engineering truth (`uv`/Python + `LTspice`/`ngspice`) from frozen presentation templates (offline-first HTML Workbench by default; LaTeX PDF only for formal external hand-ins).

*(Let `<SKILL_DIR>` denote the installed directory of this `SKILL.md` file.)*
*(Antigravity surface tool mapping: use `view_file` on Remote VM or `read_file` on Desktop/IDE/CLI for native image/PDF inspection — pass `ContentLayers: ["page_image"]` only if present in the active tool schema.)*

---

## 1. Core Invariants (Non-Negotiable)

1. **State Persistence (`state.md`):** For multi-turn or multi-subsystem projects, maintain a compact `state.md` ($\le 60$ lines) storing: **frozen parameters, constraints, verified metrics, BOM, and open decisions**. Read `state.md` first on continuation.
2. **Single-Script Truth (`calc_and_plot.py`):** Never calculate numbers in prose and hardcode them separately into plots or tables. Write **one** Python script executed via `uv run --with ...` (or batch SPICE netlist) that:
   - Computes all physical, circuit, geometric, or dynamic metrics.
   - Prints a compact pass/fail verification table to `stdout`.
   - Exports all required figures at **300 DPI** (`.png`) or vector (`.svg`).
   - Guarantees **1:1 numerical parity** across text, tables, HTML blocks, and plots.
3. **Metric Gate Before Delivery:** If a computed metric violates a physical/safety constraint (e.g., thermal overload, phase margin $< 45^\circ$, insufficient safety factor, voltage drop out of spec), fix the design before generating the workbench or PDF.
4. **Offline-First HTML Workbench (Zero AI-Slop CSS):** Never write ad-hoc Tailwind/CSS styling per run. For personal engineering specs, circuit bring-up guides, CAD BOMs, or garage automotive diagnostics, emit a verified JSON payload and compile via [scripts/render_workbench.py](./scripts/render_workbench.py). Local figures embed as base64 data URIs; external CDNs are omitted unless `has_math: true`.
5. **Parallel Visual Audit:** After generating plots or HTML workbenches, inspect **all generated `.png` figures and headless browser screenshots ([scripts/visual_audit.py](./scripts/visual_audit.py)) in one parallel turn** using `view_file` / `read_file`. Fix clipped labels, overlapping callouts, or layout defects before delivering.
6. **Python First, GUI Delivery:** Never generate brittle binary GUI files blindly (Simulink `.slx`, proprietary 3D CAD binaries). Validate 100% in Python/SPICE first, then deliver verified plots/HTML Workbench or a surgical Blueprint + parameter script.

---

7. **Skill Handoff:** If the request is studying a university course (problem sets, past exams, symbolic derivations to master), hand off to `stem-reel`. If invoked via `/eng-studio` on such a case, state the handoff in one line and proceed with `stem-reel`. Ephemeral in-chat widgets belong to `generative_ui`, never to a deliverable.

---

## 2. Deliverable Routing Matrix (Cross-Platform)

Fetch [references/cli_recipes.md](./references/cli_recipes.md) only when verifying exact CLI flags or OS-specific snippets.

| Level / Artifact | When to Use | Toolchain & Audit Path |
| :--- | :--- | :--- |
| **Level 1 — Quick Check** | Single calculation, part comparison, or qualitative trade-off | Direct chat + 1-line `uv run` check if math is involved. No files. |
| **Level 2 — Offline HTML Workbench *(Default Personal)*** | Practical guides for non-technical owners, car diagnostics/repairs, circuit bring-up, CAD BOM/tolerances, control trade-offs, workshop runbooks | `calc_and_plot.py` (`uv` / `LTspice -b` / `ngspice -b`) → `wb_data.json` → `scripts/render_workbench.py` → `scripts/visual_audit.py` + `view_file` / `read_file` |
| **Level 3 — Formal PDF *(Explicit External Hand-In Only)*** | Formal university/client report or fabrication manual requiring a `.pdf` | Level 2 verified metrics/figures + [templates/report.tex](./templates/report.tex) → `latexmk -pdf` (Windows MiKTeX) or `tectonic` (Linux/VM) → `view_file` / `read_file` final PDF pages |

---

## 3. Execution Pipeline

### Phase 0: Scope & Domain Grounding
- Select the minimum deliverable level (Level 1 / 2 / 3).
- For practical field/automotive/fabrication work, anchor every recommendation to **observable symptoms, multimeter/gauge test specs, failure modes, safety warnings, fastener torques, and available parts/BOM**—never invent decorative equations where a physical measurement decides the fault.

### Phase 1: Single-Script Verification & Plotting
- Place scripts (`calc_and_plot.py`, `.cir` netlists, `wb_data.json`) in `<Artifact Directory>/scratch/` (or `.eng_tmp/` inside a repo).
- Lint first: `ruff check <script> --fix`.
- Execute via `uv run --with <exact-deps> python <script>` and/or `LTspice -b -Run <circuit>.cir` (Windows) / `ngspice -b <circuit>.cir` (Linux).
- Enforce **Max-2 Circuit Breaker**: if a script or simulation fails twice consecutively, stop and diagnose root cause before retrying.

### Phase 2: Compile HTML Workbench (Level 2) or PDF (Level 3)
For **Level 2 (HTML Workbench)**, write `<scratch>/wb_data.json` with this schema:
```json
{
  "brand": "ENG-STUDIO · DOMINIO",
  "title": "Título Técnico Accionable",
  "subtitle": "Objetivo operativo en 1 línea",
  "storage_key": "slug-unico-para-localstorage",
  "has_math": false,
  "progress_bar": true,
  "print_button": true,
  "footer": "Fuentes: manual del propietario p. X; datasheet Y.",
  "meta": {"Sistema": "...", "Referencia": "..."},
  "kpis": [
    {"label": "Métrica / Gate", "value": "14.2 V", "target": "Spec: 13.8–14.4 V", "status": "pass"}
  ],
  "sections": [
    {
      "id": "sec-1",
      "title": "1. Diagnóstico Secuencial",
      "desc": "Opcional",
      "blocks": [
        {"type": "callout", "level": "danger", "title": "Seguridad", "text": "..."},
        {"type": "checklist", "items": [{"id": "c1", "title": "Medir voltaje en bornes", "spec": "12.4–12.7 V", "detail": "Motor apagado."}]},
        {"type": "do_dont", "title": "Subsistema", "tag": "Motor", "critical": true, "items": [{"do": true, "title": "Acción correcta", "why": "Motivo"}, {"do": false, "title": "Acción prohibida", "why": "Consecuencia"}], "rule": "Regla de oro en 1 línea", "check": "Verificación observable"},
        {"type": "diagnostic_tree", "pass_label": "SÍ →", "fail_label": "NO →", "nodes": [{"step": "Test 1", "test": "Voltaje con motor a 2000 RPM", "measure": "13.8–14.4 V", "if_pass": "Alternador OK → pasar a Test 2.", "if_fail": "Revisar puente rectificador / regulador / masa."}]},
        {"type": "table", "headers": ["Ítem", "Spec / Torque", "Estado"], "rows": [["Perno soporte", "28 N·m", "PASS"]]},
        {"type": "figure", "path": "plot_300dpi.png", "caption": "Figura verificada"},
        {"type": "calc", "items": [{"label": "Caída de tensión", "expr": "I * R_cable = 40 A * 0.008 Ω", "result": "0.32 V", "note": "Aceptable (< 0.5 V)."}]}
      ]
    }
  ]
}
```
`do_dont` rejected items render as a red ✕ with bold red text (no strikethrough, for readability). For new case types, fetch [references/composition_patterns.md](./references/composition_patterns.md) to choose block order by audience; do not invent new CSS.

Compile and visually audit in headless browser:
```bash
python "<SKILL_DIR>/scripts/render_workbench.py" <wb_data.json> -o <output.html>
python "<SKILL_DIR>/scripts/visual_audit.py" <output.html> --out <scratch_dir> --prefix wb --light
```
Inspect `<scratch_dir>/wb_dark.png`, `<scratch_dir>/wb_light.png`, and any generated plots in **one parallel `view_file` / `read_file` turn**.

For **Level 3 (Formal PDF)**, instantiate [templates/report.tex](./templates/report.tex), compile via `latexmk -pdf -interaction=nonstopmode` (Windows) or `tectonic` (Linux/VM), and inspect rendered PDF pages via `view_file` / `read_file`.

---

## 4. Workspace Hygiene & Tone Firewall
- **Deliverables** (`.html`, `.md`, `.tex`, `.pdf`, code comments, figure labels): Strictly objective, rigorous engineering Spanish/English matching the user's language. Zero slang.
- **Directory discipline:** Keep scripts, JSON payloads, audit screenshots, and LaTeX build intermediates inside `<Artifact Directory>/scratch/` (or `.eng_tmp/`). Only clean deliverables (`state.md`, final `.html`/`.pdf`) go into the target output directory.
