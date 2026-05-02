"""TXT to DOCX Converter
Creates a simple DOCX document from plain text.
"""

import logging
import os

from docx import Document

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        output_path = input_path.rsplit(".", 1)[0] + ".docx"
        with open(input_path, "r", encoding="utf-8", errors="ignore") as handle:
            text = handle.read()

        document = Document()
        for paragraph in text.splitlines():
            document.add_paragraph(paragraph)
        document.save(output_path)

        if not os.path.exists(output_path):
            raise FileNotFoundError("Output DOCX not created")

        logger.info(f"TXT to DOCX conversion completed: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"TXT to DOCX conversion error: {str(e)}")
        raise
