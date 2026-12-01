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
alternately); a start that raises or ends with a non-finite log-likelihood counts as failed; optimum confirmed if >= 2
successful starts reach the best within 1e-3; bound flags as BQ-HMI.
Comparisons (draft §4): main D3 vs D1 (Delta BIC with N_CR, N_regions, N_records; detection = all three favour D3; sign
of beta_l reported: negative = direction of local quenching, positive = opposite direction). If the optimum of D1 or
D3 is not confirmed or not finite the verdict is "confronto non conclusivo" (no detection, phase 2 closed; Codex review
of 1 Dec). Phase 2 stays closed in the observed L1 result: phase2_decision() opens it only with D3 favoured AND the
registered synthetic verification complete (20 replicates per null, each within the worst-case threshold of draft §5);
it redoes the observed fit and decides on the recomputed comparisons, and --phase2 always writes PHASE2_DECISION.json.
Descriptive D2 vs D0, D3 vs D2; D6 vs D1: Delta loglik and sigma_a only. Tercile diagnostic (descriptive,
fixed before the fits, draft §3): fraction of standardised residuals |r| > 3 per tercile of flux for D1 and D6 on the
fitted data only (shared part averaged over 200 latent draws at the ML parameters, default_rng(36_471_900)); the
comparison with predictive replicates is deferred.

Responses: synthetic generators of the BQ-D synthetic tests (draft §5) or the observed HMI response only after the
BQ-D freeze receipt (whose input and code hash maps must equal the manifest INPUTS.csv and CODE.csv exactly) and the job
authorization.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_l1.py --response synth --gen G_l --rep 0 --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_l1.py --response observed --observed-manifest <dir>/META.json --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_l1.py --phase2 --observed-result <dir>/RESULT.json --synth-dir <dir> --out <dir>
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
# synthetic responses: + 100 * generator index + rep (docs/SEED_REGISTRY.md). 36_471_000 (rep 0) was used by the short
# trial of 1 Dec, whose results were read: the registered tests use the new base (Codex review of 1 Dec)
SEED_RESP_D = 36_472_000
SEED_TAILS = 36_471_900
# generators of the synthetic tests (draft §5): one true term at a time
GENERATORS = {"G_none": dict(beta_a=0.0, beta_l=0.0, floor=0.0),
              "G_a": dict(beta_a=-5.0, beta_l=0.0, floor=0.0),
              "G_l": dict(beta_a=0.0, beta_l=-5.0, floor=0.0),
              "G_l_small": dict(beta_a=0.0, beta_l=-2.5, floor=0.0),
              "G_floor": dict(beta_a=0.0, beta_l=0.0, floor=10.0)}
TOL_SAME, BOUND_EPS = 1e-3, 0.01
# files the BQ-D freeze must cover (the manifest CODE.csv and INPUTS.csv must list exactly these; Codex review of 1 Dec)
FROZEN_CODE = ("scripts/bq_d_l1.py", "scripts/bq_d_synth.py", "scripts/bq_d_manifest.py", "scripts/bq_bic_l1.py", "scripts/bq_l1_profile.py",
               "python/sharpbl/bq_core.py", "python/sharpbl/bq_design.py", "python/sharpbl/bq_observed.py", "python/sharpbl/run_p2.py",
               "python/sharpbl/p2f_pilot.py", "scripts/bq_smc_stability.py", "scripts/bq_woodbury_benchmark.py", "scripts/bq_cv_psi_smc.py",
               "scripts/bq_identifiability_pilot.py")
REQUIRED_INPUTS = ("results/P1/P1_SBL_CATALOG_BY_HARP.csv", "ancillary/SILSO_HEMI/SN_m_hem_V2.0.csv")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def code_fingerprint():
    """SHA-256 of every frozen code file (recorded in results and synthetic replicates, checked on resume and in phase 2)."""
    return {c: sha(ROOT / c) for c in FROZEN_CODE}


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


def k_of(d0):
    """Number of parameters of every candidate on the design d0 (as fit: covariance parameters + GLS coefficients)."""
    return {c: len(L1.BOUNDS) + (c == "D6") + design_for(d0, c).m for c in CANDIDATES}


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


