"""Joy 24-25, concordance fits of docs/PROTOCOL_JOY_24_25.md §3 on the symmetric window: full Bayesian L2 (Student-t4
residuals, 4 chains) for the working model M0 (concordance) and for MQ (activity term, sensitivity).

The frozen code scripts/joy_24_25.py (window, design) and the gates and response of scripts/joy_24_25_observed.py are
imported UNCHANGED. Gates before the response is read (--run): those of the observed fit (Joy receipt, critical null,
later series, clean tree) plus the observed fit already run (reviews/JOY_24_25_OBSERVED_20261207/RESULT_sym.json).

Choices made after the freeze (the protocol fixes only "L2, 4 chains"; declared):
- sampler sharpbl.bq_robust.gibbs kind L2, chains 4, warm-up 300, saved 3000, thinning 6 (500 draws per chain), as the
  observed full-sample L2 fits of BQ-HMI (reviews/BQ_HMI_OBSERVED_20261130/run_l2.sh); start bq_cv_psi_smc.x_start('L2')
  + N(0, 0.3^2) per chain; seeds 36_835_000 + 10 * model + chain (M0 = 0, MQ = 1),
  docs/SEED_REGISTRY_ADDENDUM_20261207_JOYCONC.md; priors of BQ rev. 4 (k ~ N(0, 40^2), beta ~ N(0, 10^2));
- convergence: R-hat <= 1.01 and ESS bulk and tail >= 400 on every psi coordinate (bq_diag), otherwise technical failure;
- Delta = C k, Rao-Blackwellised: for every saved draw, psi and the latent precisions of the same iteration give the
  Gaussian conditional of k (bq_core.loglik return_post, scale (nu-2)/nu); posterior of Delta = normal mixture; reported:
  mean, median, 97.5 % central interval (quantiles 0.0125 and 0.9875, as the verdict of §3), P(Delta < 0) with MC SE by
  batch means, the same in degrees at 16 deg, per hemisphere; for MQ also beta;
- no posterior predictive check (it is not part of the concordance of §3).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_concordance.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/joy_24_25_concordance.py --run --model M0 --out <dir>   # then MQ, in sequence, new folders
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
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
import joy_24_25 as J  # noqa: E402  (frozen, unchanged)
import joy_24_25_observed as O  # noqa: E402  (gates and response, unchanged)
import bq_cv_psi_smc as DV  # noqa: E402
import bq_full_posterior as FP  # noqa: E402  (mixture_quantile, batch_se)
from sharpbl import bq_core as B, bq_diag as DG, bq_robust as RB  # noqa: E402

THIS = "scripts/joy_24_25_concordance.py"
SEED = 36_835_000
MODELS = {"M0": 0, "MQ": 1}
CONFIG = dict(chains=4, warm=300, keep=3000, thin=6)
OBSERVED_RESULT = ROOT / "reviews/JOY_24_25_OBSERVED_20261207/RESULT_sym.json"
NU = 4.0
CONTRASTS = {"delta": J.C, "N": O.HEMI["N"], "S": O.HEMI["S"]}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def design(model, d_frame):
    d = J.bq_design(d_frame)
    return dataclasses.replace(d, with_beta=(model == "MQ"))


def chains(d, y, model, cfg, seed=SEED):
    """L2 Gibbs chains; returns psi draws, chain ids and the conditional (mean, var) of each contrast per draw."""
    x0 = DV.x_start("L2", False)
    psi, chain, cond = [], [], {k: [] for k in list(CONTRASTS) + (["beta"] if d.with_beta else [])}
    for c in range(cfg["chains"]):
        rng = np.random.default_rng(seed + 10 * MODELS[model] + c)
        g = RB.gibbs(d, y, x0 + rng.normal(0.0, 0.3, len(x0)), cfg["warm"], cfg["keep"], rng, kind="L2", keep_theta=False, keep_aux=True)
        for k in range(cfg["thin"] - 1, len(g["psi"]), cfg["thin"]):
            x, lam = g["psi"][k], g["aux"][k]
            _, mu, cov = B.loglik(d, x, y, return_post=True, lam=lam, scale=(NU - 2.0) / NU)
            for name, cvec in CONTRASTS.items():
                cond[name].append((float(cvec @ mu[:4]), float(cvec @ cov[:4, :4] @ cvec)))
            if d.with_beta:
                cond["beta"].append((float(mu[-1]), float(cov[-1, -1])))
            psi.append(x)
            chain.append(c)
    return np.array(psi), np.array(chain), {k: np.array(v) for k, v in cond.items()}


def summarise(psi, chain, cond, d, n_chains):
    names = d.names()
    diag = [dict(quantity=names[p], **DG.diagnose(np.stack([psi[chain == c][:, p] for c in range(n_chains)]))) for p in range(psi.shape[1])]
    out = dict(converged=all(r["passes"] for r in diag), diagnostics=diag)
    for name, cm in cond.items():
        m, v = cm[:, 0], cm[:, 1]
        pneg = ndtr(-m / np.sqrt(v))
        s = dict(mean=float(m.mean()), median=FP.mixture_quantile(m, v, 0.5),
                 ci975=[FP.mixture_quantile(m, v, 0.0125), FP.mixture_quantile(m, v, 0.9875)],
                 p_negative=float(pneg.mean()), p_negative_mcse=FP.batch_se(pneg, chain))
        if name != "beta":
            s["at_16_deg"] = dict(mean=s["mean"] * J.SIN16, median=s["median"] * J.SIN16, ci975=[q * J.SIN16 for q in s["ci975"]])
        out[name] = s
    return out


def observed_issues(path=OBSERVED_RESULT, keys_sha=None):
    """The observed fit exists, is valid, is on the symmetric window and used these sample keys (before any response)."""
    if not Path(path).exists():
        return ["observed Joy fit not run yet"]
    r = json.loads(Path(path).read_text())
    iss = []
    if r.get("status") != "valido":
        iss.append("observed Joy fit not valid")
    if r.get("window") != "sym":
        iss.append("observed Joy fit not on the symmetric window")
    if keys_sha is not None and r.get("sample_keys_sha256") != keys_sha:
        iss.append("sample keys differ from the observed Joy fit")
    h = r.get("response_sha256")
    if not (isinstance(h, str) and len(h) == 64 and all(ch in "0123456789abcdef" for ch in h)):
        iss.append("observed Joy fit without a 64-hex response SHA")
    return iss


def response_sha(y):
    return hashlib.sha256(np.ascontiguousarray(y).tobytes()).hexdigest()


def run(model, out):
    d_frame = J.frame("sym")
    iss = O.gates() + observed_issues(keys_sha=J.W.keys_sha256(d_frame))
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    from sharpbl import bq_observed as OBS
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    full = J.frame("all")
    y = O.window_response(full, OBS.observed_gamma(full), d_frame)
    if response_sha(y) != json.loads(OBSERVED_RESULT.read_text())["response_sha256"]:
        sys.exit("refused: response differs from the one of the observed Joy fit")
    d = design(model, d_frame)
    meta = dict(model=model, config=CONFIG, seeds=[SEED + 10 * MODELS[model] + c for c in range(CONFIG["chains"])],
                head=O.git("rev-parse", "HEAD").stdout.strip(), script_sha256=sha(ROOT / THIS), n=int(d.n),
                sample_keys_sha256=J.W.keys_sha256(d_frame), response_sha256=response_sha(y),
                started=time.strftime("%FT%T%z"))
    (out / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    t0 = time.time()
    psi, chain, cond = chains(d, y, model, CONFIG)
    res = summarise(psi, chain, cond, d, CONFIG["chains"])
    res.update(model=model, seconds=time.time() - t0, status="completato" if res["converged"] else "technical_failure")
    np.savez(out / "DRAWS.npz", psi=psi, chain=chain, **{f"cond_{k}": v for k, v in cond.items()})
    (out / "RESULT.json").write_text(json.dumps(res, indent=1) + "\n")
    meta["finished"] = time.strftime("%FT%T%z")
    (out / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    s = res["delta"]["at_16_deg"]
    print(f"{model}: {res['status']}; Delta at 16 deg {s['mean']:.2f} [{s['ci975'][0]:.2f}; {s['ci975'][1]:.2f}], "
          f"P(<0) {res['delta']['p_negative']:.3f}; {res['seconds']:.0f} s")
    return res["converged"]


def selftest():
    """Synthetic response of the working model on the symmetric design, short chains (no observed tilt)."""
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    d_frame = J.frame("sym")
    d0 = design("M0", d_frame)
    dq = design("MQ", d_frame)
    ok("designs: M0 without beta (4 coefficients), MQ with beta (5); 2187 records", d0.m == 4 and dq.m == 5 and d0.n == 2187, (d0.m, dq.m))
    xt = np.array([math.log(15.0), -0.3, math.log(8.0), math.atanh(0.9), math.atanh(0.5), math.log(3.0)])
    kt = np.array([30.0, 30.0, 26.0, 28.0])                                   # Delta = -3
    y = J.simulate_model(d0, xt, kt, np.random.default_rng(7))
    cfg = dict(chains=2, warm=60, keep=300, thin=3)
    t0 = time.time()
    psi, chain, cond = chains(d0, y, "M0", cfg, seed=36_839_000)
    s = summarise(psi, chain, cond, d0, 2)
    plug = J.fit(J.bq_design(d_frame), y, J.X_REF, 1)
    ok("M0 short chains: Delta posterior mean close to the plug-in L1 Delta (within 1.5 plug-in SE); interval contains it; "
       "Delta = mean of the hemisphere contrasts", abs(s["delta"]["mean"] - plug["delta"]) < 1.5 * plug["se"]
       and s["delta"]["ci975"][0] < s["delta"]["mean"] < s["delta"]["ci975"][1]
       and abs((s["N"]["mean"] + s["S"]["mean"]) / 2 - s["delta"]["mean"]) < 1e-9,
       f"post {s['delta']['mean']:.2f} [{s['delta']['ci975'][0]:.2f}; {s['delta']['ci975'][1]:.2f}], plug-in {plug['delta']:.2f} ± {plug['se']:.2f}; "
       f"{time.time() - t0:.0f} s for 2 x 360 iterations")
    psi2, chain2, cond2 = chains(d0, y, "M0", cfg, seed=36_839_000)
    ok("same seeds -> identical draws", np.array_equal(psi, psi2) and np.array_equal(cond["delta"], cond2["delta"]))
    psi_q, chain_q, cond_q = chains(dq, y, "MQ", dict(cfg, keep=150), seed=36_839_000)
    sq = summarise(psi_q, chain_q, cond_q, dq, 2)
    ok("MQ short chains: beta conditional present, Delta finite", "beta" in sq and math.isfinite(sq["delta"]["mean"]),
       f"beta {sq['beta']['mean']:.2f}, Delta {sq['delta']['mean']:.2f}")
    ok("diagnostics computed on every psi coordinate", len(s["diagnostics"]) == len(d0.names()))
    import tempfile
    keys = J.W.keys_sha256(d_frame)
    good = dict(status="valido", window="sym", sample_keys_sha256=keys, response_sha256="0" * 64)
    with tempfile.TemporaryDirectory() as td:
        cases = {"valid": good, "non_valido": dict(good, status="non_valido"), "t2": dict(good, window="t2"),
                 "other keys": dict(good, sample_keys_sha256="x"), "no response SHA": {k: v for k, v in good.items() if k != "response_sha256"},
                 "short SHA": dict(good, response_sha256="ab"), "empty SHA": dict(good, response_sha256="")}
        got = {}
        for name, r in cases.items():
            Path(td, "R.json").write_text(json.dumps(r))
            got[name] = observed_issues(Path(td, "R.json"), keys)
        got["missing"] = observed_issues(Path(td, "none.json"), keys)
    ok("gate on the observed fit: valid sym fit passes; non_valido, other window, other keys, missing, short or empty "
       "response SHA and missing file refused", got["valid"] == [] and all(got[k] for k in got if k != "valid"), {k: len(v) for k, v in got.items()})
    real = observed_issues(keys_sha=keys)
    ok("the real observed fit passes this gate (status, window, keys; response SHA present)", real == [], real)
    ok("response SHA computed as in joy_24_25_observed.analyse", response_sha(y) == hashlib.sha256(np.ascontiguousarray(y).tobytes()).hexdigest())
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--run", action="store_true")
    ap.add_argument("--model", choices=list(MODELS))
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not (a.model and a.out):
        sys.exit("--model and --out required")
    sys.exit(0 if run(a.model, a.out) else 3)
