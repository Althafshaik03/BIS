import PyPDF2
import json

pdf = PyPDF2.PdfReader('materials/official_hackathon/dataset.pdf')

# Search all pages for 2185
print('Searching PDF for IS 2185:')
for page_num in range(12, min(50, len(pdf.pages))):
    text = pdf.pages[page_num].extract_text()
    if '2185' in text:
        print(f'\nPage {page_num+1}:')
        lines = text.split('\n')
        for line in lines:
            if '2185' in line:
                print(f'  {line}')
