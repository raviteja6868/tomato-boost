# Data issues and definitions
- orders.csv: 1,200 repeated order_id rows (1,195 exact copies; 5 differ only by a blank customer_id). Kept one per order_id, taking the non-null customer.
- City aliases (Bangalore, Bombay, Calcutta, New Delhi): city is taken from the restaurant.
- 368 clicks are dated 1-3 days before their campaign start. Kept in spend (charged); raise with billing.
- GMV: items value of delivered orders, before delivery fee and discount. Cancelled and failed excluded.
- Attribution: last Boost click, same customer and restaurant, within 24h, delivered. Click-to-order lags are dense up to 24h.
  ROAS by window: 1h 0.13, 6h 0.78, 24h 3.12, 72h 3.71, 7d 3.79.
- CTR: clicks / viewable impressions (3.52%); on served impressions 2.29%.
- Conversion rate: clicks with an attributed order / clicks.
- Week N: 7-day blocks from Monday 2026-04-06 (ISO week 21 shows no dip, so it is not the intended one).
- Active campaign: date between start_date and end_date inclusive.
- Incremental ROAS: DiD incremental GMV / Boost spend in the same cities and weeks.
