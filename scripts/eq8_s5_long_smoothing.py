#!/usr/bin/env python3
"""Equation (8), step S5: the two forms with a LONG Savitzky-Golay smoothing of T, as in the SINDy reconstruction of the
MWO repository (SG over 49 months, order 3, on the signed series; docs/SINDY_PROTOCOL_S0.md there). Post hoc. Decided by
Gianluca on 23 Dec 2026: "S5 con SSN primario e Br (no controllo)".

Design SSN (this file): the machinery of step S2 (scripts/eq8_s2_ssn_forms.py, frozen) imported UNCHANGED, with these
run-time substitutions only: monthly predictors (A = s * SG_W^(p)(s sqrt SSN), Adot = s * SG_W^(p)'(s sqrt SSN), s the
time sign of S1/S2: the sign is applied BEFORE the filter, through the minima), the sample (months with complete windows
for all the columns used), sensitivity levels (other windows and orders on the same rows), seeds, paths and receipts.
Rules: docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING_DRAFT.md (draft; a frozen copy is written before any run on the observed
response).

  selftest | audit --out DIR | timing | dry --out DIR [--limit N] | freeze --approval TEXT | precheck | power |
  summary | fit
"""

import os
import sys

if any(a in sys.argv[1:2] for a in ("dry", "power", "precheck", "timing")):   # one BLAS thread per worker
    os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")

import argparse
import json
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_s2_ssn_forms as S2  # noqa: E402  (imports B1, the runner, C1 and S1 unchanged)

B1, E, S1, C1 = S2.B1, S2.E, S2.S1, S2.C1
S = S2.S
PROTOCOL = Path("docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md")
OUT = Path("results/EQ8_SSN/S5_LONG")
SEED = 45_200_000                     # 45_000_000-45_099_999 burnt by the first dry run (Codex S5_R3)
SEED_BOOT_STAB = 45_299_000

# primary smoothing and the sensitivities (protocol § 2); "after": sign applied after smoothing the unsigned amplitude
PRIMARY_SG = dict(window=49, order=3, sign="before")
SENSITIVITIES = {"SG13": dict(window=13, order=3, sign="before"), "SG25": dict(window=25, order=3, sign="before"),
                 "SG49o2": dict(window=49, order=2, sign="before"), "SG49after": dict(window=49, order=3, sign="after"),
                 "SG7": dict(window=7, order=2, sign="after")}                       # SG7 = the predictors of S2
CURRENT = dict(PRIMARY_SG)


def sg_coeffs(cfg):
    return (savgol_coeffs(cfg["window"], cfg["order"], deriv=0, use="dot"),
            savgol_coeffs(cfg["window"], cfg["order"], deriv=1, delta=S1.DAYS_PER_MONTH, use="dot"))


def sg_full(values, coeffs):
    """Savitzky-Golay value only where the whole window is finite (S1 rule), any odd window."""
    half = (len(coeffs) - 1) // 2
    out = np.full(len(values), np.nan)
    for k in range(half, len(values) - half):
        w = values[k - half:k + half + 1]
        if np.isfinite(w).all():
            out[k] = coeffs @ w
    return out


def monthly_columns(raw, cfg=None):
    """Per hemisphere and month: A = s * SG(s sqrt SSN) (sign before the filter) or SG(sqrt SSN) (sign after), Adot per
    day likewise, memories M_kappa of sqrt SSN (unchanged from S2). With A = s * T_s the signed columns of S2
    (time sign * A) are the smoothed signed series T_s itself."""
    cfg = CURRENT if cfg is None else cfg
    c0, c1 = sg_coeffs(cfg)
    out = {}
    for h in "NS":
        root = np.sqrt(raw[h].clip(lower=0))
        s = S2.time_sign(raw[h].index.to_numpy())
        if cfg["sign"] == "before":
            v = (s * root).to_numpy()
            A, Ad = s * sg_full(v, c0), s * sg_full(v, c1)
        else:
            A, Ad = sg_full(root.to_numpy(), c0), sg_full(root.to_numpy(), c1)
        df = pd.DataFrame(dict(A=A, Adot=Ad), index=raw[h].index)
        for k in E.KAPPAS:
            df[f"M{k}"] = E.memory(root, k).to_numpy()
        out[h] = df
    return out


