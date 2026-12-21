from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
S=getSampleStyleSheet(); P=lambda t,s='BodyText':Paragraph(t,S[s]); H=lambda t:P(t,'Heading2'); B=lambda t:Paragraph(t,S['BodyText'],bulletText='•')
def T(r):
    t=Table([[P(str(c)) for c in x] for x in r],colWidths=[175,150,150]); t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eeeeee')),('VALIGN',(0,0),(-1,-1),'TOP')])); return t
s=[P('What is true about Boost','Title'),P('Six months, 6 April to 4 October 2026, 9 cities. GMV is the items value of delivered orders (INR).'),
H('Bottom line'),P('<b>The 3x figure is attribution, not added sales.</b> Our estimate of what Boost adds is below Rs 1 of GMV per Rs 1 of spend. The data cannot rule out zero, but the 95% intervals stay well under 3.'),
T([['Measure','Return per Rs 1','95% interval'],['Sales method: orders within 24h of a click','3.12 (all 6 months)','not causal'],['Same method, first-launch window','3.00','not causal'],['Incremental, first launch (main estimate)','0.46','-0.44 to 1.33'],['Incremental, second launch (check)','0.75','-0.10 to 1.57']]),
H('How we know'),B('Boost started in Bengaluru, Hyderabad, Pune and Chennai on 1 June and in the other five cities on 27 July. We compared the change in weekly GMV between the two groups (difference-in-differences).'),
B('First launch (weeks 9-16 against 1-8): GMV +1.4% (-1.4% to +4.3%), orders +1.8% (-0.5% to +4.0%). Neither is statistically clear (permutation p = 0.26 and 0.13).'),
B('Second launch (weeks 17-26 against 9-16, Kolkata week 21 removed): GMV +2.8% (-0.4% to +6.0%), orders +2.9% (+0.9% to +4.9%). So a small lift in orders is plausible. This check assumes the early cities’ effect had stopped growing.'),
B('Parallel trends: before launch the gap between the groups had no significant slope (p = 0.25), and a fake launch in week 5 showed no clear effect. With 8 weeks and 9 cities these tests have limited power.'),
B('Naive figures are flattered by who buys: even before their cities launched, future advertisers were growing faster than non-advertisers.'),
H('Other facts'),B('Spend Rs 77.7 lakh across 411 restaurants. The top 10% of advertisers account for 19%, so revenue is not concentrated.'),
B('5.2% of clicks lead to an attributed order. Average order value is the same for advertisers and others (Rs 574).'),
B('The attribution window drives the headline: 0.78 at 6 hours, 3.12 at 24 hours, 3.79 at 7 days.'),
PageBreak(),H('What to change'),
B('<b>Stop selling “3x”.</b> Show restaurants attributed orders and label them as such. Quote incremental return only from a controlled test.'),
B('<b>Run a randomised holdout.</b> Hide Boost ads from 10% of customers for 6-8 weeks. It measures the true lift directly, by segment, which 9 cities cannot.'),
B('<b>Do not raise the price per click (about Rs 9.6 now).</b> If a restaurant keeps a 30% margin (our assumption), it needs about 3.3x incremental GMV to break even. Pilot lower prices or a credit against measured lift.'),
B('<b>Test targeting by rating.</b> Restaurants rated 4+ turn 5.7% of clicks into orders against 3.8% below 4. These are attributed figures, so use them to design test cells, not as proof of lift. Cuisine differs too (attributed ROAS: Pizza 4.8, Street Food 1.8).'),
B('<b>Fix billing controls.</b> 4.6% of campaign-days exceeded the daily budget (Rs 69,000 above budget), and 368 clicks are dated before their campaign started. Verify and credit.'),
H('Week 21 (24-30 August): Kolkata'),
P('Kolkata GMV fell 20.9% against week 20 (Rs 18.95 lakh to Rs 14.99 lakh). <b>Cause: UPI payments failing on Android app 7.4.0.</b>'),
T([['Driver (week 20 to 21)','Change','Share of the fall (log)'],['Traffic (sessions)','-1.4%','6%'],['Conversion (orders per session)','-18.0%','84%'],['Average order value','-2.2%','9%']]),
B('64.5% of UPI orders on 7.4.0 failed (940 attempts). Failed orders citywide rose from 53 to 648 (18.6% of attempts). Cancellations did not rise.'),
B('Impact: about Rs 3.6-3.9 lakh of GMV against neighbouring weeks, the higher figure after adjusting for other cities.'),
B('Kolkata also had heavy rain (241 mm), but the failures are specific to one app version and payment method and stopped on 30 August while rain continued.'),
B('All-India GMV still rose 0.7% that week, which hid the problem. <b>Alert on payment-failure rate by city, app version and method, and stage app releases.</b>')]
SimpleDocTemplate('docs/tomato_boost_readout.pdf',leftMargin=55,rightMargin=55,topMargin=40,bottomMargin=40).build(s)
