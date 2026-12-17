#!/usr/bin/env python3
"""Equation (8), programme section 18: test 5 (polar yield) recalibrated with simulated thresholds, post hoc.
Rules: docs/PROTOCOL_EQ8_TEST5_RECAL.md (draft: ..._DRAFT.md). Designs: C (HMI only, scripts/eq8_c_test5.py) and the
MDI primary of C extended (scripts/eq8_c_extended.py), both imported unchanged; cells, yields, M0/M5, generator and the
statistics gamma_13 and gamma_26 are theirs. Only the decision rule changes:
  "minore"  if gamma_13 < c13- and gamma_26 < c26-;  "maggiore" if gamma_13 > c13+;  else "indeciso",
with thresholds from 1000 null calibration replicates (c13+ = 97.5 % quantile; (c13-, c26-) = the same index of the two
sorted series giving exactly 25 joint verdicts), checked on 1000 distinct null verification replicates (<= 62 directional).

  selftest | dry --out DIR | freeze --approval TEXT | run
"""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_c_test5 as C5  # noqa: E402
import eq8_c_extended as CE  # noqa: E402

PROTOCOL = Path("docs/PROTOCOL_EQ8_TEST5_RECAL.md")
EB_RECEIPT = Path("results/EQ8_E/POWER_E_B/FREEZE_E_B.json")
CYCLE_BOUNDARY = Path("python/sharpbl/cycle_boundary.py")
OUT = Path("results/EQ8_TEST5_RECAL")
RECEIPT = OUT / "FREEZE_TEST5_RECAL.json"
N_CAL = N_VER = 1000
TARGET_LOWER = 25
NULL_MAX = 62
SEEDS = {"C": dict(cal=37_860_000, ver=37_861_000, power=37_862_000, blocks=[(-0.10, 400), (-0.20, 400), (-0.30, 400), (-0.50, 400)]),
         "CE": dict(cal=37_865_000, ver=37_866_000, power=37_867_000, blocks=[(-0.20, 1000), (-0.10, 400), (-0.30, 400), (-0.50, 400)])}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- designs (the frozen data)

def design_C():
    reg, act = C5.regions(), C5.activity()
    db = C5.dbar(C5.polar_moments(), C5.DBAR_MIN)
    data = {lag: C5.cells(reg, act, db, lag) for lag in (C5.LAG_PRIMARY, C5.LAG_CHECK)}
    return dict(name="C", data=data, gamma=C5.gamma, m0=C5.m0_fit, weights=C5.weights,
                mean_sets=(C5.boot_sets(data[13].k.to_numpy(), C5.BLOCK, C5.N_BOOT, C5.SEED + 13)),
                maps=lambda d, s: C5.boot_maps(d, s))


def design_CE():
    f, pred = CE.arise(), CE.predictors()
    m = CE.mdi_moments()
    present = set(m[m.present].cr)
    db = CE.dbar(m, CE.DBAR_MIN)
    data = {lag: CE.primary_cells(f, pred, db, present, lag) for lag in (CE.LAG_PRIMARY, CE.LAG_CHECK)}
    return dict(name="CE", data=data, gamma=CE.gamma, m0=CE.m0_fit, weights=CE.weights,
                mean_sets=CE.C5.boot_sets(data[13].k.to_numpy(), CE.BLOCK, CE.N_BOOT, CE.SEED_BOOT + 13),
                maps=lambda d, s: CE.boot_maps(d, s))


def prepare(D, yp=None):
    """Generator of the frozen protocols: M0 prediction + M0 residual x Bartlett multiplier (26 CR, shared by hemispheres
    and lags) + injected slope; weighted mean of the yield at lag 13 and its block-bootstrap interval decide whether
    effects are simulated."""
    data = {lag: (d if yp is None else d.assign(yp=yp[lag])) for lag, d in D["data"].items()}
    pred0 = {lag: D["m0"](data[lag]) for lag in data}
    resid = {lag: data[lag].yp.to_numpy() - pred0[lag] for lag in data}
    allk = np.arange(min(d.k.min() for d in data.values()), max(d.k.max() for d in data.values()) + 1)
    d13 = data[13]
    w13 = D["weights"](d13)
    ybar = float(np.sum(w13 * d13.yp) / w13.sum())
    sets = D["mean_sets"]
    _, means = D["maps"](d13, sets)
    ci = C5.interval([m @ d13.yp.to_numpy()[idx] for m, idx in zip(means, sets)])
    return dict(data=data, pred0=pred0, resid=resid, allk=allk, ybar=ybar, ci_mean=ci,
                sd_rate=float(d13.abs_rate.std(ddof=1)))