def _minimize(f, s, bounds):
    """One L-BFGS-B start; None if the evaluation raises (the start counts as failed)."""
    try:
        return minimize(f, s, method="L-BFGS-B", bounds=bounds)
    except (np.linalg.LinAlgError, ValueError, FloatingPointError, ZeroDivisionError, OverflowError):
        return None


def fit(d0, y, cand):
    floor = cand == "D6"
    d = design_for(d0, cand)
    ev = evaluate_factory(d, y, floor)
    bounds = list(L1.BOUNDS) + ([BOUND_FLOOR] if floor else [])
    res = [_minimize(lambda z: -ev(z)[0], s, bounds) for s in starts_for(floor)]
    lls = np.array([-r.fun if r is not None and np.isfinite(r.fun) else -np.inf for r in res])
    ok = np.array([r is not None and bool(r.success) and bool(np.isfinite(r.fun)) for r in res])
    if not np.isfinite(lls).any():                       # no start ended with a finite log-likelihood
        nan = float("nan")
        out = dict(candidate=cand, loglik=nan, k=len(bounds) + d.m, starts_loglik=[nan] * len(res), starts_success=ok.tolist(),
                   starts_within_tol=0, optimum_confirmed=False, x_hat=None, at_bound=[], coefficients=None, se=None,
                   beta_a=nan, beta_a_se=nan, beta_l=nan, beta_l_se=nan, sigma_a=nan)
        return out, d, None, None
    best = int(np.argmax(lls))
    xb = res[best].x
    ll, coef, sy, lam = ev(xb)
    near = int(np.sum(ok & (lls >= lls[best] - TOL_SAME)))
    names = d.names() + (["log_sigma_a"] if floor else [])
    at_bound = [names[i] for i, (lo, hi) in enumerate(bounds) if xb[i] - lo < BOUND_EPS or hi - xb[i] < BOUND_EPS]
    from scipy.linalg import cho_solve
    cov = cho_solve(sy["cs"], np.eye(d.m))
    out = dict(candidate=cand, loglik=float(ll), k=len(bounds) + d.m, starts_loglik=[float(v) if np.isfinite(v) else None for v in lls], starts_success=ok.tolist(),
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
    # verdict only if the optima of D1 and D3 are confirmed (the boolean True, round 8) and finite (Codex review of 1 Dec)
    conclusive = (all(fits[c]["optimum_confirmed"] is True and math.isfinite(fits[c]["loglik"]) for c in ("D1", "D3"))
                  and all(math.isfinite(v) for v in main.values()))
    det = conclusive and all(v < 0 for v in main.values())
    sign = "nessuna" if not det else ("direzione del quenching locale" if fits["D3"]["beta_l"] < 0 else "direzione opposta al quenching")
    verdict = ("confronto non conclusivo" if not conclusive else
               "dipendenza dal flusso rilevata" if det else "dipendenza dal flusso non rilevata nel confronto D3 contro D1 sul campione HMI")
    return dict(main_D3_vs_D1=main, conclusive=bool(conclusive), verdict=verdict, d3_favoured=bool(det),
                phase2_open=False, phase2_note="closed until the registered synthetic verification of draft §5 (phase2_decision)",
                flux_detected=bool(det), detected_direction=sign,
                D2_vs_D0=dbic("D2", "D0"), D3_vs_D2=dbic("D3", "D2"), D1_vs_D0=dbic("D1", "D0"),
                D6_vs_D1_delta_loglik=fits["D6"]["loglik"] - fits["D1"]["loglik"], sigma_a=fits["D6"]["sigma_a"],
                optima_confirmed=all(f["optimum_confirmed"] is True for f in fits.values()),
                at_bound={c: f["at_bound"] for c, f in fits.items() if f["at_bound"]})


NULLS = ("G_none", "G_a", "G_floor")
REGISTERED_REPS = 20


def phase2_from(comparisons, synth_summary):
    """Core rule (draft §4-§5): D3 favoured in the observed comparison and, for every null generator, the registered
    replicates 0-19 complete with false detections + not conclusive <= 3 (recounted here, not taken from the flag)."""
    if not comparisons.get("d3_favoured"):
        return False
    for g in NULLS:
        e = (synth_summary or {}).get(g) or {}
        counts_ok = (isinstance(e.get("flux_detected"), int) and isinstance(e.get("not_conclusive"), int)
                     and e["flux_detected"] + e["not_conclusive"] <= 3)
        if not (e.get("registered") is True and e.get("complete") is True and e.get("n") == REGISTERED_REPS and counts_ok
                and e.get("false_flux_threshold_ok") is True):
            return False
    return True


TOL_REFIT = 1e-6


def same(a, b, tol=TOL_REFIT):
    """Stored value = recomputed value: numbers within tol (NaN equals NaN), dicts and lists element by element, others exactly."""
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return (math.isnan(a) and math.isnan(b)) or abs(a - b) <= tol
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(same(a[k], b[k], tol) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x, z, tol) for x, z in zip(a, b))
    return a == b


