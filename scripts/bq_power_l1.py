"""BQ-HMI: first estimate of the sensitivity of the HMI design for the L1 comparison (synthetic only; spec in
docs/BQ_POWER_L1_SPEC_20261130.md, written before the run).

Generator: the identifiability-pilot generator (bq_identifiability_pilot.simulate, TRUE parameters, Gaussian individual
residuals, no v) on the HMI design, with beta in {0, -1, -2.5, -5}; 20 replicates per amplitude; responses from numpy
default_rng(36_469_000 + 100 * amplitude index + replicate). Each replicate runs the frozen L1 comparison of
scripts/bq_bic_l1.py (same bounds, the same 20 starts from default_rng(36_468_000), same optimum checks).
Detection: all three Delta BIC (N_CR, N_regions, N_records) < 0 AND beta_hat < 0. Reported per amplitude: detections,
Clopper-Pearson 95 % interval, optima not confirmed, beta_hat mean and SD; at beta = 0 the false-positive rate.
One process; per-replicate results saved (resume); --deadline stops starting replicates that would end after it.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_power_l1.py --out <dir> [--deadline ISO] [--reps 20]
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.stats import beta as beta_dist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1  # noqa: E402
import bq_cv_psi_smc as DV  # noqa: E402
import bq_identifiability_pilot as IP  # noqa: E402

AMPLITUDES = (0.0, -1.0, -2.5, -5.0)
SEED_RESP = 36_469_000


def clopper_pearson(k, n, a=0.05):
    lo = 0.0 if k == 0 else float(beta_dist.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def one(d0, D, starts, i, b, rep):
    IP.GEN[f"PW{i}"] = dict(beta=float(b), v=None)
    y = IP.simulate(D, f"PW{i}", np.random.default_rng(SEED_RESP + 100 * i + rep))
    fits = {}
    for model in ("M0", "MQ"):
        d = dataclasses.replace(d0, with_beta=(model == "MQ"), with_v=False)
        fits[model], _ = L1.fit_model(d, y, starts)
    dl = fits["MQ"]["loglik"] - fits["M0"]["loglik"]
    dbic = {k: -2.0 * dl + math.log(n) for k, n in L1.N_PENALTY.items()}
    bh = fits["MQ"]["coefficients"][-1]
    return dict(beta_true=b, rep=rep, two_delta_loglik=2 * dl, delta_bic=dbic, beta_hat=bh,
                detected=bool(all(v < 0 for v in dbic.values()) and bh < 0),
                confirmed=bool(fits["M0"]["optimum_confirmed"] and fits["MQ"]["optimum_confirmed"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--deadline")
    ap.add_argument("--est-s", type=float, default=60.0, help="estimated seconds per replicate before any is done")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    dl_ts = datetime.fromisoformat(a.deadline).timestamp() if a.deadline else math.inf
    d0 = L1.design(False)
    D = dict(t=d0.t, h=d0.h, s=d0.s, a=d0.a, lphi=d0.lphi, cell=d0.cell, fam=d0.fam, n_t=d0.n_t)
    rng = np.random.default_rng(L1.SEED_STARTS)
    x0 = DV.x_start("L1", False)
    starts = [x0] + [x0 + rng.normal(0.0, 0.5, len(x0)) for _ in range(L1.N_STARTS - 1)]
    starts = [np.clip(s, [b[0] + 0.05 for b in L1.BOUNDS], [b[1] - 0.05 for b in L1.BOUNDS]) for s in starts]
    durations = []
    for rep in range(a.reps):                      # interleaved: every amplitude advances together
        for i, b in enumerate(AMPLITUDES):
            f = out / f"b{i}_rep{rep:02d}.json"
            if f.exists():
                continue
            est = 1.2 * (max(durations) if durations else a.est_s)
            if time.time() + est > dl_ts:
                (out / "progress.log").open("a").write(f"{datetime.now().isoformat(timespec='seconds')} deadline: stop before b{i} rep{rep}\n")
                return summarise(out, a.reps)
            t = time.time()
            r = one(d0, D, starts, i, b, rep)
            durations.append(time.time() - t)
            r["seconds"] = durations[-1]
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(r) + "\n")
            tmp.rename(f)
            (out / "progress.log").open("a").write(f"{datetime.now().isoformat(timespec='seconds')} b{i} rep{rep} detected={r['detected']} {durations[-1]:.0f} s\n")
    return summarise(out, a.reps)


def summarise(out, reps):
    rows = [json.loads(p.read_text()) for p in sorted(out.glob("b*_rep*.json"))]
    summ = []
    for b in AMPLITUDES:
        g = [r for r in rows if r["beta_true"] == b]
        k, n = sum(r["detected"] for r in g), len(g)
        lo, hi = clopper_pearson(k, n) if n else (math.nan, math.nan)
        bh = np.array([r["beta_hat"] for r in g]) if g else np.array([])
        summ.append(dict(beta_true=b, n=n, planned=reps, detected=k, rate=k / n if n else None, cp95=[lo, hi],
                         not_confirmed=sum(not r["confirmed"] for r in g), beta_hat_mean=float(bh.mean()) if n else None,
                         beta_hat_sd=float(bh.std(ddof=1)) if n > 1 else None))
    (out / "SUMMARY.json").write_text(json.dumps(summ, indent=2) + "\n")
    print(json.dumps(summ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
