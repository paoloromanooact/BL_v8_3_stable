"""BQ-D R4 (docs/PROTOCOL_BQ_D_R4_BIC_FLOOR_DRAFT.md): BIC comparison of the flux term with the dispersion floor in both
models. New file; it changes no frozen code.

D6 = cells x s + a x s, L1 variance with the floor sigma_a (bq_d_l1.fit(d0, y, "D6")); D7 = D3 columns (+ l x s) with the
same floor (this file, same starts, bounds and confirmation rule as bq_d_l1.fit). Delta BIC = -2 (l_D7 - l_D6) + ln n,
n in N_CR = 221, N_regions = 394, N_records = 2485; detection = all three negative and both optima confirmed and finite.
Calibration: section-5 generators, seeds default_rng(36_497_000 + 100 g + rep), reps 0-19, one JSON per replicate
(resume), 4 processes; threshold: false detections + inconclusive <= 3/20 under G_none, G_a, G_floor.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r4.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r4.py --calibrate --out <dir> [--workers 4]
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r4.py --receipt <RECEIPT.json> --receipt-sha256 <sha> --out <dir>
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1  # noqa: E402
import bq_d_l1 as Q  # noqa: E402
import bq_d_r1 as R1  # noqa: E402

SCHEMA = "bq-d-r4-local-v1"
PROTOCOL = "docs/PROTOCOL_BQ_D_R4_BIC_FLOOR_DRAFT.md"
SEED_R4 = 36_497_000
N_REPS, MAX_EVENTS = 20, 3
NULLS = ("G_none", "G_a", "G_floor")
N_PEN = dict(L1.N_PENALTY)
CODE = R1.CODE + ("scripts/bq_d_r4.py",)
_TILT_READS = []


def fit_d7(d0, y):
    """D3 columns with the dispersion floor; mirrors bq_d_l1.fit for the floor candidate."""
    from scipy.linalg import cho_solve
    d = Q.design_for(d0, "D3")
    ev = Q.evaluate_factory(d, y, True)
    bounds = list(L1.BOUNDS) + [Q.BOUND_FLOOR]
    res = [Q._minimize(lambda z: -ev(z)[0], s, bounds) for s in Q.starts_for(True)]
    lls = np.array([-r.fun if r is not None and np.isfinite(r.fun) else -np.inf for r in res])
    ok = np.array([r is not None and bool(r.success) and bool(np.isfinite(r.fun)) for r in res])
    if not np.isfinite(lls).any():
        nan = float("nan")
        return dict(candidate="D7", loglik=nan, k=len(bounds) + d.m, optimum_confirmed=False, at_bound=[], beta_l=nan,
                    beta_l_se=nan, beta_a=nan, beta_a_se=nan, sigma_a=nan)
    b = int(np.argmax(lls))
    xb = res[b].x
    ll, coef, sy, _ = ev(xb)
    near = int(np.sum(ok & (lls >= lls[b] - Q.TOL_SAME)))
    names = d.names() + ["log_sigma_a"]
    at_bound = [names[i] for i, (lo, hi) in enumerate(bounds) if xb[i] - lo < Q.BOUND_EPS or hi - xb[i] < Q.BOUND_EPS]
    se = np.sqrt(np.diag(cho_solve(sy["cs"], np.eye(d.m))))
    return dict(candidate="D7", loglik=float(ll), k=len(bounds) + d.m, optimum_confirmed=bool(near >= 2 and res[b].success),
                at_bound=at_bound, beta_l=float(coef[-1]), beta_l_se=float(se[-1]), beta_a=float(coef[-2]), beta_a_se=float(se[-2]),
                sigma_a=float(math.exp(xb[-1])))


def fit_d6(d0, y):
    out, _, _, _ = Q.fit(d0, y, "D6")
    x = out.get("x_hat")
    return dict(candidate="D6", loglik=out["loglik"], k=out["k"], optimum_confirmed=out["optimum_confirmed"], at_bound=out["at_bound"],
                beta_a=out.get("beta_a"), beta_a_se=out.get("beta_a_se"), sigma_a=float(math.exp(x[-1])) if x else float("nan"))


TOL_NEST = 1e-3


def compare(f6, f7, n_pen=N_PEN):
    """D7 nests D6: exactly one more parameter; a D7 maximum below D6 beyond tolerance makes the comparison inconclusive."""
    dk = f7["k"] - f6["k"]
    if dk != 1:
        raise ValueError(f"D7 must have exactly one parameter more than D6 (got {dk})")
    dl = f7["loglik"] - f6["loglik"]
    dbic = {k: -2 * dl + dk * math.log(n) for k, n in n_pen.items()}
    nested_ok = bool(math.isfinite(dl) and dl >= -TOL_NEST)
    conclusive = (f6["optimum_confirmed"] is True and f7["optimum_confirmed"] is True and math.isfinite(f6["loglik"])
                  and math.isfinite(f7["loglik"]) and nested_ok and all(math.isfinite(v) for v in dbic.values()))
    detected = bool(conclusive and all(v < 0 for v in dbic.values()))
    return dict(delta_bic_D7_vs_D6=dbic, conclusive=bool(conclusive), flux_detected=detected, nested_ok=nested_ok,
                event=bool(detected or not conclusive))


def provenance():
    return dict(code_sha256={c: R1.sha(c) for c in CODE}, inputs_sha256={i: R1.sha(i) for i in R1.inputs_list()})


def check_replicate(r, name, gen, rep, prov):
    gi = list(Q.GENERATORS).index(gen)
    if name != f"{gen}_rep{rep:02d}.json" or r.get("gen") != gen or r.get("rep") != rep or r.get("seed") != SEED_R4 + 100 * gi + rep:
        raise ValueError(f"replicate file {name}: name, generator, replicate or seed differ")
    if r.get("provenance") != prov:
        raise ValueError(f"replicate file {name}: produced with different code or inputs")


def one(args):
    """One calibration replicate (gen, rep, out dir). An existing file is reused only if name, generator, replicate,
    seed and provenance (code and input hashes) match; otherwise the run stops."""
    gen, rep, out = args
    f = Path(out) / f"{gen}_rep{rep:02d}.json"
    prov = provenance()
    if f.exists():
        check_replicate(json.loads(f.read_text()), f.name, gen, rep, prov)
        return str(f)
    d0, _, _ = R1.base()
    gi = list(Q.GENERATORS).index(gen)
    seed = SEED_R4 + 100 * gi + rep
    y = R1.simulate(d0, gen, rep, seed=seed)
    t0 = time.time()
    f6, f7 = fit_d6(d0, y), fit_d7(d0, y)
    c = compare(f6, f7)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(dict(gen=gen, rep=rep, seed=seed, provenance=prov, D6=f6, D7=f7, **c, seconds=time.time() - t0), default=float) + "\n")
    tmp.replace(f)
    return str(f)


def expected_files(reps=N_REPS):
    return [f"{g}_rep{r:02d}.json" for g in Q.GENERATORS for r in range(reps)]


def summarise(out, reps=N_REPS, prov=None):
    summ = {}
    present = sorted(p.name for p in Path(out).glob("G_*_rep*.json"))
    if present != sorted(expected_files(reps)):
        raise ValueError("calibration files differ from the expected 100 replicate files")
    for gen in Q.GENERATORS:
        rs = [json.loads((Path(out) / f"{gen}_rep{r:02d}.json").read_text()) for r in range(reps)]
        for rep, r in enumerate(rs):
            if prov is not None:
                check_replicate(r, f"{gen}_rep{rep:02d}.json", gen, rep, prov)
            c = compare(r["D6"], r["D7"])                         # recount from the stored fits
            if c["flux_detected"] != r["flux_detected"] or c["conclusive"] != r["conclusive"]:
                raise ValueError(f"stored flags contradict the recount in {gen} rep {r['rep']}")
        det = sum(compare(r["D6"], r["D7"])["flux_detected"] for r in rs)
        inc = sum(not compare(r["D6"], r["D7"])["conclusive"] for r in rs)
        summ[gen] = dict(detected=int(det), inconclusive=int(inc), events=int(det + inc), reps=len(rs),
                         detected_ci95=R1.cp(int(det), len(rs)))
    calibrated = all(summ[g]["events"] <= MAX_EVENTS for g in NULLS)
    return dict(by_generator=summ, calibrated=bool(calibrated))


def verify_receipt(path, expected_sha):
    path = Path(path).resolve()
    path.relative_to(ROOT.resolve())
    if not path.is_file() or R1.sha(path) != expected_sha:
        raise ValueError("R4 receipt absent or fingerprint does not match")
    r = json.loads(path.read_text())
    nonempty = lambda k: isinstance(r.get(k), str) and bool(r[k].strip())
    if r.get("schema") != SCHEMA or r.get("authorized") is not True or not all(nonempty(k) for k in ("approval", "not_blind", "frozen_at")):
        raise ValueError("R4 receipt is not an approved local freeze")
    when = datetime.fromisoformat(r["frozen_at"])
    if when.tzinfo is None or when > datetime.now(ZoneInfo("Europe/Rome")):
        raise ValueError("R4 receipt has an invalid time")
    for key, names in (("code_sha256", set(CODE)), ("inputs_sha256", set(R1.inputs_list()))):
        if not isinstance(r.get(key), dict) or set(r[key]) != names:
            raise ValueError(f"R4 receipt {key} does not list exactly the expected files")
    cal = r.get("calibration_dir")
    want = {f"{cal}/{n}" for n in expected_files()} if isinstance(cal, str) else None
    if not (want and isinstance(r.get("calibration_sha256"), dict) and set(r["calibration_sha256"]) == want):
        raise ValueError("R4 receipt must bind exactly the 100 replicate files of calibration_dir")
    for name, h in {PROTOCOL: r.get("protocol_sha256"), **r["code_sha256"], **r["inputs_sha256"], **r["calibration_sha256"]}.items():
        if not isinstance(h, str) or R1.sha(name) != h:
            raise ValueError(f"R4 snapshot does not match: {name}")
    return r


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:200]}", flush=True)

    from bq_core_selftest import synth_design
    d0 = synth_design(np.random.default_rng(36_461_500), n_t=30, n=160)
    lc = d0.lphi - np.median(d0.lphi)
    rng = np.random.default_rng(36_461_501)
    y = (np.array([23.0, 25.0, 21.0, 22.0])[d0.cell] + 12.0 * lc) * d0.s + rng.normal(0, 6, d0.n)
    f6, f7 = fit_d6(d0, y), fit_d7(d0, y)
    ok("D6 and D7 fits finite; D7 nests D6 (log-likelihood not lower) and has one more parameter",
       math.isfinite(f6["loglik"]) and f7["loglik"] >= f6["loglik"] - 1e-3 and f7["k"] == f6["k"] + 1,
       f"ll {f6['loglik']:.2f} / {f7['loglik']:.2f}, k {f6['k']}/{f7['k']}, beta_l {f7['beta_l']:.2f}")
    ok("D7 design = D3 columns of bq_d_l1, same floor bounds and starts", Q.design_for(d0, "D3").m == f7["k"] - len(L1.BOUNDS) - 1)
    c = compare(dict(loglik=-100.0, k=10, optimum_confirmed=True), dict(loglik=-90.0, k=11, optimum_confirmed=True))
    c2 = compare(dict(loglik=-100.0, k=10, optimum_confirmed=True), dict(loglik=-99.0, k=11, optimum_confirmed=True))
    c3 = compare(dict(loglik=-100.0, k=10, optimum_confirmed=False), dict(loglik=-90.0, k=11, optimum_confirmed=True))
    c4 = compare(dict(loglik=-100.0, k=10, optimum_confirmed=True), dict(loglik=-100.5, k=11, optimum_confirmed=True))
    try:
        compare(dict(loglik=-100.0, k=10, optimum_confirmed=True), dict(loglik=-90.0, k=12, optimum_confirmed=True))
        dk_refused = False
    except ValueError:
        dk_refused = True
    ok("comparison rule: large gain detected; small gain not; unconfirmed optimum or D7 below D6 = inconclusive; dk != 1 refused",
       c["flux_detected"] and not c2["flux_detected"] and c2["conclusive"] and not c3["conclusive"] and c3["event"]
       and not c4["conclusive"] and not c4["nested_ok"] and dk_refused)
    seeds = {SEED_R4 + 100 * gi + r for gi in range(5) for r in range(N_REPS)}
    ok("R4 seeds: 100 distinct in 36_497_000-36_497_419", len(seeds) == 100 and min(seeds) == 36_497_000 and max(seeds) == 36_497_419)
    tmpd = ROOT / "reviews" / "_r4_selftest_dir"
    tmpd.mkdir(exist_ok=True)
    for gi, gen in enumerate(Q.GENERATORS):
        for rep in range(N_REPS):
            fa = dict(loglik=-100.0, k=10, optimum_confirmed=True)
            fb = dict(loglik=-99.0 if gen != "G_l" else -80.0, k=11, optimum_confirmed=not (gen == "G_floor" and rep < 4))
            (tmpd / f"{gen}_rep{rep:02d}.json").write_text(json.dumps(dict(gen=gen, rep=rep, seed=SEED_R4 + 100 * gi + rep,
                                                                             provenance=dict(x=1), D6=fa, D7=fb, **compare(fa, fb))))
    s = summarise(tmpd, prov=dict(x=1))
    try:
        summarise(tmpd, prov=dict(x=2))
        prov_refused = False
    except ValueError:
        prov_refused = True
    bad = json.loads((tmpd / "G_none_rep00.json").read_text())
    bad["flux_detected"] = True
    (tmpd / "G_none_rep00.json").write_text(json.dumps(bad))
    try:
        summarise(tmpd)
        caught = False
    except ValueError:
        caught = True
    for p in tmpd.glob("*.json"):
        p.unlink()
    tmpd.rmdir()
    ok("summary: G_floor with 4 inconclusive fails the threshold; power counted; contradicted flag and other provenance refused",
       not s["calibrated"] and s["by_generator"]["G_floor"]["events"] == 4 and s["by_generator"]["G_l"]["detected"] == 20 and caught and prov_refused)
    tmp = ROOT / "reviews" / "_r4_selftest_receipt.json"
    good = dict(schema=SCHEMA, authorized=True, approval="x", not_blind="x", frozen_at="2026-12-02T10:00:00+01:00", protocol_sha256="0",
                code_sha256={c_: "0" for c_ in CODE}, inputs_sha256={i: "0" for i in R1.inputs_list()}, calibration_dir="x",
                calibration_sha256={f"x/{n}": "0" for n in expected_files()})
    refused = []
    for badf in (dict(approval=None), dict(not_blind=""), dict(inputs_sha256={}), dict(authorized="true"),
                 dict(code_sha256={c_: "0" for c_ in R1.CODE}), dict(calibration_sha256={f"x/{k}": "0" for k in range(100)})):
        tmp.write_text(json.dumps(dict(good, **badf)))
        try:
            verify_receipt(tmp, R1.sha(tmp))
            refused.append(False)
        except ValueError:
            refused.append(True)
    tmp.unlink()
    ok("receipt check refuses null/empty fields, wrong lists, incomplete calibration binding; no tilt read", all(refused) and not _TILT_READS, refused)
    print(f"selftest: {sum(res)}/{len(res)}")
    return 0 if all(res) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--receipt")
    ap.add_argument("--receipt-sha256")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.out:
        ap.error("--out required")
    out = Path(a.out)
    if a.calibrate:
        out.mkdir(parents=True, exist_ok=True)                 # resume: existing replicate files are kept
        jobs = [(g, r, str(out)) for g in Q.GENERATORS for r in range(N_REPS)]
        from multiprocessing import Pool
        with Pool(a.workers) as pool:
            for f in pool.imap_unordered(one, jobs):
                print(f, flush=True)
        s = summarise(out, prov=provenance())
        (out / "SUMMARY.json").write_text(json.dumps(dict(code_sha256={c: R1.sha(c) for c in CODE}, **s), indent=1) + "\n")
        print(json.dumps({g: s["by_generator"][g]["events"] for g in Q.GENERATORS} | {"calibrated": s["calibrated"]}))
        return 0
    if out.exists():
        sys.exit(f"{out} exists")
    if not (a.receipt and a.receipt_sha256):
        sys.exit("refused: observed run needs --receipt and --receipt-sha256")
    try:
        r = verify_receipt(a.receipt, a.receipt_sha256)
        s = summarise(ROOT / r["calibration_dir"], prov=provenance())
        _TILT_READS.append(1)
        from sharpbl import bq_observed as OBS
        import bq_woodbury_benchmark as W
        y = OBS.observed_gamma(W.design())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"refused: {exc}")
    d0, _, _ = R1.base()
    t0 = time.time()
    f6, f7 = fit_d6(d0, y), fit_d7(d0, y)
    c = compare(f6, f7)
    if not s["calibrated"]:
        reading = "confronto non calibrato: nessuna lettura come rilevazione"
    elif not c["conclusive"]:
        reading = "confronto non conclusivo"
    elif c["flux_detected"]:
        reading = "flusso favorito dal BIC con il pavimento di dispersione in entrambi i modelli (tutte e tre le penalità)"
    else:
        reading = "flusso non favorito dal BIC con tutte e tre le penalità, con il pavimento di dispersione modellato"
    out.mkdir(parents=True)
    res = dict(meta=dict(mode="observed", receipt_sha256=a.receipt_sha256, seconds=time.time() - t0, calibration=s,
                         code_sha256={c_: R1.sha(c_) for c_ in CODE}), D6=f6, D7=f7, **c, reading=reading)
    (out / "RESULT.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(dict(dbic=c["delta_bic_D7_vs_D6"], beta_l=f7["beta_l"], beta_l_se=f7["beta_l_se"], reading=reading), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