def refit_problems(res, y, d0, n_pen):
    """Refit of the response behind a stored RESULT (Codex review of 1 Dec, round 6): its SHA-256 must equal
    meta.response_sha256, and the log-likelihoods of every candidate and the comparisons must equal the stored ones within
    TOL_REFIT. Returns (problems, recomputed comparisons); the decision uses only the recomputed comparisons."""
    if hashlib.sha256(np.asarray(y, "<f8").tobytes()).hexdigest() != res["meta"].get("response_sha256"):
        return ["the SHA-256 of the observed response differs from meta.response_sha256 of the result"], None
    new = run(d0, y, n_pen, with_tails=False)
    probs = [f"log-likelihood of {c} differs from the stored one" for c in CANDIDATES
             if not same(new["fits"][c]["loglik"], (res.get("fits") or {}).get(c, {}).get("loglik"))]
    stored = res.get("comparisons") or {}
    probs += [f"comparison {k} differs from the stored one" for k, v in new["comparisons"].items() if not same(v, stored.get(k))]
    return probs, new["comparisons"]


def phase2_decision(observed_result, synth_dir, response=None):
    """Operational phase-2 decision: the frozen state must hold (receipt, manifest, code), the observed RESULT.json must
    come from the observed response with the frozen code and is not trusted: after the receipt checks the observed fit is
    redone (deterministic, about 1 minute) and must reproduce the stored response SHA-256, log-likelihoods and comparisons;
    the decision uses the recomputed comparisons. The synthetic summary is recomputed from the replicate files (each
    checked for seed, response, code and stored flags against its fits); the stored SUMMARY.json is not trusted.
    response(manifest_meta): observed response (default observed_response, which repeats the receipt and job checks).
    Returns (open, reasons)."""
    import bq_d_synth as SY
    from sharpbl import bq_observed as OBS
    res = json.loads(Path(observed_result).read_text())
    args, meta = res["meta"]["args"], res["meta"]
    reasons = []
    if args.get("response") != "observed" or not args.get("observed_manifest"):
        reasons.append("the result is not from the observed response")
    else:
        reasons += OBS.freeze_problems(receipt=FREEZE_D, protocol=PROTOCOL_D, manifest_meta=args["observed_manifest"])
        if not reasons:
            reasons += manifest_meta_problems(args["observed_manifest"])
    if meta.get("code_sha256") != code_fingerprint():
        reasons.append("the observed result was not produced with the current (frozen) code")
    if not synth_dir or not Path(synth_dir).is_dir():
        reasons.append("the directory of the registered synthetic tests is missing")
    if reasons:
        return False, reasons
    d0 = L1.design(False)
    y = (response or observed_response)(args["observed_manifest"])
    probs, comp = refit_problems(res, y, d0, L1.N_PENALTY)
    if probs:
        return False, probs
    # the summary recomputed here is used directly: SUMMARY.json is not read back (Codex review of 1 Dec, round 7)
    summ = SY.summarise(Path(synth_dir), REGISTERED_REPS, lambda g, rep: SY.response_sha(simulate(d0, g, rep)), k_expected=k_of(d0))
    if not comp.get("d3_favoured"):
        return False, ["D3 not favoured in the observed comparison (recomputed)"]
    if not phase2_from(comp, summ):
        return False, ["registered synthetic verification incomplete or a null generator above the worst-case threshold"]
    return True, []


