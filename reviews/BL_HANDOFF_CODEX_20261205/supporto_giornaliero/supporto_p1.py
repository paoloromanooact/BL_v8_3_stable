"""Descriptive common flux support of the daily P1 before/after design."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

run = Path('/tmp/bl_tilt_fase_20261204/RUN_20261204')
out = Path(__file__).parent
spec = importlib.util.spec_from_file_location('tilt_frozen_local', run / 'tilt_within_harp_local.py')
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
h = design.harp_table()
peak = design.flux_max_time(h.index)
holdout = design.holdout_families(h)
cols = ['HARPNUM', 'T_REC', 'status', 'valid_bl', 'npos', 'nneg', 'LON_FWT', 'phi_mx', 'USFLUX']
e = pd.read_csv(run / 'risultati/EPOCHS.csv', usecols=cols)
e = e[e.HARPNUM.isin(h.index) & e.status.eq('ok') & e.valid_bl.eq(1)
      & e.npos.ge(20) & e.nneg.ge(20) & e.LON_FWT.abs().le(design.MAIN_WIN)
      & e.phi_mx.gt(0) & e.USFLUX.gt(0)].copy()
e['peak'] = e.HARPNUM.map(peak)
assert e.peak.notna().all()
e['phase'] = np.where(e.T_REC > e.peak, 'after', 'before')

def ranges(frame, col):
    values = frame.assign(log_flux=np.log10(frame[col]))
    stats = values.groupby(['HARPNUM', 'phase']).log_flux.agg(['size', 'min', 'max', 'median']).unstack()
    stats = stats[stats['size'].fillna(0).min(axis=1).ge(2)]
    before = stats['max']['before'] - stats['min']['before']
    after = stats['max']['after'] - stats['min']['after']
    overlap = (stats['max'].min(axis=1) - stats['min'].max(axis=1)).clip(lower=0)
    union = stats['max'].max(axis=1) - stats['min'].min(axis=1)
    return pd.DataFrame({
        'epochs_before': stats['size']['before'].astype(int),
        'epochs_after': stats['size']['after'].astype(int),
        'range_before_dex': before, 'range_after_dex': after,
        'median_after_minus_before_dex': stats['median']['after'] - stats['median']['before'],
        'overlap_dex': overlap, 'overlap_fraction_union': overlap / union,
    })

def summary(d):
    def quartiles(key):
        return d[key].quantile([.25, .5, .75]).tolist()
    return dict(
        paired_regions=len(d),
        epochs_before=int(d.epochs_before.sum()),
        epochs_after=int(d.epochs_after.sum()),
        range_before_q25_q50_q75_dex=quartiles('range_before_dex'),
        range_after_q25_q50_q75_dex=quartiles('range_after_dex'),
        median_after_minus_before_q25_q50_q75_dex=quartiles('median_after_minus_before_dex'),
        overlap_positive=int(d.overlap_dex.gt(0).sum()),
        overlap_ge_005_dex=int(d.overlap_dex.ge(.05).sum()),
        overlap_ge_010_dex=int(d.overlap_dex.ge(.10).sum()),
        overlap_positive_median_dex=float(d.loc[d.overlap_dex.gt(0), 'overlap_dex'].median()),
        overlap_positive_median_fraction_union=float(d.loc[d.overlap_dex.gt(0), 'overlap_fraction_union'].median()),
        both_ranges_ge_010_dex=int((d.range_before_dex.ge(.1) & d.range_after_dex.ge(.1)).sum()),
        both_ranges_ge_030_dex=int((d.range_before_dex.ge(.3) & d.range_after_dex.ge(.3)).sum()),
    )

primary = e[~e.HARPNUM.map(h.family_id).isin(holdout)]
strict = primary[primary.T_REC != primary.peak]
p1 = ranges(primary, 'phi_mx')
usflux = ranges(primary, 'USFLUX')
assert p1.index.equals(usflux.index)
assert len(p1) <= len(ranges(e, 'phi_mx')) == 112
p1.add_prefix('P1_').join(usflux.add_prefix('USFLUX_')).to_csv(out / 'SUPPORTO_PER_HARP.csv')
readout = {
    'primary_P1': summary(p1),
    'primary_USFLUX': summary(usflux),
    'primary_P1_strict': summary(ranges(strict, 'phi_mx')),
    'all_measured_P1': summary(ranges(e, 'phi_mx')),
}
(out / 'SUPPORTO_P1.json').write_text(json.dumps(readout, indent=2) + '\n')
print(json.dumps(readout, indent=2))
