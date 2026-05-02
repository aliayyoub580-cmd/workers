"""
Word to PDF Converter
Uses python-docx + reportlab for pure Python conversion (no LibreOffice required)
Falls back to LibreOffice if available
"""

import logging
import os
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors

logger = logging.getLogger(__name__)


def _try_libreoffice_convert(input_path):
    """Try LibreOffice conversion if available"""
    try:
        from .common import run_libreoffice_convert
        return run_libreoffice_convert(input_path, "pdf")
    except Exception as e:
        logger.warning(f"LibreOffice fallback failed: {str(e)}")
        return None


def _try_docx2pdf_convert(input_path):
    """Try docx2pdf (Windows MS Word COM) if available."""
    try:
        from .common import run_docx2pdf_convert
        return run_docx2pdf_convert(input_path)
    except Exception as e:
        logger.warning(f"docx2pdf fallback failed: {str(e)}")
        return None


def _python_docx_to_pdf(input_path):
    """Convert DOCX to PDF using python-docx + reportlab"""
    try:
        from docx import Document
    except ImportError:
        logger.error("python-docx not installed")
        return None

    try:
        # Read the DOCX file
        doc = Document(input_path)
        
        # Create output PDF path
        base = os.path.splitext(input_path)[0]
        output_path = base + ".pdf"
        
        # Create PDF document
        pdf_doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=1*inch,
        )
        
        # Extract content from DOCX
        story = []
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=ParagraphStyle('Normal'),
            fontSize=14,
            textColor=colors.black,
            spaceAfter=12,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=ParagraphStyle('Normal'),
            fontSize=11,
            textColor=colors.black,
            spaceAfter=6,
            leading=14
        )
        
        def _escape(s: str) -> str:
            return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

        for para in doc.paragraphs:
            if para.text.strip():
                # Build rich text from runs to preserve bold/italic/font sizes
                parts = []
                for run in para.runs:
                    text = run.text or ''
                    if not text:
                        continue
                    t = _escape(text)
                    # wrap with bold/italic
                    if run.bold:
                        t = f"<b>{t}</b>"
                    if run.italic:
                        t = f"<i>{t}</i>"
                    # font size
                    size = None
                    try:
                        if run.font and getattr(run.font, 'size', None) is not None:
                            size = int(run.font.size.pt)
                    except Exception:
                        size = None
                    if size:
                        t = f"<font size=\"{size}\">{t}</font>"
                    parts.append(t)

                rich = ''.join(parts) or _escape(para.text.strip())

                # Choose style
                style = body_style
                if para.style and 'Heading' in para.style.name:
                    style = title_style

                # If any run declares an explicit font size, prefer that for this paragraph
                try:
                    run_sizes = [int(r.font.size.pt) for r in para.runs if r.font and getattr(r.font, 'size', None) is not None]
                    if run_sizes:
                        max_size = max(run_sizes)
                        style.fontSize = max_size
                except Exception:
                    pass

                # alignment
                try:
                    align = para.alignment
                    if align == 1:
                        style.alignment = TA_CENTER
                    elif align == 2:
                        style.alignment = TA_RIGHT
                    elif align == 3:
                        style.alignment = TA_JUSTIFY
                    else:
                        style.alignment = TA_LEFT
                except Exception:
                    style.alignment = TA_LEFT

                story.append(Paragraph(rich, style))
            else:
                story.append(Spacer(1, 0.1*inch))
        
        # Add tables if present
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join([cell.text.strip() for cell in row.cells])
                if row_text.strip():
                    story.append(Paragraph(row_text, body_style))
        
        # Build PDF
        pdf_doc.build(story)
        
        logger.info(f"DOCX to PDF conversion completed: {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"python-docx conversion failed: {str(e)}")
        return None


def convert(input_path, _output_format):
    """
    Convert Word (DOC/DOCX) to PDF
    Prefer LibreOffice CLI (best fidelity). If LibreOffice isn't available, fall back
    to a pure-Python renderer (python-docx + reportlab) which preserves plain text
    but may lose complex Word styling.
    """
    try:
        # Prefer LibreOffice for accurate rendering when available
        logger.info("Attempting LibreOffice conversion for best formatting...")
        result = _try_libreoffice_convert(input_path)
        if result:
            return result

        # Fall back to docx2pdf (uses MS Word on Windows) for good fidelity when available
        logger.info("LibreOffice not available or failed — attempting docx2pdf (MS Word) fallback...")
        result = _try_docx2pdf_convert(input_path)
        if result:
            return result

        # Finally fall back to pure-Python approach (no external deps)
        logger.info("docx2pdf not available or failed — using python-docx fallback")
        result = _python_docx_to_pdf(input_path)
        if result:
            return result

        # Both failed
        raise RuntimeError("No conversion method available (install LibreOffice or ensure python-docx is working)")

    except Exception as e:
        logger.error(f"Word to PDF conversion error: {str(e)}")
        raise
