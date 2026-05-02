"""
PDF to Image Converter.
Prefers PyMuPDF rendering (no external binaries) and falls back to Poppler.
"""

import logging
import os
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def _render_with_pymupdf(input_path, extension):
    """Render first PDF page to an image using PyMuPDF."""
    try:
        import fitz  # PyMuPDF
    except Exception as exc:
        raise FileNotFoundError("PyMuPDF is not installed") from exc

    input_abs = str(Path(input_path).resolve())
    output_path = str(Path(input_abs).with_suffix(f".{extension.lstrip('.')}"))

    with fitz.open(input_abs) as doc:
        if len(doc) == 0:
            raise RuntimeError("PDF has no pages")

        page = doc[0]
        # Render at 2x for a clearer output image.
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        pix.save(output_path)

    if not os.path.exists(output_path):
        raise FileNotFoundError("Output file was not created")

    return output_path


def _render_with_poppler(input_path, mode):
    """Fallback rendering using pdftoppm when available."""
    input_abs = str(Path(input_path).resolve())
    base_path = str(Path(input_abs).with_suffix(""))

    cmd = [
        "pdftoppm",
        f"-{mode}",
        input_abs,
        base_path,
    ]

    result = subprocess.run(cmd, capture_output=True, timeout=300)
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="ignore")
        raise RuntimeError(f"Poppler conversion failed: {stderr}")

    output_path = f"{base_path}-1.{mode}"
    if not os.path.exists(output_path):
        raise FileNotFoundError("Output file was not created")

    return output_path


def convert_to_jpg(input_path, _output_format):
    """
    Convert PDF to JPG
    """
    try:
        try:
            full_path = _render_with_pymupdf(input_path, "jpg")
        except Exception as pymupdf_error:
            logger.warning(f"PyMuPDF JPG render failed, trying Poppler fallback: {pymupdf_error}")
            full_path = _render_with_poppler(input_path, "jpeg")

        logger.info(f"PDF to JPG conversion completed: {full_path}")
        return full_path
        
    except Exception as e:
        logger.error(f"PDF to JPG conversion error: {str(e)}")
        raise


def convert_to_png(input_path, _output_format):
    """
    Convert PDF to PNG
    """
    try:
        try:
            full_path = _render_with_pymupdf(input_path, "png")
        except Exception as pymupdf_error:
            logger.warning(f"PyMuPDF PNG render failed, trying Poppler fallback: {pymupdf_error}")
            full_path = _render_with_poppler(input_path, "png")

        logger.info(f"PDF to PNG conversion completed: {full_path}")
        return full_path
        
    except Exception as e:
        logger.error(f"PDF to PNG conversion error: {str(e)}")
        raise
