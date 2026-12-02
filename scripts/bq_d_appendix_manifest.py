"""BQ-D appendix A: manifest of the observed inputs for its freeze (docs/PROTOCOL_BQ_D_HMI_APPENDIX_A_DRAFT.md),
prepared before any appendix fit on the observed tilts. The observed response is NOT read.

Writes INPUTS.csv (P1 catalogue, SILSO), CODE.csv (code of the appendix fits and of the design/response path),
JOBS_OBSERVED.csv (rows A1, A2a, A2b of scripts/bq_d_appendix.JOBS), META.json (keys_sha256, products_sha256).

    .venv/bin/python scripts/bq_d_appendix_manifest.py --out reviews/BQ_D_APPENDIX_A_MANIFEST_<date>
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

CODE = ("scripts/bq_d_appendix.py", "scripts/bq_d_appendix_manifest.py", "scripts/bq_d_l1.py", "scripts/bq_bic_l1.py", "scripts/bq_l1_profile.py",
        "scripts/bq_full_posterior.py", "python/sharpbl/bq_core.py", "python/sharpbl/bq_robust.py", "python/sharpbl/bq_diag.py",
        "python/sharpbl/bq_ppc.py", "python/sharpbl/bq_cv.py", "python/sharpbl/bq_design.py", "python/sharpbl/bq_observed.py",
        "python/sharpbl/run_p2.py", "python/sharpbl/p2f_pilot.py", "scripts/bq_smc_stability.py", "scripts/bq_woodbury_benchmark.py",
        "scripts/bq_cv_psi_smc.py", "scripts/bq_identifiability_pilot.py")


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
    import bq_d_appendix as A
    inputs = [ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", Path(run_p2.SILSO)]
    pd.DataFrame([dict(path=str(p.resolve().relative_to(ROOT.resolve())), sha256=sha(p)) for p in inputs]).to_csv(out / "INPUTS.csv", index=False, lineterminator="\n")
    pd.DataFrame([dict(path=c, sha256=sha(ROOT / c)) for c in CODE]).to_csv(out / "CODE.csv", index=False, lineterminator="\n")
    keys = sorted(set().union(*[j.keys() for j in A.JOBS.values()]))       # values as text: no "4.0" from mixed rows
    rows = [{**{k: (str(j[k]) if k in j else "") for k in keys}, "response": "observed"} for j in A.JOBS.values()]
    pd.DataFrame(rows).to_csv(out / "JOBS_OBSERVED.csv", index=False, lineterminator="\n")
    d = bq_design.design_frame()
    prods = ("INPUTS.csv", "CODE.csv", "JOBS_OBSERVED.csv")
    meta = dict(response_read=False, keys_sha256=bq_design.keys_sha256(d), records=int(len(d)), products_sha256={f: sha(out / f) for f in prods},
                note="prepared before the appendix A freeze; the observed response is fixed by input and code hashes, not read")
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(dict(records=len(d), jobs=len(A.JOBS), keys=meta["keys_sha256"][:12])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