def replicate(D, G, seed, truth):
    rng = np.random.default_rng(seed)
    m_cr = pd.Series(C5.bartlett_multipliers(G["allk"], rng, 1)[0], index=G["allk"])
    slope = truth * G["ybar"] / G["sd_rate"]
    out = []
    for lag in (13, 26):
        d = G["data"][lag]
        y = G["pred0"][lag] + G["resid"][lag] * m_cr.loc[d.k].to_numpy() + slope * d.abs_rate.to_numpy()
        out.append(D["gamma"](d, y))
    return out


# ----------------------------------------------------------------------------- rule

def thresholds(cal):
    """c13+ = 97.5 % quantile (higher); (c13-, c26-) = first common index i of the sorted series with exactly 25 joint."""
    g13, g26 = np.array([c[0] for c in cal]), np.array([c[1] for c in cal])
    c_hi = float(np.quantile(g13, 0.975, method="higher"))
    s13, s26 = np.sort(g13), np.sort(g26)
    for i in range(len(cal)):
        n = int(np.sum((g13 < s13[i]) & (g26 < s26[i])))
        if n == TARGET_LOWER:
            return dict(c13_plus=c_hi, c13_minus=float(s13[i]), c26_minus=float(s26[i]), index=i, ok=True)
        if n > TARGET_LOWER:
            return dict(c13_plus=c_hi, index=i, ok=False, note=f"joint count jumps to {n}")
    return dict(c13_plus=c_hi, ok=False, note="25 not reached")


def verdict(g13, g26, t):
    if g13 < t["c13_minus"] and g26 < t["c26_minus"]:
        return "resa minore associata a |Ṫ|"
    if g13 > t["c13_plus"]:
        return "resa maggiore associata a |Ṫ|"
    return "indeciso"


def wilson(k, n):
    return C5.wilson(k, n)


def analyse(D, yp=None):
    G = prepare(D, yp)
    s = SEEDS[D["name"]]
    cal = [replicate(D, G, s["cal"] + r, 0.0) for r in range(N_CAL)]
    t = thresholds(cal)
    res = dict(design=D["name"], n_cells={str(l): len(d) for l, d in G["data"].items()}, thresholds=t,
               weighted_mean_yield_13=G["ybar"], weighted_mean_yield_13_ci=G["ci_mean"])
    if not t["ok"]:
        res["reading"] = "calibrazione fallita"
        return res
    ver = [verdict(*replicate(D, G, s["ver"] + r, 0.0), t) for r in range(N_VER)]
    dirn = sum(v != "indeciso" for v in ver)
    res["verification"] = dict(directional=dirn, n=N_VER, wilson=wilson(dirn, N_VER), calibrated=bool(dirn <= NULL_MAX))
    power = {}
    if G["ci_mean"][0] > 0:
        off = 0
        for truth, n in s["blocks"]:
            vs = [verdict(*replicate(D, G, s["power"] + off + r, truth), t) for r in range(n)]
            off += n
            power[f"{truth:+.2f}"] = {v: dict(count=vs.count(v), frac=vs.count(v) / n, wilson=wilson(vs.count(v), n))
                                      for v in ("resa minore associata a |Ṫ|", "resa maggiore associata a |Ṫ|", "indeciso")}
    res["power"] = power or dict(note="resa media non identificata positiva: potenza non valutabile")
    g13 = D["gamma"](G["data"][13])
    g26 = D["gamma"](G["data"][26])
    res["observed"] = dict(gamma_13=g13, gamma_26=g26)
    if not res["verification"]["calibrated"]:
        res["reading"] = "non calibrato"
        return res
    v = verdict(g13, g26, t)
    p20 = power.get("-0.20", {}).get("resa minore associata a |Ṫ|")
    if D["name"] == "CE" and v == "indeciso" and not (p20 and p20["wilson"][0] >= 0.80):
        v = "indeciso; non decidibile per potenza"
    res["reading"] = v + " (dopo ricalibrazione post hoc)"
    if D["name"] == "C" and p20:
        res["power_minus_20"] = p20
    return res


