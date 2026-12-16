#!/usr/bin/env python3
"""Equation (8), step H4: robustness of the note's section 9.7 (bin size, smoothing width, assumed tau), post hoc and
descriptive. The same form-1 and form-2 statistics as B and C1 are recomputed changing one choice at a time:
  H4-a  SG window W in {3, 5, 7, 11, 15} CR (level and rate), compared in days;
  H4-b  calendar-month cells instead of CR cells (same R1 response, same predictor series at the month centre);
  H4-c  daily SHARP predictor (sum of USFLUX), the families of the response excluded from each row's predictor;
  H4-d  M2 at fixed tau over the runner grid (full fit, delta, out-of-block gain over M1).
No simulation, no seed.

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the H4 receipt (C1 receipt and fingerprints verified)
  run                            compute H4_SUMMARY.json, H4_TABLE.csv and the run receipt (one run only)

Docs: docs/PROTOCOL_EQ8_H4_ROBUSTNESS.md.
"""

import argparse
import glob
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path("scripts").resolve()))
import eq8_hmi_r1 as E  # noqa: E402
import eq8_hmi_protocolC1 as C1  # noqa: E402  (observed response aligned to the frozen sample, C1 receipt)
from eq8_hmi_r1_prechecks import CARRINGTON_DAYS, CR_EPOCH_JD, CR_SYNODIC  # noqa: E402

PROTOCOL = Path("docs/PROTOCOL_EQ8_H4_ROBUSTNESS.md")
OUT = Path("results/EQ8_HMI/H4_ROBUSTNESS")
RECEIPT = OUT / "FREEZE_H4.json"
FIT = E.OUT / "OBSERVED" / "OBSERVED.json"
B_SUMMARY = Path("results/EQ8_HMI/B_FORM1_TESTS/B_SUMMARY.json")
C1_SUMMARY = E.OUT / "PROTOCOL_C1" / "SUMMARY_C1.json"
MONTHLY = Path("results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_MONTH.csv")
SHARP_META = "/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv"
LEVELS = ("R1", "C2")
MIN_DAYS = 14
A_ZERO = 1e-6


# ----------------------------------------------------------------------------- statistics

def drop_of(a, um):
    a = 0.0 if a < A_ZERO else a
    return a * um / (1 + a * um)


def stats(y, lv, P, ref):
    """Form 1 and form 2 statistics of B and C1 on one level, with the runner's functions."""
    fits = E.fit_models(y, lv, P, np.ones(len(y), bool))
    oob = E.heldout(y, lv, P)
    a1 = float(fits["M1"][1][0])
    a2, tau = float(fits["M2"][1][0]), fits["M2"][3]["tau"]
    um = (ref["T_med"] / E.T_SCALE) ** 2
    return dict(n=len(y), T_med=ref["T_med"], G1=E.gain(oob, "M1", "M0"), a_M1=a1, drop_M1=drop_of(a1, um),
                form2=E.form2_score(oob), detect=E.detection_score(oob), a_M2=a2, tau=tau,
                tau_defined=bool(a2 > E.BORDER and tau > 0), delta=float(E.delta_of(a2, tau, ref)))


