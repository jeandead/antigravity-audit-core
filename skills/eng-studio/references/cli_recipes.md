# CLI & Library Recipes (Cross-Platform Reference)

Load this file only when checking exact CLI flags or starter snippets on Windows or Linux/macOS hosts.

## 1. Python Ephemeral Execution (`uv run`)
Never install global packages with `pip`. Always lint first with `ruff check`:
```bash
ruff check calc_and_plot.py --fix

# Mechanical / 2D drawings / numerical modeling
uv run --with numpy,scipy,matplotlib,sympy python calc_and_plot.py

# Control systems (Bode, Nyquist, step metrics, LQR)
uv run --with control,scipy,matplotlib python control_design.py

# Electrical schematics + SPICE raw parsing
uv run --with schemdraw,matplotlib,spicelib python circuit_audit.py
```

### Matplotlib 2D Technical Drawing Defaults
```python
import matplotlib.pyplot as plt
plt.rcParams.update({
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "font.size": 9,
    "axes.edgecolor": "#333333",
})
# Use ax.set_aspect("equal") for mechanical sections/CAD views.
# Use FancyArrowPatch(arrowstyle="<->") for dimension lines.
# Reserve margin with ax.margins(0.15) so callouts never clip.
```

### Python-Control Metrics Snippet
```python
import control as ct
info = ct.step_info(sys_cl)
gm, pm, wcg, wcp = ct.margin(sys_ol)
print(f"tr={info['RiseTime']:.3f}s | Mp={info['Overshoot']:.2f}% | ts={info['SettlingTime']:.3f}s | PM={pm:.1f}deg")
```

## 2. Electrical Simulation (`LTspice` on Windows / `ngspice` on Linux)

**Windows (`LTspice` Batch Mode):**
```powershell
LTspice -b -Run circuit.cir
Get-Content circuit.log | Select-String -Pattern "Error|Warning|meas|v\("
```
Prefer `.meas` directives inside `.cir` netlists for deterministic pass/fail stdout checks without GUI clicks.

**Linux / Remote VM (`ngspice` Batch Mode):**
```bash
command -v ngspice || (sudo apt-get update -qq && sudo apt-get install -y -qq ngspice)
ngspice -b circuit.cir -o sim.log
```
Keep `.control ... wrdata out.txt v(out) ... .endc` inside the netlist to export clean numeric columns for `matplotlib`.

## 3. Offline HTML Workbench & Headless Browser Visual Audit
Compile verified JSON (embeds local `.png`/`.svg` figures as base64; zero external CDN unless `has_math: true`):
```bash
python "<SKILL_DIR>/scripts/render_workbench.py" wb_data.json -o workbench.html
python "<SKILL_DIR>/scripts/visual_audit.py" workbench.html --out <scratch_dir> --prefix wb --light
```
Inspect `<scratch_dir>/wb_dark.png` and `<scratch_dir>/wb_light.png` in parallel via `view_file` / `read_file`.

## 4. Formal LaTeX PDF Compilation (Level 3 — Formal Hand-Ins Only)

**Windows (`latexmk` via MiKTeX):**
```powershell
latexmk -pdf -interaction=nonstopmode -outdir=build report.tex
```

**Linux / macOS / Remote VM (`tectonic`):**
```bash
command -v tectonic || (mkdir -p ~/.local/bin && curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh && mv tectonic ~/.local/bin/ && export PATH="$HOME/.local/bin:$PATH")
tectonic report.tex
```
Reserve PDF compilation strictly for formal external or university submissions; use Level 2 HTML Workbench for all personal engineering, CAD, circuit, and automotive work.
