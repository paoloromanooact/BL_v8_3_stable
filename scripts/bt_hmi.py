"""BT-HMI rev. 2 (docs/PROTOCOL_BT_HMI_REV2_DRAFT.md): Bayesian predictive comparison of persistence (MP), differential
rotation (MR) and surface transport (MS, reference transport) on the SFT pairs.

- Residual of candidate m on pair i: primary = 4-vector of polarity-centroid displacements observed minus predicted, local
  tangent coordinates at the initial region centre (east-west = circular longitude difference x cos(lat0), north-south =
  latitude difference), degrees; secondary = D_C observed minus predicted (G). Raw field.
- Working density: Student t4 with covariance s_m^2 (dt / 1 day) I + Sigma_num (primary; Sigma_num diagonal from the 0.9
  quantile of the development convergence residuals of the centroid components) or s_m^2 dt (secondary).
- s_m: posterior on a log grid from the development pairs, half-normal prior (5 deg primary; 2 x median |D_C(t0)| secondary);
  predictive density of a new pair = mixture over the posterior grid.
- Score S_m = sum_i log p_m(r_i | development) on the scored pairs; differences with a grouped bootstrap.
This module reads development products only; it has no code path that opens the verification run.

    .venv/bin/python scripts/bt_hmi.py --selftest          # synthetic checks of section 6 (built on the development pairs)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln, logsumexp

ROOT = Path(__file__).resolve().parents[1]
DEV = Path("/home/gianluca/BL_wt_sft/reviews/SFT_DEV_RUN_20261201")
MODELS = {"MP": "persistence", "MR": "rotation", "MS": "eta466.8_du0.025"}
SECONDARY_TRANSPORTS = ("eta350_du0.025", "eta350_du0.041", "eta466.8_du0.041")
NU = 4.0
GRID = np.exp(np.linspace(math.log(1e-3), math.log(50.0), 600))
COMP = ("lon_pos", "lat_pos", "lon_neg", "lat_neg")


def circ(a, b):
    return (np.asarray(a) - np.asarray(b) + 180.0) % 360.0 - 180.0


def load_pairs(run_dir=DEV, kind="raw", models=MODELS):
    """Per pair: dt (days), lat0, D0, residual vectors per candidate (primary 4-vector, secondary scalar)."""
    cols = ["HARPNUM", "kind", "gap_s", "status", "obs_D_g", "init_D_g", "init_lat_pos", "init_lat_neg"] + [f"obs_{c}" for c in COMP]
    for p in models.values():
        cols += [f"{p}_D_g"] + [f"{p}_{c}" for c in COMP]
    m = pd.read_csv(Path(run_dir) / "MAIN.csv", usecols=cols)
    m = m[(m.kind == kind) & (m.status == "ok")].sort_values("HARPNUM").reset_index(drop=True)
    lat0 = 0.5 * (m.init_lat_pos + m.init_lat_neg).to_numpy()
    out = dict(harp=m.HARPNUM.to_numpy(), dt=m.gap_s.to_numpy() / 86400.0, lat0=lat0, D0=m.init_D_g.to_numpy(), pos={}, D={})
    c0 = np.cos(np.radians(lat0))
    for name, p in models.items():
        r = np.column_stack([circ(m[f"obs_lon_pos"], m[f"{p}_lon_pos"]) * c0, m.obs_lat_pos - m[f"{p}_lat_pos"],
                             circ(m[f"obs_lon_neg"], m[f"{p}_lon_neg"]) * c0, m.obs_lat_neg - m[f"{p}_lat_neg"]])
        out["pos"][name] = r
        out["D"][name] = (m.obs_D_g - m[f"{p}_D_g"]).to_numpy()
    return out


def sigma_num(run_dir=DEV, kind="raw"):
    """Diagonal discretization variance (deg^2) of the 4 centroid components: 0.9 quantile of the development convergence
    residuals (0.06 vs 0.03 deg), longitude residuals scaled by cos(lat0) of their pair."""
    c = pd.read_csv(Path(run_dir) / "CONVERGENCE.csv", usecols=["HARPNUM", "kind", "res_lon_pos", "res_lat_pos", "res_lon_neg", "res_lat_neg"])
    m = pd.read_csv(Path(run_dir) / "MAIN.csv", usecols=["HARPNUM", "kind", "init_lat_pos", "init_lat_neg"])
    c = c[c.kind == kind].merge(m[m.kind == kind], on=["HARPNUM", "kind"])
    cl = np.cos(np.radians(0.5 * (c.init_lat_pos + c.init_lat_neg)))
    q = [np.nanquantile(np.abs(c.res_lon_pos) * cl, 0.9), np.nanquantile(np.abs(c.res_lat_pos), 0.9),
         np.nanquantile(np.abs(c.res_lon_neg) * cl, 0.9), np.nanquantile(np.abs(c.res_lat_neg), 0.9)]
    return np.square(np.asarray(q, float))


def t_logpdf_diag(r, var):
    """Multivariate Student t (nu = NU) with diagonal scale matrix var (shape (..., k)); r shape (..., k)."""
    k = r.shape[-1]
    q = np.sum(r * r / var, axis=-1)
    return (gammaln((NU + k) / 2) - gammaln(NU / 2) - 0.5 * k * math.log(NU * math.pi) - 0.5 * np.sum(np.log(var), axis=-1)
            - 0.5 * (NU + k) * np.log1p(q / NU))


def scale_matrix(dt, s, num):
    """(n, G, k) diagonal of s^2 dt + num, for residual dimension k = len(num)."""
    return (s[None, :, None] ** 2) * dt[:, None, None] + num[None, None, :]


def posterior_grid(r, dt, num, prior_sd):
    """Log posterior weights of s on GRID from residuals r (n, k); pairs with an undefined residual (a polarity missing)
    do not enter the calibration of that candidate (counted by the caller)."""
    fin = np.isfinite(r).all(axis=1)
    r, dt = r[fin], dt[fin]
    ll = t_logpdf_diag(r[:, None, :], scale_matrix(dt, GRID, num)).sum(0)
    lp = -0.5 * (GRID / prior_sd) ** 2 + np.log(GRID)        # half-normal prior on s, log-grid Jacobian
    w = ll + lp
    return w - logsumexp(w)


def predictive_logpdf(r, dt, num, logw):
    """log p(r_i | development) for each new pair: mixture over the posterior grid."""
    return logsumexp(t_logpdf_diag(r[:, None, :], scale_matrix(dt, GRID, num)) + logw[None, :], axis=1)


def fit_dev(dev, num):
    """Posterior weights per candidate for primary and secondary."""
    dsd = 2.0 * float(np.median(np.abs(dev["D0"])))
    post = {}
    for m in dev["pos"]:
        post[m] = dict(pos=posterior_grid(dev["pos"][m], dev["dt"], num, 5.0),
                       D=posterior_grid(dev["D"][m][:, None], dev["dt"], np.zeros(1), dsd))
    return post


def score(post, ver, num, which="pos"):
    """Per-pair predictive log densities on the scored set (pairs with every candidate defined)."""
    ok = np.ones(len(ver["dt"]), bool)
    for m in ver[which]:
        x = ver[which][m] if which == "pos" else ver[which][m][:, None]
        ok &= np.isfinite(x).all(axis=1)
    out = {}
    for m in ver[which]:
        x = ver[which][m] if which == "pos" else ver[which][m][:, None]
        nn = num if which == "pos" else np.zeros(1)
        out[m] = predictive_logpdf(x[ok], ver["dt"][ok], nn, post[m][which])
    return out, ok


def verdicts(lp, groups, rng, B=2000, pairs=(("MS", "MP"), ("MS", "MR"), ("MR", "MP"))):
    ug, gi = np.unique(groups, return_inverse=True)
    res = {}
    for a, b in pairs:
        d = lp[a] - lp[b]
        sums = np.bincount(gi, d)
        draws = rng.integers(0, len(ug), size=(B, len(ug)))
        boot = sums[draws].sum(1)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        res[f"{a}-{b}"] = dict(delta=float(d.sum()), lo=float(lo), hi=float(hi),
                               verdict=f"{a} preferito" if lo > 0 else f"{b} preferito" if hi < 0 else "non distinguibili")
    return res


def posterior_summary(logw):
    w = np.exp(logw)
    cdf = np.cumsum(w)
    return dict(median=float(GRID[np.searchsorted(cdf, 0.5)]), q05=float(GRID[np.searchsorted(cdf, 0.05)]), q95=float(GRID[np.searchsorted(cdf, 0.95)]))


# ---------------------------------------------------------------- synthetic checks (section 6), development pairs only

def synthetic_set(dev, truth, s_true, n, rng, emergence=0.0):
    """Synthetic pairs: resample development pairs; observed centroids = truth prediction + t4 noise with scale s_true sqrt(dt)
    (+ optional heavy displacement of one polarity in a fraction of pairs). Residuals of each candidate follow from the
    differences between candidate predictions, which are taken from the real development pairs."""
    idx = rng.integers(0, len(dev["dt"]), n)
    dt = dev["dt"][idx]
    g = rng.chisquare(NU, n) / NU
    noise = rng.standard_normal((n, 4)) * (s_true * np.sqrt(dt))[:, None] / np.sqrt(g)[:, None]
    if emergence:
        hit = rng.random(n) < emergence
        noise[hit, :2] += rng.standard_t(2, (hit.sum(), 2)) * 0.5
    nD = rng.standard_normal(n) * 0.0
    out = dict(dt=dt, D0=dev["D0"][idx], pos={}, D={}, harp=dev["harp"][idx])
    for m in dev["pos"]:
        # r_m = (T_truth - T_m)(y0) + noise = r_m^dev - r_truth^dev + noise (the observed parts cancel)
        out["pos"][m] = dev["pos"][m][idx] - dev["pos"][truth][idx] + noise
        out["D"][m] = dev["D"][m][idx] - dev["D"][truth][idx] + nD
    return out


def selftest(reps=200):
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    dev = load_pairs()
    num = sigma_num()
    undefined = {m: int((~np.isfinite(dev["pos"][m]).all(axis=1)).sum()) for m in MODELS}
    ok("development: 24 raw pairs; undefined primary residuals counted per candidate (polarity missing)", len(dev["dt"]) == 24,
       f"undefined {undefined}; dt {dev['dt'].min():.2f}-{dev['dt'].max():.2f} d; sqrt(Sigma_num) {np.round(np.sqrt(num), 4).tolist()} deg")
    post = fit_dev(dev, num)
    summ = {m: posterior_summary(post[m]["pos"]) for m in MODELS}
    ok("posterior of s per candidate on the development pairs (primary), proper and inside the grid",
       all(GRID[0] < v["q05"] and v["q95"] < GRID[-1] for v in summ.values()), {m: round(v["median"], 3) for m, v in summ.items()})
    # identity: a candidate equal to the truth with zero noise and tiny scale has the best score
    x = np.zeros((5, 4))
    lp0 = predictive_logpdf(x, np.ones(5), num, post["MS"]["pos"])
    ok("predictive density finite and larger at zero residual than at 1 deg", np.isfinite(lp0).all()
       and (lp0 > predictive_logpdf(np.ones((5, 4)), np.ones(5), num, post["MS"]["pos"])).all())
    rng = np.random.default_rng(2026120799)
    s_true = summ["MS"]["median"]
    tallies = {}
    for truth in ("MS", "MP", "MR"):
        for emerg in (0.0, 0.2):
            t = {}
            for r in range(reps):
                d_syn = synthetic_set(dev, truth, s_true, 24, rng, emerg)       # synthetic development (calibration)
                v_syn = synthetic_set(dev, truth, s_true, 48, rng, emerg)       # synthetic verification
                p = fit_dev(d_syn, num)
                lp, keep = score(p, v_syn, num)
                vv = verdicts(lp, v_syn["harp"][keep], rng, B=500)
                for k, v in vv.items():
                    t.setdefault(k, {}).setdefault(v["verdict"], 0)
                    t[k][v["verdict"]] += 1
            tallies[f"{truth}_emerg{emerg}"] = t
    for k, v in tallies.items():
        print(k, json.dumps(v, ensure_ascii=False))
    wrong = sum(v.get(f"{b} preferito", 0) for key, t in tallies.items() if key.startswith("MS") for pair, v in t.items()
                for b in [pair.split("-")[1]] if pair.startswith("MS"))
    ok("truth MS: MS is never beaten in the MS-vs-X comparisons beyond the false-verdict level (< 5 %)",
       wrong <= 0.05 * 2 * 2 * reps, f"wrong {wrong} of {4 * reps}")
    print(f"selftest: {sum(res)}/{len(res)}")
    (ROOT / "reviews/BT_HMI_SELFTEST_20261207").mkdir(parents=True, exist_ok=True)
    (ROOT / "reviews/BT_HMI_SELFTEST_20261207/SYNTHETIC_TALLIES.json").write_text(json.dumps(dict(s_true=s_true, posterior=summ,
        sigma_num_sqrt=np.sqrt(num).tolist(), reps=reps, tallies=tallies), indent=1, ensure_ascii=False) + "\n")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--reps", type=int, default=200)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest(a.reps) else 1)
