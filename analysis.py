import duckdb,numpy as np,pandas as pd,itertools,json
from scipy import stats
db=duckdb.connect('tomato.duckdb',read_only=True); q=lambda s:db.execute(s).df()
E=['Bengaluru','Chennai','Hyderabad','Pune']
p=q("select city,week,sum(gmv_inr) gmv,count(*) orders from fct_orders where status='delivered' group by all")
cities=sorted(p.city.unique())
def did(df,col,pre,post,treat,drop=()):
    d=df[~df.set_index(['city','week']).index.isin(drop)]
    l=d.assign(y=np.log(d[col]))
    diff=l[l.week.isin(post)].groupby('city').y.mean()-l[l.week.isin(pre)].groupby('city').y.mean()
    def est(T): return diff[list(T)].mean()-diff.drop(list(T)).mean()
    b=est(treat); n1,n0=len(treat),len(diff)-len(treat)
    a,c=diff[treat],diff.drop(treat)
    se=np.sqrt(((n1-1)*a.var()+(n0-1)*c.var())/(n1+n0-2)*(1/n1+1/n0)); h=stats.t.ppf(.975,n1+n0-2)*se
    perm=np.mean([abs(est(T))>=abs(b)-1e-12 for T in itertools.combinations(diff.index,n1)])
    return b,b-h,b+h,perm
spend=q("select sum(cost_inr) s,0 from fct_clicks join dim_restaurant using(restaurant_id) where city in ('Bengaluru','Chennai','Hyderabad','Pune') and week between 9 and 16").s[0]
att=q("select sum(gmv_inr) g from fct_attribution join fct_clicks using(click_id) join dim_restaurant r on r.restaurant_id=fct_clicks.restaurant_id where city in ('Bengaluru','Chennai','Hyderabad','Pune') and week between 9 and 16").g[0]
act=p[p.city.isin(E)&p.week.between(9,16)][['gmv','orders']].sum()
print('spend',spend,'naiveROAS',att/spend)
for col in ['gmv','orders']:
    b,lo,hi,pp=did(p,col,range(1,9),range(9,17),E)
    inc=lambda x:act[col]*(1-np.exp(-x))
    print(col,'effect %.4f CI %.4f %.4f perm p %.3f'%(b,lo,hi,pp),'incremental',[inc(x) for x in (b,lo,hi)])
    if col=='gmv': print('iROAS',[inc(x)/spend for x in (b,lo,hi)])
    print(' placebo(fake launch wk5)',did(p,col,range(1,5),range(5,9),E))
    print(' wave2 late vs early',did(p,col,range(9,17),range(17,27),[c for c in cities if c not in E],drop=[('Kolkata',21)]))
    for c in E: print(' leave out',c,did(p[p.city!=c],col,range(1,9),range(9,17),[x for x in E if x!=c])[0])
l=p.assign(y=np.log(p.gmv),t=p.city.isin(E)); g=l.groupby(['week','t']).y.mean().unstack(); gap=g[True]-g[False]; ev=gap-gap.loc[1:8].mean()
print('event',ev.loc[1:16].round(3).to_dict()); print('pretrend slope,p',stats.linregress(range(1,9),gap.loc[1:8]))
# triple difference: adopters vs non-adopters, launched vs not-yet-launched cities
r=q("""select city,restaurant_id in (select restaurant_id from dim_campaign) ad, week>=9 post, sum(gmv_inr)/8 g from fct_orders where status='delivered' and week<=16 group by all""")
w=r.pivot_table(index=['city','ad'],columns='post',values='g'); w=np.log(w[True]/w[False]).unstack()
d=w[True]-w[False]; print('adopter-nonadopter by city',d.round(4).to_dict()); print('DDD',d[E].mean()-d.drop(E).mean(),stats.ttest_ind(d[E],d.drop(E)))
print(q("""with a as (select a.*,exists(select 1 from fct_orders o where o.customer_id=a.customer_id and o.restaurant_id=a.restaurant_id and o.status='delivered' and o.order_ts<c.click_ts) rep from fct_attribution a join fct_clicks c using(click_id)) select rep,count(*) n,avg(gmv_inr) aov from a group by 1"""))
