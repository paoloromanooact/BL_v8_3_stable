"""B4: convergence and score test of the A3 machinery on SYNTHETIC responses with 20 temporal blocks (agreement of
7 Dec 2026 with Codex; reviews/NOTE_CODEX/CV5_PUNTEGGIO_BLOCCHI_GRANDI_PER_CODEX.txt). No observed tilt is read.

- Design: BQ-D sample S (2485), 20 contiguous CR blocks (bq_cv.cv_blocks(n_t, 20)), buffer 11 CR, families of the
  verification block excluded from its training (bq_cv.cv_masks); verification 7-218, training >= 1872.
- Response: one synthetic L2 replicate from the observed L1 D3 fit of BQ-D (x_hat and GLS coefficients, beta_l as
  estimated, k = 1): X beta + bivariate AR(1) by CR + family effect + sigma_i * sqrt((nu-2)/nu) * t4 (variance sigma_i^2,
  the L2 scale); default_rng(36_859_000 + replicate).
- Jobs: bq_d_a3.evaluate_block UNCHANGED (L2 Gibbs training, diagnostics R-hat <= 1.01 and ESS bulk/tail >= 400, SMC
  score with checkpoints 240/320/400, MCSE <= 0.1 and weights ESS >= 100), Config(keep = 3000) (A3: 1500), 500
  particles as A3; seeds 36_860_000 + 1000 * (2 * block + model) (model 0 = D1, 1 = D3), streams checked disjoint.
- Stages: stage 1 = the block with the largest verification set (score) and the block with the smallest training set
  (convergence), both models; stage 2 = all other blocks, only if stage 1 passes and its times fit the window.
- Summary: a pair is complete if D1 and D3 are both "established"; B4 passes only with 20/20 complete pairs.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv20_b4.py --plan
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv20_b4.py --job BLOCK MODEL --out <dir>     # one job, resumable dir
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv20_b4.py --summarize --out <dir>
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
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
import bq_bic_l1 as L1  # noqa: E402
import bq_d_a3 as A3  # noqa: E402
import bq_d_appendix as APP  # noqa: E402
from sharpbl import bq_core as B, bq_cv as CV  # noqa: E402

N_BLOCKS, BUFFER, NU = 20, 11, 4.0
SEED_RESP, SEED_JOBS = 36_859_000, 36_860_000
CONFIG = dataclasses.replace(A3.Config(), keep=3000)
TRUTH = ROOT / "reviews/BQ_D_HMI_OBSERVED_20261202/RESULT.json"
MODELS = ("D1", "D3")


def design():
    d0 = L1.design(False)
    masks = [CV.cv_masks(d0, b, BUFFER) for b in CV.cv_blocks(d0.n_t, N_BLOCKS)]
    nv = [int(v.sum()) for _, v in masks]
    if (min(nv), max(nv), sum(nv)) != (7, 218, d0.n):
        raise SystemExit("20-block design differs from the checked one")
    return d0, masks


def stage1(masks):
    nv = [int(v.sum()) for _, v in masks]
    nt = [int(t.sum()) for t, _ in masks]
    return sorted({int(np.argmax(nv)), int(np.argmin(nt))})


def job_seed(block, model):
    return SEED_JOBS + 1000 * (2 * block + MODELS.index(model))


def response(d0, rep=0):
    fit = json.loads(TRUTH.read_text())["fits"]["D3"]
    d = APP.bayes_design(d0, "D3")
    x, beta = np.array(fit["x_hat"]), np.array(fit["coefficients"])
    p = B.unpack(d, x)
    rng = np.random.default_rng(SEED_RESP + rep)
    L = np.linalg.cholesky(np.array([[1.0, p["kappa"]], [p["kappa"], 1.0]]) * p["sigma_x"] ** 2 + 1e-12 * np.eye(2))
    u = np.zeros((d.n_t, 2))
    u[0] = L @ rng.standard_normal(2)
    a = math.sqrt(1.0 - p["phi"] ** 2)
    for t in range(1, d.n_t):
        u[t] = p["phi"] * u[t - 1] + a * (L @ rng.standard_normal(2))
    b = p["sigma_f"] * rng.standard_normal(int(d.fam.max()) + 1)
    eps = math.sqrt((NU - 2.0) / NU) * rng.standard_t(NU, d.n)
    return d.X @ beta + u[d.t, d.h] + b[d.fam] + p["sigma0"] * np.exp(p["q"] * d.lphi) * eps


def run_job(block, model, out):
    d0, masks = design()
    tr, ve = masks[block]
    y = response(d0)
    out = Path(out) / f"block{block:02d}_{model}"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = A3.evaluate_block(d0, tr, ve, y, model, job_seed(block, model), config=CONFIG)
    meta = dict(block=block, model=model, seed=job_seed(block, model), n_train=int(tr.sum()), n_verify=int(ve.sum()),
                response_sha256=hashlib.sha256(np.ascontiguousarray(y).tobytes()).hexdigest(),
                mask_sha256=A3.sha_array(np.column_stack((tr, ve)), "uint8"),
                config=dataclasses.asdict(CONFIG), seconds=time.time() - t0, status=res["status"],
                checkpoints=res["checkpoints"], diagnostics=res["diagnostics"],
                draw_seconds_mean=float(np.mean([r["seconds"] for r in res["draws"]])) if res["draws"] else None)
    (out / "RESULT.json").write_text(json.dumps(meta, indent=1, default=float) + "\n")
    print(f"block {block} {model}: {res['status']} in {meta['seconds']:.0f} s", flush=True)
    return res["status"]


def summarize(out):
    rows = {}
    for f in sorted(Path(out).glob("block*_D*/RESULT.json")):
        r = json.loads(f.read_text())
        rows.setdefault(r["block"], {})[r["model"]] = r
    shas = {r["response_sha256"] for p in rows.values() for r in p.values()}
    if len(shas) > 1:
        raise SystemExit("jobs used different synthetic responses")
    complete = [b for b, p in rows.items() if all(p.get(m, {}).get("status") == "established" for m in MODELS)]
    s = dict(blocks_run=sorted(rows), complete_pairs=sorted(complete), n_complete=len(complete), required=N_BLOCKS,
             passed=len(complete) == N_BLOCKS,
             jobs={f"{b}_{m}": dict(status=p[m]["status"], n_verify=p[m]["n_verify"], n_train=p[m]["n_train"], seconds=p[m]["seconds"],
                                     draw_seconds=p[m]["draw_seconds_mean"],
                                     last_checkpoint=p[m]["checkpoints"][-1] if p[m]["checkpoints"] else None,
                                     min_ess_bulk=min((x["ess_bulk"] for x in p[m]["diagnostics"]), default=None))
                   for b, p in rows.items() for m in MODELS if m in p})
    (Path(out) / "SUMMARY.json").write_text(json.dumps(s, indent=1, default=float) + "\n")
    print(json.dumps({k: s[k] for k in ("blocks_run", "n_complete", "required", "passed")}))
    return s


def plan():
    d0, masks = design()
    st1 = stage1(masks)
    streams = [A3.seed_stream(job_seed(b, m), CONFIG.checkpoints[-1], CONFIG.chains) for b in range(N_BLOCKS) for m in MODELS]
    disjoint = len(set.union(*streams)) == sum(map(len, streams))
    lo, hi = min(min(s) for s in streams), max(max(s) for s in streams)
    print(dict(stage1=st1, verify=[int(masks[b][1].sum()) for b in st1], train=[int(masks[b][0].sum()) for b in st1],
               seeds_disjoint=disjoint, seed_range=(lo, hi), response_seed=SEED_RESP, keep=CONFIG.keep, particles=CONFIG.particles))
    y = response(d0)
    y2 = response(d0)
    print("response reproducible:", np.array_equal(y, y2), "finite:", bool(np.isfinite(y).all()), "sd", round(float(y.std()), 2))
    return disjoint and np.array_equal(y, y2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true")
    g.add_argument("--job", nargs=2, metavar=("BLOCK", "MODEL"))
    g.add_argument("--summarize", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.plan:
        sys.exit(0 if plan() else 1)
    if a.summarize:
        summarize(a.out)
        sys.exit(0)
    sys.exit(0 if run_job(int(a.job[0]), a.job[1], a.out) == "established" else 3)
