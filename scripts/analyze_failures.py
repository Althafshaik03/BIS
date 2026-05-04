import json

# Load test queries
with open('data/public_test_set.json') as f:
    test_queries = json.load(f)

# Load results
with open('data/results.json') as f:
    results = json.load(f)

# Load standards catalog
standards_catalog = [json.loads(line) for line in open('data/bis_standards_real.jsonl')]
std_codes = {s['code'] for s in standards_catalog}

print('DETAILED QUERY ANALYSIS')
print('=' * 80)

gold_map = {q['id']: q['expected_standards'] for q in test_queries}
result_map = {r['id']: r['retrieved_standards'] for r in results}

misses = []
for qid in gold_map:
    expected = gold_map[qid]
    retrieved = result_map.get(qid, [])
    
    # Check if first expected is in top-3
    hit = any(exp in retrieved[:3] for exp in expected)
    
    print(f'\n{qid}:')
    print(f'  Expected: {expected}')
    print(f'  Retrieved (top-3): {retrieved[:3]}')
    status = 'HIT' if hit else 'MISS'
    print(f'  Status: {status}')
    
    if not hit:
        misses.append((qid, expected, retrieved[:3]))
        # Check if expected is in catalog
        for exp in expected:
            in_catalog = exp in std_codes
            print(f'  {exp} in catalog: {in_catalog}')
            if not in_catalog:
                # Search for similar
                similar = [s['code'] for s in standards_catalog if exp.split(':')[0] in s['code']]
                print(f'    Similar in catalog: {similar[:3]}')

print(f'\n\nMISSES: {len(misses)}/10')
for qid, exp, ret in misses:
    first_ret = ret[0] if ret else 'nothing'
    print(f'  {qid}: Expected {exp[0]}, got {first_ret}')
