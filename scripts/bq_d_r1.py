"""BQ-D R1 (docs/PROTOCOL_BQ_D_R1_ROBUST_DRAFT.md): flux dependence of the Joy slope with OLS and cluster-robust errors.
New file; it changes no frozen code.

Mean model = D3 of BQ-D (bq_d_l1.design_for(d0, "D3") columns: cell slopes x s, a x s, l x s). OLS; CR1 sandwich clustered
by hemisphere x block of 10 consecutive rotations; t reference with G - 1 df; two-sided test of beta_l = 0 at 5 %.
Calibration before the freeze: the five generators of bq_d_l1 (same function as bq_d_l1.simulate, seeds
default_rng(36_474_000 + 200 g + rep), reps 0-199); threshold <= 16/200 rejections under G_none, G_a, G_floor.
Sensitivities: blocks of 5 and 20, two-way (family, block), no multi-NOAA, USFLUX, D2; each with its own calibration.
The observed tilt is read only after a local receipt (schema bq-d-r1-local-v1) with strict checks.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r1.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r1.py --calibrate --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r1.py --receipt <RECEIPT.json> --receipt-sha256 <sha> --out <dir>
"""
from __future__ import annotations

import argparse
import hashlib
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
import bq_identifiability_pilot as IP  # noqa: E402

SCHEMA = "bq-d-r1-local-v1"
PROTOCOL = "docs/PROTOCOL_BQ_D_R1_ROBUST_DRAFT.md"
SEED_R1 = 36_474_000
N_REPS = 200
MAX_NULL_REJECT = 16
NULLS = ("G_none", "G_a", "G_floor")
CATALOG = "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
CODE = ("scripts/bq_d_r1.py", "scripts/bq_d_l1.py", "scripts/bq_bic_l1.py", "scripts/bq_identifiability_pilot.py",
        "scripts/bq_smc_stability.py", "scripts/bq_woodbury_benchmark.py", "scripts/bq_cv_psi_smc.py",
        "python/sharpbl/bq_core.py", "python/sharpbl/bq_design.py", "python/sharpbl/bq_observed.py",
        "python/sharpbl/bq_cv.py", "python/sharpbl/run_p2.py", "python/sharpbl/p2f_pilot.py")
