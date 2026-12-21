# 15 questions: answers and SQL
Week 1 starts 2026-04-06. Money in INR. Definitions: docs/decisions.md.

## Q1

Result: `[(440228493.0,)]`

```sql
select sum(gmv_inr) from fct_orders where status='delivered'
```

## Q2

Result: `[(411,)]`

```sql
select count(distinct restaurant_id) from dim_campaign
```

## Q3

Result: `[(0.03524183939251398, 0.022937058026702165)]`

```sql
select (select count(*) from fct_clicks)/sum(viewable_impressions), (select count(*) from fct_clicks)/sum(impressions) from fct_impressions
```

## Q4

Result: `[(0.05236831511934758,)]`

```sql
select (select count(distinct click_id) from fct_attribution)/count(*) from fct_clicks
```

## Q5

Result: `[(7774394.019999595,)]`

```sql
select sum(cost_inr) from fct_clicks
```

## Q6

Result: `[(3.124256364871157,)]`

```sql
select (select sum(gmv_inr) from fct_attribution)/sum(cost_inr) from fct_clicks
```

## Q7

Result: `[('Ahmedabad', 0.051146434506357245), ('Mumbai', 0.04308866298585077), ('Chennai', 0.04187244947014487)]`

```sql
with c as (select city,count(*) n from fct_clicks join dim_restaurant using(restaurant_id) group by 1), i as (select city,sum(viewable_impressions) v from fct_impressions join dim_campaign using(campaign_id) join dim_restaurant using(restaurant_id) group by 1) select city,n/v from c join i using(city) order by 2 desc limit 3
```

## Q8

Result: `[('Pizza', 0.05955689072474653), ('Street Food', 0.05737566256907635), ('Chinese', 0.053128768591719146)]`

```sql
select cuisine,count(distinct a.click_id)/count(distinct c.click_id) r from fct_clicks c join dim_restaurant using(restaurant_id) left join fct_attribution a using(click_id) group by 1 order by 2 desc limit 3
```

## Q9

Result: `[(True, 573.5547135147549, 182889), (False, 573.9162357669718, 224917)]`

```sql
select restaurant_id in (select restaurant_id from dim_campaign) boosted, avg(gmv_inr), count(*) from fct_orders where status='delivered' and order_ts::date>=case when city in ('Bengaluru','Hyderabad','Pune','Chennai') then date '2026-06-01' else date '2026-07-27' end group by 1
```

## Q10

Result: `[(21, 1498844.0, 1895020.0, -0.2090616457873795)]`

```sql
with w as (select week,sum(gmv_inr) g from fct_orders where city='Kolkata' and status='delivered' group by 1), x as (select *,g/lag(g) over(order by week)-1 ch, lag(g) over(order by week) prev from w) select week,g,prev,ch from x order by g limit 1
```

## Q11

Result: `[('delivered', 0.9446261092328819), ('payment_failed', 0.015887971327754068), ('cancelled', 0.03948591943936399)]`

```sql
select status,count(*)/sum(count(*)) over() from fct_orders group by 1
```

## Q12

Result: `[('RCHE093', 'Che Street Food Kitchen 93', 40783.67)]`

```sql
select restaurant_id,name,sum(cost_inr) s from fct_clicks join dim_restaurant using(restaurant_id) group by all order by s desc limit 1
```

## Q13

Result: `[(0.19256198697271593,)]`

```sql
with s as (select restaurant_id,sum(cost_inr) s from fct_clicks group by 1), r as (select *,row_number() over(order by s desc) n,count(*) over() t from s) select sum(s) filter(n<=ceil(t*0.1))/sum(s) from r
```

## Q14

Result: `[(17249386.0, 17364122.0, 0.006651599077207804)]`

```sql
select sum(gmv_inr) filter(week=20), sum(gmv_inr) filter(week=21), sum(gmv_inr) filter(week=21)/sum(gmv_inr) filter(week=20)-1 from fct_orders where status='delivered'
```

## Q15

Result: `[(34483,)]`

```sql
select count(distinct customer_id) from fct_attribution
```