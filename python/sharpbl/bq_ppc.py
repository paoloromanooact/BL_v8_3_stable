"""BQ-HMI posterior predictive check P2 (draft §00, rule accepted by Codex on 30 Nov 2026), L2 only.

Realized-discrepancy check. For each saved draw s (psi_s and the latent precisions lambda_s of the same iteration):
1. the shared latents (coefficients, AR(1) states, v, family effects) are drawn from their exact Gaussian conditional
   given psi_s, lambda_s and y (bq_core.draw_latents); mean_s is the shared part X theta + states + b of every record;
2. the residuals of the data are r = (y - mean_s) / sigma_i, with sigma_i = sigma0 exp(q lphi_i) the marginal SD of the
   individual L2 residual (t_nu with scale sigma_i sqrt((nu-2)/nu), so variance sigma_i^2);
3. a predictive replicate draws NEW t_4 noise: y_rep = mean_s + sigma_i sqrt((nu-2)/nu) t_nu, and passes through the SAME
   residual function as the data (same mean_s, same sigma_i).
Statistics (data and replicate alike):
  (a) variance: the global mean of r^2 over all records (one statistic); the four cycle x hemisphere cell values are kept
      for diagnosis only;
  (b) persistence: Pearson correlation of the mean residuals of (CR, hemisphere) cells over the pairs of CONSECUTIVE CRs
      within the same hemisphere where both cells have records;
  (c) tails: the fraction of |r| > 3.
Predictive p = mean_s 1[T(y_rep_s) >= T(y; s)]. A warning per statistic if p < 0.01 or p > 0.99 (1 % per tail per
statistic); the state "modello non adeguato" if at least one warning.
"""
from __future__ import annotations

import math

import numpy as np

from . import bq_core as B

STATS = ("variance", "persistence", "tails")
P_LO, P_HI = 0.01, 0.99


def sigma_marginal(d: B.Design, x):
    p = B.unpack(d, x)
    return p["sigma0"] * np.exp(p["q"] * d.lphi)


def statistics(d: B.Design, r):
    """(a) global mean of r^2 and the four cell values; (b) lag-1 correlation of the (CR, hemisphere) mean residuals over
    consecutive CRs within a hemisphere; (c) fraction |r| > 3."""
    r = np.asarray(r, float)
    out = dict(variance=float(np.mean(r * r)), tails=float(np.mean(np.abs(r) > 3.0)))
    for c in range(d.n_cell):
        m = d.cell == c
        out[f"variance_cell{c}"] = float(np.mean(r[m] ** 2)) if m.any() else math.nan
    key = d.t * 2 + d.h
    sums = np.bincount(key, weights=r, minlength=2 * d.n_t)
    cnt = np.bincount(key, minlength=2 * d.n_t)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = sums / cnt
    mean = mean.reshape(d.n_t, 2)
    has = cnt.reshape(d.n_t, 2) > 0
    a, b = [], []
    for h in (0, 1):
        ok = has[:-1, h] & has[1:, h]
        a.append(mean[:-1, h][ok])
        b.append(mean[1:, h][ok])
    a, b = np.concatenate(a), np.concatenate(b)
    out["persistence"] = float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 and a.std() > 0 and b.std() > 0 else math.nan
    out["persistence_pairs"] = int(len(a))
    return out


def residuals(d: B.Design, x, y, mean):
    return (np.asarray(y, float) - mean) / sigma_marginal(d, x)


def replicate(d: B.Design, x, mean, rng, nu=4.0):
    return mean + sigma_marginal(d, x) * math.sqrt((nu - 2.0) / nu) * rng.standard_t(nu, d.n)


def check(d: B.Design, y, psi, lam, rngs, nu=4.0):
    """psi, lam: saved draws (same iteration); rngs: one generator per draw (or one shared). Returns (per-draw rows,
    summary with p-values, warnings and state)."""
    rows = []
    for s, (x, la) in enumerate(zip(psi, lam)):
        rng = rngs[s] if isinstance(rngs, (list, tuple)) else rngs
        _, _, _, _, mean = B.draw_latents(d, x, y, rng, lam=la, scale=(nu - 2.0) / nu)
        t_obs = statistics(d, residuals(d, x, y, mean))
        y_rep = replicate(d, x, mean, rng, nu)
        t_rep = statistics(d, residuals(d, x, y_rep, mean))
        rows.append(dict(draw=s, **{f"obs_{k}": v for k, v in t_obs.items()}, **{f"rep_{k}": v for k, v in t_rep.items()}))
    summ = dict(n_draws=len(rows))
    warn = []
    for k in STATS:
        o = np.array([r[f"obs_{k}"] for r in rows])
        p = np.array([r[f"rep_{k}"] for r in rows])
        ok = np.isfinite(o) & np.isfinite(p)
        pv = float(np.mean(p[ok] >= o[ok])) if ok.any() else math.nan
        summ[f"p_{k}"] = pv
        summ[f"n_{k}"] = int(ok.sum())
        w = bool(np.isfinite(pv) and (pv < P_LO or pv > P_HI))
        summ[f"warning_{k}"] = w
        if w:
            warn.append(k)
    for c in range(d.n_cell):
        summ[f"obs_variance_cell{c}_mean"] = float(np.nanmean([r[f"obs_variance_cell{c}"] for r in rows]))
        summ[f"rep_variance_cell{c}_mean"] = float(np.nanmean([r[f"rep_variance_cell{c}"] for r in rows]))
    summ["warnings"] = warn
    summ["any_warning"] = bool(warn)
    summ["state"] = "modello non adeguato" if warn else "nessun avviso"
    return rows, summ
