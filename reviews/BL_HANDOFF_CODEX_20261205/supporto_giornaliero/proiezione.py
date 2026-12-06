"""Exploratory precision projection on HMI metadata, without reading tilts."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.stats import norm

root = Path('/home/gianluca/BL_v8_3_stable')
run = Path('/tmp/bl_tilt_fase_20261204/RUN_20261204/risultati')
out = Path(__file__).parent
columns = ['HARPNUM', 'T_REC', 'QUALITY', 'LON_FWT', 'LAT_FWT', 'USFLUX']
daily = pd.read_csv(root / 'reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv', usecols=columns)
monthly = []
for path in sorted((root / 'data/sharp/metadata').glob('sharp_meta_*.csv')):
    frame = pd.read_csv(path, usecols=columns)
    monthly.append(frame[frame.HARPNUM.isin(daily.HARPNUM)
                         & frame.QUALITY.isin([0, 128])
                         & frame.LON_FWT.abs().le(60) & frame.USFLUX.gt(0)])
meta = pd.concat(monthly, ignore_index=True).sort_values(['HARPNUM', 'T_REC'])
meta = meta.drop_duplicates(['HARPNUM', 'T_REC'])
peak = meta.loc[meta.groupby('HARPNUM').USFLUX.idxmax()].set_index('HARPNUM').T_REC
daily = daily[daily.LON_FWT.abs().le(40)]
half = meta[meta.LON_FWT.abs().le(40) & meta.T_REC.str.slice(11, 19).isin(['00:00:00', '12:00:00'])]
epochs = pd.read_csv(run / 'EPOCHS.csv', usecols=columns + ['status', 'valid_bl', 'npos', 'nneg', 'lat_mean_deg', 'phi_mx'])
measured = epochs[epochs.status.eq('ok') & epochs.valid_bl.eq(1)
                  & epochs.npos.ge(20) & epochs.nneg.ge(20)
                  & epochs.LON_FWT.abs().le(40) & epochs.phi_mx.gt(0)]
result = json.loads((run / 'RESULT.json').read_text())
sigma = result['noise']['sigma_w']
rhos = [0.0, result['noise']['rho'], 0.8]
sin16 = np.sin(np.deg2rad(16))
effects = [2.0, 4.0, 6.0]

def paired(frame, include_peak=True):
    d = frame.copy().reset_index(drop=True)
    observed_peak = d.HARPNUM.map(peak)
    assert observed_peak.notna().all()
    d['post'] = (d.T_REC > observed_peak).astype(int)
    if not include_peak:
        d = d[d.T_REC != observed_peak]
    counts = d.groupby(['HARPNUM', 'post']).size().unstack(fill_value=0)
    return d[d.HARPNUM.isin(counts.index[counts.min(axis=1).ge(2)])].reset_index(drop=True)

def project(d, flux, latitude):
    d = d.copy()
    d['flux'] = np.log10(d[flux])
    sinlat = np.sin(np.deg2rad(d.groupby('HARPNUM')[latitude].transform(lambda x: x.abs().mean())))
    d['lon2'] = d.LON_FWT ** 2
    d['pre_x'] = sinlat * d.flux * (1 - d.post)
    d['post_x'] = sinlat * d.flux * d.post
    cols = ['pre_x', 'post_x', 'LON_FWT', 'lon2']
    x = (d[cols] - d.groupby(['HARPNUM', 'post'])[cols].transform('mean')).to_numpy()
    c = np.array([-1., 1., 0., 0.]) * sin16
    weights, _, rank, _ = np.linalg.lstsq(x.T, c, rcond=None)
    assert rank == 4 and np.allclose(weights @ x, c), (len(d), rank, weights @ x, c)
    times = pd.to_datetime(d.T_REC.str.replace('_TAI', '', regex=False), format='%Y.%m.%d_%H:%M:%S')
    day = (times - times.min()).dt.total_seconds().to_numpy() / 86400
    variance = np.zeros(len(rhos))
    for ix in d.groupby('HARPNUM').indices.values():
        lag = abs(day[ix, None] - day[None, ix])
        covariance = np.asarray(rhos)[:, None, None] ** lag[None, :, :]
        variance += np.einsum('i,kij,j->k', weights[ix], covariance, weights[ix])
    se = sigma * np.sqrt(variance)
    z = norm.ppf(0.975)
    fit = dict(regions=int(d.HARPNUM.nunique()), epochs=len(d), se_deg=se.tolist())
    fit['gaussian_power'] = {str(effect): (norm.sf(z - effect / se) + norm.cdf(-z - effect / se)).tolist()
                             for effect in effects}
    ranges = d.groupby(['HARPNUM', 'post']).flux.agg(['min', 'max'])
    minima = ranges['min'].unstack()
    maxima = ranges['max'].unstack()
    overlap = maxima.min(axis=1) - minima.max(axis=1)
    fit['flux_overlap_regions'] = int(overlap.gt(0).sum())
    fit['median_positive_overlap_dex'] = float(overlap[overlap.gt(0)].median())
    return fit

d24, d12, dm = map(paired, (daily, half, measured))
common = set(d24.HARPNUM) & set(d12.HARPNUM)
assert set(d24.HARPNUM) <= set(d12.HARPNUM)
results = {
    'metadata_24h': project(d24, 'USFLUX', 'LAT_FWT'),
    'metadata_12h_same_regions': project(d12[d12.HARPNUM.isin(common)], 'USFLUX', 'LAT_FWT'),
    'metadata_12h_all': project(d12, 'USFLUX', 'LAT_FWT'),
    'measured_24h_usflux': project(dm, 'USFLUX', 'lat_mean_deg'),
    'measured_24h_p1': project(dm, 'phi_mx', 'lat_mean_deg'),
}
daily_keys = set(zip(daily.HARPNUM, daily.T_REC))
additional = sum(key not in daily_keys for key in zip(d12.HARPNUM, d12.T_REC))
strict = {label: len(paired(frame, include_peak=False).HARPNUM.unique())
          for label, frame in [('24h', daily), ('12h', half)]}
readout = dict(strict_before_after=strict, sigma=sigma, rhos=rhos, additional_paired_epochs=additional, projections=results)
(out / 'PROIEZIONE.json').write_text(json.dumps(readout, indent=2) + '\n')
print(json.dumps(readout, indent=2))