S2.monthly_columns = monthly_columns            # S2.predictor_table reads the module global


class SensLevel(S2.Level):
    """Same rows as a primary level, predictors from another smoothing (sensitivity, protocol § 2)."""

    def __init__(self, cfg, *a, **k):
        super().__init__(*a, **k)
        self.cfg = cfg

    def predictors(self, raw):
        saved = dict(CURRENT)
        CURRENT.clear()
        CURRENT.update(self.cfg)
        try:
            return S2.predictor_table(raw, self)
        finally:
            CURRENT.clear()
            CURRENT.update(saved)


def supported_months(raw):
    """Months (per hemisphere) where every column used by the models is defined for the primary and for every
    sensitivity: T0..T6 (lags of A), R7 (Adot), memories."""
    ok = {}
    for h in "NS":
        good = None
        for cfg in [PRIMARY_SG] + list(SENSITIVITIES.values()):
            c = monthly_columns(raw, cfg)[h]
            cols = [c.A.shift(l) for l in E.LAGS] + [c.Adot] + [c[f"M{k}"] for k in E.KAPPAS]
            g = pd.concat(cols, axis=1).notna().all(axis=1)
            good = g if good is None else good & g
        ok[h] = set(good.index[good.to_numpy()])
    return ok


def load_regions_supported():
    """The frozen R1 sample restricted to the regions whose month is supported in their hemisphere (index kept: the
    position in the full sample, used to select the observed response)."""
    full = S2_LOAD()
    ok = supported_months(S2.ssn_raw())
    keep = np.array([m in ok[h] for m, h in zip(full.month, full.hemisphere)])
    S["full_index"] = np.flatnonzero(keep)
    return full[keep].reset_index(drop=True)


S2_LOAD = S2.load_regions


def response(regions):
    """Observed e_i (C1 export, full frozen sample), restricted to the supported regions. Read after the freeze only."""
    y = C1.observed_response(S2_LOAD())
    return y[S["full_index"]]


def cr_supported(lv, P):
    return P.notna().all(axis=1).to_numpy()


def setup():
    regions = load_regions_supported()
    raw = S2.ssn_raw()
    lv = {"R1": S2.Level("R1", regions), "MONTH_N": S2.Level("MONTH", regions, ("N",)),
          "MONTH_S": S2.Level("MONTH", regions, ("S",)), "MONTH": S2.Level("MONTH", regions)}
    cr0 = S2.Level("CR_CELLS", regions)
    Pc = cr0.predictors(raw)
    for cfg in SENSITIVITIES.values():
        Pc = Pc.join(SensLevel(cfg, "CR_CELLS", regions).predictors(raw), rsuffix="_x")
    bad = {(int(c), h) for c, h, ok in zip(cr0.cr, cr0.hemisphere, Pc.notna().all(axis=1)) if not ok}
    lv["CR_CELLS"] = S2.Level("CR_CELLS", regions, exclude=bad) if bad else cr0
    for name, cfg in SENSITIVITIES.items():
        for h in "NS":
            lv[f"{name}_{h}"] = SensLevel(cfg, "MONTH", regions, (h,))
    P = {k: v.predictors(raw) for k, v in lv.items()}
    for k, p in P.items():
        if not p.notna().all().all():
            raise SystemExit(f"S5: missing predictors at level {k} (common sample not complete)")
    S.update(regions=regions, raw=raw, lv=lv, P=P, ref=E.reference(lv["R1"], P["R1"]), dropped=0,
             masks={k: S2.train_masks(v) for k, v in lv.items()}, cr_cells_excluded=sorted(bad))
    return S


SENS_LEVELS = tuple(f"{n}_{h}" for n in SENSITIVITIES for h in "NS")

