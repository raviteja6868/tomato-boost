exec(open('analysis.py').read().split('l=p.assign')[0].replace('print(','(lambda *a:None)('))
L=[c for c in cities if c not in E]; Ls=str(tuple(L))
s2=q(f"select sum(cost_inr) s from fct_clicks join dim_restaurant using(restaurant_id) where city in {Ls} and week between 17 and 26").s[0]
a2=p[p.city.isin(L)&p.week.between(17,26)&~((p.city=='Kolkata')&(p.week==21))].gmv.sum()
b,lo,hi,pp=did(p,'gmv',range(9,17),range(17,27),L,drop=[('Kolkata',21)])
print('wave2 iROAS',[a2*(1-np.exp(-x))/s2 for x in (b,lo,hi)],'spend',s2)
g=q("select sum(gmv_inr) g from fct_orders join dim_restaurant using(restaurant_id,city) where status='delivered' and week between 9 and 16 and city in ('Bengaluru','Chennai','Hyderabad','Pune') and restaurant_id in (select restaurant_id from dim_campaign)").g[0]
print('adopter-level iROAS',g*(1-np.exp(-0.0265))/spend)
for h in [1,6,24,72,168]:
    print(h,q(f"""select sum(gmv_inr)/(select sum(cost_inr) from fct_clicks) roas from (select * from fct_orders where status='delivered') o asof join fct_clicks c on o.customer_id=c.customer_id and o.restaurant_id=c.restaurant_id and o.order_ts>=c.click_ts where o.order_ts<=c.click_ts+interval {h} hour""").roas[0])
print(q("select count(*) n from fct_clicks c join dim_campaign k using(campaign_id) where c.click_ts::date<k.start_date"))
print(q("""select avg((spend>daily_budget_inr)::int) over_share, sum(greatest(spend-daily_budget_inr,0)) over_inr from (select campaign_id,click_ts::date d,sum(cost_inr) spend from fct_clicks group by all) join dim_campaign using(campaign_id)"""))
for col in ['cuisine','objective','daily_budget_inr',"case when rating>=4 then '4+' else '<4' end"]:
    print(q(f"""with c as (select {col} k,count(*) n,sum(cost_inr) s from fct_clicks join dim_restaurant using(restaurant_id) join dim_campaign using(campaign_id,restaurant_id) group by 1), a as (select {col} k,count(*) o,sum(gmv_inr) g from fct_attribution join fct_clicks using(click_id,restaurant_id) join dim_restaurant using(restaurant_id) join dim_campaign using(campaign_id,restaurant_id) group by 1) select k,o/n cvr,s/n cpc,g/s roas from c join a using(k) order by roas desc"""))
