from pathlib import Path
import hashlib, json
import numpy as np
import pandas as pd

root = Path('/home/gianluca/BL_v8_3_stable')
mwo = Path('/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots')
out = root/'results/EQ8_SSN/S1_MONTHLY'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
f = json.loads((out/'FREEZE_S1.json').read_text())
r = json.loads((out/'RUN_RECEIPT_S1.json').read_text())
assert all(sha(root/p) == s for p,s in f['sha256'].items())
assert r['freeze_receipt_sha256'] == sha(out/'FREEZE_S1.json')
assert all(sha(out/p) == s for p,s in r['products'].items())
mon = pd.read_csv(mwo/'data/external/SILSO_HEMI/SN_m_hem_V2.0.csv', sep=';', header=None)
idx = pd.to_datetime(dict(year=mon[0],month=mon[1],day=1))
mon = mon.set_index(idx)
months = pd.date_range('1992-01-01','2026-09-01',freq='MS')
assert mon.loc[months].shape[0] == 417
mon = mon.loc[months]
minima = pd.read_csv(mwo/'results/sindy/external_checks/S34_minima/MINIMI_SILSO.csv')
starts = dict(zip(minima.cycle,pd.to_datetime(dict(year=minima.year,month=minima.month,day=1))))
cycle = np.array([max(c for c,t in starts.items() if t<=m) for m in months])
sign = np.where(cycle%2==0,1,-1)
centres=months+pd.to_timedelta(months.days_in_month/2,unit='D')
def decimal(t):
    start = pd.Timestamp(t.year,1,1)
    return t.year + (t-start)/(pd.Timestamp(t.year+1,1,1)-start)
