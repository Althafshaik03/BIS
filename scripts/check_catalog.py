import json

# Check what's in the catalog for these specific standards
standards = [json.loads(line) for line in open('data/bis_standards_real.jsonl')]

print('Looking for 2185:')
for s in standards:
    if '2185' in s['code']:
        print(f'  {s["code"]}: {s["title"]}')

print('\nLooking for 1489:')
for s in standards:
    if '1489' in s['code']:
        print(f'  {s["code"]}: {s["title"]}')

print('\nAll unique codes with Part:')
part_codes = [s["code"] for s in standards if 'PART' in s["code"] or 'Part' in s["code"]]
print(f'  Found {len(part_codes)} multi-part standards')
for code in sorted(set(part_codes))[:10]:
    print(f'    {code}')
