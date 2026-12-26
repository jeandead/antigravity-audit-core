---
name: stem-reel
description: Generates zero-friction Worked-Example Pattern Reels in self-contained HTML for studying university STEM guides, problem sets, past exams, and exercises (calculus, ODEs, physics, electromagnetism, circuits, control). Replaces raw prose notes with Carlson & Bloom's 4-phase flow (Orienting -> Rule Rejection ✕/✓ -> Paper-Style Algebra with explicit \cancel{} and 1:1 micro-annotations -> Final Result + Pattern/Check), backed by mandatory SymPy/NumPy verification and headless browser visual audit. Do NOT trigger for formal homework PDFs (use tarea-ingenieria), MATLAB/Simulink modeling (use control-systems-copilot), or practical engineering design/car diagnostics (use eng-studio).
---
# STEM Reel v2.0 (Worked-Example Pattern Compiler)

Linear, zero-click-friction study engine grounded in **Sweller's Worked-Example Effect (1988)** and **Carlson & Bloom's 4-Phase Cyclic Problem Solving Framework (2005)**. Built to transfer expert pattern recognition and algebraic fluency without interactive quiz gates, walls of prose, or LLM-written CSS slop.

*(Let `<SKILL_DIR>` denote the installed directory of this `SKILL.md` file.)*
*(Antigravity surface tool mapping: use `view_file` on Remote VM or `read_file` on Desktop/IDE/CLI for native image/PDF inspection — pass `ContentLayers: ["page_image"]` only if present in the active tool schema. For parallel fan-out, use `run_workflow` if mounted, else `invoke_subagent`.)*

---

## 1. Non-Negotiable Invariants

1. **Zero Click Gates / Zero Forced Prediction:** Never hide solutions behind tap-to-reveal buttons, forced quizzes, or conversational sparring. Every card flows linearly top-to-bottom for rapid visual pattern imprinting.
2. **Frozen Template, Verified Data Only:** Never author HTML/CSS from scratch per run. Emit a clean, verified JSON payload and compile it strictly through [scripts/render_reel.py](./scripts/render_reel.py).
3. **4-Phase Card Anatomy (Carlson & Bloom, 2005 — Table VII):**
   - **Orienting:** Group exercises into **3–5 Pattern Families** (`families`) + color-code active variables (`\textcolor{#38bdf8}{...}`) vs frozen constants (`\textcolor{#64748b}{...}`) inside the math. Embed cropped source figures (`figure`) when geometry/circuits matter.
   - **Planning (*Conjecture–Imagine–Evaluate*):** Stage 1 (`rules`) explicitly lists **rejected approaches (`chosen: false`)** with why they fail or bloat algebra, followed by the **winning approach (`chosen: true`)**.
   - **Executing (Paper-Style Algebra):** Stage 2 (`derivations`) writes every intermediate step as on an exam sheet—**zero symbolic shortcuts**, explicit rose cancellations (`\cancel{...}`), and a **1:1 micro-annotation (`note`, ≤18 words)** directly underneath each equation line.
   - **Checking:** Stage 3 (`result`) boxes the final answer, paired with a 1-line `takeaway` (**PATRÓN**), optional 1-line `check` (dimensional/limit/symmetry sanity shortcut), and optional 1-line `cas` (**only** if the user explicitly requests TI-Nspire CX CAS).
4. **Deterministic Verifier Gate Before Rendering:** Every symbolic derivative, integral, ODE, matrix, transfer function, or numerical evaluation **must** be verified in Python (`sympy` / `numpy` / `scipy` / `control`) via `uv run --project "<SKILL_DIR>"` **before** calling `render_reel.py`.
5. **KaTeX Hygiene (Hard Rule):** Always use `\textcolor{#38bdf8}{x}` / `\textcolor{#64748b}{c}` (2-arg scoped macro). **Never** use bare `\color{#hex}{...}` (KaTeX treats `\color` as a switch that leaks across the rest of the expression; `render_reel.py` rejects it automatically). Wrap inline math inside Spanish notes (`note`, `why`, `title`, `takeaway`) with `$ ... $` so KaTeX typesets symbols cleanly.
6. **Closed-Loop Visual Audit:** After generating the `.html`, capture dark/light screenshots via [scripts/visual_audit.py](./scripts/visual_audit.py) and inspect them in parallel with `view_file` / `read_file`. Fix any clipped math, broken symbols, or layout defects before delivering to the user.

---

**Skill Handoff:** If invoked on a practical/empirical case with no derivation to study (maintenance guide, diagnosis, runbook, operating rules), state the handoff in one line and use `eng-studio` (Level 2 workbench). This skill keeps its 4-phase study template unchanged. Rejected rules render as red ✕ + bold red text (no strikethrough); `\cancel{}` in algebra is unaffected.

---

## 2. Execution Pipeline

### Step 0: Source Ingestion (PDFs, Slides, Images)
- **Never** extract math or tables blindly with plain `PyMuPDF` text dumps.
- **Short PDFs ($\le 25$ pages) or images:** Inspect directly with native multimodal vision (`view_file` on Remote VM, or `read_file` with `ContentLayers: ["page_image"]` where supported).
- **Long PDFs ($> 25$ pages):** Use [scripts/pdf_router.py](./scripts/pdf_router.py) via the skill's `uv` project:
  ```bash
  uv run --project "<SKILL_DIR>" python "<SKILL_DIR>/scripts/pdf_router.py" probe <pdf>
  # Then toc / search / slice <p1> <p2> <out.pdf> -> inspect sliced pages via view_file / read_file
  ```
