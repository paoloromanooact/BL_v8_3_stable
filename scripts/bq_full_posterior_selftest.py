"""Selftest of scripts/bq_full_posterior.py (synthetic only; seeds 36_461_000-36_461_999, docs/SEED_REGISTRY.md).

1. L2 conditional of beta with NON-uniform latent precisions lambda (scale (nu-2)/nu) = dense Gaussian reference
   (coefficients with prior N(0, V), covariance of the rest with individual variances sigma_i^2 scale / lambda_i).
2. L1 conditional = bq_core.beta_conditionals.
3. Normal-mixture quantile: one component gives the normal quantile; for a mixture the CDF at the quantile equals q.
4. Short MQ run (L2, G1, synthetic design): products, P(beta<0) in [0, 1] with its MC SE, median inside the 95% interval,
   status consistent with the training diagnostics (technical_failure if a coordinate fails).
5. Short M0 run: diagnostics and provenance only, no beta product.
6. Observed HMI response refused before the BQ-HMI freeze.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_full_posterior_selftest.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
from sharpbl import bq_core as B  # noqa: E402
import bq_core_selftest as T  # noqa: E402
import bq_full_posterior as FP  # noqa: E402

SEED = 36_461_000
res = []


def ok(name, cond, info=""):
    res.append(bool(cond))
    print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:250]}", flush=True)


def dense_beta(d, x, y, lam, scale):
    p = B.unpack(d, x)
    C = T.dense_cov(d, p)
    ind = (p["sigma0"] * np.exp(p["q"] * d.lphi)) ** 2
    C = C + np.diag(ind * (scale / lam - 1.0))
    Ci = np.linalg.inv(C)
    X = d.X
    cov = np.linalg.inv(np.diag(1.0 / d.vprior) + X.T @ Ci @ X)
    mu = cov @ X.T @ Ci @ y
    return float(mu[-1]), float(cov[-1, -1])


def main():
    rng = np.random.default_rng(SEED)
    d = T.synth_design(np.random.default_rng(SEED + 1), n_t=14, n=60)
    x = np.array([2.6, -0.3, 1.1, 0.7, -0.2, 0.8])
    y = rng.normal(0, 20, d.n) - 4.0 * d.a * d.s
    lam = rng.gamma(2.0, 0.5, d.n)
    m2, v2 = FP.beta_conditional(d, x, y, lam, "L2")
    md, vd = dense_beta(d, x, y, lam, (FP.NU - 2) / FP.NU)
    ok("1. L2 conditional of beta with non-uniform lambda = dense Gaussian reference", abs(m2 - md) < 1e-8 * max(1, abs(md)) and abs(v2 - vd) < 1e-8 * vd,
       f"mean {m2:.10f} vs {md:.10f}; var {v2:.10e} vs {vd:.10e}; lambda {lam.min():.2f}-{lam.max():.2f}")
    m1, v1 = FP.beta_conditional(d, x, y, None, "L1")
    ref = B.beta_conditionals(d, [x], y)[0]
    ok("2. L1 conditional = bq_core.beta_conditionals", abs(m1 - ref[0]) < 1e-12 * max(1, abs(ref[0])) and abs(v1 - ref[1]) < 1e-12 * ref[1])
    q1 = FP.mixture_quantile([1.0], [4.0], 0.975)
    mm, vv = rng.normal(0, 2, 50), rng.uniform(0.5, 3, 50)
    qm = FP.mixture_quantile(mm, vv, 0.025)
    cdf = float(norm.cdf((qm - mm) / np.sqrt(vv)).mean())
    ok("3. mixture quantile: one component = normal quantile; mixture CDF at its 2.5% quantile = 0.025",
       abs(q1 - (1 + 2 * norm.ppf(0.975))) < 1e-9 and abs(cdf - 0.025) < 1e-10, f"{q1:.10f}; cdf {cdf:.12f}")
    td = Path(tempfile.mkdtemp(prefix="bq_full_post_"))
    try:
        common = ["--synthetic-design", "--chains", "4", "--warm", "50", "--keep", "300", "--thin", "3", "--seed-base", str(SEED)]
        rq = subprocess.run([sys.executable, str(ROOT / "scripts/bq_full_posterior.py"), "--kind", "L2", "--model", "MQ", "--response", "G1",
                             "--out", str(td / "mq")] + common, capture_output=True, text=True)
        mq = json.loads((td / "mq/META.json").read_text())
        sm = json.loads((td / "mq/SUMMARY.json").read_text())
        consistent = (mq["status"] == "completed") == (sm["training_pass"] == sm["training_total"]) and rq.returncode in (0, 3)
        ok("4. MQ (L2, G1): conditionals saved per draw, P(beta<0) in [0, 1] with MC SE, median inside the 95% interval, status "
           "consistent with the diagnostics", (td / "mq/BETA_CONDITIONALS.csv").exists() and 0 <= sm["p_beta_negative"] <= 1
           and np.isfinite(sm["p_beta_negative_mcse"]) and sm["beta_ci95"][0] < sm["beta_median"] < sm["beta_ci95"][1] and consistent
           and mq["seeds"] == [SEED + c for c in range(4)], f"status {mq['status']}; P {sm['p_beta_negative']:.4f} +- {sm['p_beta_negative_mcse']:.4f}; "
           f"median {sm['beta_median']:.2f} CI95 {sm['beta_ci95']}; training {sm['training_pass']}/{sm['training_total']}")
        r0 = subprocess.run([sys.executable, str(ROOT / "scripts/bq_full_posterior.py"), "--kind", "L2", "--model", "M0", "--response", "G1",
                             "--out", str(td / "m0")] + common, capture_output=True, text=True)
        s0 = json.loads((td / "m0/SUMMARY.json").read_text())
        ok("5. M0: diagnostics and provenance only (no beta product)", r0.returncode in (0, 3) and not (td / "m0/BETA_CONDITIONALS.csv").exists()
           and "p_beta_negative" not in s0 and (td / "m0/DIAGNOSTICS.csv").exists())
        ro = subprocess.run([sys.executable, str(ROOT / "scripts/bq_full_posterior.py"), "--kind", "L2", "--model", "MQ", "--response", "observed",
                             "--out", str(td / "obs")], capture_output=True, text=True)
        ok("6. observed HMI response refused before the BQ-HMI freeze", ro.returncode != 0 and "refused" in ro.stderr + ro.stdout
           and not (td / "obs").exists())
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
