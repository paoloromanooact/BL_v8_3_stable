"""BQ-D on HMI, L1 (Gaussian ML) comparison of the phase-1 candidates (draft docs/PROTOCOL_BQ_D_HMI_DRAFT.md, rev. 1).

New file: it does not change bq_core.py nor the files in the BQ-HMI freeze receipt (bq_bic_l1.py, bq_l1_profile.py).

Candidates (mean tilt = sum of columns x sin(lat); same base as BQ-HMI: cycle x hemisphere intercepts k_(c,h), AR(1)
states, family effects, Gaussian individual residual with sigma_i = sigma0 exp(q * log10(Phi/1e21 Mx))):
- D0: k_(c,h)                          (k = 6 + 4)
- D1: + beta_a * a                     (k = 6 + 5)   a = hemispheric activity - 1 (as BQ-HMI)
- D2: + beta_l * l                     (k = 6 + 5)   l = log10(Phi/1e21 Mx) - median (exact median of the design)
- D3: + beta_a * a + beta_l * l        (k = 6 + 6)
- D6: D1 + dispersion floor: var_i = sigma_a^2 + sigma_i^2 (k = 7 + 5). Implemented through the per-record precision
  multiplier of bq_core._system: lam_i = sigma_i^2 / (sigma_i^2 + sigma_a^2) gives exactly that variance. The floor is
  parametrised by log sigma_a; sigma_a -> 0 is at the bound (no formal BIC for D6 vs D1).
Coefficients profiled by GLS (flat prior), covariance parameters by L-BFGS-B within the BQ-HMI bounds (+ log sigma_a in
[-7, 5]); 20 starts from default_rng(36_468_000) (the BQ-HMI starts; for D6 the floor start is log 2, -1 and 0.5
alternately); optimum confirmed if >= 2 successful starts reach the best within 1e-3; bound flags as BQ-HMI.
Comparisons (draft §4): main D3 vs D1 (Delta BIC with N_CR, N_regions, N_records; detection = all three favour D3; sign
of beta_l reported: negative = direction of local quenching, positive = opposite direction); descriptive D2 vs D0,
D3 vs D2; D6 vs D1: Delta loglik and sigma_a only. Tercile check (fixed before the fits, draft §3): fraction of
standardised residuals |r| > 3 per tercile of flux for D1 and D6 (shared part averaged over 200 latent draws at the ML
parameters, default_rng(36_471_900)).

Responses: synthetic generators of the BQ-D synthetic tests (draft §5) or the observed HMI response only after the
BQ-D freeze receipt and the job authorization.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_l1.py --response synth --gen G_l --rep 0 --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_l1.py --selftest
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1  # noqa: E402  (design, bounds, starts, penalties: read only)
import bq_cv_psi_smc as DV  # noqa: E402
import bq_identifiability_pilot as IP  # noqa: E402
from sharpbl import bq_core as B  # noqa: E402

CANDIDATES = ("D0", "D1", "D2", "D3", "D6")
BOUND_FLOOR = (-7.0, 5.0)
SEED_RESP_D = 36_471_000                     # synthetic responses: + 100 * generator index + rep (docs/SEED_REGISTRY.md)
SEED_TAILS = 36_471_900
# generators of the synthetic tests (draft §5): one true term at a time
GENERATORS = {"G_none": dict(beta_a=0.0, beta_l=0.0, floor=0.0),
              "G_a": dict(beta_a=-5.0, beta_l=0.0, floor=0.0),
              "G_l": dict(beta_a=0.0, beta_l=-5.0, floor=0.0),
              "G_l_small": dict(beta_a=0.0, beta_l=-2.5, floor=0.0),
              "G_floor": dict(beta_a=0.0, beta_l=0.0, floor=10.0)}
TOL_SAME, BOUND_EPS = 1e-3, 0.01


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ell(d0):
    return d0.lphi - float(np.median(d0.lphi))


def design_for(d0, cand):
    """Design with the candidate's columns (cell intercepts x s, then a x s and/or l x s); flat prior (GLS)."""
    d = dataclasses.replace(d0, with_beta=False, with_v=False)
    cols = [d.X]
    if cand in ("D1", "D3", "D6"):
        cols.append((d.a * d.s)[:, None])
    if cand in ("D2", "D3"):
        cols.append((ell(d0) * d.s)[:, None])
    d.X = np.hstack(cols)
    d.m = d.X.shape[1]
    d.vprior = np.full(d.m, np.inf)
    return d


