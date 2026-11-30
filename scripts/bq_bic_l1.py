"""BQ-HMI: Gaussian (L1) maximum-likelihood comparison M0 vs MQ, the main BIC of the draft (§6bis, rev. 6).

Likelihood: the Gaussian marginal density of the same records with the random effects (AR(1) states u, family effects)
integrated and the fixed coefficients (four cycle x hemisphere intercepts, and beta for MQ) profiled by GLS
(scripts/bq_l1_profile.py, Codex's prototype verified against the dense covariance). The six covariance parameters
(log sigma0, q, log sigma_x, z_phi, z_kappa, log sigma_f) are maximised with L-BFGS-B inside fixed bounds; no v.
k0 = 10, kQ = 11.

Optimum checks inside the run (Codex, 30 Nov): 20 starts (the CV driver start and 19 perturbations N(0, 0.5) from
numpy default_rng(36_468_000)); the optimum is "confirmed" if at least two SUCCESSFUL starts reach the best
log-likelihood within 1e-3 and the best start is successful (otherwise the values are reported with the state "ottimo
non confermato"); every coordinate within 0.01 of a bound is reported as "at the bound" (and
log sigma below -4 as a variance near zero), with the comparison then not regular. The reading uses the best optimum
of each model; it is reported as "optimum confirmed for both models" only if both optima are confirmed. Starts that
stop at clearly worse local optima are kept in RESULT.json (starts_loglik) for the record, not used in the reading.

Reading (§6bis): Delta BIC = -2 (l_MQ - l_M0) + ln n for n in N_CR = 221, N_regions = 394 (CR x hemisphere cells with
records), N_records = 2485. "Same model favoured with all the penalties considered" when every Delta BIC has the same
sign; otherwise "depends on the penalty". Without a formal justification of the penalty the result is named "heuristic
sensitivity of the penalisation", not a formal BIC. beta_hat_ML (GLS, MQ) is reported with its GLS standard error.

Observed response only after the BQ-HMI freeze receipt and the authorization of the job row (kind bic_l1) of the
manifest; synthetic generators otherwise (as the CV driver).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_bic_l1.py --response G1 --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_bic_l1.py --response observed --observed-manifest <META.json> --out <dir>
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_cv_psi_smc as DV  # noqa: E402  (x_start, generators)
import bq_l1_profile as PR  # noqa: E402
from sharpbl import bq_core as B  # noqa: E402

SEED_STARTS, N_STARTS = 36_468_000, 20
BOUNDS = [(0.0, 6.0), (-3.0, 3.0), (-7.0, 5.0), (-5.0, 5.0), (-5.0, 5.0), (-7.0, 5.0)]
N_PENALTY = {"N_CR": 221, "N_regions": 394, "N_records": 2485}
TOL_SAME, BOUND_EPS = 1e-3, 0.01


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def design(synthetic=False):
    if synthetic:
        from bq_core_selftest import synth_design
        return synth_design(np.random.default_rng(36_403_900), n_t=30, n=160)
    import bq_smc_stability as BS
    return BS.design()


def response(a, d0):
    if a.response == "observed":
        from sharpbl import bq_observed as OBS, bq_design
        import bq_woodbury_benchmark as W
        probs = OBS.freeze_problems(manifest_meta=a.observed_manifest)
        if probs:
            sys.exit("refused: the observed HMI response is used only after the BQ-HMI freeze (" + "; ".join(probs) + ")")
        job = dict(kind="bic_l1", likelihood="L1", model="M0+MQ", v="none", seed_chain=SEED_STARTS, chain_stride=N_STARTS)
        probs = OBS.authorize_job(Path(a.observed_manifest).parent, job, bq_design.keys_sha256(W.design()))
        if probs:
            sys.exit("refused: job not authorized (" + "; ".join(probs) + ")")
        return OBS.observed_gamma(W.design())
    import bq_identifiability_pilot as IP
    IP.GEN.setdefault("G0", dict(beta=0.0, v=None))
    D = dict(t=d0.t, h=d0.h, s=d0.s, a=d0.a, lphi=d0.lphi, cell=d0.cell, fam=d0.fam, n_t=d0.n_t)
    return IP.simulate(D, a.response, np.random.default_rng(DV.SEED_RESP + 1000 * DV.GENS.index(a.response) + a.response_rep))


def gls_se(d, x, y):
    """GLS standard error of the last coefficient (beta) at the covariance parameters x, from the profile system."""
    fixed = dataclasses.replace(d)
    fixed.vprior = np.full(d.m, np.inf)
    sy = B._system(fixed, x, y)
    e = np.zeros(d.m)
    e[-1] = 1.0
    from scipy.linalg import cho_solve
    return float(math.sqrt(cho_solve(sy["cs"], e)[-1]))


def fit_model(d, y, starts):
    ev = PR.profile_l1(d, y)
    res = PR.fit_l1(d, y, starts, BOUNDS)
    lls = np.array([-r.fun for r in res])
    best = int(np.argmax(lls))
    xb = res[best].x
    ll, coef = ev(xb)
    ok = np.array([bool(r.success) for r in res])
    near = int(np.sum(ok & (lls >= lls[best] - TOL_SAME)))                 # only successful starts confirm the optimum
    at_bound = [d.names()[i] for i, (lo, hi) in enumerate(BOUNDS) if xb[i] - lo < BOUND_EPS or hi - xb[i] < BOUND_EPS]
    near_zero = [n for n, v in zip(d.names(), xb) if n.startswith("log_sigma") and v < -4.0]
    out = dict(loglik=float(ll), starts_loglik=[float(v) for v in lls], starts_success=[bool(r.success) for r in res], best_start=best,
               starts_within_tol=near, optimum_confirmed=bool(near >= 2 and res[best].success), x_hat=[float(v) for v in xb],
               params_hat={k: float(v) for k, v in B.unpack(d, xb).items()}, coefficients=[float(v) for v in coef],
               at_bound=at_bound, variance_near_zero=near_zero, regular=not at_bound and not near_zero)
    return out, xb


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--response", choices=("observed",) + DV.GENS, required=True)
    ap.add_argument("--response-rep", type=int, default=0)
    ap.add_argument("--observed-manifest")
    ap.add_argument("--synthetic-design", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    if a.response == "observed" and a.synthetic_design:
        sys.exit("refused: the observed response needs the HMI design")
    d0 = design(a.synthetic_design)
    y = np.asarray(response(a, d0), float)
    out.mkdir(parents=True)
    rng = np.random.default_rng(SEED_STARTS)
    x0 = DV.x_start("L1", False)
    starts = [x0] + [x0 + rng.normal(0.0, 0.5, len(x0)) for _ in range(N_STARTS - 1)]
    starts = [np.clip(s, [b[0] + 0.05 for b in BOUNDS], [b[1] - 0.05 for b in BOUNDS]) for s in starts]
    srcs = [Path(__file__), ROOT / "scripts/bq_l1_profile.py", ROOT / "python/sharpbl/bq_core.py"]
    meta = dict(status="running", args=vars(a), records=int(d0.n), seed_starts=SEED_STARTS, n_starts=N_STARTS, bounds=BOUNDS,
                sources_sha256={str(p.relative_to(ROOT)): sha(p) for p in srcs},
                response_sha256=hashlib.sha256(y.astype("<f8").tobytes()).hexdigest())
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    t0 = time.perf_counter()
    fits = {}
    for model in ("M0", "MQ"):
        d = dataclasses.replace(d0, with_beta=(model == "MQ"), with_v=False)
        fits[model], xb = fit_model(d, y, starts)
        fits[model]["k"] = 6 + d.m
        if model == "MQ":
            fits[model]["beta_hat"] = fits[model]["coefficients"][-1]
            fits[model]["beta_se_gls"] = gls_se(d, xb, y)
    dl = fits["MQ"]["loglik"] - fits["M0"]["loglik"]
    n_pen = N_PENALTY if not a.synthetic_design else {"N_CR": d0.n_t, "N_records": d0.n}
    dbic = {k: float(-2.0 * dl + (fits["MQ"]["k"] - fits["M0"]["k"]) * math.log(n)) for k, n in n_pen.items()}
    def read(dl_):
        sg = {np.sign(-2.0 * dl_ + math.log(n)) for n in n_pen.values()}
        if len(sg) == 1 and 0 not in sg:
            return "stesso modello favorito con tutte le penalità considerate: " + ("MQ" if sg == {-1.0} else "M0")
        return "la preferenza dipende dalla penalità"
    reading = read(dl)
    robust = bool(fits["M0"]["optimum_confirmed"] and fits["MQ"]["optimum_confirmed"])
    regular = fits["M0"]["regular"] and fits["MQ"]["regular"] and fits["M0"]["optimum_confirmed"] and fits["MQ"]["optimum_confirmed"]
    res = dict(fits=fits, delta_loglik=dl, two_delta_loglik=2 * dl, delta_bic=dbic, reading=reading, regular_optima=regular,
               optimum_confirmed_both=robust,
               status_name="sensibilità euristica della penalizzazione (penalità senza giustificazione formale)",
               seconds=time.perf_counter() - t0)
    (out / "RESULT.json").write_text(json.dumps(res, indent=2) + "\n")
    meta.update(status="completed", sources_unchanged=all(sha(ROOT / k) == v for k, v in meta["sources_sha256"].items()))
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(dict(two_delta_loglik=round(2 * dl, 4), delta_bic={k: round(v, 3) for k, v in dbic.items()}, reading=reading,
                          regular_optima=regular, confirmed_both=robust,
                          at_bound={m: fits[m]["at_bound"] for m in fits}, confirmed={m: fits[m]["optimum_confirmed"] for m in fits}, beta_hat=fits["MQ"].get("beta_hat"), beta_se=fits["MQ"].get("beta_se_gls"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