# run-time substitutions in the imported S2 and B1 modules (files unchanged)
S2.PROTOCOL, S2.OUT = PROTOCOL, OUT
S2.RECEIPT, S2.GENERATOR, S2.PRECHECK = OUT / "FREEZE_S5.json", OUT / "GENERATOR_S5.npz", OUT / "PRECHECK_S5.json"
S2.REPLICATES = "REPLICATES_S5.jsonl"
S2.SEED, S2.SEED_BOOT_STAB = SEED, SEED_BOOT_STAB
B1.SEED, B1.SEED_BOOT_STAB = SEED, SEED_BOOT_STAB
S2.SECONDARY = ("MONTH", "CR_CELLS", "R1") + SENS_LEVELS
S2.setup, S2.response, S2.load_regions = setup, response, load_regions_supported
N_EXPECTED = None                                    # fixed in the protocol after the audit (§ 1)


def audit():
    S_ = setup()
    out = dict(levels={}, ref=S_["ref"], cr_cells_excluded=S_["cr_cells_excluded"], regions=len(S_["regions"]))
    for k, lv in S_["lv"].items():
        blocks = {}
        e18 = E.eq_design(lv, S_["P"][k])
        groups = [j for j in range(lv.C.shape[1]) if set(np.unique(lv.C[:, j])) <= {0.0, 1.0}]
        for b, (test, train) in S_["masks"][k].items():
            blocks[str(b)] = dict(n_test=int(test.sum()), n_train=int(train.sum()),
                                  rank_C=int(np.linalg.matrix_rank(lv.C[train])),
                                  rank_E19=int(np.linalg.matrix_rank(e18["E19"][train])),
                                  intercepts_supported=bool(all(lv.C[train][:, j].sum() > 0 for j in groups)))
        full = [b for b, v in blocks.items() if v["rank_C"] == lv.C.shape[1] and v["rank_E19"] == e18["E19"].shape[1]
                and v["intercepts_supported"]]
        P = S_["P"][k]
        T, R = P["T0"].to_numpy(), P[f"R{E.W}"].to_numpy()
        out["levels"][k] = dict(rows=len(lv.rows), columns=int(lv.C.shape[1]), rank=int(np.linalg.matrix_rank(lv.C)),
                                blocks_full_rank=len(full), blocks_total=len(blocks),
                                months=[S1.month_label(int(lv.month.min())), S1.month_label(int(lv.month.max()))]
                                if k != "CR_CELLS" else [int(lv.cr.min()), int(lv.cr.max())],
                                corr_T2_Tdot2=float(np.corrcoef(T ** 2, R ** 2)[0, 1]),
                                T_quantiles=np.quantile(np.abs(T), [0.05, 0.5, 0.95]).tolist(),
                                Tdot_per_year_quantiles=(np.quantile(np.abs(R), [0.05, 0.5, 0.95]) * 365.25).tolist(),
                                negative_A_rows=int(np.sum(T < 0)))
    out["window_overlap"] = window_overlap(S_)
    return out


def window_overlap(S_, half_months=24):
    """Protocol § 6: mean fraction of the centred SG49 window (+-24 months) of the test rows that falls inside the test
    block, per primary level (descriptive)."""
    res = {}
    for k in S2.PRIMARY:
        lv = S_["lv"][k]
        fr = []
        for b, (test, _) in S_["masks"][k].items():
            lo, hi = lv.month[test].min(), lv.month[test].max()
            for m in lv.month[test]:
                w = np.arange(m - half_months, m + half_months + 1)
                fr.append(float(np.mean((w >= lo) & (w <= hi))))
        res[k] = dict(mean=float(np.mean(fr)), min=float(np.min(fr)), max=float(np.max(fr)))
    return res


