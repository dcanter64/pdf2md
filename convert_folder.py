from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path

import fitz


SCRIPT_FOLDER = Path(__file__).resolve().parent
INPUT_FOLDER = SCRIPT_FOLDER / "PDFsToConvert"
OUTPUT_FOLDER = SCRIPT_FOLDER / "ConvertedVault"

# Safety limits for the first prototype.
MAX_FILE_SIZE_MB = 300
MAX_PAGE_COUNT = 300

LOG_FILE_NAME = "_conversion_log.md"
NO_TEXT_NOTE = "[No extractable text found on this page.]"


def sanitize_filename(name: str) -> str:
    """Return a Windows-safe filename stem."""
    sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    sanitized = sanitized.strip(" .")
    sanitized = re.sub(r"\s+", " ", sanitized)
    return sanitized or "untitled"


def yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def normalize_text(text: str) -> str:
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    normalized = "\n".join(lines).strip()
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    return normalized


def build_markdown(pdf_path: Path, title: str, page_texts: list[str]) -> str:
    converted_on = date.today().isoformat()
    frontmatter = [
        "---",
        f"title: {yaml_quote(title)}",
        f"source_file: {yaml_quote(pdf_path.name)}",
        f'converted_on: "{converted_on}"',
        f"page_count: {len(page_texts)}",
        'type: "converted-pdf"',
        "tags:",
        "  - pdf",
        "  - converted",
        "---",
        "",
        f"# {title}",
        "",
    ]

    body: list[str] = []
    for page_number, page_text in enumerate(page_texts, start=1):
        body.extend(
            [
                f"## Page {page_number}",
                "",
                page_text or NO_TEXT_NOTE,
                "",
            ]
        )

    return "\n".join(frontmatter + body).rstrip() + "\n"


def unique_output_path(output_folder: Path, stem: str) -> Path:
    candidate = output_folder / f"{stem}.md"
    counter = 2
    while candidate.exists():
        candidate = output_folder / f"{stem} ({counter}).md"
        counter += 1
    return candidate


def convert_pdf(pdf_path: Path, output_folder: Path) -> tuple[bool, str]:
    file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        return False, f"Skipped: file is {file_size_mb:.1f} MB, above {MAX_FILE_SIZE_MB} MB limit"

    try:
        with fitz.open(pdf_path) as document:
            page_count = document.page_count
            if page_count > MAX_PAGE_COUNT:
                return False, f"Skipped: {page_count} pages, above {MAX_PAGE_COUNT} page limit"

            page_texts = []
            for page in document:
                text = normalize_text(page.get_text("text"))
                page_texts.append(text or NO_TEXT_NOTE)

        title = sanitize_filename(pdf_path.stem)
        output_path = unique_output_path(output_folder, title)
        output_path.write_text(build_markdown(pdf_path, title, page_texts), encoding="utf-8")
        return True, f"Converted: {output_path.name}"
    except Exception as exc:
        return False, f"Skipped: {type(exc).__name__}: {exc}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert PDFs in a folder to Markdown files.")
    parser.add_argument(
        "--input",
        type=Path,
        default=INPUT_FOLDER,
        help=f"Folder containing PDFs. Defaults to {INPUT_FOLDER}",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_FOLDER,
        help=f"Folder for Markdown output. Defaults to {OUTPUT_FOLDER}",
    )
    return parser.parse_args()


def write_log(log_path: Path, log_entries: list[str], input_folder: Path, output_folder: Path) -> None:
    header = [
        "pdf2md conversion log",
        f"Converted on: {date.today().isoformat()}",
        f"Input folder: {input_folder}",
        f"Output folder: {output_folder}",
        "",
    ]
    log_path.write_text("\n".join(header + log_entries) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    input_folder = args.input.expanduser().resolve()
    output_folder = args.output.expanduser().resolve()

    print("pdf2md prototype converter")
    print(f"Input folder: {input_folder}")
    print(f"Output folder: {output_folder}")

    if not input_folder.exists() or not input_folder.is_dir():
        print("Input folder does not exist. Create it or pass a folder with --input.")
        return

    output_folder.mkdir(parents=True, exist_ok=True)
    pdf_files = sorted(input_folder.rglob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        write_log(output_folder / LOG_FILE_NAME, ["No PDF files found."], input_folder, output_folder)
        return

    print(f"Found {len(pdf_files)} PDF file(s).")
    log_entries: list[str] = []
    converted_count = 0
    skipped_count = 0

    for index, pdf_path in enumerate(pdf_files, start=1):
        print(f"[{index}/{len(pdf_files)}] Processing {pdf_path.name}...")
        success, message = convert_pdf(pdf_path, output_folder)
        if success:
            converted_count += 1
        else:
            skipped_count += 1

        log_line = f"{pdf_path}: {message}"
        log_entries.append(log_line)
        print(f"  {message}")

    summary = f"Done. Converted {converted_count}; skipped {skipped_count}."
    print(summary)
    log_entries.append("")
    log_entries.append(summary)
    write_log(output_folder / LOG_FILE_NAME, log_entries, input_folder, output_folder)
    print(f"Log written to {output_folder / LOG_FILE_NAME}")


if __name__ == "__main__":
    main()
