# Data dictionary (tables built by models/star.sql)
| Table | Grain (key) | Columns |
|---|---|---|
| dim_restaurant | restaurant_id | name, city, cuisine, rating, avg_item_price (INR), onboarded_at |
| dim_campaign | campaign_id | restaurant_id, start_date, end_date, cpc_bid_inr, daily_budget_inr, objective |
| dim_city_day | date, city | rain_mm, is_festival, festival_name |
| fct_orders | order_id | restaurant_id, customer_id, order_ts (IST), platform, app_version, payment_method, gmv_inr (items value), status, city, week |
| fct_clicks | click_id | restaurant_id, customer_id, campaign_id, click_ts, cost_inr, platform, week |
| fct_impressions | campaign_id, date | impressions, viewable_impressions |
| fct_sessions | city, date, platform, app_version | sessions, week |
| fct_attribution | order_id | click_id, restaurant_id, customer_id, gmv_inr |
