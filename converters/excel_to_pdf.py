"""Excel to PDF Converter
Uses LibreOffice headless for conversion
"""

import logging

from .common import run_libreoffice_convert

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        output_path = run_libreoffice_convert(input_path, "pdf")
        logger.info(f"Excel to PDF conversion completed: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Excel to PDF conversion error: {str(e)}")
        raise
