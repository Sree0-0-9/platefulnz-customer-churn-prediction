"""A new fictional panel. No access to the historical academic dataset is needed."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from report import sql, publish, view, row, card

HERE=Path(__file__).resolve().parent
MONTHS='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def simulate():
    rng=np.random.default_rng(118)
    orders=[]
    for i in range(2400):
        start=int(rng.integers(1,13))
        propensity=rng.beta(3,2)
        for p in range(start,13):
            if p>start and rng.random()>.67+.30*propensity:
                break
            if p>start and rng.random()<.13:
                continue
            for _ in range(1+rng.binomial(3,propensity*.62)):
                orders.append((len(orders),i,p,int(rng.integers(3900,11400))))
    return pd.DataFrame(orders,columns=['order_id','customer','period','cents'])


def main():
    orders=simulate()
    customers,cohorts=sql(HERE,payments=orders,extra='SELECT * FROM retention ORDER BY joined,age')
    assert len(customers)==2400 and orders.order_id.is_unique and customers.frequency.sum()==len(orders)
    assert round(customers.monetary.sum()*100)==orders.cents.sum()
    assert len(cohorts)==78 and (cohorts.active<=cohorts.starters).all()
    assert (cohorts.query('age==0').active==cohorts.query('age==0').starters).all()
    assert (cohorts.joined+cohorts.age<=12).all()
    cols=['recency','frequency','monetary']
    x=StandardScaler().fit_transform(np.log1p(customers[cols]))
    runs={}
    for k in range(3,7):
        km=KMeans(n_clusters=k,n_init=15,random_state=15).fit(x)
        runs[k]=(silhouette_score(x,km.labels_,sample_size=1200,random_state=77),km.labels_)
    best=max(runs,key=lambda k:runs[k][0])
    customers['cluster']=runs[best][1]
    grouped=customers.groupby('cluster').agg(customers=('customer','size'),gap=('recency','mean'),
              orders=('frequency','mean'),spend=('monetary','mean'),revenue=('monetary','sum'),
              tenure=('joined',lambda c:13-c.mean())).sort_values('spend',ascending=False).reset_index(drop=True)
    grouped['segment']=[f'Group {i+1}' for i in grouped.index]
    grouped['action']=np.select([grouped.gap>=3,grouped.orders>=6,grouped.tenure<=3],
        ['Test win back','Reward loyalty','Support onboarding'], default='Encourage repeat')
    assert grouped.customers.sum()==2400
    views=[view('Segments','Average spend per customer by behaviour group',
        [row(r.segment,r.spend,'$') for r in grouped.itertuples()],
        [card('Customers','2,400'),card('Orders',f'{len(orders):,}'),card('Groups',best),card('Silhouette',f'{runs[best][0]:.3f}')],
        f"Group 1 accounts for {grouped.iloc[0].revenue/grouped.revenue.sum():.1%} of revenue. Compare customer tenure before interpreting higher spend as stronger loyalty.",
        ['Group','Buyers','Gap (mo)','Orders','Tenure (mo)','Next step'],
        [[r.segment,r.customers,f'{r.gap:.1f}',f'{r.orders:.1f}',f'{r.tenure:.1f}',r.action] for r in grouped.itertuples()],
        'Gap is months since last purchase. Orders and tenure are per buyer. Suggested actions are hypotheses, not measured campaign effects.')]
    cohorts['retention']=cohorts.active/cohorts.starters
    cohorts['cohort']=cohorts.joined.apply(lambda j:f'{j:02d} {MONTHS[j-1]}')
    cohorts['month']=cohorts.age.apply(lambda a:f'M{a:02d}')
    for n in [1,3,6]:
        d=cohorts[cohorts.age==n]
        rate=d.active.sum()/d.starters.sum()
        views.append(view(f'Month {n}',f'Buyers returning {n} '+('month' if n==1 else 'months')+' after first order',
            [row(MONTHS[r.joined-1],r.retention*100,'%') for r in d.itertuples()],
            [card('Eligible cohorts',len(d)),card('First buyers',f'{d.starters.sum():,}'),
             card('Returned',f'{d.active.sum():,}'),card('Retention',f'{rate:.1%}')],
            f'{d.active.sum():,} buyers placed at least one order in month {n}. Only cohorts old enough to reach this month enter the denominator.',
            ['First order','Starters','Returned','Retention'],[[r.cohort,r.starters,r.active,f'{r.retention:.1%}'] for r in d.itertuples()],
            'A buyer can skip a month and return later. This is repeat purchasing, not uninterrupted subscription survival.'))
    publish(HERE,views,cohorts,{'segments':grouped,'cluster_selection':pd.DataFrame(
        [{'k':k,'silhouette':v[0]} for k,v in runs.items()])},views[2]['cards'][-1][1]+' at month 3',
        'Which customers return after their first box?',
        'Compare mature cohorts first. Use recency, frequency and spend to choose a retention test, not to claim a campaign worked.',
        ['New synthetic purchase panel for January to December. It neither uses nor reproduces the private academic records. The original churn model predicts an outcome. This extension describes repeat purchases.',
         'SQL groups customers by first paid month. For each age divide distinct returning buyers by original buyers. Missing future cells stay unobserved. The combined rate is weighted by eligible starting counts.',
         f'At December close transform each RFM feature with log(1+x), standardise, then run K-Means with 15 initialisations. The best sampled silhouette among 3 to 6 groups favoured {best}. Group numbers rank mean spend, not risk.',
         'Do not use December segments to predict earlier retention. Spending and frequency both depend on tenure. Compare similar tenure groups and randomise a targeted intervention before making claims.'],
        'cohort','month',['retention','active','starters','inactive'])


if __name__=='__main__':
    main()
