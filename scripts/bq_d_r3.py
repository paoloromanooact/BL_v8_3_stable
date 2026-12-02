"""BQ-D R3 (docs/PROTOCOL_BQ_D_R3_RECORD_DRAFT.md): the flux dependence on the record at the observed flux maximum.
New file; it changes no frozen code. Reuses bq_d_a4 (frames), bq_d_r1 (OLS, CR1, generators), bq_d_r2 (wild bootstrap).

R3a (descriptive, control records of the 1937 common HARPs): OLS + wild cluster bootstrap for D3 and D2 with l from the
P1 flux and from USFLUX; L1 D2 with 100 starts (the 20 of BQ-D + 80 from default_rng(36_497_500)).
R3b (paired): HARPs valid in both roles, no multi-NOAA, control record within |LON_FWT| <= 40 deg (main; 30 and 50 deg
sensitivities). Stacked fit: D3 columns for every row + the same columns times 1[control]; the coefficient of
1[control] l s is the difference of the flux coefficients (control - primary). Bootstrap clusters: hemisphere x 10-CR
block of the primary record, for both rows of a HARP. Calibration: section-5 generators on the stacked design with shared
latents (rotation, hemisphere) and a shared family per HARP; seeds default_rng(36_497_600 + 200 g + rep), reps 0-199;
threshold <= 16/200 rejections under every generator (all are nulls for the difference); power under G_diff (primary
+8, control 0).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r3.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r3.py --calibrate --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r3.py --receipt <RECEIPT.json> --receipt-sha256 <sha> --out <dir>
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_d_a4 as A4  # noqa: E402
import bq_d_l1 as Q  # noqa: E402
import bq_d_r1 as R1  # noqa: E402
import bq_d_r2 as R2  # noqa: E402

SCHEMA = "bq-d-r3-local-v1"
PROTOCOL = "docs/PROTOCOL_BQ_D_R3_RECORD_DRAFT.md"
SEED_STARTS_EXTRA = 36_497_500
SEED_R3 = 36_497_600
SEED_BOOT_OBS = 36_498_900          # observed bootstrap (and +1 for R3a): outside the replicate seeds
N_REPS, MAX_REJECT = 200, 16
LON_MAIN, LON_SENS = 40.0, (30.0, 50.0)
GENS = tuple(Q.GENERATORS) + ("G_diff",)
CODE = tuple(sorted(set(R2.CODE + A4.CODE + ("scripts/bq_d_r3.py",))))
_TILT_READS = []


# ---------------------------------------------------------------- data (metadata only)
def pairs():
    """Common HARPs (no multi-NOAA) with their primary and control records, aligned by HARPNUM."""
    prim, ctrl = A4.frame("primary"), A4.frame("control")
    both, _ = A4.common_harps(prim, ctrl)
    p = prim[prim.HARPNUM.isin(both)].sort_values("HARPNUM").reset_index(drop=True)
    c = ctrl[ctrl.HARPNUM.isin(both)].sort_values("HARPNUM").reset_index(drop=True)
    assert (p.HARPNUM.values == c.HARPNUM.values).all()
    return p, c


def stacked(p, c, lon_max):
    """Stacked design for the HARPs whose control record is within lon_max of the central meridian."""
    keep = (c.LON_FWT.abs() <= lon_max).to_numpy()
    p, c = p[keep].reset_index(drop=True), c[keep].reset_index(drop=True)
    cr0 = int(min(p.CR.min(), c.CR.min()))
    n = len(p)
    rows = []
    for role, f in ((0, p), (1, c)):
        rows.append(dict(role=np.full(n, role), t=f.CR.to_numpy() - cr0, h=(f.hemisphere == "S").to_numpy().astype(int),
                         s=f.sinlat.to_numpy(), a=f.A_monthly.to_numpy() - 1.0, lphi=np.log10(f.phi.to_numpy() / 1e21),
                         cell=(f.cyc.to_numpy() == 25).astype(int) * 2 + (f.hemisphere == "S").to_numpy().astype(int),
                         harp=f.HARPNUM.to_numpy()))
    D = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    _, fam = np.unique(D["harp"], return_inverse=True)           # one family per HARP: the two records share it
    D["fam"] = fam
    D["n_t"] = int(D["t"].max()) + 1
    tb = np.tile((p.CR.to_numpy() - cr0) // 10 * 10_000 + (p.hemisphere == "S").to_numpy().astype(int), 2)
    D["cluster"] = tb                                             # primary's hemisphere x 10-CR block for both rows
    ell = D["lphi"] - float(np.median(D["lphi"]))
    base = [np.where(D["cell"] == k, D["s"], 0.0) for k in range(4)] + [D["a"] * D["s"], ell * D["s"]]
    X = np.column_stack(base + [b * D["role"] for b in base])
    return SimpleNamespace(X=X, j_diff=X.shape[1] - 1, j_prim=5, n_pairs=n, keys=(p, c), **D)


def simulate_stacked(S, gen, rep, seed):
    """Section-5 generator on the stacked design (shared rotation x hemisphere latents and HARP family effects)."""
    d = SimpleNamespace(t=S.t, h=S.h, s=S.s, a=S.a, lphi=S.lphi, cell=S.cell, fam=S.fam, n_t=S.n_t)
    if gen == "G_diff":
        y = R1.simulate(d, "G_none", rep, seed=seed)
        ell = S.lphi - float(np.median(S.lphi))
        return y + 8.0 * ell * S.s * (S.role == 0)
    return R1.simulate(d, gen, rep, seed=seed)


def test_diff(S, y, boot_seed):
    beta, V, G = R1.ols_cluster(S.X, y, S.cluster)
    j = S.j_diff
    t_obs, p = R2.wcb_p(S.X, y, S.cluster, j, R2.B_BOOT, np.random.default_rng(boot_seed))
    bp, bd = float(beta[S.j_prim]), float(beta[j])
    sp = float(math.sqrt(V[S.j_prim, S.j_prim]))
    c = np.zeros(len(beta)); c[S.j_prim] = c[j] = 1.0
    return dict(n_pairs=int(S.n_pairs), G=int(G), beta_l_primary=bp, beta_l_primary_se=sp, beta_l_control=bp + bd,
                beta_l_control_se=float(math.sqrt(c @ V @ c)), diff=bd, diff_se=float(math.sqrt(V[j, j])), t=float(t_obs),
                p=p, reject=bool(p < 0.05))


def calibrate(S, reps=N_REPS):
    rows = []
    for gi, gen in enumerate(GENS):
        for rep in range(reps):
            seed = SEED_R3 + N_REPS * gi + rep
            r = test_diff(S, simulate_stacked(S, gen, rep, seed), (seed, 1))
            rows.append(dict(gen=gen, rep=rep, diff=r["diff"], p=r["p"], reject=r["reject"]))
    df = pd.DataFrame(rows)
    summ = {g: dict(rejections=int(df[df.gen == g].reject.sum()), reps=int((df.gen == g).sum())) for g in GENS}
    return df, dict(by_generator=summ, calibrated=bool(all(summ[g]["rejections"] <= MAX_REJECT for g in GENS if g != "G_diff")))


def recount(csv_path):
    df = pd.read_csv(csv_path)
    if not np.isfinite(df.p).all() or not ((df.p < 0.05) == df.reject.astype(bool)).all():
        raise ValueError("calibration p-values not finite or flags inconsistent with p < 0.05")
    for g in GENS:
        if sorted(df[df.gen == g].rep.tolist()) != list(range(N_REPS)):
            raise ValueError(f"calibration incomplete for {g}")
    return bool(all(int((df[df.gen == g].p < 0.05).sum()) <= MAX_REJECT for g in GENS if g != "G_diff"))


# ---------------------------------------------------------------- R3a (descriptive)
def starts100():
    st = Q.starts_for(False)
    import bq_cv_psi_smc as DV
    import bq_bic_l1 as L1
    rng = np.random.default_rng(SEED_STARTS_EXTRA)
    x0 = DV.x_start("L1", False)
    extra = [np.clip(x0 + rng.normal(0.0, 0.5, len(x0)), [b[0] + 0.05 for b in L1.BOUNDS], [b[1] - 0.05 for b in L1.BOUNDS]) for _ in range(80)]
    return st + extra


def fit_l1_multistart(d0, y, lcol=None):
    from scipy.linalg import cho_solve
    import bq_bic_l1 as L1
    d = Q.design_for(d0, "D2")
    if lcol is not None:
        d.X[:, -1] = lcol * d0.s
    ev = Q.evaluate_factory(d, np.asarray(y, float), False)
    res = [Q._minimize(lambda z: -ev(z)[0], s, list(L1.BOUNDS)) for s in starts100()]
    lls = np.array([-r.fun if r is not None and np.isfinite(r.fun) else -np.inf for r in res])
    ok = np.array([r is not None and bool(r.success) and bool(np.isfinite(r.fun)) for r in res])
    if not np.isfinite(lls).any():                              # every start failed or ended non-finite (Codex review)
        nan = float("nan")
        return dict(starts=len(res), successful=int(ok.sum()), within_tol=0, optimum_confirmed=False, loglik=nan,
                    beta_l=nan, beta_l_se=nan)
    b = int(np.argmax(lls))
    ll, coef, sy, _ = ev(res[b].x)
    se = np.sqrt(np.diag(cho_solve(sy["cs"], np.eye(d.m))))
    near = int(np.sum(ok & (lls >= lls[b] - Q.TOL_SAME)))
    return dict(starts=len(res), successful=int(ok.sum()), within_tol=near, optimum_confirmed=bool(near >= 2 and res[b].success),
                loglik=float(ll), beta_l=float(coef[-1]), beta_l_se=float(se[-1]))


def r3a(c, yc):
    """Control records of the 1937 common HARPs: robust OLS + bootstrap (D3, D2; P1 flux and USFLUX) and L1 D2 with 100 starts."""
    d0 = A4.design_of(c)
    lu = np.log10(c.USFLUX.to_numpy(float) / 1e21)
    lu = lu - float(np.median(lu))
    g = R1.block_groups(d0, 10)
    out = {}
    for cand in ("D3", "D2"):
        for meas in ("P1", "USFLUX"):
            X = Q.design_for(d0, cand).X.copy()
            if meas == "USFLUX":
                X[:, -1] = lu * d0.s
            beta, V, G = R1.ols_cluster(X, yc, g)
            _, p = R2.wcb_p(X, yc, g, X.shape[1] - 1, R2.B_BOOT, np.random.default_rng(SEED_BOOT_OBS + 1))
            out[f"OLS_{cand}_{meas}"] = dict(beta_l=float(beta[-1]), se=float(math.sqrt(V[-1, -1])), p_boot=p, G=int(G))
    out["L1_D2_P1_100starts"] = fit_l1_multistart(d0, yc)
    out["L1_D2_USFLUX_100starts"] = fit_l1_multistart(d0, yc, lcol=lu)
    return out


# ---------------------------------------------------------------- receipt
def verify_receipt(path, expected_sha):
    path = Path(path).resolve()
    path.relative_to(ROOT.resolve())
    if not path.is_file() or R1.sha(path) != expected_sha:
        raise ValueError("R3 receipt absent or fingerprint does not match")
    r = json.loads(path.read_text())
    nonempty = lambda k: isinstance(r.get(k), str) and bool(r[k].strip())
    if r.get("schema") != SCHEMA or r.get("authorized") is not True or not all(nonempty(k) for k in ("approval", "not_blind", "frozen_at")):
        raise ValueError("R3 receipt is not an approved local freeze")
    when = datetime.fromisoformat(r["frozen_at"])
    if when.tzinfo is None or when > datetime.now(ZoneInfo("Europe/Rome")):
        raise ValueError("R3 receipt has an invalid time")
    for key, names in (("code_sha256", set(CODE)), ("inputs_sha256", set(R1.inputs_list()))):
        if not isinstance(r.get(key), dict) or set(r[key]) != names:
            raise ValueError(f"R3 receipt {key} does not list exactly the expected files")
    cal = r.get("calibration_sha256")
    if not isinstance(cal, dict) or sorted(Path(k).name for k in cal) != ["CALIBRATION.json", "REPLICATES.csv"]:
        raise ValueError("R3 receipt must bind CALIBRATION.json and REPLICATES.csv")
    for name, h in {PROTOCOL: r.get("protocol_sha256"), **r["code_sha256"], **r["inputs_sha256"], **cal}.items():
        if not isinstance(h, str) or R1.sha(name) != h:
            raise ValueError(f"R3 snapshot does not match: {name}")
    return r


def observed_gamma_both(p, c, receipt, receipt_sha):
    """Tilts of the primary and control records, through the A4 tilt reader, only after the R3 receipt."""
    verify_receipt(receipt, receipt_sha)
    _TILT_READS.append(1)
    import pandas as _pd
    cat = _pd.read_csv(A4.CATALOG, usecols=["HARPNUM", "T_REC", "lat_mean_deg", "sintilt"], low_memory=False)
    cat["gamma"] = np.sign(cat["lat_mean_deg"]) * np.degrees(np.arcsin(np.clip(cat["sintilt"], -1, 1)))
    get = lambda f: f[["HARPNUM", "T_REC"]].merge(cat[["HARPNUM", "T_REC", "gamma"]], on=["HARPNUM", "T_REC"], how="left",
                                                  validate="one_to_one").gamma.to_numpy(float)
    yp, yc = get(p), get(c)
    if not (np.isfinite(yp).all() and np.isfinite(yc).all()):
        raise ValueError("tilt not finite for every R3 record")
    return yp, yc


# ---------------------------------------------------------------- selftest
def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:200]}", flush=True)

    p, c = pairs()
    ok("common HARPs aligned by HARPNUM in both roles", len(p) == len(c) == 1937, len(p))
    S = stacked(p, c, LON_MAIN)
    ok("main subset: control within 40 deg (476 HARPs); two rows per HARP sharing family and cluster",
       S.n_pairs == 476 and len(S.t) == 2 * 476 and (S.fam[:476] == S.fam[476:]).all() and (S.cluster[:476] == S.cluster[476:]).all(), S.n_pairs)
    ok("sensitivity subsets 30 and 50 deg", [stacked(p, c, l).n_pairs for l in LON_SENS] == [262, 954])
    rng = np.random.default_rng(2026120261)
    ell = S.lphi - float(np.median(S.lphi))
    y = (25.0 + np.where(S.role == 0, 8.0, 2.0) * ell) * S.s + rng.normal(0, 10, len(S.t))
    r = test_diff(S, y, 2026120262)
    ok("stacked fit recovers primary +8, control +2, difference -6 within 3 SE",
       abs(r["beta_l_primary"] - 8) < 3 * r["beta_l_primary_se"] and abs(r["diff"] + 6) < 3 * r["diff_se"],
       f"prim {r['beta_l_primary']:.2f}±{r['beta_l_primary_se']:.2f}, diff {r['diff']:.2f}±{r['diff_se']:.2f}, p {r['p']:.3f}")
    seeds = {SEED_R3 + N_REPS * gi + k for gi in range(len(GENS)) for k in range(N_REPS)}
    ok("R3 seeds: 1200 distinct in 36_497_600-36_498_799; observed bootstrap seeds and the extra-start seed outside them",
       len(seeds) == 1200 and min(seeds) == 36_497_600 and max(seeds) == 36_498_799
       and not {SEED_BOOT_OBS, SEED_BOOT_OBS + 1, SEED_STARTS_EXTRA} & seeds, SEED_BOOT_OBS)
    t0 = time.time()
    df, s = calibrate(S, reps=10)
    ok("short calibration (10 reps per generator) runs; G_diff power counted", set(s["by_generator"]) == set(GENS),
       {g: s["by_generator"][g]["rejections"] for g in GENS} | {"s": round(time.time() - t0, 1)})
    bad = A4.design_of(c)
    rnan = fit_l1_multistart(bad, np.full(bad.n, np.nan))
    ok("all starts failing or non-finite -> optimum not confirmed, no crash", rnan["optimum_confirmed"] is False and math.isnan(rnan["beta_l"]))
    ok("100 starts = the 20 of BQ-D + 80 from the registered seed", len(starts100()) == 100
       and all(np.array_equal(a_, b_) for a_, b_ in zip(starts100()[:20], Q.starts_for(False))))
    tmp = ROOT / "reviews" / "_r3_selftest_receipt.json"
    good = dict(schema=SCHEMA, authorized=True, approval="x", not_blind="x", frozen_at="2026-12-02T10:00:00+01:00", protocol_sha256="0",
                code_sha256={c_: "0" for c_ in CODE}, inputs_sha256={i: "0" for i in R1.inputs_list()},
                calibration_sha256={"a/CALIBRATION.json": "0", "a/REPLICATES.csv": "0"})
    refused = []
    for bad in (dict(approval=None), dict(not_blind=""), dict(inputs_sha256={}), dict(authorized="true"),
                dict(code_sha256={c_: "0" for c_ in R2.CODE}), dict(calibration_sha256={"a/CALIBRATION.json": "0"})):
        tmp.write_text(json.dumps(dict(good, **bad)))
        try:
            verify_receipt(tmp, R1.sha(tmp))
            refused.append(False)
        except ValueError:
            refused.append(True)
    tmp.unlink()
    ok("receipt check refuses null/empty fields, wrong lists, calibration without CSV; no tilt read", all(refused) and not _TILT_READS, refused)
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
    p, c = pairs()
    S = stacked(p, c, LON_MAIN)
    t0 = time.time()
    if a.calibrate:
        df, summ = calibrate(S)
        out.mkdir(parents=True)
        df.to_csv(out / "REPLICATES.csv", index=False, lineterminator="\n")
        (out / "CALIBRATION.json").write_text(json.dumps(dict(meta=dict(reps=N_REPS, seed_base=SEED_R3, seconds=time.time() - t0,
                                                                         code_sha256={c_: R1.sha(c_) for c_ in CODE}), summary=summ), indent=1) + "\n")
        print(json.dumps({g: summ["by_generator"][g]["rejections"] for g in GENS} | {"calibrated": summ["calibrated"]}))
        return 0
    if not (a.receipt and a.receipt_sha256):
        sys.exit("refused: observed run needs --receipt and --receipt-sha256")
    try:
        r = verify_receipt(a.receipt, a.receipt_sha256)
        cal_csv = next(k for k in r["calibration_sha256"] if k.endswith("REPLICATES.csv"))
        cal_json = next(k for k in r["calibration_sha256"] if k.endswith("CALIBRATION.json"))
        calibrated = recount(ROOT / cal_csv)
        if calibrated != json.loads((ROOT / cal_json).read_text())["summary"]["calibrated"]:
            raise ValueError("saved calibration verdict contradicts the recount")
        yp, yc = observed_gamma_both(p, c, a.receipt, a.receipt_sha256)
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"refused: {exc}")
    from sharpbl import bq_observed as OBS, bq_design
    import bq_woodbury_benchmark as W
    full = OBS.observed_gamma(W.design())
    keyp = dict(zip(zip(bq_design.design_frame().HARPNUM, bq_design.design_frame().T_REC), full))
    if not np.allclose([keyp[(h, t)] for h, t in zip(p.HARPNUM, p.T_REC)], yp):
        sys.exit("refused: primary tilts differ from the BQ response")
    res = {}
    for lon in (LON_MAIN,) + LON_SENS:
        Sx = stacked(p, c, lon)
        keep = (c.LON_FWT.abs() <= lon).to_numpy()
        y = np.concatenate([yp[keep], yc[keep]])
        t = test_diff(Sx, y, SEED_BOOT_OBS)
        t["calibrated"] = calibrated if lon == LON_MAIN else "sensibilità (calibrazione a 40°)"
        res[f"R3b_lon{int(lon)}"] = t
    res["R3a"] = r3a(c, yc)
    out.mkdir(parents=True)
    (out / "RESULT.json").write_text(json.dumps(dict(meta=dict(mode="observed", receipt_sha256=a.receipt_sha256, seconds=time.time() - t0,
                                                                 code_sha256={c_: R1.sha(c_) for c_ in CODE}), result=res), indent=1, default=float) + "\n")
    print(json.dumps({k: (dict(diff=round(v["diff"], 2), se=round(v["diff_se"], 2), p=round(v["p"], 4)) if k.startswith("R3b") else "R3a")
                      for k, v in res.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
