"""Select, inventory and measure an enriched sample for P1 flux feasibility."""
import argparse
import importlib.util
from functools import lru_cache
import json
from pathlib import Path

import numpy as np
import pandas as pd

out = Path(__file__).parent
run = Path('/tmp/bl_tilt_fase_20261204/RUN_20261204')
path = run / 'tilt_within_harp_local.py'
spec = importlib.util.spec_from_file_location('tilt_frozen_local', path)
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
from sharpbl import download_records as dr

selection_csv = out / 'PILOTA_SELEZIONE.csv'
pilota_maps = out / 'maps'
bases = [design.FITS_D, *(design.ROOT / 'data/sharp' / s for s in ('fits', 'fits_p3')), pilota_maps]

def select():
    h = design.harp_table()
    h = h[~h.family_id.isin(design.holdout_families(h))]
    peak = design.flux_max_time(h.index)
    cols = ['HARPNUM', 'T_REC', 'QUALITY', 'LON_FWT', 'USFLUX']
    records = []
    for path in sorted((design.ROOT / 'data/sharp/metadata').glob('sharp_meta_*.csv')):
        m = pd.read_csv(path, usecols=cols)
        records.append(m[m.HARPNUM.isin(h.index) & m.QUALITY.isin([0, 128])
                         & m.LON_FWT.abs().le(40) & m.USFLUX.gt(0)
                         & m.T_REC.str.slice(11, 19).isin(['00:00:00','12:00:00'])])
    d = pd.concat(records, ignore_index=True).drop_duplicates(['HARPNUM', 'T_REC'])
    d['peak'] = d.HARPNUM.map(peak)
    d = d[d.peak.notna()].copy()
    d['phase'] = np.where(d.T_REC > d.peak, 'after', 'before')
    d['daily'] = d.T_REC.str.slice(11, 19).eq('12:00:00')
    d['log_flux'] = np.log10(d.USFLUX)
    def overlap(e):
        v = e.groupby(['HARPNUM', 'phase']).log_flux.agg(['size', 'min', 'max']).unstack()
        v = v[v['size'].fillna(0).min(axis=1).ge(2)]
        return (v['max'].min(axis=1) - v['min'].max(axis=1)).clip(lower=0)
    half = overlap(d)
    daily = overlap(d[d.daily])
    ranks = half[half.gt(0)].rename('overlap_usflux_12h').to_frame()
    ranks['overlap_usflux_24h'] = daily.reindex(ranks.index)
    ranks['group'] = np.where(ranks.overlap_usflux_24h.notna(), 'already_paired', 'newly_paired')
    ranks['gain'] = ranks.overlap_usflux_12h - ranks.overlap_usflux_24h.fillna(0)
    chosen = ranks.reset_index().sort_values(['gain','HARPNUM'], ascending=[False, True]).groupby('group').head(12)
    assert chosen.groupby('group').size().eq(12).all() and len(chosen) == 24
    selected = d.merge(chosen, on='HARPNUM').sort_values(['group', 'HARPNUM', 'T_REC'])
    selected.to_csv(selection_csv, index=False)
    return selected

def map_paths(base, harp, epoch):
    folder, stem = dr.record_dir(base, epoch), dr.file_stem(harp, epoch)
    return [folder / f'{stem}.{suffix}' for suffix in ('Br.fits', 'bitmap.fits', 'keys.json')]

def available(harp, epoch):
    return next((base for base in bases if all(p.is_file() for p in map_paths(base, harp, epoch))), None)

def archived():
    e = pd.read_csv(run / 'risultati/EPOCHS.csv', usecols=['HARPNUM', 'T_REC', 'status', 'valid_bl', 'npos', 'nneg', 'phi_mx'])
    return e.set_index(['HARPNUM', 'T_REC']).to_dict('index')

def valid(r):
    return r['status'] == 'ok' and r['valid_bl'] == 1 and r['npos'] >= 20 and r['nneg'] >= 20 and r['phi_mx'] > 0

@lru_cache(maxsize=1)
def boundary():
    from sharpbl.cycle_boundary import load_boundary
    return load_boundary()

