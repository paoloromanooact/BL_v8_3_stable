#!/usr/bin/env python3
"""Equation (8), dynamo fit D3-R2 (docs/PROTOCOL_EQ8_D3R2.md, frozen copy of the reviewed draft): D3-R with ONLY the fit
method changed (decision of Gianluca, 23 Dec 2026, programme § 34.1; diagnosis docs/EQ8_D3R2_DIAGNOSI.md). Post hoc revision
of the method decided after D1 of D3-R on synthetic records only, without reading observed M2 fits.

Change (protocol § 2): the L-BFGS-B search minimizes -ll + 1e6 viol_om^2 + 1e6 g(p)^2, g = continuous exterior measure of the
violation of the frozen admissibility rule (0 on the admissible region shrunk by 0.1% in sd of b, 3*1.001 to 30/1.001; the
amplitude part capped at 10; plus a step 0.1 for a dominant period outside 16-30 yr, so g <= 10.1; g = 10 for divergence or a
non-finite/non-positive sd of b or period); a start converges if L-BFGS-B
declares success OR stops with the "ABNORMAL" line-search message, with the end point admissible (frozen check), omega
violation <= 1e-6, RAW log-likelihood finite and the inherited check F < 1e10/2. n_end_inadmissible counts the end points with
an acceptable stop (success or ABNORMAL) that are not admissible. The estimate is the converged end point with the largest RAW log-likelihood;
stability, rescue, structured restarts and Lambda as in D3-R.

scripts/eq8_d3_dynamo.py is imported UNCHANGED; its `fit` and `fit_pair` are replaced at run time (the D1/D1b workers look
them up in the module namespace, so the forked worker processes use the D3-R2 method); seeds 45_300_000-45_399_999 (the
admissibility seed 44_999_000 is part of the model domain and is kept); products in results/EQ8_D3R2/.

  selftest | timing | stabcheck --out DIR | dry --out DIR | freeze --approval TEXT | d1 | d1b
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_d3_dynamo as M  # noqa: E402  (D3-R driver, imported, not modified)

DL, D = M.DL, M.D
BL = M.BL
PROTOCOL = BL / "docs/PROTOCOL_EQ8_D3R2.md"
OUT = BL / "results/EQ8_D3R2"
RECEIPT = OUT / "FREEZE_D3R2.json"
D3_OBS_FIT = BL / "results/EQ8_D3/D1_OBS_FIT.json"     # D3-R observed M1 fit (known before the diagnosis): selftest only
DIAG = BL / "reviews/D3R2_DIAGNOSI_20261223"

# protocol § 4: D3 seed structure shifted by +400 000; admissibility seed unchanged (model domain, protocol § 1)
SEEDS = {k: v + 400_000 for k, v in M.SEEDS.items()}          # d1 45_300_000 ... sobol 45_390_000, sobol_obs2 45_390_001
D3_AMP_SEED = M.AMP_SEED                                        # 44_998_000 (D3-R), before the run-time substitution
AMP_SEED = D3_AMP_SEED + 400_000                                # 45_398_000 + j
ADM_SEED = M.ADM_SEED                                           # 44_999_000, unchanged
DRY_SEEDS = {k: v - 45_300_000 + 91_300_000 for k, v in SEEDS.items()}   # dry run only: 91_300_000-91_390_001
DRY_AMP_SEED = 91_398_000
DRY_TRUTH_SEED = 91_395_000                                     # synthetic 'observed' record of the dry run (+7)
assert SEEDS["d1"] == 45_300_000 and SEEDS["sobol"] == 45_390_000 and SEEDS["sobol_obs2"] == 45_390_001
assert max(SEEDS.values()) < 45_399_999 and AMP_SEED == 45_398_000 and ADM_SEED == 44_999_000

# protocol § 2: search penalty
SD_IN = (3.0 * 1.001, 30.0 / 1.001)
PER_BOUNDS = (16.0, 30.0)
G_PER, G_CAP, ADM_PEN = 0.1, 10.0, 1e6


def adm_violation(p):
    """g(p): continuous exterior measure of the violation of the frozen admissibility rule (same run, seed and cache)."""
    _, det = M.admissible(p, detail=True)
    sd, per = det.get("sd_b"), det.get("period")
    if det.get("diverged") or sd is None or not np.isfinite(sd) or sd <= 0.0 or per is None or not np.isfinite(per):
        return G_CAP
    g = min(G_CAP, max(0.0, float(np.log(SD_IN[0] / sd))) + max(0.0, float(np.log(sd / SD_IN[1]))))
    if not (PER_BOUNDS[0] <= per <= PER_BOUNDS[1]):
        g += G_PER
    return float(g)


def converged_stop(r):
    """L-BFGS-B success, or its line-search ("ABNORMAL") stop; iteration and evaluation limits do not converge."""
    return bool(r.success or str(r.message).startswith("ABNORMAL"))


def search_objective(u, free, A, fixed=None):
    p, viol = M.from_unit(u, free, fixed)
    ll = M.loglik(p, A)
    if ll is None:
        return M.PENALTY
    g = adm_violation(p)
    return -ll + M.OM_PEN * viol * viol + ADM_PEN * g * g


def fit(model, A, seed=None, extra_starts=(), fixed=None, n_starts=M.N_STARTS):
    """eq8_d3_dynamo.fit with the D3-R2 search objective and convergence rule (protocol § 2); everything else unchanged:
    admissible Sobol starts (at most 1024 draws), extra starts, the two structured restarts from the best point, rescue with
    the next n_starts admissible Sobol points if not stable, stability 0.5 of RAW log-likelihood."""
    seed = SEEDS["sobol"] if seed is None else seed
    free, pool = M.admissible_starts(model, seed, 2 * n_starts, fixed)
    if len(pool) < n_starts:
        return dict(ok=False, ll=None, p=None, stable=False, n_failed=0, n_starts=0,
                    reason=f"solo {len(pool)} partenze ammissibili su {M.MAX_STARTS} punti di Sobol")

    def obj(u):
        return search_objective(u, free, A, fixed)

    res, n_end_inadmissible, n_abnormal, stops = [], 0, 0, []

    def run(starts):
        nonlocal n_end_inadmissible, n_abnormal
        for u0 in starts:
            try:
                r = minimize(obj, np.clip(u0, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                             options=dict(ftol=M.FTOL, gtol=M.GTOL, maxiter=M.MAXITER))
                r = minimize(obj, np.clip(r.x, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                             options=dict(ftol=M.FTOL, gtol=M.GTOL, maxiter=M.MAXITER))
                p, viol = M.from_unit(r.x, free, fixed)
                adm = M.admissible(p)
                ll = M.loglik(p, A) if adm and viol <= M.OM_VIOL_TOL else None
                stop_ok = converged_stop(r)
                # inherited check F < 1e10/2 on the search objective RECOMPUTED at the returned point (after an ABNORMAL stop
                # scipy's r.fun is the value of the rejected trial step: Codex, S4_ESITO)
                fun_x = None if ll is None else -ll + M.OM_PEN * viol * viol + ADM_PEN * adm_violation(p) ** 2
                ok = bool(stop_ok and ll is not None and fun_x < M.PENALTY / 2)
                n_end_inadmissible += int(stop_ok and not adm)
                n_abnormal += int(ok and not r.success)
                stops.append(str(r.message)[:40])
                res.append((-ll if ok else M.PENALTY, r.x, ok, int(r.nit)))
            except (ValueError, FloatingPointError, ZeroDivisionError):
                stops.append("errore")
                res.append((M.PENALTY, u0, False, 0))

    def judge():
        good = sorted([x for x in res if x[2]], key=lambda x: x[0])
        return good, bool(len(good) >= 2 and good[1][0] - good[0][0] <= M.STABLE_TOL)

    run(list(pool[:n_starts]) + [M.to_unit(s, free) for s in extra_starts])
    good, stable = judge()
    if good:
        bp = M.from_unit(good[0][1], free, fixed)[0]
        run([M.to_unit(dict(bp, swa=a1, lwa=a2, swb=b1, lwb=b2), free) for a1, a2, b1, b2 in M.STRUCT_W])
        good, stable = judge()
    rescued, n_rescue = False, 0
    if not stable:
        n_rescue = len(pool) - n_starts
        rescued = True
        if n_rescue > 0:
            run(pool[n_starts:])
            good, stable = judge()
    common = dict(n_failed=len(res) - len(good), n_starts=len(res), n_end_inadmissible=n_end_inadmissible,
                  n_abnormal_accepted=n_abnormal, stops=stops, rescue=rescued, rescue_starts=n_rescue,
                  rescue_incomplete=bool(rescued and n_rescue < n_starts))
    if not good:
        return dict(ok=False, ll=None, p=None, stable=False, **common)
    best = good[0]
    pbest = M.from_unit(best[1], free, fixed)[0]
    return dict(ok=True, ll=-best[0], p=pbest, stable=stable, **common, g_best=adm_violation(pbest),
                at_bound=[k for k, x in zip(free, best[1]) if x < 1e-6 or x > 1 - 1e-6],
                iterations=[x[3] for x in res])


def fit_pair(A, seed=None):
    """eq8_d3_dynamo.fit_pair with the D3-R2 fit (M2 also from the M1 optimum with r = 0; Lambda < -1 fails M2)."""
    seed = SEEDS["sobol"] if seed is None else seed
    f1 = fit("M1", A, seed)
    if not f1["ok"]:
        return dict(ok=False, f1=f1, f2=None, Lam=None)
    f2 = fit("M2", A, seed, extra_starts=[dict(f1["p"], r=0.0)])
    if not f2["ok"]:
        return dict(ok=False, f1=f1, f2=f2, Lam=None)
    lam = 2 * (f2["ll"] - f1["ll"])
    if lam < -M.LAM_TOL:
        return dict(ok=False, f1=f1, f2=f2, Lam=None, Lam_raw=lam, reason=M.LAM_FAIL)
    return dict(ok=True, f1=f1, f2=f2, Lam=max(lam, 0.0), Lam_raw=lam, Lam_negative=bool(lam < 0))


def install(amp_seed=AMP_SEED):
    """Run-time substitution in the imported (unchanged) modules: fit, fit_pair and the matching seed of D1b."""
    M.fit, M.fit_pair = fit, fit_pair
    M.AMP_SEED = amp_seed
    DL.AMP_SEED = amp_seed
    DL._Z.clear()


install()


# ----------------------------------------------------------------------------- selftest and timing (synthetic only)

class _R:
    def __init__(self, success, message):
        self.success, self.message = success, message


def _worker_view(_):
    """What a worker process of the frozen runner sees (D._run_tasks uses a fork Pool)."""
    return bool(M.fit is fit and M.fit_pair is fit_pair and DL.AMP_SEED == AMP_SEED and DL.ADM_SEED == ADM_SEED)


def selftest():
    data, A = M._data()
    assert M.fit is fit and M.fit_pair is fit_pair and DL.AMP_SEED == AMP_SEED and DL.ADM_SEED == ADM_SEED
    from multiprocessing import Pool, get_start_method
    with Pool(2) as pool:                                 # the substitution reaches the worker processes
        assert get_start_method() == "fork" and all(pool.map(_worker_view, range(4)))
    # g = 0 at the D3-R observed M1 fit (interior admissible point, known before the diagnosis)
    p_obs = json.loads(D3_OBS_FIT.read_text())["p"]
    assert M.admissible(p_obs) and adm_violation(p_obs) == 0.0
    # g > 0 and finite at the inadmissible end points of the diagnosis (sd_b < 3: rep 3, 56; sd_b > 30: rep 49), 10 if divergent
    seen = {}
    for r in (3, 49, 56, 4):
        d = json.loads((DIAG / f"DIAGNOSI_{r}.json").read_text())
        u = np.asarray(d["S0"]["starts"][1]["u"])
        p, _ = M.from_unit(u, M.FREE["M1"])
        ok, det = M.admissible(p, detail=True)
        g = adm_violation(p)
        assert not ok and np.isfinite(g) and g > 0, (r, det, g)
        if det.get("diverged"):
            assert g == G_CAP, (r, g)
        seen[r] = dict(det, g=round(g, 4))
    # sd_b <= 0, non-finite and divergence -> g = 10 (mocked admissibility details); cap; period step
    orig = M.admissible
    try:
        for det, want in ((dict(diverged=False, period=20.0, sd_b=0.0), G_CAP),
                          (dict(diverged=False, period=20.0, sd_b=float("nan")), G_CAP),
                          (dict(diverged=True), G_CAP),
                          (dict(diverged=False, period=31.25, sd_b=5.0), G_PER),
                          (dict(diverged=False, period=20.0, sd_b=1e-9), G_CAP),
                          (dict(diverged=False, period=20.0, sd_b=3.0), np.log(SD_IN[0] / 3.0)),
                          (dict(diverged=False, period=20.0, sd_b=3.003), 0.0),
                          (dict(diverged=False, period=16.0, sd_b=29.97), 0.0)):
            M.admissible = lambda p, detail=False, _d=det: (False, dict(_d)) if detail else False
            assert np.isclose(adm_violation(p_obs), want, rtol=1e-12, atol=1e-15), (det, adm_violation(p_obs), want)
    finally:
        M.admissible = orig
    assert abs(ADM_PEN * np.log(1.001) ** 2 - 0.9985) < 1e-3                  # penalty at the original bound ~ 1 unit of ll
    # where g = 0 the search objective equals the D3-R objective exactly
    yb, ya, B, _ = M.record(p_obs, DRY_TRUTH_SEED + 1)
    free = M.FREE["M1"]
    u = M.to_unit(p_obs, free)
    pp, viol = M.from_unit(u, free)
    assert search_objective(u, free, B) == -M.loglik(pp, B) + M.OM_PEN * viol * viol
    # convergence rule
    assert converged_stop(_R(True, "CONVERGENCE: REL_REDUCTION_OF_F_<=_FACTR*EPSMCH"))
    assert converged_stop(_R(False, "ABNORMAL: "))
    assert not converged_stop(_R(False, "STOP: TOTAL NO. OF ITERATIONS REACHED LIMIT"))
    assert not converged_stop(_R(False, "STOP: TOTAL NO. OF F,G EVALUATIONS EXCEEDS LIMIT"))
    # seeds: inside the new block, disjoint from D3-R, dry seeds outside the registry block
    d3 = set(M.SEEDS.values()) | {D3_AMP_SEED}
    assert not (set(SEEDS.values()) | {AMP_SEED}) & d3
    assert all(45_300_000 <= v <= 45_399_999 for v in list(SEEDS.values()) + [AMP_SEED])
    assert all(91_300_000 <= v <= 91_399_999 for v in list(DRY_SEEDS.values()) + [DRY_AMP_SEED, DRY_TRUTH_SEED])
    print("D3-R2 selftest OK", json.dumps(dict(g_obs=0.0, diagnosis_end_points=seen, seeds=SEEDS, amp_seed=AMP_SEED,
                                               adm_seed=ADM_SEED, dry_seeds=DRY_SEEDS), default=float))


def timing(n_starts=2):
    """Synthetic record from the D3-R observed M1 fit (dry seed), D3-R2 fit of M1 with n_starts starts."""
    p_obs = json.loads(D3_OBS_FIT.read_text())["p"]
    yb, ya, B, _ = M.record(p_obs, DRY_TRUTH_SEED + 2)
    t0 = time.time()
    for _ in range(10):
        M.loglik(p_obs, B)
    tl = (time.time() - t0) / 10
    t0 = time.time()
    for _ in range(10):
        search_objective(M.to_unit(dict(p_obs, ta=p_obs["ta"] * (1 + 1e-4 * _)), M.FREE["M1"]), M.FREE["M1"], B)
    ts = (time.time() - t0) / 10
    t0 = time.time()
    f = fit("M1", B, seed=DRY_SEEDS["sobol"], n_starts=n_starts)
    tf = time.time() - t0
    print(json.dumps(dict(loglik_s=tl, search_objective_s=ts, fit_M1_s=tf, n_starts=f.get("n_starts"),
                          iterations=f.get("iterations"), stops=f.get("stops"), fit_ll=f["ll"],
                          true_ll=M.loglik(p_obs, B), stable=f["stable"], n_failed=f.get("n_failed"),
                          g_best=f.get("g_best")), default=float))


# ----------------------------------------------------------------------------- freeze, receipt, dry run, stages

def inputs():
    return M.inputs() + [PROTOCOL, Path(__file__).resolve()]


def check_d3_receipt():
    """The inherited files (D3-R protocol, codes, data) must have the fingerprints of the D3-R freeze receipt."""
    r = json.loads(M.RECEIPT.read_text())
    now = {str(p): D.sha(p) for p in M.inputs()}
    if r.get("stage") != "EQ8_D3_D1_D1B" or r["sha256"] != now:
        diff = sorted(k for k in set(now) | set(r["sha256"]) if now.get(k) != r["sha256"].get(k))
        raise SystemExit(f"D3-R2 refused: inherited fingerprints differ from the D3-R receipt: {diff}")
    return len(now)


def freeze(approval):
    if not PROTOCOL.is_file() or not approval.strip():
        raise SystemExit("D3-R2 freeze requires the final protocol and an approval")
    D.check_inputs()
    n_inherited = check_d3_receipt()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_D3R2_D1_D1B", approval=approval, seeds=SEEDS, adm_seed=ADM_SEED, amp_seed=AMP_SEED,
                       d3_receipt=dict(path=str(M.RECEIPT), sha256=D.sha(M.RECEIPT), inherited_files_matching=n_inherited),
                       search_penalty=dict(sd_inner=SD_IN, period=PER_BOUNDS, g_period=G_PER, g_cap=G_CAP,
                                           weight=ADM_PEN),
                       sha256={str(p): D.sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("D3-R2 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    now = {str(p): D.sha(p) for p in inputs()}
    if r.get("stage") != "EQ8_D3R2_D1_D1B" or r["sha256"] != now or r["seeds"] != SEEDS:
        raise SystemExit("D3-R2 refused: receipt, seeds or fingerprints differ")
    check_d3_receipt()
    D.check_inputs()


def _stub_pair_worker(task):
    """Stand-in for the M1/M2 pair fits of D1b (exercised in the dry run): Lambda 0.1 r in the null, 5 in the alternatives,
    0 in the level checks; stable fits; statistics of synthetic D1 replicates of D3-R."""
    lam = 0.1 * task["r"] if task["fam"] == "cal" else 5.0 if task["fam"].startswith("alt") else 0.0
    st = _STUB_STATS[task["r"] % len(_STUB_STATS)]
    out = dict(key=task["key"], fam=task["fam"], r=task["r"], replaced=False, diverged=False, ok=True, Lam=lam, Lam_raw=lam,
               Lam_negative=False, reason=None, stable1=True, stable2=True, p1=task["p"], p2=task["p"], n_failed1=0,
               n_failed2=0, rescue1=False, rescue2=False, rescue_incomplete=False, n_end_inadmissible=0)
    if task.get("stats"):
        out["stats1"] = st
        if task["fam"].startswith("alt"):
            out["stats2"] = st
    return out


def _stub_fit_pair(A, seed=None):
    """Stand-in for fit_pair inside the REAL stability worker: only the second Sobol seed is accepted (Lambda2 = 5.2)."""
    if seed != _STUB_SOBOL2:
        raise RuntimeError(f"stability refit called with seed {seed}, expected {_STUB_SOBOL2}")
    f = dict(ok=True, stable=True, p=None, n_failed=0, rescue=False, rescue_incomplete=False)
    return dict(ok=True, f1=f, f2=f, Lam=5.2, Lam_raw=5.2, Lam_negative=False)


_STUB_STATS, _STUB_SOBOL2 = [], None


def stabcheck(out):
    """Light check of the D1b branch that a reduced dry run cannot reach (Codex, D3R2_PROT_R1): with 20 null records the
    threshold is finite, the alternatives exceed it and the REAL d1b code builds the stability tasks and runs the REAL
    stability worker with the second Sobol seed; the pair fits are stubbed (synthetic stand-ins, nothing in results/)."""
    global _STUB_STATS, _STUB_SOBOL2
    if out.resolve().is_relative_to(OUT.resolve().parent):
        raise SystemExit("stabcheck must be written outside results/")
    out.mkdir(parents=True, exist_ok=True)
    for f in ("D1B_REPLICATES.jsonl", "D1B_STABILITY.jsonl", "D1B_SUMMARY.json", "D1B_FAMILIES.json"):
        (out / f).unlink(missing_ok=True)
    p_obs = json.loads(D3_OBS_FIT.read_text())["p"]
    reps = [x for x in D._jsonl(M.OUT / "D1_REPLICATES.jsonl") if x.get("ok") and x.get("stats")][:40]
    _STUB_STATS, _STUB_SOBOL2 = [x["stats"] for x in reps], DRY_SEEDS["sobol_obs2"]
    with (out / "D1_REPLICATES.jsonl").open("w") as fh:
        for x in reps:
            fh.write(json.dumps(dict(key=x["key"], r=x["r"], ok=True, diverged=False, p=x["p"], stats=x["stats"])) + "\n")
    DL.write_json(out / "D1_ADEQUACY.json", dict(stage="D1", proceed=True, observed_fit=dict(p=p_obs)))
    alts = {f"alt{j}": dict(tau_yr=tau, j=j, status="realizzabile", feasible=True, q=1e-3, delta_star=0.25,
                            p=dict(p_obs, q=1e-3, r=1e-3 * tau * tau)) for j, tau in enumerate(M.TAU_ALT)}
    DL.write_json(out / "D1B_FAMILIES.json", dict(p1=p_obs, perturbed=dict(pert_lo=reps[0]["p"], pert_hi=reps[1]["p"]),
                                                  alternatives=alts, seeds=DRY_SEEDS))
    real_pair, real_fp = M._pair_worker, M.fit_pair
    M._pair_worker, M.fit_pair = _stub_pair_worker, _stub_fit_pair
    try:
        res = M.d1b(out, 4, limit=3, dry_run=True, seeds=DRY_SEEDS, limit_cal=20)
    finally:
        M._pair_worker, M.fit_pair = real_pair, real_fp
    stab = D._jsonl(out / "D1B_STABILITY.jsonl")
    n_alt = 3 * len(M.TAU_ALT)
    assert np.isclose(res["Lam_threshold"], 1.9) and len(stab) == n_alt, (res["Lam_threshold"], len(stab))
    assert all(x["ok"] and x["Lam2"] == 5.2 and x["key"].startswith("alt") for x in stab)
    assert res["stability_refits"]["n"] == n_alt
    seq = {f: v.get("sequence_detections") for f, v in res["families"].items() if f.startswith("alt")}
    print("D3-R2 stabcheck OK", json.dumps(dict(threshold=res["Lam_threshold"], stability_refits=len(stab),
                                                sequence_detections=seq, power=res["power"]), default=float))


def dry(out, procs, limit_d1, limit_d1b, limit_cal=20):
    """Reduced D1 + D1b on a synthetic 'observed' record generated from the D3-R observed M1 fit (sub-critical, near the
    admissibility boundary, as in the D1 failures), outside results/, with seeds outside the registry (the admissibility
    seed is part of the model domain and is kept); D1b runs in any case."""
    if out.resolve().is_relative_to(OUT.resolve().parent):
        raise SystemExit("dry run must be written outside results/")
    install(DRY_AMP_SEED)
    data, _ = M._data()
    p_obs = json.loads(D3_OBS_FIT.read_text())["p"]
    (yb, ya), _ = M.simulate_family(p_obs, data, DRY_TRUTH_SEED, 7)
    M.d1(out, (yb, ya), procs, limit_d1, seeds=DRY_SEEDS)
    M.d1b(out, procs, limit_d1b, dry_run=True, seeds=DRY_SEEDS, limit_cal=limit_cal)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=("selftest", "timing", "stabcheck", "dry", "freeze", "d1", "d1b"))
    ap.add_argument("--out", type=Path)
    ap.add_argument("--procs", type=int, default=14)
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--limit-d1b", type=int, default=1)
    ap.add_argument("--limit-cal", type=int, default=2)
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "timing":
        timing()
    elif a.stage == "stabcheck":
        stabcheck(a.out or Path("/tmp/eq8_d3r2_stabcheck"))
    elif a.stage == "dry":
        dry(a.out or Path("/tmp/eq8_d3r2_dry"), a.procs, a.limit, a.limit_d1b, a.limit_cal)
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "d1":
        verify_receipt()
        M.d1(OUT, M.observed(), a.procs, seeds=SEEDS)
    elif a.stage == "d1b":
        verify_receipt()
        if not (OUT / "RICONTEGGI_D1_OK").is_file():          # protocol § 3: D1b only after the two concordant D1 recounts
            raise SystemExit("D1b refused: the two concordant recounts of D1 are not recorded (RICONTEGGI_D1_OK)")
        M.d1b(OUT, a.procs, seeds=SEEDS)


if __name__ == "__main__":
    main()