def selftest():
    # sign before the filter on an exact cubic: SG of any window/order >= 3 reproduces it and its derivative
    m = S1.GRID_M
    i = np.arange(len(m), dtype=float)
    q = 3 + 0.02 * i - 1e-5 * i ** 2 + 1e-8 * i ** 3
    raw = {h: pd.Series(q ** 2, index=m) for h in "NS"}
    s = S2.time_sign(m)
    for cfg in [PRIMARY_SG, SENSITIVITIES["SG13"]]:
        half = (cfg["window"] - 1) // 2
        cols = monthly_columns(raw, cfg)["N"]
        # inside a constant-sign stretch the signed filter equals the filter of q (times s, undone by A = s * ...)
        same = np.array([np.all(s[max(0, k - half):k + half + 1] == s[k]) for k in range(len(m))])
        sel = same & np.isfinite(cols.A.to_numpy())
        assert sel.sum() > 100
        assert np.allclose(cols.A.to_numpy()[sel], q[sel])
        dq = (0.02 - 2e-5 * i + 3e-8 * i ** 2) / S1.DAYS_PER_MONTH
        assert np.allclose(cols.Adot.to_numpy()[sel], dq[sel])
    # SG7 sensitivity = the S2 predictors (order 2, sign after)
    S2_cols = S2_MONTHLY(raw)["N"]
    c7 = monthly_columns(raw, SENSITIVITIES["SG7"])["N"]
    assert np.allclose(c7.A.to_numpy(), S2_cols.A.to_numpy(), equal_nan=True)
    assert np.allclose(c7.Adot.to_numpy(), S2_cols.Adot.to_numpy(), equal_nan=True)
    # across a sign change the signed filter is smooth through zero; the unsigned one is not
    v = np.abs(np.sin(np.pi * i / 132.0)) * 10
    rawz = {h: pd.Series(v ** 2, index=m) for h in "NS"}
    before = monthly_columns(rawz, PRIMARY_SG)["N"]
    assert np.isfinite(before.A.to_numpy()).sum() > 200
    # seeds: inside the reserved range, unique, disjoint from S2
    ts = list(S2.tasks())
    seeds = [t["seed"] for t in ts]
    assert len(seeds) == len(set(seeds)) and min(seeds) >= SEED and max(seeds) <= SEED_BOOT_STAB - 1
    assert B1.SEED == SEED and S2.SEED == SEED
    assert all(a["levels"][:2] == S2.PRIMARY for a in ts)
    print("S5 selftest OK", dict(tasks=len(ts), with_secondaries=sum(len(t["levels"]) > 2 for t in ts)))


def _orig_monthly_columns(raw):
    """The S2 function, re-implemented from its source for the selftest comparison (S2's own is replaced at run time)."""
    out = {}
    for h in "NS":
        root = np.sqrt(raw[h].clip(lower=0))
        out[h] = pd.DataFrame(dict(A=S1.sg_complete(root.to_numpy(), S1.SG0),
                                   Adot=S1.sg_complete(root.to_numpy(), S1.SG1)), index=raw[h].index)
    return out


S2_MONTHLY = _orig_monthly_columns


# ----------------------------------------------------------------------------- crossed truth (protocol § 3)

CROSS_SEED = 45_290_000
CROSS = "REPLICATES_S5_CROSS.jsonl"
DRY_SEED = 91_000_000                 # dry run and timing: replicates 91_000_000 + ..., crossed 91_090_000 + ..., synthetic
DRY_SYNTH = 91_099_500                # response 91_099_500; never production seeds (Codex S5_R2, point 1)
REGISTRY = Path("docs/SEED_REGISTRY.md")
REGISTRY_KEY = "45_200_000–45_299_999"


def use_dry_seeds():
    """Dry run and timing: move the replicate, crossed and O2-bootstrap seeds out of the production range."""
    global CROSS_SEED
    S2.SEED = B1.SEED = DRY_SEED
    S2.SEED_BOOT_STAB = B1.SEED_BOOT_STAB = DRY_SEED + 99_000
    CROSS_SEED = DRY_SEED + 90_000


def cross_tasks():
    dyn = [{"kind": "M2", "delta": d} for d in B1.DELTAS]
    for j, t in enumerate(B1.NULLS + dyn):
        for r in range(100):
            yield dict(slot=300 + j, truth=t, variant={}, node=B1.CENTRAL, phase="ver",
                       levels=S2.PRIMARY + S2.SECONDARY, seed=CROSS_SEED + 100 * j + r)


