from pathlib import Path
import tempfile
import unittest

import fitz

import convert_folder


class ConvertFolderTests(unittest.TestCase):
    def test_sanitize_filename_replaces_windows_reserved_characters(self) -> None:
        self.assertEqual(
            convert_folder.sanitize_filename(' Hello: Bad/File*Name?. '),
            "Hello_ Bad_File_Name_",
        )

    def test_convert_pdf_writes_markdown_with_extracted_text(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            pdf_path = root / "Sample.pdf"
            output_folder = root / "out"
            output_folder.mkdir()

            document = fitz.open()
            page = document.new_page()
            page.insert_text((72, 72), "Hello from pdf2md\nSecond line")
            document.save(pdf_path)
            document.close()

            success, message = convert_folder.convert_pdf(pdf_path, output_folder)

            self.assertTrue(success, message)
            markdown_path = output_folder / "Sample.md"
            self.assertTrue(markdown_path.exists())
            markdown = markdown_path.read_text(encoding="utf-8")
            self.assertIn('source_file: "Sample.pdf"', markdown)
            self.assertIn("Hello from pdf2md\nSecond line", markdown)

    def test_write_log_uses_runtime_folders(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log_path = root / convert_folder.LOG_FILE_NAME
            input_folder = root / "input"
            output_folder = root / "output"

            convert_folder.write_log(log_path, ["No PDF files found."], input_folder, output_folder)

            log_text = log_path.read_text(encoding="utf-8")
            self.assertIn(f"Input folder: {input_folder}", log_text)
            self.assertIn(f"Output folder: {output_folder}", log_text)


if __name__ == "__main__":
    unittest.main()
