"""PDF to Excel Converter.
Best-effort table extraction from PDF into an XLSX workbook.
"""

import logging
import os

import openpyxl
import pdfplumber

logger = logging.getLogger(__name__)


def _write_page_content(sheet, page, start_row):
    row_index = start_row
    tables = page.extract_tables() or []
    if tables:
        for table in tables:
            for row in table:
                for col_index, cell in enumerate(row, start=1):
                    sheet.cell(row=row_index, column=col_index, value=cell)
                row_index += 1
            row_index += 1
        return row_index

    text = page.extract_text() or ""
    for line in text.splitlines():
        sheet.cell(row=row_index, column=1, value=line)
        row_index += 1
    return row_index


def convert(input_path, _output_format):
    try:
        output_path = input_path.rsplit(".", 1)[0] + ".xlsx"
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "PDF Data"

        with pdfplumber.open(input_path) as pdf:
            row_index = 1
            for page in pdf.pages:
                row_index = _write_page_content(sheet, page, row_index)

        workbook.save(output_path)

        if not os.path.exists(output_path):
            raise FileNotFoundError("Output XLSX not created")

        logger.info(f"PDF to Excel conversion completed: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"PDF to Excel conversion error: {str(e)}")
        raise