def evaluate_factory(d, y, floor):
    """Profile log-likelihood (GLS coefficients) for covariance parameters x (6, or 7 with the floor)."""
    y = np.asarray(y, float)

    def evaluate(x):
        x = np.asarray(x, float)
        lam = None
        if floor:
            base = (math.exp(x[0]) * np.exp(x[1] * d.lphi)) ** 2
            lam = base / (base + math.exp(2 * x[6]))
        sy = B._system(d, x[:6], y, lam=lam)
        logdet = np.log(sy["D"]).sum() + sy["ldK"] + sy["ldf"] + 2 * np.log(sy["cb"][-1]).sum()
        quad = y @ (sy["w"] * y) - sy["quad_f"] - sy["bx"] @ sy["Sx_b"] - sy["r"] @ sy["st"]
        return float(-0.5 * (d.n * B.LOG2PI + logdet + quad)), np.asarray(sy["st"], float), sy, lam
    return evaluate


def starts_for(floor):
    rng = np.random.default_rng(L1.SEED_STARTS)
    x0 = DV.x_start("L1", False)
    st = [x0] + [x0 + rng.normal(0.0, 0.5, len(x0)) for _ in range(L1.N_STARTS - 1)]
    st = [np.clip(s, [b[0] + 0.05 for b in L1.BOUNDS], [b[1] - 0.05 for b in L1.BOUNDS]) for s in st]
    if floor:
        st = [np.r_[s, (math.log(2.0), -1.0, 0.5)[i % 3]] for i, s in enumerate(st)]
    return st


def fit(d0, y, cand):
    floor = cand == "D6"
    d = design_for(d0, cand)
    ev = evaluate_factory(d, y, floor)
    bounds = list(L1.BOUNDS) + ([BOUND_FLOOR] if floor else [])
    res = [minimize(lambda z: -ev(z)[0], s, method="L-BFGS-B", bounds=bounds) for s in starts_for(floor)]
    lls = np.array([-r.fun for r in res])
    ok = np.array([bool(r.success) for r in res])
    best = int(np.argmax(lls))
    xb = res[best].x
    ll, coef, sy, lam = ev(xb)
    near = int(np.sum(ok & (lls >= lls[best] - TOL_SAME)))
    names = d.names() + (["log_sigma_a"] if floor else [])
    at_bound = [names[i] for i, (lo, hi) in enumerate(bounds) if xb[i] - lo < BOUND_EPS or hi - xb[i] < BOUND_EPS]
    from scipy.linalg import cho_solve
    cov = cho_solve(sy["cs"], np.eye(d.m))
    out = dict(candidate=cand, loglik=float(ll), k=len(bounds) + d.m, starts_loglik=[float(v) for v in lls], starts_success=ok.tolist(),
               starts_within_tol=near, optimum_confirmed=bool(near >= 2 and res[best].success), x_hat=[float(v) for v in xb],
               at_bound=at_bound, coefficients=[float(v) for v in coef], se=[float(v) for v in np.sqrt(np.diag(cov))])
    if cand in ("D1", "D3", "D6"):
        out["beta_a"] = out["coefficients"][4]
        out["beta_a_se"] = out["se"][4]
    if cand in ("D2", "D3"):
        out["beta_l"] = out["coefficients"][-1]
        out["beta_l_se"] = out["se"][-1]
    if floor:
        out["sigma_a"] = float(math.exp(xb[6]))
    return out, d, xb, lam


def tails_by_tercile(d, xb, y, lam, floor):
    """Fraction of |r| > 3 per flux tercile; r = (y - mean of 200 latent draws) / model SD of the record."""
    rng = np.random.default_rng(SEED_TAILS)
    mean = np.mean([B.draw_latents(d, xb[:6], y, rng, lam=lam)[4] for _ in range(200)], axis=0)
    sd = math.exp(xb[0]) * np.exp(xb[1] * d.lphi)
    if floor:
        sd = np.sqrt(sd ** 2 + math.exp(2 * xb[6]))
    r = (np.asarray(y, float) - mean) / sd
    q1, q2 = np.quantile(d.lphi, [1 / 3, 2 / 3])
    return {lab: float(np.mean(np.abs(r[m]) > 3)) for lab, m in (("low", d.lphi <= q1), ("mid", (d.lphi > q1) & (d.lphi <= q2)),
                                                                   ("high", d.lphi > q2))}


