# Workbench Composition Patterns (load on demand)

Fetch this file only when building a Level 2 workbench for a case that does not match a previous payload. The renderer is domain-agnostic: the domain lives in the JSON, never in the template.

## 1. Audience Calibration (decide before choosing blocks)

| Audience | Language | Dominant blocks | Avoid |
| :--- | :--- | :--- | :--- |
| Non-technical owner/operator | Plain verbs, observable symptoms, explicit consequences | `kpis`, `callout`, `do_dont`, `checklist`, `diagnostic_tree` (symptom → action) | Equations, `calc`, `has_math: true` |
| Technician with tools (scanner, multimeter) | Measurements, specs, read-only vs. write actions | `diagnostic_tree` (test → measure), `table` (specs/torques), `checklist` | Motivational prose |
| Engineer / designer | Verified metrics, margins, trade-offs | `kpis` (gates), `calc`, `figure`, `table` | Unverified rules of thumb |

## 2. Canonical Section Order

`kpis` (header) → `callout` (key risk/context) → `figure` (cost/metric evidence) → `do_dont` (operating rules) → `checklist` (periodic tasks, persisted) → `diagnostic_tree` (symptom/fault routing) → `table` (calendar, specs, BOM) → `footer` (sources + disclaimer).

Drop any block that does not drive a decision or an action.

## 3. Recipes by Case Type

| Case | Sections (in order) |
| :--- | :--- |
| Vehicle ownership / maintenance guide | Cost-of-neglect figure; operating `do_dont` (one card per subsystem, `critical` for catastrophic modes); weekly/monthly `checklist`; warning-light `diagnostic_tree` with `pass_label`/`fail_label` set to actions; service calendar `table` |
| Garage repair / fault diagnosis | Safety `callout` (danger); tool/part `table`; sequential `diagnostic_tree` (test → measure → branch); torque `table`; post-repair `checklist` |
| Circuit bring-up | Power-on `callout`; rail `kpis`; probe-point `checklist` with `spec`; fault `diagnostic_tree`; SPICE/measurement `figure` |
| CAD / fabrication | Tolerance `kpis`; BOM `table`; assembly `checklist`; stack-up `calc`; process `do_dont` |
| Software/SRE runbook | SLO `kpis`; incident `diagnostic_tree`; `do_dont` for destructive commands; rollback `checklist` |
| Any new practical case | Identify: (a) catastrophic failure modes → `do_dont critical`; (b) recurring tasks → `checklist`; (c) observable symptoms → `diagnostic_tree`; (d) reference values → `table`; (e) one quantified argument → `figure`/`kpis` |

## 4. Block Contract Notes

- `do_dont`: `items[] {do: bool, title, why}`; optional `title`, `tag`, `critical`, `rule`, `check` (+ `rule_label`, `check_label`). Rejected items render with a red ✕ and bold red text, **never strikethrough** (readability).
- `diagnostic_tree`: `nodes[] {step, test|symptom, measure?, if_pass, if_fail}`; labels via block- or node-level `pass_label` / `fail_label` (e.g. "SÍ →", "NO →").
- Top level: `progress_bar` (default true), `print_button` (default true), `footer` (string), `has_math` (default false; enable only if KaTeX is unavoidable).
- Every number in a block must come from `calc_and_plot.py` or a cited source (manual page, datasheet). Mark unconfirmed field claims as "verify on site".

## 5. Delivery Gate

Audit at **390 px** (mobile/WhatsApp) and **820 px**, dark and light, with `scripts/visual_audit.py` (use `--section <id>` for long sections). Reject: horizontal scroll, tables wider than 3 columns at 390 px, clipped figure labels.
