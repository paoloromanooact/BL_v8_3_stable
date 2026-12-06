"""Measure P1 and estimate design-weighted feasibility of the 12-hour cadence."""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

out = Path(__file__).parent
root = Path('/home/gianluca/BL_v8_3_stable')
run = Path('/tmp/bl_tilt_fase_20261204/RUN_20261204/risultati')
pilot = Path('/tmp/bl_tilt_due_controlli_20261205')
sys.path.insert(0, str(root / 'python'))
from sharpbl import download_records as dr, geometry, measure
from sharpbl.cycle_boundary import load_boundary

def hashfile(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()

census = json.loads((out/'CENSIMENTO.json').read_text())
assert census['design_sha256'] == hashfile(out/'DISEGNO.md')
assert census['selection_sha256'] == hashfile(out/'REGIONI.csv')
sample = pd.read_csv(out/'REGIONI.csv')
epochs = pd.read_csv(out/'EPOCHE.csv')
archive_columns = ['status','valid_bl','npos','nneg','phi_mx','lat_mean_deg']
archive = pd.read_csv(run/'EPOCHS.csv', usecols=['HARPNUM','T_REC',*archive_columns])
saved = archive.set_index(['HARPNUM','T_REC']).to_dict('index')
bases = [root/'data/sharp'/d for d in ('fits_daily','fits','fits_p3')] + [pilot/'maps',out/'maps']

def get_paths(h,t):
    stem = dr.file_stem(h,t)
    for base in bases:
        p = [dr.record_dir(base,t)/f'{stem}.{suffix}' for suffix in ('Br.fits','bitmap.fits','keys.json')]
        if all(x.is_file() for x in p):
            return p
    return None

@lru_cache(maxsize=1)
def boundary():
    return load_boundary()

records, manifest = [], []
for e in epochs.itertuples():
    key = (e.HARPNUM,e.T_REC)
    record = saved.get(key)
    source = 'archived'
    if record is None:
        files = get_paths(*key)
        if files is None:
            record, source = {'status':'missing'}, 'missing'
        else:
            source = str(files[0].parent)
            manifest.append((*key, source, *(hashfile(f) for f in files)))
            try:
                br, header = geometry.read_sharp(files[0])
                bm, _ = geometry.read_sharp(files[1])
                v = measure.measure_v84(br, bm, header, boundary=boundary())
                record = {'status':'ok', **{k:v[k] for k in archive_columns if k!='status'}}
            except (OSError,ValueError,KeyError) as exc:
                record = {'status':f'error:{type(exc).__name__}'}
    records.append({'source':source, **record})
epochs = pd.concat([epochs,pd.DataFrame(records,index=epochs.index)],axis=1)
epochs['valid_p1'] = (epochs.status.eq('ok') & epochs.valid_bl.eq(1) & epochs.npos.ge(20)
                     & epochs.nneg.ge(20) & epochs.phi_mx.gt(0))
epochs.to_csv(out/'FLUSSI_P1.csv',index=False)
pd.DataFrame(manifest,columns=['HARPNUM','T_REC','source_dir','Br_sha256','bitmap_sha256','keys_sha256']).to_csv(
    out/'MAPPE_SHA256.csv',index=False)
if epochs.status.eq('missing').any():
    raise SystemExit('Esistono epoche mancanti. Le misure disponibili sono archiviate, senza stima della resa.')

def support(v):
    v = v[v.valid_p1].assign(log_p1=lambda d: np.log10(d.phi_mx))
    by = v.groupby(['HARPNUM','phase']).log_p1.agg(['size','min','max']).unstack()
    by = by[by['size'].fillna(0).min(axis=1).ge(2)]
    overlap = (by['max'].min(axis=1)-by['min'].max(axis=1)).clip(lower=0)
    return pd.DataFrame(dict(overlap=overlap,
                             range_before=by['max']['before']-by['min']['before'],
                             range_after=by['max']['after']-by['min']['after']))

by24, by12 = support(epochs[epochs.daily]), support(epochs)
d = sample.set_index('HARPNUM').join(by24.add_suffix('_24h')).join(by12.add_suffix('_12h'))
for label in ('24h','12h'):
    a = d[f'overlap_{label}']
    d[f'paired_{label}'] = a.notna()
    d[f'common_{label}'] = a.ge(.10)
assert (d.common_12h >= d.common_24h).all()
d['gain_common'] = d.common_12h.astype(int) - d.common_24h.astype(int)
d.to_csv(out/'SUPPORTO_P1.csv')

groups = list(d.groupby(['daily_paired','gain_band']))
total = sum(int(g.n_population.iloc[0]) for _,g in groups)
assert total==census['population'] and all(len(g)==8 for _,g in groups)
def survey(col):
    prop = variance = 0.
    for _,g in groups:
        n, pop = len(g), int(g.n_population.iloc[0])
        x = g[col].astype(float)
        w = pop/total
        prop += w*x.mean()
        variance += w*w*(1-n/pop)*x.var(ddof=1)/n
    halfwidth = 1.96*np.sqrt(variance)
    return dict(observed=int(d[col].sum()), estimate=float(prop),
                ci95_approx=[float(max(0,prop-halfwidth)),float(min(1,prop+halfwidth))])

def extrapolated_precision(data, keep):
    """Project full-basin OLS design and within-region AR variance by strata."""
    v = data[data.valid_p1 & data.HARPNUM.isin(keep)].copy().reset_index(drop=True)
    s = np.sin(np.deg2rad(v.groupby('HARPNUM').lat_mean_deg.transform(lambda x:x.abs().mean())))
    v['x_pre'] = s * np.log10(v.phi_mx) * v.phase.eq('before')
    v['x_post'] = s * np.log10(v.phi_mx) * v.phase.eq('after')
    v['lon2'] = v.LON_FWT**2
    cols = ['x_pre','x_post','LON_FWT','lon2']
    x = (v[cols]-v.groupby(['HARPNUM','phase'])[cols].transform('mean')).to_numpy()
    day = pd.to_datetime(v.T_REC.str.replace('_TAI','',regex=False), format='%Y.%m.%d_%H:%M:%S')
    day = (day-day.min()).dt.total_seconds().to_numpy()/86400
    weights = v.inclusion_weight.to_numpy()
    bread = x.T@(x*weights[:,None])
    if np.linalg.matrix_rank(bread)<4:
        return None
    contrast = np.linalg.solve(bread, np.sin(np.deg2rad(16))*np.array([-1.,1.,0.,0.]))
    scores = x@contrast
    noise = json.loads((run/'RESULT.json').read_text())['noise']
    sds = {}
    for rho in [0., noise['rho'], .8]:
        variance = sum(weights[ix[0]]*(scores[ix]@(rho**np.abs(day[ix,None]-day[None,ix]))@scores[ix])
                       for ix in v.groupby('HARPNUM').indices.values())
        se = noise['sigma_w']*np.sqrt(variance)
        sds[str(rho)] = dict(se_deg=float(se), power_for_4_deg=float(norm.sf(1.96-4/se)+norm.cdf(-1.96-4/se)))
    return sds

summary = dict(epochs=len(epochs), valid_epochs=int(epochs.valid_p1.sum()),
               epoch_state=epochs.status.value_counts().to_dict(), sample_regions=len(d),
               basin_excluding_pilot=total,
               counts={k:survey(k) for k in ('paired_24h','paired_12h','common_24h','common_12h','gain_common')},
               strata=[dict(daily_paired=bool(k[0]), gain_band=int(k[1]), n=len(v),
                             common_24h=int(v.common_24h.sum()), common_12h=int(v.common_12h.sum()))
                       for k,v in groups],
               precision_projection_24h=extrapolated_precision(epochs[epochs.daily],d.index[d.paired_24h]),
               precision_projection_12h=dict(
                   all_paired=extrapolated_precision(epochs,d.index[d.paired_12h]),
                   support_ge_010=extrapolated_precision(epochs,d.index[d.common_12h])),
               selection_sha256=census['selection_sha256'], design_sha256=census['design_sha256'])
(out/'RISULTATO.json').write_text(json.dumps(summary,indent=2,default=float)+'\n')
print(json.dumps(summary,indent=2,default=float))
