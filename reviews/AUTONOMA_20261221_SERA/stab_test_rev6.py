import sys, json, time; sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/scripts")
from multiprocessing import Pool
import numpy as np, eq8_dl_dynamo as L
F = json.load(open("/tmp/eq8_dl_dry3/D1B_FAMILIES.json"))
def one(r):
    data, A = L._data()
    (yb, ya), _ = L.simulate_family(F["p1"], data, L.DRY_SEEDS["cal"], r)
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    t0 = time.time(); fp = L.fit_pair(B, seed=L.DRY_SEEDS["sobol"])
    return dict(r=r, s=round(time.time() - t0), ok=fp["ok"], Lam=fp["Lam"], st1=fp["f1"]["stable"], st2=fp["f2"]["stable"],
                rs1=fp["f1"].get("rescue"), rs2=fp["f2"].get("rescue"), ll1=fp["f1"]["ll"], ll2=fp["f2"]["ll"])
if __name__ == "__main__":
    n, procs = int(sys.argv[1]), int(sys.argv[2])
    with Pool(procs) as pool:
        for x in pool.imap_unordered(one, range(n)):
            print(json.dumps(x), flush=True)