years=np.array([decimal(t) for t in centres])
series=pd.read_csv(out/'S1_SERIES.csv')
phase=pd.read_csv(out/'S1_PHASES.csv')
q=pd.read_csv(out/'S1_QUADRATURE.csv').query("variant=='primary'")
revs=pd.read_csv(out/'S1_REVERSALS.csv').query("variant=='primary'")
assert len(series)==1251 and len(q)==15 and len(phase)==288
assert np.max(np.abs(mon[4]+mon[5]-mon[3]))<1e-10
assert (mon[12]==0).sum()==3
assert (mon[12]==1).sum()==414
rawh=pd.read_csv(root/'results/EQ8_HMI/C_TEST5/POLAR_MOMENT_BY_CR.csv').pivot(index='cr',columns='hemisphere',values='D_g')
comp=pd.read_csv(mwo/'results/calibration/HEMISPHERIC_SERIES_BY_CR.csv',usecols=['cr','a_N_1e22Mx','a_N_source','a_S_1e22Mx','a_S_source']).set_index('cr')
rawc=pd.DataFrame({h:comp[f'a_{h}_1e22Mx'].where(comp[f'a_{h}_source'].isin(['composite','interpolated'])) for h in 'NS'})
results=[]
for h,col in [('tot',3),('N',4),('S',5)]:
    ssn=mon[col].where(mon[12]==1).to_numpy(float)
    raw=sign*np.sqrt(ssn)
    T=np.full(417,np.nan); rate=T.copy(); root13=T.copy(); crosses=np.zeros(417,bool)
    for i in range(3,414):
        crosses[i]=len(set(cycle[i-3:i+4]))>1
        v=raw[i-3:i+4]
        if crosses[i] or not np.isfinite(v).all(): continue
        p=np.polynomial.polynomial.polyfit(np.arange(-3,4)*365.2425/12,v,2)
        T[i],rate[i]=p[:2]
    for i in range(6,411):
        v=np.sqrt(ssn[i-6:i+7])
        if np.isfinite(v).all(): root13[i]=(sum(v[1:-1])+(v[0]+v[-1])/2)/12
    d=series[series.channel==h].reset_index(drop=True)
    assert np.array_equal(d.cycle,cycle) and np.array_equal(d.sign,sign)
    assert np.array_equal(d.crosses_minimum,crosses)
    assert np.allclose(d.T_raw,raw,equal_nan=True,atol=1e-12)
    assert np.allclose(d.T_SG7,T,equal_nan=True,atol=1e-12)
    assert np.allclose(d.Tdot_SG7_per_day,rate,equal_nan=True,atol=1e-12)
    assert np.allclose(d.root13,root13,equal_nan=True,atol=1e-12)
    for tau in [.25,.5,1,2,3,5]:
        assert np.allclose(d[f'chi_tau_{tau:g}yr'],rate*365.25*tau,equal_nan=True,atol=1e-12)
    labs=[]
    for i,c in enumerate(cycle):
        peak=np.nanargmax(np.where(cycle==c,root13,np.nan))
        distance=lambda m: abs((m.year-months[i].year)*12 + m.month-months[i].month)
        if any(distance(starts[k])<=12 for k in (c,c+1) if k in starts): label='minimo'
        elif abs(i-peak)<=12: label='massimo'
        else: label='salita' if i<peak else 'declino'
        labs.append(label)
    assert np.array_equal(d.phase,labs)
    for p in phase[phase.channel==h].itertuples():
        take=(cycle==p.cycle)&(np.array(labs)==p.phase)&np.isfinite(T)&np.isfinite(rate)
        ok=take&(sign*T>=1)
        assert p.n_months==sum(take) and p.n_rho_excluded==sum(take&~ok)
        if take.any():
            assert np.isclose(p.median_abs_T,np.median(abs(T[take])))
            assert np.isclose(p.median_abs_Tdot_per_year,np.median(abs(rate[take])*365.25))
            assert np.isclose(p.median_abs_chi,np.median(abs(rate[take])*365.25*p.tau_yr))
        if ok.any():
            rho=(p.tau_yr*365.25*rate[ok]/T[ok])**2
            assert np.isclose(p.median_rho,np.median(rho)) and np.isclose(p.frac_rho_ge_1,np.mean(rho>=1))
    for source,rawp,beg,end,jd0,period,offset in [('HMI',rawh,'2010-05-01','2026-10-01',2398140.2270,27.2752316,.5),('H1',rawc,'1992-01-01','2010-05-01',2398167.329,27.2753,-.5)]:
        rawp=rawp.reindex(np.arange(rawp.index.min(),rawp.index.max()+1))
        vals=(rawp.N+rawp.S)/2 if h=='tot' else rawp[h]
        sm=vals.rolling(13,center=True,min_periods=10).mean()
        crdates=pd.to_datetime(jd0+period*(sm.index.to_numpy()+offset)-2440587.5,unit='D',origin='unix')
        valid=(crdates>=pd.Timestamp(beg))&(crdates<pd.Timestamp(end))
        sm=sm.where(valid)
        ks=sm.dropna().index.to_numpy(); y=sm.dropna().to_numpy()
        ts=np.array([decimal(t) for t in crdates[sm.notna()]])
        dip=np.full(417,np.nan)
        for i,t in enumerate(years):
            j=np.searchsorted(ts,t,side='right')
            if 0<j<len(ks) and ks[j]-ks[j-1]<=3:
                dip[i]=np.interp(t,ts[j-1:j+1],y[j-1:j+1])
        tmask=(centres>=pd.Timestamp(beg))&(centres<pd.Timestamp(end))
        tt=np.where(tmask,T,np.nan)
        correlations=[]
        for lag in range(-120,121):
            a=pd.Series(tt); b=pd.Series(dip).shift(-lag); ok=a.notna()&b.notna()
            if ok.sum()>=100: correlations.append((float(a[ok].corr(b[ok])),lag,int(ok.sum())))
        best=max(correlations)
        rows=q[(q.source==source)&(q.channel==h)]
        assert set(rows.L_star)=={best[1]} and set(rows.n_pairs)=={best[2]}
        assert np.allclose(rows.r_star,best[0],atol=1e-9)
        assert set(rows.L_valid_min)=={min(v[1] for v in correlations)} and set(rows.L_valid_max)=={max(v[1] for v in correlations)}
        for row in rows.itertuples():
            cand=np.where((cycle==row.cycle)&tmask,root13,np.nan)
            peak=np.nanargmax(cand)
            assert row.t_max_month==months[peak].strftime('%Y-%m')
            rr=revs[(revs.source==source)&(revs.channel==h)&(revs.cycle==row.cycle)].iloc[0]
            v=sm.loc[rr.window_lo:rr.window_hi]*(1 if row.cycle%2==0 else -1)
            successes=[]
            prev=None
            for k,value in v.dropna().items():
                if prev is not None and prev[1]<=0<value:
                    after=v.loc[k:k+12]
                    if len(after)==13 and after.notna().sum()>=12 and (after.dropna()>0).all() and k-prev[0]<=3:
                        crossing=prev[0]-prev[1]*(k-prev[0])/(value-prev[1])
                        successes.append(crossing)
                prev=(k,value)
            if row.reversal_status=='ok':
                assert successes and np.isclose(successes[0],rr.t_r_cr,atol=1e-9)
                rev_date=pd.to_datetime(jd0+period*(successes[0]+offset)-2440587.5,unit='D',origin='unix')
                dq=decimal(rev_date)-years[peak]
                assert abs(dq-row.dq_yr)<1e-8
                assert row.reading==('approssimativamente in quadratura' if abs(dq)<=2.75 and not row.t_max_edge else 'non in quadratura secondo la regola fissata')
                results.append((source,h,row.cycle,round(dq,4)))
            elif row.reversal_status=='invertita prima della copertura':
                assert v.iloc[:13].notna().sum()>=12 and (v.iloc[:13].dropna()>0).all()
            else: assert not successes
        print(source,h,'L*',best[1],'r*',round(best[0],6),'n=',best[2])
    print(h,'validi',np.isfinite(T).sum(),'finestre al minimo',crosses.sum(),'max errori',float(np.nanmax(abs(d.T_SG7-T))),float(np.nanmax(abs(d.Tdot_SG7_per_day-rate))))
print('RICONTEGGIO S1 CONFERMO',len(f['sha256']),'input',len(r['products']),'prodotti',len(results),'inversioni',results,'288 righe di fase')
