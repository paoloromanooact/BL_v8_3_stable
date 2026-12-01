"""BQ-HMI: independent recount of one bq_cv_psi_smc.py run (draft rev. 5.1, §6ter.7 and §6quater.6).

Extends the weekend recount (reviews/BQ_WEEKEND_20261127/preflight_lf/check_run.py, Codex) with:
- manifest: the job row (block, model, v, generator, replicate, likelihood) must exist once; record counts, response
  seed, mask hash and response hash equal to the manifest; the mask and the record IDs recomputed from MASKS_BY_HARP.csv
  (design order) equal to the hashes the driver saved; sources unchanged during the run;
- grid: only the checkpoints of the run's grid can establish a score; a final prefix off the grid must carry
  score_not_established (diagnostic only), whatever its ESS and MCSE;
- recount: contributions from the main SMC replicates only (control replicates excluded), score, weights ESS and MCSE
  (batch means within chains, chain boundaries kept) recomputed from DRAWS.csv and compared with the last checkpoint;
- training: R-hat and ESS of every psi coordinate on the saved draws per chain (bq_diag).
established = driver status ok AND final checkpoint on the grid AND ESS >= 100 AND MCSE <= 0.1 AND training passes.

    .venv/bin/python scripts/bq_cv_check_run.py <run dir> [--manifest <dir with JOBS.csv and MASKS_BY_HARP.csv>]
Exit 0 when every consistency check holds (established or not, printed in the JSON); 1 with the reason otherwise.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import bq_diag  # noqa: E402

ESS_MIN, MCSE_MAX = 100.0, 0.1


class CheckError(Exception):
    pass


def lme(v):
    m = max(v)
    return m + math.log(math.fsum(math.exp(x - m) for x in v) / len(v))


def batch_mcse(weights, keys):
    by = {}
    for (c, it), w in zip(keys, weights):
        by.setdefault(c, []).append((it, w))
    mean = math.fsum(weights) / len(weights)
    cen = []
    for kv in by.values():
        o = [w for _, w in sorted(kv)]
        nb = min(10, len(o) // 2)
        if nb < 2:
            return math.nan
        width, extra = divmod(len(o), nb)
        off = 0
        for b in range(nb):
            size = width + (b < extra)
            cen.append((math.fsum(o[off:off + size]) - size * mean) / len(weights))
            off += size
    n = len(cen)
    return math.sqrt(n / (n - 1) * math.fsum(x * x for x in cen)) / mean


def manifest_checks(meta, manifest):
    a = meta["args"]
    fb = meta.get("forward_b")
    crit = dict(block_id=str(a.get("block_id")), model=a.get("model"), v=a.get("v"), generator=a.get("response"),
                response_rep=str(a.get("response_rep")), likelihood=a["kind"])
    jobs_csv, masks_csv = "JOBS.csv", "MASKS_BY_HARP.csv"
    if fb is not None:                                   # forward-only run: its own manifest (bq_forward_manifest.py)
        crit = dict(forward_b=str(fb), model=a.get("model"), v=a.get("v"), generator=a.get("response"),
                    response_rep=str(a.get("response_rep")), likelihood=a["kind"])
        jobs_csv, masks_csv = "JOBS_FORWARD.csv", "MASKS_BY_HARP_FORWARD.csv"
    rows = [r for r in csv.DictReader((manifest / jobs_csv).open()) if all(r[k] == v for k, v in crit.items())]
    if len(rows) != 1:
        raise CheckError(f"run outside the manifest: {crit}")
    e = rows[0]
    if "buffer_cr" in e and int(e["buffer_cr"]) != int(meta.get("buffer_cr", 11)):
        raise CheckError(f"buffer {meta.get('buffer_cr', 11)} differs from the manifest ({e['buffer_cr']})")
    if (meta["records"], meta["training_records"], meta["response_seed"]) != (int(e["n_verify"]), int(e["n_train"]), int(e["response_seed"])):
        raise CheckError("record counts or response seed differ from the manifest")
    if meta.get("mask_sha256") != e["mask_sha256"] or meta.get("response_sha256") != e["response_sha256"]:
        raise CheckError("mask or response hash differs from the manifest")
    mrows = [r for r in csv.DictReader((manifest / masks_csv).open())
             if (r["b"] == crit["forward_b"] if fb is not None else r["block_id"] == crit["block_id"])]
    if fb is not None and (int(e["seed_smc"]), int(e["seed_chain"]), int(e["smc_stride"]), int(e["chain_stride"])) != (
            int(meta["seed_smc"]), int(meta["seed_chain"]), int(meta["smc_stride"]), int(meta["chain_stride"])):
        raise CheckError("seeds differ from the forward manifest")
    tr = np.array([int(r["training"]) for r in mrows], bool)
    ve = np.array([int(r["verification"]) for r in mrows], bool)
    ids = np.array([int(r["HARPNUM"]) for r in mrows], dtype="<i8")
    if hashlib.sha256(np.column_stack((tr, ve)).astype("uint8").tobytes()).hexdigest() != meta.get("mask_sha256"):
        raise CheckError("mask recomputed from MASKS_BY_HARP differs from the run")
    if hashlib.sha256(ids.tobytes()).hexdigest() != meta.get("record_ids_sha256"):
        raise CheckError("record IDs recomputed from MASKS_BY_HARP differ from the run")
    if int(tr.sum()) != meta["training_records"] or int(ve.sum()) != meta["records"]:
        raise CheckError("mask counts differ from the run")
    if meta.get("sources_unchanged") is not True:
        raise CheckError("run sources changed")
    return crit


def check(run, manifest=None):
    run = Path(run)
    meta = json.loads((run / "META.json").read_text())
    if meta["status"] != "completed":
        return dict(directory=str(run), status=meta["status"], stop_reason=meta.get("stop_reason"), established=False)
    a = meta["args"]
    job = manifest_checks(meta, Path(manifest)) if manifest else None
    rows = list(csv.DictReader((run / "DRAWS.csv").open()))
    if not rows or len(rows) != meta.get("draws_scored", len(rows)):
        raise CheckError("inconsistent number of scored draws")
    keys = [(int(r["chain"]), int(r["iteration"])) for r in rows]
    if len(keys) != len(set(keys)):
        raise CheckError("duplicate chain/iteration")
    chains = sorted({c for c, _ in keys})
    counts = [sum(c == k for c, _ in keys) for k in chains]
    if chains != list(range(a["chains"])) or len(set(counts)) != 1:
        raise CheckError("unbalanced score contributions")
    terms = []
    for r in rows:
        vals, main = json.loads(r["log_density_all"]), int(r["n_main"])
        if main < 1 or len(vals) != main + int(r["n_extra"]):
            raise CheckError("invalid SMC replicate counts")
        if not math.isclose(lme(vals[:main]), float(r["log_density"]), rel_tol=0, abs_tol=1e-10):
            raise CheckError("score contribution differs from the main SMC replicates (control replicates must be excluded)")
        terms.append(float(r["log_density"]))
    if not all(map(math.isfinite, terms)):
        raise CheckError("non-finite score contribution")
    m = max(terms)
    w = [math.exp(x - m) for x in terms]
    score = m + math.log(math.fsum(w) / len(w))
    ess = math.fsum(w) ** 2 / math.fsum(x * x for x in w)
    mcse = batch_mcse(w, keys)
    last = list(csv.DictReader((run / "CHECKPOINTS.csv").open()))[-1]
    if not (int(last["draws"]) == len(rows) and math.isclose(score, float(last["score"]), rel_tol=0, abs_tol=1e-10)
            and math.isclose(ess, float(last["ess_weights"]), rel_tol=0, abs_tol=1e-9)):
        raise CheckError("score checkpoint disagrees with the draws")
    lm = float(last["mcse"] or "nan")
    if not ((math.isnan(mcse) and math.isnan(lm)) or math.isclose(mcse, lm, rel_tol=0, abs_tol=1e-10)):
        raise CheckError("MCSE checkpoint disagrees with the draws")
    grid = sorted(int(x) for x in str(a["checkpoints"]).split(","))
    on_grid = len(rows) in grid
    if bool(meta.get("final_prefix_on_grid")) != on_grid:
        raise CheckError("final_prefix_on_grid disagrees with the grid")
    if not on_grid and meta["score_status"] != "score_not_established":
        raise CheckError("a final prefix off the grid is not diagnostic-only")
    precise = on_grid and math.isfinite(mcse) and mcse <= MCSE_MAX and ess >= ESS_MIN
    if (meta["score_status"] == "ok") != precise:
        raise CheckError("driver status disagrees with the grid and the thresholds")
    with np.load(run / "TRAINING.npz") as fit:
        if not set(keys) <= set(zip(fit["chain"], fit["iteration"])):
            raise CheckError("a scored draw is absent from the saved training draws")
        psi = [fit["psi"][fit["chain"] == c] for c in chains]
        diag = [bq_diag.diagnose(np.stack(psi)[:, :, p]) for p in range(psi[0].shape[1])]
    tpass = sum(dg["passes"] for dg in diag)
    return dict(directory=str(run), job=job, status="completed", draws=len(rows), on_grid=on_grid, log_score=score, weight_ess=ess,
                mcse=mcse if math.isfinite(mcse) else None, driver_status=meta["score_status"], training_pass=tpass, training_total=len(diag),
                records=meta["records"], established=bool(precise and tpass == len(diag)), max_tail_ratio=meta.get("max_tail_ratio"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run")
    ap.add_argument("--manifest")
    a = ap.parse_args()
    try:
        print(json.dumps(check(a.run, a.manifest)))
    except (CheckError, OSError, KeyError, ValueError) as exc:
        print(json.dumps(dict(directory=a.run, error=str(exc))))
        sys.exit(1)


if __name__ == "__main__":
    main()
