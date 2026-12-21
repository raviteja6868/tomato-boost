import duckdb
db=duckdb.connect('tomato.duckdb',read_only=True)
launch="case when city in ('Bengaluru','Hyderabad','Pune','Chennai') then date '2026-06-01' else date '2026-07-27' end"
Q={
1:"select sum(gmv_inr) from fct_orders where status='delivered'",
2:"select count(distinct restaurant_id) from dim_campaign",
3:"select (select count(*) from fct_clicks)/sum(viewable_impressions), (select count(*) from fct_clicks)/sum(impressions) from fct_impressions",
4:"select (select count(distinct click_id) from fct_attribution)/count(*) from fct_clicks",
5:"select sum(cost_inr) from fct_clicks",
6:"select (select sum(gmv_inr) from fct_attribution)/sum(cost_inr) from fct_clicks",
7:"with c as (select city,count(*) n from fct_clicks join dim_restaurant using(restaurant_id) group by 1), i as (select city,sum(viewable_impressions) v from fct_impressions join dim_campaign using(campaign_id) join dim_restaurant using(restaurant_id) group by 1) select city,n/v from c join i using(city) order by 2 desc limit 3",
8:"select cuisine,count(distinct a.click_id)/count(distinct c.click_id) r from fct_clicks c join dim_restaurant using(restaurant_id) left join fct_attribution a using(click_id) group by 1 order by 2 desc limit 3",
9:f"select restaurant_id in (select restaurant_id from dim_campaign) boosted, avg(gmv_inr), count(*) from fct_orders where status='delivered' and order_ts::date>={launch} group by 1",
10:"with w as (select week,sum(gmv_inr) g from fct_orders where city='Kolkata' and status='delivered' group by 1), x as (select *,g/lag(g) over(order by week)-1 ch, lag(g) over(order by week) prev from w) select week,g,prev,ch from x order by g limit 1",
11:"select status,count(*)/sum(count(*)) over() from fct_orders group by 1",
12:"select restaurant_id,name,sum(cost_inr) s from fct_clicks join dim_restaurant using(restaurant_id) group by all order by s desc limit 1",
13:"with s as (select restaurant_id,sum(cost_inr) s from fct_clicks group by 1), r as (select *,row_number() over(order by s desc) n,count(*) over() t from s) select sum(s) filter(n<=ceil(t*0.1))/sum(s) from r",
14:"select sum(gmv_inr) filter(week=20), sum(gmv_inr) filter(week=21), sum(gmv_inr) filter(week=21)/sum(gmv_inr) filter(week=20)-1 from fct_orders where status='delivered'",
15:"select count(distinct customer_id) from fct_attribution",
}
if __name__=='__main__':
    out=['# 15 questions: answers and SQL','Week 1 starts 2026-04-06. Money in INR. Definitions: docs/decisions.md.']
    for n,q in Q.items():
        r=db.execute(q).fetchall(); print(n,r); out.append(f'\n## Q{n}\n\nResult: `{r}`\n\n```sql\n{q}\n```')
    open('docs/answers.md','w').write('\n'.join(out))
