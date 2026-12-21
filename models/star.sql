create or replace table dim_restaurant as select * from read_csv_auto('data/restaurants.csv');
create or replace table dim_campaign as select * from read_csv_auto('data/campaigns.csv');
create or replace table dim_city_day as select * from read_csv_auto('data/calendar.csv');
create or replace table fct_sessions as select *, (date-date '2026-04-06')//7+1 as week from read_csv_auto('data/sessions.csv');
create or replace table fct_impressions as select * from read_csv_auto('data/ad_impressions.csv');
create or replace table fct_clicks as select *, (click_ts::date-date '2026-04-06')//7+1 as week from read_csv_auto('data/ad_clicks.csv');
-- one row per order_id; city comes from the restaurant, which removes aliases
create or replace table fct_orders as
with d as (select order_id, any_value(restaurant_id) restaurant_id, max(customer_id) customer_id, any_value(order_ts) order_ts,
  any_value(platform) platform, any_value(app_version) app_version, any_value(payment_method) payment_method,
  any_value(items_value_inr) gmv_inr, any_value(status) status
  from read_csv_auto('data/orders.csv') group by order_id)
select d.*, r.city, (order_ts::date-date '2026-04-06')//7+1 as week from d join dim_restaurant r using(restaurant_id);
-- last click by the same customer on the same restaurant, within 24 hours
create or replace table fct_attribution as
select o.order_id, c.click_id, o.restaurant_id, o.customer_id, o.gmv_inr
from (select * from fct_orders where status='delivered') o
asof join fct_clicks c on o.customer_id=c.customer_id and o.restaurant_id=c.restaurant_id and o.order_ts>=c.click_ts
where o.order_ts <= c.click_ts + interval 24 hour;
