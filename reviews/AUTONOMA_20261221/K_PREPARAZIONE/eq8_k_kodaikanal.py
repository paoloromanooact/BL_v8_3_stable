#!/usr/bin/env python3
"""Proposta K, test 3 (eq. 21) sui tilt NOAA di Kodaikanal 1906–1987, con T dalle aree emisferiche.
Prototipo da rivedere: audit, selftest e dryrun; fit osservativo subordinato a protocollo congelato e revisione reciproca.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
import pandas as pd

BL=Path('/home/gianluca/BL_v8_3_stable')
CAT=Path('/storage/shared/gianluca/KODAIKANAL')
sys.path.insert(0,str(BL/'scripts'))
import eq8_c_long as CL
import eq8_h5_tilt_catalogues as H5

JD0, PERIOD=CL.H.JD0,CL.H.PERIOD
ORIGIN=int(np.floor((pd.Timestamp('1906-01-01').to_julian_date()-JD0)/PERIOD))
BLOCK,GUARD,JOY_MIN=12,3,10
SEED,DRY_SEED=44_400_000,90_440_210
N_BOOT=2000
PROTOCOL=BL/'docs/PROTOCOL_EQ8_K_KODAIKANAL.md'
OUT=BL/'results/EQ8_K_KODAIKANAL'
RECEIPT=OUT/'FREEZE_K.json'
RUN_RECEIPT=OUT/'RUN_RECEIPT_K.json'
GATE=BL/'reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_inputs():
    seen=set()
    for line in (CAT/'SHA256.txt').read_text().splitlines():
        digest,name=line.split(maxsplit=1); name=name.strip(); p=CAT/name
        if not p.is_file() or sha(p)!=digest: raise ValueError(f'Kodaikanal: impronta diversa {name}')
        if name in seen: raise ValueError('duplicate SHA manifest entry')
        seen.add(name)
    files=sorted((CAT/'Kodaikanal_Tilt').glob('*/gsptk*.dat'))
    if len(seen)!=165 or len(files)!=82 or {int(p.parent.name) for p in files}!=set(range(1906,1988)):
        raise ValueError('unexpected catalogue inventory')
    receipt=BL/'results/EQ8_C_LONG/FREEZE_C_LONG.json'
    old=json.loads(receipt.read_text())['sha256']
    for p in [BL/'scripts/eq8_c_long.py',BL/'scripts/eq8_h6_areas.py',BL/'scripts/eq8_e_power.py',BL/'scripts/eq8_hmi_r1.py',CL.H.AREAS]:
        if old.get(str(p))!=sha(p): raise ValueError(f'input differs from C long freeze {p}')
    h5_receipt=BL/'results/EQ8_HMI/H5_TILT_CATALOGUES/FREEZE_H5.json'
    if json.loads(h5_receipt.read_text())['sha256'].get('scripts/eq8_h5_tilt_catalogues.py')!=sha(BL/'scripts/eq8_h5_tilt_catalogues.py'):
        raise ValueError('H5 script differs from freeze')
    return {'catalogue_files_verified':len(seen),'group_files':len(files),'catalogue_manifest_sha256':sha(CAT/'SHA256.txt'),
            'area_sha256':sha(CL.H.AREAS),'c_long_freeze_sha256':sha(receipt),
            'h5_code_sha256':sha(BL/'scripts/eq8_h5_tilt_catalogues.py')}


def parse_triplet(lines,yr,record,include_tilt):
    s,l,m=lines
    if [len(s),len(l),len(m)]!=[38,63,64] or m[0]!=' ': raise ValueError('bad fixed width')
    month,day,y2,hour,minute,nl,nf,n1,n2=[int(s[j:j+2]) for j in range(0,18,2)]
    epoch1,epoch2=float(s[18:28]),float(s[28:38])
    v=[float(l[j:j+7]) if j!=49 or include_tilt else np.nan for j in range(0,63,7)]
    rot,drift,lat,lon,lon2,a1,a2,tilt,sep_change=v
    x=[float(m[j:j+7]) for j in range(1,57,7)]
    lon_l,lon_f,lat_l,lat_f,area_l,area_f,lon_l2,lon_f2=x
    row=dict(file_year=yr,record=record,header_year=1900+y2,header_month=month,header_day=day,
             hour=hour,minute=minute,n_leading=nl,n_following=nf,n1=n1,n2=n2,epoch1=epoch1,epoch2=epoch2,
             latitude=lat,cmd=lon,cmd2=lon2,area=a1,area2=a2,lon_l=lon_l,lon_f=lon_f,lat_l=lat_l,lat_f=lat_f,
             area_l=area_l,area_f=area_f,rotation=rot)
    if include_tilt: row['alpha']=tilt
    return row


def parse_catalogue(include_tilt=False):
    rows=[]
    for p in sorted((CAT/'Kodaikanal_Tilt').glob('*/gsptk*.dat')):
        yr=int(p.parent.name); lines=p.read_text().splitlines()
        if len(lines)%3: raise ValueError(f'incomplete group record in {p}')
        for i in range(0,len(lines),3):
            try: rows.append(parse_triplet(lines[i:i+3],yr,i//3+1,include_tilt))
            except ValueError as exc: raise ValueError(f'{p}:{i+1}: {exc}') from exc
    d=pd.DataFrame(rows)
    epoch=pd.Timestamp('1915-01-01')
    d['time']=epoch+pd.to_timedelta(d.epoch1,unit='D')
    d['time2']=epoch+pd.to_timedelta(d.epoch2,unit='D')
    d['header_date']=pd.to_datetime(dict(year=d.header_year,month=d.header_month,day=d.header_day),errors='coerce')
    d['date_offset']=(d.time.dt.normalize()-d.header_date).dt.days
    d['hemisphere']=np.where(d.latitude>0,'N',np.where(d.latitude<0,'S',''))
    for col,name in [('time','cr'),('time2','cr2')]:
        jd=d[col].map(pd.Timestamp.to_julian_date).to_numpy()
        d[name]=np.floor((jd-JD0)/PERIOD).astype(int)
    d['header_cr']=np.floor((d.header_date.map(pd.Timestamp.to_julian_date).to_numpy()+.5-JD0)/PERIOD).astype(int)
    # Geometric distance and expected Joy convention. Used only for audit and pre-fit quality filters.
    dx=(d.lon_l-d.lon_f)*np.cos(np.deg2rad(d.latitude)); dy=d.lat_f-d.lat_l
    d['sep']=np.hypot(dx,dy)
    with np.errstate(divide='ignore',invalid='ignore'):
        d['alpha_geometry']=np.sign(d.latitude)*np.rad2deg(np.arctan(dy/dx))
    return d


def base_quality(d):
    return ((d.n1>=2)&(d.n_leading>0)&(d.n_following>0)&(d.area>0)&(d.area_l>0)&(d.area_f>0)&
            (d.hemisphere!='')&d.latitude.abs().le(90)&d.cmd.abs().le(90)&d.sep.gt(0)&
            d.date_offset.abs().le(1)&d.time.dt.year.between(1906,1987)&
            (d.epoch2-d.epoch1).between(.5,1.5))


def predictors():
    frame=CL.area_frame(); mins=CL.minima(frame); out=[]
    for h in 'NS':
        d=frame[(frame.hemisphere==h)&frame.valid].copy()
        starts=np.array(mins[h]['cr']); numbers=np.array(mins[h]['cycle']); inds=np.searchsorted(starts,d.cr,side='right')-1
        valid=inds>=0; d=d.loc[valid].copy(); d['cycle']=numbers[inds[valid]]
        d['crosses_minimum']=np.any((starts[None,:]>d.cr.to_numpy()[:,None]-3)&(starts[None,:]<=d.cr.to_numpy()[:,None]+3),axis=1)
        d['amplitude']=d['T']; d['rate']=d.Tdot_per_day
        d['sign']=np.where(d.cycle%2==0,1.,-1.)
        out.append(d[['cr','hemisphere','cycle','amplitude','rate','sign','crosses_minimum']])
    return pd.concat(out,ignore_index=True),mins


def join(d,pred,header=False):
    d=d.loc[base_quality(d)].copy()
    if header: d['cr']=d.header_cr
    # Group day 1 and day 2 are a pair, not a separately identified group. No artificial track reconstruction.
    return d.merge(pred,on=['cr','hemisphere'],how='inner',validate='m:1')


def select(d,cmd=15,sep_min=0,include_minima=False):
    keep=d.cmd.abs().le(cmd)&d.sep.gt(sep_min)
    if not include_minima: keep&=~d.crosses_minimum
    return d.loc[keep].reset_index(drop=True)


def metadata():
    audit=verify_inputs(); raw=parse_catalogue(include_tilt=True); pred,mins=predictors(); merged=join(raw,pred)
    m=base_quality(raw); geom=m&np.isfinite(raw.alpha_geometry)&(raw.alpha_geometry.abs()>1)&(raw.alpha.abs()>1)
    exact=raw.duplicated(['epoch1','latitude','cmd','area'],keep=False)
    main=select(merged); header_sample=select(join(raw,pred,header=True)); no_sign_error=geom&(np.sign(raw.alpha_geometry)==np.sign(raw.alpha))
    # Audit only: catalogue quality and convention, no tilt-activity correlation, coefficient or fit.
    audit.update(records=len(raw),n1_multiple=int((raw.n1>=2).sum()),n_both_parts=int(((raw.n_leading>0)&(raw.n_following>0)).sum()),
                 header_date_offsets={str(k):int(v) for k,v in raw.date_offset.value_counts(dropna=False).items()},
                 year_mismatch=int((raw.file_year!=raw.time.dt.year).sum()),
                 header_cr_different=int((raw.cr!=raw.header_cr).sum()),header_primary_records=len(header_sample),
                 n_part_counts_not_summing=int(((raw.n_leading+raw.n_following!=raw.n1)&(raw.n1>=2)).sum()),
                 duplicate_exact_keys_rows=int(exact.sum()),base_quality=int(m.sum()),
                 n_tilt_outside_90=int((raw.alpha.abs()>90).sum()),
                 n_undefined_single_spot_nonzero=int(((raw.n1<2)&raw.alpha.ne(0)).sum()),
                 geometry_sign_comparison=dict(n=int(geom.sum()),same_sign=int(no_sign_error.sum())),
                 geometry_sign_by_decade={str(n):{'n':int(geom[g.index].sum()),'same':int(no_sign_error[g.index].sum())} for n,g in raw.groupby(raw.file_year//10*10)},
                 joined=len(merged),primary_records=len(main),primary_cells=int(main.groupby(['cr','hemisphere']).ngroups),
                 primary_cr_span=[int(main.cr.min()),int(main.cr.max())],
                 primary_blocks=int(((main.cr-ORIGIN)//BLOCK).nunique()),origin=ORIGIN,
                 per_cycle_hemisphere={f'{c}{h}':{'records':len(g),'CR':int(g.cr.nunique())} for (c,h),g in main.groupby(['cycle','hemisphere'])},
                 sensitivity_counts={str(c):len(select(merged,cmd=c)) for c in (10,15,30,60)},
                 min_sep_2_5deg=len(select(merged,sep_min=2.5)),include_minima=len(select(merged,include_minima=True)),
                 area_minima=mins)
    return audit


def predictors_for_test(d,mode):
    amp,rate,sign=d.amplitude.to_numpy(),d.rate.to_numpy(),d.sign.to_numpy()
    if mode=='signed': return sign*amp,sign*rate
    if mode=='magnitudes': return amp,abs(rate)
    if mode=='H5': return amp,sign*rate
    raise ValueError(mode)


def weights(d,mode):
    if mode=='equal_cell':
        n=d.groupby(['cr','hemisphere']).cr.transform('size').to_numpy(float)
        w=1/n
    elif mode=='area': w=d.area.to_numpy(float)
    elif mode=='equal_record': w=np.ones(len(d))
    else: raise ValueError(mode)
    return w/w.mean()


def fit_blocks(d,mode='signed',weight='equal_cell',block=BLOCK,only=None):
    """H5 statistics with generalized cycle/hemi indicators. Joy slope and regression refitted outside each block."""
    if only is not None: d=d[d.hemisphere==only].reset_index(drop=True)
    if d.empty: return []
    cr=d.cr.to_numpy(); blk=(cr-ORIGIN)//block
    groups=(d.cycle.astype(str)+d.hemisphere).to_numpy(); groups_unique=np.unique(groups)
    C=np.column_stack([groups==g for g in groups_unique]).astype(float)
    x=np.sin(np.deg2rad(d.latitude.abs().to_numpy())); alpha=d.alpha.to_numpy(); w=weights(d,weight)
    if not np.isfinite(alpha).all(): raise ValueError('non-finite tilt in fit')
    T,chi=predictors_for_test(d,mode)
    # scale the columns once for numerical stability; constant scaling cannot change SSE of WLS.
    T=T/max(np.std(T),1e-12); chi=chi/max(np.std(chi),1e-12)
    tables=[]
    for b in np.unique(blk):
        test=blk==b; k0=ORIGIN+block*b; k1=k0+block-1
        train=(cr<k0-GUARD)|(cr>k1+GUARD)
        residual=np.full(len(d),np.nan); supported=[]
        for j,g in enumerate(groups_unique):
            ii=(groups==g); fit=ii&train
            if fit.sum()>=JOY_MIN and np.dot(x[fit],x[fit])>0:
                slope=np.dot(x[fit],alpha[fit])/np.dot(x[fit],x[fit])
                residual[ii]=alpha[ii]-slope*x[ii]; supported.append(j)
        ok=np.isfinite(residual); train&=ok; ev=test&ok
        row=dict(block=int(b),lo_cr=int(k0),hi_cr=int(k1),n=int(ev.sum()),n_excluded_uncovered_group=int((test&~ok).sum()))
        if not ev.any() or not train.any(): tables.append(dict(row,n=0,skipped=True,reason='coverage')); continue
        design={name:np.column_stack([C[:,supported],*v]) for name,v in [('T',[T]),('chi',[chi]),('T_chi',[T,chi])]}
        if any(np.linalg.matrix_rank(X[train])<X.shape[1] for X in design.values()):
            tables.append(dict(row,n=0,skipped=True,reason='rank',n_excluded_rank=int(ev.sum()))); continue
        for name,X in design.items():
            beta=H5.wls(X[train],residual[train],w[train]); row[name]=float(np.sum(w[ev]*(residual[ev]-X[ev]@beta)**2))
        tables.append(row)
    return tables


def test_model(d,**kwargs):
    seed=kwargs.pop('seed',SEED)
    blocks=fit_blocks(d,**kwargs)
    g=H5.gains(blocks,np.random.default_rng(seed),N_BOOT)
    g['n_excluded_rank']=sum(v.get('n_excluded_rank',0) for v in blocks)
    return g,blocks


def selftest():
    # Fixed-width synthetic triplet (negative latitude and negative CMD).
    l1=''.join(f'{v:2d}' for v in [1,1,50,3,12,2,3,5,4])+f'{12784.1:10.4f}{12785.1:10.4f}'
    l2=''.join(f'{v:7.3f}' for v in [14.,0.,-15.,-10.,3.,5.,4.,12.5,0.])
    l3=' '+''.join(f'{v:7.3f}' for v in [-9.,-11.,-14.,-16.,2.,3.,4.,2.])+f'{0.:7.2f}'
    r=parse_triplet([l1,l2,l3],1950,1,True)
    assert r['alpha']==12.5 and r['latitude']==-15 and r['cmd']==-10 and r['epoch1']==12784.1
    assert 'alpha' not in parse_triplet([l1,l2[:49]+'xxxxxxx'+l2[56:],l3],1950,1,False)
    # Synthetic tilt records; no real catalogue values needed for validation of regression.
    rng=np.random.default_rng(90510022); n=960
    cr=np.repeat(np.arange(ORIGIN,ORIGIN+120),8); h=np.tile(np.repeat(['N','S'],4),120)
    c=14+(cr>=ORIGIN+60).astype(int); sg=np.where(c%2==0,1.,-1.)
    T=2+np.sin((cr-ORIGIN)/5); rate=.01*np.cos((cr-ORIGIN)/5)
    lat=np.where(h=='N',1.,-1.)*rng.uniform(5,35,n)
    d=pd.DataFrame(dict(cr=cr,hemisphere=h,cycle=c,sign=sg,amplitude=T,rate=rate,latitude=lat,area=rng.uniform(1,30,n)))
    joy=25*np.sin(np.deg2rad(abs(lat)))
    for kind in ('T','chi'):
        signal=sg*T if kind=='T' else sg*rate/0.01
        d['alpha']=joy+15*signal+rng.normal(0,2,n)
        g,b=test_model(d,seed=90510023)
        assert (g['G3']<0 if kind=='T' else g['G3']>0),g
        assert g['n_scored']==n and g['n_excluded_rank']==0
    # Equal weight per CR/hemisphere, even after extra records in one cell.
    d2=pd.concat([d,d.iloc[:4]],ignore_index=True); summed=pd.Series(weights(d2,'equal_cell')).groupby([d2.cr,d2.hemisphere]).sum()
    assert np.allclose(summed,summed.iloc[0])
    return {'synthetic_fixed_width_parser':True,'synthetic_G3_sign_correct':True,'cell_weight_check':True,'blocks':len(b)}


def dryrun():
    verify_inputs(); d=parse_catalogue(include_tilt=False); assert 'alpha' not in d
    pred,_=predictors(); rng=np.random.default_rng(DRY_SEED)
    d['alpha']=25*np.sin(np.deg2rad(d.latitude.abs()))+rng.normal(0,18,len(d))
    g,blocks,joy=analyse(d,pred,seed_base=DRY_SEED+1000)
    return {'status':'tilt sintetici; campo alpha osservato non interpretato','records':len(d),'test':g,'block_rows':len(blocks),'joy_rows':len(joy)}


def inputs():
    paths=[PROTOCOL,Path(__file__).resolve(),CAT/'SHA256.txt',CAT/'PROVENIENZA.md',
           BL/'results/EQ8_C_LONG/FREEZE_C_LONG.json',BL/'scripts/eq8_c_long.py',BL/'scripts/eq8_h6_areas.py',
           BL/'scripts/eq8_e_power.py',BL/'scripts/eq8_hmi_r1.py',BL/'scripts/eq8_h5_tilt_catalogues.py',BL/'results/EQ8_HMI/H5_TILT_CATALOGUES/FREEZE_H5.json',
           BL/'scripts/eq8_h1_h7_reversal_quadrature.py',BL/'scripts/eq8_h2_cumulative_source.py',CL.H.AREAS]
    return {str(p):sha(p) for p in paths}


def require_canonical():
    if Path(__file__).resolve()!=BL/'scripts/eq8_k_kodaikanal.py' or not PROTOCOL.is_file():
        raise SystemExit('K: prototipo; occorrono codice canonico e protocollo approvato')
    if not GATE.is_file(): raise SystemExit('K: C lungo non chiuso')


def freeze(approval):
    require_canonical(); verify_inputs()
    if not approval.strip(): raise SystemExit('K: approvazione scritta mancante')
    if '44_400_000' not in (BL/'docs/SEED_REGISTRY.md').read_text():
        raise SystemExit('K: intervallo dei semi non registrato')
    OUT.mkdir(parents=True,exist_ok=True)
    record=dict(stage='EQ8_K_KODAIKANAL',approval=approval,seed=SEED,sha256=inputs())
    with RECEIPT.open('x') as f: json.dump(record,f,indent=2,ensure_ascii=False)
    return {'frozen':str(RECEIPT),'sha256':sha(RECEIPT)}


def verify_receipt():
    require_canonical(); verify_inputs()
    r=json.loads(RECEIPT.read_text())
    if r.get('stage')!='EQ8_K_KODAIKANAL' or r.get('sha256')!=inputs() or not r.get('approval','').strip():
        raise SystemExit('K: ricevuta alterata o input cambiati')


def joy_table(d,weight):
    x=np.sin(np.deg2rad(d.latitude.abs().to_numpy())); a=d.alpha.to_numpy(); w=weights(d,weight); out=[]
    for (cycle,hem),ids in d.groupby(['cycle','hemisphere']).indices.items():
        if len(ids)<JOY_MIN: continue
        out.append(dict(cycle=int(cycle),hemisphere=hem,n=len(ids),
                        slope=float(np.dot(x[ids],a[ids])/np.dot(x[ids],x[ids])),
                        slope_weighted=float(np.sum(w[ids]*x[ids]*a[ids])/np.sum(w[ids]*x[ids]**2))))
    return out


def analyse(raw,pred,seed_base=SEED):
    joined=join(raw,pred); header=join(raw,pred,header=True)
    configs=[
        ('primary',{},{}),('north',{},dict(only='N')),('south',{},dict(only='S')),
        ('magnitudes',{},dict(mode='magnitudes')),('H5_convention',{},dict(mode='H5')),
        ('cmd10',dict(cmd=10),{}),('cmd30',dict(cmd=30),{}),('cmd60',dict(cmd=60),{}),
        ('separation25',dict(sep_min=2.5),{}),('equal_record',{},dict(weight='equal_record')),
        ('area_record',{},dict(weight='area')),('include_minima',dict(include_minima=True),{}),
        ('block24',{},dict(block=24)),('header_calendar',{},{}),('omit_cycle22',{},{}),
    ]
    summaries={}; blockrows=[]; joyrows=[]
    for i,(name,selection,fitargs) in enumerate(configs):
        d=select(header if name=='header_calendar' else joined,**selection)
        if name=='omit_cycle22': d=d[d.cycle!=22].reset_index(drop=True)
        if 'only' in fitargs: d=d[d.hemisphere==fitargs['only']].reset_index(drop=True)
        g,b=test_model(d,seed=seed_base+100*i,**fitargs)
        summaries[name]=dict(records=len(d),cells=d.groupby(['cr','hemisphere']).ngroups,
                             **g,reading_G3=H5.reading(g['G3_ci']),reading_G3p=H5.reading(g['G3p_ci'],False))
        blockrows.extend(dict(config=name,**row) for row in b)
        joyrows.extend(dict(config=name,**row) for row in joy_table(d,fitargs.get('weight','equal_cell')))
    return summaries,pd.DataFrame(blockrows),pd.DataFrame(joyrows)


def run():
    verify_receipt()
    with (OUT/'RUN_STARTED').open('x') as f: f.write(pd.Timestamp.now(tz='Europe/Rome').isoformat()+'\n')
    raw=parse_catalogue(include_tilt=True); pred,_=predictors()
    if raw.alpha.abs().gt(90).any(): raise ValueError('tilt fuori intervallo documentato')
    summary,blocks,joy=analyse(raw,pred)
    products=['K_SUMMARY.json','K_BLOCKS.csv','K_JOY.csv']
    record=dict(primary='primary',status='post hoc descrittivo; intervalli di blocco a fit fissati; nessuna polarità; nessuna stima di tau',
                results=summary)
    (OUT/products[0]).write_text(json.dumps(record,indent=2,ensure_ascii=False,allow_nan=False,default=lambda x:x.item())+'\n')
    blocks.to_csv(OUT/products[1],index=False); joy.to_csv(OUT/products[2],index=False)
    with RUN_RECEIPT.open('x') as f: json.dump(dict(freeze_receipt_sha256=sha(RECEIPT),products={p:sha(OUT/p) for p in products}),f,indent=2)
    return {'completed':str(OUT),'primary':summary['primary']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('stage',choices=['audit','selftest','dryrun','freeze','run']); p.add_argument('--approval',default=''); p.add_argument('--out',type=Path); args=p.parse_args()
    result={'audit':metadata,'selftest':selftest,'dryrun':dryrun,'freeze':lambda:freeze(args.approval),'run':run}[args.stage]()
    s=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False); print(s)
    if args.out is not None: args.out.write_text(s+'\n')
