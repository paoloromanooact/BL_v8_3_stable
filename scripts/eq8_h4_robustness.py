#!/usr/bin/env python3
"""Equation (8), step H4: robustness of the note's section 9.7 (bin size, smoothing width, assumed tau), post hoc and
descriptive. The same form-1 and form-2 statistics as B and C1 are recomputed changing one choice at a time:
  H4-a  SG window W in {3, 5, 7, 11, 15} CR (level, rate and guard), compared in days, plus the same at the fixed
        primary guard (3 CR);
  H4-b  calendar-month cells instead of CR cells (same R1 response, same predictor series at the month centre, guard on
        the CRs of the member regions), plus CR and month cells on the same regions;
  H4-c  daily SHARP predictor (sum of USFLUX), the families of the response excluded from each row's predictor, plus
        T_syn on the same rows and cells;
  H4-d  M2 at fixed tau over the runner grid (full fit, delta, out-of-block gain over M1).
No simulation, no seed.

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the H4 receipt (C1 receipt, B run receipt and fingerprints verified)
  run                            compute H4_SUMMARY.json, H4_TABLE.csv and the run receipt (one run only)
  dryrun --out <dir>             full path on a RANDOM synthetic response (no observed response), outside results/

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
B_DIR = Path("results/EQ8_HMI/B_FORM1_TESTS")
B_SUMMARY, B_FREEZE, B_RUN = B_DIR / "B_SUMMARY.json", B_DIR / "FREEZE_B.json", B_DIR / "RUN_RECEIPT_B.json"
C1_SUMMARY = E.OUT / "PROTOCOL_C1" / "SUMMARY_C1.json"
C1_META, C1_REPLICATES = C1_SUMMARY.with_name("META.json"), C1_SUMMARY.with_name("REPLICATES.jsonl")
MONTHLY = Path("results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_MONTH.csv")
SHARP_META = "/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv"
LEVELS = ("R1", "C2")
MIN_DAYS = 14
A_ZERO = 1e-6
GUARD_PRIMARY = 3


# ----------------------------------------------------------------------------- statistics

def drop_of(a, um):
    a = 0.0 if a < A_ZERO else a
    return a * um / (1 + a * um)


def runner_guard():
    return max(3, (E.W - 1) // 2)


def train_mask(b, guard, lo_cr, hi_cr):
    """Training rows for test block b: the whole CR span [lo_cr, hi_cr] of a row lies outside the block widened by
    the guard."""
    lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
    return (np.asarray(hi_cr) < lo - guard) | (np.asarray(lo_cr) > hi + guard)


def heldout_span(y, lv, P, guard=None, lo_cr=None, hi_cr=None):
    """E.heldout with an explicit guard and, for month cells, the CR span of the member regions: a row enters the
    training set only if its whole span lies outside the test block widened by the guard. With guard = runner_guard()
    and lo_cr = hi_cr = lv.cr it is E.heldout (checked in run and selftest)."""
    guard = runner_guard() if guard is None else guard
    lo_cr = lv.cr if lo_cr is None else lo_cr
    hi_cr = lv.cr if hi_cr is None else hi_cr
    C = lv.C
    names = ("M0", "M1", "M2", "M2b", "M3", "M4", "M5", "Mchi")
    out = {n: {} for n in names}
    lin = E.eq_design(lv, P, C)
    out.update({k: {} for k in lin})
    for b in np.unique(lv.block):
        test = lv.block == b
        train = train_mask(b, guard, lo_cr, hi_cr)
        fits = E.fit_models(y, lv, P, train, C)
        for n in names:
            s, params, beta, extra = fits[n]
            pred = (C[test] @ beta) / E.denominator(n, params, extra, P)[test]
            out[n][int(b)] = float(np.sum(lv.w[test] * (y[test] - pred) ** 2))
        for k, X in lin.items():
            beta = E.sse_for(np.ones(len(y)), y, lv, train, X)[1]
            out[k][int(b)] = float(np.sum(lv.w[test] * (y[test] - X[test] @ beta) ** 2))
    return out


def stats(y, lv, P, ref, **cv):
    """Form 1 and form 2 statistics of B and C1 on one level, with the runner's functions."""
    fits = E.fit_models(y, lv, P, np.ones(len(y), bool))
    oob = heldout_span(y, lv, P, **cv)
    a1 = float(fits["M1"][1][0])
    a2, tau = float(fits["M2"][1][0]), fits["M2"][3]["tau"]
    um = (ref["T_med"] / E.T_SCALE) ** 2
    return dict(n=len(y), T_med=ref["T_med"], guard=cv.get("guard") or runner_guard(), G1=E.gain(oob, "M1", "M0"),
                sse_M1=float(fits["M1"][0]), oob_M1=float(sum(oob["M1"].values())),
                a_M1=a1, drop_M1=drop_of(a1, um), form2=E.form2_score(oob), detect=E.detection_score(oob), a_M2=a2,
                tau=tau, tau_defined=bool(a2 > E.BORDER and tau > 0), delta=float(E.delta_of(a2, tau, ref)))


