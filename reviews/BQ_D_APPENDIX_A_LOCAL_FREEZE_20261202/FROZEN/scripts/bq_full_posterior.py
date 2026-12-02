"""BQ-HMI: posterior on the WHOLE sample (draft rev. 5.1, §6quater.7), distinct from the cross-validation training fits.

Fit of M0 or MQ (L1 or L2; v none or hn20) on all records, with the training settings of the CV driver (bq_cv_psi_smc.py:
chains, warm-up, saved draws, thinning) and the same convergence criteria (R-hat <= 1.01, ESS bulk and tail >= 400 on
every psi coordinate, on the saved draws per chain); a failed diagnostic is a technical outcome (status
technical_failure), never a result.

beta (MQ only), Rao-Blackwellised: for every saved draw, psi AND the latent precisions lambda of the SAME iteration (L2)
give the Gaussian conditional of the coefficients, bq_core.loglik(d, psi, y, return_post=True, lam=lambda,
scale=(nu-2)/nu) in L2 (lam=None, scale=1 in L1); its last component is beta, with mean m_s and variance v_s.
- P(beta < 0 | MQ, y) = mean_s Phi(-m_s / sqrt(v_s)), MC SE by batch means within chains;
- posterior mean = mean_s m_s; credible intervals and median from the quantiles of the normal mixture
  (1/S) sum_s N(m_s, v_s), solved by bisection to 1e-12.
For M0 only the diagnostics and the provenance of the fit are saved.

Seeds (docs/SEED_REGISTRY.md): chains 36_445_000 + 10 * variant + c (slot of the full-sample fits; variant 0 = main).
Responses: synthetic only (bench, generators G0-G4 as in the CV driver, or the t4 null G0t4 of stage 1, seeds
36_467_000 + rep); the observed HMI response is refused until the BQ-HMI freeze receipt exists and the job row of the
manifest (including the prior SD of beta) authorizes it.

Stage 1 (draft §00): --beta-sd sets the prior SD of beta (default 10, the main prior; 2.5/5/20/40 are the prior
sensitivity). In L2 the posterior predictive check P2 (sharpbl.bq_ppc) runs on the saved draws (psi and lambda of the
same iteration) unless --no-ppc: PPC.csv per draw, p-values, warnings and state in SUMMARY.json; its random streams are
numpy SeedSequence (chain seed, 2), distinct from the integer chain seeds.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_full_posterior.py --kind L2 --model MQ --response G1 --out <dir> [--synthetic-design]
"""
from __future__ import annotations

import argparse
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
from sharpbl import bq_core as B, bq_diag as DG, bq_robust as RB  # noqa: E402
import bq_cv_psi_smc as DV  # noqa: E402  (x_start, fold, generators, record IDs)

SEED_FULL = 36_445_000
NU = 4.0
FREEZE_BQ = ROOT / "docs/PROTOCOL_BQ_HMI_FREEZE.json"            # does not exist until the BQ-HMI freeze


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def design_and_response(a):
    import dataclasses
    if a.synthetic_design:
        from bq_core_selftest import synth_design
        d = synth_design(np.random.default_rng(36_403_900), n_t=30, n=160)
    else:
        import bq_smc_stability as BS
        d = BS.design()
    prior = dict(d.prior, sigma_v_hn=20.0) if a.v == "hn20" else dict(d.prior)
    prior["beta_sd"] = float(a.beta_sd)
    d = dataclasses.replace(d, with_beta=(a.model == "MQ"), with_v=(a.v == "hn20"), prior=prior)
    if a.response == "observed":
        from sharpbl import bq_observed as OBS
        if a.synthetic_design:
            sys.exit("refused: the observed response needs the HMI design")
        if a.no_ppc and a.kind == "L2":
            sys.exit("refused: the posterior predictive check P2 is part of every observed L2 fit (draft §00)")
        probs = OBS.freeze_problems(manifest_meta=a.observed_manifest)
        if probs:
            sys.exit("refused: the observed HMI response is used only after the BQ-HMI freeze (" + "; ".join(probs) + ")")
        from sharpbl import bq_design
        import bq_woodbury_benchmark as W
        job = dict(kind="full_sample", variant=a.variant, likelihood=a.kind, model=a.model, v=a.v,
                   seed_chain=a.seed_base + 10 * a.variant, chain_stride=1, chains=a.chains, warm=a.warm, keep=a.keep, thin=a.thin,
                   beta_sd=float(a.beta_sd))
        probs = OBS.authorize_job(Path(a.observed_manifest).parent, job, bq_design.keys_sha256(W.design()))
        if probs:
            sys.exit("refused: job not authorized (" + "; ".join(probs) + ")")
        return d, OBS.observed_gamma(W.design())
    if a.response == "bench":
        rng0 = np.random.default_rng(36_400_960)                     # the SMC benchmark's synthetic responses (as the CV driver)
        y = rng0.normal(0, 25, d.n) + 8 * rng0.standard_t(4, d.n)
    elif a.response == "G0t4":
        import bq_stage1_generators as SG
        D = dict(t=d.t, h=d.h, s=d.s, a=d.a, lphi=d.lphi, cell=d.cell, fam=d.fam, n_t=d.n_t)
        y = SG.simulate_g0t4(D, np.random.default_rng(SG.SEED_G0T4 + a.response_rep))
    else:
        import bq_identifiability_pilot as IP
        IP.GEN.setdefault("G0", dict(beta=0.0, v=None))
        D = dict(t=d.t, h=d.h, s=d.s, a=d.a, lphi=d.lphi, cell=d.cell, fam=d.fam, n_t=d.n_t)
        y = IP.simulate(D, a.response, np.random.default_rng(DV.SEED_RESP + 1000 * DV.GENS.index(a.response) + a.response_rep))
    return d, y


