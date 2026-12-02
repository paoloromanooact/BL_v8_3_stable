"""BQ-D R2 (docs/PROTOCOL_BQ_D_R2_PHASE_DRAFT.md): flux dependence of the Joy slope at fixed emergence phase.
New file; reuses the R1 machinery (scripts/bq_d_r1.py: OLS, CR1 sandwich by hemisphere x 10-CR blocks, generators).

Phase from P1 metadata: f = USFLUX(primary) / USFLUX(control, max within 60 deg); classes: emerging (primary before the
control and f < 0.8), near the maximum (f >= 0.8, reference), after the maximum (primary after the control and f < 0.8).
Main: D3 columns + 1[emerging] s + 1[after] s; test beta_l = 0 (two-sided, 5 %). Sensitivities: f s instead of the
classes; classes + f s. Calibration: section-5 generators, seeds default_rng(36_495_000 + 200 g + rep), reps 0-199,
threshold <= 16/200 under G_none, G_a, G_floor; verdict recounted from the replicate CSV at reading time.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r2.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r2.py --calibrate --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r2.py --receipt <RECEIPT.json> --receipt-sha256 <sha> --out <dir>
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
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_d_l1 as Q  # noqa: E402
import bq_d_r1 as R1  # noqa: E402

SCHEMA = "bq-d-r2-local-v1"
PROTOCOL = "docs/PROTOCOL_BQ_D_R2_PHASE_DRAFT.md"
SEED_R2 = 36_495_000          # rev 1 calibration (CR1 t-test), failed under G_a
SEED_R2B = 36_496_000         # rev 2 calibration (wild cluster bootstrap)
B_BOOT = 999
SEED_BOOT_OBS = 36_496_999
N_REPS, MAX_NULL_REJECT, NULLS = R1.N_REPS, R1.MAX_NULL_REJECT, R1.NULLS
CODE = R1.CODE + ("scripts/bq_d_r2.py",)
VARIANTS = ("main", "f_continuous", "classes_plus_f", "r1_model")
_TILT_READS = []


def phase(f_design):
    """Phase arrays in the design order (metadata only)."""
    c = pd.read_csv(ROOT / R1.CATALOG, usecols=["HARPNUM", "T_REC", "role", "USFLUX"], low_memory=False)
    c["t"] = pd.to_datetime(c["T_REC"].str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
    p = f_design[["HARPNUM", "T_REC"]].merge(c[["HARPNUM", "T_REC", "USFLUX", "t"]], on=["HARPNUM", "T_REC"], how="left",
                                            validate="one_to_one")
    ctrl = c[c.role != "primary"][["HARPNUM", "USFLUX", "t"]].rename(columns={"USFLUX": "U_ctrl", "t": "t_ctrl"})
    m = p.merge(ctrl, on="HARPNUM", how="left", validate="many_to_one")
    if len(m) != len(f_design) or not np.isfinite(m.U_ctrl).all():
        raise ValueError("every primary record needs its control record")
    f = (m.USFLUX / m.U_ctrl).to_numpy(float)
    before = (m.t_ctrl > m.t).to_numpy()
    emerging = before & (f < 0.8)
    after = ~before & (f < 0.8)
    return dict(f=f, emerging=emerging, after=after, near=f >= 0.8)


def design(d0, ph, variant):
    """Matrix and index of the flux column."""
    X = Q.design_for(d0, "D3").X.copy()
    j = X.shape[1] - 1                                         # l x s
    extra = []
    if variant == "r1_model":
        return X, j
    if variant in ("main", "classes_plus_f"):
        extra += [ph["emerging"] * d0.s, ph["after"] * d0.s]
    if variant in ("f_continuous", "classes_plus_f"):
        extra += [ph["f"] * d0.s]
    return np.column_stack([X] + extra), j


def wcb_p(X, y, groups, j, B, rng):
    """Wild cluster restricted bootstrap-t (Rademacher weights per cluster, null beta_j = 0 imposed), CR1 t statistic.
    Returns the observed t and the symmetric bootstrap p-value."""
    n, p = X.shape
    _, gi = np.unique(groups, return_inverse=True)
    G = int(gi.max()) + 1
    C = np.zeros((G, n))
    C[gi, np.arange(n)] = 1.0
    XtXi = np.linalg.inv(X.T @ X)
    P = XtXi @ X.T
    u = X @ XtXi[j]                                            # beta_j = u' y; score of cluster g: sum_i u_i e_i
    k = (G / (G - 1)) * ((n - 1) / (n - p))

    def tstat(Y):
        Bm = P @ Y
        E = Y - X @ Bm
        S = C @ (u[:, None] * E)
        return Bm[j] / np.sqrt(k * (S ** 2).sum(axis=0))

    t_obs = float(tstat(y[:, None])[0])
    Xr = np.delete(X, j, axis=1)
    br = np.linalg.lstsq(Xr, y, rcond=None)[0]
    fit, er = Xr @ br, y - Xr @ br
    W = rng.choice([-1.0, 1.0], size=(G, B))[gi]
    t_b = tstat(fit[:, None] + er[:, None] * W)
    return t_obs, float(np.mean(np.abs(t_b) >= abs(t_obs)))


def test(d0, ph, y, variant, boot_seed=SEED_BOOT_OBS):
    X, j = design(d0, ph, variant)
    y = np.asarray(y, float)
    g = R1.block_groups(d0, 10)
    beta, V, G = R1.ols_cluster(X, y, g)
    bl, se = float(beta[j]), float(math.sqrt(V[j, j]))
    t = bl / se
    p_t = float(2 * stats.t.sf(abs(t), G - 1))
    _, p = wcb_p(X, y, g, j, B_BOOT, np.random.default_rng(boot_seed))
    out = dict(variant=variant, n=int(d0.n), G=int(G), beta_l=bl, se=se, t=float(t), p=p, p_t_cr1=p_t, reject=bool(p < 0.05),
               beta_a=float(beta[j - 1]), beta_a_se=float(math.sqrt(V[j - 1, j - 1])))
    names = (["emerging", "after"] if variant in ("main", "classes_plus_f") else []) + (["f"] if variant in ("f_continuous", "classes_plus_f") else [])
    out["phase"] = {nm: dict(coef=float(beta[j + 1 + k]), se=float(math.sqrt(V[j + 1 + k, j + 1 + k]))) for k, nm in enumerate(names)}
    return out


def calibrate(d0, ph, reps=N_REPS):
    rows = []
    for gi, gen in enumerate(Q.GENERATORS):
        for rep in range(reps):
            seed = SEED_R2B + N_REPS * gi + rep
            y = R1.simulate(d0, gen, rep, seed=seed)
            for v in VARIANTS:
                r = test(d0, ph, y, v, boot_seed=(seed, 1))
                rows.append(dict(gen=gen, rep=rep, variant=v, beta_l=r["beta_l"], se=r["se"], p=r["p"], p_t_cr1=r["p_t_cr1"], reject=r["reject"]))
    df = pd.DataFrame(rows)
    summ = {}
    for v in VARIANTS:
        sv = {}
        for gen in Q.GENERATORS:
            s = df[(df.variant == v) & (df.gen == gen)]
            k = int(s.reject.sum())
            sv[gen] = dict(rejections=k, reps=int(len(s)), rate=k / len(s), ci95=R1.cp(k, len(s)), mean_beta_l=float(s.beta_l.mean()))
        summ[v] = dict(by_generator=sv, calibrated=bool(all(sv[g]["rejections"] <= MAX_NULL_REJECT and sv[g]["reps"] == reps for g in NULLS)))
    return df, summ


def recount_calibration(csv_path):
    df = pd.read_csv(csv_path)
    out = {}
    for v in VARIANTS:
        ok = True
        for g in NULLS:
            s = df[(df.variant == v) & (df.gen == g)]
            if sorted(s.rep.tolist()) != list(range(N_REPS)):
                raise ValueError(f"calibration replicates incomplete for {v}, {g}")
            ok &= int(s.reject.astype(bool).sum()) <= MAX_NULL_REJECT
        out[v] = bool(ok)
    return out


def reading(res, calibrated):
    if not calibrated:
        return "test non calibrato, nessuna lettura"
    if not res["reject"]:
        return "dipendenza dal flusso non rilevata a parità di fase"
    side = "positivo, direzione opposta al quenching locale" if res["beta_l"] > 0 else "negativo, direzione del quenching locale"
    return f"dipendenza dal flusso rilevata a parità di fase, errori robusti ({side})"


def verify_receipt(path, expected_sha):
    path = Path(path).resolve()
    path.relative_to(ROOT.resolve())
    if not path.is_file() or R1.sha(path) != expected_sha:
        raise ValueError("R2 receipt absent or fingerprint does not match")
    r = json.loads(path.read_text())
    nonempty = lambda k: isinstance(r.get(k), str) and bool(r[k].strip())
    if r.get("schema") != SCHEMA or r.get("authorized") is not True or not all(nonempty(k) for k in ("approval", "not_blind", "frozen_at")):
        raise ValueError("R2 receipt is not an approved local freeze")
    when = datetime.fromisoformat(r["frozen_at"])
    if when.tzinfo is None or when > datetime.now(ZoneInfo("Europe/Rome")):
        raise ValueError("R2 receipt has an invalid time")
    for key, names in (("code_sha256", set(CODE)), ("inputs_sha256", set(R1.inputs_list()))):
        if not isinstance(r.get(key), dict) or set(r[key]) != names:
            raise ValueError(f"R2 receipt {key} does not list exactly the expected files")
    cal = r.get("calibration_sha256")
    if not isinstance(cal, dict) or sorted(Path(k).name for k in cal) != ["CALIBRATION.json", "REPLICATES.csv"]:
        raise ValueError("R2 receipt must bind CALIBRATION.json and REPLICATES.csv")
    for name, h in {PROTOCOL: r.get("protocol_sha256"), **r["code_sha256"], **r["inputs_sha256"], **cal}.items():
        if not isinstance(h, str) or R1.sha(name) != h:
            raise ValueError(f"R2 snapshot does not match: {name}")
    return r


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:200]}", flush=True)

    d0, f, extra = R1.base()
    ph = phase(f)
    cnt = (int(ph["emerging"].sum()), int(ph["near"].sum()), int(ph["after"].sum()))
    ok("phase classes from metadata: emerging / near the maximum / after, a partition of the 2485 records",
       sum(cnt) == d0.n and not (ph["emerging"] & ph["after"]).any() and not (ph["near"] & (ph["emerging"] | ph["after"])).any(), cnt)
    X, j = design(d0, ph, "main")
    ok("main design = D3 columns + two phase columns; flux column index", X.shape[1] == Q.design_for(d0, "D3").m + 2
       and np.array_equal(X[:, j], Q.design_for(d0, "D3").X[:, -1]))
    seeds = {SEED_R2B + N_REPS * gi + r for gi in range(5) for r in range(N_REPS)}
    ok("R2 rev 2 seeds: 1000 distinct in 36_496_000-36_496_999, disjoint from R1 and from the failed rev 1",
       len(seeds) == 1000 and min(seeds) == 36_496_000 and max(seeds) == 36_496_999 and SEED_BOOT_OBS == 36_496_999)
    Xw = np.column_stack([np.ones(400), rng0 := np.random.default_rng(7).normal(size=400)])
    gw = np.repeat(np.arange(20), 20)
    pv = [wcb_p(Xw, np.random.default_rng(100 + i).normal(size=400) + np.repeat(np.random.default_rng(200 + i).normal(size=20), 20), gw, 1, 199,
                np.random.default_rng(300 + i))[1] for i in range(200)]
    ok("wild cluster bootstrap: size near 5 % with 20 clusters and cluster noise (null true)", 0.01 <= np.mean(np.array(pv) < 0.05) <= 0.10,
       round(float(np.mean(np.array(pv) < 0.05)), 3))
    rng = np.random.default_rng(2026120251)
    y = (np.array([23.0, 25.0, 21.0, 22.0])[d0.cell] + 6.0 * Q.ell(d0) - 4.0 * ph["emerging"]) * d0.s + rng.normal(0, 12, d0.n)
    r = test(d0, ph, y, "main")
    ok("known flux (+6) and emerging-phase (-4) effects recovered within 3 SE",
       abs(r["beta_l"] - 6) < 3 * r["se"] and abs(r["phase"]["emerging"]["coef"] + 4) < 3 * r["phase"]["emerging"]["se"],
       f"beta_l {r['beta_l']:.2f}±{r['se']:.2f}; emerging {r['phase']['emerging']['coef']:.2f}±{r['phase']['emerging']['se']:.2f}")
    t0 = time.time()
    df, s20 = calibrate(d0, ph, reps=20)
    ok("short calibration (20 reps) runs", set(s20) == set(VARIANTS), {g: s20["main"]["by_generator"][g]["rejections"] for g in Q.GENERATORS} | {"s": round(time.time() - t0, 1)})
    full = pd.concat([df.assign(rep=df.rep + 20 * k) for k in range(N_REPS // 20)])
    tmpc = ROOT / "reviews" / "_r2_selftest_rep.csv"
    full.to_csv(tmpc, index=False)
    rc = recount_calibration(tmpc)
    tmpc.unlink()
    ok("calibration recount from the replicate rows", set(rc) == set(VARIANTS))
    ok("reading rule", reading(dict(reject=False, beta_l=1.0), True) == "dipendenza dal flusso non rilevata a parità di fase"
       and reading(dict(reject=True, beta_l=1.0), False) == "test non calibrato, nessuna lettura")
    tmp = ROOT / "reviews" / "_r2_selftest_receipt.json"
    good = dict(schema=SCHEMA, authorized=True, approval="x", not_blind="x", frozen_at="2026-12-02T10:00:00+01:00", protocol_sha256="0",
                code_sha256={c: "0" for c in CODE}, inputs_sha256={i: "0" for i in R1.inputs_list()},
                calibration_sha256={"a/CALIBRATION.json": "0", "a/REPLICATES.csv": "0"})
    refused = []
    for bad in (dict(approval=None), dict(not_blind=""), dict(inputs_sha256={}), dict(authorized="true"),
                dict(code_sha256={c: "0" for c in R1.CODE}), dict(calibration_sha256={"a/CALIBRATION.json": "0"})):
        tmp.write_text(json.dumps(dict(good, **bad)))
        try:
            verify_receipt(tmp, R1.sha(tmp))
            refused.append(False)
        except ValueError:
            refused.append(True)
    tmp.unlink()
    ok("receipt check refuses null/empty fields, wrong lists (code without bq_d_r2.py), calibration without CSV; no tilt read",
       all(refused) and not _TILT_READS, refused)
    print(f"selftest: {sum(res)}/{len(res)}")
    return 0 if all(res) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--receipt")
    ap.add_argument("--receipt-sha256")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.out:
        ap.error("--out required")
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    d0, f, extra = R1.base()
    ph = phase(f)
    t0 = time.time()
    code = {c: R1.sha(c) for c in CODE}
    if a.calibrate:
        df, summ = calibrate(d0, ph)
        out.mkdir(parents=True)
        df.to_csv(out / "REPLICATES.csv", index=False, lineterminator="\n")
        meta = dict(mode="calibration", reps=N_REPS, seed_base=SEED_R2B, bootstrap=B_BOOT, seconds=time.time() - t0, code_sha256=code,
                    replicates_sha256=R1.sha(out / "REPLICATES.csv"))
        (out / "CALIBRATION.json").write_text(json.dumps(dict(meta=meta, summary=summ), indent=1) + "\n")
        print(json.dumps({v: dict(calibrated=summ[v]["calibrated"], **{g: summ[v]["by_generator"][g]["rejections"] for g in Q.GENERATORS}) for v in VARIANTS}))
        return 0
    if not (a.receipt and a.receipt_sha256):
        sys.exit("refused: observed run needs --receipt and --receipt-sha256")
    try:
        r = verify_receipt(a.receipt, a.receipt_sha256)
        cal_json = next(k for k in r["calibration_sha256"] if k.endswith("CALIBRATION.json"))
        cal_csv = next(k for k in r["calibration_sha256"] if k.endswith("REPLICATES.csv"))
        saved = json.loads((ROOT / cal_json).read_text())["summary"]
        rc = recount_calibration(ROOT / cal_csv)
        if any(saved[v]["calibrated"] != rc[v] for v in VARIANTS):
            raise ValueError("saved calibration flags contradict the recount")
        _TILT_READS.append(1)
        from sharpbl import bq_observed as OBS
        import bq_woodbury_benchmark as W
        y = OBS.observed_gamma(W.design())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"refused: {exc}")
    results = {}
    for v in VARIANTS:
        t = test(d0, ph, y, v)
        t["calibrated"] = rc[v]
        t["reading"] = reading(t, rc[v]) if v == "main" else "descrittiva: " + reading(t, rc[v])
        results[v] = t
    out.mkdir(parents=True)
    meta = dict(mode="observed", receipt_sha256=a.receipt_sha256, seconds=time.time() - t0, code_sha256=code,
                phase_counts=dict(emerging=int(ph["emerging"].sum()), near=int(ph["near"].sum()), after=int(ph["after"].sum())))
    (out / "RESULT.json").write_text(json.dumps(dict(meta=meta, result=results), indent=1) + "\n")
    print(json.dumps({v: dict(beta_l=round(results[v]["beta_l"], 2), se=round(results[v]["se"], 2), p=round(results[v]["p"], 4),
                              reading=results[v]["reading"]) for v in VARIANTS}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