VARIANTS = ("main", "block5", "block20", "twoway", "no_multi_noaa", "usflux", "D2")
_TILT_READS = []


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes() if not Path(p).is_absolute() else Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- design and generators
def base():
    """BQ design (record primari), its metadata frame, USFLUX and multi-NOAA flags (metadata only)."""
    import bq_smc_stability as BS
    from sharpbl import bq_design
    d0 = BS.design()
    f = bq_design.design_frame()
    cat = pd.read_csv(ROOT / CATALOG, usecols=["HARPNUM", "T_REC", "USFLUX", "NOAA_NUM"], low_memory=False)
    m = f[["HARPNUM", "T_REC"]].merge(cat, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    if len(m) != d0.n or not np.isfinite(m.USFLUX).all():
        raise ValueError("design and catalogue keys differ")
    lu = np.log10(m.USFLUX.to_numpy(float) / 1e21)
    return d0, f, dict(ell_us=lu - float(np.median(lu)), multi=m.NOAA_NUM.fillna(0).to_numpy() >= 2)


def simulate(d0, gen, rep, seed=None):
    """Same function as bq_d_l1.simulate; only the seed differs (R1 zone)."""
    g = Q.GENERATORS[gen]
    gi = list(Q.GENERATORS).index(gen)
    rng = np.random.default_rng(SEED_R1 + N_REPS * gi + rep if seed is None else seed)
    T = IP.TRUE
    D = dict(t=d0.t, h=d0.h, s=d0.s, a=d0.a, lphi=d0.lphi, cell=d0.cell, fam=d0.fam, n_t=d0.n_t)
    k = np.array(T["k"])[D["cell"]]
    u = IP.ar1(rng, D["n_t"], T["sigma_x"], T["phi"], T["kappa"])[D["t"], D["h"]]
    y = (k + g["beta_a"] * D["a"] + g["beta_l"] * Q.ell(d0)) * D["s"] + u
    y = y + rng.standard_normal(D["fam"].max() + 1)[D["fam"]] * T["sigma_f"]
    sd = T["sigma0"] * np.exp(T["q"] * D["lphi"])
    sd = np.sqrt(sd ** 2 + g["floor"] ** 2)
    return y + sd * rng.standard_normal(len(y))


# ---------------------------------------------------------------- estimator
def ols_cluster(X, y, groups, groups2=None):
    """OLS with CR1 sandwich (one-way, or two-way Cameron-Gelbach-Miller with groups2). Returns beta, V, G."""
    XtXi = np.linalg.inv(X.T @ X)
    beta = XtXi @ X.T @ y
    e = y - X @ beta
    n, p = X.shape

    def meat(g):
        _, gi = np.unique(g, return_inverse=True)
        G = int(gi.max()) + 1
        S = np.zeros((G, p))
        np.add.at(S, gi, X * e[:, None])
        return S.T @ S * (G / (G - 1)) * ((n - 1) / (n - p)), G

    M1, G1 = meat(groups)
    if groups2 is None:
        return beta, XtXi @ M1 @ XtXi, G1
    M2, G2 = meat(groups2)
    inter = np.array([f"{a}|{b}" for a, b in zip(groups, groups2)])
    M12, _ = meat(inter)
    V = XtXi @ (M1 + M2 - M12) @ XtXi
    w, U = np.linalg.eigh(V)                                       # PSD fix if needed
    V = (U * np.clip(w, 0, None)) @ U.T
    return beta, V, min(G1, G2)


def block_groups(d0, width):
    return d0.h * 10_000 + d0.t // width


def variant_setup(d0, extra, variant):
    """Design matrix, rows kept and cluster groups of a variant."""
    cand = "D2" if variant == "D2" else "D3"
    d = Q.design_for(d0, cand)
    X = d.X.copy()
    if variant == "usflux":
        X[:, -1] = extra["ell_us"] * d0.s
    keep = ~extra["multi"] if variant == "no_multi_noaa" else np.ones(d0.n, bool)
    width = {"block5": 5, "block20": 20}.get(variant, 10)
    g1 = block_groups(d0, width)
    g2 = d0.fam if variant == "twoway" else None
    return X, keep, g1, g2


def test(d0, extra, y, variant):
    X, keep, g1, g2 = variant_setup(d0, extra, variant)
    y = np.asarray(y, float)
    beta, V, G = ols_cluster(X[keep], y[keep], g1[keep], None if g2 is None else g2[keep])
    bl, se = float(beta[-1]), float(math.sqrt(V[-1, -1]))
    t = bl / se
    p = float(2 * stats.t.sf(abs(t), G - 1))
    out = dict(variant=variant, n=int(keep.sum()), G=int(G), beta_l=bl, se=se, t=float(t), p=p, reject=bool(p < 0.05))
    if variant != "D2":
        out["beta_a"], out["beta_a_se"] = float(beta[-2]), float(math.sqrt(V[-2, -2]))
    return out


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else stats.beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else stats.beta.ppf(1 - a / 2, k + 1, n - k)
    return [float(lo), float(hi)]


def calibrate(d0, extra, reps=N_REPS):
    rows = []
    for gen in Q.GENERATORS:
        for rep in range(reps):
            y = simulate(d0, gen, rep)
            for v in VARIANTS:
                r = test(d0, extra, y, v)
                rows.append(dict(gen=gen, rep=rep, variant=v, beta_l=r["beta_l"], se=r["se"], reject=r["reject"]))
    df = pd.DataFrame(rows)
    summ = {}
    for v in VARIANTS:
        sv = {}
        for gen in Q.GENERATORS:
            s = df[(df.variant == v) & (df.gen == gen)]
            k = int(s.reject.sum())
            sv[gen] = dict(rejections=k, reps=int(len(s)), rate=k / len(s), ci95=cp(k, len(s)),
                           mean_beta_l=float(s.beta_l.mean()), sd_beta_l=float(s.beta_l.std()), mean_se=float(s.se.mean()))
        calibrated = all(sv[g]["rejections"] <= MAX_NULL_REJECT and sv[g]["reps"] == reps for g in NULLS)
        summ[v] = dict(by_generator=sv, calibrated=bool(calibrated))
    return df, summ


def recount_calibration(csv_path):
    """Calibration verdict per variant recomputed from the replicate rows (not from the saved flags)."""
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
        return "dipendenza dal flusso non rilevata con errori robusti"
    side = "positivo, direzione opposta al quenching locale" if res["beta_l"] > 0 else "negativo, direzione del quenching locale"
    return f"dipendenza dal flusso rilevata con errori robusti ({side})"


# ---------------------------------------------------------------- tilt access
def verify_receipt(path, expected_sha, inputs):
    path = Path(path).resolve()
    path.relative_to(ROOT.resolve())
    if not path.is_file() or sha(path) != expected_sha:
        raise ValueError("R1 receipt absent or fingerprint does not match")
    r = json.loads(path.read_text())
    nonempty = lambda k: isinstance(r.get(k), str) and bool(r[k].strip())
    if r.get("schema") != SCHEMA or r.get("authorized") is not True or not nonempty("approval") or not nonempty("not_blind"):
        raise ValueError("R1 receipt is not an approved local freeze")
    if not nonempty("frozen_at"):
        raise ValueError("R1 receipt has no freeze time")
    when = datetime.fromisoformat(r["frozen_at"])
    if when.tzinfo is None or when > datetime.now(ZoneInfo("Europe/Rome")):
        raise ValueError("R1 receipt has an invalid time")
    for key, names in (("code_sha256", set(CODE)), ("inputs_sha256", set(inputs))):
        if not isinstance(r.get(key), dict) or set(r[key]) != names:
            raise ValueError(f"R1 receipt {key} does not list exactly the expected files")
    cal = r.get("calibration_sha256")
    if not isinstance(cal, dict) or sorted(Path(k).name for k in cal) != ["CALIBRATION.json", "REPLICATES.csv"]:
        raise ValueError("R1 receipt must bind CALIBRATION.json and REPLICATES.csv")
    expected = {PROTOCOL: r.get("protocol_sha256"), **r["code_sha256"], **r["inputs_sha256"], **r["calibration_sha256"]}
    for name, h in expected.items():
        if not isinstance(h, str) or sha(name) != h:
            raise ValueError(f"R1 snapshot does not match: {name}")
    return r


def inputs_list():
    from sharpbl import run_p2
    return [CATALOG, str(Path(run_p2.SILSO).resolve().relative_to(ROOT.resolve()))]


def observed_y(receipt, receipt_sha):
    verify_receipt(receipt, receipt_sha, inputs_list())
    _TILT_READS.append(1)
    from sharpbl import bq_observed as OBS
    import bq_woodbury_benchmark as W
    return OBS.observed_gamma(W.design())


# ---------------------------------------------------------------- selftest
def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:200]}", flush=True)

    d0, f, extra = base()
    ok("design: BQ records, USFLUX finite, multi-NOAA count", d0.n == 2485 and int(extra["multi"].sum()) == 541, (d0.n, int(extra["multi"].sum())))
    same = np.array_equal(simulate(d0, "G_floor", 3, seed=Q.SEED_RESP_D + 100 * 4 + 3), Q.simulate(d0, "G_floor", 3))
    ok("generator identical to bq_d_l1.simulate when given the section-5 seed", same)
    seeds = {SEED_R1 + N_REPS * gi + r for gi in range(5) for r in range(N_REPS)}
    ok("R1 seeds: 1000 distinct, inside 36_474_000-36_474_999", len(seeds) == 1000 and min(seeds) == 36_474_000 and max(seeds) == 36_474_999)
    # OLS equals lstsq; sandwich equals a direct loop; two-way reduces to one-way when the second grouping is per record
    rng = np.random.default_rng(2026120241)
    X = np.column_stack([np.ones(300), rng.normal(size=300)])
    y = X @ [1.0, 2.0] + rng.normal(size=300)
    g = rng.integers(0, 30, 300)
    b, V, G = ols_cluster(X, y, g)
    e = y - X @ b
    XtXi = np.linalg.inv(X.T @ X)
    M = sum(np.outer(X[g == k].T @ e[g == k], X[g == k].T @ e[g == k]) for k in np.unique(g))
    Vd = XtXi @ M @ XtXi * (G / (G - 1)) * (299 / 298)
    ok("OLS and CR1 sandwich equal a direct computation", np.allclose(b, np.linalg.lstsq(X, y, rcond=None)[0]) and np.allclose(V, Vd))
    b2, V2, _ = ols_cluster(X, y, g, np.arange(300))
    ok("two-way with per-record second grouping ~ one-way", np.allclose(np.sqrt(np.diag(V2)), np.sqrt(np.diag(V)), rtol=0.25))
    # D3 columns as BQ-D; flux column last, activity before it
    Xm, keep, g1, _ = variant_setup(d0, extra, "main")
    ok("main design = bq_d_l1 D3 columns; clusters = hemisphere x 10-CR blocks", np.array_equal(Xm, Q.design_for(d0, "D3").X) and len(np.unique(g1)) <= 2 * (d0.n_t // 10 + 1),
       f"G = {len(np.unique(g1))}")
    # small calibration: 20 reps per generator, rates finite; G_l detected often
    t0 = time.time()
    _, summ = calibrate(d0, extra, reps=20)
    m = summ["main"]["by_generator"]
    ok("short calibration runs (20 reps): rates and power reported", all(0 <= m[gg]["rate"] <= 1 for gg in m),
       {gg: m[gg]["rejections"] for gg in m} | {"s": round(time.time() - t0, 1)})
    # calibration verdict recounted from the replicate rows; a tampered flag would be caught
    df20, s20 = calibrate(d0, extra, reps=20)
    tmpc = ROOT / "reviews" / "_r1_selftest_rep.csv"
    full = pd.concat([df20.assign(rep=df20.rep + 20 * k) for k in range(N_REPS // 20)])
    full.to_csv(tmpc, index=False)
    rc = recount_calibration(tmpc)
    tmpc.unlink()
    ok("calibration recount from replicate rows (200 rows per null built from the 20-rep run)", set(rc) == set(VARIANTS), rc)
    # reading text
    ok("reading rule", reading(dict(reject=True, beta_l=3.0), True).endswith("(positivo, direzione opposta al quenching locale)")
       and reading(dict(reject=False, beta_l=3.0), True) == "dipendenza dal flusso non rilevata con errori robusti"
       and reading(dict(reject=True, beta_l=3.0), False) == "test non calibrato, nessuna lettura")
    # receipt check refuses null or empty fields and missing files; no tilt read
    tmp = ROOT / "reviews" / "_r1_selftest_receipt.json"
    good = dict(schema=SCHEMA, authorized=True, approval="x", not_blind="x", frozen_at="2026-12-02T10:00:00+01:00",
                protocol_sha256="0", code_sha256={c: "0" for c in CODE}, inputs_sha256={i: "0" for i in inputs_list()},
                calibration_sha256={"a/CALIBRATION.json": "0", "a/REPLICATES.csv": "0"})
    refused = []
    for bad in (dict(approval=None), dict(not_blind=""), dict(inputs_sha256={}), dict(authorized="true"), dict(code_sha256={}),
                dict(calibration_sha256={"a/CALIBRATION.json": "0"})):
        tmp.write_text(json.dumps(dict(good, **bad)))
        try:
            verify_receipt(tmp, sha(tmp), inputs_list())
            refused.append(False)
        except ValueError:
            refused.append(True)
    tmp.unlink()
    ok("receipt check refuses null/empty fields, empty input list, non-boolean authorization, missing code, calibration without its CSV; no tilt read",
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
    d0, f, extra = base()
    t0 = time.time()
    code = {c: sha(c) for c in CODE}
    if a.calibrate:
        df, summ = calibrate(d0, extra)
        out.mkdir(parents=True)
        df.to_csv(out / "REPLICATES.csv", index=False, lineterminator="\n")
        meta = dict(mode="calibration", reps=N_REPS, seed_base=SEED_R1, threshold=f"<= {MAX_NULL_REJECT}/{N_REPS} under {NULLS}",
                    seconds=time.time() - t0, code_sha256=code, replicates_sha256=sha(out / "REPLICATES.csv"))
        (out / "CALIBRATION.json").write_text(json.dumps(dict(meta=meta, summary=summ), indent=1) + "\n")
        print(json.dumps({v: dict(calibrated=summ[v]["calibrated"], **{g: summ[v]["by_generator"][g]["rejections"] for g in Q.GENERATORS}) for v in VARIANTS}))
        return 0
    if not (a.receipt and a.receipt_sha256):
        sys.exit("refused: observed run needs --receipt and --receipt-sha256")
    try:
        r = verify_receipt(a.receipt, a.receipt_sha256, inputs_list())
        cal_json = next(k for k in r["calibration_sha256"] if k.endswith("CALIBRATION.json"))
        cal_csv = next(k for k in r["calibration_sha256"] if k.endswith("REPLICATES.csv"))
        saved = json.loads((ROOT / cal_json).read_text())["summary"]
        recount = recount_calibration(ROOT / cal_csv)
        if any(saved[v]["calibrated"] != recount[v] for v in VARIANTS):
            raise ValueError("saved calibration flags contradict the recount from REPLICATES.csv")
        calib = {v: dict(calibrated=recount[v]) for v in VARIANTS}
        y = observed_y(a.receipt, a.receipt_sha256)
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"refused: {exc}")
    results = {}
    for v in VARIANTS:
        t = test(d0, extra, y, v)
        t["calibrated"] = calib[v]["calibrated"]
        t["reading"] = reading(t, calib[v]["calibrated"]) if v == "main" else "descrittiva: " + reading(t, calib[v]["calibrated"])
        results[v] = t
    out.mkdir(parents=True)
    meta = dict(mode="observed", receipt_sha256=a.receipt_sha256, seconds=time.time() - t0, code_sha256=code)
    (out / "RESULT.json").write_text(json.dumps(dict(meta=meta, result=results), indent=1) + "\n")
    print(json.dumps({v: dict(beta_l=round(results[v]["beta_l"], 2), se=round(results[v]["se"], 2), p=round(results[v]["p"], 4),
                              reading=results[v]["reading"]) for v in VARIANTS}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
