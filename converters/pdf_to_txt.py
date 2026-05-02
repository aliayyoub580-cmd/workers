"""PDF to TXT Converter
Uses pdftotext (Poppler) or pypdf fallback
"""
import subprocess
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        base = input_path.rsplit('.', 1)[0]
        output_path = base + '.txt'

        # Prefer poppler pdftotext if available
        cmd = ['pdftotext', input_path, output_path]
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=120)
            if result.returncode != 0:
                raise RuntimeError(result.stderr.decode())
        except FileNotFoundError:
            # Fallback to pypdf
            from pypdf import PdfReader
            reader = PdfReader(input_path)
            with open(output_path, 'w', encoding='utf-8') as out:
                for page in reader.pages:
                    out.write(page.extract_text() or '')

        if not os.path.exists(output_path):
            raise FileNotFoundError('Output text file not created')

        logger.info(f'PDF to TXT conversion completed: {output_path}')
        return output_path
    except Exception as e:
        logger.error(f'PDF to TXT conversion error: {str(e)}')
        raise