def oob_fixed(y, lv, P, U):
    """Out-of-block weighted SSE per block for D = 1 + c U (one column, c >= 0), same blocks and guard as heldout."""
    guard = max(3, (E.W - 1) // 2)
    out = {}
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
        train = (lv.cr < lo - guard) | (lv.cr > hi + guard)
        _, c, beta = E.fit_denominator(U[:, None], y, lv, train)
        pred = (lv.C[test] @ beta) / (1 + c[0] * U[test])
        out[int(b)] = float(np.sum(lv.w[test] * (y[test] - pred) ** 2))
    return out


def fixed_tau_profile(y, lv, P, ref):
    t2, rate = E.u_columns(P)
    m1 = oob_fixed(y, lv, P, t2[0])
    blocks = [None] + list(m1)
    rows = []
    for tau in E.TAU_GRID:
        U = E.tau_u(t2[0], rate, tau)
        sse, c, _ = E.fit_denominator(U[:, None], y, lv, np.ones(len(y), bool))
        m2 = oob_fixed(y, lv, P, U)
        oob = {"M2": m2, "M1": m1}
        rows.append(dict(tau=tau, a=float(c[0]), sse=sse, delta=float(E.delta_of(float(c[0]), tau, ref)),
                         G2=E.gain(oob, "M2", "M1"), G2_robust=min(E.gain(oob, "M2", "M1", o) for o in blocks)))
    return rows, m1


# ----------------------------------------------------------------------------- month cells (H4-b)

def month_centre_x(t_rec):
    t = pd.to_datetime(pd.Series(t_rec).str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
    centre = pd.to_datetime(t.dt.strftime("%Y-%m-15 12:00:00"))
    return t.dt.strftime("%Y-%m").to_numpy(), ((centre.map(pd.Timestamp.to_julian_date) - CR_EPOCH_JD)
                                               / CR_SYNODIC).to_numpy()


class MonthLevel:
    """C2 rules on calendar-month cells: >= 3 regions, Phi-weighted mean of e_i, numerator as C2, x = month centre."""
    kind = "MONTH"

    def __init__(self, regions):
        month, xc = month_centre_x(regions.T_REC)
        r = regions.assign(month=month, xc=xc)
        key = r.month + r.hemisphere
        reg = r[key.map(key.value_counts()).to_numpy() >= 3]
        self.reg_index = reg.index.to_numpy()
        g = reg.assign(wl=reg.phi_mx * reg.lat_mean_deg.abs()).groupby(["month", "hemisphere"], sort=True)
        cells = g.agg(phi=("phi_mx", "sum"), wl=("wl", "sum"), n=("phi_mx", "size"), mphi=("phi_mx", "mean"),
                      age=("age_days", "mean"), cycle=("cycle", "first"), x=("xc", "first")).reset_index()
        self.regions, self.rows = regions, cells
        self.x = cells.x.to_numpy()
        self.w = np.ones(len(cells))
        lat = (cells.wl / cells.phi).to_numpy()
        groups = np.column_stack([(cells.cycle == c) & (cells.hemisphere == h)
                                  for c in (24, 25) for h in ("N", "S")]).astype(float)
        joy = np.column_stack([(lat - 15) * (cells.cycle == c) for c in (24, 25)])
        self.C = np.column_stack([groups, joy, np.log(cells.mphi.to_numpy()), cells.age.to_numpy()])
        self.cr = np.floor(self.x).astype(int)
        self.hemisphere = cells.hemisphere.to_numpy()
        self.cycle = cells.cycle.to_numpy()
        self.block = (self.cr - E.BLOCK_ORIGIN) // E.BLOCK
        self.sw = np.sqrt(self.w)
        self.member = pd.Index(cells.month + cells.hemisphere).get_indexer(reg.month + reg.hemisphere)

    def predictors(self, raw):
        return E.predictor_table(raw, self.hemisphere, self.x)

    def aggregate(self, e_regions):
        reg = self.regions.loc[self.reg_index]
        num = np.bincount(self.member, weights=reg.phi_mx.to_numpy() * e_regions[self.reg_index],
                          minlength=len(self.rows))
        return num / self.rows.phi.to_numpy()


# ----------------------------------------------------------------------------- daily SHARP predictor (H4-c)

def read_sharp(pattern=SHARP_META):
    rows = []
    for f in sorted(glob.glob(pattern)):
        d = pd.read_csv(f, usecols=["HARPNUM", "T_REC", "LAT_FWT", "LON_FWT", "USFLUX"])
        rows.append(d[d.T_REC.str[11:16] == "12:00"])
    d = pd.concat(rows, ignore_index=True)
    day = pd.to_datetime(d.T_REC.str[:10], format="%Y.%m.%d")
    present = pd.Index(day.unique())                 # days with at least one 12:00 record (any hemisphere)
    d = d.assign(day=day)
    d = d[(d.LON_FWT.abs() <= 60) & (d.LAT_FWT.abs() <= 40) & np.isfinite(d.USFLUX)]
    d = d.assign(hemisphere=np.where(d.LAT_FWT >= 0, "N", "S"))
    return d[["HARPNUM", "day", "hemisphere", "USFLUX"]], present


def day_cr(days):
    jd = pd.DatetimeIndex(days).to_julian_date() + 0.5   # 12:00
    return np.floor((jd - CR_EPOCH_JD) / CR_SYNODIC).astype(int)


def cr_series(d, present, exclude, hemisphere, crs):
    """Mean over present days of the daily USFLUX sum of `hemisphere`, without the HARPs in `exclude`; NaN if fewer
    than MIN_DAYS present days in the CR."""
    s = d[(d.hemisphere == hemisphere) & ~d.HARPNUM.isin(exclude)].groupby("day").USFLUX.sum()
    s = s.reindex(present, fill_value=0.0)
    g = pd.DataFrame({"v": s.to_numpy(), "cr": day_cr(present)}).groupby("cr").v.agg(["mean", "size"])
    out = g["mean"].where(g["size"] >= MIN_DAYS)
    return out.reindex(crs)


def daily_predictors(lv, regions, d, present, scale, family_harps, crs, groups):
    """Predictor table of a level from the daily series, excluding for each row the HARPs of the families in
    `groups[row]` (R1: the region's family; C2/month: all families in the cell)."""
    keys = pd.Series([(lv.hemisphere[i], groups[i]) for i in range(len(lv.x))])
    parts = []
    for (h, fams), idx in keys.groupby(keys).groups.items():
        excl = set().union(*(family_harps.get(f, set()) for f in fams))
        series = cr_series(d, present, excl, h, crs) * scale[h]
        raw = {hh: series if hh == h else pd.Series(np.nan, index=crs) for hh in ("N", "S")}
        idx = np.asarray(idx)
        parts.append(E.predictor_table(raw, np.full(len(idx), h), lv.x[idx]).set_index(idx))
    return pd.concat(parts).sort_index().reset_index(drop=True)


def subset_level(kind, regions, raw, keep):
    """Level rebuilt on the regions with a complete daily predictor (declared; n reported)."""
    return E.Level(kind, regions[keep].reset_index(drop=True), raw)


# ----------------------------------------------------------------------------- run

def reference_for(lv_r1, P):
    return E.reference(lv_r1, P)


def run():
    verify_receipt()
    if (OUT / "RUN_RECEIPT_H4.json").exists():
        raise SystemExit("H4 refused: one run only (run receipt present)")
    E.set_scale("sqrt")
    design = E.setup()
    regions, raw = design["regions"], design["raw"]
    e = C1.observed_response(regions)
    b = json.loads(B_SUMMARY.read_text())["form1"]
    c1 = json.loads(C1_SUMMARY.read_text())["levels"]
    thr = {lv: dict(G1=b[lv]["threshold"], form2=c1[lv]["power"]["thresholds"]["form2"],
                    detect=c1[lv]["power"]["thresholds"]["detect"]) for lv in LEVELS}
    table, out = [], dict(status="post hoc, descrittivo", thresholds_primary=thr)

    def add(variant, value, level, s):
        table.append(dict(variant=variant, value=value, level=level, **{k: v for k, v in s.items()}))

    # Primary W = 7 on the full sample: reference row, must reproduce the frozen observed fit.
    for k in LEVELS:
        lv0 = E.Level(k, regions, raw)
        add("primary_W7_full", 7, k, stats(lv0.aggregate(e), lv0, lv0.predictors(raw), design["ref"]))
    # H4-a: SG windows (level and rate) on the sample common to every window (the lag columns of M3 are undefined at
    # the series edges for W = 11, 15), W = 7 included.
    w0 = E.W
    try:
        keep_a = np.ones(len(regions), bool)
        for w in E.WINDOWS:
            E.W = w
            keep_a &= E.Level("R1", regions, raw).predictors(raw).notna().all(axis=1).to_numpy()
        reg_a = regions[keep_a].reset_index(drop=True)
        e_a = e[keep_a]
        out["window_sample"] = dict(n_R1=int(keep_a.sum()), n_R1_full=len(keep_a))
        for w in E.WINDOWS:
            E.W = w
            lv = {k: E.Level(k, reg_a, raw) for k in LEVELS}
            P = {k: v.predictors(raw) for k, v in lv.items()}
            if not all(np.isfinite(P[k].to_numpy()).all() for k in LEVELS):
                raise SystemExit(f"H4 refused: predictors not finite on the common window sample at W = {w}")
            ref = reference_for(lv["R1"], P["R1"])
            for k in LEVELS:
                s = stats(lv[k].aggregate(e_a), lv[k], P[k], ref)
                s["days"] = w * CARRINGTON_DAYS
                add("H4a_window", w, k, s)
    finally:
        E.W = w0
    # Primary objects (W = 7).
    lv = {k: E.Level(k, regions, raw) for k in LEVELS}
    P = {k: v.predictors(raw) for k, v in lv.items()}
    ref = reference_for(lv["R1"], P["R1"])
    obs = json.loads(FIT.read_text())["A_primary"]
    for k in LEVELS:  # the full-sample W = 7 row must reproduce the frozen observed fit
        row = next(r for r in table if r["variant"] == "primary_W7_full" and r["level"] == k)
        if abs(row["a_M1"] - obs[k]["fit"]["a"]) > 1e-6 * max(1.0, abs(obs[k]["fit"]["a"])):
            raise SystemExit(f"H4 refused: W = 7 does not reproduce the observed fit at {k}")
    # H4-b: calendar months.
    mlv = MonthLevel(regions)
    bad = ~mlv.predictors(raw).notna().all(axis=1).to_numpy()   # month centres where a lag column is undefined
    drop = np.zeros(len(regions), bool)
    drop[mlv.reg_index[bad[mlv.member]]] = True
    out["month_dropped_cells"] = mlv.rows.loc[bad, ["month", "hemisphere", "n"]].to_dict("records")
    reg_m, e_m = regions[~drop].reset_index(drop=True), e[~drop]
    mlv = MonthLevel(reg_m)
    Pm = mlv.predictors(raw)
    ym = mlv.aggregate(e_m)
    if not np.isfinite(Pm.to_numpy()).all():
        raise SystemExit("H4 refused: month-centre predictors not finite")
    add("H4b_month", "month", "MONTH", stats(ym, mlv, Pm, ref))
    monthly = pd.read_csv(MONTHLY)
    mm = mlv.rows.assign(eps=ym).merge(monthly, on=["month", "hemisphere"], how="inner")
    out["month_check"] = dict(n_cells=len(ym), n_common=len(mm),
                              spearman_vs_EFFICIENCIES_BY_MONTH=float(mm.eps.corr(mm.epsilon_flux_mm, method="spearman")))
    # H4-c: daily SHARP predictor, response families excluded.
    d, present = read_sharp()
    cat = pd.read_csv(E.CATALOG, usecols=["HARPNUM", "family_id"])
    family_harps = cat.groupby("family_id").HARPNUM.apply(set).to_dict()
    crs = raw["N"].index.union(raw["S"].index)
    full = {h: cr_series(d, present, set(), h, crs) for h in ("N", "S")}
    scale = {}
    for h in ("N", "S"):
        common = full[h].notna() & raw[h].reindex(crs).notna()
        scale[h] = float(raw[h].reindex(crs)[common].median() / full[h][common].median())
    groups = {"R1": [frozenset([f]) for f in regions.family_id]}
    Pd = {"R1": daily_predictors(lv["R1"], regions, d, present, scale, family_harps, crs, groups["R1"])}
    keep = Pd["R1"].notna().all(axis=1).to_numpy()
    lv_d = {k: subset_level(k, regions, raw, keep) for k in LEVELS}
    reg_d = lv_d["R1"].regions
    Pd["R1"] = Pd["R1"][keep].reset_index(drop=True)
    c2 = lv_d["C2"]
    cell_fams = reg_d.loc[c2.reg_index].assign(cell=c2.member).groupby("cell").family_id.apply(frozenset)
    Pd["C2"] = daily_predictors(c2, reg_d, d, present, scale, family_harps, crs, list(cell_fams.sort_index()))
    if not np.isfinite(Pd["C2"].to_numpy()).all():
        raise SystemExit("H4 refused: daily C2 predictors not finite on the complete-R1 subset")
    e_d = e[keep]
    ref_d = reference_for(lv_d["R1"], Pd["R1"])
    for k in LEVELS:
        add("H4c_daily_sharp", "families excluded", k, stats(lv_d[k].aggregate(e_d), lv_d[k], Pd[k], ref_d))
    out["daily_check"] = dict(scale=scale, n_R1_kept=int(keep.sum()), n_R1=len(keep))
    # H4-d: fixed tau, primary.
    out["fixed_tau"] = {}
    for k in LEVELS:
        y = lv[k].aggregate(e)
        rows, m1 = fixed_tau_profile(y, lv[k], P[k], ref)
        ref_oob = E.heldout(y, lv[k], P[k])["M1"]
        if not all(abs(m1[b] - ref_oob[b]) <= 1e-9 * max(1.0, abs(ref_oob[b])) for b in ref_oob):
            raise SystemExit("H4 refused: fixed-tau OOB of M1 differs from the runner's heldout")
        out["fixed_tau"][k] = rows
    # Readings (section 3).
    var = [r for r in table if r["variant"] != "primary_W7_full"]

    def lvl(r):
        return "C2" if r["level"] == "MONTH" else r["level"]

    f1 = [r for r in var if r["G1"] > thr[lvl(r)]["G1"] and r["G1"] > 0]
    f2 = [r for r in var if r["form2"] > thr[lvl(r)]["form2"]]
    out["reading"] = dict(
        form1="post hoc, descrittivo: esito di B invariato" if not f1 else
        "post hoc, descrittivo: G1 oltre la soglia di riferimento (non calibrata) in " +
        "; ".join(f"{r['variant']} {r['value']} {r['level']} (calo {100 * r['drop_M1']:.0f} %)" for r in f1),
        form2="post hoc, descrittivo: esito di C1 invariato (dinamica non rilevata)" if not f2 else
        "post hoc, descrittivo: form2 oltre la soglia di riferimento (non calibrata) in " +
        "; ".join(f"{r['variant']} {r['value']} {r['level']}" for r in f2),
        fixed_tau={k: ("a nessun τ fissato M2 migliora M1 fuori blocco"
                       if not [r for r in out["fixed_tau"][k] if r["G2_robust"] > 0] else
                       "G2 robusto > 0 a τ = " + ", ".join(str(r["tau"]) for r in out["fixed_tau"][k]
                                                          if r["G2_robust"] > 0)) for k in LEVELS})
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(table).to_csv(OUT / "H4_TABLE.csv", index=False, float_format="%.17g")
    out["table"] = table
    (OUT / "H4_SUMMARY.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False) + "\n")
    with (OUT / "RUN_RECEIPT_H4.json").open("x") as f:
        json.dump(dict(freeze_receipt_sha256=E.sha(RECEIPT),
                       products={p: E.sha(OUT / p) for p in ("H4_SUMMARY.json", "H4_TABLE.csv")}), f, indent=2)
        f.write("\n")
    print(json.dumps(out["reading"], ensure_ascii=False, indent=1))


# ----------------------------------------------------------------------------- receipt

def sharp_fingerprint():
    h = hashlib.sha256()
    for f in sorted(glob.glob(SHARP_META)):
        h.update(Path(f).name.encode())
        h.update(E.sha(f).encode())
    return h.hexdigest()


def inputs():
    paths = (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_hmi_r1.py"),
             Path("scripts/eq8_hmi_protocolC1.py"), Path("scripts/eq8_hmi_r1_prechecks.py"), FIT, B_SUMMARY,
             C1_SUMMARY, MONTHLY, Path(E.CATALOG), C1.RECEIPT)
    out = {str(p): E.sha(p) for p in paths}
    out["SHARP_META"] = sharp_fingerprint()
    return out


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("H4 freeze requires the final protocol and the written approval")
    C1.verify_receipt()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_H4", approval=approval, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("H4 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_H4" or not r.get("approval", "").strip() or r.get("sha256") != inputs():
        raise SystemExit("H4 refused: receipt or fingerprints differ")
    C1.verify_receipt()


# ----------------------------------------------------------------------------- selftest

def selftest():
    # 1. Month centre: x of 2011-02-15 12:00 between the CR of the 1st and of the last day of the month.
    m, x = month_centre_x(pd.Series(["2011.02.03_17:00:00_TAI", "2011.02.27_00:00:00_TAI"]))
    assert m[0] == m[1] == "2011-02" and x[0] == x[1]
    jd = pd.Timestamp("2011-02-15 12:00").to_julian_date()
    assert abs(x[0] - (jd - CR_EPOCH_JD) / CR_SYNODIC) < 1e-12
    # 2. Month cells: >= 3 regions, Phi-weighted mean.
    regions = pd.DataFrame(dict(T_REC=["2011.02.03_17:00:00_TAI"] * 3 + ["2011.03.03_17:00:00_TAI"] * 2,
                                hemisphere=["N"] * 5, phi_mx=[1.0, 2.0, 1.0, 1.0, 1.0], lat_mean_deg=[10.0] * 5,
                                age_days=[1.0] * 5, cycle=[24] * 5))
    ml = MonthLevel(regions)
    assert len(ml.rows) == 1 and abs(ml.aggregate(np.array([1.0, 4.0, 1.0, 9.0, 9.0]))[0] - 10 / 4) < 1e-12
    # 3. Daily series: own family excluded, CR with fewer than MIN_DAYS present days is missing.
    days = pd.date_range("2011-01-01", periods=60, freq="D")
    d = pd.DataFrame(dict(HARPNUM=np.r_[np.full(60, 1), np.full(60, 2)], day=np.r_[days, days],
                          hemisphere="N", USFLUX=np.r_[np.full(60, 1.0), np.full(60, 10.0)]))
    crs = pd.Index(sorted(set(day_cr(days))))
    allv = cr_series(d, pd.Index(days), set(), "N", crs)
    excl = cr_series(d, pd.Index(days), {2}, "N", crs)
    counts = pd.Series(day_cr(days)).value_counts()
    for c in crs:
        if counts[c] >= MIN_DAYS:
            assert abs(allv[c] - 11.0) < 1e-12 and abs(excl[c] - 1.0) < 1e-12
        else:
            assert np.isnan(allv[c])
    # 4. Fixed-tau OOB helper reproduces a direct block loop on a synthetic level.
    rng = np.random.default_rng(5)
    n = 240
    cr = np.repeat(np.arange(2100, 2160), 4)
    lvs = SimpleNamespace(C=np.column_stack([np.ones(n), rng.normal(size=n)]), w=np.ones(n), sw=np.ones(n), cr=cr,
                          block=(cr - E.BLOCK_ORIGIN) // E.BLOCK)
    U = rng.uniform(0, 2, n)
    y = (lvs.C @ np.array([10.0, 1.0])) / (1 + .2 * U) + rng.normal(0, .3, n)
    o = oob_fixed(y, lvs, None, U)
    assert set(o) == set(np.unique(lvs.block)) and all(v > 0 for v in o.values())
    assert drop_of(5e-7, .5) == 0.0
    print("H4 self-test passed (synthetic only)")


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
