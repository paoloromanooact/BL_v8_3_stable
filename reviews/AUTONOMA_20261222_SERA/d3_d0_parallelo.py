#!/usr/bin/env python3
"""D0 of D3-R (synthetic only), parts in parallel to save wall time: cycles + noise, profiles, and the four recovery records
(2 from M1, 2 from M2 with tau = 3 yr matched), each in its own process. Same functions and seeds as
scripts/eq8_d3_dynamo.py d0_checks (helper of the session, not part of the frozen code). Output: /tmp/eq8_d3_d0/."""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/scripts")
import eq8_d3_dynamo as M  # noqa: E402

OUT = Path("/tmp/eq8_d3_d0")


def part(name):
    if name in ("cycles,noise", "profiles"):
        M.d0_checks(OUT, tuple(name.split(",")))
        return name, None
    truth, r = name.split(":")
    r = int(r)
    p1 = M.synthetic_truth()
    p2, rec2 = M.matched_alternative(p1, 3.0, 0)
    pp = p1 if truth == "M1" else p2
    yb, ya, B, _ = M.record(pp, M.DRY_SEED + 100 + 10 * (truth == "M2") + r)
    t0 = time.time()
    fp = M.fit_pair(B)
    f1, f2 = fp["f1"] or {}, fp["f2"] or {}
    x = dict(truth=truth, r=r, seconds=time.time() - t0, Lam=fp["Lam"], Lam_raw=fp.get("Lam_raw"), fit_M1=f1.get("p"),
             fit_M2=f2.get("p"), stable=[f1.get("stable"), f2.get("stable")], rescue=[f1.get("rescue"), f2.get("rescue")],
             at_bound=[f1.get("at_bound"), f2.get("at_bound")], n_failed=[f1.get("n_failed"), f2.get("n_failed")],
             iterations=[f1.get("iterations"), f2.get("iterations")], ll_true=M.loglik(pp, B), ll_M1=f1.get("ll"),
             ll_M2=f2.get("ll"), truth_p=pp, alt=rec2 if truth == "M2" else None)
    M.DL.write_json(OUT / f"D0_recovery_{truth}_{r}.json", x)
    return name, x["seconds"]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = ["M1:0", "M1:1", "M2:0", "M2:1", "cycles,noise", "profiles"]
    with Pool(len(names)) as pool:
        for name, sec in pool.imap_unordered(part, names):
            print(time.strftime("%H:%M:%S"), "finito", name, sec, flush=True)