# ----------------------------------------------------------------------------- freeze, run, dry, selftest

def inputs():
    return [PROTOCOL, Path("scripts/eq8_test5_recal.py"), Path("scripts/eq8_c_test5.py"), Path("scripts/eq8_c_extended.py"),
            C5.RECEIPT, CE.RECEIPT, EB_RECEIPT, CYCLE_BOUNDARY]


def verify_inputs():
    """Every input of C and C extended (maps, catalogues, predictors, ARISE, WSO, audit) against their own freeze
    receipts (Codex, review of the code): an input changed since those freezes stops the step."""
    C5.verify_receipt()
    CE.verify_receipt()
    # the ARISE cycle assignment (python/sharpbl/cycle_boundary.py) against the E-b freeze receipt (Codex, round 2)
    eb = json.loads(EB_RECEIPT.read_text())["sha256"]
    if eb.get(str(CYCLE_BOUNDARY)) != sha(CYCLE_BOUNDARY):
        raise SystemExit("refused: cycle_boundary.py differs from the E-b freeze receipt")


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("freeze requires the final protocol and an approval")
    verify_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_TEST5_RECAL", approval=approval, seeds=SEEDS, sha256={str(p): sha(p) for p in inputs()}),
                  fh, indent=1, ensure_ascii=False, default=str)
        fh.write("\n")


def run():
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_TEST5_RECAL" or r.get("sha256") != {str(p): sha(p) for p in inputs()}:
        raise SystemExit("refused: receipt or fingerprints differ")
    verify_inputs()
    with (OUT / "RUN_STARTED").open("x") as fh:
        fh.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    res = {k: analyse(f()) for k, f in (("C", design_C), ("CE", design_CE))}
    (OUT / "TEST5_RECAL.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False) + "\n")
    with (OUT / "RUN_RECEIPT_TEST5_RECAL.json").open("x") as fh:
        json.dump(dict(freeze_receipt_sha256=sha(RECEIPT), products={"TEST5_RECAL.json": sha(OUT / "TEST5_RECAL.json")}), fh, indent=1)
    print(json.dumps({k: v.get("reading") for k, v in res.items()}, ensure_ascii=False))


def dry(out):
    """Synthetic yields (M0 fit + Gaussian noise of the same SD), real cells: checks the pipeline and the costs."""
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for k, f in (("C", design_C), ("CE", design_CE)):
        D = f()
        rng = np.random.default_rng(90_860_000)
        yp = {}
        for lag, d in D["data"].items():
            p0 = D["m0"](d)
            yp[lag] = p0 + rng.standard_normal(len(d)) * float(np.std(d.yp.to_numpy() - p0))
        res[k] = analyse(D, yp)
    (out / "TEST5_RECAL_DRY.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False) + "\n")
    print(json.dumps({k: dict(thr=v["thresholds"], ver=v.get("verification"), reading=v.get("reading")) for k, v in res.items()},
                     default=float, ensure_ascii=False))


def selftest():
    rng = np.random.default_rng(1)
    cal = [(float(a), float(b)) for a, b in rng.multivariate_normal([0, 0], [[1, .6], [.6, 1]], 1000)]
    t = thresholds(cal)
    assert t["ok"] and sum((a < t["c13_minus"]) and (b < t["c26_minus"]) for a, b in cal) == 25
    assert abs(np.mean([a > t["c13_plus"] for a, _ in cal]) - 0.025) < 0.002
    assert verdict(-5, -5, t) == "resa minore associata a |Ṫ|" and verdict(5, 0, t) == "resa maggiore associata a |Ṫ|"
    assert verdict(-5, 5, t) == "indeciso"
    # an unreachable target is reported as a failed calibration
    tie = [(0.0, 0.0)] * 1000
    assert not thresholds(tie)["ok"]
    print("selftest ok", {k: round(v, 3) if isinstance(v, float) else v for k, v in t.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("selftest", "dry", "freeze", "run"))
    p.add_argument("--approval", default="")
    p.add_argument("--out", default="/tmp/eq8_test5_recal_dry")
    a = p.parse_args()
    {"selftest": selftest, "dry": lambda: dry(Path(a.out)), "freeze": lambda: freeze(a.approval), "run": run}[a.stage]()


if __name__ == "__main__":
    main()
