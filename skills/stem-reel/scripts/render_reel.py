#!/usr/bin/env python3
"""Worked-Example Pattern-Recognition HTML Reel compiler for stem-reel v2.0.

Architecture: Strict separation of verified mathematical data (JSON) from frozen semantic
CSS/KaTeX presentation. Implements Carlson & Bloom (2005) 4-phase flow + Sweller Worked-Example
Effect with zero click gates, explicit rule rejection, paper-style \\cancel{} algebra,
1:1 micro-annotations, optional base64 figure embedding, and fail-fast KaTeX linting.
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
import urllib.request

BARE_COLOR_RE = re.compile(r"(?<!text)\\color\{")
KATEX_VERSION = "0.16.11"
KATEX_CDN_BASE = f"https://cdn.jsdelivr.net/npm/katex@{KATEX_VERSION}/dist/"


def build_katex_head(offline: bool) -> str:
    """Return KaTeX <head> tags: CDN links by default, or cached inline CSS/JS/WOFF2 for --offline."""
    if not offline:
        return (
            f'  <link rel="stylesheet" href="{KATEX_CDN_BASE}katex.min.css" crossorigin="anonymous" />\n'
            f'  <script defer src="{KATEX_CDN_BASE}katex.min.js" crossorigin="anonymous"></script>\n'
            f'  <script defer src="{KATEX_CDN_BASE}contrib/auto-render.min.js" crossorigin="anonymous"></script>'
        )

    cache_file = pathlib.Path.home() / ".cache" / "stem-reel" / f"katex-{KATEX_VERSION}-inline.html"
    if cache_file.is_file():
        return cache_file.read_text(encoding="utf-8")

    def _fetch(rel_path: str) -> bytes:
        with urllib.request.urlopen(KATEX_CDN_BASE + rel_path, timeout=30) as resp:
            return resp.read()

    css = _fetch("katex.min.css").decode("utf-8")
    katex_js = _fetch("katex.min.js").decode("utf-8")
    autorender_js = _fetch("contrib/auto-render.min.js").decode("utf-8")

    # Keep only WOFF2 font faces (supported by all modern browsers) to minimize single-file size
    css = re.sub(r",url\(fonts/[^)]+\.(?:woff|ttf)\)format\([^)]+\)", "", css)
    font_cache: dict[str, str] = {}

    def _inline_woff2(match: re.Match[str]) -> str:
        fname = match.group(1)
        if fname not in font_cache:
            font_cache[fname] = base64.b64encode(_fetch(f"fonts/{fname}")).decode("ascii")
        return f"url(data:font/woff2;base64,{font_cache[fname]})"

    css = re.sub(r"url\(fonts/([^)]+\.woff2)\)", _inline_woff2, css)
    snippet = f"  <style>{css}</style>\n  <script>{katex_js}</script>\n  <script>{autorender_js}</script>"

    try:
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(snippet, encoding="utf-8")
    except OSError:
        pass
    return snippet


def embed_figure(fig_ref: str, base_dir: pathlib.Path) -> str:
    """Embed a local PNG/JPG/WEBP/SVG figure as a portable base64 data URI."""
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
    """Fail-fast validation of schema integrity and KaTeX macro hygiene."""
    errors: list[str] = []
    for key in ("title", "families", "exercises"):
        if key not in data or not data[key]:
            errors.append(f"Missing or empty top-level key: '{key}'")
    if errors:
        return errors

    ex_by_num: dict[int | str, dict] = {}
    for ex in data["exercises"]:
        num = ex.get("num")
        if num is None:
            errors.append("Exercise entry missing 'num'.")
            continue
        if num in ex_by_num:
            errors.append(f"Duplicate exercise num: {num}")
        ex_by_num[num] = ex

        rules = ex.get("rules", [])
        if not any(bool(r.get("chosen")) for r in rules):
            errors.append(f"Exercise {num}: must have at least one rule with chosen=true.")
        if not ex.get("derivations"):
            errors.append(f"Exercise {num}: missing 'derivations'.")
        if not ex.get("result"):
            errors.append(f"Exercise {num}: missing 'result'.")

        # Scan every LaTeX field for bare \color{ (KaTeX switch bug; must use \textcolor{)
        tex_fields = [ex.get("prompt", ""), *ex.get("result", [])]
        for block in ex.get("derivations", []):
            for step in block.get("steps", []):
                tex_fields.append(step.get("tex", ""))
        for tf in tex_fields:
            if BARE_COLOR_RE.search(tf):
                errors.append(
                    f"Exercise {num}: forbidden bare \\color{{...}} detected (leaks across KaTeX group). "
                    f"Use \\textcolor{{#hex}}{{...}} instead."
                )
                break

    seen_in_families: set[int | str] = set()
    for fam in data["families"]:
        fid = fam.get("id", "?")
        for n in fam.get("nums", []):
            if n not in ex_by_num:
                errors.append(f"Family '{fid}' references unknown exercise num: {n}")
            seen_in_families.add(n)

    orphans = set(ex_by_num.keys()) - seen_in_families
    if orphans:
        errors.append(f"Exercises not assigned to any family: {sorted(orphans, key=str)}")

    return errors


def render_card(ex: dict, base_dir: pathlib.Path) -> str:
    num = ex["num"]
    num_label = f"{num:02d}" if isinstance(num, int) else str(num)
    badge = html.escape(ex.get("badge", "Patrón"))
    prompt = ex["prompt"]
    is_boss = bool(ex.get("is_boss"))
    card_cls = "card boss" if is_boss else "card"

    fig_html = ""
    if ex.get("figure"):
        uri = embed_figure(ex["figure"], base_dir)
        cap = (
            f'<figcaption>{html.escape(ex["figure_caption"])}</figcaption>'
            if ex.get("figure_caption")
            else ""
        )
        fig_html = f'<figure class="prompt-fig"><img src="{uri}" alt="Diagrama ejercicio {num_label}" />{cap}</figure>'

    rules_html = []
    for r in ex["rules"]:
        rname = html.escape(r["name"])
        rwhy = html.escape(r["why"])
        if r.get("chosen"):
            rules_html.append(
                f'<div class="rule-row pick">'
                f'<span class="rule-icon">✓</span>'
                f'<div><b>{rname}</b><span class="rule-sep"> — </span>'
                f'<span class="rule-why">{rwhy}</span></div></div>'
            )
        else:
            rules_html.append(
                f'<div class="rule-row drop">'
                f'<span class="rule-icon">✕</span>'
                f'<div><s>{rname}</s><span class="rule-sep"> — </span>'
                f'<span class="rule-why">{rwhy}</span></div></div>'
            )

    deriv_html = []
    for block in ex["derivations"]:
        rows = []
        for idx, step in enumerate(block["steps"], 1):
            rows.append(
                f'<div class="paper-row">'
                f'<div class="paper-idx">{idx}</div>'
                f'<div class="paper-body">'
                f'<div class="paper-math">$${step["tex"]}$$</div>'
                f'<div class="paper-note">{html.escape(step["note"])}</div>'
                f"</div></div>"
            )
        sub_hdr = (
            f'<div class="paper-sub">{html.escape(block["title"])}</div>'
            if block.get("title")
            else ""
        )
        deriv_html.append(f'<div class="paper-block">{sub_hdr}{"".join(rows)}</div>')

    res_lines = "".join(f'<div class="res-eq">$${r}$$</div>' for r in ex["result"])

    foot_bits = []
    if ex.get("takeaway"):
        foot_bits.append(
            f'<div class="foot-pill pattern"><span class="pill-lbl">PATRÓN</span> '
            f'{html.escape(ex["takeaway"])}</div>'
        )
    if ex.get("check"):
        foot_bits.append(
            f'<div class="foot-pill check"><span class="pill-lbl">CHECK</span> '
            f'{html.escape(ex["check"])}</div>'
        )
    if ex.get("cas"):
        foot_bits.append(
            f'<div class="foot-pill cas"><span class="pill-lbl">TI-CAS</span> '
            f'<code>{html.escape(ex["cas"])}</code></div>'
        )
    foot_html = f'<div class="foot-stack">{"".join(foot_bits)}</div>' if foot_bits else ""

    return f"""
    <article class="{card_cls}" data-num="{html.escape(str(num))}" data-family="{html.escape(str(ex.get('family', '')))}" id="ej-{html.escape(str(num))}">
      <div class="card-head">
        <span class="ej-num">EJERCICIO {num_label}</span>
        <span class="tag">{badge}</span>
      </div>
      <div class="prompt-box">$${prompt}$$</div>
      {fig_html}
      <div class="stage-lbl">1 · DECISIÓN DE REGLA</div>
      <div class="rules-box">{"".join(rules_html)}</div>
      <div class="stage-lbl">2 · DESARROLLO EN PAPEL (CON CANCELACIONES)</div>
      <div class="paper-sheet">{"".join(deriv_html)}</div>
      <div class="stage-lbl">3 · RESULTADO FINAL</div>
      <div class="result-box">{res_lines}</div>
      {foot_html}
    </article>"""


def build_html(data: dict, base_dir: pathlib.Path, offline: bool = False) -> str:
    ex_by_num = {e["num"]: e for e in data["exercises"]}
    brand = html.escape(data.get("brand", "STEM REEL v2 · SYMPY VERIFIED"))
    title = html.escape(data["title"])
    subtitle = html.escape(
        data.get(
            "subtitle",
            "Lectura lineal sin clics ni pausas: regla elegida (y descartadas) → desarrollo en hoja con cancelaciones → micro-nota por línea → resultado final.",
        )
    )

    conv_html = ""
    conventions = data.get("conventions") or []
    if conventions:
        items = "".join(f"<li>{html.escape(c)}</li>" for c in conventions)
        conv_html = (
            f'<aside class="conv-box">'
            f'<div class="conv-lbl">CONVENCIONES DE CÁTEDRA</div>'
            f"<ul>{items}</ul></aside>"
        )

    nav_chips = []
    sections_html = []
    for fam in data["families"]:
        fid = html.escape(fam["id"])
        ftitle = html.escape(fam["title"])
        fdesc = html.escape(fam.get("desc", ""))
        nums = fam["nums"]
        ej_list = ", ".join(f"Ej. {n}" for n in nums)
        nav_chips.append(
            f'<a class="nav-chip" href="#{fid}">'
            f"<strong>{ftitle}</strong>"
            f"<span>{fdesc}</span>"
            f"<small>{ej_list}</small>"
            f"</a>"
        )
        cards = "".join(render_card(ex_by_num[n], base_dir) for n in nums)
        sections_html.append(
            f'<section class="fam-section" id="{fid}">'
            f'<div class="fam-header"><h2>{ftitle}</h2><p>{fdesc}</p></div>'
            f"{cards}"
            f"</section>"
        )

    int_nums = [e["num"] for e in data["exercises"] if isinstance(e["num"], int)]
    order_lbl = (
        f"Orden {min(int_nums)}→{max(int_nums)}" if len(int_nums) == len(data["exercises"]) else "Orden original"
    )

    katex_head = build_katex_head(offline)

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
      --drop: #f87171;
      --drop-bg: rgba(248, 113, 113, 0.08);
      --boss: #f59e0b;
      --boss-bg: rgba(245, 158, 11, 0.08);
      --cancel: #fb7185;
      --cas: #a78bfa;
      --cas-bg: rgba(167, 139, 250, 0.10);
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
      --drop: #dc2626;
      --drop-bg: #fef2f2;
      --boss: #d97706;
      --boss-bg: #fffbeb;
      --cancel: #e11d48;
      --cas: #7c3aed;
      --cas-bg: #f5f3ff;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 15px;
      line-height: 1.5;
    }}
    .progress-bar {{
      position: fixed;
      top: 0; left: 0; height: 3px; width: 0%;
      background: linear-gradient(90deg, var(--accent), var(--ok));
      z-index: 200;
    }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 100;
      backdrop-filter: blur(10px);
      background: color-mix(in srgb, var(--bg) 86%, transparent);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 740px;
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
      font-weight: 700;
      letter-spacing: 0.05em;
      color: var(--accent);
    }}
    .controls {{ display: flex; gap: 6px; align-items: center; }}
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
    .btn.active {{
      border-color: var(--accent);
      background: var(--accent-bg);
      color: var(--accent);
    }}
    .container {{
      max-width: 740px;
      margin: 0 auto;
      padding: 18px 14px 96px;
    }}
    header {{
      margin-bottom: 16px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }}
    header h1 {{
      margin: 0 0 6px;
      font-size: 24px;
      letter-spacing: -0.02em;
      line-height: 1.2;
    }}
    header p {{ margin: 0; color: var(--muted); font-size: 13.5px; }}
    .legend {{
      margin-top: 10px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      font-size: 12px;
      color: var(--muted);
    }}
    .dot {{
      display: inline-block; width: 8px; height: 8px;
      border-radius: 50%; margin-right: 5px; vertical-align: middle;
    }}
    .conv-box {{
      margin-bottom: 18px;
      padding: 10px 14px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--boss);
      border-radius: 10px;
      font-size: 13px;
    }}
    .conv-lbl {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 10.5px;
      font-weight: 800;
      letter-spacing: 0.08em;
      color: var(--boss);
      margin-bottom: 4px;
    }}
    .conv-box ul {{ margin: 0; padding-left: 18px; color: var(--muted); }}
    .conv-box li {{ margin: 2px 0; }}

    .nav-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 8px;
      margin-bottom: 26px;
    }}
    .nav-chip {{
      display: flex;
      flex-direction: column;
      gap: 2px;
      text-decoration: none;
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      border-radius: 10px;
      padding: 10px 12px;
      color: var(--text);
      transition: border-color 0.15s;
    }}
    .nav-chip:hover {{ border-color: var(--accent); }}
    .nav-chip strong {{ font-size: 13px; color: var(--accent); }}
    .nav-chip span {{ font-size: 12px; color: var(--muted); line-height: 1.35; }}
    .nav-chip small {{
      margin-top: 3px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11px;
      color: var(--dim);
    }}

    .fam-section {{ margin-bottom: 30px; scroll-margin-top: 58px; }}
    .fam-header {{
      margin: 26px 0 14px;
      padding: 0 2px 8px;
      border-bottom: 1px solid var(--border);
    }}
    .fam-header h2 {{
      margin: 0 0 3px;
      font-size: 15px;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: var(--accent);
    }}
    .fam-header p {{ margin: 0; font-size: 13px; color: var(--muted); }}

    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px 16px 15px;
      margin-bottom: 20px;
      scroll-margin-top: 58px;
    }}
    .card.boss {{
      border-color: color-mix(in srgb, var(--boss) 50%, var(--border));
      background: linear-gradient(180deg, var(--boss-bg), var(--surface) 140px);
    }}
    .card-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 10px;
    }}
    .ej-num {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0.06em;
      color: var(--accent);
    }}
    .card.boss .ej-num {{ color: var(--boss); }}
    .tag {{
      font-size: 11px;
      font-weight: 700;
      padding: 2px 9px;
      border-radius: 999px;
      background: var(--accent-bg);
      color: var(--accent);
    }}
    .card.boss .tag {{ background: var(--boss-bg); color: var(--boss); }}

    .prompt-box {{
      background: var(--surface-2);
      border-radius: 10px;
      padding: 10px 14px;
      margin-bottom: 12px;
      overflow-x: auto;
      overflow-y: hidden;
      scrollbar-width: thin;
    }}
    .prompt-box .katex-display,
    .prompt-box .katex-display > .katex {{ margin: 0.2em 0; text-align: left !important; }}

    .prompt-fig {{
      margin: 0 0 12px;
      padding: 10px;
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 10px;
      text-align: center;
    }}
    .prompt-fig img {{ max-width: 100%; max-height: 280px; height: auto; display: block; margin: 0 auto; }}
    .prompt-fig figcaption {{ margin-top: 6px; font-size: 12px; color: #475569; }}

    .stage-lbl {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 10.5px;
      font-weight: 800;
      letter-spacing: 0.08em;
      color: var(--dim);
      margin: 12px 0 6px;
    }}

    .rules-box {{
      display: flex;
      flex-direction: column;
      gap: 5px;
      margin-bottom: 12px;
    }}
    .rule-row {{
      display: grid;
      grid-template-columns: 20px 1fr;
      align-items: baseline;
      gap: 6px;
      padding: 6px 10px;
      border-radius: 8px;
      font-size: 13px;
      line-height: 1.4;
    }}
    .rule-row.drop {{ background: var(--drop-bg); color: var(--muted); }}
    .rule-row.drop .rule-icon {{ color: var(--drop); font-weight: 800; }}
    .rule-row.drop s {{
      color: var(--drop);
      text-decoration-thickness: 1.5px;
      text-decoration-color: rgba(248, 113, 113, 0.72);
    }}
    .rule-row.pick {{
      background: var(--ok-bg);
      border: 1px solid var(--ok-border);
      color: var(--text);
    }}
    .rule-row.pick .rule-icon {{ color: var(--ok); font-weight: 900; }}
    .rule-row.pick b {{ color: var(--ok); }}
    .rule-why {{ color: var(--muted); }}

    .paper-sheet {{
      background: var(--paper);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .paper-sub {{
      font-size: 12px;
      font-weight: 700;
      color: var(--accent);
      margin-bottom: 6px;
      padding-bottom: 4px;
      border-bottom: 1px dashed var(--border);
    }}
    .paper-row {{
      display: grid;
      grid-template-columns: 20px 1fr;
      gap: 8px;
      align-items: start;
      padding: 5px 0;
      border-bottom: 1px solid color-mix(in srgb, var(--border) 55%, transparent);
    }}
    .paper-row:last-child {{ border-bottom: none; padding-bottom: 0; }}
    .paper-idx {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11px;
      color: var(--dim);
      padding-top: 10px;
      text-align: right;
    }}
    .paper-body {{ min-width: 0; }}
    .paper-math {{
      overflow-x: auto;
      overflow-y: hidden;
      padding: 5px 0 4px;
      scrollbar-width: thin;
    }}
    .paper-math .katex-display,
    .paper-math .katex-display > .katex {{
      margin: 0.1em 0 0.15em;
      text-align: left !important;
    }}
    .paper-note {{
      font-size: 12.5px;
      color: var(--muted);
      padding-left: 2px;
    }}
    [data-theme="light"] .katex span[style*="#38bdf8"] {{ color: #0284c7 !important; }}

    .katex .cancel-lap line,
    .katex .cancel-lap path,
    .katex .bcancel line,
    .katex .xcancel line,
    .katex .enclosing line,
    .katex .enclosing path {{
      stroke: var(--cancel) !important;
      stroke-width: 0.08em;
    }}

    .result-box {{
      background: var(--ok-bg);
      border: 1px solid var(--ok-border);
      border-radius: 10px;
      padding: 8px 12px;
      overflow-x: auto;
      overflow-y: hidden;
      scrollbar-width: thin;
    }}
    .res-eq .katex-display,
    .res-eq .katex-display > .katex {{ margin: 0.2em 0; text-align: left !important; }}

    .foot-stack {{
      margin-top: 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .foot-pill {{
      font-size: 12.5px;
      color: var(--muted);
      padding: 6px 10px;
      border-radius: 0 7px 7px 0;
    }}
    .foot-pill.pattern {{
      border-left: 2px solid var(--accent);
      background: color-mix(in srgb, var(--accent-bg) 55%, transparent);
    }}
    .foot-pill.check {{
      border-left: 2px solid var(--ok);
      background: color-mix(in srgb, var(--ok-bg) 55%, transparent);
    }}
    .foot-pill.cas {{
      border-left: 2px solid var(--cas);
      background: var(--cas-bg);
    }}
    .foot-pill.cas code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      color: var(--text);
    }}
    .pill-lbl {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 10.5px;
      font-weight: 800;
      margin-right: 6px;
    }}
    .foot-pill.pattern .pill-lbl {{ color: var(--accent); }}
    .foot-pill.check .pill-lbl {{ color: var(--ok); }}
    .foot-pill.cas .pill-lbl {{ color: var(--cas); }}

    body.flat-mode .fam-header,
    body.flat-mode .nav-grid {{ display: none; }}
    body.flat-mode .fam-section {{ margin-bottom: 0; }}

    @media (max-width: 520px) {{
      .container {{ padding: 12px 10px 72px; }}
      .card {{ padding: 13px 11px; }}
      .katex {{ font-size: 0.96em; }}
    }}
  </style>
</head>
<body>
  <div class="progress-bar" id="bar"></div>
  <nav class="topbar">
    <div class="topbar-inner">
      <div class="brand">{brand}</div>
      <div class="controls">
        <button class="btn active" id="btn-pat" type="button">Por Patrón</button>
        <button class="btn" id="btn-num" type="button">{html.escape(order_lbl)}</button>
        <button class="btn" id="btn-theme" type="button">Claro</button>
      </div>
    </div>
  </nav>

  <main class="container">
    <header>
      <h1>{title}</h1>
      <p>{subtitle}</p>
      <div class="legend">
        <span><i class="dot" style="background:#38bdf8"></i>Variable activa</span>
        <span><i class="dot" style="background:#64748b"></i>Constante congelada</span>
        <span><i class="dot" style="background:#fb7185"></i>Tachadura / cancelación</span>
        <span><i class="dot" style="background:#34d399"></i>Regla elegida y resultado</span>
      </div>
    </header>

    {conv_html}

    <div class="nav-grid" id="nav-grid">
      {"".join(nav_chips)}
    </div>

    <div id="feed">
      {"".join(sections_html)}
    </div>
  </main>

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
      const params = new URLSearchParams(window.location.search);
      const jumpId = params.get("jump") || (window.location.hash ? window.location.hash.slice(1) : "");
      if (jumpId) {{
        const target = document.getElementById(jumpId);
        if (target) {{
          target.scrollIntoView({{ behavior: "instant", block: "start" }});
        }}
      }}
    }});

    window.addEventListener("scroll", () => {{
      const h = document.documentElement;
      const denom = Math.max(1, h.scrollHeight - h.clientHeight);
      document.getElementById("bar").style.width = ((h.scrollTop / denom) * 100) + "%";
    }});

    const feed = document.getElementById("feed");
    const sections = Array.from(feed.querySelectorAll(".fam-section"));
    const homeOrder = sections.map((sec) => ({{
      sec,
      cards: Array.from(sec.querySelectorAll(".card"))
    }}));
    const btnPat = document.getElementById("btn-pat");
    const btnNum = document.getElementById("btn-num");

    btnNum.addEventListener("click", () => {{
      if (document.body.classList.contains("flat-mode")) return;
      const cards = Array.from(feed.querySelectorAll(".card"));
      cards.sort((a, b) => Number(a.dataset.num) - Number(b.dataset.num));
      const flatWrap = document.createElement("div");
      flatWrap.id = "flat-wrap";
      cards.forEach((c) => flatWrap.appendChild(c));
      sections.forEach((s) => (s.style.display = "none"));
      feed.appendChild(flatWrap);
      document.body.classList.add("flat-mode");
      btnNum.classList.add("active");
      btnPat.classList.remove("active");
    }});

    btnPat.addEventListener("click", () => {{
      if (!document.body.classList.contains("flat-mode")) return;
      homeOrder.forEach(({{ sec, cards }}) => {{
        cards.forEach((c) => sec.appendChild(c));
        sec.style.display = "";
      }});
      const flatWrap = document.getElementById("flat-wrap");
      if (flatWrap) flatWrap.remove();
      document.body.classList.remove("flat-mode");
      btnPat.classList.add("active");
      btnNum.classList.remove("active");
    }});

    const btnTheme = document.getElementById("btn-theme");
    btnTheme.addEventListener("click", () => {{
      const root = document.documentElement;
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      btnTheme.textContent = next === "dark" ? "Claro" : "Oscuro";
    }});
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile verified JSON into a stem-reel v2.0 HTML page.")
    parser.add_argument("input_json", type=pathlib.Path, help="Verified reel JSON payload.")
    parser.add_argument("-o", "--output", type=pathlib.Path, required=True, help="Target HTML output path.")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Inline KaTeX CSS/JS and WOFF2 fonts (cached locally) for 100%% offline / WhatsApp rendering.",
    )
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

    out_html = build_html(data, args.input_json.parent, offline=args.offline)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(out_html, encoding="utf-8")
    print(
        f"GENERATED: {args.output} ({args.output.stat().st_size} bytes, "
        f"{len(data['exercises'])} exercises, {len(data['families'])} families)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
