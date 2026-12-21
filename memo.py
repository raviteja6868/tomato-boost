from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from pypdf import PdfWriter
import duckdb
db=duckdb.connect('tomato.duckdb',read_only=True)
m=db.execute("select sum(cost_inr)/8 from fct_clicks where week>=19").fetchone()[0]
print('weekly spend',m)
S=getSampleStyleSheet(); P=lambda t,s='BodyText':Paragraph(t,S[s]); B=lambda t:Paragraph(t,S['BodyText'],bulletText='•')
s=[P('Memo to the CFO: Boost returns','Title'),P('Date: 21 December 2026. From: Ads analytics.'),
P('Decision needed','Heading2'),P('Stop using the 3x return claim with restaurants, and approve a 10% customer holdout for 8 weeks.'),
P('Why','Heading2'),B('Restaurants paid Rs 77.7 lakh for Boost clicks in the six months to 4 October.'),
B('3.12 is GMV from orders placed within 24 hours of a click, divided by spend. It is not added GMV.'),
B('First-launch estimate: Rs 8.7 lakh of added GMV on Rs 19.1 lakh of spend (0.46). The 95% range is a loss of Rs 8.4 lakh to a gain of Rs 25.4 lakh.'),
P('Risk if nothing changes','Heading2'),P('Restaurants already dispute the value. If they test it and stop buying, the ad revenue is exposed. We have not estimated churn.'),
P('Cost of the test','Heading2'),P(f'In the last 8 weeks of data, spend averaged Rs {m/1e5:.1f} lakh a week. If ad revenue fell in proportion to the holdout, the test would forgo about Rs {m*0.8/1e5:.1f} lakh over 8 weeks. This is an estimate: budgets may be spent on other customers.'),
P('What we will decide afterwards','Heading2'),B('Added GMV per rupee, with a range, by restaurant segment.'),B('Whether to cut the price per click, narrow targeting, or keep both.'),
P('Also approve','Heading2'),P('Credits for confirmed over-budget and pre-start charges, and a payment-failure alert (the week 21 Kolkata failures cost about Rs 3.6-3.9 lakh of GMV).')]
SimpleDocTemplate('docs/cfo_memo.pdf',leftMargin=55,rightMargin=55).build(s)
w=PdfWriter(); w.append('docs/cfo_memo.pdf'); w.append('docs/tomato_boost_readout.pdf'); w.write('docs/report.pdf')
