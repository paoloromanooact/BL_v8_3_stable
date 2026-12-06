"""Draw the pre-specified metadata-only P1 cadence feasibility sample."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

out = Path(__file__).parent
pilot = Path('/tmp/bl_tilt_due_controlli_20261205')
run = Path('/tmp/bl_tilt_fase_20261204/RUN_20261204')
spec = importlib.util.spec_from_file_location('tilt_archived', run / 'tilt_within_harp_local.py')
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
from sharpbl import download_records as dr

h = design.harp_table()
in_pilot = set(pd.read_csv(pilot / 'PILOTA_SELEZIONE.csv', usecols=['HARPNUM']).HARPNUM)
h = h[~h.family_id.isin(design.holdout_families(h)) & ~h.index.isin(in_pilot)]
peak = design.flux_max_time(h.index)
cols = ['HARPNUM','T_REC','QUALITY','LON_FWT','USFLUX']
rows = []
for path in sorted((design.ROOT / 'data/sharp/metadata').glob('sharp_meta_*.csv')):
    m = pd.read_csv(path, usecols=cols)
    rows.append(m[m.HARPNUM.isin(h.index) & m.QUALITY.isin([0,128]) &
                  m.LON_FWT.abs().le(40) & m.USFLUX.gt(0) &
                  m.T_REC.str.slice(11,19).isin(['00:00:00','12:00:00'])])
data = pd.concat(rows, ignore_index=True).drop_duplicates(['HARPNUM','T_REC'])
data['peak'] = data.HARPNUM.map(peak)
data = data[data.peak.notna()].copy()
data['phase'] = np.where(data.T_REC > data.peak, 'after', 'before')
data['daily'] = data.T_REC.str.slice(11,19).eq('12:00:00')
data['log_flux'] = np.log10(data.USFLUX)

def support(d):
    v = d.groupby(['HARPNUM','phase']).log_flux.agg(['size','min','max']).unstack()
    v = v[v['size'].fillna(0).min(axis=1).ge(2)]
    return (v['max'].min(axis=1) - v['min'].max(axis=1)).clip(lower=0)

half = support(data)
daily = support(data[data.daily])
frame = half.rename('support_12h').to_frame()
frame['support_24h'] = daily.reindex(frame.index)
frame['daily_paired'] = frame.support_24h.notna()
frame['gain'] = frame.support_12h - frame.support_24h.fillna(0)
rng = np.random.default_rng(3652026)
chosen = []
for paired, sub in frame.groupby('daily_paired'):
    rank = sub.reset_index().sort_values(['gain','HARPNUM']).reset_index(drop=True)
    for i, ids in enumerate(np.array_split(np.arange(len(rank)), 3), 1):
        chosen.append(rank.iloc[np.sort(rng.choice(ids, 8, replace=False))].assign(
            gain_band=i, n_population=len(ids), inclusion_weight=len(ids)/8))
sample = pd.concat(chosen, ignore_index=True)
assert sample.HARPNUM.nunique()==48 and not sample.HARPNUM.isin(in_pilot).any()
records = data.merge(sample, on='HARPNUM').sort_values(['daily_paired','gain_band','HARPNUM','T_REC'])
saved = pd.read_csv(run / 'risultati/EPOCHS.csv', usecols=['HARPNUM','T_REC'])
archive = set(zip(saved.HARPNUM, saved.T_REC))
bases = [design.FITS_D, *(design.ROOT/'data/sharp'/s for s in ('fits','fits_p3')), pilot/'maps']
def local(harp, epoch):
    stem = dr.file_stem(harp, epoch)
    return any(all((dr.record_dir(base, epoch)/f'{stem}.{suffix}').is_file()
                   for suffix in ('Br.fits','bitmap.fits','keys.json')) for base in bases)
records['available'] = [(hp,t) in archive or local(hp,t) for hp,t in zip(records.HARPNUM, records.T_REC)]
sample.to_csv(out/'REGIONI.csv',index=False)
records.to_csv(out/'EPOCHE.csv',index=False)
records.loc[~records.available,['HARPNUM','T_REC']].to_csv(out/'MAPPE_MANCANTI.csv',index=False)
summary=dict(population=len(frame), selected=len(sample), epochs=len(records), missing=int((~records.available).sum()),
             strata=sample[['daily_paired','gain_band','n_population','inclusion_weight']].drop_duplicates().to_dict('records'),
             design_sha256=design.sha(out/'DISEGNO.md'), selection_sha256=design.sha(out/'REGIONI.csv'))
assert sum(x['n_population'] for x in summary['strata'])==len(frame)
(out/'CENSIMENTO.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
