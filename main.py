from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from app.analyst import ask, run
app = FastAPI()
class Q(BaseModel): question: str
@app.post('/api/ask')
def api_ask(q: Q): return ask(q.question)
@app.get('/')
def home(): return FileResponse('app/index.html')
@app.get('/report')
def report(): return FileResponse('docs/report.pdf', media_type='application/pdf')
rows = lambda s: run(s)[1]
@app.get('/api/team')
def team():
    return {
     'kpi': rows("select (select sum(cost_inr) from fct_clicks), (select count(*) from fct_clicks)/(select sum(viewable_impressions) from fct_impressions), (select count(distinct click_id) from fct_attribution)/(select count(*) from fct_clicks), (select sum(gmv_inr) from fct_attribution)/(select sum(cost_inr) from fct_clicks)")[0],
     'weekly': rows("select week, sum(gmv_inr) filter(city in ('Bengaluru','Hyderabad','Pune','Chennai'))/4, sum(gmv_inr) filter(city not in ('Bengaluru','Hyderabad','Pune','Chennai'))/5 from fct_orders where status='delivered' group by 1 order by 1"),
     'city': rows("with a as (select city,sum(gmv_inr) g from fct_attribution join dim_restaurant using(restaurant_id) group by 1), s as (select city,sum(cost_inr) s from fct_clicks join dim_restaurant using(restaurant_id) group by 1) select city,s,g/s from s join a using(city) order by 3 desc"),
     'alerts': rows("select week,city,app_version,payment_method,count(*) n,avg((status='payment_failed')::int) r from fct_orders group by all having n>=100 and r>0.08 order by week,r desc")}
@app.get('/api/restaurants')
def restaurants(): return rows("select restaurant_id, name from dim_restaurant where restaurant_id in (select restaurant_id from dim_campaign) order by name")
@app.get('/api/restaurant/{rid}')
def restaurant(rid: str):
    if not (rid.isalnum() and len(rid) < 12): raise HTTPException(404)
    w = rows(f"with s as (select week,sum(cost_inr) s,count(*) n from fct_clicks where restaurant_id='{rid}' group by 1), a as (select week,count(*) o,sum(a.gmv_inr) g from fct_attribution a join fct_orders using(order_id) where a.restaurant_id='{rid}' group by 1) select week,s,n,coalesce(o,0),coalesce(g,0) from s left join a using(week) order by 1")
    if not w: raise HTTPException(404)
    over = rows(f"select count(*) from (select campaign_id,click_ts::date d,sum(cost_inr) s from fct_clicks where restaurant_id='{rid}' group by all) join dim_campaign using(campaign_id) where s>daily_budget_inr")[0][0]
    return {'weekly': w, 'over_budget_days': over}
