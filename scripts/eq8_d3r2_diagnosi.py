#!/usr/bin/env python3
"""D3-R2, diagnosis of the D1 fit failures of D3-R (Gianluca, 23 Dec 2026: «calibriamo»). SYNTHETIC records only: the D1
replicates are rebuilt exactly as in D1 (simulate_family from the observed M1 fit, D1 seeds) and refitted with an instrumented
copy of eq8_d3_dynamo.fit that records, for every start, the optimizer status and message, iterations, admissibility of the
end point, omega violation and log-likelihood. Candidate remedies are evaluated side by side on the same records:

  S0  protocol fit (4 Sobol + 2 structured restarts + rescue of 4 Sobol), as in D3-R;
  S1  S0 plus one start at the generating parameter (the observed M1 fit that generated the replicate);
  S2  S0 counting a start as converged also when L-BFGS-B stops abnormally, if the end point is admissible, the omega
      violation <= tolerance and the log-likelihood finite (only the success flag is relaxed);
  S3  16 Sobol starts (4x) with the same structured restarts and rescue.

No observed response beyond the frozen D1 observed fit (already on file) is used; no M2 fit; nothing written to results/.
scripts/eq8_d3_dynamo.py is imported unchanged. Output: reviews/D3R2_DIAGNOSI_20261223/DIAGNOSI_<r>.json.

  .venv/bin/python scripts/eq8_d3r2_diagnosi.py --reps 3 4 38 ... --procs 12
"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_d3_dynamo as M  # noqa: E402

OUT = Path("reviews/D3R2_DIAGNOSI_20261223")
OBS = Path("results/EQ8_D3/D1_OBS_FIT.json")


def instrumented_fit(model, A, seed, n_starts=M.N_STARTS, extra_starts=(), relax_success=False):
    """Copy of M.fit with per-start records (same objective, bounds, tolerances, restarts and rescue)."""
    free, pool = M.admissible_starts(model, seed, 2 * n_starts)
    if len(pool) < n_starts:
        return dict(ok=False, reason="partenze ammissibili insufficienti", starts=[])

    def obj(u):
        p, viol = M.from_unit(u, free)
        ll = M.loglik(p, A)
        return M.PENALTY if ll is None else -ll + M.OM_PEN * viol * viol

    recs = []

    def run(starts, kind):
        for u0 in starts:
            t0 = time.time()
            try:
                r1 = minimize(obj, np.clip(u0, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                              options=dict(ftol=M.FTOL, gtol=M.GTOL, maxiter=M.MAXITER))
                r = minimize(obj, np.clip(r1.x, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                             options=dict(ftol=M.FTOL, gtol=M.GTOL, maxiter=M.MAXITER))
                p, viol = M.from_unit(r.x, free)
                adm = bool(M.admissible(p))
                ll = M.loglik(p, A) if adm and viol <= M.OM_VIOL_TOL else None
                ok_strict = bool(r.success and ll is not None and r.fun < M.PENALTY / 2)
                ok_relax = bool(ll is not None and r.fun < M.PENALTY / 2)
                recs.append(dict(kind=kind, success1=bool(r1.success), msg1=str(r1.message), nit1=int(r1.nit),
                                 success=bool(r.success), msg=str(r.message), nit=int(r.nit), fun=float(r.fun),
                                 admissible=adm, viol=float(viol), ll=None if ll is None else float(ll),
                                 ok_strict=ok_strict, ok_relax=ok_relax, u=r.x.tolist(), seconds=round(time.time() - t0, 1),
                                 at_bound=[k for k, x in zip(free, r.x) if x < 1e-6 or x > 1 - 1e-6]))
            except (ValueError, FloatingPointError) as e:
                recs.append(dict(kind=kind, error=repr(e), ok_strict=False, ok_relax=False))

    def good():
        key = "ok_relax" if relax_success else "ok_strict"
        g = sorted([x for x in recs if x.get(key)], key=lambda x: -x["ll"])
        return g, bool(len(g) >= 2 and g[0]["ll"] - g[1]["ll"] <= M.STABLE_TOL)

    run(list(pool[:n_starts]), "sobol")
    if extra_starts:
        run([M.to_unit(s, free) for s in extra_starts], "extra")
    g, stable = good()
    if g:
        bp = M.from_unit(np.asarray(g[0]["u"]), free)[0]
        run([M.to_unit(dict(bp, swa=a1, lwa=a2, swb=b1, lwb=b2), free) for a1, a2, b1, b2 in M.STRUCT_W], "struct")
        g, stable = good()
    if not stable and len(pool) > n_starts:
        run(pool[n_starts:], "rescue")
        g, stable = good()
    return dict(ok=bool(g), stable=stable, ll=g[0]["ll"] if g else None, n_starts=len(recs),
                n_good=len(g), starts=recs)


def one(r):
    data, A = M._data()
    obs = json.loads(OBS.read_text())
    p_obs = obs["p"]
    y, replaced = M.simulate_family(p_obs, data, M.SEEDS["d1"], r)
    out = dict(r=r, replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    Ay = M.with_obs(A, *y)
    ll_truth = M.loglik(p_obs, Ay)
    out["ll_at_generating_parameter"] = None if ll_truth is None else float(ll_truth)
    t0 = time.time()
    out["S0"] = instrumented_fit("M1", Ay, M.SEEDS["sobol"])
    out["S1"] = instrumented_fit("M1", Ay, M.SEEDS["sobol"], extra_starts=(p_obs,))
    out["S2"] = dict(note="S0 con il criterio di successo rilassato, dagli stessi tentativi",
                     **{k: v for k, v in summarize(out["S0"], relax=True).items()})
    out["S3"] = instrumented_fit("M1", Ay, M.SEEDS["sobol"], n_starts=4 * M.N_STARTS)
    out["seconds"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"DIAGNOSI_{r}.json").write_text(json.dumps(out, default=float) + "\n")
    return {k: (summarize(v) if isinstance(v, dict) and "starts" in v else v) for k, v in out.items()}


def summarize(f, relax=False):
    key = "ok_relax" if relax else "ok_strict"
    st = f.get("starts", [])
    g = sorted([x for x in st if x.get(key)], key=lambda x: -x["ll"])
    return dict(ok=bool(g), stable=bool(len(g) >= 2 and g[0]["ll"] - g[1]["ll"] <= M.STABLE_TOL),
                ll=g[0]["ll"] if g else None, n_starts=len(st), n_good=len(g),
                msgs=sorted({x.get("msg", x.get("error", "?"))[:60] for x in st}),
                not_admissible=sum(1 for x in st if x.get("admissible") is False),
                success_false_but_finite=sum(1 for x in st if not x.get("success", True) and x.get("ok_relax")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, nargs="+", required=True)
    ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(a.procs) as pool, (OUT / "DIAGNOSI_RIEPILOGO.jsonl").open("a") as fh:
        for res in pool.imap_unordered(one, a.reps):
            fh.write(json.dumps(res, default=float) + "\n")
            fh.flush()
            print(json.dumps({k: res[k] for k in ("r", "S0", "S1", "S2", "S3") if k in res}, default=float)[:900],
                  flush=True)


if __name__ == "__main__":
    main()