def measure_flux(base, harp, epoch):
    from sharpbl import geometry, measure
    br_path, bitmap_path, _ = map_paths(base, harp, epoch)
    br, header = geometry.read_sharp(br_path)
    bm, _ = geometry.read_sharp(bitmap_path)
    result = measure.measure_v84(br, bm, header, boundary=boundary())
    return {'status': 'ok', **{k: result[k] for k in ('valid_bl','npos','nneg','phi_mx')}}

parser = argparse.ArgumentParser()
parser.add_argument('step', choices=['select', 'download', 'measure'])
args = parser.parse_args()
d = select() if args.step == 'select' else pd.read_csv(selection_csv)
saved = archived()
missing = [(r.HARPNUM, r.T_REC) for r in d.itertuples()
           if (r.HARPNUM, r.T_REC) not in saved and not available(r.HARPNUM, r.T_REC)]
pd.DataFrame(missing, columns=['HARPNUM','T_REC']).to_csv(out / 'PILOTA_MAPPE_MANCANTI.csv', index=False)
print(f'{len(d)} epoche, {d.HARPNUM.nunique()} regioni, {len(missing)} mappe mancanti', flush=True)
if args.step == 'download' and missing:
    import drms
    from concurrent.futures import ThreadPoolExecutor
    client = drms.Client()
    pilota_maps.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i in range(0, len(missing), 25):
            dr.do_batch(client, missing[i:i+25], pilota_maps, pool)
            print(f'Batch {i//25+1} concluso', flush=True)
if args.step == 'measure':
    rows, manifest = [], []
    for row in d.itertuples():
        key = (row.HARPNUM, row.T_REC)
        record = saved.get(key)
        source = 'archived' if record is not None else 'map'
        if record is None:
            base = available(*key)
            if base is None:
                record = {'status': 'missing'}
            else:
                try:
                    files = map_paths(base, *key)
                    manifest.append((*key, str(base), *(design.sha(file) for file in files)))
                    record = measure_flux(base, *key)
                except (OSError, ValueError, KeyError) as exc:
                    record = {'status': f'error:{type(exc).__name__}'}
        rows.append((source, record['status'], record.get('phi_mx') if valid(record) else None))
    pd.DataFrame(manifest, columns=['HARPNUM','T_REC','source_dir','Br_sha256','bitmap_sha256','keys_sha256']).to_csv(out / 'PILOTA_MAPPE_SHA256.csv', index=False)
    d[['source','status','p1']] = pd.DataFrame(rows, index=d.index)
    d.to_csv(out / 'PILOTA_FLUSSI.csv', index=False)
    results, details = {}, []
    for group, g in d.groupby('group'):
        counts = {}
        for label, sample in [('24h',g[g.daily]),('12h',g)]:
            v = sample[sample.p1.gt(0)].assign(log_p1=lambda x: np.log10(x.p1))
            p = v.groupby(['HARPNUM','phase']).log_p1.agg(['size','min','max']).unstack()
            p = p[p['size'].fillna(0).min(axis=1).ge(2)]
            ov = (p['max'].min(axis=1) - p['min'].max(axis=1)).clip(lower=0)
            before = p['max']['before'] - p['min']['before']
            after = p['max']['after'] - p['min']['after']
            counts[label] = dict(paired=len(p), overlap_positive=int(ov.gt(0).sum()),
                                 overlap_ge_010=int(ov.ge(.10).sum()), median_overlap=float(ov.median()) if len(p) else None,
                                 median_range_before=float(before.median()) if len(p) else None,
                                 median_range_after=float(after.median()) if len(p) else None)
            for harp in ov.index:
                details.append((group, label, harp, ov[harp], before[harp], after[harp]))
        results[group] = counts
    pd.DataFrame(details,columns=['group','cadence','HARPNUM','overlap_dex','range_before_dex','range_after_dex']).to_csv(out / 'PILOTA_SUPPORTO.csv',index=False)
    results['summary'] = dict(status=d.status.value_counts().to_dict(), valid=int(d.p1.notna().sum()),
                              selection_sha256=design.sha(selection_csv),
                              protocol_sha256=design.sha(out/'PROTOCOLLO_ESPLORATIVO.md'))
    (out / 'PILOTA_RISULTATO.json').write_text(json.dumps(results,indent=2,default=float)+'\n')
    print(json.dumps(results,indent=2,default=float))
