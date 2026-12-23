#!/usr/bin/env python3
"""Equation (8), step S5-Br: the two forms with T from the masked HMI radial field (variant A of the runner), smoothed
with a LONG Savitzky-Golay filter (55 rotations, order 3, sign applied before the filter), as in the SINDy reconstruction
(P-A = SG55 CR order 3, docs/SINDY_PROTOCOL_S1.md of the MWO repository). Post hoc. Second primary version of S5 by
decision of Gianluca (23 Dec 2026: "S5 con SSN primario e Br (no controllo)").

The machinery of step S2 (scripts/eq8_s2_ssn_forms.py, frozen) is imported UNCHANGED, with run-time substitutions only:
CR-cadence magnetic predictors, CR time index of the regions, hemispheric CR-cell levels (CR_N, CR_S), the support rule,
sensitivity levels, seeds, paths and receipts. Rules: docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING_DRAFT.md § 4.

  selftest | audit --out DIR | timing | dry --out DIR [--limit N] | freeze --approval TEXT | precheck | power |
  summary | fit
"""

import os
import sys

if any(a in sys.argv[1:2] for a in ("dry", "power", "precheck", "timing")):   # one BLAS thread per worker
    os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_s2_ssn_forms as S2  # noqa: E402  (imports B1, the runner, C1 and S1 unchanged)
from eq8_hmi_r1_prechecks import CARRINGTON_DAYS  # noqa: E402

B1, E, S1, C1 = S2.B1, S2.E, S2.S1, S2.C1
S = S2.S
PROTOCOL = Path("docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md")
OUT = Path("results/EQ8_HMI/S5_BR_LONG")
SEED = 45_100_000
SEED_BOOT_STAB = 45_199_000
DRY_SEED = 91_100_000                 # dry run and timing replicates; O2 bootstrap 91_199_000; synthetic response 91_199_500
DRY_SYNTH = 91_199_500
REGISTRY = Path("docs/SEED_REGISTRY.md")
REGISTRY_KEY = "45_100_000–45_199_999"


def use_dry_seeds():
    S2.SEED = B1.SEED = DRY_SEED
    S2.SEED_BOOT_STAB = B1.SEED_BOOT_STAB = DRY_SEED + 99_000
SIGN_CR = E.CYCLE_START_CR[25]                       # 2223: s = +1 for CR < 2223, -1 for CR >= 2223
MIN_CELLS = 60
PRIMARY_SG = dict(window=55, order=3)
SENSITIVITIES = {"SG27": dict(window=27, order=3), "SG55o2": dict(window=55, order=2), "SG7s": dict(window=7, order=2)}
CURRENT = dict(PRIMARY_SG)


def sign_of(x):
    return np.where(np.floor(np.asarray(x, float)) >= SIGN_CR, -1.0, 1.0)


def smoothed(raw_h, cfg):
    """T_s and Tdot_s (per day) of the signed sqrt series, complete windows only, indexed by consecutive CR."""
    r = E.transform(raw_h)
    k = r.index.to_numpy()
    v = sign_of(k) * r.to_numpy()
    out = {}
    for name, deriv in (("T", 0), ("R", 1)):
        c = savgol_coeffs(cfg["window"], cfg["order"], deriv=deriv, delta=CARRINGTON_DAYS, use="dot")
        h = cfg["window"] // 2
        s = np.full(len(v), np.nan)
        for j in range(h, len(v) - h):
            w = v[j - h:j + h + 1]
            if np.isfinite(w).all():
                s[j] = c @ w
        out[name] = pd.Series(s, index=r.index)
    return out, r


def predictor_table(raw, lv, cfg=None):
    """Runner columns at the positions of the level: T{l} = s * T_s at x - l, R7 = s * Tdot_s at x (T_s, Tdot_s
    interpolated first, then multiplied by the sign of the position), M{kappa} = runner memory of sqrt T_syn."""
    cfg = CURRENT if cfg is None else cfg
    n = len(lv.hemisphere)
    P = {f"T{l}": np.full(n, np.nan) for l in E.LAGS}
    P[f"R{E.W}"] = np.full(n, np.nan)
    for k in E.KAPPAS:
        P[f"M{k}"] = np.full(n, np.nan)
    for h in ("N", "S"):
        m = lv.hemisphere == h
        if not m.any():
            continue
        sm, r = smoothed(raw[h], cfg)
        x = lv.xpos[m]
        for l in E.LAGS:
            P[f"T{l}"][m] = sign_of(x - l) * E.interp_at(sm["T"], x - l)
        P[f"R{E.W}"][m] = sign_of(x) * E.interp_at(sm["R"], x)
        for k in E.KAPPAS:
            P[f"M{k}"][m] = E.interp_at(E.memory(r, k), x)
    return pd.DataFrame(P)