def simulate(d0, gen, rep):
    """Pilot generator (bq_identifiability_pilot TRUE parameters, Gaussian residuals) plus the BQ-D terms."""
    g = GENERATORS[gen]
    rng = np.random.default_rng(SEED_RESP_D + 100 * list(GENERATORS).index(gen) + rep)
    T = IP.TRUE
    D = dict(t=d0.t, h=d0.h, s=d0.s, a=d0.a, lphi=d0.lphi, cell=d0.cell, fam=d0.fam, n_t=d0.n_t)
    k = np.array(T["k"])[D["cell"]]
    u = IP.ar1(rng, D["n_t"], T["sigma_x"], T["phi"], T["kappa"])[D["t"], D["h"]]
    y = (k + g["beta_a"] * D["a"] + g["beta_l"] * ell(d0)) * D["s"] + u
    y = y + rng.standard_normal(D["fam"].max() + 1)[D["fam"]] * T["sigma_f"]
    sd = T["sigma0"] * np.exp(T["q"] * D["lphi"])
    sd = np.sqrt(sd ** 2 + g["floor"] ** 2)
    return y + sd * rng.standard_normal(len(y))


def compare(fits, n_pen):
    def dbic(a, b):                       # BIC_a - BIC_b
        return {k: -2 * (fits[a]["loglik"] - fits[b]["loglik"]) + (fits[a]["k"] - fits[b]["k"]) * math.log(n) for k, n in n_pen.items()}
    main = dbic("D3", "D1")
    det = all(v < 0 for v in main.values())
    sign = "nessuna" if not det else ("direzione del quenching locale" if fits["D3"]["beta_l"] < 0 else "direzione opposta al quenching")
    return dict(main_D3_vs_D1=main, flux_detected=bool(det), detected_direction=sign,
                D2_vs_D0=dbic("D2", "D0"), D3_vs_D2=dbic("D3", "D2"), D1_vs_D0=dbic("D1", "D0"),
                D6_vs_D1_delta_loglik=fits["D6"]["loglik"] - fits["D1"]["loglik"], sigma_a=fits["D6"]["sigma_a"],
                optima_confirmed=all(f["optimum_confirmed"] for f in fits.values()),
                at_bound={c: f["at_bound"] for c, f in fits.items() if f["at_bound"]})


def run(d0, y, n_pen, with_tails=True):
    fits, extra = {}, {}
    for c in CANDIDATES:
        fits[c], d, xb, lam = fit(d0, y, c)
        if with_tails and c in ("D1", "D6"):
            extra[c] = tails_by_tercile(d, xb, y, lam, c == "D6")
    out = dict(fits=fits, comparisons=compare(fits, n_pen))
    if extra:
        out["tails_by_flux_tercile"] = extra
    return out


FREEZE_D = ROOT / "docs/PROTOCOL_BQ_D_HMI_FREEZE.json"            # does not exist until the BQ-D freeze
PROTOCOL_D = ROOT / "docs/PROTOCOL_BQ_D_HMI_DRAFT.md"
JOB = dict(kind="bqd_l1", likelihood="L1", model="D0+D1+D2+D3+D6", v="none", seed_chain=L1.SEED_STARTS, chain_stride=L1.N_STARTS)


