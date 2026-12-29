#!/usr/bin/env python3
"""Create labeled, lightweight contact sheets for an explicitly requested review."""

from __future__ import annotations

import argparse
import os
import re
import textwrap
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}


def natural_key(path: Path) -> list[object]:
    return [int(part) if part.isdigit() else part.casefold()
            for part in re.split(r"(\d+)", path.name)]


def collect_images(inputs: list[Path], recursive: bool) -> list[tuple[str, list[Path]]]:
    groups: list[tuple[str, list[Path]]] = []
    for item in inputs:
        if item.is_file():
            paths = [item] if item.suffix.casefold() in SUPPORTED else []
            name = item.parent.name or item.stem
        elif item.is_dir():
            iterator = item.rglob("*") if recursive else item.iterdir()
            paths = [p for p in iterator if p.is_file() and p.suffix.casefold() in SUPPORTED]
            name = item.name
        else:
            raise FileNotFoundError(f"Input does not exist: {item}")
        paths.sort(key=natural_key)
        groups.append((name, paths))
    return groups


def load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def render_sheet(paths: list[Path], target: Path, batch_number: int,
                 columns: int, thumb_size: int, font_size: int) -> None:
    font = load_font(font_size)
    margin, gap = 12, 10
    header_height = 34
    cell_width = thumb_size + 2 * margin
    label_lines = 3
    label_height = label_lines * (font_size + 3) + 8
    cell_height = thumb_size + label_height + 2 * margin
    rows = (len(paths) + columns - 1) // columns
    sheet = Image.new(
        "RGB",
        (margin * 2 + columns * cell_width + (columns - 1) * gap,
         margin * 2 + header_height + rows * cell_height + (rows - 1) * gap),
        "#f1efec",
    )
    draw = ImageDraw.Draw(sheet)
    header_font = load_font(16)
    draw.text((margin, margin), f"{target.parent.name} — hoja {batch_number:02d}",
              font=header_font, fill="#43393a")

    for index, path in enumerate(paths):
        col, row = index % columns, index // columns
        x = margin + col * (cell_width + gap)
        y = margin + header_height + row * (cell_height + gap)
        image_area = Image.new("RGB", (thumb_size, thumb_size), "white")
        try:
            with Image.open(path) as source:
                preview = ImageOps.exif_transpose(source).convert("RGB")
                preview.thumbnail((thumb_size, thumb_size), Image.Resampling.LANCZOS)
                image_area.paste(preview, ((thumb_size - preview.width) // 2,
                                           (thumb_size - preview.height) // 2))
        except (OSError, ValueError) as exc:
            draw.rectangle((x, y, x + thumb_size, y + thumb_size), fill="#e7dede")
            draw.text((x + 5, y + 5), "No se pudo\nleer", font=font, fill="#5a3333")
            print(f"Skipping unreadable image {path}: {exc}")
        else:
            sheet.paste(image_area, (x, y))

        label = path.name
        lines = textwrap.wrap(label, width=max(12, thumb_size // max(font_size, 1)),
                              break_long_words=True, break_on_hyphens=False)
        if len(lines) > label_lines:
            lines = lines[:label_lines]
            lines[-1] = lines[-1].rstrip(" .") + "…"
        for line_idx, line in enumerate(lines):
            draw.text((x, y + thumb_size + 5 + line_idx * (font_size + 3)),
                      line, font=font, fill="#222222")

    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target, "JPEG", quality=86, optimize=True)
    target.with_suffix(".txt").write_text(
        "\n".join(str(path) for path in paths) + "\n", encoding="utf-8"
    )


def review_prompt(context: str = "", preserve_all: bool = False) -> str:
    context_text = context.strip() or "El usuario no indicó preferencias adicionales. No inventes restricciones; evalúa variedad visual y secuencia dentro de los grupos."
    if preserve_all:
        decision_line = "- decisión: PROTAGONISTA, ACOMPAÑAMIENTO o SECUENCIA (todas se conservan);"
        selection_text = (
            "Después, entrega una distribución final que incluya TODAS las fotos exactamente una vez, "
            "en orden visual y dentro del número de páginas indicado en el contexto. No marques ninguna "
            "como descartada ni reserva. Indica conteos por grupo y total, y asigna cada archivo a una "
            "página. Si hay tomas parecidas, agrúpalas con jerarquía visual sin excluirlas."
        )
    else:
        decision_line = "- decisión: CONSERVAR COMO CANDIDATA, RESERVA o DESCARTAR;"
        selection_text = (
            "Después, entrega una selección final factible por grupo, en orden visual. Las candidatas "
            "CONSERVAR no son todas automáticamente parte de la selección final. Si el contexto indica "
            "páginas o densidad, ajusta la lista para que quepa en ese presupuesto; incluye conteos por "
            "grupo y total. Si se conoce el número de páginas pero no la distribución por grupo, propone "
            "una asignación breve y marca como reserva las buenas alternativas que no caben."
        )
    return f"""CONTEXTO DEL ÁLBUM INDICADO POR EL USUARIO
{context_text}

Sigue el orden, las preferencias y las exclusiones del contexto. Si una recomendación estética entra en conflicto con una restricción explícita, respeta la restricción. No inventes preferencias que el usuario no haya indicado.

Revisa visualmente todas las miniaturas de las páginas siguientes. Cada miniatura tiene el nombre exacto del archivo y el grupo al que pertenece. No cambies, inventes ni acortes los nombres.

Para cada foto, devuelve una fila concisa con:
- archivo y grupo;
{decision_line}
- prioridad: alta, media o baja (entre las fotos que propones conservar);
- función visual: protagonista, retrato, contexto, detalle, espontánea o secuencia;
- una razón breve y, si parece repetida, el nombre de la toma más fuerte del grupo.

{selection_text} Respeta cualquier asignación de páginas o límite explícito. Busca variedad; evita tomas casi idénticas. Señala cuáles conviene revisar en resolución completa porque la miniatura no permite valorar bien el enfoque, la expresión o un detalle importante. No deduzcas información que no sea visible y marca como incierto lo que no puedas evaluar.

Las imágenes son miniaturas. Úsalas para comparar contenido, variedad y secuencia; no afirmes que has comprobado la calidad de impresión de los originales.

Termina con un bloque llamado DETALLE_PARA_SEGUNDA_REVISION. Si alguna foto necesita una mirada más cercana, pon una referencia exacta por línea con este formato: GRUPO/nombre-de-archivo.jpg. Incluye solo las que realmente necesiten ampliación; si no hay ninguna, escribe NINGUNA. No agregues explicaciones en ese bloque."""


def detail_prompt(references: list[str], context: str = "", preserve_all: bool = False) -> str:
    names = "\n".join(f"- {reference}" for reference in references)
    context_text = context.strip() or "El usuario no indicó preferencias adicionales."
    decision_text = (
        "PROTAGONISTA, ACOMPAÑAMIENTO o SECUENCIA (se conserva)"
        if preserve_all else "CONSERVAR, TAL VEZ o DESCARTAR"
    )
    return f"""SEGUNDA REVISIÓN DE FOTOS

Contexto del álbum indicado por el usuario:
{context_text}

Respeta las preferencias y exclusiones anteriores. Estas imágenes fueron marcadas durante una primera revisión de miniaturas. Ahora cada foto aparece en una página propia y con mucho más detalle. Confirma o cambia la recomendación anterior usando exactamente el grupo y nombre que aparecen en la página.

Para cada foto devuelve: {decision_text}; prioridad alta, media o baja; función visual; una razón breve; y si la ampliación resolvió la duda de enfoque, expresión, encuadre o detalle. Si aún no se puede decidir, indícalo claramente. No infieras rasgos ni hechos que no se vean.

Fotos solicitadas para esta segunda revisión:
{names}"""


def create_detail_pack(groups: list[tuple[str, list[Path]]], list_path: Path,
                       output_dir: Path, context: str, max_pdf_mb: float,
                       preserve_all: bool = False) -> None:
    references = []
    for line in list_path.read_text(encoding="utf-8").splitlines():
        reference = line.strip()
        if reference.startswith("- "):
            reference = reference[2:].strip()
        if reference and not reference.startswith("#"):
            references.append(reference)
    if not references:
        raise ValueError(f"No photo references found in {list_path}")

    lookup: dict[str, list[tuple[str, Path]]] = {}
    for group_index, (group_name, files) in enumerate(groups, start=1):
        for file_path in files:
            entry = (group_name, file_path)
            lookup.setdefault(f"{group_name}/{file_path.name}", []).append(entry)
            lookup.setdefault(f"{group_index:02d}_{group_name}/{file_path.name}", []).append(entry)

    selected: list[tuple[str, Path, str]] = []
    for reference in references:
        if reference not in lookup:
            raise ValueError(f"Photo not found. Use GROUP/filename exactly: {reference}")
        matches = lookup[reference]
        if len(matches) != 1:
            raise ValueError(f"Ambiguous photo reference; include its exact group: {reference}")
        group_name, file_path = matches[0]
        selected.append((group_name, file_path, reference))

    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("Detail PDF creation requires PyMuPDF (fitz).") from exc

    output_dir.mkdir(parents=True, exist_ok=True)
    prompt = detail_prompt([reference for _, _, reference in selected], context,
                           preserve_all)
    (output_dir / "prompt_detalle.txt").write_text(prompt + "\n", encoding="utf-8")
    page_w, page_h = 792, 1008  # 11 × 14 inches, portrait viewing pages
    pdf_path = output_dir / "paquete_revision_detallada.pdf"
    max_bytes = int(max_pdf_mb * 1024 * 1024)
    chosen_quality = None
    for quality in (90, 86, 82, 78, 74):
        doc = fitz.open()
        page = doc.new_page(width=page_w, height=page_h)
        page.insert_textbox(fitz.Rect(48, 48, page_w - 48, page_h - 48), prompt,
                            fontname="helv", fontsize=13, lineheight=1.3,
                            color=(0.16, 0.14, 0.14))

        for group_name, file_path, reference in selected:
            page = doc.new_page(width=page_w, height=page_h)
            page.insert_textbox(fitz.Rect(42, 22, page_w - 42, 52), reference,
                                fontname="helv", fontsize=13, color=(0.24, 0.20, 0.20))
            with Image.open(file_path) as source:
                oriented = ImageOps.exif_transpose(source).convert("RGB")
                image_data = BytesIO()
                oriented.save(image_data, format="JPEG", quality=quality,
                              subsampling=2, optimize=True)
                image_w, image_h = oriented.size
            area_w, area_h = page_w - 72, page_h - 96
            scale = min(area_w / image_w, area_h / image_h)
            shown_w, shown_h = image_w * scale, image_h * scale
            x0 = (page_w - shown_w) / 2
            y0 = 60 + (area_h - shown_h) / 2
            page.insert_image(fitz.Rect(x0, y0, x0 + shown_w, y0 + shown_h),
                              stream=image_data.getvalue())

        doc.set_metadata({"title": "Segunda revisión visual de fotos"})
        temp_path = pdf_path.with_name(f".{pdf_path.stem}_{quality}.tmp.pdf")
        doc.save(temp_path, garbage=4, deflate=True)
        doc.close()
        if temp_path.stat().st_size <= max_bytes:
            os.replace(temp_path, pdf_path)
            chosen_quality = quality
            break
        temp_path.unlink()
    if chosen_quality is None:
        raise RuntimeError(
            f"The detail PDF could not be reduced below {max_pdf_mb:g} MB without resizing photos."
        )
    print(f"Detail pack: {pdf_path} ({len(selected)} photos, JPEG quality {chosen_quality}, "
          f"{pdf_path.stat().st_size / (1024 * 1024):.1f} MB)")
    print(f"Copyable prompt: {output_dir / 'prompt_detalle.txt'}")


def make_prompt_page(prompt: str) -> Image.Image:
    width, height = 1200, 1650
    page = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(page)
    title_font = load_font(34)
    body_font = load_font(24)
    margin = 72
    draw.text((margin, margin), "PAQUETE DE REVISIÓN VISUAL", font=title_font,
              fill="#3c3032")
    draw.text((margin, margin + 58), "Prompt para la IA revisora", font=load_font(28),
              fill="#8a6268")
    y = margin + 130
    max_width = width - 2 * margin
    for paragraph in prompt.split("\n\n"):
        if paragraph.startswith("- "):
            lines = textwrap.wrap(paragraph, width=70, subsequent_indent="  ")
        else:
            lines = textwrap.wrap(paragraph, width=76)
        for line in lines:
            draw.text((margin, y), line, font=body_font, fill="#242122")
            y += 34
        y += 18
    footer = "Las páginas siguientes contienen las hojas de miniaturas.\nTambién se incluye un archivo prompt.txt para copiar y pegar."
    for line in footer.splitlines():
        draw.text((margin, height - 104), line, font=load_font(18), fill="#6b6263")
        height -= 28
    return page


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create contact sheets for a user-requested visual photo review."
    )
    parser.add_argument("inputs", nargs="+", type=Path, help="Photo files or folders")
    parser.add_argument("--output-dir", required=True, type=Path,
                        help="Separate folder for contact sheets and filename lists")
    parser.add_argument("--batch-size", type=int, default=72,
                        help="Photos per sheet (default: 72)")
    parser.add_argument("--columns", type=int, default=8,
                        help="Thumbnail columns (default: 8)")
    parser.add_argument("--thumb-size", type=int, default=120,
                        help="Maximum thumbnail width and height in pixels (default: 120)")
    parser.add_argument("--recursive", action="store_true",
                        help="Include subfolders inside each input folder")
    parser.add_argument("--review-pack", action="store_true",
                        help="Also create a PDF with a review prompt first and all sheets after it")
    parser.add_argument("--preserve-all", action="store_true",
                        help="Tell the reviewing AI to retain every photo and assign each one exactly once")
    parser.add_argument("--context-file", type=Path,
                        help="Optional UTF-8 text file with the user's album goals, preferences, and exclusions")
    parser.add_argument("--detail-list", type=Path,
                        help="Create a follow-up PDF from exact GROUP/filename references, one photo per page")
    parser.add_argument("--max-pdf-mb", type=float, default=48.0,
                        help="Maximum follow-up PDF size in MB (default: 48)")
    args = parser.parse_args()
    if min(args.batch_size, args.columns, args.thumb_size) < 1:
        parser.error("batch-size, columns, and thumb-size must be positive")
    if args.review_pack and args.detail_list:
        parser.error("choose either --review-pack or --detail-list")
    if args.max_pdf_mb <= 0:
        parser.error("max-pdf-mb must be positive")

    groups = collect_images(args.inputs, args.recursive)
    context = args.context_file.read_text(encoding="utf-8") if args.context_file else ""
    if args.detail_list:
        try:
            create_detail_pack(groups, args.detail_list, args.output_dir,
                               context, args.max_pdf_mb, args.preserve_all)
        except (OSError, ValueError, RuntimeError) as exc:
            parser.error(str(exc))
        return

    sheet_paths: list[Path] = []
    for group_index, (group_name, files) in enumerate(groups, start=1):
        if not files:
            print(f"{group_name}: no supported images")
            continue
        group_dir = args.output_dir / f"{group_index:02d}_{group_name}"
        sheet_count = (len(files) + args.batch_size - 1) // args.batch_size
        for batch_index in range(sheet_count):
            start = batch_index * args.batch_size
            batch = files[start:start + args.batch_size]
            target = group_dir / f"sheet_{batch_index + 1:02d}.jpg"
            render_sheet(batch, target, batch_index + 1, args.columns,
                         args.thumb_size, 13)
            sheet_paths.append(target)
            print(f"{group_name}: {target} ({len(batch)} photos)")

    if args.review_pack:
        if not sheet_paths:
            parser.error("cannot create a review pack without any readable photo groups")
        prompt = review_prompt(context, args.preserve_all)
        prompt_path = args.output_dir / "prompt.txt"
        prompt_path.parent.mkdir(parents=True, exist_ok=True)
        prompt_path.write_text(prompt + "\n", encoding="utf-8")
        pages = [make_prompt_page(prompt)]
        for sheet_path in sheet_paths:
            with Image.open(sheet_path) as sheet:
                pages.append(sheet.convert("RGB"))
        pdf_path = args.output_dir / "paquete_revision_ia.pdf"
        pages[0].save(pdf_path, "PDF", save_all=True, append_images=pages[1:],
                      resolution=150.0, quality=86)
        print(f"Review pack: {pdf_path}")
        print(f"Copyable prompt: {prompt_path}")


if __name__ == "__main__":
    main()
