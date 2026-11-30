"""BQ-HMI: comparison gate for one likelihood and configuration over the blocks (draft rev. 5.1, §6ter.9, §6quater.6).

For every block of the manifest (or of --blocks) the M0 and MQ runs named b{block}_{generator}_r{rep}_{L}_{model}_{v}
are recounted with bq_cv_check_run.check. A block is valid only if BOTH models are established there (intersection).
Status: full (all blocks valid), partial (8 or 9 of 10 valid), comparison_not_established (fewer than 8). Every
missing block is listed with the reason per model and its number of verification records. The gate never looks at
which model scores better; it only reports validity.

    .venv/bin/python scripts/bq_cv_gate.py --runs <dir> --likelihood L2 --generator G1 [--rep 0 --v none]
        [--manifest <dir>] [--blocks 0,1,...]
Exit 0 for full or partial, 2 for comparison_not_established, 1 for a malformed input.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bq_cv_check_run as CHK  # noqa: E402

MIN_FULL, MIN_PARTIAL = 10, 8


def evaluate(runs, likelihood, generator, rep=0, v="none", manifest=None, blocks=None):
    runs = Path(runs)
    if blocks is None:
        if manifest is None:
            raise ValueError("give --manifest or --blocks")
        jobs = [r for r in csv.DictReader((Path(manifest) / "JOBS.csv").open())
                if r["likelihood"] == likelihood and r["generator"] == generator and r["response_rep"] == str(rep) and r["v"] == v]
        blocks = sorted({int(r["block_id"]) for r in jobs})
    per, valid = {}, []
    for b in blocks:
        res = {}
        for model in ("M0", "MQ"):
            d = runs / f"b{b}_{generator}_r{rep}_{likelihood}_{model}_{v}"
            if not d.exists():
                res[model] = dict(established=False, reason="run missing")
                continue
            try:
                c = CHK.check(d, manifest)
                reason = "" if c["established"] else (
                    f"status {c['status']}" if c.get("status") != "completed" else
                    "off-grid final prefix" if not c["on_grid"] else
                    f"training {c['training_pass']}/{c['training_total']}" if c["training_pass"] != c["training_total"] else
                    f"precision (ESS {c['weight_ess']:.1f}, MCSE {c['mcse']})")
                res[model] = dict(established=c["established"], reason=reason, records=c.get("records"), draws=c.get("draws"))
            except CHK.CheckError as exc:
                res[model] = dict(established=False, reason=f"recount failed: {exc}")
        per[b] = res
        if all(r["established"] for r in res.values()):
            valid.append(b)
    n = len(blocks)
    status = "full" if len(valid) == n and n >= MIN_FULL else "partial" if len(valid) >= MIN_PARTIAL else "comparison_not_established"
    missing = [dict(block=b, records=next((r.get("records") for r in per[b].values() if r.get("records") is not None), None),
                    reasons={m: r["reason"] for m, r in per[b].items() if not r["established"]}) for b in blocks if b not in valid]
    return dict(likelihood=likelihood, generator=generator, rep=rep, v=v, blocks=blocks, valid_blocks=valid, n_valid=len(valid),
                status=status, missing=missing)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--likelihood", required=True)
    ap.add_argument("--generator", required=True)
    ap.add_argument("--rep", type=int, default=0)
    ap.add_argument("--v", default="none")
    ap.add_argument("--manifest")
    ap.add_argument("--blocks")
    a = ap.parse_args()
    try:
        out = evaluate(a.runs, a.likelihood, a.generator, a.rep, a.v, a.manifest,
                       [int(x) for x in a.blocks.split(",")] if a.blocks else None)
    except (ValueError, OSError, KeyError) as exc:
        print(json.dumps(dict(error=str(exc))))
        sys.exit(1)
    print(json.dumps(out))
    sys.exit(0 if out["status"] in ("full", "partial") else 2)


if __name__ == "__main__":
    main()
