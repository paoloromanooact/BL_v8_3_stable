"""3g: does the RATE of tilt change shift at the flux maximum? Draft protocol docs/PROTOCOL_TILT_3G_GRADUAL_DRAFT.md (reduced to
the hinge model by its identifiability check: a linear time trend is collinear with LON within regions, the curvature does not
pass the VIF threshold). --selftest, --calibrate and --interval use SYNTHETIC tilts only (archived tilt column dropped).

Same sample, fixed effects and least squares as 3f (scripts/tilt_3f_phase_position.py, reused unchanged: generator with the
3a artefacts and the 3a-a distortions):
    M0: y ~ x + LON + LON^2        Mh: M0 + kappa h,   h = max(t - t_max, 0) in days (kappa: deg/day after the maximum)
T = n log(RSS0/RSSh), null distribution calibrated. Nulls: the 3f nulls; a pure linear time trend (0.3 and 0.6 deg/day,
absorbed by LON within regions); REGION-SPECIFIC linear LON slopes b_i ~ N(0, sd) with sd 0.05 and 0.10 deg/deg (Codex,
9/12: with region-varying slopes only ~1 % of the hinge variation is left, so this null must be checked); alternatives
kappa = -0.5, -1, -2 deg/day. Threshold = worst-null 95th percentile; separable iff power at kappa = -1 >= 0.8; interval
from the signed errors (worst case over scenarios), coverage checked on distinct replicas. Seeds 37_100_000 + r.

    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_3g_gradual.py --selftest
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_3g_gradual.py --calibrate --workers 4
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_3g_gradual.py --interval --workers 4
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tilt_3f_phase_position as P  # noqa: E402  (3f, unchanged: sample, generator, artefacts)

SEED = 37_100_000
N_REP = 500
VERIFY_OFFSET = 500
OUT_CAL = ROOT / "results/TILT_3G_CALIBRATION"
OUT_INT = ROOT / "results/TILT_3G_INTERVAL"
NULLS = {**P.NULLS, "LT03": dict(v=0.3), "LT06": dict(v=0.6), "RS05": dict(bsd=0.05), "RS10": dict(bsd=0.10),
         "RS10_C1": dict(bsd=0.10, base="C1")}
ALTS = {"K05": dict(kappa=-0.5), "K10": dict(kappa=-1.0), "K20": dict(kappa=-2.0), "K10_C1": dict(kappa=-1.0, base="C1")}
_H = {}


def _init():
    P._init()
    W = P._G["W"]
    d = P._G["d"]
    t = d.t_days(W.T_REC.to_numpy())
    tmax = d.t_days(W.T_MAX.astype(str).to_numpy())
    _H.update(t=t, h=np.maximum(t - tmax, 0.0))


def fit(e):
    """kappa (deg/day) and T for the hinge model on all epochs of e (rows aligned with the sample W)."""
    d = P._G["d"]
    g = e.HARPNUM.to_numpy()
    y, s, ell, lon = (e[c].to_numpy(float) for c in ("y", "s", "ell", "LON_FWT"))
    x = s * d._demean(g, ell)[0]
    yc, xc, lc, l2c, hc = d._demean(g, y, x, lon, lon ** 2, _H["h"])
    rss, b1 = [], None
    for cols in ([xc, lc, l2c], [xc, lc, l2c, hc]):
        X = np.column_stack(cols)
        b = np.linalg.lstsq(X, yc, rcond=None)[0]
        rss.append(float(((yc - X @ b) ** 2).sum()))
        b1 = b
    return dict(kappa=float(b1[3]), T=float(len(yc) * math.log(rss[0] / rss[1])), n=len(yc))


def synth(spec, rng, noise=True):
    """3f generator (3a artefacts / 3a-a distortions, T38 truth) with its draws first, then the 3g terms with extra draws."""
    if isinstance(spec, dict) and any(k in spec for k in ("v", "bsd", "kappa")):
        base = dict(P.A.SCENARIOS[spec["base"]]) if spec.get("base") else {}
    else:
        base = spec
    e = P.synth(P._G["W"], base, rng, noise=noise)
    y = e.y.to_numpy(float)
    if isinstance(spec, dict):
        if spec.get("v"):
            y = y + spec["v"] * (_H["t"] - _H["t"].mean())
        if spec.get("bsd"):
            g = e.HARPNUM.to_numpy()
            uh, hi = np.unique(g, return_inverse=True)
            y = y + rng.normal(0.0, spec["bsd"], len(uh))[hi] * e.LON_FWT.to_numpy(float)
        if spec.get("kappa"):
            y = y + spec["kappa"] * _H["h"]
    return e.assign(y=y)


def truth(name):
    return ALTS[name]["kappa"] if name in ALTS else 0.0


def _job(r):
    return [dict(scenario=k, kind="null" if k in NULLS else "alternative", rep=r, **fit(synth(sp, np.random.default_rng(SEED + r))))
            for k, sp in {**NULLS, **ALTS}.items()]


def _job_v(r):
    return _job(r + VERIFY_OFFSET)


def _run(fn, workers, n_rep):
    with Pool(workers, initializer=_init) as pool:
        return pd.DataFrame([x for ch in pool.imap(fn, range(n_rep), chunksize=2) for x in ch])


def calibrate(workers, n_rep=N_REP):
    t0 = time.time()
    reps = _run(_job, workers, n_rep)
    q95 = reps[reps.kind == "null"].groupby("scenario").T.quantile(0.95)
    t_star = float(q95.max())
    summ = reps.groupby("scenario").agg(kind=("kind", "first"), kappa_mean=("kappa", "mean"), kappa_sd=("kappa", "std"),
                                        T_q95=("T", lambda v: v.quantile(.95)), rejects_at_Tstar=("T", lambda v: float((v > t_star).mean()))).reset_index()
    s = summ.set_index("scenario")
    meta = dict(seed=SEED, n_rep=n_rep, T_star=t_star, worst_null=str(q95.idxmax()), power={k: float(s.loc[k, "rejects_at_Tstar"]) for k in ALTS},
                separable=bool(s.loc["K10", "rejects_at_Tstar"] >= 0.8), seconds=time.time() - t0)
    tmp = OUT_CAL.parent / (OUT_CAL.name + ".tmp")
    tmp.mkdir(parents=True)
    reps.to_csv(tmp / "REPLICHE.csv.gz", index=False)
    summ.to_csv(tmp / "SCENARI.csv", index=False)
    (tmp / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    tmp.rename(OUT_CAL)
    print(summ.round(4).to_string(index=False))
    print(json.dumps(meta, indent=1))


def interval(workers, n_rep=N_REP):
    cal = pd.read_csv(OUT_CAL / "REPLICHE.csv.gz")
    cal["err"] = cal.kappa - cal.scenario.map(truth)
    q = cal.groupby("scenario").err.quantile([0.025, 0.975]).unstack()
    q_lo, q_hi = float(q[0.025].min()), float(q[0.975].max())
    t_star = json.loads((OUT_CAL / "META.json").read_text())["T_star"]
    ver = _run(_job_v, workers, n_rep)
    ver["truth"] = ver.scenario.map(truth)
    ver["covered"] = (ver.kappa - q_hi <= ver.truth) & (ver.truth <= ver.kappa - q_lo)
    cov = ver.groupby("scenario").covered.mean()
    rej = ver.groupby("scenario").T.apply(lambda v: float((v > t_star).mean()))
    meta = dict(q_lo=q_lo, q_hi=q_hi, worst_lo=str(q[0.025].idxmin()), worst_hi=str(q[0.975].idxmax()), coverage_min=float(cov.min()),
                coverage_min_scenario=str(cov.idxmin()), coverage=cov.round(4).to_dict(),
                null_rejection_max_verify=float(rej[[k for k in NULLS]].max()), power_verify={k: float(rej[k]) for k in ALTS},
                passes=bool(cov.min() >= 0.95 - 2 * math.sqrt(0.95 * 0.05 / n_rep)))
    tmp = OUT_INT.parent / (OUT_INT.name + ".tmp")
    tmp.mkdir(parents=True)
    ver.to_csv(tmp / "REPLICHE_VERIFICA.csv.gz", index=False)
    (tmp / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    tmp.rename(OUT_INT)
    print(json.dumps(meta, indent=1))


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    _init()
    ok("observed tilt not loaded (column y dropped)", "y" not in P._G["W"].columns)
    f1 = fit(synth(dict(kappa=-1.0), np.random.default_rng(0), noise=False))
    f0 = fit(synth({}, np.random.default_rng(0), noise=False))
    ok("noise-free: kappa = -1 recovered, null gives 0", abs(f1["kappa"] + 1) < 1e-8 and abs(f0["kappa"]) < 1e-8, (round(f1["kappa"], 8), round(f0["kappa"], 8)))
    fl = fit(synth(dict(v=0.6), np.random.default_rng(0), noise=False))
    ok("noise-free pure linear time trend: absorbed by LON within regions (kappa ~ 0)", abs(fl["kappa"]) < 0.05, round(fl["kappa"], 4))
    base3f = P.synth(P._G["W"], {}, np.random.default_rng(7))
    mine = synth({}, np.random.default_rng(7))
    ok("with no 3g terms the generator equals the 3f one (same draws)", np.array_equal(base3f.y.to_numpy(), mine.y.to_numpy()))
    t = time.time()
    rows = _job(0)
    per = time.time() - t
    ok("one replica of all scenarios finite", all(np.isfinite(r["T"]) for r in rows), f"{len(rows)} scenarios, {per:.1f} s")
    print(f"cost: {per:.1f} s per replica -> {per * N_REP / 4 / 60:.1f} min with 4 workers")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--calibrate", action="store_true")
    g.add_argument("--interval", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--reps", type=int, default=N_REP)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    interval(a.workers, a.reps) if a.interval else calibrate(a.workers, a.reps)
