import sys, yaml, httpx, duckdb
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000'
db = duckdb.connect('tomato.duckdb', read_only=True); ok = 0
cases = yaml.safe_load(open('eval/cases.yml'))
for c in cases:
    r = httpx.post(url + '/api/ask', json={'question': c['q']}, timeout=100).json()
    if 'sql' in c:
        gold, v = db.execute(c['sql']).fetchone()[0], r['value']
        if isinstance(gold, str): good = v == gold
        else: good = isinstance(v, (int, float)) and any(abs(v*k-gold) <= 0.01*abs(gold) for k in (1, 0.01))
    else:
        good = not r['sql'] and 'not configured' not in r['answer'] and 'failed' not in r['answer']
    ok += good; print('PASS' if good else 'FAIL', c['q'], '->', r['value'], '' if good else r['answer'][:150])
print(f'{ok}/{len(cases)}')
