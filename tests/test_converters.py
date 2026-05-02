import tempfile
import unittest
from pathlib import Path

from docx import Document

from converters.csv_to_excel import convert as csv_to_excel
from converters.docx_to_txt import convert as docx_to_txt
from converters.excel_to_csv import convert as excel_to_csv
from converters.txt_to_docx import convert as txt_to_docx
from converters.txt_to_pdf import convert as txt_to_pdf


class ConverterTests(unittest.TestCase):
    def test_txt_to_pdf_and_docx_roundtrip_inputs(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            txt_path = temp_path / "sample.txt"
            txt_path.write_text("Hello\nDocFlow", encoding="utf-8")

            pdf_path = txt_to_pdf(str(txt_path), ".pdf")
            self.assertTrue(Path(pdf_path).exists())

            docx_path = txt_to_docx(str(txt_path), ".docx")
            self.assertTrue(Path(docx_path).exists())

            roundtrip_txt = docx_to_txt(str(docx_path), ".txt")
            self.assertTrue(Path(roundtrip_txt).exists())

    def test_csv_excel_converters(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            csv_path = temp_path / "sample.csv"
            csv_path.write_text("name,age\nAlice,30\nBob,25\n", encoding="utf-8")

            xlsx_path = csv_to_excel(str(csv_path), ".xlsx")
            self.assertTrue(Path(xlsx_path).exists())

            excel_csv_path = excel_to_csv(str(xlsx_path), ".csv")
            self.assertTrue(Path(excel_csv_path).exists())


if __name__ == "__main__":
    unittest.main()