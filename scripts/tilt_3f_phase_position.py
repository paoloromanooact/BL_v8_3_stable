"""3f: does the tilt change with the evolution phase (after the flux maximum) or only smoothly with the disk position?
Draft protocol docs/PROTOCOL_TILT_3F_PHASE_POSITION_DRAFT.md. --calibrate, --interval and --selftest use SYNTHETIC tilts only (the
archived tilt column is dropped); --fit (after the freeze) reads the observed tilt once.

Sample W of 3a (+-50 deg, non-held-out families; archived daily module and 3a script unchanged); epochs without a maximum
dropped. Models with regional fixed effects (demeaning by HARP), x = s (ell - ellbar_h):
    M0: y ~ x + LON + LON^2          M1: M0 + delta A          M2: M1 + gamma A x
delta: step of the tilt after the maximum (deg); gamma reported at 16 deg (gamma sin 16, as C_w). Statistics
T10 = n log(RSS0/RSS1), T21 = n log(RSS1/RSS2) (Gaussian LR forms; their null distributions are calibrated, not assumed).
Calibration: truth = observed contrast (T38: beta_w 19.82, beta_b 6) plus the 3a disk artefacts (anchored scenarios, same
generator and draw order as 3a) and the 3a-a flux x longitude distortions; alternatives delta = -3, -5, -8 deg (and -5 with
C1). Threshold T* = the largest 95th percentile of T10 over the null scenarios (worst case). Separable iff the power at
delta = -8 deg is >= 0.8 at T*; otherwise "not separable with this design" and no observed fit. Common random numbers:
replica r uses default_rng(SEED + r) in every scenario.

    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_3f_phase_position.py --selftest
    OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/tilt_3f_phase_position.py --calibrate --workers 4 [--reps 500]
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
import tilt_disk_artefact_synth as A  # noqa: E402  (frozen 3a script, unchanged)
import tilt_flux_lon_synth as F  # noqa: E402  (3a-a distortions and amplitudes, frozen)

SEED = 37_090_000                  # zone 37_090_000-37_090_999 (to be registered before the calibration run)
N_REP = 500
OUT_CAL = ROOT / "results/TILT_3F_CALIBRATION"
OUT_INT = ROOT / "results/TILT_3F_INTERVAL"
TEXT = ROOT / "docs/PROTOCOL_TILT_3F_PHASE_POSITION.md"
FREEZE = ROOT / "docs/PROTOCOL_TILT_3F_PHASE_POSITION_FREEZE.json"
OUT_FIT = ROOT / "results/TILT_3F_FIT"
VERIFY_OFFSET = 500                # interval check on replicas 500-999 (distinct from the 0-499 that set it), same seed zone
NULLS = {"N0": {}, **{k: A.SCENARIOS[k] for k in A.ANCHORED}, **{k: ("FL", F.SCENARIOS[k]) for k in F.NULL_ANCHORED}}
ALTS = {"D3": dict(delta=-3.0), "D5": dict(delta=-5.0), "D8": dict(delta=-8.0), "D5_C1": dict(delta=-5.0, **A.SCENARIOS["C1"])}


def fit(e):
    """delta, gamma (at 16 deg), T10, T21 on epochs with a defined phase. e: HARPNUM, y, ell, s, LON_FWT, A."""
    e = e[np.isfinite(e.A.to_numpy(float))]
    g = e.HARPNUM.to_numpy()
    y, s, ell, lon, a = (e[c].to_numpy(float) for c in ("y", "s", "ell", "LON_FWT", "A"))
    d = _G["d"]
    x = s * d._demean(g, ell)[0]
    yc, xc, lc, l2c, ac, axc = d._demean(g, y, x, lon, lon ** 2, a, a * x)
    out, rss = {}, []
    for cols in ([xc, lc, l2c], [xc, lc, l2c, ac], [xc, lc, l2c, ac, axc]):
        X = np.column_stack(cols)
        b = np.linalg.lstsq(X, yc, rcond=None)[0]
        rss.append(float(((yc - X @ b) ** 2).sum()))
        out[len(cols)] = b
    n = len(yc)
    return dict(delta=float(out[4][3]), gamma16=float(out[5][4] * d.SIN16), T10=float(n * math.log(rss[0] / rss[1])),
                T21=float(n * math.log(rss[1] / rss[2])), n=n, n_regions=int(len(np.unique(g))))


def synth(W, spec, rng, noise=True):
    """Synthetic tilts on W: T38 truth, the 3a artefacts (same steps and draw order as the 3a replicate), the 3a-a
    distortion if spec = ("FL", (truth, kind, mult)), and a phase step spec['delta'] after the maximum."""
    d, anc, amp = _G["d"], _G["anc"], _G["amp"]
    fl = spec[1] if isinstance(spec, tuple) else None
    spec = {} if isinstance(spec, tuple) else spec
    lon = W.LON_FWT.to_numpy(float)
    f, sF, sT = A.profiles(anc[spec.get("anchors", "holdout")], lon)
    ell_real = W.ell.to_numpy(float)
    d.GENERATORS["_3f"] = dict(beta_pre=_G["bw"], beta_post=_G["bw"], beta_b=A.BETA)
    y = d.simulate(W.assign(ell=ell_real - spec.get("fb", 0.0) * f), _G["npar"], "_3f", rng, noise=noise)
    z, zp = rng.standard_normal(len(W)), rng.standard_normal(len(W))
    ell_meas = ell_real + (spec.get("fn", 0.0) * sF * z if noise else 0.0)
    y = y * (1.0 - spec.get("ts", 0.0) * (np.abs(lon) / 50.0) ** 2)
    y = y + spec.get("to", 0.0) * (2.0 * (lon / 40.0) ** 3 + 1.5 * np.abs(lon / 40.0) ** 3)
    y = y + (spec.get("tn", 0.0) * sT * zp if noise else 0.0)
    if fl:
        _, kind, mult = fl
        y = y + mult * amp[f"a1_{kind}"] * F.distortion(kind, W, amp["ell_ref"])
    y = y + spec.get("delta", 0.0) * np.nan_to_num(W.A.to_numpy(float), nan=0.0)
    return W.assign(y=y, ell=ell_meas)


_G = {}


def _init():
    d = A.load_module()
    C, W, Wh, cw = A.samples(d)
    anc = dict(holdout=A.anchors(d, Wh), main=A.anchors(d, W))
    _G.update(d=d, W=W.drop(columns=["y"]), npar=json.loads(A.RESULT.read_text())["noise"], anc=anc,
              amp=F.amplitudes(d, Wh, anc), bw=A.BETA + F.C_OBS / d.SIN16)


def _job(r):
    rows = []
    for name, spec in {**NULLS, **ALTS}.items():
        res = fit(synth(_G["W"], spec, np.random.default_rng(SEED + r)))
        rows.append(dict(scenario=name, kind="null" if name in NULLS else "alternative", rep=r, **res))
    return rows


def truth_delta(name):
    return ALTS[name]["delta"] if name in ALTS else 0.0


def _job_v(r):
    return _job(r + VERIFY_OFFSET)


def interval(workers, n_rep=N_REP):
    """Calibrated interval (Codex, 9/12): from the signed errors e = delta_hat - delta of the calibration replicas (0-499),
    worst case over ALL scenarios: q_lo = min_s Q2.5(e_s), q_hi = max_s Q97.5(e_s); interval [delta_hat - q_hi,
    delta_hat - q_lo]. Its coverage is then checked on distinct replicas (500-999) in every scenario."""
    cal = pd.read_csv(OUT_CAL / "REPLICHE.csv.gz")
    cal["err"] = cal.delta - cal.scenario.map(truth_delta)
    q = cal.groupby("scenario").err.quantile([0.025, 0.975]).unstack()
    q_lo, q_hi = float(q[0.025].min()), float(q[0.975].max())
    t0 = time.time()
    with Pool(workers, initializer=_init) as pool:
        ver = pd.DataFrame([x for ch in pool.imap(_job_v, range(n_rep), chunksize=2) for x in ch])
    ver["truth"] = ver.scenario.map(truth_delta)
    ver["covered"] = (ver.delta - q_hi <= ver.truth) & (ver.truth <= ver.delta - q_lo)
    cov = ver.groupby("scenario").covered.mean()
    meta = dict(q_lo=q_lo, q_hi=q_hi, width=q_hi - q_lo, worst_lo=str(q[0.025].idxmin()), worst_hi=str(q[0.975].idxmax()),
                coverage_min=float(cov.min()), coverage_min_scenario=str(cov.idxmin()), coverage=cov.round(4).to_dict(),
                mc_se_at_95=float(np.sqrt(0.95 * 0.05 / n_rep)), verify_replicas=[VERIFY_OFFSET, VERIFY_OFFSET + n_rep - 1],
                passes=bool(cov.min() >= 0.95 - 2 * np.sqrt(0.95 * 0.05 / n_rep)), seconds=time.time() - t0)
    tmp = OUT_INT.parent / (OUT_INT.name + ".tmp")
    tmp.mkdir(parents=True)
    ver.to_csv(tmp / "REPLICHE_VERIFICA.csv.gz", index=False)
    (tmp / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    tmp.rename(OUT_INT)
    print(json.dumps(meta, indent=1))


def _sha(p):
    import hashlib
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gate_issues():
    import subprocess
    if not (TEXT.exists() and FREEZE.exists()):
        return ["protocol not frozen (text or receipt missing)"]
    fz = json.loads(FREEZE.read_text())
    files = {"sha256": TEXT, "script_sha256": Path(__file__), "script_3a_sha256": Path(A.__file__), "script_3aa_sha256": Path(F.__file__),
             "module_sha256": A.MODULE, "epochs_sha256": A.EPOCHS, "result_sha256": A.RESULT,
             "calibration_meta_sha256": OUT_CAL / "META.json", "calibration_reps_sha256": OUT_CAL / "REPLICHE.csv.gz",
             "interval_meta_sha256": OUT_INT / "META.json"}
    iss = [f"{k} differs from the receipt" for k, p in files.items() if fz.get(k) != _sha(p)]
    if not str(fz.get("approval", "")).strip():
        iss.append("approval missing")
    fc = str(fz.get("freeze_commit", ""))
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True)
    blob = run("show", f"{fc}:{TEXT.relative_to(ROOT)}")
    if not (len(fc) == 40 and run("merge-base", "--is-ancestor", fc, "HEAD").returncode == 0 and blob.returncode == 0
            and __import__("hashlib").sha256(blob.stdout).hexdigest() == fz.get("sha256")):
        iss.append("freeze commit missing, not a full SHA ancestor of HEAD, or without the text")
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True, text=True)
    if st.returncode != 0 or st.stdout.strip():
        iss.append("tracked tree not clean")
    if OUT_FIT.exists():
        iss.append("output directory exists (one fit only)")
    return iss


def observed_fit():
    """The single observed fit (after the freeze): same fit() as the replicas, on W (main) and C (+-40, descriptive);
    threshold T* and the calibrated interval read from the frozen calibration and interval products."""
    iss = gate_issues()
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    _init()
    t_star = json.loads((OUT_CAL / "META.json").read_text())["T_star"]
    iv = json.loads((OUT_INT / "META.json").read_text())
    d = _G["d"]
    C, W, _, _ = A.samples(d)                                  # the observed tilt column y is used here, once
    res = {}
    for name, e in (("W_pm50_main", W), ("C_pm40_descriptive", C)):
        f = fit(e)
        f.update(interval=[f["delta"] - iv["q_hi"], f["delta"] - iv["q_lo"]])
        res[name] = f
    m = res["W_pm50_main"]
    res["verdict"] = "salto di fase rilevato" if m["T10"] > t_star else "non rilevato"
    res.update(T_star=t_star, interval_q=[iv["q_lo"], iv["q_hi"]], interval_min_coverage=iv["coverage_min"],
               power_at_T_star=json.loads((OUT_CAL / "META.json").read_text())["power"])
    OUT_FIT.mkdir(parents=True)
    (OUT_FIT / "RESULT.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


def calibrate(workers, n_rep=N_REP):
    t0 = time.time()
    with Pool(workers, initializer=_init) as pool:
        reps = pd.DataFrame([x for ch in pool.imap(_job, range(n_rep), chunksize=2) for x in ch])
    q95 = reps[reps.kind == "null"].groupby("scenario").T10.quantile(0.95)
    t_star = float(q95.max())
    summ = reps.groupby("scenario").agg(kind=("kind", "first"), delta_mean=("delta", "mean"), delta_sd=("delta", "std"),
                                        gamma16_mean=("gamma16", "mean"), T10_q95=("T10", lambda v: v.quantile(.95)),
                                        rejects_at_Tstar=("T10", lambda v: float((v > t_star).mean())),
                                        finite=("T10", lambda v: bool(np.isfinite(v).all()))).reset_index()
    power8 = float(summ.set_index("scenario").loc["D8", "rejects_at_Tstar"])
    meta = dict(seed=SEED, n_rep=n_rep, T_star=t_star, worst_null=str(q95.idxmax()), separable=bool(power8 >= 0.8),
                power={k: float(summ.set_index("scenario").loc[k, "rejects_at_Tstar"]) for k in ALTS},
                delta_sd_N0=float(summ.set_index("scenario").loc["N0", "delta_sd"]), seconds=time.time() - t0)
    tmp = OUT_CAL.parent / (OUT_CAL.name + ".tmp")
    tmp.mkdir(parents=True)
    reps.to_csv(tmp / "REPLICHE.csv.gz", index=False)
    summ.to_csv(tmp / "SCENARI.csv", index=False)
    (tmp / "META.json").write_text(json.dumps(meta, indent=1) + "\n")
    tmp.rename(OUT_CAL)
    print(summ.round(3).to_string(index=False))
    print(json.dumps(meta, indent=1))


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    _init()
    d, W = _G["d"], _G["W"]
    ok("observed tilt not loaded (column y dropped)", "y" not in W.columns)
    C, Wfull, _, cw = A.samples(d)
    for name in ("N0", "C1", "TO_p"):
        spec = {} if name == "N0" else A.SCENARIOS[name]
        mine = synth(W, dict(spec), np.random.default_rng(A.SEED + 2))
        # same truth as 3a only when beta_w = beta_b: compare under the 3a null truth by temporarily setting bw = 6
        bw, _G["bw"] = _G["bw"], A.BETA
        mine0 = synth(W, dict(spec), np.random.default_rng(A.SEED + 2))
        _G["bw"] = bw
        ref = A.replicate(d, C, Wfull, cw, _G["npar"], _G["anc"], spec, np.random.default_rng(A.SEED + 2))
        e50 = d.estimate(mine0)
        ok(f"generator = 3a replicate under the 3a truth ({name}, +-50 estimates within 1e-10)",
           all(abs(e50[k] - ref[f"{k}_50"]) < 1e-10 for k in A.KEYS), round(e50["C_w_minus_C_b"], 4))
        del mine
    nz = synth(W, {"delta": -5.0}, np.random.default_rng(0), noise=False)
    f5 = fit(nz)
    f0 = fit(synth(W, {}, np.random.default_rng(0), noise=False))
    ok("noise-free: a -5 deg step is recovered exactly and the null gives delta = 0", abs(f5["delta"] + 5) < 1e-8 and abs(f0["delta"]) < 1e-8,
       (round(f5["delta"], 6), round(f0["delta"], 6)))
    fn = fit(synth(W, {}, np.random.default_rng(1)))
    ok("nested models: T10 and T21 non-negative on a noisy null replica", fn["T10"] >= -1e-9 and fn["T21"] >= -1e-9, (round(fn["T10"], 3), round(fn["T21"], 3)))
    fl = synth(W, NULLS["FLw_p1"], np.random.default_rng(3))
    ok("3a-a distortion path runs and is finite", np.isfinite(fit(fl)["T10"]))
    ok("observed fit refused before the freeze", gate_issues() == ["protocol not frozen (text or receipt missing)"])
    t = time.time()
    rows = _job(0)
    per = time.time() - t
    ok("one replica of all scenarios finite", all(np.isfinite(r["T10"]) for r in rows), f"{len(rows)} scenarios, {per:.1f} s")
    print(f"cost: {per:.1f} s per replica -> {per * N_REP / 4 / 60:.1f} min with 4 workers for {N_REP} replicas")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--calibrate", action="store_true")
    g.add_argument("--interval", action="store_true")
    g.add_argument("--fit", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--reps", type=int, default=N_REP)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.fit:
        observed_fit()
    else:
        interval(a.workers, a.reps) if a.interval else calibrate(a.workers, a.reps)
