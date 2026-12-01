"""BQ-D on HMI: manifest of the observed inputs for the freeze (draft docs/PROTOCOL_BQ_D_HMI_DRAFT.md), prepared before
any BQ-D fit on the observed tilts. The observed response is NOT read: the design keys come from bq_design.design_frame
(selection and design columns only); the response is fixed by the hashes of its sources and of the code.

Writes INPUTS.csv (P1 catalogue, SILSO), CODE.csv (code that computes the design, the response and the BQ-D fits),
JOBS_OBSERVED.csv (one row: the L1 phase-1 job of scripts/bq_d_l1.py), META.json (keys_sha256, products_sha256).

    .venv/bin/python scripts/bq_d_manifest.py --out reviews/BQ_D_OBSERVED_MANIFEST_<date>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))

CODE = ("scripts/bq_d_l1.py", "scripts/bq_d_manifest.py", "scripts/bq_bic_l1.py", "scripts/bq_l1_profile.py", "python/sharpbl/bq_core.py",
        "python/sharpbl/bq_design.py", "python/sharpbl/bq_observed.py", "python/sharpbl/run_p2.py", "python/sharpbl/p2f_pilot.py",
        "scripts/bq_smc_stability.py", "scripts/bq_woodbury_benchmark.py", "scripts/bq_cv_psi_smc.py", "scripts/bq_identifiability_pilot.py")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    out.mkdir(parents=True)
    from sharpbl import bq_design, run_p2
    import bq_d_l1 as Q
    inputs = [ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", Path(run_p2.SILSO)]
    pd.DataFrame([dict(path=str(p.resolve().relative_to(ROOT.resolve())), sha256=sha(p)) for p in inputs]).to_csv(out / "INPUTS.csv", index=False, lineterminator="\n")
    pd.DataFrame([dict(path=c, sha256=sha(ROOT / c)) for c in CODE]).to_csv(out / "CODE.csv", index=False, lineterminator="\n")
    pd.DataFrame([dict(Q.JOB, response="observed", main_comparison="D3 vs D1", starts=Q.L1.N_STARTS)]).to_csv(
        out / "JOBS_OBSERVED.csv", index=False, lineterminator="\n")
    d = bq_design.design_frame()
    prods = ("INPUTS.csv", "CODE.csv", "JOBS_OBSERVED.csv")
    meta = dict(response_read=False, keys_sha256=bq_design.keys_sha256(d), records=int(len(d)),
                products_sha256={f: sha(out / f) for f in prods},
                note="prepared before the BQ-D freeze; the observed response is fixed by input and code hashes, not read")
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(dict(records=len(d), jobs=1, keys=meta["keys_sha256"][:12])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