def observed_response(manifest_meta):
    """Observed HMI tilts only after the BQ-D freeze receipt (its own protocol, manifest and code hashes) and the
    authorization of the bqd_l1 job row of the BQ-D manifest."""
    from sharpbl import bq_observed as OBS, bq_design
    import bq_woodbury_benchmark as W
    if not manifest_meta:
        sys.exit("refused: --observed-manifest (META.json of the BQ-D manifest) is required")
    probs = OBS.freeze_problems(receipt=FREEZE_D, protocol=PROTOCOL_D, manifest_meta=manifest_meta)
    if probs:
        sys.exit("refused: the observed HMI response is used for BQ-D only after the BQ-D freeze (" + "; ".join(probs) + ")")
    probs = OBS.authorize_job(Path(manifest_meta).parent, JOB, bq_design.keys_sha256(W.design()))
    if probs:
        sys.exit("refused: job not authorized (" + "; ".join(probs) + ")")
    return OBS.observed_gamma(W.design())


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}")

    from bq_core_selftest import dense_cov, synth_design
    from scipy.linalg import cholesky, solve_triangular
    rng = np.random.default_rng(36_461_400)
    d0 = synth_design(rng, n_t=14, n=100)
    y = rng.normal(0, 20, d0.n)
    # 1. profile log-likelihood of D3 and of the floor = dense reference
    worst = 0.0
    for cand, x in (("D3", np.array([2.5, -0.15, 1.5, 0.5, 0.2, 1.3])), ("D6", np.array([2.5, -0.15, 1.5, 0.5, 0.2, 1.3, 2.0]))):
        d = design_for(d0, cand)
        ll, coef, _, _ = evaluate_factory(d, y, cand == "D6")(x)
        p = B.unpack(d, x[:6])
        C = dense_cov(d, p)
        if cand == "D6":
            C = C + np.diag(np.full(d.n, math.exp(2 * x[6])))
        L = cholesky(C, lower=True)
        wy, wX = solve_triangular(L, y, lower=True), solve_triangular(L, d.X, lower=True)
        cf = np.linalg.lstsq(wX, wy, rcond=None)[0]
        r = wy - wX @ cf
        ref = -0.5 * (d.n * B.LOG2PI + 2 * np.log(np.diag(L)).sum() + r @ r)
        worst = max(worst, abs(ll - ref), float(np.max(np.abs(coef - cf))))
    ok("profile log-likelihood and GLS coefficients of D3 (two extra columns) and D6 (dispersion floor) = dense covariance",
       worst < 1e-8, f"max deviation {worst:.1e}")
    # 2. columns: D3 has a*s and l*s with l centred at the exact median
    d3 = design_for(d0, "D3")
    ok("D3 columns: cells x s, a x s, l x s with l = log10 flux minus the exact median",
       np.allclose(d3.X[:, 4], d0.a * d0.s) and np.allclose(d3.X[:, 5], (d0.lphi - np.median(d0.lphi)) * d0.s) and d3.m == d0.n_cell + 2)
    # 3. floor limit: sigma_a -> 0 gives the D1 likelihood
    x6 = np.array([2.5, -0.15, 1.5, 0.5, 0.2, 1.3, -20.0])
    l1 = evaluate_factory(design_for(d0, "D1"), y, False)(x6[:6])[0]
    l6 = evaluate_factory(design_for(d0, "D6"), y, True)(x6)[0]
    ok("dispersion floor -> 0 reproduces D1", abs(l1 - l6) < 1e-8, f"{abs(l1 - l6):.1e}")
    # 4. generators on the small design: one true term at a time recovered by the fits
    with tempfile.TemporaryDirectory():
        out = {}
        for gen in ("G_none", "G_l"):
            yy = simulate(d0, gen, 0)
            out[gen] = run(d0, yy, {"N_CR": d0.n_t, "N_records": d0.n}, with_tails=False)
        ok("full candidate set fits on the small design; comparisons and signs reported", all("main_D3_vs_D1" in o["comparisons"] for o in out.values()),
           f"G_l beta_l {out['G_l']['fits']['D3']['beta_l']:.2f} +- {out['G_l']['fits']['D3']['beta_l_se']:.2f}")
    # 5. observed response refused before the BQ-D freeze
    try:
        observed_response(str(ROOT / "reviews/BQ_OBSERVED_MANIFEST_20261130_R3/META.json"))
        refused = False
    except SystemExit as exc:
        refused = "BQ-D freeze" in str(exc) or "not authorized" in str(exc)
    ok("observed HMI response refused before the BQ-D freeze receipt", refused and not FREEZE_D.exists())
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--response", choices=("synth", "observed"))
    ap.add_argument("--gen", choices=tuple(GENERATORS))
    ap.add_argument("--rep", type=int, default=0)
    ap.add_argument("--observed-manifest")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    d0 = L1.design(False)
    if a.response == "observed":
        y = observed_response(a.observed_manifest)
    else:
        y = simulate(d0, a.gen, a.rep)
    out.mkdir(parents=True)
    res = run(d0, y, L1.N_PENALTY)
    meta = dict(args=vars(a), sources_sha256={p: sha(ROOT / p) for p in ("scripts/bq_d_l1.py", "scripts/bq_bic_l1.py", "python/sharpbl/bq_core.py")},
                response_sha256=hashlib.sha256(np.asarray(y, "<f8").tobytes()).hexdigest())
    (out / "RESULT.json").write_text(json.dumps(dict(meta=meta, **res), indent=2) + "\n")
    c = res["comparisons"]
    print(json.dumps(dict(gen=a.gen, rep=a.rep, main=c["main_D3_vs_D1"], detected=c["flux_detected"], direction=c["detected_direction"],
                          beta_l=res["fits"]["D3"]["beta_l"], sigma_a=c["sigma_a"], confirmed=c["optima_confirmed"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
