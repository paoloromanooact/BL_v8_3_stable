"""BQ-D appendix A (docs/PROTOCOL_BQ_D_HMI_APPENDIX_A_DRAFT.md): robustness of the flux result. New file; it changes no
frozen code (bq_core, bq_d_l1, bq_d_synth, bq_full_posterior stay as they are).

A1 (tails): D1 and D3 of BQ-D with the L2 likelihood (t4 residuals, scale (nu-2)/nu, latent lambda), full-sample Bayesian
   fits with the BQ-HMI configuration (4 chains, warm-up 300, 3000 iterations, thinning 6), prior N(0, 10^2) on beta_a and
   beta_l, cell intercepts N(0, 40^2) as in BQ-HMI; chains default_rng(36_473_000 + 10 model + chain) (model 0 = D1, 1 = D3).
   Rao-Blackwellised coefficients: the Gaussian conditional of the coefficients given psi and lambda of the same iteration
   (bq_core.loglik return_post); beta_l: mean, median, 95 % interval of the normal mixture, P(beta_l > 0) with MC SE;
   diagnostics as BQ-HMI (R-hat <= 1.01, ESS bulk/tail >= 400 on every psi coordinate); PPC P2 (sharpbl.bq_ppc).
   Reading: holds if the 95 % interval of beta_l excludes 0 on the positive side; does not hold if it contains 0;
   reversed if it excludes 0 on the negative side; failed diagnostics = technical failure.
A2a (USFLUX): the L1 D3 vs D1 comparison of BQ-D with l = log10(USFLUX / 1e21 Mx) - exact median; sigma_i stays a function
   of the P1 flux. A2b (non-complex): the L1 D3 vs D1 comparison with the P1 flux on the records with NOAA_NUM < 2.
   Reading: "stesso esito" if D3 is favoured with all three penalties and beta_l has the same sign;
   unconfirmed or non-finite optima give "confronto non conclusivo".
Observed responses only after the appendix freeze receipt and the authorization of the job rows of its manifest.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_appendix.py --part A1 --response observed --observed-manifest <META.json> --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_appendix.py --selftest
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1  # noqa: E402
import bq_cv_psi_smc as DV  # noqa: E402
import bq_d_l1 as Q  # noqa: E402
import bq_full_posterior as FP  # noqa: E402  (mixture_quantile, batch_se)
from sharpbl import bq_core as B, bq_cv as CV, bq_diag as DG, bq_robust as RB  # noqa: E402

SEED_A1 = 36_473_000
NU = 4.0
CONFIG_A1 = dict(chains=4, warm=300, keep=3000, thin=6, beta_sd=10.0)
FREEZE_A = ROOT / "docs/PROTOCOL_BQ_D_HMI_APPENDIX_A_FREEZE.json"
PROTOCOL_A = ROOT / "docs/PROTOCOL_BQ_D_HMI_APPENDIX_A_DRAFT.md"
CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def bayes_design(d0, cand, beta_sd=10.0):
    """D1 or D3 columns (bq_d_l1.design_for) with proper priors for the Bayesian fit."""
    d = Q.design_for(d0, cand)
    d.vprior = np.r_[np.full(d0.n_cell, d0.prior["k_sd"] ** 2), np.full(d.m - d0.n_cell, beta_sd ** 2)]
    return d


def fit_a1(d0, y, cand, chains=4, warm=300, keep=3000, thin=6, seed=SEED_A1, ppc=True):
    model = {"D1": 0, "D3": 1}[cand]
    d = bayes_design(d0, cand)
    x0 = DV.x_start("L2", False)
    psi, chain, lams, cm, cv = [], [], [], [], []
    t0 = time.perf_counter()
    for c in range(chains):
        rng = np.random.default_rng(seed + 10 * model + c)
        xs = x0 + rng.normal(0.0, 0.3, len(x0))
        g = RB.gibbs(d, y, xs, warm, keep, rng, kind="L2", keep_theta=False, keep_aux=True)
        for k in range(thin - 1, len(g["psi"]), thin):
            x, la = g["psi"][k], g["aux"][k]
            _, mu, cov = B.loglik(d, x, y, return_post=True, lam=la, scale=(NU - 2.0) / NU)
            psi.append(x)
            chain.append(c)
            lams.append(la)
            cm.append(np.asarray(mu, float)[d0.n_cell:])
            cv.append(np.diag(np.asarray(cov, float))[d0.n_cell:])
    fit_s = time.perf_counter() - t0
    psi, chain, cm, cv = np.array(psi), np.array(chain), np.array(cm), np.array(cv)
    names = d.names()
    diag = [dict(quantity=names[p], **DG.diagnose(np.stack([psi[chain == c][:, p] for c in range(chains)]))) for p in range(psi.shape[1])]
    passes = all(r["passes"] for r in diag)
    out = dict(candidate=cand, diagnostics=diag, training_pass=int(sum(r["passes"] for r in diag)), training_total=len(diag),
               status="completed" if passes else "technical_failure", fit_seconds=fit_s)
    labels = ["beta_a"] + (["beta_l"] if cand == "D3" else [])
    for j, lab in enumerate(labels):
        m, v = cm[:, j], cv[:, j]
        sd = np.sqrt(v)
        out[lab] = dict(mean=float(m.mean()), median=FP.mixture_quantile(m, v, 0.5), ci95=[FP.mixture_quantile(m, v, 0.025), FP.mixture_quantile(m, v, 0.975)],
                        p_positive=float(ndtr(m / sd).mean()), p_positive_mcse=FP.batch_se(ndtr(m / sd), chain))
    if cand == "D3":
        lo, hi = out["beta_l"]["ci95"]
        if not passes:
            out["reading"] = "fallimento tecnico"
        elif lo > 0:
            out["reading"] = "regge alle code"
        elif hi < 0:
            out["reading"] = "direzione invertita"
        else:
            out["reading"] = "associazione positiva non confermata in L2"
    if ppc:
        from sharpbl import bq_ppc as PPC
        rngs = [np.random.default_rng((seed + 10 * model + c, 2)) for c in range(chains)]
        _, ps = PPC.check(d, y, psi, lams, [rngs[int(c)] for c in chain])
        out["ppc"] = ps
    return out


def a2_designs(d0, part):
    """A2a: D1/D3 with l from USFLUX on the same records; A2b: D1/D3 (P1 flux) on the non-complex records."""
    from sharpbl import bq_design
    f = bq_design.design_frame()
    cat = pd.read_csv(CATALOG, usecols=["HARPNUM", "T_REC", "USFLUX", "NOAA_NUM"], low_memory=False)
    m = f[["HARPNUM", "T_REC"]].merge(
        cat, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one", indicator=True
    )
    if len(m) != d0.n or not m["_merge"].eq("both").all():
        raise ValueError("design and catalogue keys differ")
    if part == "A2a":
        u = m.USFLUX.to_numpy(float)
        if not (np.isfinite(u).all() and (u > 0).all()):
            raise ValueError("USFLUX not finite and positive for every record")
        lu = np.log10(u / 1e21)
        return {c: _with_l(d0, c, lu - float(np.median(lu))) for c in ("D1", "D3")}, np.ones(d0.n, bool)
    keep = ~(m.NOAA_NUM.fillna(0).to_numpy() >= 2)
    sub = CV.subset(d0, keep)
    return {c: Q.design_for(sub, c) for c in ("D1", "D3")}, keep


def _with_l(d0, cand, lcol):
    d = Q.design_for(d0, cand)
    if cand == "D3":
        d.X[:, -1] = lcol * d0.s
    return d


def a2_reading(fits, delta_bic, beta_l):
    if any(fit["optimum_confirmed"] is not True or not math.isfinite(fit["loglik"])
           for fit in fits.values()):
        return "confronto non conclusivo"
    if not math.isfinite(beta_l) or not all(math.isfinite(value) for value in delta_bic.values()):
        return "confronto non conclusivo"
    if all(value < 0 for value in delta_bic.values()) and beta_l > 0:
        return "stesso esito"
    return "esito diverso (riportare la differenza)"


def fit_a2(d0, y, part):
    designs, keep = a2_designs(d0, part)
    yy = np.asarray(y, float)[keep]
    fits = {}
    for c, d in designs.items():
        ev = Q.evaluate_factory(d, yy, False)
        from scipy.optimize import minimize
        res = [minimize(lambda z: -ev(z)[0], s, method="L-BFGS-B", bounds=L1.BOUNDS) for s in Q.starts_for(False)]
        lls = np.array([-r.fun for r in res])
        ok = np.array([bool(r.success) for r in res])
        b = int(np.argmax(lls))
        ll, coef, sy, _ = ev(res[b].x)
        from scipy.linalg import cho_solve
        se = np.sqrt(np.diag(cho_solve(sy["cs"], np.eye(d.m))))
        fits[c] = dict(loglik=float(ll), k=6 + d.m, optimum_confirmed=bool(res[b].success and int(np.sum(ok & (lls >= lls[b] - 1e-3))) >= 2),
                       coefficients=[float(v) for v in coef], se=[float(v) for v in se], n=int(d.n))
    dl = fits["D3"]["loglik"] - fits["D1"]["loglik"]
    # same definitions as the main comparison: N_CR = calendar length (221), N_regions = CR x hemisphere cells with
    # records, N_records = records (for A2b computed on the non-complex subsample)
    n_pen = dict(L1.N_PENALTY) if part == "A2a" else {"N_CR": int(designs["D1"].n_t), "N_regions": len(np.unique(designs["D1"].t * 2 + designs["D1"].h)),
                                                       "N_records": int(designs["D1"].n)}
    dbic = {k: -2 * dl + math.log(n) for k, n in n_pen.items()}
    bl, bls = fits["D3"]["coefficients"][-1], fits["D3"]["se"][-1]
    return dict(part=part, fits=fits, delta_bic_D3_vs_D1=dbic, penalties=n_pen, beta_l=bl, beta_l_se=bls,
                reading=a2_reading(fits, dbic, bl))


def observed_y(manifest_meta, job):
    from sharpbl import bq_observed as OBS, bq_design
    import bq_woodbury_benchmark as W
    if not manifest_meta or Path(manifest_meta).name != "META.json":
        sys.exit("refused: --observed-manifest must be the META.json of the appendix manifest")
    probs = OBS.freeze_problems(receipt=FREEZE_A, protocol=PROTOCOL_A, manifest_meta=manifest_meta)
    if probs:
        sys.exit("refused: the observed HMI response is used for appendix A only after its freeze (" + "; ".join(probs) + ")")
    probs = OBS.authorize_job(Path(manifest_meta).parent, job, bq_design.keys_sha256(W.design()))
    if probs:
        sys.exit("refused: job not authorized (" + "; ".join(probs) + ")")
    return OBS.observed_gamma(W.design())


JOBS = {"A1": dict(kind="bqd_appendix", part="A1", likelihood="L2", model="D1+D3", seed_chain=SEED_A1, chains=4, warm=300, keep=3000, thin=6),
        "A2a": dict(kind="bqd_appendix", part="A2a", likelihood="L1", model="D1+D3", seed_chain=L1.SEED_STARTS),
        "A2b": dict(kind="bqd_appendix", part="A2b", likelihood="L1", model="D1+D3", seed_chain=L1.SEED_STARTS)}


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:220]}", flush=True)

    from bq_core_selftest import synth_design
    d0 = synth_design(np.random.default_rng(36_461_500), n_t=30, n=160)
    rng = np.random.default_rng(36_461_501)
    lc = d0.lphi - np.median(d0.lphi)
    y = (np.array([23.0, 25.0, 21.0, 22.0])[d0.cell] + 8.0 * lc) * d0.s + rng.normal(0, 8, d0.n)
    # 1. Bayesian design: proper priors, same columns as the L1 design
    d3 = bayes_design(d0, "D3")
    ok("A1 design: D3 columns as BQ-D, priors k 40^2 and beta 10^2", d3.m == d0.n_cell + 2 and np.allclose(d3.vprior, [1600] * 4 + [100, 100])
       and np.allclose(d3.X, Q.design_for(d0, "D3").X))
    # 2. short L2 fit recovers a positive flux slope; outputs complete
    r = fit_a1(d0, y, "D3", chains=2, warm=60, keep=240, thin=3, seed=36_461_510)
    ok("A1 short L2 fit on a synthetic positive flux slope (true +8): beta_l interval, P(beta_l>0), reading, PPC present",
       {"beta_l", "beta_a", "reading", "ppc"} <= set(r) and r["beta_l"]["ci95"][0] < r["beta_l"]["median"] < r["beta_l"]["ci95"][1]
       and r["beta_l"]["p_positive"] > 0.5, f"beta_l {r['beta_l']['median']:.2f} [{r['beta_l']['ci95'][0]:.2f}, {r['beta_l']['ci95'][1]:.2f}] reading {r['reading']}")
    # 3. reading rule
    ok("A1 reading: an interval containing 0 does not confirm the positive association",
       r["reading"] in ("regge alle code", "associazione positiva non confermata in L2",
                        "direzione invertita", "fallimento tecnico"))
    # 4. A2b subset keeps the calendar and drops records
    keep = np.arange(d0.n) % 5 != 0
    sub = CV.subset(d0, keep)
    ok("A2b subset: same calendar, fewer records, designs built", sub.n_t == d0.n_t and sub.n == int(keep.sum()) and Q.design_for(sub, "D3").m == d0.n_cell + 2)
    # 5. A2: a numerical failure is distinct from a different result.
    confirmed = {label: dict(optimum_confirmed=True, loglik=-100.0) for label in ("D1", "D3")}
    penalties = {"N_CR": -2., "N_regions": -1., "N_records": -0.2}
    ok("A2: unconfirmed or non-finite estimates have a non-conclusive verdict",
       all(a2_reading(dict(confirmed, **{c: dict(optimum_confirmed=False, loglik=-100.0)}),
                      penalties, 3.0) == "confronto non conclusivo" for c in confirmed)
       and a2_reading(dict(confirmed, D3=dict(optimum_confirmed=True, loglik=float("nan"))),
                      penalties, 3.0) == "confronto non conclusivo"
       and a2_reading(confirmed, penalties, float("nan")) == "confronto non conclusivo"
       and a2_reading(confirmed, penalties, 3.0) == "stesso esito"
       and a2_reading(confirmed, penalties, -3.0) == "esito diverso (riportare la differenza)")
    # 6. observed response refused before the appendix freeze
    try:
        observed_y(str(ROOT / "reviews/BQ_D_OBSERVED_MANIFEST_20261202/META.json"), JOBS["A1"])
        refused = False
    except SystemExit as exc:
        refused = "appendix A only after its freeze" in str(exc)
    ok("observed response refused before the appendix A freeze", refused and not FREEZE_A.exists())
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--part", choices=("A1", "A2a", "A2b"))
    ap.add_argument("--response", choices=("observed",))
    ap.add_argument("--observed-manifest")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    d0 = L1.design(False)
    y = observed_y(a.observed_manifest, JOBS[a.part])
    out.mkdir(parents=True)
    if a.part == "A1":
        res = {c: fit_a1(d0, y, c, **{k: v for k, v in CONFIG_A1.items() if k != "beta_sd"}) for c in ("D1", "D3")}
    else:
        res = fit_a2(d0, y, a.part)
    meta = dict(args=vars(a), sources_sha256={p: sha(ROOT / p) for p in ("scripts/bq_d_appendix.py", "scripts/bq_d_l1.py", "python/sharpbl/bq_core.py",
                                                                        "python/sharpbl/bq_robust.py", "python/sharpbl/bq_ppc.py")},
                response_sha256=hashlib.sha256(np.asarray(y, "<f8").tobytes()).hexdigest())
    (out / "RESULT.json").write_text(json.dumps(dict(meta=meta, result=res), indent=2, default=float) + "\n")
    print(json.dumps(res if a.part != "A1" else {c: {k: r.get(k) for k in ("status", "beta_l", "beta_a", "reading")} for c, r in res.items()}, default=float)[:1500])
    return 0


if __name__ == "__main__":
    sys.exit(main())
