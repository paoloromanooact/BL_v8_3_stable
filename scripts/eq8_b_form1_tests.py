#!/usr/bin/env python3
"""Equation (8), step B: form 1 (M1 vs M0 out of block, threshold from the C1 M0 nulls) and the note's tests 2, 3, 4
with intervals and reading rules fixed before the recomputation (post hoc: the observed responses were read on 14 Dec).

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the B receipt (needs the finished C1 run and its summary)
  run                            compute B_SUMMARY.json and the run receipt (one run only)

Docs: docs/PROTOCOL_EQ8_B_FORM1_TESTS234.md.
"""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path("scripts").resolve()))
import eq8_hmi_r1 as E  # noqa: E402
import eq8_hmi_r1_observed as O  # noqa: E402
import eq8_hmi_protocolC1 as C1  # noqa: E402
import eq8_arise_efficiency_e1 as E1  # noqa: E402  (moving-block bootstrap and percentile interval)

PROTOCOL = Path("docs/PROTOCOL_EQ8_B_FORM1_TESTS234.md")
OUT = Path("results/EQ8_HMI/B_FORM1_TESTS")
RECEIPT = OUT / "FREEZE_B.json"
OBS = E.OUT / "OBSERVED"
ROWS_R1, ROWS_C2, FIT = OBS / "ROWS_R1_sqrt_masked.csv", OBS / "ROWS_C2_sqrt_masked.csv", OBS / "OBSERVED.json"
C1_DIR = E.OUT / "PROTOCOL_C1"
SEED = 37_510_000
N_BOOT = 2000
FP_MAX = 0.10


# ----------------------------------------------------------------------------- data

def level_frames():
    """R1 rows (region e_i, Phi weights) and C2 cells (eq. 13 rebuilt from the R1 rows via c2_cell)."""
    r1 = pd.read_csv(ROWS_R1)
    if not np.allclose(r1.weight, r1.phi_mx / r1.phi_mx.mean()):
        raise ValueError("R1 weight column is not Phi / mean(Phi)")
    r1 = r1.assign(y=r1.response_e_mm, w=r1.weight)
    keys = pd.read_csv(ROWS_C2)
    g = r1[r1.c2_cell >= 0].assign(pe=lambda t: t.phi_mx * t.response_e_mm).groupby("c2_cell")
    eps = (g.pe.sum() / g.phi_mx.sum()).sort_index()
    if len(eps) != len(keys) or not (eps.index.to_numpy() == np.arange(len(keys))).all():
        raise ValueError("C2 cells do not match the c2_cell index of the R1 rows")
    c2 = keys.assign(y=eps.to_numpy(), w=1.0)
    return {"R1": r1, "C2": c2}


# ----------------------------------------------------------------------------- statistics

def test2_grid(df):
    """note_test2 grid: T0 quartiles, |R7| quartiles within each (duplicates dropped); weighted means per cell."""
    d = df.assign(tq=pd.qcut(df.T0, 4, labels=False))
    d["rq"] = d.groupby("tq").R7.transform(lambda s: pd.qcut(s.abs(), 4, labels=False, duplicates="drop"))
    return {(int(a), int(b)): float(np.average(g.y, weights=g.w)) for (a, b), g in d.dropna(subset=["rq"]).groupby(["tq", "rq"])}


def d2(df):
    try:
        grid = test2_grid(df)
    except ValueError:
        return np.nan  # duplicate T0 quartile edges: degenerate
    diffs = []
    for tq in range(4):
        cells = sorted(b for a, b in grid if a == tq)
        if len(cells) < 4:
            return np.nan
        diffs.append(grid[(tq, cells[-1])] - grid[(tq, cells[0])])
    return float(np.mean(diffs))


def test4_pairs(df):
    """note_test4: per CR and hemisphere |R7| simple mean, e weighted mean; one N-S pair per CR with its outcome
    (+1 concordant, -1 discordant, 0 tie)."""
    d = df.assign(yw=df.y * df.w, r=df.R7.abs())
    g = d.groupby(["cr", "hemisphere"]).agg(yw=("yw", "sum"), w=("w", "sum"), r=("r", "mean"))
    cell = pd.DataFrame({"e": g.yw / g.w, "r": g.r}).unstack("hemisphere").dropna()
    rN, rS, eN, eS = cell[("r", "N")], cell[("r", "S")], cell[("e", "N")], cell[("e", "S")]
    conc = ((rN > rS) & (eN < eS)) | ((rN < rS) & (eN > eS))
    disc = ((rN > rS) & (eN > eS)) | ((rN < rS) & (eN < eS))
    return pd.DataFrame(dict(cr=cell.index.to_numpy(), outcome=np.where(conc, 1, np.where(disc, -1, 0))))


