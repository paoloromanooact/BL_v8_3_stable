"""BQ-HMI sensitivity manifests (draft rev. 5.1, §6quater.2), from the T3 design and the synthetic responses only.

1. v HN20 (first sensitivity): L2, G0 and G1, M0 and MQ, the ten blocks, buffer 11. For every block the record IDs,
   the mask hash and the response hash must equal those of the main manifest (v none), and the response seed too.
2. Buffer 22: the same blocks with masks recomputed with buffer 22 (bq_cv.cv_masks). For every block: the verification
   IDs and the response are identical to buffer 11; the buffer-22 training is a subset of the buffer-11 training; the
   lost records and the residual training support per cycle x hemisphere (cells c24N, c24S, c25N, c25S) are reported.
   The CV driver still fixes buffer 11 on the HMI design: this manifest alone does not make the sensitivity runnable.

Outputs (CSV with LF line endings): JOBS_VHN20.csv, JOBS_BUFFER22.csv, MASKS_BY_HARP_BUFFER22.csv, BUFFER22_SUPPORT.csv,
CHECKS.json and META.json (SHA of inputs, code and products).

    .venv/bin/python scripts/bq_sensitivity_manifests.py --main reviews/BQ_WEEKEND_20261127/preflight_lf --out <dir>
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

BLOCKS = (5, 6, 3, 8, 0, 1, 2, 4, 7, 9)
CELLS = ("c24N", "c24S", "c25N", "c25S")


def h(b):
    return hashlib.sha256(b).hexdigest()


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
    import bq_woodbury_benchmark as W
    ids = W.design().HARPNUM.to_numpy()
    ids_sha = h(np.asarray(ids, dtype="<i8").tobytes())
    checks, vrows, brows, mrows, srows = [], [], [], [], []
    for b in BLOCKS:
        for gen in ("G0", "G1"):
            for model in ("M0", "MQ"):
                ns = dict(synthetic_design=False, model=model, size=0, block_id=b, response=gen, response_rep=0, kind="L2")
                d1, blk, tr1, ve1, y1 = DV.setup(SimpleNamespace(v="hn20", **ns))
                main_row = key[(str(b), gen, "L2", model)]
                m_hash, r_hash = h(np.column_stack((tr1, ve1)).astype("uint8").tobytes()), h(np.asarray(y1, dtype="<f8").tobytes())
                seed = DV.SEED_RESP + 1000 * DV.GENS.index(gen)
                same = (m_hash == main_row["mask_sha256"] and r_hash == main_row["response_sha256"] and seed == int(main_row["response_seed"])
                        and int(tr1.sum()) == int(main_row["n_train"]) and int(ve1.sum()) == int(main_row["n_verify"]) and d1.with_v)
                checks.append(dict(check="vhn20_equal_to_main", block=b, generator=gen, model=model, ok=bool(same)))
                vrows.append(dict(main_row, v="hn20", stage="sensitivity_vhn20", mask_sha256=m_hash, response_sha256=r_hash))
                # buffer 22 (masks do not depend on v or on the model; computed once per block below)
        d, blk, tr11, ve11, y = DV.setup(SimpleNamespace(synthetic_design=False, v="none", model="MQ", size=0, block_id=b, response="G1",
                                                         response_rep=0, kind="L2"))
        tr22, ve22 = DV.CV.cv_masks(d, blk, 22)
        ok_ver = bool(np.array_equal(ve22, ve11))
        ok_sub = bool(not np.any(tr22 & ~tr11))
        checks.append(dict(check="buffer22_verification_identical_and_training_subset", block=b, generator="all", model="all", ok=ok_ver and ok_sub))
        m22 = h(np.column_stack((tr22, ve22)).astype("uint8").tobytes())
        sup = dict(block=b, n_verify=int(ve22.sum()), n_train_b11=int(tr11.sum()), n_train_b22=int(tr22.sum()), lost=int(tr11.sum() - tr22.sum()))
        for ci, cname in enumerate(CELLS):
            sup[f"train_b11_{cname}"] = int((tr11 & (d.cell == ci)).sum())
            sup[f"train_b22_{cname}"] = int((tr22 & (d.cell == ci)).sum())
            sup[f"verify_{cname}"] = int((ve22 & (d.cell == ci)).sum())
        srows.append(sup)
        for gen in ("G0", "G1"):
            for model in ("M0", "MQ"):
                r = key[(str(b), gen, "L2", model)]
                _, _, _, _, yg = DV.setup(SimpleNamespace(synthetic_design=False, v="none", model=model, size=0, block_id=b, response=gen,
                                                          response_rep=0, kind="L2"))
                same_y = h(np.asarray(yg, dtype="<f8").tobytes()) == r["response_sha256"]
                checks.append(dict(check="buffer22_response_identical", block=b, generator=gen, model=model, ok=bool(same_y)))
                brows.append(dict(r, buffer_cr=22, stage="sensitivity_buffer22", n_train=int(tr22.sum()), n_verify=int(ve22.sum()), mask_sha256=m22))
        for pos, hp in enumerate(ids):
            mrows.append(dict(block_id=b, HARPNUM=int(hp), CR=int(d.t[pos]), training=int(tr22[pos]), verification=int(ve22[pos])))
    cols = list(jobs[0].keys())
    pd.DataFrame(vrows, columns=cols).to_csv(out / "JOBS_VHN20.csv", index=False, lineterminator="\n")
    pd.DataFrame(brows, columns=cols).to_csv(out / "JOBS_BUFFER22.csv", index=False, lineterminator="\n")
    pd.DataFrame(mrows).to_csv(out / "MASKS_BY_HARP_BUFFER22.csv", index=False, lineterminator="\n")
    pd.DataFrame(srows).to_csv(out / "BUFFER22_SUPPORT.csv", index=False, lineterminator="\n")
    pd.DataFrame(checks).to_csv(out / "CHECKS.csv", index=False, lineterminator="\n")
    allok = all(c["ok"] for c in checks)
    prods = ("JOBS_VHN20.csv", "JOBS_BUFFER22.csv", "MASKS_BY_HARP_BUFFER22.csv", "BUFFER22_SUPPORT.csv", "CHECKS.csv")
    meta = dict(all_checks_ok=allok, n_checks=len(checks), record_ids_sha256=ids_sha,
                main_manifest={f: h((main_dir / f).read_bytes()) for f in ("JOBS.csv", "MASKS_BY_HARP.csv", "META.json")},
                code_sha256={p: h((ROOT / p).read_bytes()) for p in ("scripts/bq_sensitivity_manifests.py", "scripts/bq_cv_psi_smc.py", "python/sharpbl/bq_cv.py")},
                products_sha256={f: h((out / f).read_bytes()) for f in prods},
                note="design and synthetic responses only; the CV driver fixes buffer 11 on the HMI design, so buffer 22 needs a driver option")
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(pd.DataFrame(srows)[["block", "n_verify", "n_train_b11", "n_train_b22", "lost"] + [f"train_b22_{c}" for c in CELLS]].to_string(index=False))
    print(json.dumps(dict(all_checks_ok=allok, n_checks=len(checks), failed=[c for c in checks if not c["ok"]][:5])))
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
