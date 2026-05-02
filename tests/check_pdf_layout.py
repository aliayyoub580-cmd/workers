from pathlib import Path
import fitz

pdf = Path(r'C:\Users\Atif\Desktop\docflow-pro\frontend\src\Atif 119 SQE.pdf')
doc = fitz.open(str(pdf))
page = doc[0]
out = []
out.append(f'pages {len(doc)}')
count = 0
for b in page.get_text('dict')['blocks']:
    for line in b.get('lines', []):
        line_text = ''.join(span.get('text', '') for span in line.get('spans', [])).strip()
        if not line_text:
            continue
        first = line['spans'][0]
        out.append(line_text)
        out.append(f"  font={first.get('font')} size={first.get('size')} bbox={first.get('bbox')}")
        count += 1
        if count >= 12:
            break
    if count >= 12:
        break

target = Path(__file__).with_name('layout_check.txt')
target.write_text('\n'.join(out), encoding='utf-8')
print(target)