def to_cr_index(lv):
    """CR time index for every level (protocol § 4): integer CR for blocks, cells and residuals, fractional CR (regions)
    or the CR centre (cells) for the predictors; sign of the position."""
    if lv.kind == "R1":
        lv.cr = lv.rows.cr.to_numpy()
        lv.xpos = lv.rows.x.to_numpy()
        lv.block = (lv.cr - S2.CR_ORIGIN) // E.BLOCK
        lv.x = lv.cr.astype(float)
    else:
        lv.xpos = lv.cr + 0.5
    lv.time_sign = sign_of(lv.xpos)
    return lv


class BrLevel(S2.Level):
    def __init__(self, kind, regions, hemispheres=("N", "S"), cfg=None):
        super().__init__(kind, regions, hemispheres)
        self.cfg = cfg
        to_cr_index(self)

    def predictors(self, raw):
        return predictor_table(raw, self, self.cfg)


def load_raw():
    _, raw, _ = E.load_design("masked")
    return raw


def valid_centres(raw):
    """Step (i): per hemisphere and column family, the CR centres where the value is defined for every smoothing:
    T_s (complete SG window), Tdot_s (complete SG window), memories (runner rule)."""
    out = {}
    for h in ("N", "S"):
        sets = {}
        for cfg in [PRIMARY_SG] + list(SENSITIVITIES.values()):
            sm, r = smoothed(raw[h], cfg)
            for name, ser in (("T", sm["T"]), ("R", sm["R"])):
                v = set(ser.index[ser.notna().to_numpy()])
                sets[name] = v if name not in sets else sets[name] & v
        m = pd.concat([E.memory(E.transform(raw[h]), k) for k in E.KAPPAS], axis=1).notna().all(axis=1)
        sets["M"] = set(m.index[m.to_numpy()])
        out[h] = sets
    return out


def supported(regions, raw):
    """Selection order (§ 4): (i) valid CR centres per column family (explicit); (ii) R1 regions whose interpolation
    nodes are all valid centres: for every lag l the nodes floor(x - l - 0.5) and the next CR for T_s (only the first at
    an exact centre), the same nodes at l = 0 for Tdot_s and the memories; checked against the predictor table;
    (iii) cells with at least 3 such regions (in setup)."""
    centres = valid_centres(raw)
    x = regions.x.to_numpy()
    ok_i = np.zeros(len(regions), bool)
    for j, (xx, h) in enumerate(zip(x, regions.hemisphere)):
        c = centres[h]

        def nodes(pos):
            n0 = int(np.floor(pos - 0.5))
            return {n0} if (pos - 0.5 - n0) == 0 else {n0, n0 + 1}
        ok_i[j] = (all(nodes(xx - l) <= c["T"] for l in E.LAGS) and nodes(xx) <= c["R"] and nodes(xx) <= c["M"])
    lv = BrLevel("R1", regions)
    ok = np.ones(len(regions), bool)
    for cfg in [PRIMARY_SG] + list(SENSITIVITIES.values()):
        ok &= predictor_table(raw, lv, cfg).notna().all(axis=1).to_numpy()
    if not np.array_equal(ok, ok_i):
        raise SystemExit(f"S5-Br: centre filter ({ok_i.sum()}) and predictor check ({ok.sum()}) disagree")
    S["centres"] = {h: {k: len(v) for k, v in c.items()} for h, c in centres.items()}
    return ok


def support_rule(lv, masks):
    """At least MIN_CELLS cells and, in every out-of-block training set, full rank and every intercept supported."""
    if len(lv.rows) < MIN_CELLS:
        return False, f"{len(lv.rows)} celle < {MIN_CELLS}"
    groups = [j for j in range(lv.C.shape[1]) if set(np.unique(lv.C[:, j])) <= {0.0, 1.0}]
    for b, (test, train) in masks.items():
        if (np.linalg.matrix_rank(lv.C[train]) < lv.C.shape[1]
                or not all(lv.C[train][:, j].sum() > 0 for j in groups)):
            return False, f"blocco {b} a rango incompleto o intercetta senza righe"
    return True, "supportato"


