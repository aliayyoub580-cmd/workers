import sys
from pathlib import Path
import logging
logging.basicConfig(level=logging.INFO)
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from docx import Document
from converters import word_to_pdf
from converters import common
import os

DOCX_PATH = Path(r"C:\Users\Atif\Desktop\docflow-pro\frontend\src\Atif 119 SQE.docx")
PDF_PATH = Path(r"C:\Users\Atif\Desktop\docflow-pro\frontend\src\Atif 119 SQE.pdf")

if not DOCX_PATH.exists():
    print('DOCX not found:', DOCX_PATH)
    raise SystemExit(1)

print('\n=== DOCX STRUCTURE ===')
doc = Document(str(DOCX_PATH))
for i, para in enumerate(doc.paragraphs):
    align = getattr(para, 'alignment', None)
    print(f'Paragraph {i}: align={align} text="{para.text.strip()}"')
    for j, run in enumerate(para.runs):
        size = None
        try:
            if run.font and getattr(run.font, 'size', None) is not None:
                size = getattr(run.font.size, 'pt', None)
        except Exception:
            size = None
        print(f'  Run {j}: "{run.text}" bold={run.bold} italic={run.italic} size={size}')

print('\n=== EXISTING PDF (provided) ===')
if PDF_PATH.exists():
    print('Provided PDF exists at', PDF_PATH)
else:
    print('Provided PDF NOT found at', PDF_PATH)

print('\n=== CONVERTING DOCX USING project converter ===')
try:
    out = word_to_pdf.convert(str(DOCX_PATH), 'pdf')
    print('Conversion produced:', out)
except Exception as e:
    print('Conversion failed:', e)
    out = None

# Analyze produced PDF via PyMuPDF if available
try:
    import fitz
except Exception:
    fitz = None


def analyze_pdf(path):
    print('\n--- PDF Analysis for', path)
    if not Path(path).exists():
        print('PDF missing')
        return
    if not fitz:
        print('PyMuPDF not installed; try `pip install pymupdf` to enable detailed PDF analysis')
        return
    doc = fitz.open(str(path))
    for pno in range(len(doc)):
        page = doc[pno]
        print(f'Page {pno+1}: size={page.rect}')
        blocks = page.get_text('dict')['blocks']
        for b in blocks:
            for line in b.get('lines', []):
                s = ''
                for span in line.get('spans', []):
                    s += span.get('text', '')
                print('  LINE:', s)
                for span in line.get('spans', []):
                    print('    span:', span.get('text'), 'font=', span.get('font'), 'size=', span.get('size'), 'bbox=', span.get('bbox'))

# Analyze generated output
if out:
    analyze_pdf(out)

# Analyze provided PDF
if PDF_PATH.exists():
    analyze_pdf(PDF_PATH)

# If mismatch found, try LibreOffice and docx2pdf alternatives
print('\n=== TRYING ALTERNATIVE CONVERTERS ===')
# LibreOffice
try:
    lo_out = common.run_libreoffice_convert(str(DOCX_PATH), 'pdf')
    print('LibreOffice produced:', lo_out)
    analyze_pdf(lo_out)
except Exception as e:
    print('LibreOffice conversion unavailable or failed:', e)

# docx2pdf
try:
    dp_out = common.run_docx2pdf_convert(str(DOCX_PATH))
    print('docx2pdf produced:', dp_out)
    analyze_pdf(dp_out)
except Exception as e:
    print('docx2pdf conversion unavailable or failed:', e)

print('\n=== DONE ===')
