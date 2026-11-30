"""Check that the response-free design (sharpbl.bq_design, used by bq_woodbury_benchmark.design since 30 Nov) equals the
former path, WITHOUT reading any response: (1) record order and design columns equal to RECORDS.csv of the preliminary
observed-input manifest (made with the former path); (2) for every job of the LF manifest of the synthetic runs, the
mask and the synthetic response recomputed from the new design have the hashes of that manifest (the synthetic
responses use every design array: CR, hemisphere, sin|lat|, activity, log flux, cell and family); (3) the catalogue
columns read contain no response column.

    .venv/bin/python scripts/bq_design_check.py --records <RECORDS.csv> --manifest <dir with JOBS.csv> --out <dir>
"""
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
from sharpbl import bq_design  # noqa: E402
import bq_cv_psi_smc as DV  # noqa: E402


def h(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--records", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    out.mkdir(parents=True)
    d = bq_design.design_frame()
    r = pd.read_csv(a.records)
    cell = np.where(d.cyc.to_numpy() == 25, 2, 0) + (d.hemisphere.to_numpy() == "S")
    same_records = (len(d) == len(r) and np.array_equal(d.HARPNUM, r.HARPNUM) and np.array_equal(d.CR, r.CR)
                    and np.array_equal(d.hemisphere, r.hemisphere) and np.array_equal(d.cyc, r.cycle) and np.array_equal(cell, r.cell)
                    and np.array_equal(d.family_id.to_numpy(), r.family_id.to_numpy()))
    rows = []
    for j in csv.DictReader((Path(a.manifest) / "JOBS.csv").open()):
        ns = SimpleNamespace(synthetic_design=False, model=j["model"], v=j["v"], size=0, block_id=int(j["block_id"]), response=j["generator"],
                             response_rep=int(j["response_rep"]), kind=j["likelihood"])
        _, _, tr, ve, y = DV.setup(ns)
        rows.append(dict(block=j["block_id"], generator=j["generator"], likelihood=j["likelihood"], model=j["model"],
                         mask_equal=h(np.column_stack((tr, ve)).astype("uint8").tobytes()) == j["mask_sha256"],
                         response_equal=h(np.asarray(y, dtype="<f8").tobytes()) == j["response_sha256"]))
    R = pd.DataFrame(rows)
    R.to_csv(out / "JOB_CHECKS.csv", index=False, lineterminator="\n")
    res = dict(records_equal=bool(same_records), jobs=len(R), masks_equal=int(R.mask_equal.sum()), responses_equal=int(R.response_equal.sum()),
               columns_read=bq_design.USECOLS, forbidden_read=sorted(set(bq_design.USECOLS) & set(bq_design.FORBIDDEN)),
               keys_sha256=bq_design.keys_sha256(d), n_records=int(len(d)))
    res["all_ok"] = bool(same_records and R.mask_equal.all() and R.response_equal.all() and not res["forbidden_read"])
    (out / "RESULT.json").write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "columns_read"}))
    return 0 if res["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
