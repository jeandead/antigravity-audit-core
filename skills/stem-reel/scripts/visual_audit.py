#!/usr/bin/env python3
"""Cross-platform headless browser screenshot harness for stem-reel HTML visual audits.

Auto-discovers Edge, Chrome, or Chromium across Windows, macOS, and Linux; uses isolated
temporary --user-data-dir profiles so active browser sessions never cause pipe locks;
waits for KaTeX/JS via --virtual-time-budget; optionally isolates a single element id
at y=0; and fails fast if any capture is missing or blank.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

BROWSER_CANDIDATES = (
    # Windows
    pathlib.Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    pathlib.Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    pathlib.Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    # macOS
    pathlib.Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    pathlib.Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
    pathlib.Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
)
BROWSER_PATH_NAMES = (
    "msedge",
    "msedge.exe",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "chrome",
)
MIN_VALID_PNG_BYTES = 12_000


def find_browser() -> pathlib.Path:
    for candidate in BROWSER_CANDIDATES:
        if candidate.is_file():
            return candidate
    for name in BROWSER_PATH_NAMES:
        found = shutil.which(name)
        if found:
            return pathlib.Path(found)
    raise FileNotFoundError("No headless Chromium/Chrome/Edge binary found on host.")


def slice_section_html(src_html: str, element_id: str) -> str:
    """Isolate a single <section> or <article> at y=0 for deterministic top-viewport capture."""
    pat = re.compile(
        rf'(<(?:section|article)\b[^>]*\bid="{re.escape(element_id)}"[^>]*>.*?</(?:section|article)>)',
        re.DOTALL,
    )
    match = pat.search(src_html)
    if not match:
        raise ValueError(f"Element id='{element_id}' not found in HTML.")
    snippet = match.group(1)
    main_pat = re.compile(r"(<main\b[^>]*>).*?(</main>)", re.DOTALL)
    if main_pat.search(src_html):
        return main_pat.sub(lambda m: f"{m.group(1)}{snippet}{m.group(2)}", src_html, count=1)
    return src_html


def capture(
    browser: pathlib.Path,
    html_path: pathlib.Path,
    out_png: pathlib.Path,
    width: int,
    height: int,
    budget_ms: int,
) -> int:
    profile_dir = pathlib.Path(tempfile.mkdtemp(prefix="browser_audit_"))
    try:
        file_url = html_path.resolve().as_uri()
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--virtual-time-budget={budget_ms}",
            f"--user-data-dir={profile_dir}",
            f"--window-size={width},{height}",
            f"--screenshot={out_png.resolve()}",
            file_url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if not out_png.is_file():
            raise RuntimeError(f"Screenshot was not written: {out_png}\n{res.stderr[-500:]}")
        size = out_png.stat().st_size
        if size < MIN_VALID_PNG_BYTES:
            raise RuntimeError(
                f"Screenshot {out_png.name} looks blank ({size} bytes < {MIN_VALID_PNG_BYTES})."
            )
        return size
    finally:
        shutil.rmtree(profile_dir, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture headless browser screenshots for visual audit.")
    parser.add_argument("html", type=pathlib.Path, help="Input HTML file to audit.")
    parser.add_argument("--out", type=pathlib.Path, required=True, help="Directory for output PNGs.")
    parser.add_argument("--prefix", default="audit", help="Filename prefix (default: audit).")
    parser.add_argument("--width", type=int, default=820, help="Viewport width in px.")
    parser.add_argument("--height", type=int, default=1500, help="Viewport height in px.")
    parser.add_argument("--budget", type=int, default=6000, help="Virtual time budget in ms.")
    parser.add_argument("--section", default="", help="Optional element id to isolate at y=0.")
    parser.add_argument("--light", action="store_true", help="Also capture a data-theme='light' pass.")
    args = parser.parse_args()

    if not args.html.is_file():
        print(f"ERROR: HTML file not found: {args.html}", file=sys.stderr)
        return 1

    browser = find_browser()
    args.out.mkdir(parents=True, exist_ok=True)
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="html_audit_"))

    try:
        src = args.html.read_text(encoding="utf-8")
        if args.section:
            src = slice_section_html(src, args.section)
            target_dark = tmp_dir / "target_dark.html"
            target_dark.write_text(src, encoding="utf-8")
        else:
            target_dark = args.html

        dark_png = args.out / f"{args.prefix}_dark.png"
        dark_bytes = capture(browser, target_dark, dark_png, args.width, args.height, args.budget)
        print(f"SHOT: {dark_png} ({dark_bytes} bytes)")

        if args.light:
            light_html = src.replace('data-theme="dark"', 'data-theme="light"', 1)
            target_light = tmp_dir / "target_light.html"
            target_light.write_text(light_html, encoding="utf-8")
            light_png = args.out / f"{args.prefix}_light.png"
            light_bytes = capture(
                browser, target_light, light_png, args.width, min(args.height, 1300), args.budget
            )
            print(f"SHOT: {light_png} ({light_bytes} bytes)")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