def test4_counts(df):
    o = test4_pairs(df).outcome
    return int((o == 1).sum()), int((o == -1).sum())


def f4_pairs(pairs):
    """F4 over a (possibly resampled) table of pairs: every drawn pair counts, ties excluded (Codex, 15/12)."""
    conc, disc = int((pairs.outcome == 1).sum()), int((pairs.outcome == -1).sum())
    return conc / (conc + disc) if conc + disc else np.nan


def f4(df):
    return f4_pairs(test4_pairs(df))


def ratio_gain(sse_a, sse_b):
    return 1 - sse_a.sum() / sse_b.sum()


def block_ratio_interval(sse_a, sse_b, k):
    """Paired resampling of the occupied out-of-block blocks; ratio of sums (descriptive, fits fixed)."""
    rng = np.random.default_rng(SEED + 100 * k)
    n = len(sse_a)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    with np.errstate(divide="ignore", invalid="ignore"):
        vals = 1 - sse_a[idx].sum(axis=1) / sse_b[idx].sum(axis=1)
    finite = np.isfinite(vals)
    deg = int((~finite).sum())
    iv = E1.interval(vals[finite])
    return dict(interval=iv, degenerate=deg, degenerate_over_1pct=deg > .01 * N_BOOT,
                status="valutato" if iv is not None else "non valutabile")


def moving_block(df, statistic, k, calendar):
    """Moving blocks of 12 consecutive CR on the level's full calendar (first..last CR of the level, gaps included), all
    rows of the drawn CR, every draw counted; degenerate replicates dropped and counted."""
    rng = np.random.default_rng(SEED + 100 * k)
    grid = np.arange(calendar[0], calendar[1] + 1)
    n_blocks = int(np.ceil(len(grid) / E1.BLOCK))
    d = df.reset_index(drop=True)
    by_cr = pd.Series(np.arange(len(d))).groupby(d.cr.to_numpy()).apply(np.asarray).to_dict()
    vals, degenerate = [], 0
    for _ in range(N_BOOT):
        starts = rng.integers(0, len(grid) - E1.BLOCK + 1, size=n_blocks)
        idx = np.concatenate([by_cr.get(c, np.empty(0, int)) for s0 in starts for c in grid[s0:s0 + E1.BLOCK]]).astype(int)
        v = statistic(d.iloc[idx]) if len(idx) else np.nan
        if not np.isfinite(v):
            degenerate += 1
            continue
        vals.append(v)
    return E1.interval(np.asarray(vals)), degenerate


def direction(iv, null, low_means):
    """'coerente con la previsione' when the interval lies on the predicted side of `null`."""
    if iv is None:
        return "non valutabile"
    lo, hi = iv
    predicted_low = low_means == "prediction_below"
    if (hi < null) if predicted_low else (lo > null):
        return "coerente con la previsione"
    if (lo > null) if predicted_low else (hi < null):
        return "opposto"
    return "indeciso"


# ----------------------------------------------------------------------------- test 3 (per-block copy of note_test3)

