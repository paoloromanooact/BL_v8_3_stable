from pathlib import Path
import hashlib, json
import numpy as np
import pandas as pd

root=Path('/home/gianluca/BL_v8_3_stable')
mwo=Path('/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots')
out=root/'results/EQ8_SSN/S3_YIELD'
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
f=json.loads((out/'FREEZE_S3.json').read_text()); run=json.loads((out/'RUN_RECEIPT_S3.json').read_text())
assert all(sha(root/p)==v for p,v in f['sha256'].items())
assert sha(out/'FREEZE_S3.json')==run['freeze_receipt_sha256']
assert all(sha(out/p)==v for p,v in run['products'].items())
res=json.loads((out/'S3_RESULTS.json').read_text()); cells=pd.read_csv(out/'YIELD2_CELLS.csv')
raw=pd.read_csv(mwo/'data/external/SILSO_HEMI/SN_d_hem_V2.0.csv',sep=';',header=None)
dates=pd.to_datetime(dict(year=raw[0],month=raw[1],day=raw[2]))
origin=dates.iloc[0].to_julian_date(); jd=dates.map(pd.Timestamp.to_julian_date).to_numpy()
assert np.array_equal(jd,origin+np.arange(len(jd)))
series=pd.read_csv(root/'results/EQ8_SSN/S1_MONTHLY/S1_SERIES.csv')
for h,i in [('N',5),('S',6)]:
    arr=raw[i].to_numpy(float)
    s=series[series.channel==h]; x=np.sqrt(s.ssn.where(s.definitive==1).to_numpy())
    a=np.full(len(x),np.nan); v=a.copy()
    for k in range(3,len(x)-3):
        y=x[k-3:k+4]
        if np.isfinite(y).all():
            c=np.polynomial.polynomial.polyfit(np.arange(-3,4)*365.2425/12,y,2)
            a[k],v[k]=abs(c[0]),c[1]
    for row in cells[cells.hemisphere==h].itertuples():
        lo=2398140.2270+27.2752316*(row.k-3)-origin
        hi=2398140.2270+27.2752316*(row.k+4)-origin
        il=int(np.floor(lo)); ir=int(np.floor(hi))
        assert np.all(arr[il:ir+1]>=0)
        I=(il+1-lo)*arr[il]+arr[il+1:ir].sum()+(hi-ir)*arr[ir]
        assert np.isclose(I,row.ssn_integral,rtol=1e-10)
        date=pd.to_datetime(2398140.2270+27.2752316*(row.k+.5)-2440587.5,unit='D',origin='unix')
        start=pd.Timestamp(date.year,1,1)
        t=date.year+(date-start)/(pd.Timestamp(date.year+1,1,1)-start)
        assert np.isclose(row.T,np.interp(t,s.year,a),atol=1e-9)
        assert np.isclose(row.abs_rate,abs(np.interp(t,s.year,v)),atol=1e-10)
        assert bool(row.excluded_primary)==(I/(7*27.2752316)<5)
for name,source in [('C','results/EQ8_HMI/C_TEST5/YIELD_CELLS.csv'),('CE','results/EQ8_C_EXTENDED/YIELD_CELLS_PRIMARY.csv')]:
    old=pd.read_csv(root/source).rename(columns={'lag_cr':'lag','phi_sum_mx':'phi_flux_mx','T':'T_mag','abs_rate':'abs_rate_mag'})
    cur=cells[cells.design==name].reset_index(drop=True)
    assert len(old)==len(cur)
    for col in ['k','hemisphere','cycle','lag']:
        assert np.array_equal(old[col],cur[col])
    for col in ['phi_flux_mx','T_mag','abs_rate_mag','d0_g','d1_g']:
        assert np.allclose(old[col],cur[col],rtol=1e-10,atol=1e-12)
    dD=np.where(cur.cycle%2==0,1,-1)*(cur.d1_g-cur.d0_g)
    assert np.allclose(cur.dD_g,dD,atol=1e-12)
    assert np.allclose(cur.yp1,dD/cur.phi_flux_mx*1e22,atol=1e-12)
    assert np.allclose(cur.yp,dD/cur.ssn_integral*1000,atol=1e-12)

def close(a,b):
    assert np.allclose(a,b,rtol=2e-8,atol=1e-10), (a,b)

