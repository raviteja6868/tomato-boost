import duckdb
db=duckdb.connect('tomato.duckdb'); db.execute(open('models/star.sql').read())
tests={}
for t,k in [('dim_restaurant','restaurant_id'),('dim_campaign','campaign_id'),('fct_orders','order_id'),('fct_clicks','click_id'),('fct_attribution','order_id')]:
    tests[f'unique {t}.{k}']=f'select {k} from {t} group by 1 having count(*)>1'
    tests[f'not_null {t}.{k}']=f'select 1 from {t} where {k} is null'
for t,k,d in [('fct_orders','restaurant_id','dim_restaurant'),('fct_clicks','restaurant_id','dim_restaurant'),('fct_clicks','campaign_id','dim_campaign'),('fct_impressions','campaign_id','dim_campaign')]:
    tests[f'fk {t}.{k}']=f'select 1 from {t} anti join {d} using({k})'
tests['unique city_day']='select date,city from dim_city_day group by all having count(*)>1'
bad=0
for n,q in tests.items():
    c=db.execute(f'select count(*) from ({q})').fetchone()[0]; bad+=c>0; print('PASS' if c==0 else 'FAIL',n,c)
assert not bad