def test3_blocks():
    """Same procedure as O.note_test3 (amendment B), returning out-of-block SSE per block for T, chi, T_chi (all rows)."""
    E.set_scale("sqrt")
    design = E.setup()
    lv = design["lv"]["R1"]
    P = lv.predictors(design["raw"])
    resp = O.read_response(design["regions"])
    _, Rs = E.signed_columns(lv, P)
    T = P["T0"].to_numpy() / E.T_SCALE
    designs = {"T": np.column_stack([lv.C, T]), "chi": np.column_stack([lv.C, Rs]), "T_chi": np.column_stack([lv.C, T, Rs])}
    fam = design["regions"].family_id.to_numpy()
    groups = (pd.Series(lv.cycle.astype(str)) + lv.hemisphere).to_numpy()
    guard = max(3, (E.W - 1) // 2)
    per_block = {k: [] for k in designs}
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
        train = ((lv.cr < lo - guard) | (lv.cr > hi + guard)) & ~np.isin(fam, fam[test])
        res = np.full(len(lv.cr), np.nan)
        for gname in np.unique(groups):
            gi = groups == gname
            ref = train & gi & (resp["hale"] == 1)
            x = resp["xjoy"][ref]
            if len(x) >= O.JOY_MIN and np.dot(x, x) > 0:
                slope = np.dot(x, resp["alpha"][ref]) / np.dot(x, x)
                res[gi] = resp["alpha"][gi] - slope * resp["xjoy"][gi]
        ev = test & np.isfinite(res)
        fit = train & np.isfinite(res)
        if not ev.any() or fit.sum() < lv.C.shape[1] + 3:
            continue
        for k, X in designs.items():
            beta = E.sse_for(np.ones(len(res)), np.nan_to_num(res), lv, fit, X)[1]
            per_block[k].append(float(np.sum(lv.w[ev] * (res[ev] - X[ev] @ beta) ** 2)))
    return {k: np.asarray(v) for k, v in per_block.items()}


# ----------------------------------------------------------------------------- run

def form1(level, observed, records, summary_c1):
    blocks = observed[level]["blocks"]["sse"]
    keys = sorted(blocks["M0"], key=int)
    m0 = np.array([blocks["M0"][b] for b in keys])
    m1 = np.array([blocks["M1"][b] for b in keys])
    g_obs = ratio_gain(m1, m0)

    def g(r):
        o = r["levels"][level]["oob_total"]
        return 1 - o["M1"] / o["M0"]

    cal = [g(r) for r in records if r["slot"] == 0 and r["phase"] == "cal"]
    ver0 = [g(r) for r in records if r["slot"] == 0 and r["phase"] == "ver"]
    ver1 = [g(r) for r in records if r["slot"] == 1 and r["phase"] == "ver"]
    if (len(cal), len(ver0), len(ver1)) != (199, 200, 200):
        raise ValueError("C1 replicates for slots 0 and 1 are incomplete")
    thr = E.q95(cal)

    def rule(v):
        return v > thr and v > 0

    fp = sum(rule(v) for v in ver0)
    pw = sum(rule(v) for v in ver1)
    lv = summary_c1["levels"][level]
    calibrated = bool(lv["reproduction"]["calibrated"] and lv["adequacy"]["calibrated"])
    fp_wilson = E.wilson(fp, 200)
    if not calibrated:
        reading = "non calibrato"
    elif fp_wilson[1] > FP_MAX:
        reading = "soglia non verificata"
    else:
        reading = "M1 migliora su M0" if rule(g_obs) else "M1 non migliora su M0"
    return dict(G1=g_obs, threshold=thr, false_positive=dict(k=fp, n=200, wilson=fp_wilson),
                power_M1_10pct=dict(k=pw, n=200, wilson=E.wilson(pw, 200)), c1_calibrated=calibrated,
                n_blocks=len(keys), G1_descriptive=block_ratio_interval(m1, m0, 6 if level == "R1" else 7),
                reading="post hoc: " + reading)


def run():
    verify_receipt()
    existing = [k for k in ("B_SUMMARY.json", "RUN_RECEIPT_B.json") if (OUT / k).exists()]
    if existing:
        raise SystemExit(f"B refused: products already exist ({', '.join(existing)})")
    try:
        with (OUT / "RUN_STARTED_B").open("x") as marker:
            marker.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("B refused: a run was already started (RUN_STARTED_B)") from None
    observed = json.loads(FIT.read_text())["A_primary"]
    records = [json.loads(line) for line in (C1_DIR / "REPLICATES.jsonl").read_text().splitlines()]
    summary_c1 = json.loads((C1_DIR / "SUMMARY_C1.json").read_text())
    frames = level_frames()
    out = dict(status="post hoc, non cieco", form1={}, test2={}, test4={})
    for k, level in enumerate(("R1", "C2")):
        df = frames[level]
        out["form1"][level] = form1(level, observed, records, summary_c1)
        # Test 2: the recomputed grid must reproduce the frozen descriptive output.
        grid = test2_grid(df)
        frozen = observed[level]["note_test2"]["by_T_and_rate_quartile"]
        if not all(np.isclose(grid[(int(key[1]), int(key[4]))], v["mean"]) for key, v in frozen.items()):
            raise ValueError(f"{level}: test-2 grid differs from OBSERVED.json")
        calendar = (int(df.cr.min()), int(df.cr.max()))
        iv, deg = moving_block(df, d2, 1 + k, calendar)
        out["test2"][level] = dict(D2=d2(df), interval=iv, degenerate=deg, degenerate_over_1pct=deg > .01 * N_BOOT,
                                   reading="post hoc: " + direction(iv, 0.0, "prediction_below"))
        # Test 4: counts must reproduce the frozen descriptive output.
        conc, disc = test4_counts(df)
        t4 = observed[level]["note_test4"]
        if (conc, disc) != (t4["concordant"], t4["discordant"]):
            raise ValueError(f"{level}: test-4 counts differ from OBSERVED.json")
        iv, deg = moving_block(test4_pairs(df), f4_pairs, 4 + k, calendar)
        out["test4"][level] = dict(concordant=conc, discordant=disc, F4=f4(df), interval=iv, degenerate=deg,
                                   degenerate_over_1pct=deg > .01 * N_BOOT,
                                   reading="post hoc: " + direction(iv, 0.5, "prediction_above"))
    sse = test3_blocks()
    frozen3 = observed["R1"]["note_test3"]["all"]["sse"]
    if not all(np.isclose(sse[key].sum(), frozen3[key]) for key in sse):
        raise ValueError("Test-3 block SSE totals differ from OBSERVED.json")
    rng_k = 3
    g3, g3b = ratio_gain(sse["chi"], sse["T"]), ratio_gain(sse["T_chi"], sse["T"])
    b3 = block_ratio_interval(sse["chi"], sse["T"], rng_k)
    b3b = block_ratio_interval(sse["T_chi"], sse["T"], rng_k + 10)
    iv3, iv3b = b3["interval"], b3b["interval"]

    def read3(iv, good, bad):
        if iv is None:
            return "post hoc: non valutabile"
        return "post hoc: " + (good if iv[0] > 0 else bad if iv[1] < 0 else "indeciso")

    out["test3"] = dict(n_blocks=len(sse["T"]),
                        G3=dict(value=g3, interval=iv3, degenerate=b3["degenerate"],
                                degenerate_over_1pct=b3["degenerate_over_1pct"], reading=read3(iv3, "residui di Joy descritti meglio da χ che da T",
                                                                      "descritti meglio da T")),
                        G3_incremental=dict(value=g3b, interval=iv3b, degenerate=b3b["degenerate"],
                                            degenerate_over_1pct=b3b["degenerate_over_1pct"],
                                            reading=read3(iv3b, "χ aggiunge capacità predittiva a T", "χ peggiora")))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "B_SUMMARY.json").write_text(json.dumps(out, indent=2, default=float) + "\n")
    with (OUT / "RUN_RECEIPT_B.json").open("x") as f:
        json.dump(dict(freeze_receipt_sha256=E.sha(RECEIPT), products={"B_SUMMARY.json": E.sha(OUT / "B_SUMMARY.json")}),
                  f, indent=2)
        f.write("\n")
    print(json.dumps({k: {lv: v.get("reading") for lv, v in out[k].items()} for k in ("form1", "test2", "test4")}
                     | {"test3": out["test3"]["G3"]["reading"]}, ensure_ascii=False))


