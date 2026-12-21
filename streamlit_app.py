import os, sys, subprocess, pathlib
import pandas as pd, streamlit as st

st.set_page_config(page_title='Tomato Boost', layout='wide')

need = ['fetch.py', 'build.py', 'models/star.sql', 'semantic/metrics.yml', 'semantic/verified.yml',
        'app/main.py', 'app/analyst.py']
missing = [f for f in need if not pathlib.Path(f).exists()]
if missing:
    st.error('These files are missing from the GitHub repo: ' + ', '.join(missing))
    st.stop()

@st.cache_resource(show_spinner='Downloading data and building models (first start only)')
def setup():
    ready = pathlib.Path('.built')
    if not ready.exists():
        for script in ('fetch.py', 'build.py'):
            done = subprocess.run([sys.executable, script], capture_output=True, text=True)
            if done.returncode:
                raise RuntimeError(f'{script} failed: {done.stderr[-1500:]}')
        ready.touch()

try:
    setup()
except RuntimeError as e:
    st.error('Setup failed')
    st.code(str(e))
    st.stop()

try:
    os.environ['ANTHROPIC_API_KEY'] = st.secrets['ANTHROPIC_API_KEY']
except (KeyError, FileNotFoundError):
    pass
from app.main import team, restaurants, restaurant
from app.analyst import ask

st.title('Boost’s 3x counts orders after a click, not orders it added')
st.write('GMV per rupee of spend: **3.12** by the sales method, **0.46** added in the first launch (95% interval -0.44 to 1.33).')
if pathlib.Path('docs/report.pdf').exists():
    st.download_button('Download the memo and report', pathlib.Path('docs/report.pdf').read_bytes(), 'tomato_boost_report.pdf')
ads, rest, chat = st.tabs(['Ads team', 'Restaurant', 'Ask the analyst'])

with ads:
    d = st.cache_data(team)()
    spend, ctr, cvr, roas = d['kpi']
    for col, label, value in zip(st.columns(4), ['Ad spend', 'CTR', 'Clicks to orders', 'Attributed ROAS'],
                                 [f'₹{spend/1e5:.1f} lakh', f'{ctr:.2%}', f'{cvr:.2%}', f'{roas:.2f}']):
        col.metric(label, value)
    st.subheader('Average delivered GMV per city, by week')
    st.line_chart(pd.DataFrame(d['weekly'], columns=['Week', 'First-launch cities', 'Second-launch cities']).set_index('Week'))
    st.caption('First launch is week 9, second is week 17.')
    st.subheader('Attributed return by city')
    st.dataframe(pd.DataFrame(d['city'], columns=['City', 'Spend (₹)', 'Attributed ROAS']), hide_index=True)
    st.subheader('Payment failure alerts')
    st.dataframe(pd.DataFrame(d['alerts'], columns=['Week', 'City', 'App', 'Method', 'Attempts', 'Failure rate']), hide_index=True)

with rest:
    names = dict(restaurants())
    rid = st.selectbox('Restaurant', list(names), format_func=names.get)
    r = restaurant(rid)
    w = pd.DataFrame(r['weekly'], columns=['Week', 'Ad spend (₹)', 'Clicks', 'Orders', 'Order value after a click (₹)']).set_index('Week')
    st.write(f"You spent ₹{w['Ad spend (₹)'].sum():,.0f} on {w['Clicks'].sum():,.0f} clicks. {w['Orders'].sum():,.0f} orders came after a click. Days over budget: {r['over_budget_days']}.")
    st.bar_chart(w[['Ad spend (₹)', 'Order value after a click (₹)']], stack=False)
    st.caption('“After a click” means within 24 hours. Some of those customers would have ordered anyway.')

with chat:
    with st.form('ask'):
        question = st.text_input('Question', placeholder='Which city has the highest CTR?')
        sent = st.form_submit_button('Ask')
    if sent:
        a = ask(question)
        st.write(a['answer'])
        if a['rows']:
            table = pd.DataFrame(a['rows'], columns=a['columns'])
            numbers = [c for c in table.select_dtypes('number').columns if c != table.columns[0]]
            if len(table) > 1 and numbers:
                chart = table[[table.columns[0], numbers[0]]].copy()
                chart.columns = ['Group', 'Value']  # SQL names like sum(x) break the chart library
                st.bar_chart(chart, x='Group', y='Value')
            elif len(table) == 1 and isinstance(a['value'], (int, float)):
                st.metric('Answer', f"{a['value']:,.4f}".rstrip('0').rstrip('.'))
            st.dataframe(table, hide_index=True)
        if a['sql']:
            st.code(a['sql'], language='sql')
