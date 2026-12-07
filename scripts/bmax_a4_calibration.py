"""A4: calibration on the real design of the local-field test of Joy's law (agreement of 7 Dec 2026, points A1-A5), with
synthetic responses only. No observed tilt is read.

Field covariate: Jha et al. (2020, arXiv:1912.13223) scale, B = 1.4 x max over the P1 mask of |Br| smoothed with a
Gaussian of FWHM 3 pixels (reviews/BMAX_JHA_SCALE_20261207/CAMPO_JHA.csv), in kG. Node 2.0 kG (Jha), 2.5 kG in
sensitivity. Sample: Codex's support rule (A1) recomputed on this covariate: per cycle x hemisphere, the regions with B in
[node - 0.5, node) and [node, node + 0.5); intersection of the 5-95 % log10 P1 ranges of the two flanks; all regions of
the cell with log10 P1 in the intersection.

Models (L1, BQ covariance: bivariate AR(1) by CR, families, sigma_i = sigma0 exp(q lphi); GLS coefficients profiled):
  base = D3 columns (cell slopes x s, activity x s, log-flux x s) + s (B - node);  alt = base + s max(B - node, 0).
  Statistic LR = 2 (loglik_alt - loglik_base) and the GLS hinge coefficient h with its SE.
  Rules calibrated: R1 "LR > 3.84 and h < 0" (one-sided at about 2.5 %); R2 "Delta BIC > 0 and h < 0" (LR > ln n).
  Version 2 (after the first calibration, where the hinge on top of the linear term had no power against Jha's smooth
  quenching): also base0 = D3 alone; R3 "LR(base vs base0) > 3.84 and linear coefficient < 0" (any linear decrease of the
  Joy slope with B, one-sided); R4 "LR(alt vs base0) > 5.99 and fitted slope change at B = node + 1.5 kG < 0" (joint
  2-df test of the field terms, directional). Same seeds as version 1 (same synthetic responses).
Truth: the observed L1 D3 fit of BQ-D (x_hat, coefficients) on the support sample, plus per scenario:
  N0 no field term; ND dispersion falling with B (sigma_i x exp(-0.178 (B - 2.4)), -30 % from 1.4 to 3.4 kG, Jha:
  scatter decreases with Bmax) and no mean effect; NL linear field term +3 per unit s per kG, no hinge;
  AJ Jha's quenching on the cell slopes, k s / (1 + (B / 2.9)^5.8) (their fit, n = 5.8, B0 = 2.9 kG); AH half of it;
  AK hinge -7 per unit s per kG above the node.
Seeds default_rng(36_900_000 + 10_000 * scenario + replicate) (docs/SEED_REGISTRY_ADDENDUM_20261207_BMAX.md).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bmax_a4_calibration.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bmax_a4_calibration.py --run --reps 500 --workers 6 --node 2.0 --out <dir>
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
import bq_bic_l1 as L1  # noqa: E402
import bq_d_l1 as Q  # noqa: E402
from sharpbl import bq_core as B, bq_cv as CV, bq_design as W  # noqa: E402

FIELD = ROOT / "reviews/BMAX_JHA_SCALE_20261207/CAMPO_JHA.csv"
TRUTH = ROOT / "reviews/BQ_D_HMI_OBSERVED_20261202/RESULT.json"
SEED = 36_900_000
SCEN = ["N0", "ND", "NL", "AJ", "AH", "AK"]
_G = {}


def support(frame, b, node):
    """Codex's A1 rule on covariate b (kG): boolean mask of the support sample."""
    lf = np.log10(frame.phi.to_numpy())
    keep = np.zeros(len(frame), bool)
    for (c, h), idx in frame.groupby(["cyc", "hemisphere"]).indices.items():
        bb, ll = b[idx], lf[idx]
        lo_f, hi_f = (bb >= node - 0.5) & (bb < node), (bb >= node) & (bb < node + 0.5)
        if lo_f.sum() < 5 or hi_f.sum() < 5:
            continue
        lo = max(np.quantile(ll[lo_f], .05), np.quantile(ll[hi_f], .05))
        hi = min(np.quantile(ll[lo_f], .95), np.quantile(ll[hi_f], .95))
        keep[idx[(ll >= lo) & (ll <= hi)]] = True
    return keep


