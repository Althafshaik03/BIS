import json
from pathlib import Path

def enrich_standards_with_keywords():
    """Manually enrich standards with additional keywords for better retrieval."""
    
    # Load current standards
    standards_path = Path('data/bis_standards_real.jsonl')
    standards = []
    with open(standards_path, 'r', encoding='utf-8') as f:
        for line in f:
            standards.append(json.loads(line))
    
    # Enrichment rules
    enrichments = {
        'IS 2185 (Part 2): 1983': {
            'keywords': ['hollow', 'solid', 'lightweight', 'concrete', 'masonry', 'blocks', 'dimensions', 'physical', 'requirements']
        },
        'IS 2185 (Part 1): 1979': {
            'keywords': ['hollow', 'solid', 'concrete', 'masonry', 'blocks', 'dimensions', 'physical', 'requirements']
        },
        'IS 2185 (Part 3): 1984': {
            'keywords': ['autoclaved', 'cellular', 'aerated', 'concrete', 'blocks', 'dimensions', 'physical', 'requirements']
        },
        'IS 1489 (Part 2): 1991': {
            'keywords': ['portland', 'pozzolana', 'cement', 'calcined', 'clay', 'based', 'chemical', 'physical', 'requirements']
        },
        'IS 1489 (PART1): 1991': {
            'keywords': ['portland', 'pozzolana', 'cement', 'fly', 'ash', 'based', 'chemical', 'physical', 'requirements']
        }
    }
    
    # Apply enrichments
    for std in standards:
        code = std['code']
        if code in enrichments:
            # Add new keywords
            existing_keywords = set(std.get('keywords', []))
            new_keywords = set(enrichments[code]['keywords'])
            std['keywords'] = list(existing_keywords | new_keywords)
    
    # Save enriched standards
    with open(standards_path, 'w', encoding='utf-8') as f:
        for std in standards:
            f.write(json.dumps(std, ensure_ascii=False) + '\n')
    
    print(f"Enriched {len(enrichments)} standards with additional keywords")

if __name__ == "__main__":
    enrich_standards_with_keywords()