"""DOCX to TXT Converter."""

import logging
import os

from docx import Document

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        output_path = input_path.rsplit(".", 1)[0] + ".txt"
        document = Document(input_path)
        text_lines = []
        for paragraph in document.paragraphs:
            text_lines.append(paragraph.text)

        with open(output_path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(text_lines))

        if not os.path.exists(output_path):
            raise FileNotFoundError("Output TXT not created")

        logger.info(f"DOCX to TXT conversion completed: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"DOCX to TXT conversion error: {str(e)}")
        raise