def setup():
    full = S2_LOAD()
    raw = load_raw()
    keep = supported(full, raw)
    S["full_index"] = np.flatnonzero(keep)
    regions = full[keep].reset_index(drop=True)
    lv = {"R1": BrLevel("R1", regions), "CR_CELLS": BrLevel("CR_CELLS", regions)}
    support = {}
    for h in ("N", "S"):
        c = BrLevel("CR_CELLS", regions, (h,))
        ok, why = support_rule(c, S2.train_masks(c))
        support[h] = dict(cells=len(c.rows), regions=int(len(c.reg_index)), supported=ok, reason=why)
        if ok:
            lv[f"CR_{h}"] = c
            for name, cfg in SENSITIVITIES.items():
                lv[f"{name}_{h}"] = BrLevel("CR_CELLS", regions, (h,), cfg)
    P = {k: v.predictors(raw) for k, v in lv.items()}
    for k, p in P.items():
        if not p.notna().all().all():
            raise SystemExit(f"S5-Br: missing predictors at level {k}")
    primary = tuple(f"CR_{h}" for h in ("N", "S") if support[h]["supported"])
    if not primary:
        raise SystemExit("S5-Br: no hemisphere has support")
    S2.PRIMARY = primary
    S2.SECONDARY = ("CR_CELLS", "R1") + tuple(f"{n}_{h}" for n in SENSITIVITIES for h in ("N", "S")
                                              if support[h]["supported"])
    S.update(regions=regions, raw=raw, lv=lv, P=P, ref=E.reference(lv["R1"], P["R1"]), dropped=0,
             masks={k: S2.train_masks(v) for k, v in lv.items()}, support=support)
    return S


S2_LOAD = S2.load_regions


def response(regions):
    """Observed e_i (C1 export, full frozen sample), restricted to the supported regions. Read after the freeze only."""
    return C1.observed_response(S2_LOAD())[S["full_index"]]


class NoMonthlyFile:
    """The monthly-file sensitivity of S2 is an SSN-month design: not applicable to S5-Br (protocol § 4)."""

    def __init__(self, h):
        self.h = h

    def predictors(self, raw):
        return pd.DataFrame({"x": [np.nan]})


def no_monthly_file_fit(lvm, Pm, ok):
    return dict(note="non applicabile a S5-Br: il file mensile è un disegno per mese civile")


# run-time substitutions in the imported S2 and B1 modules (files unchanged)
S2.PROTOCOL, S2.OUT = PROTOCOL, OUT
S2.RECEIPT, S2.GENERATOR, S2.PRECHECK = OUT / "FREEZE_S5_BR.json", OUT / "GENERATOR_S5_BR.npz", OUT / "PRECHECK_S5_BR.json"
S2.REPLICATES = "REPLICATES_S5_BR.jsonl"
S2.SEED, S2.SEED_BOOT_STAB = SEED, SEED_BOOT_STAB
B1.SEED, B1.SEED_BOOT_STAB = SEED, SEED_BOOT_STAB
S2.setup, S2.response, S2.load_regions = setup, response, None
S2.MonthlyFileLevel, S2.monthly_file_fit = NoMonthlyFile, no_monthly_file_fit
RECEIPT = S2.RECEIPT
KEYS = OUT / "KEYS_S5_BR.csv"
STAGE = "EQ8_S5_LONG_SMOOTHING_BR"


def audit():
    S_ = setup()
    out = dict(support=S_["support"], regions=len(S_["regions"]), valid_centres=S_["centres"], primary=S2.PRIMARY,
               secondary=S2.SECONDARY, levels={}, ref=S_["ref"])
    for k, lv in S_["lv"].items():
        P = S_["P"][k]
        T, R = P["T0"].to_numpy(), P[f"R{E.W}"].to_numpy()
        out["levels"][k] = dict(rows=len(lv.rows), rank=int(np.linalg.matrix_rank(lv.C)), columns=int(lv.C.shape[1]),
                                blocks=len(S_["masks"][k]), cr=[int(lv.cr.min()), int(lv.cr.max())],
                                corr_T2_Tdot2=float(np.corrcoef(T ** 2, R ** 2)[0, 1]),
                                T_quantiles=np.quantile(np.abs(T), [0.05, 0.5, 0.95]).tolist(),
                                Tdot_per_rotation_quantiles=(np.quantile(np.abs(R), [0.05, 0.5, 0.95])
                                                             * CARRINGTON_DAYS).tolist(),
                                negative_A_rows=int(np.sum(T < 0)))
    ov = {}
    for k in S2.PRIMARY:
        lv = S_["lv"][k]
        fr = []
        for b, (test, _) in S_["masks"][k].items():
            lo, hi = lv.cr[test].min(), lv.cr[test].max()
            for c in lv.cr[test]:
                w = np.arange(c - 27, c + 28)
                fr.append(float(np.mean((w >= lo) & (w <= hi))))
        ov[k] = dict(mean=float(np.mean(fr)), min=float(np.min(fr)), max=float(np.max(fr)))
    out["window_overlap"] = ov
    return out


