import sys, json, time; sys.path.insert(0, "scripts")
import numpy as np, eq8_dl_dynamo as L
from scipy.optimize import minimize
key = sys.argv[1]; model = sys.argv[2]
fam, r = key.split(":"); r = int(r)
F = json.load(open("/tmp/eq8_dl_dry3/D1B_FAMILIES.json"))
p = F["p1"]; s0 = L.DRY_SEEDS[fam]
data, A = L._data()
(yb, ya), _ = L.simulate_family(p, data, s0, r)
B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
free, pool = L.admissible_starts(model, L.DRY_SEEDS["sobol"], 8)
def obj(u):
    q, v = L.from_unit(u, free); return L.objective(q, v, B)
for i, u0 in enumerate(pool):
    t0 = time.time()
    r1 = minimize(obj, u0, method="L-BFGS-B", bounds=[(0, 1)] * len(free), options=dict(ftol=1e-10, gtol=1e-6, maxiter=500))
    r2 = minimize(obj, r1.x, method="L-BFGS-B", bounds=[(0, 1)] * len(free), options=dict(ftol=1e-10, gtol=1e-6, maxiter=500))
    q, _ = L.from_unit(r2.x, free)
    print(key, model, i, round(time.time() - t0), r1.nit, r2.nit, r2.success, round(-r2.fun, 3), L.admissible(q),
          {k: round(q[k], 4) for k in ("q", "r", "sig", "al0", "om", "ta", "tb", "tbl", "tom", "sb", "lb", "sa", "la")}, flush=True)
