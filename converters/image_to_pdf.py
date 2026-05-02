"""Image to PDF Converter
Converts common image formats to PDF using Pillow
"""
import os
import logging
from PIL import Image

logger = logging.getLogger(__name__)


def convert(input_path, _output_format):
    try:
        base = input_path.rsplit('.', 1)[0]
        output_path = base + '.pdf'

        img = Image.open(input_path)
        rgb = img.convert('RGB')
        rgb.save(output_path, 'PDF', resolution=100.0)

        if not os.path.exists(output_path):
            raise FileNotFoundError('Output PDF not created')

        logger.info(f'Image to PDF conversion completed: {output_path}')
        return output_path
    except Exception as e:
        logger.error(f'Image to PDF conversion error: {str(e)}')
        raise
