#!/usr/bin/env python3
"""Offline-first Semantic HTML Engineering Workbench compiler for eng-studio v2.0.

Architecture: Separation of verified engineering data (Python/LTspice/CAD metrics, BOMs,
diagnostic trees, checklists, 300 DPI figures) from a frozen, zero-AI-slop semantic CSS
design system. Offline-capable by default (zero external CDNs unless has_math=true; all
local PNG/SVG figures embedded as base64 data URIs). Includes persistent localStorage
checklists for workshop/garage diagnostics and clean @media print support.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import pathlib
import re
import sys

BARE_COLOR_RE = re.compile(r"(?<!text)\\color\{")


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "workbench"


def embed_figure(fig_ref: str, base_dir: pathlib.Path) -> str:
    if fig_ref.startswith("data:"):
        return fig_ref
    path = pathlib.Path(fig_ref)
    if not path.is_absolute():
        path = base_dir / path
    if not path.is_file():
        raise FileNotFoundError(f"Referenced figure not found: {path}")
    mime, _ = mimetypes.guess_type(path.name)
    if not mime:
        mime = "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def validate_payload(data: dict) -> list[str]:
    errors: list[str] = []
    for key in ("title", "sections"):
        if key not in data or not data[key]:
            errors.append(f"Missing or empty top-level key: '{key}'")
    if errors:
        return errors

    for idx, sec in enumerate(data["sections"], 1):
        if not sec.get("id") or not sec.get("title"):
            errors.append(f"Section #{idx} must define 'id' and 'title'.")
        for bidx, blk in enumerate(sec.get("blocks", []), 1):
            btype = blk.get("type")
            if btype not in {"checklist", "diagnostic_tree", "table", "figure", "calc", "callout", "text"}:
                errors.append(f"Section '{sec.get('id')}' block #{bidx}: unsupported type '{btype}'.")
            if btype == "calc":
                for item in blk.get("items", []):
                    tex = item.get("tex", "")
                    if tex and BARE_COLOR_RE.search(tex):
                        errors.append(
                            f"Section '{sec.get('id')}': forbidden bare \\color{{...}} in calc tex. Use \\textcolor{{...}}."
                        )
    return errors


def render_block(blk: dict, base_dir: pathlib.Path, storage_key: str) -> str:
    btype = blk["type"]

    if btype == "callout":
        level = blk.get("level", "info")
        if level not in {"info", "warn", "danger"}:
            level = "info"
        icon = {"info": "i", "warn": "!", "danger": "✕"}[level]
        title = html.escape(blk.get("title", "Nota"))
        text = html.escape(blk.get("text", ""))
        return (
            f'<div class="callout {level}">'
            f'<span class="callout-ico">{icon}</span>'
            f"<div><strong>{title}</strong><p>{text}</p></div></div>"
        )

    if btype == "text":
        paras = blk.get("paragraphs") or ([blk["text"]] if blk.get("text") else [])
        inner = "".join(f"<p>{html.escape(p)}</p>" for p in paras)
        return f'<div class="prose-blk">{inner}</div>'

    if btype == "checklist":
        rows = []
        for idx, item in enumerate(blk.get("items", []), 1):
            cid = html.escape(item.get("id") or f"chk-{idx}")
            title = html.escape(item["title"])
            spec = (
                f'<span class="spec-pill">{html.escape(item["spec"])}</span>'
                if item.get("spec")
                else ""
            )
            detail = (
                f'<div class="chk-detail">{html.escape(item["detail"])}</div>'
                if item.get("detail")
                else ""
            )
            rows.append(
                f'<label class="chk-row" data-chk-id="{cid}">'
                f'<input type="checkbox" data-store="{html.escape(storage_key)}:{cid}" />'
                f'<div class="chk-body"><div class="chk-head"><span class="chk-title">{title}</span>{spec}</div>{detail}</div>'
                f"</label>"
            )
        return f'<div class="chk-list">{"".join(rows)}</div>'

    if btype == "diagnostic_tree":
        cards = []
        for idx, node in enumerate(blk.get("nodes", []), 1):
            step = html.escape(node.get("step", f"Paso {idx}"))
            test = html.escape(node["test"])
            measure = (
                f'<span class="spec-pill">{html.escape(node["measure"])}</span>'
                if node.get("measure")
                else ""
            )
            ok_act = html.escape(node["if_pass"])
            fail_act = html.escape(node["if_fail"])
            cards.append(
                f'<div class="diag-card">'
                f'<div class="diag-head"><span class="diag-step">{step}</span>{measure}</div>'
                f'<div class="diag-test">{test}</div>'
                f'<div class="diag-branches">'
                f'<div class="branch pass"><span class="br-lbl">✓ PASA</span> {ok_act}</div>'
                f'<div class="branch fail"><span class="br-lbl">✕ FALLA</span> {fail_act}</div>'
                f"</div></div>"
            )
        return f'<div class="diag-stack">{"".join(cards)}</div>'

    if btype == "table":
        headers = "".join(f"<th>{html.escape(str(h))}</th>" for h in blk.get("headers", []))
        body_rows = []
        for row in blk.get("rows", []):
            cells = []
            for cell in row:
                raw = str(cell)
                low = raw.strip().upper()
                if low in {"PASS", "OK", "LISTO"}:
                    cells.append(f'<td><span class="st-badge pass">{html.escape(raw)}</span></td>')
                elif low in {"WARN", "REVISAR"}:
                    cells.append(f'<td><span class="st-badge warn">{html.escape(raw)}</span></td>')
                elif low in {"FAIL", "FALLA", "CRÍTICO", "CRITICO"}:
                    cells.append(f'<td><span class="st-badge fail">{html.escape(raw)}</span></td>')
                else:
                    cells.append(f"<td>{html.escape(raw)}</td>")
            body_rows.append(f'<tr>{"".join(cells)}</tr>')
        return f'<div class="tbl-wrap"><table><thead><tr>{headers}</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>'

    if btype == "figure":
        uri = embed_figure(blk["path"], base_dir)
        cap = f'<figcaption>{html.escape(blk["caption"])}</figcaption>' if blk.get("caption") else ""
        alt = html.escape(blk.get("caption", "Figura técnica"))
        return f'<figure class="tech-fig"><img src="{uri}" alt="{alt}" loading="lazy" />{cap}</figure>'

    if btype == "calc":
        rows = []
        for item in blk.get("items", []):
            lbl = html.escape(item.get("label", ""))
            note = f'<div class="calc-note">{html.escape(item["note"])}</div>' if item.get("note") else ""
            if item.get("tex"):
                eq_html = f'<div class="calc-tex">$${item["tex"]}$$</div>'
            else:
                expr = html.escape(item.get("expr", ""))
                res = html.escape(item.get("result", ""))
                eq_html = (
                    f'<div class="calc-mono"><span>{expr}</span>'
                    + (f' <strong class="calc-res">= {res}</strong>' if res else "")
                    + "</div>"
                )
            rows.append(
                '<div class="calc-row">'
                + (f'<div class="calc-lbl">{lbl}</div>' if lbl else "")
                + eq_html
                + note
                + "</div>"
            )
        return f'<div class="calc-box">{"".join(rows)}</div>'

    return ""


def build_html(data: dict, base_dir: pathlib.Path) -> str:
    title = html.escape(data["title"])
    subtitle = html.escape(data.get("subtitle", ""))
    brand = html.escape(data.get("brand", "ENG-STUDIO · WORKBENCH v2"))
    storage_key = slugify(data.get("storage_key") or data["title"])
    has_math = bool(data.get("has_math", False))

    katex_head = (
        """  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"></script>"""
        if has_math
        else ""
    )

    kpis_html = ""
    if data.get("kpis"):
        cards = []
        for k in data["kpis"]:
            st = k.get("status", "info")
            if st not in {"pass", "warn", "fail", "info"}:
                st = "info"
            target = f'<small>{html.escape(k["target"])}</small>' if k.get("target") else ""
            cards.append(
                f'<div class="kpi {st}">'
                f'<span class="kpi-lbl">{html.escape(k["label"])}</span>'
                f'<strong class="kpi-val">{html.escape(str(k["value"]))}</strong>'
                f"{target}</div>"
            )
        kpis_html = f'<div class="kpi-grid">{"".join(cards)}</div>'

    nav_pills = []
    sections_html = []
    has_checklists = False
    for sec in data["sections"]:
        sid = html.escape(sec["id"])
        stitle = html.escape(sec["title"])
        sdesc = f'<p class="sec-desc">{html.escape(sec["desc"])}</p>' if sec.get("desc") else ""
        nav_pills.append(f'<a class="nav-pill" href="#{sid}">{stitle}</a>')
        rendered_blocks = []
        for blk in sec.get("blocks", []):
            if blk.get("type") == "checklist":
                has_checklists = True
            rendered_blocks.append(render_block(blk, base_dir, storage_key))
        sections_html.append(
            f'<section class="wb-sec" id="{sid}">'
            f'<div class="sec-hdr"><h2>{stitle}</h2>{sdesc}</div>'
            f'{"".join(rendered_blocks)}'
            f"</section>"
        )

    chk_controls = (
        '<span class="chk-counter" id="chk-counter">0/0</span>'
        '<button class="btn" id="btn-reset" type="button">Reset Checks</button>'
        if has_checklists
        else ""
    )

    meta_pills = ""
    if data.get("meta"):
        bits = "".join(
            f'<span><b>{html.escape(str(k))}:</b> {html.escape(str(v))}</span>'
            for k, v in data["meta"].items()
        )
        meta_pills = f'<div class="meta-bar">{bits}</div>'

    return f"""<!DOCTYPE html>
<html lang="es" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
{katex_head}
  <style>
    :root {{
      --bg: #0b0f17;
      --surface: #121826;
      --surface-2: #182133;
      --paper: #0f1522;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --dim: #64748b;
      --border: #1e293b;
      --accent: #38bdf8;
      --accent-bg: rgba(56, 189, 248, 0.10);
      --ok: #34d399;
      --ok-bg: rgba(16, 185, 129, 0.10);
      --ok-border: rgba(52, 211, 153, 0.35);
      --warn: #f59e0b;
      --warn-bg: rgba(245, 158, 11, 0.10);
      --warn-border: rgba(245, 158, 11, 0.38);
      --fail: #f87171;
      --fail-bg: rgba(248, 113, 113, 0.10);
      --fail-border: rgba(248, 113, 113, 0.38);
    }}
    [data-theme="light"] {{
      --bg: #f4f6fa;
      --surface: #ffffff;
      --surface-2: #eef2f7;
      --paper: #f8fafc;
      --text: #0f172a;
      --muted: #475569;
      --dim: #64748b;
      --border: #dbe3ee;
      --accent: #0284c7;
      --accent-bg: #e0f2fe;
      --ok: #059669;
      --ok-bg: #ecfdf5;
      --ok-border: #6ee7b7;
      --warn: #d97706;
      --warn-bg: #fffbeb;
      --warn-border: #fcd34d;
      --fail: #dc2626;
      --fail-bg: #fef2f2;
      --fail-border: #fca5a5;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 14.5px;
      line-height: 1.5;
    }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 100;
      backdrop-filter: blur(10px);
      background: color-mix(in srgb, var(--bg) 88%, transparent);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 820px;
      margin: 0 auto;
      padding: 9px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }}
    .brand {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0.05em;
      color: var(--accent);
    }}
    .controls {{ display: flex; gap: 6px; align-items: center; }}
    .chk-counter {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      font-weight: 700;
      padding: 4px 8px;
      border-radius: 7px;
      background: var(--ok-bg);
      border: 1px solid var(--ok-border);
      color: var(--ok);
    }}
    .btn {{
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 12px;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 8px;
      cursor: pointer;
    }}
    .container {{
      max-width: 820px;
      margin: 0 auto;
      padding: 18px 14px 88px;
    }}
    header {{
      margin-bottom: 16px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }}
    header h1 {{
      margin: 0 0 5px;
      font-size: 24px;
      letter-spacing: -0.02em;
      line-height: 1.2;
    }}
    header p {{ margin: 0; color: var(--muted); font-size: 13.5px; }}
    .meta-bar {{
      margin-top: 10px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px 14px;
      font-size: 12px;
      color: var(--muted);
    }}
    .meta-bar b {{ color: var(--text); }}

    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
      gap: 8px;
      margin-bottom: 16px;
    }}
    .kpi {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      border-radius: 10px;
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}
    .kpi.pass {{ border-left-color: var(--ok); background: linear-gradient(180deg, var(--ok-bg), var(--surface) 90%); }}
    .kpi.warn {{ border-left-color: var(--warn); background: linear-gradient(180deg, var(--warn-bg), var(--surface) 90%); }}
    .kpi.fail {{ border-left-color: var(--fail); background: linear-gradient(180deg, var(--fail-bg), var(--surface) 90%); }}
    .kpi-lbl {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
    }}
    .kpi-val {{ font-size: 18px; letter-spacing: -0.01em; color: var(--text); }}
    .kpi.pass .kpi-val {{ color: var(--ok); }}
    .kpi.warn .kpi-val {{ color: var(--warn); }}
    .kpi.fail .kpi-val {{ color: var(--fail); }}
    .kpi small {{ font-size: 11.5px; color: var(--dim); }}

    .nav-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 20px;
    }}
    .nav-pill {{
      text-decoration: none;
      font-size: 12px;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--muted);
    }}
    .nav-pill:hover {{ border-color: var(--accent); color: var(--accent); }}

    .wb-sec {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      margin-bottom: 18px;
      scroll-margin-top: 58px;
    }}
    .sec-hdr {{
      margin-bottom: 12px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }}
    .sec-hdr h2 {{
      margin: 0;
      font-size: 15px;
      letter-spacing: 0.03em;
      text-transform: uppercase;
      color: var(--accent);
    }}
    .sec-desc {{ margin: 4px 0 0; font-size: 13px; color: var(--muted); }}

    /* Callouts */
    .callout {{
      display: grid;
      grid-template-columns: 24px 1fr;
      gap: 8px;
      padding: 10px 12px;
      border-radius: 10px;
      margin: 10px 0;
      font-size: 13px;
    }}
    .callout.info {{ background: var(--accent-bg); border: 1px solid color-mix(in srgb, var(--accent) 40%, var(--border)); }}
    .callout.warn {{ background: var(--warn-bg); border: 1px solid var(--warn-border); }}
    .callout.danger {{ background: var(--fail-bg); border: 1px solid var(--fail-border); }}
    .callout-ico {{
      width: 22px; height: 22px; border-radius: 50%;
      display: grid; place-items: center;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px; font-weight: 900;
    }}
    .callout.info .callout-ico {{ background: var(--accent); color: #0b0f17; }}
    .callout.warn .callout-ico {{ background: var(--warn); color: #0b0f17; }}
    .callout.danger .callout-ico {{ background: var(--fail); color: #0b0f17; }}
    .callout p {{ margin: 2px 0 0; color: var(--muted); }}

    /* Prose */
    .prose-blk p {{ margin: 0 0 8px; color: var(--text); }}
    .prose-blk p:last-child {{ margin-bottom: 0; }}

    /* Interactive Checklist */
    .chk-list {{ display: flex; flex-direction: column; gap: 7px; margin: 10px 0; }}
    .chk-row {{
      display: grid;
      grid-template-columns: 20px 1fr;
      gap: 10px;
      align-items: start;
      padding: 9px 11px;
      border-radius: 10px;
      background: var(--paper);
      border: 1px solid var(--border);
      cursor: pointer;
    }}
    .chk-row input[type="checkbox"] {{
      width: 16px; height: 16px; margin-top: 2px;
      accent-color: var(--ok);
      cursor: pointer;
    }}
    .chk-row.done {{
      opacity: 0.65;
      border-color: var(--ok-border);
      background: color-mix(in srgb, var(--ok-bg) 55%, var(--paper));
    }}
    .chk-row.done .chk-title {{ text-decoration: line-through; }}
    .chk-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .chk-title {{ font-weight: 600; color: var(--text); }}
    .chk-detail {{ margin-top: 3px; font-size: 12.5px; color: var(--muted); }}
    .spec-pill {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11.5px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 6px;
      background: var(--accent-bg);
      color: var(--accent);
      white-space: nowrap;
    }}

    /* Diagnostic Decision Tree */
    .diag-stack {{ display: flex; flex-direction: column; gap: 10px; margin: 10px 0; }}
    .diag-card {{
      background: var(--paper);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 11px 12px;
    }}
    .diag-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 5px;
    }}
    .diag-step {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--accent);
    }}
    .diag-test {{ font-weight: 600; margin-bottom: 8px; }}
    .diag-branches {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 7px;
    }}
    .branch {{
      padding: 7px 10px;
      border-radius: 8px;
      font-size: 12.5px;
      line-height: 1.4;
      color: var(--text);
    }}
    .branch.pass {{ background: var(--ok-bg); border: 1px solid var(--ok-border); }}
    .branch.fail {{ background: var(--fail-bg); border: 1px solid var(--fail-border); }}
    .br-lbl {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 10.5px;
      font-weight: 800;
      margin-right: 4px;
    }}
    .branch.pass .br-lbl {{ color: var(--ok); }}
    .branch.fail .br-lbl {{ color: var(--fail); }}

    /* Tables */
    .tbl-wrap {{ overflow-x: auto; margin: 10px 0; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{
      padding: 8px 10px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }}
    th {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      background: var(--surface-2);
    }}
    tr:last-child td {{ border-bottom: none; }}
    .st-badge {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11px;
      font-weight: 800;
      padding: 2px 7px;
      border-radius: 999px;
    }}
    .st-badge.pass {{ background: var(--ok-bg); color: var(--ok); border: 1px solid var(--ok-border); }}
    .st-badge.warn {{ background: var(--warn-bg); color: var(--warn); border: 1px solid var(--warn-border); }}
    .st-badge.fail {{ background: var(--fail-bg); color: var(--fail); border: 1px solid var(--fail-border); }}

    /* Figures */
    .tech-fig {{
      margin: 12px 0;
      padding: 10px;
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 10px;
      text-align: center;
    }}
    .tech-fig img {{
      max-width: 100%;
      height: auto;
      display: block;
      margin: 0 auto;
      cursor: zoom-in;
    }}
    .tech-fig figcaption {{ margin-top: 6px; font-size: 12px; color: #475569; }}

    /* Calc blocks */
    .calc-box {{
      background: var(--paper);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      margin: 10px 0;
      display: flex;
      flex-direction: column;
      gap: 9px;
    }}
    .calc-row {{
      padding-bottom: 8px;
      border-bottom: 1px solid color-mix(in srgb, var(--border) 55%, transparent);
    }}
    .calc-row:last-child {{ border-bottom: none; padding-bottom: 0; }}
    .calc-lbl {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--accent);
      margin-bottom: 3px;
    }}
    .calc-mono {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 13px;
      overflow-x: auto;
    }}
    .calc-res {{ color: var(--ok); }}
    .calc-tex {{ overflow-x: auto; overflow-y: hidden; padding: 4px 0; scrollbar-width: thin; }}
    .calc-tex .katex-display,
    .calc-tex .katex-display > .katex {{ margin: 0.1em 0; text-align: left !important; }}
    .calc-note {{ margin-top: 3px; font-size: 12.5px; color: var(--muted); }}

    /* Lightbox */
    .lightbox {{
      display: none; position: fixed; inset: 0; z-index: 300;
      background: rgba(5, 8, 15, 0.90);
      padding: 20px; place-items: center; cursor: zoom-out;
    }}
    .lightbox.open {{ display: grid; }}
    .lightbox img {{ max-width: 96vw; max-height: 92vh; background: #fff; border-radius: 10px; padding: 8px; }}

    @media print {{
      .topbar, .nav-row, .lightbox {{ display: none !important; }}
      body {{ background: #ffffff; color: #0f172a; }}
      .wb-sec, .kpi, .diag-card, .chk-row {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <nav class="topbar">
    <div class="topbar-inner">
      <div class="brand">{brand}</div>
      <div class="controls">
        {chk_controls}
        <button class="btn" id="btn-theme" type="button">Claro</button>
      </div>
    </div>
  </nav>

  <main class="container">
    <header>
      <h1>{title}</h1>
      <p>{subtitle}</p>
      {meta_pills}
    </header>

    {kpis_html}

    <div class="nav-row">{"".join(nav_pills)}</div>

    {"".join(sections_html)}
  </main>

  <div class="lightbox" id="lightbox"><img id="lb-img" alt="Zoom" /></div>

  <script>
    window.addEventListener("load", () => {{
      if (typeof renderMathInElement === "function") {{
        renderMathInElement(document.body, {{
          delimiters: [
            {{ left: "$$", right: "$$", display: true }},
            {{ left: "$", right: "$", display: false }}
          ],
          throwOnError: false,
          trust: true
        }});
      }}
    }});

    const btnTheme = document.getElementById("btn-theme");
    btnTheme.addEventListener("click", () => {{
      const root = document.documentElement;
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      btnTheme.textContent = next === "dark" ? "Claro" : "Oscuro";
    }});

    const boxes = Array.from(document.querySelectorAll('input[type="checkbox"][data-store]'));
    const counter = document.getElementById("chk-counter");
    function syncCounter() {{
      if (!counter) return;
      const done = boxes.filter((b) => b.checked).length;
      counter.textContent = `${{done}}/${{boxes.length}} listos`;
    }}
    boxes.forEach((box) => {{
      const key = box.dataset.store;
      if (localStorage.getItem(key) === "1") {{
        box.checked = true;
        box.closest(".chk-row").classList.add("done");
      }}
      box.addEventListener("change", () => {{
        localStorage.setItem(key, box.checked ? "1" : "0");
        box.closest(".chk-row").classList.toggle("done", box.checked);
        syncCounter();
      }});
    }});
    syncCounter();

    const btnReset = document.getElementById("btn-reset");
    if (btnReset) {{
      btnReset.addEventListener("click", () => {{
        boxes.forEach((box) => {{
          box.checked = false;
          localStorage.removeItem(box.dataset.store);
          box.closest(".chk-row").classList.remove("done");
        }});
        syncCounter();
      }});
    }}

    const lb = document.getElementById("lightbox");
    const lbImg = document.getElementById("lb-img");
    document.querySelectorAll(".tech-fig img").forEach((img) => {{
      img.addEventListener("click", () => {{
        lbImg.src = img.src;
        lb.classList.add("open");
      }});
    }});
    lb.addEventListener("click", () => lb.classList.remove("open"));
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile verified JSON into an offline eng-studio HTML workbench.")
    parser.add_argument("input_json", type=pathlib.Path, help="Verified workbench JSON payload.")
    parser.add_argument("-o", "--output", type=pathlib.Path, required=True, help="Target HTML output path.")
    args = parser.parse_args()

    if not args.input_json.is_file():
        print(f"ERROR: JSON file not found: {args.input_json}", file=sys.stderr)
        return 1

    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    errors = validate_payload(data)
    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    out_html = build_html(data, args.input_json.parent)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(out_html, encoding="utf-8")
    print(f"GENERATED: {args.output} ({args.output.stat().st_size} bytes, {len(data['sections'])} sections)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