def phase2_closed_on_error(observed_result, synth_dir):
    """phase2_decision that never raises: a missing argument or file, a refusal (SystemExit) or an error closes phase 2
    with the reason, so that PHASE2_DECISION.json is always written (Codex review of 1 Dec, round 6)."""
    if not observed_result or not Path(observed_result).is_file():
        return False, ["the observed RESULT.json is missing"]
    try:
        return phase2_decision(observed_result, synth_dir)
    except SystemExit as exc:
        return False, [f"stopped: {exc}"]
    except Exception as exc:                                    # noqa: BLE001  (any failure closes phase 2)
        return False, [f"error: {type(exc).__name__}: {exc}"]


def run(d0, y, n_pen, with_tails=True):
    fits, extra = {}, {}
    for c in CANDIDATES:
        fits[c], d, xb, lam = fit(d0, y, c)
        if with_tails and c in ("D1", "D6") and xb is not None:
            extra[c] = tails_by_tercile(d, xb, y, lam, c == "D6")
    out = dict(fits=fits, comparisons=compare(fits, n_pen))
    if extra:
        out["tails_by_flux_tercile_descriptive"] = extra       # fitted data only; comparison with replicates deferred
    return out


FREEZE_D = ROOT / "docs/PROTOCOL_BQ_D_HMI_FREEZE.json"            # does not exist until the BQ-D freeze
PROTOCOL_D = ROOT / "docs/PROTOCOL_BQ_D_HMI_DRAFT.md"
JOB = dict(kind="bqd_l1", likelihood="L1", model="D0+D1+D2+D3+D6", v="none", seed_chain=L1.SEED_STARTS, chain_stride=L1.N_STARTS)


def receipt_manifest_problems(receipt, manifest_dir):
    """BQ-D only (bq_observed.py is frozen with BQ-HMI and stays unchanged): the receipt hash maps must equal exactly the
    rows of the manifest INPUTS.csv and CODE.csv (same paths and SHA, nothing missing or extra, not empty), and the
    frozen code must include the synthetic-test runner (Codex review of 1 Dec). The manifest must list exactly the
    required inputs and FROZEN_CODE, so that neither can omit an indispensable file."""
    import csv
    fz = json.loads(Path(receipt).read_text())
    md = Path(manifest_dir)
    probs = []
    for group, fname in (("inputs_sha256", "INPUTS.csv"), ("code_sha256", "CODE.csv")):
        lines = list(csv.DictReader((md / fname).open())) if (md / fname).exists() else []
        paths = [r["path"] for r in lines]
        if len(set(paths)) != len(paths):
            probs.append(f"duplicate paths in the manifest {fname}")
        rows = {r["path"]: r["sha256"] for r in lines}
        need = set(REQUIRED_INPUTS if group == "inputs_sha256" else FROZEN_CODE)
        if set(rows) != need:
            probs.append(f"the manifest {fname} does not list exactly the required files (missing {sorted(need - set(rows))}, extra {sorted(set(rows) - need)})")
        got = fz.get(group) or {}
        if not rows or not isinstance(got, dict) or got != rows:
            probs.append(f"receipt {group} differs from the manifest {fname} or is empty")
    if "scripts/bq_d_synth.py" not in (fz.get("code_sha256") or {}):
        probs.append("scripts/bq_d_synth.py missing from the frozen code")
    return probs


def manifest_meta_problems(manifest_meta):
    """The META checked against the receipt must be the META.json that authorize_job reads (same file)."""
    m = Path(manifest_meta)
    if m.name != "META.json" or not m.is_file():
        return ["--observed-manifest must be the META.json file of the manifest directory"]
    return receipt_manifest_problems(FREEZE_D, m.parent)


