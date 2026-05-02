"""Image Format Converters using Pillow"""
import os
import logging
from PIL import Image

logger = logging.getLogger(__name__)


def jpg_to_png(input_path, _output_format):
    try:
        base = input_path.rsplit('.', 1)[0]
        output_path = base + '.png'
        img = Image.open(input_path)
        img.save(output_path, 'PNG')
        return output_path
    except Exception as e:
        logger.error(f'jpg_to_png error: {str(e)}')
        raise


def png_to_jpg(input_path, _output_format):
    try:
        base = input_path.rsplit('.', 1)[0]
        output_path = base + '.jpg'
        img = Image.open(input_path).convert('RGB')
        img.save(output_path, 'JPEG', quality=85)
        return output_path
    except Exception as e:
        logger.error(f'png_to_jpg error: {str(e)}')
        raise


def svg_to_png(input_path, _output_format):
    try:
        # Use cairosvg if available
        import cairosvg
        base = input_path.rsplit('.', 1)[0]
        output_path = base + '.png'
        cairosvg.svg2png(url=input_path, write_to=output_path)
        return output_path
    except Exception as e:
        logger.error(f'svg_to_png error: {str(e)}')
        raise
