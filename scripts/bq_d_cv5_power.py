"""Power of the out-of-sample comparison D3 - D1 with five temporal blocks (point B2 of the 7 Dec agreement), economical
L1 version: synthetic responses only, no observed tilt.

- Design: BQ-D sample S (bq_bic_l1.design, 2485 records), five contiguous CR blocks (bq_cv.cv_blocks(n_t, 5)), buffer 11
  CR, families of the verification block excluded from its training (bq_cv.cv_masks) = Codex's 5-block design (verify
  580 / 588 / 94 / 465 / 758, checked).
- Truth: the observed L1 D3 fit of BQ-D (reviews/BQ_D_HMI_OBSERVED_20261202/RESULT.json: covariance parameters x_hat and
  GLS coefficients), with the flux coefficient beta_l multiplied by k in {0, 1, 2, 3} (k = 0: D1 true).
- Per replicate and block, for D1 and D3 (bq_d_appendix.bayes_design: proper priors k ~ N(0, 40^2), beta ~ N(0, 10^2)):
  psi-hat = maximum of the training marginal likelihood (coefficients integrated; L-BFGS-B within bq_bic_l1.BOUNDS, start
  at the truth, then the fixed L1 start); score = log p(y_verify | y_train, psi-hat) = loglik(train + verify) -
  loglik(train), exact Gaussian. Gain = sum over blocks of score(D3) - score(D1).
- Seeds default_rng(base + 1000 k + r), base 36_830_000 with 5 blocks and 36_841_000 with 20 blocks
  (docs/SEED_REGISTRY_ADDENDUM_20261207_CV5.md). --blocks 20: same rule with 20 blocks (verification 7-218).
  --blocks 30: same rule with 30 blocks (verification 3-145, the B4-30 design), base 37_110_000
  (docs/SEED_REGISTRY_ADDENDUM_20261209_CV30.md).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv5_power.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv5_power.py --run --reps 200 --workers 6 --out <dir>
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
import bq_bic_l1 as L1  # noqa: E402
import bq_d_a3 as A3  # noqa: E402
import bq_d_appendix as APP  # noqa: E402
from sharpbl import bq_core as B, bq_cv as CV  # noqa: E402

TRUTH = ROOT / "reviews/BQ_D_HMI_OBSERVED_20261202/RESULT.json"
SEEDS = {5: 36_830_000, 20: 36_841_000, 30: 37_110_000}      # per number of blocks (seed addenda CV5, 20261209_CV30)
KS = (0, 1, 2, 3)
BUFFER = 11
EXPECTED_VERIFY = {5: [580, 588, 94, 465, 758]}
EXPECTED_RANGE = {20: (7, 218)}                             # min and max verification size, checked
_G = {"n_blocks": 5}


def setup():
    if "d0" in _G:
        return _G
    nb = _G["n_blocks"]
    d0 = L1.design(False)
    blocks = CV.cv_blocks(d0.n_t, nb)
    masks = [CV.cv_masks(d0, b, BUFFER) for b in blocks]
    nv = [int(v.sum()) for _, v in masks]
    if nb in EXPECTED_VERIFY and nv != EXPECTED_VERIFY[nb]:
        raise SystemExit("5-block verification counts differ from Codex's design")
    if nb in EXPECTED_RANGE and (min(nv), max(nv)) != EXPECTED_RANGE[nb]:
        raise SystemExit("20-block verification sizes differ from the checked design")
    if sum(nv) != d0.n:
        raise SystemExit("every record must be verified once")
    des = {c: APP.bayes_design(d0, c) for c in ("D1", "D3")}
    fit = json.loads(TRUTH.read_text())["fits"]["D3"]
    _G.update(d0=d0, masks=masks, des=des, x_true=np.array(fit["x_hat"]), coef=np.array(fit["coefficients"]))
    return _G


def simulate(d, x, beta, rng):
    """L1 working model on design d (with X): X beta + bivariate AR(1) by CR + family effect + flux-dependent noise."""
    p = B.unpack(d, x)
    L = np.linalg.cholesky(np.array([[1.0, p["kappa"]], [p["kappa"], 1.0]]) * p["sigma_x"] ** 2 + 1e-12 * np.eye(2))
    u = np.zeros((d.n_t, 2))
    u[0] = L @ rng.standard_normal(2)
    a = math.sqrt(1.0 - p["phi"] ** 2)
    for t in range(1, d.n_t):
        u[t] = p["phi"] * u[t - 1] + a * (L @ rng.standard_normal(2))
    b = p["sigma_f"] * rng.standard_normal(int(d.fam.max()) + 1)
    return d.X @ beta + u[d.t, d.h] + b[d.fam] + p["sigma0"] * np.exp(p["q"] * d.lphi) * rng.standard_normal(d.n)


def fit_train(dt, yt, starts):
    best = None
    for s in starts:
        try:
            r = minimize(lambda z: -B.loglik(dt, z, yt), s, method="L-BFGS-B", bounds=L1.BOUNDS)
        except (np.linalg.LinAlgError, ValueError, FloatingPointError):
            continue
        if np.isfinite(r.fun) and (best is None or r.fun < best.fun):
            best = r
    return best


def one(task):
    k, r = task
    g = setup()
    seed = SEEDS[g["n_blocks"]] + 1000 * k + r
    rng = np.random.default_rng(seed)
    beta = g["coef"].copy()
    beta[-1] *= k
    y = simulate(g["des"]["D3"], g["x_true"], beta, rng)
    starts = [np.clip(g["x_true"], [b[0] + 0.05 for b in L1.BOUNDS], [b[1] - 0.05 for b in L1.BOUNDS]),
              np.clip(A3.driver.x_start("L1", False), [b[0] + 0.05 for b in L1.BOUNDS], [b[1] - 0.05 for b in L1.BOUNDS])]
    t0 = time.time()
    out = dict(k=k, rep=r, seed=seed, n_blocks=g["n_blocks"], blocks=[])
    for i, (tr, ve) in enumerate(g["masks"]):
        row = dict(block=i)
        for c in ("D1", "D3"):
            d = g["des"][c]
            dt, dj = A3.subset(d, tr), A3.subset(d, tr | ve)
            f = fit_train(dt, y[tr], starts)
            if f is None or not f.success:
                row[c] = None
                continue
            row[c] = float(B.loglik(dj, f.x, y[tr | ve]) - B.loglik(dt, f.x, y[tr]))
        out["blocks"].append(row)
    ok = all(b["D1"] is not None and b["D3"] is not None for b in out["blocks"])
    out["complete"] = ok
    out["gain"] = float(sum(b["D3"] - b["D1"] for b in out["blocks"])) if ok else None
    out["seconds"] = time.time() - t0
    return out


def summarize(rows):
    res = {}
    for k in KS:
        R = [o for o in rows if o["k"] == k]
        G = np.array([o["gain"] for o in R if o["complete"]])
        if not len(G):
            continue
        per_block = np.array([[b["D3"] - b["D1"] for b in o["blocks"]] for o in R if o["complete"]])
        res[k] = dict(n=len(R), complete=int(len(G)), gain_mean=float(G.mean()), gain_sd=float(G.std(ddof=1)) if len(G) > 1 else None,
                      gain_mcse=float(G.std(ddof=1) / math.sqrt(len(G))) if len(G) > 1 else None,
                      p_gain_pos=float((G > 0).mean()), p_gain_gt2=float((G > 2).mean()), p_gain_gt4=float((G > 4).mean()),
                      block_gain_mean=per_block.mean(0).tolist(), block_gain_sd=per_block.std(0, ddof=1).tolist() if len(G) > 1 else None,
                      seconds_mean=float(np.mean([o["seconds"] for o in R])))
    return res


def run(out, reps, workers, n_blocks=5):
    import multiprocessing as mp
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    _G["n_blocks"] = n_blocks
    tasks = [(k, r) for r in range(reps) for k in KS]
    rows = []
    with mp.get_context("fork").Pool(workers, initializer=setup) as pool, (out / "REPS.jsonl").open("w") as fh:
        for o in pool.imap_unordered(one, tasks):
            fh.write(json.dumps(o) + "\n")
            fh.flush()
            rows.append(o)
    s = summarize(rows)
    (out / "SUMMARY.json").write_text(json.dumps(s, indent=1) + "\n")
    print(json.dumps(s, indent=1))


def selftest(n_blocks=5):
    _G["n_blocks"] = n_blocks
    g = setup()
    print("blocks verify", [int(v.sum()) for _, v in g["masks"]], "train", [int(t.sum()) for t, _ in g["masks"]])
    print("truth beta_l", g["coef"][-1], "x", np.round(g["x_true"], 3).tolist())
    o = one((1, 9999))
    print(json.dumps(o))
    o0 = one((0, 9999))
    print("k=0 gain", o0["gain"], "k=1 gain", o["gain"], "seconds", round(o["seconds"], 1))
    again = one((1, 9999))
    ok = again["gain"] == o["gain"] and o["complete"] and o0["complete"]
    print("reproducible and complete:", ok)
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--run", action="store_true")
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--blocks", type=int, default=5, choices=sorted(SEEDS))
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest(a.blocks) else 1)
    run(a.out, a.reps, a.workers, a.blocks)
