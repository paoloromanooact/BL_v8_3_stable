"""Selftest of the forward-only option of the CV driver (--forward-block) and of its recount path, against the forward
manifest already recounted (reviews/BQ_FORWARD_MANIFEST_20261130). Design, masks and synthetic responses only: no fit,
no SMC, no observed response.

Checks for the four forward blocks b = 0-3:
1. driver setup() masks equal MASKS_BY_HARP_FORWARD (explicit HARPNUM and T_REC per record, design order) and the mask
   hash of JOBS_FORWARD;
2. buffer 0: no CR excluded next to the block (every record before the block start not in a verification family is
   training);
3. no future record in the training (last training CR < first verification CR) and no family shared by training and
   verification;
4. the synthetic responses equal those of the manifest (G0, G1; M0, MQ);
5. bq_cv_check_run.manifest_checks accepts a META built from these masks with the manifest seeds and refuses a wrong
   seed, a wrong block and a buffer other than 0;
6. the driver refuses --forward-block with --block-id, with --buffer 11 or with the synthetic design, before any output.

    .venv/bin/python scripts/bq_forward_driver_selftest.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_cv_check_run as CR  # noqa: E402
import bq_cv_psi_smc as DV  # noqa: E402
from sharpbl import bq_design  # noqa: E402

FWD = ROOT / "reviews/BQ_FORWARD_MANIFEST_20261130"


def h(b):
    return hashlib.sha256(b).hexdigest()


def main():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}")

    f = bq_design.design_frame()
    M = pd.read_csv(FWD / "MASKS_BY_HARP_FORWARD.csv")
    J = pd.read_csv(FWD / "JOBS_FORWARD.csv")
    good = [True] * 4
    metas = {}
    for b in range(4):
        ns = dict(synthetic_design=False, v="none", size=0, block_id=None, response_rep=0, kind="L2", buffer=0, forward_block=b)
        d, blk, tr, ve, y = DV.setup(SimpleNamespace(model="MQ", response="G1", **ns))
        m = M[M.b == b]
        ids_ok = m.HARPNUM.tolist() == f.HARPNUM.tolist() and m.T_REC.tolist() == f.T_REC.tolist()
        mh = h(np.column_stack((tr, ve)).astype("uint8").tobytes())
        good[0] &= ids_ok and np.array_equal(m.training.to_numpy().astype(bool), tr) and np.array_equal(m.verification.to_numpy().astype(bool), ve) \
            and (J[J.forward_b == b].mask_sha256 == mh).all()
        before = d.t < blk[0]
        fam_ver = np.isin(d.fam, d.fam[ve])
        good[1] &= np.array_equal(tr, before & ~fam_ver)
        good[2] &= bool(d.t[tr].max() < d.t[ve].min()) and not (set(d.fam[tr]) & set(d.fam[ve]))
        for gen in ("G0", "G1"):
            for model in ("M0", "MQ"):
                _, _, _, _, yg = DV.setup(SimpleNamespace(model=model, response=gen, **ns))
                row = J[(J.forward_b == b) & (J.generator == gen) & (J.model == model)].iloc[0]
                good[3] &= h(np.asarray(yg, dtype="<f8").tobytes()) == row.response_sha256
        row = J[(J.forward_b == b) & (J.generator == "G1") & (J.model == "MQ")].iloc[0]
        metas[b] = dict(args=dict(block_id=None, model="MQ", v="none", response="G1", response_rep=0, kind="L2"), forward_b=b, buffer_cr=0,
                        records=int(ve.sum()), training_records=int(tr.sum()), response_seed=int(row.response_seed), mask_sha256=mh,
                        response_sha256=h(np.asarray(y, dtype="<f8").tobytes()),
                        record_ids_sha256=h(np.asarray(f.HARPNUM.to_numpy(), dtype="<i8").tobytes()), sources_unchanged=True,
                        seed_smc=int(row.seed_smc), seed_chain=int(row.seed_chain), smc_stride=int(row.smc_stride), chain_stride=int(row.chain_stride))
        print(f"  b={b}: CR {int(f.CR.min() + blk[0])}-{int(f.CR.min() + blk[1])}, training {int(tr.sum())}, verification {int(ve.sum())}")
    ok("setup() masks equal MASKS_BY_HARP_FORWARD with explicit HARPNUM/T_REC, and the JOBS_FORWARD mask hash, for b = 0-3", good[0])
    ok("buffer 0: training = every earlier record outside the verification families", good[1])
    ok("no future record and no family shared by training and verification", good[2])
    ok("synthetic responses equal the manifest (G0, G1 x M0, MQ)", good[3])
    passed = all(_try(lambda: CR.manifest_checks(metas[b], FWD)) is None for b in range(4))
    bad_seed = dict(metas[2], seed_smc=metas[2]["seed_smc"] + 1)
    bad_block = dict(metas[2], forward_b=1)
    bad_buffer = dict(metas[2], buffer_cr=11)
    errs = [_try(lambda m=m: CR.manifest_checks(m, FWD)) for m in (bad_seed, bad_block, bad_buffer)]
    ok("recount: forward runs matched to JOBS_FORWARD/MASKS_BY_HARP_FORWARD; wrong seed, block and buffer refused",
       passed and all(e is not None for e in errs), str(errs))
    py = sys.executable
    with tempfile.TemporaryDirectory() as td:
        outs = []
        for extra in (["--block-id", "6"], ["--buffer", "11"], ["--buffer", "0", "--synthetic-design"]):
            o = Path(td) / f"o{len(outs)}"
            r = subprocess.run([py, str(ROOT / "scripts/bq_cv_psi_smc.py"), "--kind", "L2", "--response", "G1", "--forward-block", "2",
                                "--out", str(o)] + (["--buffer", "0"] if "--buffer" not in extra else []) + extra,
                               capture_output=True, text=True, cwd=ROOT)
            outs.append((r.returncode != 0 and "forward-block" in (r.stdout + r.stderr) and not o.exists()))
    ok("driver refuses --forward-block with --block-id, --buffer 11 or the synthetic design, before any output", all(outs), str(outs))
    print(f"selftest: {sum(res)}/{len(res)}")
    return 0 if all(res) else 1


def _try(fn):
    try:
        fn()
        return None
    except CR.CheckError as exc:
        return str(exc)


if __name__ == "__main__":
    sys.exit(main())
