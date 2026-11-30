"""BQ-HMI forward-only comparison: manifest of blocks and masks (draft rev. 5.1 §6, rules of Codex 30 Nov), from the
design and the synthetic responses only (no observed response).

Rules: the ten contiguous CR intervals of the main comparison (bq_cv.cv_blocks, remainder to the first ones); the first
six (133 CR with 221) are the initial training, the last four (22 CR each) are the forward blocks b = 0-3, identical to
main blocks 6-9. Training of block b: every record with CR before the start of the block (buffer_cr = 0; earlier
forward blocks enter the training after their score), minus every record of a P1e family present in the verification of
block b. Overall comparison only with 4/4 valid blocks for both models; otherwise per-block differences and coverage.
Seeds (variant 3): SMC 36_446_000 + 3000 b (stride 1000), chains 36_444_000 + 300 + 10 b (stride 1).

Outputs (LF): BLOCKS_FORWARD.csv (calendar and CR range, counts, families excluded, support per cycle x hemisphere,
activity ranges), MASKS_BY_HARP_FORWARD.csv (b, HARPNUM, T_REC, CR, training, verification), JOBS_FORWARD.csv (L2, G0 and
G1, M0 and MQ: mask and response hashes, seeds), CHECKS.csv, META.json.

    .venv/bin/python scripts/bq_forward_manifest.py --main reviews/BQ_WEEKEND_20261127/preflight_lf --out <dir>
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_cv_psi_smc as DV  # noqa: E402
from sharpbl import bq_cv as CV, bq_design, bq_forward as FW  # noqa: E402

CELLS = ("c24N", "c24S", "c25N", "c25S")
SEED_SMC, SMC_STRIDE, SEED_CHAIN, VARIANT = 36_446_000, 1000, 36_444_000, 3


def h(b):
    return hashlib.sha256(b).hexdigest()


def mask_hash(tr, ve):
    return h(np.column_stack((tr, ve)).astype("uint8").tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--main", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    main_dir, out = Path(a.main), Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    out.mkdir(parents=True)
    jobs = list(csv.DictReader((main_dir / "JOBS.csv").open()))
    key = {(r["block_id"], r["generator"], r["likelihood"], r["model"]): r for r in jobs}
    mains = pd.read_csv(main_dir / "MASKS_BY_HARP.csv")
    f = bq_design.design_frame()
    checks, brows, mrows, jrows = [], [], [], []
    d, _, _, _, _ = DV.setup(SimpleNamespace(synthetic_design=False, v="none", model="MQ", size=0, block_id=0, response="G1", response_rep=0, kind="L2"))
    checks.append(dict(check="design_order_and_calendar_equal_to_design_frame", b="all", ok=bool(np.array_equal(f.CR.to_numpy() - f.CR.min(), d.t))))
    fb = FW.forward_blocks(d.n_t)
    lens = [hi - lo + 1 for lo, hi in CV.cv_blocks(d.n_t)]
    checks.append(dict(check="partition_133_initial_and_4x22", b="all", ok=sum(lens[:6]) == 133 and [hi - lo + 1 for lo, hi in fb] == [22] * 4))
    prev_hi = -1
    for b, blk in enumerate(fb):
        main_id = FW.FORWARD_FIRST + b
        tr, ve = FW.forward_masks(d, blk)
        mh = mask_hash(tr, ve)
        mm = mains[mains.block_id == main_id]
        same_ver = mm.HARPNUM.tolist() == f.HARPNUM.tolist() and np.array_equal(mm.verification.to_numpy().astype(bool), ve)
        checks.append(dict(check="verification_identical_to_main_block", b=b, ok=bool(same_ver)))
        checks.append(dict(check="training_strictly_before_block", b=b, ok=bool(d.t[tr].max() < blk[0]) if tr.any() else False))
        checks.append(dict(check="no_family_shared_by_training_and_verification", b=b, ok=not set(d.fam[tr]) & set(d.fam[ve])))
        checks.append(dict(check="contiguous_after_previous_block", b=b, ok=blk[0] == prev_hi + 1 if b else blk[0] == sum(lens[:6])))
        prev_hi = blk[1]
        before = d.t < blk[0]
        row = dict(b=b, main_block_id=main_id, calendar_index_min=blk[0], calendar_index_max=blk[1], CR_min=int(f.CR.min() + blk[0]),
                   CR_max=int(f.CR.min() + blk[1]), training_CR_max=int(f.CR.min() + blk[0] - 1), n_before=int(before.sum()), n_train=int(tr.sum()),
                   n_verify=int(ve.sum()), n_family_excluded=int((before & ~tr).sum()),
                   families_in_verification=int(len(set(d.fam[ve]))), families_excluded=int(len(set(d.fam[before & ~tr]))),
                   a_train_min=float(d.a[tr].min()), a_train_max=float(d.a[tr].max()), a_ver_min=float(d.a[ve].min()), a_ver_max=float(d.a[ve].max()),
                   mask_sha256=mh)
        for ci, cn in enumerate(CELLS):
            row[f"train_{cn}"] = int((tr & (d.cell == ci)).sum())
            row[f"verify_{cn}"] = int((ve & (d.cell == ci)).sum())
        row["prior_dominated_cells"] = ";".join(cn for ci, cn in enumerate(CELLS) if row[f"verify_{cn}"] > 0 and row[f"train_{cn}"] == 0)
        brows.append(row)
        for pos in range(d.n):
            mrows.append(dict(b=b, HARPNUM=int(f.HARPNUM.iat[pos]), T_REC=f.T_REC.iat[pos], CR=int(f.CR.iat[pos]), training=int(tr[pos]), verification=int(ve[pos])))
        for gen in ("G0", "G1"):
            for model in ("M0", "MQ"):
                r = key[(str(main_id), gen, "L2", model)]
                _, _, _, _, y = DV.setup(SimpleNamespace(synthetic_design=False, v="none", model=model, size=0, block_id=main_id, response=gen,
                                                         response_rep=0, kind="L2"))
                same_y = h(np.asarray(y, dtype="<f8").tobytes()) == r["response_sha256"]
                checks.append(dict(check=f"response_identical_to_main_{gen}_{model}", b=b, ok=bool(same_y)))
                jrows.append(dict(r, block_order=b + 1, stage="forward_only", block_id=main_id, buffer_cr=0, n_train=int(tr.sum()),
                                  n_verify=int(ve.sum()), mask_sha256=mh, forward_b=b, variant=VARIANT, seed_smc=SEED_SMC + 3000 * b,
                                  smc_stride=SMC_STRIDE, seed_chain=SEED_CHAIN + 100 * VARIANT + 10 * b, chain_stride=1))
    pd.DataFrame(brows).to_csv(out / "BLOCKS_FORWARD.csv", index=False, lineterminator="\n")
    pd.DataFrame(mrows).to_csv(out / "MASKS_BY_HARP_FORWARD.csv", index=False, lineterminator="\n")
    pd.DataFrame(jrows).to_csv(out / "JOBS_FORWARD.csv", index=False, lineterminator="\n")
    pd.DataFrame(checks).to_csv(out / "CHECKS.csv", index=False, lineterminator="\n")
    allok = all(c["ok"] for c in checks)
    prods = ("BLOCKS_FORWARD.csv", "MASKS_BY_HARP_FORWARD.csv", "JOBS_FORWARD.csv", "CHECKS.csv")
    meta = dict(all_checks_ok=allok, n_checks=len(checks), keys_sha256=bq_design.keys_sha256(f), response_read=False,
                rules=dict(partition="cv_blocks(221): 10 contiguous intervals, remainder to the first; 6 initial (133 CR), 4 forward blocks of 22 CR = main blocks 6-9",
                           training="records with CR before the block start, buffer_cr 0, earlier blocks added after their score",
                           families="training records of any P1e family present in the block verification excluded",
                           comparison="overall only with 4/4 valid blocks for both models; otherwise per-block differences and coverage"),
                main_manifest={x: h((main_dir / x).read_bytes()) for x in ("JOBS.csv", "MASKS_BY_HARP.csv", "META.json")},
                code_sha256={p: h((ROOT / p).read_bytes()) for p in ("scripts/bq_forward_manifest.py", "python/sharpbl/bq_cv.py", "python/sharpbl/bq_forward.py", "python/sharpbl/bq_design.py", "scripts/bq_cv_psi_smc.py")},
                products_sha256={x: h((out / x).read_bytes()) for x in prods},
                note="design and synthetic responses only; the CV driver needs a forward option (masks of bq_forward.forward_masks) before these jobs can run")
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(pd.DataFrame(brows)[["b", "main_block_id", "CR_min", "CR_max", "n_before", "n_train", "n_verify", "n_family_excluded", "prior_dominated_cells"]].to_string(index=False))
    print(json.dumps(dict(all_checks_ok=allok, n_checks=len(checks), failed=[c for c in checks if not c["ok"]][:5])))
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