def oob_fixed(y, lv, U, guard=None):
    """Out-of-block weighted SSE per block for D = 1 + c U (one column, c >= 0), same blocks and guard as heldout."""
    guard = runner_guard() if guard is None else guard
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
    m1 = oob_fixed(y, lv, t2[0])
    blocks = [None] + list(m1)
    rows = []
    for tau in E.TAU_GRID:
        U = E.tau_u(t2[0], rate, tau)
        sse, c, _ = E.fit_denominator(U[:, None], y, lv, np.ones(len(y), bool))
        oob = {"M2": oob_fixed(y, lv, U), "M1": m1}
        rows.append(dict(tau=tau, a=float(c[0]), sse=sse, delta=float(E.delta_of(float(c[0]), tau, ref)),
                         G2=E.gain(oob, "M2", "M1"), G2_robust=min(E.gain(oob, "M2", "M1", o) for o in blocks)))
    return rows, m1


# ----------------------------------------------------------------------------- month cells (H4-b)

def month_centre_x(t_rec):
    if len(t_rec) == 0:
        return np.empty(0, object), np.empty(0)
    t = pd.to_datetime(pd.Series(t_rec).str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
    centre = pd.to_datetime(t.dt.strftime("%Y-%m-15 12:00:00"))
    return t.dt.strftime("%Y-%m").to_numpy(), ((centre.map(pd.Timestamp.to_julian_date) - CR_EPOCH_JD)
                                               / CR_SYNODIC).to_numpy()


def month_keys(regions):
    return month_centre_x(regions.T_REC)[0] + regions.hemisphere.to_numpy()


def cr_keys(regions):
    return regions.cr.astype(str).to_numpy() + regions.hemisphere.to_numpy()


class MonthLevel:
    """C2 rules on calendar-month cells: >= 3 regions, Phi-weighted mean of e_i, numerator as C2, x = month centre;
    lo_cr / hi_cr = CR span of the member regions (guard, Codex)."""
    kind = "MONTH"

    def __init__(self, regions):
        month, xc = month_centre_x(regions.T_REC)
        r = regions.assign(month=month, xc=xc)
        key = r.month + r.hemisphere
        reg = r[key.map(key.value_counts()).to_numpy() >= 3]
        self.reg_index = reg.index.to_numpy()
        g = reg.assign(wl=reg.phi_mx * reg.lat_mean_deg.abs()).groupby(["month", "hemisphere"], sort=True)
        cells = g.agg(phi=("phi_mx", "sum"), wl=("wl", "sum"), n=("phi_mx", "size"), mphi=("phi_mx", "mean"),
                      age=("age_days", "mean"), cycle=("cycle", "first"), x=("xc", "first"),
                      lo_cr=("cr", "min"), hi_cr=("cr", "max")).reset_index()
        self.regions, self.rows = regions, cells
        self.x = cells.x.to_numpy()
        self.w = np.ones(len(cells))
        lat = (cells.wl / cells.phi).to_numpy()
        groups = np.column_stack([(cells.cycle == c) & (cells.hemisphere == h)
                                  for c in (24, 25) for h in ("N", "S")]).astype(float)
        joy = np.column_stack([(lat - 15) * (cells.cycle == c) for c in (24, 25)])
        self.C = np.column_stack([groups, joy, np.log(cells.mphi.to_numpy()), cells.age.to_numpy()])
        self.cr = np.floor(self.x).astype(int)
        self.lo_cr, self.hi_cr = cells.lo_cr.to_numpy(), cells.hi_cr.to_numpy()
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


def same_regions(regions):
    """Regions in a valid CR cell AND a valid month cell (>= 3 regions each), iterated to a fixed point."""
    keep = np.ones(len(regions), bool)
    for _ in range(20):
        r = regions[keep]
        ok_cr = pd.Series(cr_keys(r)).map(pd.Series(cr_keys(r)).value_counts()).to_numpy() >= 3
        ok_m = pd.Series(month_keys(r)).map(pd.Series(month_keys(r)).value_counts()).to_numpy() >= 3
        new = keep.copy()
        new[np.flatnonzero(keep)[~(ok_cr & ok_m)]] = False
        if (new == keep).all():
            return keep
        keep = new
    raise RuntimeError("same_regions did not converge")


# ----------------------------------------------------------------------------- daily SHARP predictor (H4-c)

def read_sharp(pattern=SHARP_META):
    """12:00 records. Present day = a day with at least one 12:00 record of any HARP BEFORE the position filters
    (frozen rule, Codex: 165 days more than P0); a hemisphere with no HARP passing the filters that day counts 0."""
    rows = []
    for f in sorted(glob.glob(pattern)):
        d = pd.read_csv(f, usecols=["HARPNUM", "T_REC", "LAT_FWT", "LON_FWT", "USFLUX"])
        rows.append(d[d.T_REC.str[11:16] == "12:00"])
    d = pd.concat(rows, ignore_index=True)
    day = pd.to_datetime(d.T_REC.str[:10], format="%Y.%m.%d")
    present = pd.Index(day.unique()).sort_values()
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


def daily_predictors(lv, d, present, scale, family_harps, crs, groups):
    """Predictor table of a level from the daily series, excluding for each row the HARPs of the families in
    `groups[row]` (R1: the region's family; C2: all families in the cell). One scale for both hemispheres."""
    keys = pd.Series([(lv.hemisphere[i], groups[i]) for i in range(len(lv.x))])
    parts = []
    for (h, fams), idx in keys.groupby(keys).groups.items():
        excl = set().union(*(family_harps.get(f, set()) for f in fams))
        series = cr_series(d, present, excl, h, crs) * scale
        raw = {hh: series if hh == h else pd.Series(np.nan, index=crs) for hh in ("N", "S")}
        idx = np.asarray(idx)
        parts.append(E.predictor_table(raw, np.full(len(idx), h), lv.x[idx]).set_index(idx))
    return pd.concat(parts).sort_index().reset_index(drop=True)


# ----------------------------------------------------------------------------- run

def run(dry_out=None):
    """One run. With dry_out: dry run on a RANDOM synthetic response (no observed response read, no receipt, the
    reproduction of the observed a skipped), products written to dry_out."""
    out_dir = OUT if dry_out is None else Path(dry_out)
    if dry_out is None:
        verify_receipt()
        if (OUT / "RUN_RECEIPT_H4.json").exists():
            raise SystemExit("H4 refused: one run only (run receipt present)")
    E.set_scale("sqrt")
    design = E.setup()
    regions, raw = design["regions"], design["raw"]
    ref0 = design["ref"]                         # T_med, |rate| quartiles of the primary (used by month and daily rows)
    if dry_out is None:
        e = C1.observed_response(regions)
    else:
        e = np.random.default_rng(20261216).lognormal(0.0, 0.5, len(regions))
    b = json.loads(B_SUMMARY.read_text())["form1"]
    c1 = json.loads(C1_SUMMARY.read_text())["levels"]
    thr = {lv: dict(G1=b[lv]["threshold"], form2=c1[lv]["power"]["thresholds"]["form2"],
                    detect=c1[lv]["power"]["thresholds"]["detect"]) for lv in LEVELS}
    status = "post hoc, descrittivo" if dry_out is None else "PROVA A SECCO: risposta sintetica casuale, non un risultato"
    table, out = [], dict(status=status, thresholds_primary_reference=thr)

    def add(variant, value, level, s, ref_level=None):
        table.append(dict(variant=variant, value=value, level=level, ref_level=ref_level or level, **s))

    # Primary W = 7 on the full sample: reference row; heldout_span must equal the runner's heldout here.
    lv = {k: E.Level(k, regions, raw) for k in LEVELS}
    P = {k: v.predictors(raw) for k, v in lv.items()}
    obs = json.loads(FIT.read_text())["A_primary"] if dry_out is None else None   # not read in the dry run
    for k in LEVELS:
        y = lv[k].aggregate(e)
        a, r = heldout_span(y, lv[k], P[k]), E.heldout(y, lv[k], P[k])
        if any(abs(a[m][bk] - r[m][bk]) > 1e-9 * max(1.0, abs(r[m][bk])) for m in r for bk in r[m]):
            raise SystemExit(f"H4 refused: heldout_span differs from the runner's heldout at {k}")
        s = stats(y, lv[k], P[k], ref0)
        if obs is not None:
            # Same model on both sides: fit.a of OBSERVED.json is M2's a; M1's a is not stored, its SSE and OOB are (Codex).
            f = obs[k]["fit"]
            for mine, theirs in ((s["a_M2"], f["a"]), (s["sse_M1"], f["sse"]["M1"]), (s["oob_M1"], f["oob_total"]["M1"])):
                if abs(mine - theirs) > 1e-6 * max(1.0, abs(theirs)):
                    raise SystemExit(f"H4 refused: W = 7 does not reproduce the observed fit at {k}")
        add("primary_W7_full", 7, k, s)
    # H4-a: SG windows on the sample common to every window; runner guard and fixed primary guard.
    w0 = E.W
    try:
        keep_a = np.ones(len(regions), bool)
        for w in E.WINDOWS:
            E.W = w
            keep_a &= E.Level("R1", regions, raw).predictors(raw).notna().all(axis=1).to_numpy()
        reg_a, e_a = regions[keep_a].reset_index(drop=True), e[keep_a]
        out["window_sample"] = dict(n_R1=int(keep_a.sum()), n_R1_full=len(keep_a))
        for w in E.WINDOWS:
            E.W = w
            lva = {k: E.Level(k, reg_a, raw) for k in LEVELS}
            Pa = {k: v.predictors(raw) for k, v in lva.items()}
            if not all(np.isfinite(Pa[k].to_numpy()).all() for k in LEVELS):
                raise SystemExit(f"H4 refused: predictors not finite on the common window sample at W = {w}")
            ref = E.reference(lva["R1"], Pa["R1"])
            for k in LEVELS:
                y = lva[k].aggregate(e_a)
                for name, guard in (("H4a_window", None), ("H4a_window_guard3", GUARD_PRIMARY)):
                    s = stats(y, lva[k], Pa[k], ref, guard=guard)
                    s["days"] = w * CARRINGTON_DAYS
                    add(name, w, k, s)
    finally:
        E.W = w0
    # H4-b: calendar months (all regions in valid month cells), then CR and month cells on the same regions.
    mlv = MonthLevel(regions)
    bad = ~mlv.predictors(raw).notna().all(axis=1).to_numpy()   # month centres where a lag column is undefined
    drop = np.zeros(len(regions), bool)
    drop[mlv.reg_index[bad[mlv.member]]] = True
    out["month_dropped_cells"] = mlv.rows.loc[bad, ["month", "hemisphere", "n"]].to_dict("records")
    reg_m, e_m = regions[~drop].reset_index(drop=True), e[~drop]
    mlv = MonthLevel(reg_m)
    Pm = mlv.predictors(raw)
    if not np.isfinite(Pm.to_numpy()).all():
        raise SystemExit("H4 refused: month-centre predictors not finite")
    ym = mlv.aggregate(e_m)
    span = dict(lo_cr=mlv.lo_cr, hi_cr=mlv.hi_cr)
    add("H4b_month", "month", "MONTH", stats(ym, mlv, Pm, ref0, **span), "C2")
    keep_s = same_regions(reg_m)
    reg_s, e_s = reg_m[keep_s].reset_index(drop=True), e_m[keep_s]
    c2s, ms = E.Level("C2", reg_s, raw), MonthLevel(reg_s)
    add("H4b_same_regions", "CR", "C2", stats(c2s.aggregate(e_s), c2s, c2s.predictors(raw), ref0))
    add("H4b_same_regions", "month", "MONTH", stats(ms.aggregate(e_s), ms, ms.predictors(raw), ref0,
                                                    lo_cr=ms.lo_cr, hi_cr=ms.hi_cr), "C2")
    out["month_check"] = dict(n_cells=len(ym), n_regions_same=int(keep_s.sum()))
    if dry_out is None:                          # observed monthly efficiencies are not read in the dry run (Codex)
        monthly = pd.read_csv(MONTHLY)
        mm = mlv.rows.assign(eps=ym).merge(monthly, on=["month", "hemisphere"], how="inner")
        out["month_check"].update(n_common=len(mm), spearman_vs_EFFICIENCIES_BY_MONTH=float(
            mm.eps.corr(mm.epsilon_flux_mm, method="spearman")))
    # H4-c: daily SHARP predictor, response families excluded; T_syn on the same rows and cells.
    d, present = read_sharp()
    cat = pd.read_csv(E.CATALOG, usecols=["HARPNUM", "family_id"])
    family_harps = cat.groupby("family_id").HARPNUM.apply(set).to_dict()
    crs = raw["N"].index.union(raw["S"].index)
    full = pd.concat([cr_series(d, present, set(), h, crs) for h in ("N", "S")])
    syn = pd.concat([raw[h].reindex(crs) for h in ("N", "S")])
    common = full.notna().to_numpy() & syn.notna().to_numpy()
    scale = float(syn[common].median() / full[common].median())   # one scale, before exclusions (declared)
    Pd_r1 = daily_predictors(lv["R1"], d, present, scale, family_harps, crs,
                             [frozenset([f]) for f in regions.family_id])
    keep = Pd_r1.notna().all(axis=1).to_numpy()
    reg_d, e_d = regions[keep].reset_index(drop=True), e[keep]
    lv_d = {k: E.Level(k, reg_d, raw) for k in LEVELS}
    c2 = lv_d["C2"]
    cell_fams = reg_d.loc[c2.reg_index].assign(cell=c2.member).groupby("cell").family_id.apply(frozenset)
    Pd = {"R1": Pd_r1[keep].reset_index(drop=True),
          "C2": daily_predictors(c2, d, present, scale, family_harps, crs, list(cell_fams.sort_index()))}
    if not np.isfinite(Pd["C2"].to_numpy()).all():
        raise SystemExit("H4 refused: daily C2 predictors not finite on the complete-R1 subset")
    ref_d = E.reference(lv_d["R1"], Pd["R1"])
    for k in LEVELS:
        y = lv_d[k].aggregate(e_d)
        add("H4c_daily_sharp", "families excluded", k, stats(y, lv_d[k], Pd[k], ref_d))
        add("H4c_same_rows_Tsyn", "T_syn", k, stats(y, lv_d[k], lv_d[k].predictors(raw), ref0))
    out["daily_check"] = dict(scale_G_per_Mx=scale, n_R1_kept=int(keep.sum()), n_R1=len(keep),
                              present_days=len(present), min_days=MIN_DAYS)
    # H4-d: fixed tau, primary.
    out["fixed_tau"] = {}
    for k in LEVELS:
        y = lv[k].aggregate(e)
        rows, m1 = fixed_tau_profile(y, lv[k], P[k], ref0)
        r1 = E.heldout(y, lv[k], P[k])["M1"]
        if any(abs(m1[bk] - r1[bk]) > 1e-9 * max(1.0, abs(r1[bk])) for bk in r1):
            raise SystemExit("H4 refused: fixed-tau OOB of M1 differs from the runner's heldout")
        out["fixed_tau"][k] = rows
    out["reading"] = readings(table, thr, out["fixed_tau"])
    out_dir.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(table)
    if dry_out is not None:
        frame.insert(0, "synthetic_dry_run", True)
    frame.to_csv(out_dir / "H4_TABLE.csv", index=False, float_format="%.17g")
    out["table"] = table
    (out_dir / "H4_SUMMARY.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False) + "\n")
    if dry_out is not None:
        print(json.dumps(dict(dry_run=str(out_dir), rows=len(table), reading=out["reading"]), ensure_ascii=False,
                         indent=1))
        return
    with (OUT / "RUN_RECEIPT_H4.json").open("x") as f:
        json.dump(dict(freeze_receipt_sha256=E.sha(RECEIPT),
                       products={p: E.sha(OUT / p) for p in ("H4_SUMMARY.json", "H4_TABLE.csv")}), f, indent=2)
        f.write("\n")
    print(json.dumps(out["reading"], ensure_ascii=False, indent=1))


def readings(table, thr, fixed):
    """Section 3: exceedances of the primary reference thresholds (not calibrated in the variants), listed separately
    for G1, detect and form2; no verdict is declared unchanged (Codex)."""
    var = [r for r in table if r["variant"] != "primary_W7_full"]

    def over(stat, extra=lambda r: True):
        hits = [r for r in var if r[stat] > thr[r["ref_level"]][stat] and extra(r)]
        if not hits:
            return f"post hoc, descrittivo: nessuna variante supera il riferimento di {stat} (non calibrato)"
        return (f"post hoc, descrittivo: {stat} oltre il riferimento (non calibrato) in "
                + "; ".join(f"{r['variant']} {r['value']} {r['level']}" for r in hits))

    out = dict(G1=over("G1", lambda r: r["G1"] > 0), detect=over("detect"), form2=over("form2"))
    out["drop_M1_by_variant"] = {f"{r['variant']} {r['value']} {r['level']}": round(100 * r["drop_M1"], 1)
                                 for r in table}
    def tau_list(rows, key):
        return ", ".join(str(r["tau"]) for r in rows if r[key] > 0) or "nessuno"

    # Robust and overall gains are read separately: the overall gain can be positive without a robust one (Codex).
    out["fixed_tau"] = {k: dict(robust=("nessun guadagno robusto all'omissione di un blocco a nessun τ fissato"
                                        if not [r for r in rows if r["G2_robust"] > 0] else
                                        "G2 robusto > 0 a τ = " + tau_list(rows, "G2_robust")),
                                overall="G2 complessivo > 0 a τ = " + tau_list(rows, "G2"))
                        for k, rows in fixed.items()}
    return out


# ----------------------------------------------------------------------------- receipt

def sharp_fingerprint():
    h = hashlib.sha256()
    for f in sorted(glob.glob(SHARP_META)):
        h.update(Path(f).name.encode())
        h.update(E.sha(f).encode())
    return h.hexdigest()


def verify_predecessors():
    """C1 receipt; B run bound to its freeze receipt and to B_SUMMARY; SUMMARY_C1 as fixed in the B receipt (Codex)."""
    C1.verify_receipt()
    run_b = json.loads(B_RUN.read_text())
    if run_b.get("freeze_receipt_sha256") != E.sha(B_FREEZE) or run_b["products"]["B_SUMMARY.json"] != E.sha(B_SUMMARY):
        raise SystemExit("H4 refused: B_SUMMARY is not the product of the frozen B run")
    fixed_b = json.loads(B_FREEZE.read_text())["sha256"]
    for p in (C1_SUMMARY, C1_META, C1_REPLICATES):
        if fixed_b.get(str(p)) != E.sha(p):
            raise SystemExit(f"H4 refused: {p.name} differs from the one fixed in the B receipt")
    expected = sum(1 for _ in C1.tasks())
    if json.loads(C1_META.read_text()) != dict(receipt_sha256=E.sha(C1.RECEIPT), paired_replicates=expected):
        raise SystemExit("H4 refused: the C1 run is not bound to the C1 receipt")
    levels = json.loads(C1_SUMMARY.read_text()).get("levels", {})
    if set(levels) != set(LEVELS) or any(levels[k]["power"]["n_replicates"] != expected for k in LEVELS):
        raise SystemExit("H4 refused: SUMMARY_C1 is incomplete")


def inputs():
    paths = (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), Path("scripts/eq8_hmi_r1.py"),
             Path("scripts/eq8_hmi_protocolC1.py"), Path("scripts/eq8_hmi_r1_prechecks.py"), FIT, B_SUMMARY, B_FREEZE,
             B_RUN, C1_SUMMARY, C1_META, C1_REPLICATES, MONTHLY, Path(E.CATALOG), C1.RECEIPT)
    out = {str(p): E.sha(p) for p in paths}
    out["SHARP_META"] = sharp_fingerprint()
    return out


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("H4 freeze requires the final protocol and the written approval")
    verify_predecessors()
    receipt = dict(stage="EQ8_H4", approval=approval, sha256=inputs())   # every fingerprint before opening (Codex)
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(receipt, f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("H4 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_H4" or not r.get("approval", "").strip() or r.get("sha256") != inputs():
        raise SystemExit("H4 refused: receipt or fingerprints differ")
    verify_predecessors()


# ----------------------------------------------------------------------------- selftest

def synthetic_level(rng, n_cr=60, per=4):
    cr = np.repeat(np.arange(2100, 2100 + n_cr), per)
    n = len(cr)
    lv = SimpleNamespace(C=np.column_stack([np.ones(n), rng.normal(size=n)]), w=np.ones(n), sw=np.ones(n), cr=cr,
                         block=(cr - E.BLOCK_ORIGIN) // E.BLOCK, cycle=np.where(cr < 2130, 24, 25))
    cols = {f"T{lag}": rng.uniform(1, 3, n) for lag in E.LAGS}
    cols.update({f"R{w}": rng.normal(0, .005, n) for w in E.WINDOWS})
    cols.update({f"M{k}": rng.uniform(1, 3, n) for k in E.KAPPAS})
    return lv, pd.DataFrame(cols)


def selftest():
    # 1. Month centre: x of 2011-02-15 12:00 between the CR of the 1st and of the last day of the month.
    m, x = month_centre_x(pd.Series(["2011.02.03_17:00:00_TAI", "2011.02.27_00:00:00_TAI"]))
    assert m[0] == m[1] == "2011-02" and x[0] == x[1]
    jd = pd.Timestamp("2011-02-15 12:00").to_julian_date()
    assert abs(x[0] - (jd - CR_EPOCH_JD) / CR_SYNODIC) < 1e-12
    # 2. Month cells: >= 3 regions, Phi-weighted mean, CR span of the members.
    regions = pd.DataFrame(dict(T_REC=["2011.02.03_17:00:00_TAI"] * 3 + ["2011.03.03_17:00:00_TAI"] * 2,
                                hemisphere=["N"] * 5, phi_mx=[1.0, 2.0, 1.0, 1.0, 1.0], lat_mean_deg=[10.0] * 5,
                                age_days=[1.0] * 5, cycle=[24] * 5, cr=[2106, 2106, 2107, 2107, 2107]))
    ml = MonthLevel(regions)
    assert len(ml.rows) == 1 and abs(ml.aggregate(np.array([1.0, 4.0, 1.0, 9.0, 9.0]))[0] - 10 / 4) < 1e-12
    assert ml.lo_cr[0] == 2106 and ml.hi_cr[0] == 2107
    keep = same_regions(regions)
    assert not keep.any()                          # no CR cell with >= 3 regions inside a valid month cell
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
    # 4. heldout_span = E.heldout (runner guard, point spans), and oob_fixed = heldout for M1 and for M2 at tau > 0.
    rng = np.random.default_rng(5)
    lv, P = synthetic_level(rng)
    t2, rate = E.u_columns(P)
    y = (lv.C @ np.array([10.0, 1.0])) / (1 + .2 * t2[0]) + rng.normal(0, .3, len(lv.cr))
    a, r = heldout_span(y, lv, P), E.heldout(y, lv, P)
    assert all(abs(a[m][b] - r[m][b]) < 1e-9 * max(1, abs(r[m][b])) for m in r for b in r[m])
    m1 = oob_fixed(y, lv, t2[0])
    assert all(abs(m1[b] - r["M1"][b]) < 1e-9 * max(1, abs(r["M1"][b])) for b in r["M1"])
    tau = 400
    m2 = oob_fixed(y, lv, E.tau_u(t2[0], rate, tau))
    saved = E.TAU_GRID
    try:
        E.TAU_GRID = (tau,)                        # heldout's M2 with a one-point grid is M2 at that fixed tau
        r2 = E.heldout(y, lv, P)["M2"]
    finally:
        E.TAU_GRID = saved
    assert all(abs(m2[b] - r2[b]) < 1e-9 * max(1, abs(r2[b])) for b in r2)
    # 4b. Month span: centre outside block + guard, but the span reaches into the guard -> not in training (Codex).
    b0 = 1
    lo_b = E.BLOCK_ORIGIN + E.BLOCK * b0
    hi_b = lo_b + E.BLOCK - 1
    lo_cr = np.array([hi_b + 2, hi_b + GUARD_PRIMARY + 1, lo_b - GUARD_PRIMARY - 3])
    hi_cr = np.array([hi_b + 6, hi_b + GUARD_PRIMARY + 4, lo_b - GUARD_PRIMARY - 1])
    centre = (lo_cr + hi_cr) / 2
    assert (centre[0] > hi_b + GUARD_PRIMARY) and (centre[2] < lo_b - GUARD_PRIMARY)
    assert train_mask(b0, GUARD_PRIMARY, lo_cr, hi_cr).tolist() == [False, True, True]
    assert train_mask(b0, GUARD_PRIMARY, centre, centre).tolist() == [True, True, True]
    # 5. A wider guard removes more training rows (spans): the result changes but stays finite.
    g = heldout_span(y, lv, P, guard=7)
    assert all(np.isfinite(v) for v in g["M1"].values())
    # 6. Readings list exceedances separately and never declare a verdict unchanged.
    thr = {"R1": dict(G1=.01, detect=.01, form2=.01), "C2": dict(G1=.01, detect=.01, form2=.01)}
    rows = [dict(variant="primary_W7_full", value=7, level="R1", ref_level="R1", G1=.5, detect=.5, form2=.5, drop_M1=0),
            dict(variant="H4a_window", value=3, level="R1", ref_level="R1", G1=.02, detect=0, form2=0, drop_M1=.1)]
    rd = readings(rows, thr, {"R1": [dict(tau=0, G2=-.1, G2_robust=-1.0), dict(tau=400, G2=.05, G2_robust=-.2)]})
    assert "H4a_window 3 R1" in rd["G1"] and "nessuna variante" in rd["detect"] and "nessuna variante" in rd["form2"]
    assert "invariato" not in json.dumps(rd, ensure_ascii=False) and "nessun guadagno robusto" in rd["fixed_tau"]["R1"]["robust"]
    assert rd["fixed_tau"]["R1"]["overall"].endswith("τ = 400")
    assert drop_of(5e-7, .5) == 0.0
    print("H4 self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "freeze", "run", "dryrun"))
    parser.add_argument("--approval", default="")
    parser.add_argument("--out", default="", help="dryrun: output directory outside results/")
    args = parser.parse_args()
    if args.mode == "selftest":
        selftest()
    elif args.mode == "freeze":
        freeze(args.approval)
    elif args.mode == "dryrun":
        if not args.out or Path(args.out).resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dryrun needs --out outside results/")
        run(dry_out=args.out)
    else:
        run()


if __name__ == "__main__":
    main()
