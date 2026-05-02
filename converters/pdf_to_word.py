"""
PDF to Word Converter
Uses pdf2docx for PDF layout reconstruction.
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    """
    Convert PDF to Word (DOCX)
    """
    try:
        input_path = str(Path(input_path).resolve())
        output_path = str(Path(input_path).with_suffix(".docx"))

        try:
            from pdf2docx import Converter
        except Exception as exc:
            raise FileNotFoundError(
                "pdf2docx is not installed. Install it to enable PDF to Word conversion."
            ) from exc

        converter = Converter(input_path)
        try:
            converter.convert(output_path, start=0, end=None)
        finally:
            converter.close()

        if not Path(output_path).exists():
            raise FileNotFoundError(f"Expected output file not created: {output_path}")

        logger.info(f"PDF to Word conversion completed: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"PDF to Word conversion error: {str(e)}")
        raise
