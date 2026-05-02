"""CSV to Excel Converter."""

import csv
import logging
import os

import openpyxl

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        output_path = input_path.rsplit(".", 1)[0] + ".xlsx"
        workbook = openpyxl.Workbook()
        sheet = workbook.active

        with open(input_path, "r", encoding="utf-8", newline="") as handle:
            reader = csv.reader(handle)
            for row_index, row in enumerate(reader, start=1):
                for col_index, value in enumerate(row, start=1):
                    sheet.cell(row=row_index, column=col_index, value=value)

        workbook.save(output_path)

        if not os.path.exists(output_path):
            raise FileNotFoundError("Output XLSX not created")

        logger.info(f"CSV to Excel conversion completed: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"CSV to Excel conversion error: {str(e)}")
        raise
