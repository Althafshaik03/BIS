import json

# Load test and catalog
with open('data/public_test_set.json') as f:
    test = json.load(f)

standards = [json.loads(line) for line in open('data/bis_standards_real.jsonl')]

# Find PUB-04
pub04 = [q for q in test if q['id'] == 'PUB-04'][0]
print('PUB-04 Query:')
print(f'  {pub04["query"]}')
print(f'  Expected: {pub04["expected_standards"]}')

# Find the standards
std_map = {s['code']: s for s in standards}

print('\nExpected standard:')
if pub04['expected_standards'][0] in std_map:
    std = std_map[pub04['expected_standards'][0]]
    print(f'  {std["code"]}: {std["title"]}')
else:
    print(f'  NOT FOUND')

print('\nWhat was retrieved instead (IS 1127):')
if 'IS 1127: 1970' in std_map:
    std = std_map['IS 1127: 1970']
    print(f'  {std["code"]}: {std["title"]}')
else:
    # Search for 1127
    similar = [s for s in standards if '1127' in s['code']]
    for s in similar:
        print(f'  {s["code"]}: {s["title"]}')