def truth_sg7():
    """R1 predictors and reference of the SG7 smoothing of S2 on the same regions (truth of the crossed slots)."""
    lv7 = SensLevel(SENSITIVITIES["SG7"], "R1", S["regions"])
    P7 = lv7.predictors(S["raw"])
    return P7, E.reference(lv7, P7)


def one_cross(t):
    """B1.one with the true denominator built from the SG7 predictors; the fit uses each level's own predictors and the
    reference of the primary (as in the main battery)."""
    rng = np.random.default_rng(t["seed"])
    gen = S["gen"]
    P_main, ref_main = S["P"]["R1"], S["ref"]
    S["P"]["R1"], S["ref"] = S["P7_R1"], S["ref7"]
    try:
        mu = B1.mean_for(t["truth"], gen, S)
        tau_true = B1.tau_true_of(t["truth"], S["ref"])
    finally:
        S["P"]["R1"], S["ref"] = P_main, ref_main
    y = mu + B1.noise(rng, gen, S, t["node"], t["variant"])
    out = dict(slot=t["slot"], phase=t["phase"], seed=t["seed"], node=t["node"], truth=t["truth"], variant=t["variant"],
               truth_predictors="SG7")
    for level in t["levels"]:
        lv = S["lv"][level]
        out[level] = B1.procedure(lv.aggregate(y), lv, S["P"][level], S["ref"], S["masks"][level], tau_true, y)
    return out


def _init_cross(gen_file):
    S2._init(gen_file)
    S["P7_R1"], S["ref7"] = truth_sg7()


