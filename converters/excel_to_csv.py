"""Excel to CSV Converter."""

import csv
import logging
import os

import openpyxl

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        output_path = input_path.rsplit(".", 1)[0] + ".csv"
        workbook = openpyxl.load_workbook(input_path, data_only=True)
        sheet = workbook.active

        with open(output_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            for row in sheet.iter_rows(values_only=True):
                writer.writerow(list(row))

        if not os.path.exists(output_path):
            raise FileNotFoundError("Output CSV not created")

        logger.info(f"Excel to CSV conversion completed: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Excel to CSV conversion error: {str(e)}")
        raise
