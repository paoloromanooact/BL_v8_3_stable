#!/usr/bin/env python3
"""D3-R2, diagnosis of the D1 fit failures of D3-R, remedy S4 (24 Dec 2026, autonomous session; SYNTHETIC records only).

The first diagnosis (scripts/eq8_d3r2_diagnosi.py, reviews/D3R2_DIAGNOSI_20261223/) showed that in the 8 failed replicates every
start converges (L-BFGS-B "CONVERGENCE") to the same point, which is NOT admissible (sd of b < 3, sd of b ~ 40, or divergence
in the 1300-yr admissibility run), with a log-likelihood 8-21 above the generating parameter: the likelihood maximum in the
unit box lies outside the admissible region, which the D3-R fit checks only at the starts and at the end point. S1-S3 do not
help. Remedy S4, evaluated here on the same 11 replicates (rebuilt exactly as in D1):

  S4  S0 (4 Sobol + 2 structured restarts + rescue of 4 Sobol, same tolerances) with
      (a) the admissibility constraint inside the SEARCH objective as a continuous exterior penalty, zero on the admissible
          region shrunk by 0.1% in sd of b: g(p) = min(10, max(0, log(3.003/sd_b)) + max(0, log(sd_b/29.97))) + 0.1
          [dominant period outside 16-30 yr]; g = 10 if the admissibility run diverges or sd_b is not finite and positive;
          search objective -ll + 1e6 viol_om^2 + 1e6 g^2 (same form and weight as the omega penalty); sd_b and period from
          the frozen admissibility rule (same run, same seed, same cache);
      (b) the relaxed success of S2 restricted to the line-search stop: a start converges if L-BFGS-B declares success OR
          stops with an "ABNORMAL" (line search) message, and in both cases the end point is admissible (frozen check,
          unchanged), the omega violation <= 1e-6 and the RAW log-likelihood finite; stops on the iteration or evaluation
          limits are not converged (Codex, DIAGNOSI_R1).

Stability, best point (largest RAW log-likelihood, without penalty, on the original admissible domain), restarts and rescue
as in D3-R. Rev. 2 after Codex DIAGNOSI_R1 (MODIFICO): margin 1% -> 0.1% (the 1% margin cost ~99 log-likelihood units at
sd_b = 3, an admissible value), guards for sd_b <= 0 / non-finite, complete output schema, explicit stop states. No observed response beyond the
frozen D1 observed fit (already on file) is used; no M2 fit; nothing written to results/. scripts/eq8_d3_dynamo.py is imported
unchanged. Output: reviews/D3R2_DIAGNOSI_20261223/S4/DIAGNOSI_S4_<r>.json and DIAGNOSI_S4_RIEPILOGO.jsonl.

  .venv/bin/python scripts/eq8_d3r2_diagnosi_s4.py --reps 3 4 38 32 49 56 69 71 16 0 1 --procs 11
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

OUT = Path("reviews/D3R2_DIAGNOSI_20261223/S4")
OBS = Path("results/EQ8_D3/D1_OBS_FIT.json")
SD_IN = (3.0 * 1.001, 30.0 / 1.001)        # admissible sd of b (3-30) shrunk by 0.1%: the penalized optimum stays inside
PER_BOUNDS = (16.0, 30.0)
G_PER, G_CAP, ADM_PEN = 0.1, 10.0, 1e6


VARIANT = "a"
# variant b (S4b, after S4 rev. 2: the large steps of the period and divergence terms and the stiff weight 1e6 made the line
# search stop early): weight 1e4, margin 0.5% in sd of b (penalty ~0.25 at the original bound), period term as a staircase
# 0.01 + |log(P/P_bound)| outside 16-30 yr, divergence g = log(200/SD_IN[1]) ~ 1.9 (an sd of b just below the divergence
# threshold |b| = 200), non-finite or non-positive sd of b g = 10
G_DIV_B = None


def set_variant(v):
    global VARIANT, SD_IN, ADM_PEN, OUT, G_DIV_B
    VARIANT = v
    if v == "b":
        SD_IN = (3.0 * 1.005, 30.0 / 1.005)
        ADM_PEN = 1e4
        G_DIV_B = float(np.log(200.0 / SD_IN[1]))
        OUT = Path("reviews/D3R2_DIAGNOSI_20261223/S4B")


def adm_violation(p):
    """Continuous exterior measure of the admissibility violation (0 on the shrunk admissible region)."""
    _, det = M.admissible(p, detail=True)
    sd, per = det.get("sd_b"), det.get("period")
    if VARIANT == "b" and det.get("diverged"):
        return G_DIV_B
    if det.get("diverged") or sd is None or not np.isfinite(sd) or sd <= 0.0 or per is None or not np.isfinite(per):
        return G_CAP
    g = min(G_CAP, max(0.0, float(np.log(SD_IN[0] / sd))) + max(0.0, float(np.log(sd / SD_IN[1]))))
    if not (PER_BOUNDS[0] <= per <= PER_BOUNDS[1]):
        if VARIANT == "b":
            g += 0.01 + abs(float(np.log(per / (PER_BOUNDS[1] if per > PER_BOUNDS[1] else PER_BOUNDS[0]))))
        else:
            g += G_PER
    return float(g)


def converged_stop(r):
    """L-BFGS-B success, or the line-search ("ABNORMAL") stop; iteration/evaluation limits are not converged."""
    return bool(r.success or str(r.message).startswith("ABNORMAL"))


def fit_s4(model, A, seed, n_starts=M.N_STARTS):
    free, pool = M.admissible_starts(model, seed, 2 * n_starts)
    if len(pool) < n_starts:
        return dict(ok=False, stable=False, ll=None, p=None, n_starts=0, n_good=0, n_good_strict=0, best_two=[],
                    reason="partenze ammissibili insufficienti", starts=[])

    def obj(u):
        p, viol = M.from_unit(u, free)
        ll = M.loglik(p, A)
        if ll is None:
            return M.PENALTY
        g = adm_violation(p)
        return -ll + M.OM_PEN * viol * viol + ADM_PEN * g * g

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
                adm, det = M.admissible(p, detail=True)
                ll = M.loglik(p, A) if adm and viol <= M.OM_VIOL_TOL else None
                # search objective recomputed at the returned point: after an ABNORMAL stop scipy's r.fun is the value of
                # the rejected trial step (Codex, S4_ESITO)
                fun_x = None if ll is None else float(-ll + M.OM_PEN * viol * viol + ADM_PEN * adm_violation(p) ** 2)
                ok = bool(converged_stop(r) and ll is not None and fun_x < M.PENALTY / 2)
                recs.append(dict(kind=kind, success1=bool(r1.success), msg1=str(r1.message), nit1=int(r1.nit),
                                 success=bool(r.success), msg=str(r.message), nit=int(r.nit), fun=float(r.fun),
                                 admissible=bool(adm), adm=det, g=adm_violation(p), viol=float(viol), fun_at_x=fun_x,
                                 ll=None if ll is None else float(ll), ok=ok, ok_strict=bool(ok and r.success),
                                 u=r.x.tolist(), seconds=round(time.time() - t0, 1),
                                 at_bound=[k for k, x in zip(free, r.x) if x < 1e-6 or x > 1 - 1e-6]))
            except (ValueError, FloatingPointError, ZeroDivisionError) as e:
                recs.append(dict(kind=kind, error=repr(e), ok=False, ok_strict=False))

    def good():
        g = sorted([x for x in recs if x.get("ok")], key=lambda x: -x["ll"])
        return g, bool(len(g) >= 2 and g[0]["ll"] - g[1]["ll"] <= M.STABLE_TOL)

    run(list(pool[:n_starts]), "sobol")
    g, stable = good()
    if g:
        bp = M.from_unit(np.asarray(g[0]["u"]), free)[0]
        run([M.to_unit(dict(bp, swa=a1, lwa=a2, swb=b1, lwb=b2), free) for a1, a2, b1, b2 in M.STRUCT_W], "struct")
        g, stable = good()
    if not stable and len(pool) > n_starts:
        run(pool[n_starts:], "rescue")
        g, stable = good()
    best = M.from_unit(np.asarray(g[0]["u"]), free)[0] if g else None
    best_two = [{k: x.get(k) for k in ("kind", "msg", "success", "ll", "g", "adm", "viol", "fun")} for x in g[:2]]
    return dict(ok=bool(g), stable=stable, ll=g[0]["ll"] if g else None, p=best, n_starts=len(recs), n_good=len(g),
                n_good_strict=sum(1 for x in recs if x.get("ok_strict")), best_two=best_two, starts=recs)


def one(r):
    data, A = M._data()
    p_obs = json.loads(OBS.read_text())["p"]
    y, replaced = M.simulate_family(p_obs, data, M.SEEDS["d1"], r)
    out = dict(r=r, replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    Ay = M.with_obs(A, *y)
    ll_truth = M.loglik(p_obs, Ay)
    out["ll_at_generating_parameter"] = None if ll_truth is None else float(ll_truth)
    t0 = time.time()
    out["S4"] = fit_s4("M1", Ay, M.SEEDS["sobol"])
    out["seconds"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"DIAGNOSI_S4_{r}.json").write_text(json.dumps(out, default=float) + "\n")
    f = out["S4"]
    return dict(r=r, ll_gen=out["ll_at_generating_parameter"], ok=f["ok"], stable=f["stable"], ll=f["ll"],
                n_starts=f["n_starts"], n_good=f["n_good"], n_good_strict=f["n_good_strict"], best_two=f["best_two"],
                msgs=sorted({x.get("msg", x.get("error", "?"))[:40] for x in f["starts"]}),
                not_admissible=sum(1 for x in f["starts"] if x.get("admissible") is False), seconds=out["seconds"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, nargs="+", required=True)
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--variant", choices=("a", "b"), default="a")
    a = ap.parse_args()
    set_variant(a.variant)
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(a.procs) as pool, (OUT / "DIAGNOSI_S4_RIEPILOGO.jsonl").open("a") as fh:
        for res in pool.imap_unordered(one, a.reps):
            fh.write(json.dumps(res, default=float) + "\n")
            fh.flush()
            print(json.dumps(res, default=float), flush=True)


if __name__ == "__main__":
    main()
