"""Recount tilt sensitivities using the archived daily estimator."""
import importlib.util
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
h = design.harp_table()
peak = design.flux_max_time(h.index)
families = set(h.family_id) - design.holdout_families(h)
epochs = pd.read_csv(run / 'risultati/EPOCHS.csv', low_memory=False)
central = design.sample(epochs, h, peak, 40, families)
wide = design.sample(epochs, h, peak, 50, families)
selections = {'40': central, '50_same_HARP': wide[wide.HARPNUM.isin(central.HARPNUM)], '50': wide}
baseline = json.loads((run / 'risultati/RESULT.json').read_text())['estimates']
keys = ('C_w', 'C_b', 'C_w_minus_C_b')
idx = design.KEYS.index('C_w_minus_C_b')
results = {}
window_draws = {}
for label, selected in selections.items():
    d = selected.copy()
    d = d[np.isfinite(d.ell) & d.USFLUX.gt(0)]
    common = d.groupby('HARPNUM').HARPNUM.transform('size').ge(2)
    d = d[common]
    summaries, bootstraps = {}, {}
    seed = design.SEED_CAL + 15000
    for flux in ('P1', 'USFLUX'):
        e = d if flux == 'P1' else d.assign(ell=np.log10(d.USFLUX))
        est = design.estimate(e)
        if flux == 'P1' and label in ('40', '50'):
            expected = baseline[f'main_{label}' if label == '40' else f'win_{label}']
            assert len(e) == expected['n_epochs']
            assert all(np.isclose(est[k], expected[k]['estimate']) for k in keys)
        boot = design.bootstrap(e, seed)
        bootstraps[flux] = boot[:, idx]
        summary = design.summarize(est, boot)
        summaries[flux] = {k: summary[k] for k in keys}
    window_draws[label] = (tuple(sorted(d.cluster.unique())), bootstraps)
    diff = summaries['P1'][keys[-1]]['estimate'] - summaries['USFLUX'][keys[-1]]['estimate']
    radius = np.nanquantile(np.abs(bootstraps['P1'] - bootstraps['USFLUX'] - diff), .95)
    results[label] = dict(n_epochs=len(d), n_harps=d.HARPNUM.nunique(), n_clusters=d.cluster.nunique(),
                          P1_minus_USFLUX_contrast={'estimate': diff, 'ci95_pivot': [diff-radius, diff+radius]}, **summaries)
comparison = {}
assert window_draws['40'][0] == window_draws['50_same_HARP'][0]
for flux in ('P1', 'USFLUX'):
    difference = results['50_same_HARP'][flux][keys[-1]]['estimate'] - results['40'][flux][keys[-1]]['estimate']
    draws = window_draws['50_same_HARP'][1][flux] - window_draws['40'][1][flux]
    radius = np.nanquantile(np.abs(draws - difference), .95)
    comparison[flux] = {'estimate': difference, 'ci95_pivot': [difference - radius, difference + radius]}
results['paired_window_comparison'] = comparison
results['protocol_sha256'] = design.sha(out / 'PROTOCOLLO_ESPLORATIVO.md')
(out / 'SENSIBILITA.json').write_text(json.dumps(results, indent=2, default=float) + '\n')
for k, v in results.items():
    if isinstance(v, dict) and 'n_harps' in v:
        print(k, v['n_harps'], v['n_epochs'], *(v[f][keys[-1]]['ci95_pivot'] for f in ('P1','USFLUX')), v['P1_minus_USFLUX_contrast'])