# ----------------------------------------------------------------------------- receipt

def inputs():
    paths = (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_hmi_r1.py"),
             Path("scripts/eq8_hmi_r1_observed.py"), Path("scripts/eq8_hmi_protocolC1.py"),
             Path("scripts/eq8_arise_efficiency_e1.py"), ROWS_R1, ROWS_C2, FIT, C1.RECEIPT,
             C1_DIR / "META.json", C1_DIR / "REPLICATES.jsonl", C1_DIR / "SUMMARY_C1.json")
    return {str(p): E.sha(p) for p in paths}


def verify_c1_inputs():
    receipt = json.loads(C1.RECEIPT.read_text())["sha256"]
    for p in (ROWS_R1, ROWS_C2, FIT):
        if receipt.get(str(p)) != E.sha(p):
            raise SystemExit(f"B refused: {p} differs from the C1 receipt")
    # Test 3 rereads the catalogue, the common sample and the masked activity through E.setup(): only these three files
    # are checked against the stage-A receipt (verify_stage_a would also demand the modules loaded by B; Codex, 15/12).
    stage_a = json.loads(E.STAGE_A.read_text())["sha256"]
    for f in (E.CATALOG, E.COMMON, E.MASKED):
        if stage_a.get(f) != E.sha(f):
            raise SystemExit(f"B refused: {f} differs from the stage-A receipt")
    # C1 run bound to its receipt, complete schedule with unique seeds (Codex, 15/12).
    meta = json.loads((C1_DIR / "META.json").read_text())
    if meta != dict(receipt_sha256=E.sha(C1.RECEIPT), paired_replicates=C1.C_PAIRED):
        raise SystemExit("B refused: the C1 run is not bound to the C1 receipt")
    C1.read_replicates(C1_DIR / "REPLICATES.jsonl", complete=True)


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file() or not (C1_DIR / "SUMMARY_C1.json").is_file():
        raise SystemExit("B freeze requires the final protocol, Gianluca's approval and the finished C1 summary")
    verify_c1_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_B", approval=approval, seed_base=SEED, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("B refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_B" or not r.get("approval", "").strip() or r.get("seed_base") != SEED or r.get("sha256") != inputs():
        raise SystemExit("B refused: receipt or fingerprints differ")
    verify_c1_inputs()


