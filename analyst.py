import os, re, json, threading, datetime, decimal, yaml, httpx, duckdb

db = duckdb.connect('tomato.duckdb', read_only=True)
db.execute("set enable_external_access=false"); db.execute("set lock_configuration=true")
metrics = yaml.safe_load(open('semantic/metrics.yml'))
verified = yaml.safe_load(open('semantic/verified.yml'))
SCHEMA = '\n'.join(f"{t}({c})" for t, c in db.execute(
    "select table_name, string_agg(column_name||' '||data_type, ', ' order by ordinal_position) from information_schema.columns group by 1").fetchall())
WRITE = re.compile(r"^\s*(please\s+|can you\s+|could you\s+)?(delete|drop|remove|update|insert|alter|truncate|create|set|change|add|refund|pause|stop|increase|decrease|rename)\b(?!\s+(in|of)\b)", re.I)
norm = lambda s: re.sub(r'\W+', ' ', s.lower()).strip()

def run(sql):
    st = db.extract_statements(sql)
    if len(st) != 1 or st[0].type != duckdb.StatementType.SELECT:
        raise PermissionError('Only one read-only SELECT is allowed.')
    cur = db.cursor(); timer = threading.Timer(15, cur.interrupt); timer.start()
    try:
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        clean = lambda v: float(v) if isinstance(v, decimal.Decimal) else str(v) if isinstance(v, datetime.date) else v
        return cols, [[clean(v) for v in r] for r in cur.fetchmany(200)]
    finally:
        timer.cancel()

def llm(question, error=''):
    system = f"""You turn questions about Tomato Boost ads into DuckDB SQL.
Tables:\n{SCHEMA}
Metric definitions:\n{yaml.safe_dump(metrics)}
Rules: data covers 2026-04-06 to 2026-10-04. Cities: Bengaluru, Hyderabad, Pune, Chennai (launch 2026-06-01), Mumbai, Delhi, Kolkata, Ahmedabad, Jaipur (launch 2026-07-27).
An order is attributed only if it is in fct_attribution. CTR uses sum(viewable_impressions); aggregate clicks and impressions separately before joining.
Incremental results cannot be computed by simple SQL: first launch iROAS 0.46 (95% CI -0.44 to 1.33), second 0.75 (-0.10 to 1.57).
The first column of the first row must be the single headline value or label.
Reply with JSON only, one of: {{"sql": "..."}} or {{"clarify": "one short question"}} or {{"refuse": "reason"}}.
Clarify when the metric, or what "best"/"performance" means, is not determined. Refuse requests to change data or unrelated to this data."""
    msg = question + (f"\nYour previous SQL failed: {error}" if error else '')
    r = httpx.post('https://api.anthropic.com/v1/messages', timeout=45,
        headers={'x-api-key': os.environ['ANTHROPIC_API_KEY'], 'anthropic-version': '2023-06-01'},
        json={'model': os.getenv('MODEL', 'claude-sonnet-5-5'), 'max_tokens': 2000, 'system': system,
              'messages': [{'role': 'user', 'content': msg}]})
    r.raise_for_status()
    text = ''.join(b.get('text', '') for b in r.json()['content'])
    return json.loads(re.search(r'\{.*\}', text, re.S).group())

def reply(answer, value=None, sql='', columns=(), rows=()):
    return {'answer': answer, 'value': value, 'sql': sql, 'columns': list(columns), 'rows': list(rows)}

def ask(question):
    q = question.strip()[:600]
    if not q: return reply('Ask a question about Boost, orders or restaurants.')
    if WRITE.search(q): return reply('I can only read data, so I will not change anything.')
    hit = next((v for v in verified if norm(v['q']) == norm(q)), None)
    error = ''
    for _ in range(2):
        if hit: plan = {'sql': hit['sql']}
        elif not os.getenv('ANTHROPIC_API_KEY'): return reply('The language model is not configured, so only the 15 verified questions work.')
        else:
            try: plan = llm(q, error)
            except Exception: return reply('The language model request failed. Please try again.')
        if 'sql' not in plan: return reply(plan.get('clarify') or plan.get('refuse') or 'Please rephrase the question.')
        try:
            cols, rows = run(plan['sql'])
        except PermissionError as e:
            return reply(str(e))
        except Exception as e:
            error = str(e)[:300]; continue
        if not rows: return reply('No data matched that question.', sql=plan['sql'])
        text = '; '.join(', '.join(f"{c}: {round(v,4) if isinstance(v,float) else v}" for c, v in zip(cols, r)) for r in rows[:5])
        return reply(text, rows[0][0], plan['sql'], cols, rows)
    return reply('I could not write a working query for that. Please rephrase it.')
