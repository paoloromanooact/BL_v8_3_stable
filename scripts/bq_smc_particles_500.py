"""BQ-HMI L2: 500 against 1000 SMC particles on the 395-record block (Codex, 30 Nov 2026). PREPARED, run in isolation.

Same block (8), response (G1, rep 0), model (MQ, no v) and psi draws fixed beforehand: 8 kept draws of the weekend
pilot's training fit (reviews/BQ_WEEKEND_20261127/RUNS/b8_G1_r0_L2_MQ_none/TRAINING.npz), positions 0 and 125 of each
of the 4 chains, with their training precisions (lambda). For each draw and each particle count, R independent SMC
estimates of the block log density. Reported: seconds per estimate, within-draw SD of the log density (SMC noise), the
between-draw variability, and the relative SMC part of the variance of the psi-averaged density (as in the driver's
decomposition), for 500 and 1000 particles. Every estimate is saved as soon as it ends.

Seeds (docs/SEED_REGISTRY.md): 36_413_000 + 500 * config + 10 * draw + rep, config 0 = 1000 particles, 1 = 500 (draw < 8,
rep < 10: 36_413_000-36_413_579, inside the zone; the first formula, 1000 * config, reached the HMI zone 36_414_xxx).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_smc_particles_500.py --out <dir> [--reps 4]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
from sharpbl import bq_smc as S  # noqa: E402
import bq_cv_psi_smc as DV  # noqa: E402

SEED0 = 36_413_000
CONFIGS = ((0, 1000), (1, 500))
TRAINING = ROOT / "reviews/BQ_WEEKEND_20261127/RUNS/b8_G1_r0_L2_MQ_none/TRAINING.npz"
POSITIONS = (0, 125)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=4)
    ap.add_argument("--particles-scale", type=float, default=1.0, help="smoke tests only: multiplies the particle counts")
    ap.add_argument("--draws", type=int, default=8)
    a = ap.parse_args()
    if a.reps > 10 or a.draws > 8:
        sys.exit("at most 10 replicates and 8 draws (seed formula)")
    if subprocess.run(["pgrep", "-f", "scripts/bq_cv_psi_smc.py"], capture_output=True).returncode == 0:
        sys.exit("refused: an SMC run is active (one SMC run at a time)")
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    out.mkdir(parents=True)
    srcs = [Path(__file__), ROOT / "python/sharpbl/bq_smc.py", ROOT / "python/sharpbl/bq_core.py", ROOT / "scripts/bq_cv_psi_smc.py", TRAINING]
    meta = dict(status="running", sources_sha256={str(p.relative_to(ROOT)): sha(p) for p in srcs}, seed0=SEED0, reps=a.reps,
                configs=CONFIGS, particles_scale=a.particles_scale, positions=POSITIONS, note="synthetic; development; isolated")
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    d, blk, train, ver, y = DV.setup(SimpleNamespace(synthetic_design=False, model="MQ", v="none", block_id=8, size=395, response="G1",
                                                     response_rep=0, kind="L2"))
    z = np.load(TRAINING)
    psi, aux, chain = z["psi"], z["aux"], z["chain"]
    picks = [int(np.flatnonzero(chain == c)[p]) for c in range(4) for p in POSITIONS][: a.draws]
    rows = []
    for di, i in enumerate(picks):
        st = S.block_state(d, train, ver, psi[i], y[train], aux[i], (4.0 - 2.0) / 4.0)
        for ci, npart in CONFIGS:
            n = max(10, int(round(npart * a.particles_scale)))
            for r in range(a.reps):
                seed = SEED0 + 500 * ci + 10 * di + r
                t0 = time.perf_counter()
                res = S.smc_block(st, y[ver], "L2", n, np.random.default_rng(seed))
                rows.append(dict(draw=di, index=i, chain=int(chain[i]), particles=n, rep=r, seed=seed, log_density=res["score"],
                                 n_resample=res["n_resample"], seconds=time.perf_counter() - t0))
                pd.DataFrame([rows[-1]]).to_csv(out / "ESTIMATES.csv", mode="a", header=not (out / "ESTIMATES.csv").exists(), index=False)
                print(rows[-1], flush=True)
    e = pd.DataFrame(rows)
    summ = []
    for npart, x in e.groupby("particles"):
        M = x.log_density.max()
        by = x.groupby("draw").log_density
        m = by.apply(lambda v: np.exp(v - M).mean())
        s2 = by.apply(lambda v: np.exp(v - M).var(ddof=1))
        R = by.size()
        summ.append(dict(particles=npart, estimates=len(x), seconds_mean=x.seconds.mean(), within_draw_log_sd_mean=by.std(ddof=1).mean(),
                         between_draw_log_sd=by.mean().std(ddof=1), smc_rel_var_single=float(s2.mean() / m.mean() ** 2),
                         between_means_rel_var=float(m.var(ddof=1) / m.mean() ** 2), smc_part_rel=float((s2 / R).mean() / m.mean() ** 2)))
    s = pd.DataFrame(summ)
    s.to_csv(out / "SUMMARY.csv", index=False)
    meta.update(status="completed", sources_unchanged=all(sha(ROOT / k) == v for k, v in meta["sources_sha256"].items()))
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(s.to_string())


if __name__ == "__main__":
    main()
