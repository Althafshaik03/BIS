import PyPDF2
import json
import re
from pathlib import Path

def normalize_standard_code(code):
    """
    Normalize standard codes to match expected format:
    - Convert (PART X) to (Part X)
    - Ensure single space around colon
    - Remove extra spaces
    """
    # Convert PART to Part
    code = re.sub(r'\(PART\s+(\d+)\)', r'(Part \1)', code, flags=re.IGNORECASE)
    # Normalize spaces around colon
    code = re.sub(r'\s*:\s*', ': ', code)
    # Clean up extra spaces
    code = re.sub(r'\s+', ' ', code)
    return code.strip()

def extract_standards_from_pdf(pdf_path):
    pdf = PyPDF2.PdfReader(pdf_path)
    standards = {}
    
    # Skip to page 13 (0-indexed as 12) where standards start
    for page_num in range(12, len(pdf.pages)):
        text = pdf.pages[page_num].extract_text()
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            # Match patterns like:
            # "IS 383 : 1970 Coarse and fine aggregates..."
            # "IS 2185 (PART 2) : 1983 CONCRETE MASONRY UNITS"
            if line.startswith('IS ') and ':' in line:
                # Extract code and title
                match = re.match(r'(IS\s+\d+(?:\s*\([^)]*\))?\s*:\s*\d{4})\s+(.+)', line)
                if match:
                    code = match.group(1).strip()
                    title = match.group(2).strip()
                    # Remove page numbers at the end
                    title = re.sub(r'\s+\d+\.\d+$', '', title)
                    # Normalize code
                    code = normalize_standard_code(code)
                    # Use code as key to avoid duplicates
                    if code not in standards:
                        standards[code] = {
                            'code': code,
                            'title': title,
                            'description': title,  # Use title as description for now
                            'keywords': title.lower().split(),  # Simple keywords
                            'category': 'building materials'  # Default category
                        }
    
    return list(standards.values())

def main():
    pdf_path = Path('materials/official_hackathon/dataset.pdf')
    standards = extract_standards_from_pdf(pdf_path)
    
    output_path = Path('data/bis_standards_real.jsonl')
    with open(output_path, 'w', encoding='utf-8') as f:
        for std in standards:
            f.write(json.dumps(std, ensure_ascii=False) + '\n')
    
    print(f"Extracted {len(standards)} standards to {output_path}")

if __name__ == "__main__":
    main()
