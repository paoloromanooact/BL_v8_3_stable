"""Independent recount of the BQ-HMI forward-only manifest (scripts/bq_forward_manifest.py).

Own code: it imports neither bq_cv nor the driver. From the design records of the observed-input manifest (RECORDS.csv:
HARPNUM, T_REC, CR, family_id, in design order; its keys checked against META keys_sha256) it rebuilds the partition of
the CR calendar (ten contiguous intervals, remainder to the first; the last four are the forward blocks), the masks
(training = CR before the block start minus the records of families present in the verification; verification = CR of
the block), and checks against the products: record IDs and order, masks per record, mask hashes, block counts, the
temporal order (last training CR < first verification CR), no family shared by training and verification, verification
identical to the main manifest's blocks 6-9, the seeds of the jobs (SMC 36_446_000 + 3000 b, chains 36_444_000 + 300 +
10 b) and the product hashes in META.

    .venv/bin/python scripts/bq_forward_manifest_recount.py <forward dir> --records <RECORDS.csv> --main <main manifest dir>
    .venv/bin/python scripts/bq_forward_manifest_recount.py --selftest     (tampered copies refused)
Exit 0 and "recount: all checks passed" only if every check holds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "reviews/BQ_OBSERVED_MANIFEST_20261130/RECORDS.csv"
MAIN = ROOT / "reviews/BQ_WEEKEND_20261127/preflight_lf"
FWD = ROOT / "reviews/BQ_FORWARD_MANIFEST_20261130"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def recount(fwd, records=RECORDS, main=MAIN):
    fwd, pr = Path(fwd), []
    R = pd.read_csv(records)
    meta = json.loads((fwd / "META.json").read_text())
    if meta.get("keys_sha256") != sha("".join(f"{h}|{t}\n" for h, t in zip(R.HARPNUM, R.T_REC)).encode()):
        pr.append("design keys differ from META keys_sha256")
    t = (R.CR - R.CR.min()).to_numpy()
    n_t = int(R.CR.max() - R.CR.min() + 1)
    base, rem = divmod(n_t, 10)
    bounds, lo = [], 0
    for i in range(10):
        ln = base + (i < rem)
        bounds.append((lo, lo + ln - 1))
        lo += ln
    if n_t != 221 or bounds[5][1] + 1 != 133 or any(hi - lo + 1 != 22 for lo, hi in bounds[6:]):
        pr.append(f"partition differs from 133 + 4 x 22 ({bounds})")
    M = pd.read_csv(fwd / "MASKS_BY_HARP_FORWARD.csv")
    B = pd.read_csv(fwd / "BLOCKS_FORWARD.csv")
    J = pd.read_csv(fwd / "JOBS_FORWARD.csv")
    MM = pd.read_csv(Path(main) / "MASKS_BY_HARP.csv")
    fam = R.family_id.to_numpy()
    for b, (blo, bhi) in enumerate(bounds[6:]):
        ve = (t >= blo) & (t <= bhi)
        tr = (t < blo) & ~np.isin(fam, fam[ve])
        m = M[M.b == b]
        if m.HARPNUM.tolist() != R.HARPNUM.tolist() or m.T_REC.tolist() != R.T_REC.tolist():
            pr.append(f"block {b}: record IDs or order differ")
            continue
        if not (np.array_equal(m.training.to_numpy().astype(bool), tr) and np.array_equal(m.verification.to_numpy().astype(bool), ve)):
            pr.append(f"block {b}: masks differ")
        st, sv = m.training.to_numpy().astype(bool), m.verification.to_numpy().astype(bool)
        if st.any() and sv.any() and R.CR[st].max() >= R.CR[sv].min():
            pr.append(f"block {b}: training not strictly before the verification")
        if set(fam[st]) & set(fam[sv]):
            pr.append(f"block {b}: a family is in both training and verification")
        mh = sha(np.column_stack((tr, ve)).astype("uint8").tobytes())
        row = B[B.b == b].iloc[0]
        if (row.mask_sha256, int(row.n_train), int(row.n_verify), int(row.CR_min), int(row.CR_max)) != (mh, int(tr.sum()), int(ve.sum()),
                                                                                                  int(R.CR.min() + blo), int(R.CR.min() + bhi)):
            pr.append(f"block {b}: BLOCKS_FORWARD row differs")
        mm = MM[MM.block_id == 6 + b]
        if mm.HARPNUM.tolist() != R.HARPNUM.tolist() or not np.array_equal(mm.verification.to_numpy().astype(bool), ve):
            pr.append(f"block {b}: verification differs from main block {6 + b}")
        jb = J[J.forward_b == b]
        if len(jb) != 4 or (jb.mask_sha256 != mh).any() or (jb.buffer_cr != 0).any() or (jb.seed_smc != 36_446_000 + 3000 * b).any() \
                or (jb.seed_chain != 36_444_000 + 300 + 10 * b).any() or (jb.n_train != tr.sum()).any():
            pr.append(f"block {b}: jobs differ (mask hash, buffer, seeds or counts)")
    for f, hx in meta["products_sha256"].items():
        if sha((fwd / f).read_bytes()) != hx:
            pr.append(f"product hash differs: {f}")
    return pr


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}")

    ok("recount of the manifest passes", not recount(FWD), str(recount(FWD)))
    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "F"
        shutil.copytree(FWD, cp)
        M = pd.read_csv(cp / "MASKS_BY_HARP_FORWARD.csv")
        i = M.index[(M.b == 1) & (M.verification == 1)][0]
        M.loc[i, "training"] = 1                          # a verification record put in training
        M.to_csv(cp / "MASKS_BY_HARP_FORWARD.csv", index=False, lineterminator="\n")
        p1 = recount(cp)
        ok("tampered mask (verification record also in training) refused", any("masks differ" in x for x in p1) and any("family" in x or "strictly" in x for x in p1), str(p1))
        shutil.rmtree(cp)
        shutil.copytree(FWD, cp)
        J = pd.read_csv(cp / "JOBS_FORWARD.csv")
        J.loc[0, "seed_smc"] += 1
        J.to_csv(cp / "JOBS_FORWARD.csv", index=False, lineterminator="\n")
        p2 = recount(cp)
        ok("tampered seed refused", any("jobs differ" in x for x in p2), str(p2))
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fwd", nargs="?", default=str(FWD))
    ap.add_argument("--records", default=str(RECORDS))
    ap.add_argument("--main", default=str(MAIN))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    pr = recount(a.fwd, a.records, a.main)
    print("recount: all checks passed" if not pr else "recount: " + "; ".join(pr))
    return 0 if not pr else 1


if __name__ == "__main__":
    sys.exit(main())