def matrices(d,Tcol='T',Rcol='abs_rate',weights='ssn_integral'):
    w=d[weights].to_numpy() if weights else np.ones(len(d)); w=w/w.mean(); sw=np.sqrt(w)
    group=pd.get_dummies(d.cycle.astype(str)+d.hemisphere,dtype=float).to_numpy()
    X=np.column_stack([group,d[Tcol],d[Tcol]**2]); X5=np.column_stack([X,d[Rcol]])
    # Frisch-Waugh-Lovell: orthogonalize the rate against M0 for all simulated gamma values.
    q=d[Rcol].to_numpy()*sw
    q=q-(X*sw[:,None])@np.linalg.lstsq(X*sw[:,None],q,rcond=None)[0]
    g=q*sw/(q@q)
    return w,sw,X,X5,g

def regression(X,sw,y):
    return X@np.linalg.lstsq(X*sw[:,None],y*sw,rcond=None)[0]

def wilson(k,n):
    z=1.959964; p=k/n; den=1+z*z/n; centre=p+z*z/(2*n); half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [(centre-half)/den,(centre+half)/den]

def bootstrap(d,w,X5,seed):
    rng=np.random.default_rng(seed); k=d.k.to_numpy(); span=k.max()-k.min()+1
    table={cr:np.flatnonzero(k==cr) for cr in range(k.min(),k.max()+1)}
    means=[]; gam=[]; flux=[]; y=d.yp.to_numpy(); ratio=(d.phi_flux_mx/d.ssn_integral).to_numpy()
    for _ in range(2000):
        starts=[rng.choice(np.arange(k.min(),k.max()-24)) for i in range((span+25)//26)]
        crs=np.concatenate([np.arange(s,s+26) for s in starts])[:span]
        idx=np.concatenate([table[c] for c in crs]); sw=np.sqrt(w[idx]); xx=X5[idx]*sw[:,None]
        # least squares (unpivoted SVD), retaining the rate coefficient even if a group is absent.
        bb=np.linalg.lstsq(xx,np.column_stack([y[idx],ratio[idx]])*sw[:,None],rcond=None)[0]
        gam.append(bb[-1,0]); flux.append(bb[-1,1]); means.append(np.average(y[idx],weights=w[idx]))
    return [np.percentile(v,[2.5,97.5]) for v in (means,gam,flux)]

def verdict(arr,t):
    lower=(arr[:,0]<t[1])&(arr[:,1]<t[2]); higher=(arr[:,0]>t[0])&~lower
    return np.array([lower.sum(),higher.sum(),len(arr)-lower.sum()-higher.sum()])

for ai,(name,pred,excl) in enumerate((n,p,e) for n in ('C','CE') for p in ('ssn','magnetic') for e in (True,False)):
    key=f'{name}_{pred}_{"esclusione" if excl else "tutte"}'; rr=res[key]
    dd={l:cells[(cells.design==name)&(cells.lag==l)&(~cells.excluded_primary if excl else True)].copy() for l in (13,26)}
    if pred=='magnetic':
        for d in dd.values(): d['T']=d.T_mag; d['abs_rate']=d.abs_rate_mag
    lo=min(d.k.min() for d in dd.values()); hi=max(d.k.max() for d in dd.values()); span=hi-lo+1
    ds={}
    for lag,d in dd.items():
        assert len(d)==rr['n_cells'][str(lag)]
        w,sw,X,X5,g=matrices(d); y=d.yp.to_numpy(); mu=regression(X,sw,y)
        obs=float(g@y); close(obs,rr['descriptive'][f'gamma_{lag}'])
        close(matrices(d,weights=None)[-1]@y,rr['descriptive'][f'gamma_{lag}_equal_weights'])
        close(g@d.yp1.to_numpy(),rr['descriptive'][f'gamma1_{lag}_same_weights'])
        close(matrices(d,weights='phi_flux_mx')[-1]@d.yp1.to_numpy(),rr['descriptive'][f'gamma1_{lag}_flux_weight'])
        I=d.ssn_integral.to_numpy(); phi=d.phi_flux_mx.to_numpy(); num=d.dD_g.to_numpy(); grp=d.cycle.astype(str)+d.hemisphere
        means=[mu]
        for v in [I,phi]:
            temp=pd.DataFrame({'y':num,'v':v,'g':grp.to_numpy()}).groupby('g').sum()
            means.append((grp.map(temp.y/temp.v).to_numpy()*v/I)*1000)
        _,swm,Xm,*_=matrices(d,Tcol='T_mag',Rcol='abs_rate_mag',weights='phi_flux_mx')
        means.append(regression(Xm,swm,d.yp1.to_numpy())*phi/1e22/I*1000)
        ds[lag]=dict(d=d,w=w,X5=X5,g=g,y=y,means=means,cr=d.k.to_numpy()-lo)
    d=dd[13]; w=ds[13]['w']; ybar=np.average(d.yp,weights=w); sd=d.abs_rate.std(ddof=1)
    close(ybar,rr['descriptive']['weighted_mean_yield_13'])
    ci=bootstrap(d,w,ds[13]['X5'],44390000+ai)
    for c,k in zip(ci,['weighted_mean_yield_13_ci','gamma_13_ci','flux_per_ssn_gamma_ci']): close(c,rr['descriptive'][k])
    close(ds[13]['g']@(d.phi_flux_mx/d.ssn_integral),rr['descriptive']['flux_per_ssn_gamma'])
    if ci[0][0]>0: close(ds[13]['g']@d.yp*sd/ybar,rr['descriptive']['gamma_star_13'])
    base=44300000+10000*ai
    def replicate(offset,n,kind,truth=0):
        m=np.stack([np.convolve(np.random.default_rng(base+offset+r).standard_normal(span+25),np.ones(26)/np.sqrt(26),'valid') for r in range(n)])
        vals=[]
        for lag in (13,26):
            u=ds[lag]; mu=u['means'][kind]; g=u['g']; y=u['y']; rate=u['d'].abs_rate.to_numpy()
            vals.append((g@mu)+(m[:,u['cr']]@((y-mu)*g))+(truth*ybar/sd)*(g@rate))
        return np.column_stack(vals)
    cal=replicate(0,1000,0); highs=np.quantile(cal[:,0],.975,method='higher'); sort=np.sort(cal,axis=0)
    joints=np.array([np.sum((cal[:,0]<a)&(cal[:,1]<b)) for a,b in sort]); found=np.flatnonzero(joints==25)
    close(highs,rr['thresholds']['c13_plus'])
    if not len(found):
        assert not rr['thresholds']['ok']; print(key,'calibrazione fallita confermata'); continue
    ind=int(found[0]); t=[highs,*sort[ind]]; assert rr['thresholds']['ok'] and rr['thresholds']['index']==ind
    close(t[1:], [rr['thresholds']['c13_minus'],rr['thresholds']['c26_minus']])
    counts=[]
    for j in range(4):
        c=verdict(replicate(1000*(j+1),1000,j),t); stored=rr['verification'][f'V{j}'];
        assert c[0]==stored['minore'] and c[1]==stored['maggiore'] and c[:2].sum()==stored['directional']
        assert stored['ok']==(c[:2].sum()<=62); close(wilson(c[:2].sum(),1000),stored['wilson']); counts.append(int(c[:2].sum()))
    p20=None; off=5000
    if ci[0][0]>0:
        powers=[(-.1,400),(-.2,400),(-.3,400),(-.5,400)] if name=='C' else [(-.2,1000),(-.1,400),(-.3,400),(-.5,400)]
        for truth,n in powers:
            count=verdict(replicate(off,n,0,truth),t); off+=n
            saved=rr['power'][f'{truth:+.2f}']
            for k,c in zip(['resa minore associata a |Ṫ|','resa maggiore associata a |Ṫ|','indeciso'],count):
                assert saved[k]['count']==c; close(saved[k]['wilson'],wilson(c,n))
            if truth==-.2:p20=count[0]/n
    if max(counts)>62: assert rr['reading'].startswith('non decidibile per mancata calibrazione')
    print(key,'celle',len(dd[13]),len(dd[26]),'verifiche',counts,'potenza -20%',p20,'gamma13',round(rr['descriptive']['gamma_13'],6),rr['reading'])
print('RICONTEGGIO S3 CONFERMO',len(f['sha256']),'input',len(run['products']),'prodotti',len(cells),'celle; 8 analisi')