- **Surgical Diagram Cropping:** When an exercise contains an indispensable geometric, free-body, or circuit diagram, crop it via `pdf_router.py render` + `pdf_router.py crop` and pass the PNG path in the exercise's `"figure"` field (`render_reel.py` embeds it automatically as base64).
- **TI-Nspire CX CAS (Conditional Only):** Load [references/ti_nspire_cas.md](./references/ti_nspire_cas.md) **only** if the user mentions TI-Nspire / CAS. Populate the optional `"cas"` 1-line field with verified atomic commands (never monolithic `Prgm` blocks).

### Step 1: Symbolic Verification Gate
Write a compact verification script in `<Artifact Directory>/scratch/verify_reel.py` and execute it:
```bash
ruff check <verify_script.py>
uv run --project "<SKILL_DIR>" python <verify_script.py>
```
Verify **100% pass** (symbolic equivalence `simplify(lhs - rhs) == 0` or numerical parity within tolerance) before authoring the JSON payload. Enforce the **Max-2 Circuit Breaker**: if verification fails twice on an exercise, re-read the source image/PDF at high resolution before guessing.

### Step 2: Emit Verified JSON & Compile HTML
Write `<Artifact Directory>/scratch/reel_data.json` adhering to this exact schema:
```json
{
  "brand": "CURSO · TALLER X (SYMPY VERIFIED)",
  "title": "Tema — Scroll de Patrones",
  "subtitle": "Lectura lineal sin clics ni pausas...",
  "conventions": ["Opcional (máx. 3 líneas): convenciones de signo/coordenadas de la cátedra"],
  "families": [
    {"id": "f1", "title": "1. Nombre del Patrón", "desc": "Criterio de disparo en 1 línea", "nums": [1, 2]}
  ],
  "exercises": [
    {
      "num": 1,
      "family": "f1",
      "badge": "Etiqueta corta",
      "is_boss": false,
      "prompt": "f(x,y) = ...",
      "figure": "optional/cropped_diagram.png",
      "figure_caption": "optional caption",
      "rules": [
        {"chosen": false, "name": "Enfoque descartado", "why": "Por qué falla o mete pasos inútiles."},
        {"chosen": true, "name": "Enfoque ganador", "why": "Por qué colapsa el problema."}
      ],
      "derivations": [
        {
          "title": "Sub-bloque (opcional, admite $math$)",
          "steps": [
            {"tex": "f_x = \\textcolor{#64748b}{c} \\cdot \\frac{\\partial}{\\partial x}(\\textcolor{#38bdf8}{x^2})", "note": "Explicación 1:1 en $\\le 18$ palabras."}
          ]
        }
      ],
      "result": ["f_x = 2cx"],
      "takeaway": "Regla de examen en 1 línea.",
      "check": "Opcional: chequeo rápido de unidades, límite o simetría.",
      "cas": "Opcional (solo si piden CAS): comando directo TI-Nspire en 1 línea."
    }
  ]
}
```
Compile to the target `.html` path (pass `--offline` to inline KaTeX CSS/JS/WOFF2 fonts for zero-network / WhatsApp local viewing):
```bash
python "<SKILL_DIR>/scripts/render_reel.py" <reel_data.json> -o <output.html> [--offline]
```

### Step 3: Headless Browser Visual Audit
Run [scripts/visual_audit.py](./scripts/visual_audit.py) on the generated HTML (top viewport + any complex/boss exercise isolated via `--section ej-<N> --light`):
```bash
python "<SKILL_DIR>/scripts/visual_audit.py" <output.html> --out <scratch_dir> --prefix reel_top
python "<SKILL_DIR>/scripts/visual_audit.py" <output.html> --out <scratch_dir> --prefix reel_boss --section ej-11 --light
```
Inspect the generated PNGs in parallel via `view_file` / `read_file`. Check strictly for:
- Scoped `\textcolor` (zero color leaks across terms)
- Rose `\cancel{}` slashes legible and aligned
- Zero phantom vertical scrollbars on tall fractions
- Clean contrast in both dark and light themes

---

## 3. Scaling to Massive Guides ($\ge 12$ Long Multi-Part Problems)
For short/medium guides (1–18 concise exercises), solve and verify in a single clean pass. For massive multi-part exams ($\ge 12$ long physics/control/EM problems), fan out independent problem slices via `run_workflow` (if mounted) or `invoke_subagent` (each worker verifies its slice with SymPy and writes a JSON fragment), then merge into one `reel_data.json` and compile deterministically via `render_reel.py` without an LLM rewriting the verified math.

---

## 4. Tone & Hygiene Firewall
- **HTML deliverable text:** Crisp, objective technical Spanish/English matching the user's course. Zero slang, zero motivational fluff, zero decorative emojis.
- **Scratch discipline:** Keep `verify_reel.py`, `reel_data.json`, cropped temp pages, and audit PNGs inside `<Artifact Directory>/scratch/`; write only the final clean `.html` to the user's target output directory.