def setup(node):
    if _G.get("node") == node:
        return _G
    d0 = L1.design(False)
    frame = W.design_frame()
    f = pd.read_csv(FIELD)
    m = frame[["HARPNUM", "T_REC"]].merge(f, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    if len(m) != d0.n or m.Bmax_jha_mdi_scale_G.isna().any():
        raise SystemExit("field covariate does not cover the design")
    b = m.Bmax_jha_mdi_scale_G.to_numpy() / 1000.0
    keep = support(frame, b, node)
    sub = CV.subset(d0, keep)
    d3 = Q.design_for(sub, "D3")
    bs = b[keep]
    base = dataclasses.replace(d3)
    base.X = np.hstack([d3.X, (sub.s * (bs - node))[:, None]])
    base.m = base.X.shape[1]
    base.vprior = np.full(base.m, np.inf)
    base0 = dataclasses.replace(d3)
    base0.X = d3.X.copy()
    base0.m = base0.X.shape[1]
    base0.vprior = np.full(base0.m, np.inf)
    alt = dataclasses.replace(base)
    alt.X = np.hstack([base.X, (sub.s * np.maximum(bs - node, 0.0))[:, None]])
    alt.m = alt.X.shape[1]
    alt.vprior = np.full(alt.m, np.inf)
    fit = json.loads(TRUTH.read_text())["fits"]["D3"]
    _G.clear()
    _G.update(node=node, keep=keep, sub=sub, d3=d3, base0=base0, base=base, alt=alt, b=bs, x=np.array(fit["x_hat"]), coef=np.array(fit["coefficients"]),
              n_above=int((bs >= node).sum()), n_below=int((bs < node).sum()))
    return _G


def simulate(g, scen, rng):
    d, x = g["d3"], g["x"]
    p = B.unpack(d, x)
    kcells = g["coef"][:4]
    s, bb, cell = d.s, g["b"], d.cell
    joy = kcells[cell] * s
    if scen == "AJ":
        joy = joy / (1.0 + (bb / 2.9) ** 5.8)
    elif scen == "AH":
        joy = joy * (1.0 - 0.5 * (1.0 - 1.0 / (1.0 + (bb / 2.9) ** 5.8)))
    mean = joy + d.X[:, 4] * g["coef"][4] + d.X[:, 5] * g["coef"][5]
    if scen == "NL":
        mean = mean + 3.0 * s * (bb - g["node"])
    if scen == "AK":
        mean = mean - 7.0 * s * np.maximum(bb - g["node"], 0.0)
    L = np.linalg.cholesky(np.array([[1.0, p["kappa"]], [p["kappa"], 1.0]]) * p["sigma_x"] ** 2 + 1e-12 * np.eye(2))
    u = np.zeros((d.n_t, 2))
    u[0] = L @ rng.standard_normal(2)
    a = math.sqrt(1.0 - p["phi"] ** 2)
    for t in range(1, d.n_t):
        u[t] = p["phi"] * u[t - 1] + a * (L @ rng.standard_normal(2))
    fam = p["sigma_f"] * rng.standard_normal(int(d.fam.max()) + 1)
    sig = p["sigma0"] * np.exp(p["q"] * d.lphi)
    if scen == "ND":
        sig = sig * np.exp(-0.178 * (bb - 2.4))
    return mean + u[d.t, d.h] + fam[d.fam] + sig * rng.standard_normal(d.n)


def profile_fit(d, y, starts):
    ev = Q.evaluate_factory(d, y, False)
    best = None
    for s0 in starts:
        try:
            r = minimize(lambda z: -ev(z)[0], s0, method="L-BFGS-B", bounds=L1.BOUNDS)
        except (np.linalg.LinAlgError, ValueError, FloatingPointError):
            continue
        if np.isfinite(r.fun) and (best is None or r.fun < best.fun):
            best = r
    if best is None:
        return None
    ll, st, sy, _ = ev(best.x)
    return dict(ll=float(ll), coef=np.asarray(st, float), x=best.x, ok=bool(best.success))


def last_coefs(d, x, y, k=1):
    import copy
    dd = copy.copy(d)
    dd.vprior = np.full(d.m, 1e8)
    _, st, cov = B.loglik(dd, x, y, return_post=True)
    return np.asarray(st[-k:], float), np.asarray(cov[-k:, -k:], float)


def hinge_se(d, x, y):
    import copy
    dd = copy.copy(d)
    dd.vprior = np.full(d.m, 1e8)                          # near-flat prior: GLS coefficient and SE
    _, st, cov = B.loglik(dd, x, y, return_post=True)
    return float(st[-1]), float(math.sqrt(cov[-1, -1]))


def one(task):
    scen, r, node = task
    g = setup(node)
    seed = SEED + 10_000 * SCEN.index(scen) + r
    y = simulate(g, scen, np.random.default_rng(seed))
    lb = np.array([b[0] + 0.05 for b in L1.BOUNDS]); ub = np.array([b[1] - 0.05 for b in L1.BOUNDS])
    starts = [np.clip(g["x"], lb, ub)]
    fb = profile_fit(g["base"], y, starts)
    fa = profile_fit(g["alt"], y, [fb["x"]] + starts) if fb else None
    if fb is None or fa is None:
        return dict(scen=scen, rep=r, seed=seed, status="non_valido")
    lr = 2.0 * (fa["ll"] - fb["ll"])
    h, hse = hinge_se(g["alt"], fa["x"], y)
    n = g["sub"].n
    out = dict(scen=scen, rep=r, seed=seed, node=node, status="valido", lr=lr, h=h, h_se=hse, z=h / hse,
               r1=bool(lr > 3.84 and h < 0), r2=bool(lr > math.log(n) and h < 0), ok=fb["ok"] and fa["ok"])
    if _G.get("v2"):
        f0 = profile_fit(g["base0"], y, starts)
        if f0 is None:
            return dict(out, status="non_valido")
        lr_lin, lr_joint = 2.0 * (fb["ll"] - f0["ll"]), 2.0 * (fa["ll"] - f0["ll"])
        (lin,), _ = last_coefs(g["base"], fb["x"], y, 1)
        (l2, h2), _ = last_coefs(g["alt"], fa["x"], y, 2)
        change = 1.5 * l2 + 1.5 * h2                      # slope change at B = node + 1.5 kG relative to the node
        out.update(lr_lin=lr_lin, lin=float(lin), lr_joint=lr_joint, change_15=float(change),
                   r3=bool(lr_lin > 3.84 and lin < 0), r4=bool(lr_joint > 5.99 and change < 0), ok=out["ok"] and f0["ok"])
    return out


def summarize(rows):
    out = {}
    for s in SCEN:
        R = [o for o in rows if o["scen"] == s]
        V = [o for o in R if o["status"] == "valido"]
        if not V:
            continue
        n = len(V)
        extra = {k: sum(o[k] for o in V) / n for k in ("r3", "r4") if k in V[0]}
        if "lin" in V[0]:
            extra.update(lin_mean=float(np.mean([o["lin"] for o in V])), change_15_mean=float(np.mean([o["change_15"] for o in V])))
        out[s] = dict(n=len(R), valid=n, r1=sum(o["r1"] for o in V) / n, r2=sum(o["r2"] for o in V) / n, **extra,
                      h_mean=float(np.mean([o["h"] for o in V])), h_sd=float(np.std([o["h"] for o in V], ddof=1)) if n > 1 else None,
                      h_se_mean=float(np.mean([o["h_se"] for o in V])), converged=sum(o["ok"] for o in V) / n)
    return out


def run(out, reps, workers, node, v2=False, scen=None):
    import multiprocessing as mp
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    setup(node)
    _G["v2"] = v2
    g = _G
    meta = dict(node=node, n=int(g["sub"].n), n_above=g["n_above"], n_below=g["n_below"], reps=reps, scenarios=SCEN, seed=SEED)
    (out / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    tasks = [(s, r, node) for r in range(reps) for s in (scen or SCEN)]
    rows = []
    with mp.get_context("fork").Pool(workers) as pool, (out / "REPS.jsonl").open("w") as fh:
        for o in pool.imap_unordered(one, tasks, chunksize=2):
            fh.write(json.dumps(o) + "\n")
            fh.flush()
            rows.append(o)
    s = summarize(rows)
    (out / "SUMMARY.json").write_text(json.dumps(dict(meta=meta, scenarios=s), indent=1) + "\n")
    print(json.dumps(s, indent=1))


def selftest():
    for node in (2.0, 2.5):
        g = setup(node)
        print(f"node {node}: support n {g['sub'].n} (below {g['n_below']}, above {g['n_above']}); base m {g['base'].m}, alt m {g['alt'].m}; "
              f"rank alt {np.linalg.matrix_rank(g['alt'].X)}")
    g = setup(2.0)
    t0 = time.time()
    res = [one((s, 9999, 2.0)) for s in ("N0", "AJ")]
    print(json.dumps(res), f"{(time.time() - t0) / 2:.1f} s per replicate")
    again = one(("N0", 9999, 2.0))
    ok = again["lr"] == res[0]["lr"] and all(r["status"] == "valido" for r in res) and np.linalg.matrix_rank(g["alt"].X) == g["alt"].m
    print("reproducible, valid, full rank:", ok)
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    gr = ap.add_mutually_exclusive_group(required=True)
    gr.add_argument("--selftest", action="store_true")
    gr.add_argument("--run", action="store_true")
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--node", type=float, default=2.0)
    ap.add_argument("--v2", action="store_true", help="also the tests against D3 alone (R3, R4)")
    ap.add_argument("--scen", nargs="*")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    run(a.out, a.reps, a.workers, a.node, a.v2, a.scen)
