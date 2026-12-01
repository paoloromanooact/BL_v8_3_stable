"""BQ-D on HMI: synthetic tests of draft §5 (one true term at a time) on the real HMI design. Synthetic only.

Generators (scripts/bq_d_l1.GENERATORS): G_none, G_a (beta_a = -5), G_l (beta_l = -5), G_l_small (beta_l = -2.5),
G_floor (dispersion floor sigma_a = 10); 20 replicates each; responses default_rng(36_471_000 + 100 g + rep). Each replicate
runs the full candidate set of scripts/bq_d_l1.py (D0, D1, D2, D3, D6; 20 starts each).
Counts per generator (Clopper-Pearson 95 %):
- flux detected (D3 vs D1 favoured with all three penalties) and its direction (negative / positive beta_l);
- activity detected (D1 vs D0 favoured with all three penalties, beta_a < 0);
- replicates with all optima confirmed;
- for the floor: Delta loglik D6 - D1 and sigma_a (mean, SD).
Operational thresholds (draft §5): false flux detections <= 3/20 under G_none, G_a and G_floor.
One process, per-replicate files (resume), --deadline stops starting replicates that would end after it.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_synth.py --out <dir> [--reps 20] [--deadline ISO]
"""
from __future__ import annotations

import argparse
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
import bq_d_l1 as Q  # noqa: E402

MAX_FALSE = 3


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else float(beta_dist.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1 - a / 2, k + 1, n - k))
    return [lo, hi]


def summarise(out, reps):
    rows = [json.loads(p.read_text()) for p in sorted(out.glob("*_rep*.json"))]
    summ = {}
    for g in Q.GENERATORS:
        rr = [r for r in rows if r["gen"] == g]
        n = len(rr)
        flux = [r for r in rr if r["flux_detected"]]
        act = sum(r["activity_detected"] for r in rr)
        e = dict(n=n, planned=reps, flux_detected=len(flux), flux_cp95=cp(len(flux), n) if n else None,
                 flux_negative=sum(r["beta_l"] < 0 for r in flux), flux_positive=sum(r["beta_l"] > 0 for r in flux),
                 activity_detected=act, activity_cp95=cp(act, n) if n else None, all_confirmed=sum(r["confirmed"] for r in rr),
                 beta_l_mean=float(np.mean([r["beta_l"] for r in rr])) if n else None, beta_l_sd=float(np.std([r["beta_l"] for r in rr], ddof=1)) if n > 1 else None,
                 beta_a_mean=float(np.mean([r["beta_a"] for r in rr])) if n else None,
                 d6_gain_mean=float(np.mean([r["d6_gain"] for r in rr])) if n else None, sigma_a_mean=float(np.mean([r["sigma_a"] for r in rr])) if n else None,
                 sigma_a_sd=float(np.std([r["sigma_a"] for r in rr], ddof=1)) if n > 1 else None)
        if g in ("G_none", "G_a", "G_floor"):
            e["false_flux_threshold_ok"] = (len(flux) <= MAX_FALSE) if n == reps else None
        summ[g] = e
    (out / "SUMMARY.json").write_text(json.dumps(summ, indent=2) + "\n")
    print(json.dumps({g: (e["flux_detected"], e["activity_detected"], e["n"]) for g, e in summ.items()}))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--deadline")
    ap.add_argument("--est-s", type=float, default=75.0)
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    dl = datetime.fromisoformat(a.deadline).timestamp() if a.deadline else math.inf
    d0 = L1.design(False)
    durs = []
    for rep in range(a.reps):                                  # interleaved: all generators advance together
        for g in Q.GENERATORS:
            f = out / f"{g}_rep{rep:02d}.json"
            if f.exists():
                continue
            if time.time() + 1.2 * (max(durs) if durs else a.est_s) > dl:
                (out / "progress.log").open("a").write(f"{datetime.now().isoformat(timespec='seconds')} deadline before {g} rep{rep}\n")
                return summarise(out, a.reps)
            t = time.time()
            res = Q.run(d0, Q.simulate(d0, g, rep), L1.N_PENALTY, with_tails=False)
            c, F = res["comparisons"], res["fits"]
            r = dict(gen=g, rep=rep, flux_detected=c["flux_detected"], beta_l=F["D3"]["beta_l"], beta_a=F["D1"]["beta_a"],
                     activity_detected=bool(all(v < 0 for v in c["D1_vs_D0"].values()) and F["D1"]["beta_a"] < 0),
                     main=c["main_D3_vs_D1"], d6_gain=c["D6_vs_D1_delta_loglik"], sigma_a=c["sigma_a"], confirmed=c["optima_confirmed"],
                     seconds=time.time() - t)
            durs.append(r["seconds"])
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(r) + "\n")
            tmp.rename(f)
            (out / "progress.log").open("a").write(f"{datetime.now().isoformat(timespec='seconds')} {g} rep{rep} flux={r['flux_detected']} {r['seconds']:.0f} s\n")
    return summarise(out, a.reps)


if __name__ == "__main__":
    sys.exit(main())