def beta_conditional(d, x, y, lam, kind):
    """Gaussian conditional of beta given psi (and the latent precisions lambda in L2): (mean, variance)."""
    if kind == "L2":
        _, mu, cov = B.loglik(d, x, y, return_post=True, lam=lam, scale=(NU - 2.0) / NU)
    else:
        _, mu, cov = B.loglik(d, x, y, return_post=True)
    return float(mu[-1]), float(cov[-1, -1])


def mixture_quantile(m, v, q, tol=1e-12):
    """Quantile q of (1/S) sum_s N(m_s, v_s) by bisection."""
    m, sd = np.asarray(m, float), np.sqrt(np.asarray(v, float))
    lo, hi = float((m - 40 * sd).min()), float((m + 40 * sd).max())
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if float(ndtr((mid - m) / sd).mean()) < q:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol * max(1.0, abs(mid)):
            break
    return 0.5 * (lo + hi)


def batch_se(values, chains, n_batches=10):
    values, chains = np.asarray(values, float), np.asarray(chains)
    mean = values.mean()
    cen = []
    for c in np.unique(chains):
        v = values[chains == c]
        nb = min(n_batches, len(v) // 2)
        if nb < 2:
            return math.nan
        for b in np.array_split(v, nb):
            cen.append(len(b) * (b.mean() - mean) / len(values))
    k = len(cen)
    return math.sqrt(k / (k - 1) * float(np.sum(np.square(cen))))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kind", choices=("L1", "L2"), required=True)
    ap.add_argument("--model", choices=("M0", "MQ"), required=True)
    ap.add_argument("--v", choices=("none", "hn20"), default="none")
    ap.add_argument("--response", choices=("bench", "observed") + DV.GENS + ("G0t4",), default="bench")
    ap.add_argument("--beta-sd", type=float, default=10.0, help="prior SD of beta (stage 1: 10 main; 2.5/5/20/40 sensitivity)")
    ap.add_argument("--no-ppc", action="store_true", help="skip the posterior predictive check P2 (L2)")
    ap.add_argument("--observed-manifest", help="META.json of the observed-input manifest (required with --response observed)")
    ap.add_argument("--response-rep", type=int, default=0)
    ap.add_argument("--synthetic-design", action="store_true")
    ap.add_argument("--chains", type=int, default=4)
    ap.add_argument("--warm", type=int, default=300)
    ap.add_argument("--keep", type=int, default=1500)
    ap.add_argument("--thin", type=int, default=6)
    ap.add_argument("--variant", type=int, default=0)
    ap.add_argument("--seed-base", type=int, default=SEED_FULL, help="selftests use their own zone (36_461_000)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    d, y = design_and_response(a)
    out.mkdir(parents=True)
    srcs = [Path(__file__), ROOT / "python/sharpbl/bq_core.py", ROOT / "python/sharpbl/bq_robust.py", ROOT / "python/sharpbl/bq_diag.py",
            ROOT / "scripts/bq_cv_psi_smc.py", ROOT / "python/sharpbl/bq_ppc.py", ROOT / "scripts/bq_stage1_generators.py"]
    meta = dict(status="running", args=vars(a), seeds=[a.seed_base + 10 * a.variant + c for c in range(a.chains)],
                sources_sha256={str(p.relative_to(ROOT)): sha(p) for p in srcs}, records=int(d.n),
                record_ids_sha256=hashlib.sha256(np.asarray(DV.record_ids(a, d), dtype="<i8").tobytes()).hexdigest(),
                response_sha256=hashlib.sha256(np.asarray(y, dtype="<f8").tobytes()).hexdigest())
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    x0 = DV.x_start(a.kind, d.with_v)
    t0 = time.perf_counter()
    psi, chain, iters, cond, lams = [], [], [], [], []
    for c in range(a.chains):
        rng = np.random.default_rng(a.seed_base + 10 * a.variant + c)
        xs = x0 + rng.normal(0.0, 0.3, len(x0))
        if a.kind == "L1":
            dr, _, _, _ = B.slice_chain(lambda z: B.log_post(d, z, y), xs, a.warm, a.keep, rng)
            ax = [None] * len(dr)
        else:
            g = RB.gibbs(d, y, xs, a.warm, a.keep, rng, kind="L2", keep_theta=False, keep_aux=True)
            dr, ax = g["psi"], g["aux"]
        for k in range(a.thin - 1, len(dr), a.thin):
            psi.append(dr[k])
            chain.append(c)
            iters.append(a.warm + k + 1)
            lams.append(ax[k])
            if d.with_beta:
                cond.append(beta_conditional(d, dr[k], y, ax[k], a.kind))
    fit_s = time.perf_counter() - t0
    psi, chain = np.array(psi), np.array(chain)
    names = d.names()
    diag = [dict(quantity=names[p], **DG.diagnose(np.stack([psi[chain == c][:, p] for c in range(a.chains)]))) for p in range(psi.shape[1])]
    pd.DataFrame(diag).to_csv(out / "DIAGNOSTICS.csv", index=False, lineterminator="\n")
    np.savez(out / "DRAWS.npz", psi=psi, chain=chain, iteration=np.array(iters))
    passes = all(r["passes"] for r in diag)
    summary = dict(training_pass=int(sum(r["passes"] for r in diag)), training_total=len(diag), fit_seconds=fit_s)
    if d.with_beta:
        cm = np.array(cond)
        pd.DataFrame(dict(chain=chain, iteration=iters, beta_mean=cm[:, 0], beta_var=cm[:, 1])).to_csv(out / "BETA_CONDITIONALS.csv", index=False,
                                                                                                    lineterminator="\n")
        pneg = ndtr(-cm[:, 0] / np.sqrt(cm[:, 1]))
        summary.update(beta_mean=float(cm[:, 0].mean()), beta_median=mixture_quantile(cm[:, 0], cm[:, 1], 0.5),
                       beta_ci95=[mixture_quantile(cm[:, 0], cm[:, 1], 0.025), mixture_quantile(cm[:, 0], cm[:, 1], 0.975)],
                       beta_ci90=[mixture_quantile(cm[:, 0], cm[:, 1], 0.05), mixture_quantile(cm[:, 0], cm[:, 1], 0.95)],
                       p_beta_negative=float(pneg.mean()), p_beta_negative_mcse=batch_se(pneg, chain))
    if a.kind == "L2" and not a.no_ppc:
        from sharpbl import bq_ppc as PPC
        t1 = time.perf_counter()
        rngs = [np.random.default_rng((a.seed_base + 10 * a.variant + int(c), 2)) for c in range(a.chains)]
        rows, ps = PPC.check(d, y, psi, lams, [rngs[int(c)] for c in chain])
        pd.DataFrame([dict(chain=int(c), iteration=it, **r) for c, it, r in zip(chain, iters, rows)]).to_csv(out / "PPC.csv", index=False,
                                                                                                             lineterminator="\n")
        summary["ppc"] = dict(ps, seconds=time.perf_counter() - t1)
    summary["beta_sd_prior"] = float(a.beta_sd)
    (out / "SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
    meta.update(status="completed" if passes else "technical_failure", summary=summary,
                sources_unchanged=all(sha(ROOT / k) == v for k, v in meta["sources_sha256"].items()))
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(dict(status=meta["status"], **summary)))
    return 0 if passes else 3


if __name__ == "__main__":
    sys.exit(main())