# ----------------------------------------------------------------------------- selftest

def selftest():
    rng = np.random.default_rng(3)
    n = 800
    cr = np.repeat(np.arange(2100, 2200), 8)
    T0 = rng.uniform(1, 3, n)
    R7 = rng.normal(0, 1, n)
    hemi = np.tile(["N", "S"], n // 2)
    # Efficiency suppressed by |R7| at fixed T: D2 < 0 and F4 > 0.5 expected.
    y = 10 - 3 * np.abs(R7) + rng.normal(0, 1, n)
    df = pd.DataFrame(dict(cr=cr, T0=T0, R7=R7, hemisphere=hemi, y=y, w=1.0))
    assert d2(df) < -2
    assert f4(df) > .6
    cal = (2100, 2199)
    iv, deg = moving_block(df, d2, 90, cal)
    assert deg == 0 and iv[1] < 0 and direction(iv, 0.0, "prediction_below") == "coerente con la previsione"
    flat = df.assign(y=rng.normal(size=n))
    iv, _ = moving_block(flat, d2, 91, cal)
    assert direction(iv, 0.0, "prediction_below") in ("indeciso", "opposto")  # no effect: not 'coerente'
    # Pairs table without pairs at the calendar edges: the grid still spans the whole level calendar.
    pairs_inner = pd.DataFrame(dict(cr=np.arange(2110, 2190), outcome=np.tile([1, -1, 1, 0], 20)))
    iv, deg = moving_block(pairs_inner, f4_pairs, 94, cal)
    assert iv is not None and deg < 50
    # The calendar matters: 20 pairs in the middle of a 200-CR calendar. Restricted to the pairs, every replicate holds
    # 2 blocks x 12 = 24 rows; on the full calendar (17 blocks over 189 origins) the replicate size varies widely.
    few = pd.DataFrame(dict(cr=np.arange(2190, 2210), outcome=1))
    iv_pairs, _ = moving_block(few, lambda x: float(len(x)), 95, (2190, 2209))
    iv_full, _ = moving_block(few, lambda x: float(len(x)), 95, (2100, 2299))
    assert iv_pairs == [24.0, 24.0] and iv_full[0] < 15 and iv_full[1] > 30
    pairs = pd.DataFrame(dict(cr=[2100, 2101, 2102], outcome=[1, -1, 0]))
    assert f4_pairs(pairs) == .5
    assert abs(f4_pairs(pairs.iloc[[0, 0, 1]]) - 2 / 3) < 1e-12  # the pair of CR 2100 drawn twice counts twice
    assert direction([.55, .7], .5, "prediction_above") == "coerente con la previsione"
    assert direction([.3, .45], .5, "prediction_above") == "opposto"
    a, b = np.array([1.0, 2.0, 3.0]), np.array([2.0, 2.0, 4.0])
    assert abs(ratio_gain(a, b) - (1 - 6 / 8)) < 1e-12
    r = block_ratio_interval(a, b, 92)
    assert r["degenerate"] == 0 and r["interval"][0] <= ratio_gain(a, b) <= r["interval"][1]
    assert block_ratio_interval(np.zeros(3), np.zeros(3), 93)["interval"] is None
    print("B self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "freeze", "run"))
    parser.add_argument("--approval", default="")
    args = parser.parse_args()
    if args.mode == "selftest":
        selftest()
    elif args.mode == "freeze":
        freeze(args.approval)
    else:
        run()


if __name__ == "__main__":
    main()
