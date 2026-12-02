"""BQ-D R5 (docs/PROTOCOL_BQ_D_R5_CONTAMINATION_PHASE_DRAFT.md): low-flux contamination and additive phase offset.
New file; reuses bq_d_r1 (OLS, CR1, generators) and bq_d_r2 (phase classes, wild cluster bootstrap).

Variants (wild cluster restricted bootstrap, clusters hemisphere x 10-CR blocks, test beta_l = 0):
  R5a    D3 on Phi_P1 >= 3e21 Mx;  R5a_5  D3 on Phi_P1 >= 5e21 Mx;  R5b  D3 without HARPs measured after the observed maximum;
  R5c    D3 + phase slope terms of R2 + phase-class intercepts (emerging, after; reference near the maximum), full sample.
Calibration per variant: section-5 generators on the full design, rows of the variant; seeds 36_499_000 + 200 g + rep,
reps 0-199; threshold <= 16/200 under G_none, G_a, G_floor. Observed bootstrap default_rng(36_498_950).

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r5.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r5.py --calibrate --out <dir>
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_r5.py --receipt <RECEIPT.json> --receipt-sha256 <sha> --out <dir>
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_d_l1 as Q  # noqa: E402
import bq_d_r1 as R1  # noqa: E402
import bq_d_r2 as R2  # noqa: E402

SCHEMA = "bq-d-r5-local-v1"
PROTOCOL = "docs/PROTOCOL_BQ_D_R5_CONTAMINATION_PHASE_DRAFT.md"
SEED_R5 = 36_499_000
SEED_BOOT_OBS = 36_498_950
N_REPS, MAX_REJECT, NULLS = 200, 16, ("G_none", "G_a", "G_floor")
VARIANTS = ("R5a", "R5a_5", "R5b", "R5c")
CODE = tuple(sorted(set(R2.CODE + ("scripts/bq_d_r5.py",))))
_TILT_READS = []


def setup():
    d0, f, extra = R1.base()
    ph = R2.phase(f)
    return d0, f, ph


def variant(d0, f, ph, v):
    """Design matrix, rows kept and index of the flux column of a variant."""
    X = Q.design_for(d0, "D3").X.copy()
    j = X.shape[1] - 1
    keep = np.ones(d0.n, bool)
    if v == "R5a":
        keep = f.phi.to_numpy() >= 3e21
    elif v == "R5a_5":
        keep = f.phi.to_numpy() >= 5e21
    elif v == "R5b":
        keep = ~ph["after"]
    elif v == "R5c":
        X = np.column_stack([X, ph["emerging"] * d0.s, ph["after"] * d0.s, ph["emerging"].astype(float), ph["after"].astype(float)])
    return X, keep, j


def test(d0, X, keep, j, y, boot_seed):
    g = R1.block_groups(d0, 10)[keep]
    Xk, yk = X[keep], np.asarray(y, float)[keep]
    beta, V, G = R1.ols_cluster(Xk, yk, g)
    _, p = R2.wcb_p(Xk, yk, g, j, R2.B_BOOT, np.random.default_rng(boot_seed))
    out = dict(n=int(keep.sum()), G=int(G), beta_l=float(beta[j]), se=float(math.sqrt(V[j, j])), p=p, reject=bool(p < 0.05),
               beta_a=float(beta[j - 1]), beta_a_se=float(math.sqrt(V[j - 1, j - 1])))
    if X.shape[1] > j + 1:
        names = ["slope_emerging", "slope_after", "offset_emerging", "offset_after"]
        out["phase"] = {nm: dict(coef=float(beta[j + 1 + k]), se=float(math.sqrt(V[j + 1 + k, j + 1 + k]))) for k, nm in enumerate(names)}
    return out


def calibrate(d0, f, ph, reps=N_REPS):
    designs = {v: variant(d0, f, ph, v) for v in VARIANTS}
    rows = []
    for gi, gen in enumerate(Q.GENERATORS):
        for rep in range(reps):
            seed = SEED_R5 + N_REPS * gi + rep
            y = R1.simulate(d0, gen, rep, seed=seed)
            for v, (X, keep, j) in designs.items():
                r = test(d0, X, keep, j, y, (seed, 1))
                rows.append(dict(gen=gen, rep=rep, variant=v, beta_l=r["beta_l"], p=r["p"], reject=r["reject"]))
    df = pd.DataFrame(rows)
    summ = {}
    for v in VARIANTS:
        sv = {g: int(df[(df.variant == v) & (df.gen == g)].reject.sum()) for g in Q.GENERATORS}
        summ[v] = dict(rejections=sv, calibrated=bool(all(sv[g] <= MAX_REJECT for g in NULLS)))
    return df, summ


def recount(csv_path):
    df = pd.read_csv(csv_path)
    if not np.isfinite(df.p).all() or not ((df.p < 0.05) == df.reject.astype(bool)).all():
        raise ValueError("calibration p-values not finite or flags inconsistent with p < 0.05")
    out = {}
    for v in VARIANTS:
        ok = True
        for g in NULLS:
            s = df[(df.variant == v) & (df.gen == g)]
            if sorted(s.rep.tolist()) != list(range(N_REPS)):
                raise ValueError(f"calibration incomplete for {v}, {g}")
            ok &= int((s.p < 0.05).sum()) <= MAX_REJECT
        out[v] = bool(ok)
    return out


def reading(r, calibrated):
    if not calibrated:
        return "variante non calibrata, nessuna lettura"
    if not r["reject"]:
        return "dipendenza dal flusso non rilevata"
    return "dipendenza dal flusso rilevata (" + ("positiva" if r["beta_l"] > 0 else "negativa") + ")"


def verify_receipt(path, expected_sha):
    path = Path(path).resolve()
    path.relative_to(ROOT.resolve())
    if not path.is_file() or R1.sha(path) != expected_sha:
        raise ValueError("R5 receipt absent or fingerprint does not match")
    r = json.loads(path.read_text())
    nonempty = lambda k: isinstance(r.get(k), str) and bool(r[k].strip())
    if r.get("schema") != SCHEMA or r.get("authorized") is not True or not all(nonempty(k) for k in ("approval", "not_blind", "frozen_at")):
        raise ValueError("R5 receipt is not an approved local freeze")
    when = datetime.fromisoformat(r["frozen_at"])
    if when.tzinfo is None or when > datetime.now(ZoneInfo("Europe/Rome")):
        raise ValueError("R5 receipt has an invalid time")
    for key, names in (("code_sha256", set(CODE)), ("inputs_sha256", set(R1.inputs_list()))):
        if not isinstance(r.get(key), dict) or set(r[key]) != names:
            raise ValueError(f"R5 receipt {key} does not list exactly the expected files")
    cal = r.get("calibration_sha256")
    if not isinstance(cal, dict) or sorted(Path(k).name for k in cal) != ["CALIBRATION.json", "REPLICATES.csv"]:
        raise ValueError("R5 receipt must bind CALIBRATION.json and REPLICATES.csv")
    for name, h in {PROTOCOL: r.get("protocol_sha256"), **r["code_sha256"], **r["inputs_sha256"], **cal}.items():
        if not isinstance(h, str) or R1.sha(name) != h:
            raise ValueError(f"R5 snapshot does not match: {name}")
    return r


def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:200]}", flush=True)

    d0, f, ph = setup()
    sizes = {v: int(variant(d0, f, ph, v)[1].sum()) for v in VARIANTS}
    ok("variant sizes: 3e21 -> 1771, 5e21 -> 1377, without 'after' -> 915, R5c full 2485", sizes == dict(R5a=1771, R5a_5=1377, R5b=915, R5c=2485), sizes)
    X, keep, j = variant(d0, f, ph, "R5c")
    ok("R5c design: D3 + 2 phase slopes + 2 phase intercepts; flux column unchanged", X.shape[1] == Q.design_for(d0, "D3").m + 4
       and np.array_equal(X[:, j], Q.design_for(d0, "D3").X[:, -1]))
    rng = np.random.default_rng(2026120271)
    y = (np.array([23.0, 25.0, 21.0, 22.0])[d0.cell] + 6.0 * Q.ell(d0)) * d0.s + 3.5 * ph["near"] + rng.normal(0, 12, d0.n)
    r = test(d0, X, keep, j, y, 2026120272)
    ok("R5c recovers the flux slope (+6) with an additive near-maximum offset (+3.5 relative to the others) in the data",
       abs(r["beta_l"] - 6) < 3 * r["se"] and abs(r["phase"]["offset_after"]["coef"] + 3.5) < 3 * r["phase"]["offset_after"]["se"],
       f"beta_l {r['beta_l']:.2f}±{r['se']:.2f}; offset_after {r['phase']['offset_after']['coef']:.2f}±{r['phase']['offset_after']['se']:.2f}")
    seeds = {SEED_R5 + N_REPS * gi + k for gi in range(5) for k in range(N_REPS)}
    ok("R5 seeds 36_499_000-36_499_999; observed bootstrap seed outside", len(seeds) == 1000 and min(seeds) == 36_499_000
       and max(seeds) == 36_499_999 and SEED_BOOT_OBS not in seeds)
    t0 = time.time()
    df, s = calibrate(d0, f, ph, reps=5)
    ok("short calibration runs for every variant", set(s) == set(VARIANTS), {v: s[v]["rejections"]["G_none"] for v in VARIANTS} | {"s": round(time.time() - t0, 1)})
    tmp = ROOT / "reviews" / "_r5_selftest_receipt.json"
    good = dict(schema=SCHEMA, authorized=True, approval="x", not_blind="x", frozen_at="2026-12-02T10:00:00+01:00", protocol_sha256="0",
                code_sha256={c: "0" for c in CODE}, inputs_sha256={i: "0" for i in R1.inputs_list()},
                calibration_sha256={"a/CALIBRATION.json": "0", "a/REPLICATES.csv": "0"})
    refused = []
    for bad in (dict(approval=None), dict(not_blind=""), dict(inputs_sha256={}), dict(authorized="true"),
                dict(code_sha256={c: "0" for c in R2.CODE}), dict(calibration_sha256={"a/CALIBRATION.json": "0"})):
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
    d0, f, ph = setup()
    t0 = time.time()
    if a.calibrate:
        df, summ = calibrate(d0, f, ph)
        out.mkdir(parents=True)
        df.to_csv(out / "REPLICATES.csv", index=False, lineterminator="\n")
        (out / "CALIBRATION.json").write_text(json.dumps(dict(meta=dict(reps=N_REPS, seed_base=SEED_R5, seconds=time.time() - t0,
                                                                         code_sha256={c: R1.sha(c) for c in CODE}), summary=summ), indent=1) + "\n")
        print(json.dumps({v: dict(calibrated=summ[v]["calibrated"], **summ[v]["rejections"]) for v in VARIANTS}))
        return 0
    if not (a.receipt and a.receipt_sha256):
        sys.exit("refused: observed run needs --receipt and --receipt-sha256")
    try:
        r = verify_receipt(a.receipt, a.receipt_sha256)
        cal_csv = next(k for k in r["calibration_sha256"] if k.endswith("REPLICATES.csv"))
        cal_json = next(k for k in r["calibration_sha256"] if k.endswith("CALIBRATION.json"))
        rc = recount(ROOT / cal_csv)
        saved = json.loads((ROOT / cal_json).read_text())["summary"]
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
        X, keep, j = variant(d0, f, ph, v)
        t = test(d0, X, keep, j, y, SEED_BOOT_OBS)
        t["calibrated"], t["reading"] = rc[v], reading(t, rc[v])
        results[v] = t
    out.mkdir(parents=True)
    (out / "RESULT.json").write_text(json.dumps(dict(meta=dict(mode="observed", receipt_sha256=a.receipt_sha256, seconds=time.time() - t0,
                                                                 code_sha256={c: R1.sha(c) for c in CODE}), result=results), indent=1) + "\n")
    print(json.dumps({v: dict(beta_l=round(results[v]["beta_l"], 2), se=round(results[v]["se"], 2), p=round(results[v]["p"], 4),
                              reading=results[v]["reading"]) for v in VARIANTS}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
