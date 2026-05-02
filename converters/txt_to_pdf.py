"""TXT to PDF Converter
Creates a simple PDF using reportlab
"""
import os
import logging
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        base = input_path.rsplit('.', 1)[0]
        output_path = base + '.pdf'

        with open(input_path, 'r', encoding='utf-8') as f:
            text = f.read()

        c = canvas.Canvas(output_path, pagesize=LETTER)
        _, height = LETTER
        margin = 72
        y = height - margin
        lines = text.splitlines()

        for line in lines:
            if y < margin:
                c.showPage()
                y = height - margin
            c.drawString(margin, y, line[:1000])
            y -= 12

        c.save()

        if not os.path.exists(output_path):
            raise FileNotFoundError('Output PDF not created')

        logger.info(f'TXT to PDF conversion completed: {output_path}')
        return output_path
    except Exception as e:
        logger.error(f'TXT to PDF conversion error: {str(e)}')
        raise