def keys_table():
    S_ = setup()
    reg = S_["regions"]
    out = []
    for k, lv in S_["lv"].items():
        if lv.kind == "R1":
            out.append(pd.DataFrame(dict(level=k, HARPNUM=reg.HARPNUM, T_REC=reg.T_REC, cell="")))
            continue
        m = reg.loc[lv.reg_index]
        cell = (lv.rows.cr.astype(str) + lv.rows.hemisphere).to_numpy()[lv.member]
        out.append(pd.DataFrame(dict(level=k, HARPNUM=m.HARPNUM.to_numpy(), T_REC=m.T_REC.to_numpy(), cell=cell)))
    return pd.concat(out, ignore_index=True)


def inputs():
    return [PROTOCOL, Path("scripts/eq8_s5_br_long_smoothing.py"), Path("scripts/eq8_hmi_r1_prechecks.py"),
            Path(E.MASKED)] + S2_INPUTS()[1:]


S2_INPUTS = S2.inputs


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("S5-Br freeze requires the final protocol and an approval")
    C1.verify_receipt()
    OUT.mkdir(parents=True, exist_ok=True)
    with KEYS.open("x") as fh:
        keys_table().to_csv(fh, index=False)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage=STAGE, approval=approval, seed_base=SEED, seed_boot_stab=SEED_BOOT_STAB, primary=PRIMARY_SG,
                       sensitivities=SENSITIVITIES, support=S["support"], keys_sha256=S2.sha(KEYS),
                       sha256={str(p): S2.sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


BASE_KEYS = {"slot", "phase", "seed", "node", "truth", "variant", "truth_predictors"}


def check_replicates(out):
    """Completeness and uniqueness; every seed must carry the slot, phase, node, truth, variant and levels of its task."""
    rows = [json.loads(l) for l in (out / S2.REPLICATES).read_text().splitlines()]
    seeds = [r["seed"] for r in rows]
    want = {t["seed"]: t for t in S2.tasks()}
    if len(seeds) != len(set(seeds)) or set(seeds) != set(want):
        raise SystemExit(f"S5-Br refused: replicates incomplete or duplicated ({len(seeds)} rows, {len(want)} expected)")
    for r in rows:
        t = want[r["seed"]]
        if (r["slot"], r["phase"], r["node"], r["truth"], r["variant"]) != (t["slot"], t["phase"], t["node"], t["truth"],
                                                                          t["variant"]) or set(r) - BASE_KEYS != set(t["levels"]):
            raise SystemExit(f"S5-Br refused: seed {r['seed']} does not match its task")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("S5-Br refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if not str(r.get("approval", "")).strip() or REGISTRY_KEY not in REGISTRY.read_text():
        raise SystemExit("S5-Br refused: approval missing or seeds not registered in docs/SEED_REGISTRY.md")
    if (r.get("stage") != STAGE or r.get("sha256") != {str(p): S2.sha(p) for p in inputs()}
            or r.get("keys_sha256") != S2.sha(KEYS)):
        raise SystemExit("S5-Br refused: receipt or fingerprints differ")
    if not pd.read_csv(KEYS, keep_default_na=False).astype(str).equals(keys_table().astype(str)):
        raise SystemExit("S5-Br refused: the frozen keys differ from the rebuilt sample")
    C1.verify_receipt()


S2.inputs, S2.verify_receipt, S2.freeze = inputs, verify_receipt, freeze


def selftest():
    # an exact cubic in sqrt T_syn with constant sign is reproduced by SG55 order 3 (value and derivative per day)
    k = np.arange(2096, 2320)
    i = (k - k[0]).astype(float)
    q = 2 + 0.01 * i - 2e-5 * i ** 2 + 3e-8 * i ** 3
    raw = pd.Series(q ** 2, index=k)
    sm, _ = smoothed(raw, PRIMARY_SG)
    s = sign_of(k)
    same = np.array([np.all(s[max(0, j - 27):j + 28] == s[j]) for j in range(len(k))])
    sel = same & np.isfinite(sm["T"].to_numpy())
    assert sel.sum() > 50
    assert np.allclose((s * sm["T"].to_numpy())[sel], q[sel])
    dq = (0.01 - 4e-5 * i + 9e-8 * i ** 2) / CARRINGTON_DAYS
    assert np.allclose((s * sm["R"].to_numpy())[sel], dq[sel])
    # sign switch at CR 2223 on the integer part of the position
    assert sign_of([2222.99])[0] == 1 and sign_of([2223.0])[0] == -1
    # predictor table: interpolation first, sign of the position after
    lv = type("L", (), {})()
    lv.hemisphere = np.array(["N", "N"])
    lv.xpos = np.array([2150.5, 2250.25])
    P = predictor_table({"N": raw, "S": raw}, lv)
    a = E.interp_at(sm["T"], lv.xpos)
    assert np.allclose(P["T0"].to_numpy(), sign_of(lv.xpos) * a)
    a3 = E.interp_at(sm["T"], lv.xpos - 3)
    assert np.allclose(P["T3"].to_numpy(), sign_of(lv.xpos - 3) * a3)
    # levels after setup (Codex S5_R2, point 6): the South has no support, only CR_N is primary
    setup()
    assert S2.PRIMARY == ("CR_N",), S2.PRIMARY
    assert S2.SECONDARY == ("CR_CELLS", "R1", "SG27_N", "SG55o2_N", "SG7s_N"), S2.SECONDARY
    assert S["support"]["N"]["cells"] == 93 and S["support"]["S"]["cells"] == 17 and len(S["regions"]) == 793
    assert all(set(S["lv"][k].hemisphere) == {"N"} for k in S2.PRIMARY + S2.SECONDARY[2:])
    # seeds
    ts = list(S2.tasks())
    seeds = [t["seed"] for t in ts]
    assert len(seeds) == len(set(seeds)) and min(seeds) >= SEED and max(seeds) < SEED_BOOT_STAB
    print("S5-Br selftest OK", dict(tasks=len(ts)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", choices=("selftest", "audit", "timing", "dry", "freeze", "precheck", "power", "summary", "fit"))
    p.add_argument("--approval", default="")
    p.add_argument("--out", default=None)
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "audit":
        out = Path(a.out)
        if out.resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("audit must be written outside results/")
        out.mkdir(parents=True, exist_ok=True)
        res = audit()
        (out / "AUDIT_S5_BR.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps(res["support"]), res["regions"], res["primary"])
        print(json.dumps({k: v for k, v in res["levels"].items()}, default=float))
    elif a.stage == "timing":
        use_dry_seeds()
        setup()
        S["gen"] = B1.generator(S2.synthetic_response(S, DRY_SYNTH), S)
        for t in [t for t in S2.tasks({1})][:1] + [t for t in S2.tasks({7})][:1] + [t for t in S2.tasks({141})][:1]:
            t0 = time.time()
            B1.one(t)
            print(f"slot {t['slot']} levels {len(t['levels'])}: {time.time() - t0:.1f} s", flush=True)
        n = {}
        for t in S2.tasks():
            n[len(t["levels"])] = n.get(len(t["levels"]), 0) + 1
        print("tasks by number of levels:", n)
    elif a.stage == "dry":
        out = Path(a.out or f"/tmp/eq8_s5_br_dry_{time.strftime('%Y%m%d_%H%M%S')}")
        if out.exists() and any(out.iterdir()):
            raise SystemExit("dry run refused: the output folder is not empty (no mixing of old and new replicates)")
        if out.resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dry run must be written outside results/")
        out.mkdir(parents=True, exist_ok=True)
        use_dry_seeds()
        setup()
        np.savez(out / "GENERATOR_DRY.npz", **B1.generator(S2.synthetic_response(S, DRY_SYNTH), S))
        S2.power(out, a.procs, out / "GENERATOR_DRY.npz", a.limit)
        for level in S2.PRIMARY + S2.SECONDARY:
            s = S2.summarize_level(out, level, True)
            print(level, json.dumps({k: s[k] for k in ("O1", "fit_access") if k in s}, default=float)[:400])
    elif a.stage == "freeze":
        setup()
        freeze(a.approval)
    elif a.stage == "precheck":
        S2.precheck(a.procs)
    elif a.stage == "power":
        verify_receipt()
        pre = json.loads(S2.PRECHECK.read_text())
        if not pre["proceed"]:
            raise SystemExit("S5-Br power refused: the precheck found no calibrated hemisphere")
        S2.power(OUT, a.procs, S2.GENERATOR)
    elif a.stage == "summary":
        verify_receipt()
        check_replicates(OUT)
        pre = json.loads(S2.PRECHECK.read_text())
        cal = {lv: pre["levels"][lv]["calibrated"] for lv in S2.PRIMARY}
        for level in S2.PRIMARY + S2.SECONDARY:
            s = S2.summarize_level(OUT, level, cal.get(level))
            print(level, json.dumps({k: s[k] for k in ("O1", "O2", "fit_access") if k in s}, default=float)[:1500])
    elif a.stage == "fit":
        verify_receipt()
        check_replicates(OUT)
        S2.fit()


if __name__ == "__main__":
    main()
