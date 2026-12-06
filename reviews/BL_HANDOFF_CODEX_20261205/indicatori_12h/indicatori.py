"""Evaluate metadata-based predictors of P1 support and within-phase span."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

out = Path(__file__).parent
sample = out.parent / 'campione_12h'
meta = pd.read_csv(sample/'EPOCHE.csv')
p1 = pd.read_csv(sample/'SUPPORTO_P1.csv').set_index('HARPNUM')
assert p1.index.is_unique and len(p1)==48 and set(p1.index)==set(meta.HARPNUM)
meta['abs_lon'] = meta.LON_FWT.abs()
by=meta.groupby(['HARPNUM','phase']).agg(
    flux_min=('log_flux','min'), flux_max=('log_flux','max'),
    lat_disk=('abs_lon','median'), n=('T_REC','size')).unstack()
assert by['n'].min(axis=1).ge(2).all()
d=pd.DataFrame(index=by.index)
d['overlap_usflux']=(by['flux_max'].min(axis=1)-by['flux_min'].max(axis=1)).clip(lower=0)
d['min_span_usflux']=(by['flux_max']-by['flux_min']).min(axis=1)
d['min_visits']=by['n'].min(axis=1)
d['disk_balance']=-(by['lat_disk']['before']-by['lat_disk']['after']).abs()
columns=['daily_paired','gain_band','inclusion_weight','overlap_12h','range_before_12h','range_after_12h','support_12h']
d=d.join(p1[columns])
assert np.allclose(d.overlap_usflux,d.support_12h)
d['common_P1']=d.overlap_12h.ge(.10)
d['common_and_span_P1']=d.common_P1 & d.range_before_12h.ge(.20) & d.range_after_12h.ge(.20)
assert d.common_P1.sum()==20

score_cols=['overlap_usflux','min_span_usflux','min_visits','disk_balance']
targets=['common_P1','common_and_span_P1']
strata=list(d.reset_index().groupby(['daily_paired','gain_band']).indices.values())
assert len(strata)==6 and all(len(i)==8 for i in strata)
rng=np.random.default_rng(3652027)
draws=[np.concatenate([rng.choice(i,len(i),replace=True) for i in strata]) for _ in range(2000)]

def auc(score,y,w):
    yes,no=np.flatnonzero(y),np.flatnonzero(~y)
    if not len(yes) or not len(no):
        return np.nan
    diff=score[yes,None]-score[None,no]
    p=w[yes,None]*w[None,no]
    return np.average((diff>0)+.5*(diff==0),weights=p)

def selection_summary(frame, selected, response):
    y=frame[response]
    w=frame.inclusion_weight
    numerator=w[selected & y].sum()
    return dict(n_selected=int(selected.sum()),n_success=int((selected & y).sum()),
                weighted_fraction_selected=float(w[selected].sum()/w.sum()),
                weighted_yield=float(numerator/w[selected].sum()) if selected.any() else None,
                weighted_fraction_of_successes=float(numerator/w[y].sum()) if y.any() else None)

outcome={}
w=d.inclusion_weight.to_numpy()
for target in targets:
    response=d[target].to_numpy()
    each={}
    for col in score_cols:
        x=d[col].to_numpy()
        point=auc(x,response,w)
        bs=np.array([auc(x[i],response[i],w[i]) for i in draws])
        cutoff=d[col].quantile(.75)
        each[col]=dict(auc=float(point), auc_ci95=np.nanquantile(bs,[.025,.975]).tolist(),cutoff=float(cutoff),
                       upper_quarter=selection_summary(d,d[col].ge(cutoff),target))
    rules={'overlap_ge_010':d.overlap_usflux.ge(.10),
           'overlap_ge_010_and_min_span_ge_020':d.overlap_usflux.ge(.10)&d.min_span_usflux.ge(.20)}
    by_daily={}
    for k,g in d.groupby('daily_paired'):
        by_daily[str(bool(k))]=dict(
            n=len(g), baseline=selection_summary(g,pd.Series(True,index=g.index),target),
            **{name:selection_summary(g,selector.loc[g.index],target) for name,selector in rules.items()})
    outcome[target]=dict(n_success=int(response.sum()),weighted_yield=float(np.average(response,weights=w)),
                         scores=each,rules={k:selection_summary(d,v,target) for k,v in rules.items()},
                         by_daily=by_daily)
result=dict(n_regions=len(d), n_epochs=len(meta), outcomes=outcome,
            design_sha256=hashlib.sha256((out/'DISEGNO.md').read_bytes()).hexdigest())
d.to_csv(out/'INDICATORI_PER_HARP.csv')
(out/'RISULTATO.json').write_text(json.dumps(result,indent=2)+'\n')
for k,v in outcome.items():
    print(k,v['n_success'],v['weighted_yield'])
    for name,r in v['scores'].items():
        print(name,round(r['auc'],3),[round(a,3) for a in r['auc_ci95']], r['upper_quarter'])
    print('rules',v['rules'])
