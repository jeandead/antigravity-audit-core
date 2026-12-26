# Open-Source CLI Catalog (load on demand)

Consult this catalog **before** writing a custom Python script from scratch. Verify flags via `<cmd> --help` in the current session and install only on demand (`uvx`, `npx`, `apt`)—never pre-install the whole list.

| Task | CLI / Tool | Replaces |
| :--- | :--- | :--- |
| JSON / YAML parsing | `jq`, `yq` | Python parse scripts |
| Ad-hoc CSV / Parquet SQL | `duckdb` (`duckdb -c "SELECT ... FROM 'x.csv'"`) | `pandas` for one-shot queries |
| Streaming CSV / tabular | `mlr` (Miller), `qsv` | `csv` loops in Python |
| Document conversion (prose) | `pandoc`, `markitdown`, `docling` | Custom extractors |
| Scanned PDF OCR (prose only) | `ocrmypdf` | Manual Tesseract pipelines |
| Video / audio | `ffmpeg`, `yt-dlp` | Conversion/download scripts |
| Image resize / crop / convert | `magick` (ImageMagick) | `PIL` boilerplate |
| Speech transcription | `whisper.cpp` | Heavy Python Whisper stacks |
| Diagrams | `dot` (Graphviz), `mmdc` (mermaid-cli), `d2` | `matplotlib` for diagrams |
| Quick plots | `gnuplot` | `matplotlib` for simple curves |
| LaTeX / PDF | `tectonic`, `typst` | Full TeX Live suites |
| Code search / refactor / lint | `rg`, `fd`, `ast-grep`, `ruff`, `semgrep` | Brittle regex / `find` / `sed` |
| Text replacement | `sd` | Fragile `sed` expressions |
| Benchmarking | `hyperfine` | Home-grown timers |
| Web screenshots | `shot-scraper`, Playwright CLI | Selenium scripts |
| HTTP requests | `xh`, `httpie`, `curl` | Throwaway `requests` scripts |
| Interactive tabular exploration | `vd` (VisiData) | Jupyter just to inspect a CSV |
| Engineering / CAD / circuits | `ngspice -b`, `openscad`, FreeCAD CLI, `octave` | Custom solvers / MATLAB for simple checks |

> **Math / LaTeX PDF guardrail:** Do **not** use `markitdown`, `pdftotext`, `ocrmypdf`, `pymupdf`, or `fitz` as blind text extractors on PDFs containing equations, diagrams, or complex tables. Use native multimodal vision (`N <= 500` pp) or `docling` / Baidu OCR for selected chapters (`N > 500` pp).