def observed_response(manifest_meta):
    """Observed HMI tilts only after the BQ-D freeze receipt (its own protocol, manifest and code hashes, maps equal to
    the manifest) and the authorization of the bqd_l1 job row of the BQ-D manifest."""
    from sharpbl import bq_observed as OBS, bq_design
    import bq_woodbury_benchmark as W
    if not manifest_meta:
        sys.exit("refused: --observed-manifest (META.json of the BQ-D manifest) is required")
    if Path(manifest_meta).name != "META.json":
        sys.exit("refused: --observed-manifest must be the META.json file of the manifest directory")
    probs = OBS.freeze_problems(receipt=FREEZE_D, protocol=PROTOCOL_D, manifest_meta=manifest_meta)
    if not probs:
        probs = manifest_meta_problems(manifest_meta)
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
    small_pen = {"N_CR": d0.n_t, "N_records": d0.n}
    with tempfile.TemporaryDirectory():
        out, ys = {}, {}
        for gen in ("G_none", "G_l"):
            ys[gen] = yy = simulate(d0, gen, 0)
            out[gen] = run(d0, yy, small_pen, with_tails=False)
        ok("full candidate set fits on the small design; comparisons and signs reported", all("main_D3_vs_D1" in o["comparisons"] for o in out.values()),
           f"G_l beta_l {out['G_l']['fits']['D3']['beta_l']:.2f} +- {out['G_l']['fits']['D3']['beta_l_se']:.2f}")
    # 5. observed response refused before the BQ-D freeze
    try:
        observed_response(str(ROOT / "reviews/BQ_OBSERVED_MANIFEST_20261130_R3/META.json"))
        refused = False
    except SystemExit as exc:
        refused = "BQ-D freeze" in str(exc) or "not authorized" in str(exc)
    ok("observed HMI response refused before the BQ-D freeze receipt", refused and not FREEZE_D.exists())
    # 6. verdict: unconfirmed or non-finite optimum of D1 or D3 -> "confronto non conclusivo", no detection, phase 2 closed
    def fake(ll, conf=True):
        return dict(loglik=ll, k=12, optimum_confirmed=conf, beta_l=-3.0, sigma_a=1.0, at_bound=[])
    base = {"D0": fake(-1000.0), "D1": fake(-1000.0), "D2": fake(-990.0), "D6": fake(-999.0)}
    pen = {"N_CR": 160, "N_regions": 1500, "N_records": 6000}
    v_det = compare(dict(base, D3=fake(-950.0)), pen)
    v_unc = compare(dict(base, D3=fake(-950.0, conf=False)), pen)
    v_nan = compare(dict(base, D3=fake(float("nan"))), pen)
    v_d1 = compare(dict(base, D1=fake(-1000.0, conf=False), D3=fake(-950.0)), pen)
    ok("verdict: detected with confirmed optima; 'confronto non conclusivo' (no detection, phase 2 closed) if D1 or D3 is unconfirmed or not finite",
       v_det["flux_detected"] and v_det["d3_favoured"] and v_det["conclusive"] and not v_det["phase2_open"]
       and all(v["verdict"] == "confronto non conclusivo" and not v["flux_detected"] and not v["d3_favoured"] and not v["phase2_open"]
               for v in (v_unc, v_nan, v_d1)))
    # 6b. phase 2 opens only with D3 favoured and the registered verification complete on all three nulls (counts recounted)
    def ns(flux=1, unc=0, **kw):
        e = dict(registered=True, complete=True, n=20, flux_detected=flux, not_conclusive=unc, false_flux_threshold_ok=flux + unc <= 3)
        e.update(kw)
        return e
    good_s = {g: ns() for g in NULLS}
    ok("phase 2 rule: open only with D3 favoured and replicates 0-19 of every null within the threshold; contradictory summaries refused",
       phase2_from(v_det, good_s) and not phase2_from(v_unc, good_s) and not phase2_from(v_det, None)
       and not phase2_from(v_det, dict(good_s, G_a=ns(flux=2, unc=2)))
       and not phase2_from(v_det, dict(good_s, G_a=ns(flux=4, false_flux_threshold_ok=True)))          # flag contradicts counts
       and not phase2_from(v_det, dict(good_s, G_floor=ns(n=1)))
       and not phase2_from(v_det, dict(good_s, G_floor=ns(complete=False)))
       and not phase2_from(v_det, dict(good_s, G_none=ns(registered=False))))
    # 6c. operational decision: closed (with reasons) without the BQ-D freeze or with a synthetic result
    with tempfile.TemporaryDirectory() as td:
        rp = Path(td) / "RESULT.json"
        comp = dict(v_det)
        rp.write_text(json.dumps(dict(meta=dict(args=dict(response="synth", observed_manifest=None), code_sha256=code_fingerprint()), comparisons=comp)))
        o1, r1 = phase2_decision(rp, td)
        rp.write_text(json.dumps(dict(meta=dict(args=dict(response="observed", observed_manifest=str(Path(td) / "META.json")),
                                                code_sha256=code_fingerprint()), comparisons=comp)))
        o2, r2 = phase2_decision(rp, td)
    ok("operational phase-2 decision closed for a synthetic result and before the BQ-D freeze", not o1 and not o2 and r1 and r2,
       f"({r2[0] if r2 else ''})")
    # 6d. the stored RESULT is not trusted: refit on the same response must reproduce response SHA, log-likelihoods, comparisons
    y_l = ys["G_l"]
    stored = json.loads(json.dumps(dict(meta=dict(response_sha256=hashlib.sha256(np.asarray(y_l, "<f8").tobytes()).hexdigest()), **out["G_l"])))
    p_good, c_good = refit_problems(stored, y_l, d0, small_pen)
    bad_sha = json.loads(json.dumps(stored))
    bad_sha["meta"]["response_sha256"] = "0" * 64
    bad_ll = json.loads(json.dumps(stored))
    bad_ll["fits"]["D3"]["loglik"] += 1e-3
    bad_verdict = json.loads(json.dumps(stored))
    bad_verdict["comparisons"]["d3_favoured"] = not bad_verdict["comparisons"]["d3_favoured"]
    bad_dbic = json.loads(json.dumps(stored))
    bad_dbic["comparisons"]["main_D3_vs_D1"]["N_CR"] = -50.0
    p_bad = {k: refit_problems(r, y_l, d0, small_pen)[0] for k, r in (("sha", bad_sha), ("loglik", bad_ll), ("verdict", bad_verdict), ("dbic", bad_dbic))}
    ok("phase 2 redoes the observed fit: same response SHA, log-likelihoods and comparisons accepted; a different response SHA, "
       "log-likelihood, verdict flag or Delta BIC refused; the decision uses the recomputed comparisons",
       not p_good and same(c_good, stored["comparisons"]) and all(p_bad.values())
       and all(out["G_l"]["fits"][c]["k"] == k_of(d0)[c] for c in CANDIDATES), f"({p_bad['verdict'][0] if p_bad['verdict'] else ''})")
    # 6e. --phase2 always writes PHASE2_DECISION.json (closed, with the reason): missing result or synthetic directory, refusal, error
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        rp = t / "RESULT.json"
        rp.write_text(json.dumps(dict(meta=dict(args=dict(response="observed", observed_manifest=str(t / "META.json")),
                                                code_sha256=code_fingerprint()), comparisons=dict(v_det))))
        (t / "BROKEN.json").write_text("{")
        cases = {"no_result": ["--observed-result", str(t / "MISSING.json"), "--synth-dir", td],
                 "no_synth_dir": ["--observed-result", str(rp), "--synth-dir", str(t / "missing_dir")],
                 "no_synth_arg": ["--observed-result", str(rp)],
                 "error": ["--observed-result", str(t / "BROKEN.json"), "--synth-dir", td],
                 "refusal": ["--observed-result", str(rp), "--synth-dir", td],
                 "no_code": ["--observed-result", str(t / "MISSING.json"), "--synth-dir", td]}
        written = {}
        saved = phase2_decision, code_fingerprint

        def refuse(*_a, **_k):
            sys.exit("refused: stand-in for a check that exits")

        def no_code():
            raise FileNotFoundError("stand-in for a missing frozen code file")
        for k, argv in cases.items():
            if k == "refusal":
                globals()["phase2_decision"] = refuse
            if k == "no_code":
                globals()["code_fingerprint"] = no_code
            try:
                main(["--phase2", *argv, "--out", str(t / k)])
            finally:
                globals()["phase2_decision"], globals()["code_fingerprint"] = saved
            f = t / k / "PHASE2_DECISION.json"
            dec = json.loads(f.read_text()) if f.exists() else {}
            written[k] = dec.get("phase2_open") is False and bool(dec.get("reasons"))
    ok("--phase2 writes PHASE2_DECISION.json (phase 2 closed, with the reason) without the result or the synthetic directory, "
       "on a refusal (SystemExit), on an error and when the code fingerprint cannot be computed",
       all(written.values()) and len(written) == 6, str({k: v for k, v in written.items() if not v} or ""))
    # 7. receipt hash maps = manifest rows exactly; the manifest lists exactly the required inputs and FROZEN_CODE
    with tempfile.TemporaryDirectory() as td:
        md = Path(td)

        def csv_of(d):
            return "path,sha256\n" + "".join(f"{k},{v}\n" for k, v in d.items())
        inp = {k: f"i{i}" for i, k in enumerate(REQUIRED_INPUTS)}
        code = {k: f"c{i}" for i, k in enumerate(FROZEN_CODE)}
        good = dict(inputs_sha256=inp, code_sha256=code)
        got = {}

        def check(name, rc, inputs=inp, codes=code, raw_inputs=None):
            (md / "INPUTS.csv").write_text(raw_inputs or csv_of(inputs))
            (md / "CODE.csv").write_text(csv_of(codes))
            (md / "R.json").write_text(json.dumps(rc))
            got[name] = receipt_manifest_problems(md / "R.json", md)
        check("exact", good)
        check("empty", dict(inputs_sha256={}, code_sha256={}))
        check("different", dict(good, inputs_sha256=dict(inp, **{REQUIRED_INPUTS[0]: "zz"})))
        check("duplicate", good, raw_inputs=csv_of(inp) + f"{REQUIRED_INPUTS[0]},xx\n")
        less = {k: v for k, v in code.items() if k != "python/sharpbl/bq_core.py"}
        check("omitted_by_both", dict(good, code_sha256=less), codes=less)                 # receipt and manifest both omit a file
        more = dict(inp, **{"in/extra.csv": "e"})
        check("extra_in_both", dict(good, inputs_sha256=more), inputs=more)
        nosyn = {k: v for k, v in code.items() if k != "scripts/bq_d_synth.py"}
        check("no_synth", dict(good, code_sha256=nosyn), codes=nosyn)
        (md / "OTHER.json").write_text("{}")
        got["meta_not_META"] = manifest_meta_problems(md / "OTHER.json")
    ok("receipt = manifest exactly, manifest = required inputs and FROZEN_CODE; empty, different, duplicate, omitted or extra files, "
       "missing synthetic runner and a META not named META.json refused",
       not got["exact"] and all(got[k] for k in ("empty", "different", "duplicate", "omitted_by_both", "extra_in_both", "no_synth", "meta_not_META")))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--response", choices=("synth", "observed"))
    ap.add_argument("--gen", choices=tuple(GENERATORS))
    ap.add_argument("--rep", type=int, default=0)
    ap.add_argument("--observed-manifest")
    ap.add_argument("--phase2", action="store_true", help="phase-2 decision from the observed result and the registered synthetic tests")
    ap.add_argument("--observed-result")
    ap.add_argument("--synth-dir")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    if not a.out:
        sys.exit("refused: --out is required")
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    if a.phase2:                                               # PHASE2_DECISION.json is written in every case
        is_open, reasons = phase2_closed_on_error(a.observed_result, a.synth_dir)
        try:
            code = code_fingerprint()
        except Exception as exc:                                # noqa: BLE001  (the decision is still written, closed)
            code, is_open, reasons = None, False, reasons + [f"code fingerprint not computable: {type(exc).__name__}: {exc}"]
        out.mkdir(parents=True)
        dec = dict(phase2_open=is_open, reasons=reasons, observed_result=a.observed_result, synth_dir=a.synth_dir,
                   code_sha256=code)
        (out / "PHASE2_DECISION.json").write_text(json.dumps(dec, indent=2) + "\n")
        print(json.dumps(dict(phase2_open=is_open, reasons=reasons)))
        return 0
    d0 = L1.design(False)
    if a.response == "observed":
        y = observed_response(a.observed_manifest)
    else:
        y = simulate(d0, a.gen, a.rep)
    out.mkdir(parents=True)
    res = run(d0, y, L1.N_PENALTY)
    meta = dict(args=vars(a), code_sha256=code_fingerprint(),
                response_sha256=hashlib.sha256(np.asarray(y, "<f8").tobytes()).hexdigest())
    (out / "RESULT.json").write_text(json.dumps(dict(meta=meta, **res), indent=2) + "\n")
    c = res["comparisons"]
    print(json.dumps(dict(gen=a.gen, rep=a.rep, main=c["main_D3_vs_D1"], verdict=c["verdict"], detected=c["flux_detected"], direction=c["detected_direction"],
                          beta_l=res["fits"]["D3"]["beta_l"], sigma_a=c["sigma_a"], confirmed=c["optima_confirmed"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
