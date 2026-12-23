"""Router determinista de PDFs para stem-reel v2.0 (probe, toc, search, slice, grid, render, crop)."""

import argparse
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw


def _open_pdf(pdf_path: str) -> pymupdf.Document:
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF no encontrado: {pdf_path}")
    return pymupdf.open(path)


def _clamp_range(total: int, p1: int, p2: int) -> tuple[int, int]:
    start = max(1, p1)
    end = min(total, p2)
    if start > end:
        raise ValueError(f"Rango invalido [{p1}, {p2}] para PDF de {total} paginas.")
    return start, end


def cmd_probe(args: argparse.Namespace) -> None:
    """Diagnostica si el PDF es DIGITAL, HYBRID o RASTER sin volcar contenido."""
    with _open_pdf(args.pdf) as doc:
        total = len(doc)
        toc_count = len(doc.get_toc())
        step = max(1, total // 10)
        sample_idxs = list(range(0, total, step))[:10]
        char_counts = [len(str(doc[i].get_text("text")).strip()) for i in sample_idxs]
        avg_chars = sum(char_counts) / max(1, len(char_counts))

        if avg_chars >= 80:
            mode = "DIGITAL"
        elif avg_chars < 20:
            mode = "RASTER"
        else:
            mode = "HYBRID"

        print(f"pages={total} | toc_entries={toc_count} | avg_chars={avg_chars:.1f} | mode={mode}")


def cmd_toc(args: argparse.Namespace) -> None:
    """Imprime la tabla de contenidos interna del PDF (1-indexed)."""
    with _open_pdf(args.pdf) as doc:
        toc = doc.get_toc()
        if not toc:
            print("TOC_EMPTY")
            return
        for level, title, page in toc:
            indent = "  " * (level - 1)
            print(f"{indent}[p.{page}] {title}")


def cmd_search(args: argparse.Namespace) -> None:
    """Busca texto en PDF digital e imprime solo paginas y 1 linea de contexto."""
    query_low = args.query.lower()
    hits = 0
    with _open_pdf(args.pdf) as doc:
        for idx in range(len(doc)):
            page = doc[idx]
            if not page.search_for(args.query):
                continue
            lines = str(page.get_text("text")).splitlines()
            snippet = next((ln.strip() for ln in lines if query_low in ln.lower()), "")
            print(f"p.{idx + 1}: {snippet[:120]}")
            hits += 1
            if hits >= args.max:
                break
    if hits == 0:
        print("NO_HITS")


def cmd_slice(args: argparse.Namespace) -> None:
    """Extrae un rango acotado [p1, p2] (1-indexed) a un mini-PDF temporal."""
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with _open_pdf(args.pdf) as doc:
        p1, p2 = _clamp_range(len(doc), args.p1, args.p2)
        out_doc = pymupdf.open()
        out_doc.insert_pdf(doc, from_page=p1 - 1, to_page=p2 - 1)
        out_doc.save(out_path)
        out_doc.close()
    print(f"SLICE_OK: {out_path} (p.{p1}-p.{p2})")


def cmd_grid(args: argparse.Namespace) -> None:
    """Genera una hoja de contacto numerada (radar visual, no para leer formulas finas)."""
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cols = max(1, args.cols)
    thumb_w = args.thumb_width

    thumbs: list[tuple[int, Image.Image]] = []
    with _open_pdf(args.pdf) as doc:
        p1, p2 = _clamp_range(len(doc), args.p1, args.p2)
        for pno in range(p1, p2 + 1):
            page = doc[pno - 1]
            scale = thumb_w / max(1.0, page.rect.width)
            pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale))
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            thumbs.append((pno, img))

    cell_w = max(t.width for _, t in thumbs)
    cell_h = max(t.height for _, t in thumbs)
    pad = 12
    rows = (len(thumbs) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + pad) + pad), (245, 245, 245))
    draw = ImageDraw.Draw(canvas)

    for idx, (pno, img) in enumerate(thumbs):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + pad)
        canvas.paste(img, (x, y))
        draw.rectangle([x, y, x + 64, y + 20], fill=(20, 60, 115))
        draw.text((x + 6, y + 4), f"p.{pno}", fill=(255, 255, 255))

    canvas.save(out_path)
    print(f"GRID_OK: {out_path} ({len(thumbs)} pages, {canvas.size})")


def cmd_render(args: argparse.Namespace) -> None:
    """Renderiza una pagina puntual (1-indexed) a PNG para detectar bounding box."""
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with _open_pdf(args.pdf) as doc:
        p, _ = _clamp_range(len(doc), args.page, args.page)
        pix = doc[p - 1].get_pixmap(dpi=args.dpi)
        pix.save(out_path)
    print(f"RENDER_OK: {out_path} ({pix.width}x{pix.height})")


def cmd_crop(args: argparse.Namespace) -> None:
    """Recorta una imagen PNG usando coordenadas normalizadas [x0, y0, x1, y1] en [0, 1]."""
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    coords = [args.x0, args.y0, args.x1, args.y1]
    if any(v < 0.0 or v > 1.0 for v in coords) or args.x0 >= args.x1 or args.y0 >= args.y1:
        raise ValueError(f"Bounding box normalizado invalido: {coords}")

    with Image.open(args.png) as img:
        w, h = img.size
        box = (int(args.x0 * w), int(args.y0 * h), int(args.x1 * w), int(args.y1 * h))
        cropped = img.crop(box)
        cropped.save(out_path)
        print(f"CROP_OK: {out_path} ({cropped.size})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Router determinista de PDFs para speedrun-ramo.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_probe = sub.add_parser("probe")
    p_probe.add_argument("pdf")
    p_probe.set_defaults(func=cmd_probe)

    p_toc = sub.add_parser("toc")
    p_toc.add_argument("pdf")
    p_toc.set_defaults(func=cmd_toc)

    p_search = sub.add_parser("search")
    p_search.add_argument("pdf")
    p_search.add_argument("query")
    p_search.add_argument("--max", type=int, default=20)
    p_search.set_defaults(func=cmd_search)

    p_slice = sub.add_parser("slice")
    p_slice.add_argument("pdf")
    p_slice.add_argument("p1", type=int)
    p_slice.add_argument("p2", type=int)
    p_slice.add_argument("out")
    p_slice.set_defaults(func=cmd_slice)

    p_grid = sub.add_parser("grid")
    p_grid.add_argument("pdf")
    p_grid.add_argument("p1", type=int)
    p_grid.add_argument("p2", type=int)
    p_grid.add_argument("out")
    p_grid.add_argument("--cols", type=int, default=3)
    p_grid.add_argument("--thumb-width", type=int, default=480)
    p_grid.set_defaults(func=cmd_grid)

    p_render = sub.add_parser("render")
    p_render.add_argument("pdf")
    p_render.add_argument("page", type=int)
    p_render.add_argument("out")
    p_render.add_argument("--dpi", type=int, default=250)
    p_render.set_defaults(func=cmd_render)

    p_crop = sub.add_parser("crop")
    p_crop.add_argument("png")
    p_crop.add_argument("x0", type=float)
    p_crop.add_argument("y0", type=float)
    p_crop.add_argument("x1", type=float)
    p_crop.add_argument("y1", type=float)
    p_crop.add_argument("out")
    p_crop.set_defaults(func=cmd_crop)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