def run_cross(out, procs, gen_file, limit=None):
    from multiprocessing import Pool
    rep = out / CROSS
    done = {json.loads(l)["seed"] for l in rep.read_text().splitlines()} if rep.is_file() else set()
    todo = [t for t in cross_tasks() if t["seed"] not in done]
    if limit is not None:
        todo = [t for t in todo if (t["seed"] - CROSS_SEED) % 100 < limit]
    t0 = time.time()
    print(f"cross: {len(done)} done, {len(todo)} to run", flush=True)
    with Pool(procs, initializer=_init_cross, initargs=(str(gen_file),)) as pool, rep.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(one_cross, todo, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            if (i + 1) % 100 == 0:
                print(f"cross {i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)


def summarize_cross(out):
    """O1 counts of the slots 0-8 under both truths (SG49: main battery; SG7: crossed slots 300-308), each level with its
    own calibrated O1 threshold at the central node. Descriptive (protocol § 3)."""
    rows = [json.loads(l) for l in (out / CROSS).read_text().splitlines()]
    rows += [dict(r, slot=300 + r["slot"], truth_predictors="SG49")
             for r in map(json.loads, (out / S2.REPLICATES).read_text().splitlines())
             if r["phase"] == "ver" and r["slot"] <= 8 and r["node"] == B1.CENTRAL]
    res = {}
    for level in S2.PRIMARY + S2.SECONDARY:
        f = out / f"SUMMARY_S2_{level}.json"
        if not f.is_file():
            continue
        ctx = B1.ctx_of(json.loads(f.read_text()))
        res[level] = {}
        thr = ctx["thr"][B1.CENTRAL]["O1"]             # fixed central threshold (protocol § 3), no adaptive node
        for slot in sorted({r["slot"] for r in rows}):
            for tp in ("SG49", "SG7"):
                xs = [r[level] for r in rows if r["slot"] == slot and r["truth_predictors"] == tp and level in r]
                if not xs:
                    continue
                k = sum(bool(x["O1"] > thr) for x in xs)
                lo, hi = E.wilson(k, len(xs))
                res[level][f"{slot - 300}_{tp}"] = dict(truth=next(r["truth"] for r in rows if r["slot"] == slot),
                                                        truth_predictors=tp, n=len(xs), O1=k, rate=k / len(xs),
                                                        wilson=[lo, hi])
    (out / "SUMMARY_S5_CROSS.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


# ----------------------------------------------------------------------------- freeze

RECEIPT = S2.RECEIPT
STAGE = "EQ8_S5_LONG_SMOOTHING_SSN"


def inputs():
    return [PROTOCOL, Path("scripts/eq8_s5_long_smoothing.py")] + S2_INPUTS()[1:]


S2_INPUTS = S2.inputs


KEYS = OUT / "KEYS_S5.csv"


def keys_table():
    """Frozen keys: the member regions (HARPNUM, T_REC) and the cell of every level (protocol § 1)."""
    S_ = setup()
    reg = S_["regions"]
    out = []
    for k, lv in S_["lv"].items():
        if lv.kind == "R1":
            out.append(pd.DataFrame(dict(level=k, HARPNUM=reg.HARPNUM, T_REC=reg.T_REC, cell="")))
            continue
        tkey = "month" if lv.kind == "MONTH" else "cr"
        m = reg.loc[lv.reg_index]
        cell = (lv.rows[tkey].astype(str) + lv.rows.hemisphere).to_numpy()[lv.member]
        out.append(pd.DataFrame(dict(level=k, HARPNUM=m.HARPNUM.to_numpy(), T_REC=m.T_REC.to_numpy(), cell=cell)))
    return pd.concat(out, ignore_index=True)


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("S5 freeze requires the final protocol and an approval")
    C1.verify_receipt()
    S1.check_silso_sha()
    OUT.mkdir(parents=True, exist_ok=True)
    with KEYS.open("x") as fh:
        keys_table().to_csv(fh, index=False)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage=STAGE, approval=approval, seed_base=SEED, seed_cross=CROSS_SEED,
                       seed_boot_stab=SEED_BOOT_STAB, primary=PRIMARY_SG, sensitivities=SENSITIVITIES,
                       keys_sha256=S2.sha(KEYS), sha256={str(p): S2.sha(p) for p in inputs()}), fh, indent=1,
                  ensure_ascii=False)
        fh.write("\n")


BASE_KEYS = {"slot", "phase", "seed", "node", "truth", "variant", "truth_predictors"}


def check_replicates(out):
    """Completeness and uniqueness of the production replicates (main battery AND the 900 crossed ones) before any summary
    or fit; every seed must carry the slot, phase, node, truth, variant and levels of its task (Codex S5_R2/R3)."""
    for name, tasks in ((S2.REPLICATES, list(S2.tasks())), (CROSS, list(cross_tasks()))):
        f = out / name
        if not f.is_file():
            raise SystemExit(f"S5 refused: {name} missing")
        rows = [json.loads(l) for l in f.read_text().splitlines()]
        seeds = [r["seed"] for r in rows]
        want = {t["seed"]: t for t in tasks}
        if len(seeds) != len(set(seeds)) or set(seeds) != set(want):
            raise SystemExit(f"S5 refused: {name} incomplete or duplicated ({len(seeds)} rows, {len(want)} expected)")
        for r in rows:
            t = want[r["seed"]]
            if (r.get("truth_predictors") != "SG7") if name == CROSS else ("truth_predictors" in r):
                raise SystemExit(f"S5 refused: {name} seed {r['seed']} has truth_predictors {r.get('truth_predictors')}")
            if (r["slot"], r["phase"], r["node"], r["truth"], r["variant"]) != (t["slot"], t["phase"], t["node"],
                                                                              t["truth"], t["variant"]) \
                    or set(r) - BASE_KEYS != set(t["levels"]):
                raise SystemExit(f"S5 refused: {name} seed {r['seed']} does not match its task")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("S5 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if not str(r.get("approval", "")).strip() or REGISTRY_KEY not in REGISTRY.read_text():
        raise SystemExit("S5 refused: approval missing or seeds not registered in docs/SEED_REGISTRY.md")
    if (r.get("stage") != STAGE or r.get("sha256") != {str(p): S2.sha(p) for p in inputs()}
            or r.get("keys_sha256") != S2.sha(KEYS)):
        raise SystemExit("S5 refused: receipt or fingerprints differ")
    if not pd.read_csv(KEYS, keep_default_na=False).astype(str).equals(keys_table().astype(str)):
        raise SystemExit("S5 refused: the frozen keys differ from the rebuilt sample")
    C1.verify_receipt()
    S1.check_silso_sha()


S2.inputs, S2.verify_receipt, S2.freeze = inputs, verify_receipt, freeze


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", choices=("selftest", "audit", "timing", "dry", "freeze", "precheck", "power", "cross",
                                     "summary", "fit"))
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
        (out / "AUDIT_S5.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps({k: {kk: v[kk] for kk in ("rows", "rank", "blocks_full_rank", "blocks_total", "months",
                                                    "corr_T2_Tdot2", "negative_A_rows")}
                          for k, v in res["levels"].items()}, default=float))
        print("regions", res["regions"], "CR cells excluded", len(res["cr_cells_excluded"]))
    elif a.stage == "timing":
        use_dry_seeds()
        setup()
        S["gen"] = B1.generator(S2.synthetic_response(S, DRY_SYNTH), S)
        S["P7_R1"], S["ref7"] = truth_sg7()
        for t in [t for t in S2.tasks({1})][:1] + [t for t in S2.tasks({7})][:1] + [t for t in S2.tasks({141})][:1]:
            t0 = time.time()
            B1.one(t)
            print(f"slot {t['slot']} levels {len(t['levels'])}: {time.time() - t0:.1f} s", flush=True)
        t = next(cross_tasks())
        t0 = time.time()
        one_cross(t)
        print(f"cross slot {t['slot']} levels {len(t['levels'])}: {time.time() - t0:.1f} s", flush=True)
        n = {}
        for t in S2.tasks():
            n[len(t["levels"])] = n.get(len(t["levels"]), 0) + 1
        print("tasks by number of levels:", n, "cross:", sum(1 for _ in cross_tasks()))
    elif a.stage == "dry":
        out = Path(a.out or f"/tmp/eq8_s5_dry_{time.strftime('%Y%m%d_%H%M%S')}")
        if out.exists() and any(out.iterdir()):
            raise SystemExit("dry run refused: the output folder is not empty (no mixing of old and new replicates)")
        if out.resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dry run must be written outside results/")
        out.mkdir(parents=True, exist_ok=True)
        use_dry_seeds()
        setup()
        np.savez(out / "GENERATOR_DRY.npz", **B1.generator(S2.synthetic_response(S, DRY_SYNTH), S))
        S2.power(out, a.procs, out / "GENERATOR_DRY.npz", a.limit)
        run_cross(out, a.procs, out / "GENERATOR_DRY.npz", a.limit)
        for level in S2.PRIMARY + S2.SECONDARY:
            s = S2.summarize_level(out, level, True)          # dry run: no precheck, declared as calibrated
            print(level, json.dumps({k: s[k] for k in ("O1", "fit_access") if k in s}, default=float)[:400])
        print(json.dumps(summarize_cross(out), default=float)[:2000])
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "precheck":
        S2.precheck(a.procs)
    elif a.stage == "power":
        verify_receipt()
        pre = json.loads(S2.PRECHECK.read_text())
        if not pre["proceed"]:
            raise SystemExit("S5 power refused: the precheck found both hemispheres not calibrated")
        S2.power(OUT, a.procs, S2.GENERATOR)
    elif a.stage == "cross":
        verify_receipt()
        run_cross(OUT, a.procs, S2.GENERATOR)
    elif a.stage == "summary":
        verify_receipt()
        check_replicates(OUT)
        pre = json.loads(S2.PRECHECK.read_text())
        cal = {lv: pre["levels"][lv]["calibrated"] for lv in S2.PRIMARY}
        for level in S2.PRIMARY + S2.SECONDARY:
            s = S2.summarize_level(OUT, level, cal.get(level))
            print(level, json.dumps({k: s[k] for k in ("O1", "O2", "fit_access") if k in s}, default=float)[:1500])
        if (OUT / CROSS).is_file():
            summarize_cross(OUT)
    elif a.stage == "fit":
        verify_receipt()
        check_replicates(OUT)
        S2.fit()


if __name__ == "__main__":
    main()
