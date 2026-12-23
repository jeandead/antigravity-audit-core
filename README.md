# Antigravity Audit-Core

Global agent ruleset (`AGENTS.md`, modular by OS) and engineering/STEM skills (`eng-studio`, `stem-reel`) for Antigravity.

## Contents

- [`agents/base.md`](./agents/base.md): Shared core ruleset (Sections 0–5: **Audit-Core & Technical Director**) enforcing epistemic frame routing, first-principles validation, Goodhart objective-function checks, engineering heuristic guardrails, confidence scoring (`[CS: X%]`), and tone firewall between chat and formal deliverables.
- [`agents/section6.linux.md`](./agents/section6.linux.md): Section 6 execution protocol for **Linux / macOS / Antigravity Cloud VM** (`uv`, `tectonic`, `ngspice`, `rg`, clean Git PR branches).
- [`agents/section6.windows.md`](./agents/section6.windows.md): Section 6 execution protocol for **Windows local hosts** (worktree isolation, `eza`, `pyright`, `fd`, `ast-grep`, `latexmk`/MiKTeX, `LTspice`).
- [`skills/eng-studio/`](./skills/eng-studio/): Multi-domain engineering workbench skill v2.0 (`SKILL.md`, `references/cli_recipes.md`, `scripts/render_workbench.py`, `scripts/visual_audit.py`, `templates/report.tex`) enforcing Single-Script Truth via `uv`/Python + `LTspice`/`ngspice`, `state.md` persistence, offline-first Semantic HTML Workbenches (persistent `localStorage` checklists, diagnostic trees, BOM/torque tables, base64 300 DPI figures), headless browser visual auditing, and LaTeX PDFs strictly for formal submissions.
- [`skills/stem-reel/`](./skills/stem-reel/): Zero-friction Worked-Example Pattern Reel compiler v2.0 (`SKILL.md`, `pyproject.toml`, `uv.lock`, `references/ti_nspire_cas.md`, `scripts/render_reel.py`, `scripts/pdf_router.py`, `scripts/visual_audit.py`) grounded in Sweller's Worked-Example Effect and Carlson & Bloom's 4-phase framework: SymPy/NumPy verification gate, explicit `✕/✓` rule rejection, exam-paper algebra with rose `\cancel{}` slashes and 1:1 micro-annotations, surgical PDF diagram cropping, and headless browser visual audit.
- [`INSTALL.md`](./INSTALL.md): OS-branched global installation instructions targeting canonical Antigravity paths (`~/.gemini/AGENTS.md` across all surfaces; `~/.gemini/config/skills/` on Desktop/CLI/IDE vs `~/.gemini/skills/` on Remote VMs) with duplicate-rule cleanup and clean UTF-8 PowerShell assembly.

## Quick Install

See [`INSTALL.md`](./INSTALL.md) for Windows PowerShell and agent-assisted install instructions.

**Linux / macOS / Antigravity Cloud VM:**
```bash
(
  set -euo pipefail
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "$TMP_DIR"' EXIT
  TS="$(date +%Y%m%d%H%M%S)"

  if [ -d /opt/antigravity ] || [ -f "$HOME/.gemini/.skills-sync-manifest.json" ]; then
    SKILLS_DIR="$HOME/.gemini/skills"
  else
    SKILLS_DIR="$HOME/.gemini/config/skills"
  fi

  git clone --depth 1 https://github.com/jeandead/antigravity-audit-core.git "$TMP_DIR"
  mkdir -p "$HOME/.gemini" "$SKILLS_DIR"

  if [ -f "$HOME/.gemini/AGENTS.md" ]; then
    cp "$HOME/.gemini/AGENTS.md" "$HOME/.gemini/AGENTS.md.bak.$TS"
  fi
  if [ -f "$HOME/.gemini/config/AGENTS.md" ]; then
    mv "$HOME/.gemini/config/AGENTS.md" "$HOME/.gemini/config/AGENTS.md.bak.$TS"
  fi

  cat "$TMP_DIR/agents/base.md" "$TMP_DIR/agents/section6.linux.md" > "$HOME/.gemini/AGENTS.md"
  for skill in "$TMP_DIR"/skills/*; do
    name="$(basename "$skill")"
    rm -rf "$SKILLS_DIR/$name"
    cp -r "$skill" "$SKILLS_DIR/$name"
  done
)
```
