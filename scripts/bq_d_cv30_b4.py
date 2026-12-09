"""B4 with 30 temporal blocks: convergence and score test of the A3 machinery on SYNTHETIC responses (proposal of 9 Dec 2026,
reviews/NOTE_CODEX/B4_30_BLOCCHI_PROPOSTA_PER_CODEX.txt; agreed in principle by Codex and Gianluca). No observed tilt is read.

Why: with 20 blocks, block 16 (211 verification records) did not establish its SMC score (B4 19/20,
reviews/BQ_D_CV20_B4_REVIEW_20261207/ESITO_B4_20261207.md); every block up to 199 records passed. With 30 blocks the largest
verification block has 145 records.
- Design: BQ-D sample S (2485), 30 contiguous CR blocks (bq_cv.cv_blocks(n_t, 30)), buffer 11 CR, families of the
  verification block excluded from its training (bq_cv.cv_masks); verification 3-145, training 1946-2452. Same rules for D1
  and D3.
- Response: THE SAME synthetic L2 replicate as the 20-block B4 (bq_d_cv20_b4.response, seed 36_859_000): only the partition
  changes, so the two collaudi are directly comparable.
- Jobs: bq_d_a3.evaluate_block UNCHANGED, Config(keep = 3000), 500 particles, checkpoints 240/320/400; criteria unchanged
  (R-hat <= 1.01, ESS bulk/tail >= 400, score MCSE <= 0.1, weights ESS >= 100); seeds 37_020_000 + 1000 * (2 * block +
  model) (model 0 = D1, 1 = D3), streams checked disjoint (seed-registry addendum before the pilot).
- Stages: pilot = the three largest verification blocks (23, 27, 7) and the smallest training (25), both models; then all
  30 blocks. B4-30 passes only with 30/30 complete pairs.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv30_b4.py --plan
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv30_b4.py --job BLOCK MODEL --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_cv30_b4.py --summarize --out <dir>
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
import bq_bic_l1 as L1  # noqa: E402
import bq_d_a3 as A3  # noqa: E402
import bq_d_cv20_b4 as B20  # noqa: E402  (synthetic response and configuration of the 20-block B4, unchanged)
from sharpbl import bq_cv as CV  # noqa: E402

N_BLOCKS, BUFFER = 30, B20.BUFFER
SEED_JOBS = 37_020_000
CONFIG = B20.CONFIG
MODELS = B20.MODELS
PILOT = (23, 27, 7, 25)


def design():
    d0 = L1.design(False)
    masks = [CV.cv_masks(d0, b, BUFFER) for b in CV.cv_blocks(d0.n_t, N_BLOCKS)]
    nv = [int(v.sum()) for _, v in masks]
    if (min(nv), max(nv), sum(nv)) != (3, 145, d0.n):
        raise SystemExit("30-block design differs from the checked one")
    return d0, masks


def pilot_blocks(masks):
    nv = [int(v.sum()) for _, v in masks]
    nt = [int(t.sum()) for t, _ in masks]
    largest = sorted(range(N_BLOCKS), key=lambda b: -nv[b])[:3]
    return tuple(largest) + (int(np.argmin(nt)),)


def job_seed(block, model):
    return SEED_JOBS + 1000 * (2 * block + MODELS.index(model))


def run_job(block, model, out):
    d0, masks = design()
    tr, ve = masks[block]
    y = B20.response(d0)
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


def summarize(out, required=N_BLOCKS):
    rows = {}
    for f in sorted(Path(out).glob("block*_D*/RESULT.json")):
        r = json.loads(f.read_text())
        rows.setdefault(r["block"], {})[r["model"]] = r
    shas = {r["response_sha256"] for p in rows.values() for r in p.values()}
    if len(shas) > 1:
        raise SystemExit("jobs used different synthetic responses")
    complete = [b for b, p in rows.items() if all(p.get(m, {}).get("status") == "established" for m in MODELS)]
    s = dict(blocks_run=sorted(rows), complete_pairs=sorted(complete), n_complete=len(complete), required=required,
             passed=len(complete) == required,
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
    pb = pilot_blocks(masks)
    streams = [A3.seed_stream(job_seed(b, m), CONFIG.checkpoints[-1], CONFIG.chains) for b in range(N_BLOCKS) for m in MODELS]
    s20 = [A3.seed_stream(B20.job_seed(b, m), CONFIG.checkpoints[-1], CONFIG.chains) for b in range(B20.N_BLOCKS) for m in MODELS]
    disjoint = len(set.union(*streams)) == sum(map(len, streams))
    apart = not (set.union(*streams) & set.union(*s20))
    lo, hi = min(min(s) for s in streams), max(max(s) for s in streams)
    y = B20.response(d0)
    same = hashlib.sha256(np.ascontiguousarray(y).tobytes()).hexdigest() == json.loads(
        (ROOT / "reviews/BQ_D_CV20_B4_20261207/block17_D1/RESULT.json").read_text())["response_sha256"]
    print(dict(pilot=pb, pilot_expected=PILOT, verify=[int(masks[b][1].sum()) for b in pb], train=[int(masks[b][0].sum()) for b in pb],
               seeds_disjoint=disjoint, apart_from_B4_20=apart, seed_range=(lo, hi), keep=CONFIG.keep, particles=CONFIG.particles,
               same_response_as_B4_20=same))
    return disjoint and apart and same and pb == PILOT


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true")
    g.add_argument("--job", nargs=2, metavar=("BLOCK", "MODEL"))
    g.add_argument("--summarize", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--required", type=int, default=N_BLOCKS)
    a = ap.parse_args()
    if a.plan:
        sys.exit(0 if plan() else 1)
    if a.summarize:
        summarize(a.out, a.required)
        sys.exit(0)
    sys.exit(0 if run_job(int(a.job[0]), a.job[1], a.out) == "established" else 3)
