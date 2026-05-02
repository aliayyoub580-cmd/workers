from docx import Document
from pathlib import Path
import logging
import sys
from pathlib import Path as _P

# Ensure project 'workers' package is importable
ROOT = _P(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO)

TEST_DIR = Path(__file__).parent
sample = TEST_DIR / "sample_test.docx"

# Create a sample DOCX with formatting
doc = Document()
para = doc.add_paragraph()
run = para.add_run("Centered Heading")
run.bold = True
run.font.size = None
para.alignment = 1  # center

h = doc.add_heading('Assignment', level=1)
run2 = h.add_run(' - Sample')
run2.bold = True

p2 = doc.add_paragraph('This is a sample body paragraph. It should be normal text with spacing.')

# Save
doc.save(sample)
print(f"Saved sample DOCX to: {sample}")

# Run converter
from converters.word_to_pdf import convert
out = convert(str(sample), 'pdf')
print('Conversion output:', out)
