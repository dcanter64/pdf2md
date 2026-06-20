# pdf2md

A local Python prototype that converts PDF files into Markdown files suitable for opening as an Obsidian vault.

The first version:

- Finds PDF files in a chosen input folder.
- Extracts text with PyMuPDF.
- Writes one Markdown file per PDF.
- Adds YAML frontmatter and page headings.
- Creates a `ConvertedVault` output folder.
- Writes a simple conversion log.
- Skips oversized or problematic PDFs instead of crashing.

## Install

From PowerShell in this project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Configure

Open `convert_folder.py` and edit the variables near the top:

```python
INPUT_FOLDER = Path(r"C:\Users\dcaanter\Desktop\PDFsToConvert")
OUTPUT_FOLDER = Path("ConvertedVault")
```

`OUTPUT_FOLDER` can stay as `ConvertedVault` to create the converted vault inside this project folder.

## Run

On Windows, double-click:

```text
run_pdf2md.bat
```

The batch file creates `.venv` if needed, installs dependencies, creates `PDFsToConvert` and `ConvertedVault`, then runs the converter. Put PDFs in `PDFsToConvert` before running it.

Or, with the virtual environment activated:

```powershell
python convert_folder.py
```

## Test

Create a small folder with one or two PDFs, point `INPUT_FOLDER` at that folder, then run the script. After conversion, open `ConvertedVault` in Obsidian as a vault.

## Notes

This prototype does not perform OCR. Scanned PDFs or image-only pages will include:

```text
[No extractable text found on this page.]
```

## License

MIT License. See `LICENSE` for details.
