"""Exploratory paired timing fit, with the archived daily estimator."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

out = Path(__file__).parent
bundle = out.parent
source = bundle / 'campione_12h'
original = Path('/tmp/bl_tilt_fase_20261204/RUN_20261204/tilt_within_harp_local.py')
spec = importlib.util.spec_from_file_location('tilt_archived', original)
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
from sharpbl import download_records as dr, geometry, measure
from sharpbl.cycle_boundary import load_boundary

protocol_sha = design.sha(out / 'DISEGNO_FIT.md')
assert protocol_sha == 'c71d76632de9d2e8dc2a61b7e887c5f4518c7e59e74ce94c1e69a253818ebc16'
h = design.harp_table()
archive = pd.read_csv(bundle/'tilt_giornaliero/risultati/EPOCHS.csv',
                      usecols=['HARPNUM','T_REC','sintilt','phi_mx','lat_mean_deg'])
archive = archive.set_index(['HARPNUM','T_REC']).to_dict('index')
map_manifest = pd.read_csv(source/'MAPPE_SHA256.csv').set_index(['HARPNUM','T_REC']).to_dict('index')
e = pd.read_csv(source/'FLUSSI_P1.csv')
e = e[e.valid_p1].copy().reset_index(drop=True)
assert len(e)==538 and e.LON_FWT.abs().le(40).all()
boundary = load_boundary()
measured = []
for r in e.itertuples():
    key = (r.HARPNUM,r.T_REC)
    if r.source == 'archived':
        v = archive[key]
    else:
        manifest = map_manifest[key]
        stem = dr.file_stem(*key)
        paths = [Path(manifest['source_dir'])/f'{stem}.{suffix}' for suffix in ('Br.fits','bitmap.fits','keys.json')]
        assert all(design.sha(path)==manifest[digest] for path,digest in zip(paths,('Br_sha256','bitmap_sha256','keys_sha256')))
        br, header = geometry.read_sharp(paths[0])
        bm, _ = geometry.read_sharp(paths[1])
        v = measure.measure_v84(br, bm, header, boundary=boundary)
        assert v['valid_bl']==1 and v['npos']>=20 and v['nneg']>=20
    assert np.isclose(v['phi_mx'],r.phi_mx,rtol=1e-10)
    assert np.isclose(v['lat_mean_deg'],r.lat_mean_deg,rtol=1e-10,atol=1e-12)
    assert np.isfinite(v['sintilt'])
    measured.append(v['sintilt'])
e['y'] = np.sign(e.lat_mean_deg)*np.degrees(np.arcsin(np.clip(measured,-1,1)))
e['A'] = e.phase.eq('after').astype(int)
assert (e.A == (e.T_REC > e.peak)).all()
e['cluster'] = e.HARPNUM.map(h.cluster)
assert e.cluster.notna().all()
e.to_csv(out/'EPOCHE_TILT.csv',index=False)

def paired(e):
    counts=e.groupby(['HARPNUM','A']).size().unstack(fill_value=0)
    return e[e.HARPNUM.isin(counts.index[counts.min(axis=1).ge(2)])]

daily, half = paired(e[e.daily]), paired(e)
common = sorted(set(daily.HARPNUM)&set(half.HARPNUM))
assert len(common)==daily.HARPNUM.nunique()==21 and half.HARPNUM.nunique()==46
support = pd.read_csv(source/'SUPPORTO_P1.csv')
supported = set(support.loc[support.common_12h,'HARPNUM'])
assert len(supported)==20 and supported <= set(half.HARPNUM)
panels = {
    '24h_same_regions':daily[daily.HARPNUM.isin(common)],
    '12h_same_regions':half[half.HARPNUM.isin(common)],
    '24h_all_paired':daily,
    '12h_all_paired':half,
    '12h_common_P1':half[half.HARPNUM.isin(supported)],
}
universe = np.sort(half.cluster.unique())
n = len(universe)
rng = np.random.default_rng(np.random.SeedSequence((design.SEED_CAL+15000,2)))
weights = [np.bincount(rng.choice(n,size=n,replace=True),minlength=n) for _ in range(999)]

def summarise(value, draws):
    finite=draws[np.isfinite(draws)]
    q=float(np.quantile(np.abs(finite-value),.95))
    return dict(estimate=float(value), ci95_pivot=[float(value-q),float(value+q)],
                width=float(2*q), se_boot=float(finite.std(ddof=1)), valid_bootstrap=len(finite))

results, boot = {}, {}
for label,d0 in panels.items():
    d=d0.copy()
    d['ell']=np.log10(d.phi_mx)
    d['s']=np.sin(np.deg2rad(d.groupby('HARPNUM').lat_mean_deg.transform(lambda x:x.abs().mean())))
    g=d.HARPNUM.to_numpy()
    a=d.A.to_numpy()
    lon=d.LON_FWT.to_numpy()
    x=d.s.to_numpy()*design._demean(g,d.ell.to_numpy())[0]
    grouped=design.phase_design(g,x,d.y.to_numpy(),lon,lon**2,a,np.searchsorted(universe,d.cluster),n)
    coef=grouped.solve(np.ones(n),minimum=6)[:2]*design.SIN16
    assert np.isfinite(coef).all()
    archived=design.within(d)
    assert np.isclose(coef[1]-coef[0],archived['C_timing_same'])
    draws=np.array([grouped.solve(w,minimum=6)[:2] for w in weights])*design.SIN16
    tb=draws[:,1]-draws[:,0]
    boot[label]=tb
    results[label]=dict(regions=d.HARPNUM.nunique(),epochs=len(d),clusters=d.cluster.nunique(),
                        pre=summarise(coef[0],draws[:,0]),post=summarise(coef[1],draws[:,1]),
                        timing=summarise(coef[1]-coef[0],tb))
results['12h_minus_24h_same_regions'] = summarise(
    results['12h_same_regions']['timing']['estimate']-results['24h_same_regions']['timing']['estimate'],
    boot['12h_same_regions']-boot['24h_same_regions'])
results['provenance']=dict(protocol_sha256=protocol_sha, original_estimator_sha256=design.sha(original),
                           p1_measurements_sha256=design.sha(source/'FLUSSI_P1.csv'),
                           valid_epochs=len(e), n_universe_clusters=n)
pd.DataFrame(boot).to_csv(out/'BOOTSTRAP_CONTRASTI.csv',index=False)
(out/'RISULTATO_FIT.json').write_text(json.dumps(results,indent=2,default=float)+'\n')
for label,values in results.items():
    if 'timing' in values:
        print(label, values['regions'], values['epochs'], values['clusters'], values['timing'])
print('12 ore meno 24 ore, stesse regioni',results['12h_minus_24h_same_regions'])
