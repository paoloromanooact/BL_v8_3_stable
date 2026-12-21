#!/usr/bin/env python3
"""Equation (8), step S2: the two forms (M1: 1/(1 + a T^2); M2: 1/(1 + a (T^2 + tau^2 Tdot^2))) with the note's activity
proxy, the MONTHLY hemispheric sunspot number T = +-sqrt(SSN) (sections 6 and 10.1), on the HMI BL efficiency per calendar
month, with separate outcomes for North and South (section 10.5). Post hoc. SSN: declared exception (Gianluca, 21 Dec).

Rules: docs/PROTOCOL_EQ8_S2_SSN_FORMS.md (frozen copy of the reviewed draft). Everything not stated there is B1
(docs/PROTOCOL_EQ8_B1_MWO.md rev. 7): scripts/eq8_b1_mwo.py, the runner scripts/eq8_hmi_r1.py and scripts/eq8_fast.py are
imported UNCHANGED; this script replaces data, levels, predictors (monthly SSN amplitude of step S1), block and guard
rules, seeds and paths, at run time, in the imported modules.

Levels: MONTH_N, MONTH_S (primary, full B1 machinery each); MONTH (N + S), CR_CELLS (CR x hemisphere), R1 (regions):
secondary, central node only. Time index of MONTH* and R1 rows: the calendar month (12 year + month - 1).

  selftest | audit --out DIR | timing | dry --out DIR [--limit N] | freeze --approval TEXT | precheck | power |
  summary | fit
"""

import os
import sys

if any(a in sys.argv[1:2] for a in ("dry", "power", "precheck")):   # one BLAS thread per worker (before numpy)
    os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")

import argparse
import json
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_b1_mwo as B1  # noqa: E402  (sets the runner's sqrt scale, TAU_GRID and the fast code)
import eq8_hmi_protocolC1 as C1  # noqa: E402
import eq8_s1_ssn_monthly as S1  # noqa: E402

E, F = B1.E, B1.F
PROTOCOL = Path("docs/PROTOCOL_EQ8_S2_SSN_FORMS.md")
OUT = Path("results/EQ8_SSN/S2_FORMS")
RECEIPT = OUT / "FREEZE_S2.json"
GENERATOR = OUT / "GENERATOR_S2.npz"
PRECHECK = OUT / "PRECHECK_S2.json"
REPLICATES = "REPLICATES_S2.jsonl"
GATE = Path("reviews/AUTONOMA_20261221/C_LUNGO_CHIUSO")
S1_RUN = S1.OUT / S1.RUN_NAME
MONTHLY_FILE = Path("results/EQ8_HMI/SOURCES/EFFICIENCIES_BY_MONTH.csv")
SEED = 44_200_000
SEED_BOOT_STAB = 44_299_000
MONTH0 = 12 * 2010                      # January 2010: monthly blocks are calendar years
CR_ORIGIN = 2100                        # CR blocks of the runner (CR_CELLS)
GUARD = 3                               # CR, on the CR span of the member regions (H4)
PRIMARY = ("MONTH_N", "MONTH_S")
SECONDARY = ("MONTH", "CR_CELLS", "R1")
CYCLES = (24, 25)
N_EXPECTED = dict(MONTH_N=140, MONTH_S=92, MONTH=232, CR_CELLS=254, R1=1938)
CR_CELLS_EXCLUDED = {(2309, "N")}       # centre 2026-03-31: A of April 2026 needs July 2026 (provisional) in its SG window

# run-time substitutions in the imported B1 module (the files are unchanged)
B1.SEED = SEED
B1.SEED_BOOT_STAB = SEED_BOOT_STAB
S = B1.S


def sha(p):
    return B1.sha(p)


# ----------------------------------------------------------------------------- monthly SSN predictors (S1 rules)

def ssn_raw():
    """Monthly hemispheric SILSO V2.0 (S1 files, SHA verified), provisional months NaN, indexed by month."""
    S1.check_silso_sha()
    mon = S1.read_monthly()
    return {h: pd.Series(np.where((mon[h] >= 0) & (mon.definitive == 1), mon[h], np.nan), index=S1.GRID_M)
            for h in "NS"}


def monthly_columns(raw):
    """Per hemisphere and month: A = SG7(sqrt SSN), Adot per day, memories M_kappa (months) of sqrt SSN."""
    out = {}
    for h in "NS":
        root = np.sqrt(raw[h].clip(lower=0))
        df = pd.DataFrame(dict(A=S1.sg_complete(root.to_numpy(), S1.SG0), Adot=S1.sg_complete(root.to_numpy(), S1.SG1)),
                          index=raw[h].index)
        for k in E.KAPPAS:
            df[f"M{k}"] = E.memory(root, k).to_numpy()
        out[h] = df
    return out


def time_sign(months):
    cyc = S1.cycle_of(np.asarray(months), S1.read_minima())
    return np.where(cyc % 2 == 0, 1.0, -1.0)


def interp_months(series, t_year):
    """Linear interpolation between month centres at decimal years t_year (NaN if a neighbour is NaN)."""
    v = series.reindex(S1.GRID_M).to_numpy()
    j = np.searchsorted(S1.YEARS_M, t_year, side="right") - 1
    ok = (j >= 0) & (j < len(v) - 1)
    out = np.full(len(t_year), np.nan)
    jj = j[ok]
    f = (t_year[ok] - S1.YEARS_M[jj]) / (S1.YEARS_M[jj + 1] - S1.YEARS_M[jj])
    out[ok] = (1 - f) * v[jj] + f * v[jj + 1]
    return out


def predictor_table(raw, lv):
    """Runner columns at monthly cadence: T0..T6 (lags in months), R7 (= Adot, per day), M1..M8 (months)."""
    cols = monthly_columns(raw)
    n = len(lv.hemisphere)
    P = {f"T{l}": np.full(n, np.nan) for l in E.LAGS}
    P[f"R{E.W}"] = np.full(n, np.nan)
    for k in E.KAPPAS:
        P[f"M{k}"] = np.full(n, np.nan)
    for h in "NS":
        m = lv.hemisphere == h
        if not m.any():
            continue
        c = cols[h]
        series = {f"T{l}": c.A.shift(l) for l in E.LAGS}
        series[f"R{E.W}"] = c.Adot
        series.update({f"M{k}": c[f"M{k}"] for k in E.KAPPAS})
        for name, s in series.items():
            if lv.kind == "CR_CELLS":
                P[name][m] = interp_months(s, lv.t_year[m])
            else:
                P[name][m] = s.reindex(lv.month[m]).to_numpy()
    return pd.DataFrame(P)


def signed_columns(lv, P):
    """Eq. 18-19 with the time sign of S1 (official SILSO minima, +1 in even cycles) of the row's month."""
    return lv.time_sign * P["T0"].to_numpy() / E.T_SCALE, lv.time_sign * P[f"R{E.W}"].to_numpy() / E.RATE_SCALE


E.signed_columns = signed_columns


# ----------------------------------------------------------------------------- regions and levels

def load_regions():
    regions, _, _ = E.load_design()                       # frozen R1 sample (no response column)
    r = regions.reset_index(drop=True).copy()
    t = r.T_REC.str[:7].str.split(".", expand=True).astype(int)
    r["month"] = 12 * t[0] + t[1] - 1
    r["family"] = r.family_id
    r["flux_window_mx"] = r.phi_mx                         # B1 functions read this name
    return r


def cell_cycle(reg, keys):
    """Cycle of each cell: the cycle with the largest total flux (ties to the older cycle), B1 rule."""
    c = reg.groupby(keys + ["cycle"]).phi_mx.sum().reset_index()
    c = c.sort_values(keys + ["phi_mx", "cycle"], ascending=[True] * len(keys) + [False, True])
    return c.drop_duplicates(keys).set_index(keys).cycle


class Level:
    """B1/runner Level interface. kind: R1 (regions), MONTH (month x hemisphere cells), CR_CELLS (CR x hemisphere)."""

    def __init__(self, kind, regions, hemispheres=("N", "S"), exclude=()):
        self.kind, self.regions = kind, regions
        sub = regions[regions.hemisphere.isin(hemispheres)]
        if exclude:
            sub = sub[[(c, h) not in exclude for c, h in zip(sub.cr, sub.hemisphere)]]
        if kind == "R1":
            rows = sub.copy()
            self.reg_index = rows.index.to_numpy()
            self.member = np.arange(len(rows))
            self.w = (rows.phi_mx / rows.phi_mx.mean()).to_numpy()
            lat, logphi, age = rows.lat_mean_deg.abs().to_numpy(), np.log(rows.phi_mx.to_numpy()), rows.age_days.to_numpy()
            rows = rows.assign(lo_cr=rows.cr, hi_cr=rows.cr)
            self.fam_sets = [{f} for f in rows.family]
            self.first_cycle_differs = 0
        else:
            tkey = "month" if kind == "MONTH" else "cr"
            key = sub[tkey].astype(str) + sub.hemisphere
            reg = sub[key.map(key.value_counts()).to_numpy() >= 3]
            self.reg_index = reg.index.to_numpy()
            g = reg.assign(wl=reg.phi_mx * reg.lat_mean_deg.abs()).groupby([tkey, "hemisphere"], sort=True)
            rows = g.agg(phi=("phi_mx", "sum"), wl=("wl", "sum"), n=("phi_mx", "size"), mphi=("phi_mx", "mean"),
                         age=("age_days", "mean"), first=("cycle", "first"), lo_cr=("cr", "min"),
                         hi_cr=("cr", "max")).reset_index()
            cyc = cell_cycle(reg, [tkey, "hemisphere"])
            rows["cycle"] = cyc.loc[list(zip(rows[tkey], rows.hemisphere))].to_numpy()
            self.first_cycle_differs = int((rows.cycle != rows["first"]).sum())
            if kind == "MONTH":
                rows["cr"] = rows.lo_cr                           # not used as time index
            else:
                rows["month"] = 0
            self.w = np.ones(len(rows))
            lat, logphi, age = (rows.wl / rows.phi).to_numpy(), np.log(rows.mphi.to_numpy()), rows.age.to_numpy()
            ck = rows[tkey].astype(str) + rows.hemisphere
            self.member = pd.Index(ck).get_indexer(reg[tkey].astype(str) + reg.hemisphere)
            self.fam_sets = [set() for _ in range(len(rows))]
            for f, cell in zip(reg.family, self.member):
                self.fam_sets[cell].add(f)
        self.rows = rows.reset_index(drop=True)
        r = self.rows
        groups = [((r.cycle == c) & (r.hemisphere == h)).to_numpy(float) for c in CYCLES for h in "NS"]
        joy = [((lat - 15) * (r.cycle == c)).to_numpy(float) for c in CYCLES]
        C = np.column_stack(groups + joy + [logphi, age])
        Ct = np.column_stack(groups + [logphi, age])
        self.C, self.Ctotal = C[:, np.abs(C).sum(0) > 0], Ct[:, np.abs(Ct).sum(0) > 0]
        self.hemisphere = r.hemisphere.to_numpy()
        self.cycle = r.cycle.to_numpy()
        self.lo_cr, self.hi_cr = r.lo_cr.to_numpy(), r.hi_cr.to_numpy()
        if kind == "CR_CELLS":
            self.cr = r.cr.to_numpy()                             # time index: CR
            self.block = (self.cr - CR_ORIGIN) // E.BLOCK
            self.t_year = np.array([S1.dec_year(S1.cr_centre(k, "hmi")) for k in self.cr])
            self.month = np.array([S1.month_index(t.year, t.month) for t in (S1.cr_centre(k, "hmi") for k in self.cr)])
        else:
            self.month = r.month.to_numpy()
            self.cr = self.month                                  # time index: calendar month
            self.block = (self.month - MONTH0) // 12
        self.x = self.cr.astype(float)
        self.time_sign = time_sign(self.month)
        self.sw = np.sqrt(self.w)

    def predictors(self, raw):
        return predictor_table(raw, self)

    def aggregate(self, e):
        if self.kind == "R1":
            return e[self.reg_index]
        reg = self.regions.loc[self.reg_index]
        num = np.bincount(self.member, weights=reg.phi_mx.to_numpy() * e[self.reg_index], minlength=len(self.rows))
        return num / self.rows.phi.to_numpy()


def train_masks(lv):
    """Out-of-block training sets: the CR span [lo_cr, hi_cr] of a row outside the CR span of the test rows widened by
    GUARD, and no family shared with the test block (H4 guard, B1 families)."""
    out = {}
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = lv.lo_cr[test].min(), lv.hi_cr[test].max()
        tf = set().union(*[lv.fam_sets[i] for i in np.flatnonzero(test)])
        shared = np.array([bool(s & tf) for s in lv.fam_sets])
        out[int(b)] = (test, ((lv.hi_cr < lo - GUARD) | (lv.lo_cr > hi + GUARD)) & ~shared)
    return out


def setup():
    regions = load_regions()
    raw = ssn_raw()
    lv = {"R1": Level("R1", regions), "MONTH_N": Level("MONTH", regions, ("N",)),
          "MONTH_S": Level("MONTH", regions, ("S",)), "MONTH": Level("MONTH", regions),
          "CR_CELLS": Level("CR_CELLS", regions, exclude=CR_CELLS_EXCLUDED)}
    P = {k: v.predictors(raw) for k, v in lv.items()}
    for k, p in P.items():
        if not p.notna().all().all():
            raise SystemExit(f"S2: missing predictors at level {k} (common sample not complete)")
        if len(lv[k].rows) != N_EXPECTED[k]:
            raise SystemExit(f"S2: level {k} has {len(lv[k].rows)} rows, expected {N_EXPECTED[k]}")
    S.update(regions=regions, raw=raw, lv=lv, P=P, ref=E.reference(lv["R1"], P["R1"]), dropped=0,
             masks={k: train_masks(v) for k, v in lv.items()})
    return S


def response(regions):
    """Observed e_i of the runner (stage-B R1 export aligned to the frozen sample, C1). Read after the freeze only."""
    return C1.observed_response(regions)


def synthetic_response(S_, seed=90_420_000):
    rng = np.random.default_rng(seed)
    lv = S_["lv"]["R1"]
    D = B1.truth_D({"kind": "M1"}, S_["P"]["R1"], S_["ref"])
    beta = np.zeros(lv.C.shape[1])
    beta[:4] = 2.0
    return lv.C @ beta / D + 5.0 * rng.standard_normal(len(D))


# ----------------------------------------------------------------------------- audit (metadata and predictors only)

def audit():
    S_ = setup()
    out = dict(levels={}, ref=S_["ref"])
    for k, lv in S_["lv"].items():
        rank = int(np.linalg.matrix_rank(lv.C))
        blocks = {}
        for b, (test, train) in S_["masks"][k].items():
            e18 = E.eq_design(lv, S_["P"][k])
            groups = [j for j in range(lv.C.shape[1]) if set(np.unique(lv.C[:, j])) <= {0.0, 1.0}]
            blocks[str(b)] = dict(n_test=int(test.sum()), n_train=int(train.sum()),
                                  rank_C=int(np.linalg.matrix_rank(lv.C[train])),
                                  rank_E19=int(np.linalg.matrix_rank(e18["E19"][train])),
                                  intercepts_supported=bool(all(lv.C[train][:, j].sum() > 0 for j in groups)))
        full = [b for b, v in blocks.items() if v["rank_C"] == lv.C.shape[1] and v["rank_E19"] == e18["E19"].shape[1]
                and v["intercepts_supported"]]
        sgn_diff = int(np.sum(lv.time_sign != np.where(lv.cycle % 2 == 0, 1.0, -1.0)))
        out["levels"][k] = dict(rows=len(lv.rows), columns=int(lv.C.shape[1]), rank=rank, blocks=blocks,
                                blocks_full_rank=len(full), blocks_total=len(blocks),
                                cells_cycle_differs_from_first=lv.first_cycle_differs,
                                rows_time_sign_differs_from_cycle_sign=sgn_diff,
                                months=[S1.month_label(int(lv.month.min())), S1.month_label(int(lv.month.max()))])
    # S1 consistency: |A| = |T_SG7| and |Adot| = |Tdot_SG7| outside the windows at minima
    ser = S1.build_series(S1.read_monthly(), {ch: S1.read_minima() for ch in S1.CHANNELS})
    cols = monthly_columns(S_["raw"])
    for h in "NS":
        s = ser[h]
        ok = s.T_SG7.notna().to_numpy()
        dA = np.nanmax(np.abs(np.abs(s.T_SG7.to_numpy()[ok]) - np.abs(cols[h].A.to_numpy()[ok])))
        dD = np.nanmax(np.abs(np.abs(s.Tdot_SG7_per_day.to_numpy()[ok]) - np.abs(cols[h].Adot.to_numpy()[ok])))
        out[f"S1_consistency_{h}"] = dict(max_abs_A=float(dA), max_abs_Adot=float(dD))
    return out


# ----------------------------------------------------------------------------- tasks and power

def tasks(slots=None):
    for slot, truth, variant, node, phase, n, levels in B1.scenarios():
        if slots is not None and slot not in slots:
            continue
        off = 0 if phase == "cal" else 200
        with_sec = "R1" in levels                       # B1: R1 compared where it evaluated R1 (central)
        for r in range(n):
            sec = with_sec and ((phase == "cal" and r < 99) or (phase == "ver" and r < 100))
            yield dict(slot=slot, truth=truth, variant=variant, node=node, phase=phase,
                       levels=PRIMARY + (SECONDARY if sec else ()), seed=SEED + 400 * B1.slot_index(slot) + off + r)


def _init(gen_file):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    setup()
    g = np.load(gen_file)
    S["gen"] = dict(y_obs=g["y_obs"], u_i=g["u_i"], eps=g["eps"])


def power(out, procs, gen_file, limit=None, slots=None):
    out.mkdir(parents=True, exist_ok=True)
    rep = out / REPLICATES
    done = {json.loads(l)["seed"] for l in rep.read_text().splitlines()} if rep.is_file() else set()
    todo = [t for t in tasks(slots) if t["seed"] not in done]
    if limit is not None:
        cnt, kept = {}, []
        for t in todo:
            k = (t["slot"], t["phase"])
            cnt[k] = cnt.get(k, 0) + 1
            if cnt[k] <= limit:
                kept.append(t)
        todo = kept
    todo.sort(key=lambda t: -len(t["levels"]))
    t0 = time.time()
    print(f"{len(done)} done, {len(todo)} to run", flush=True)
    with Pool(procs, initializer=_init, initargs=(str(gen_file),)) as pool, rep.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(B1.one, todo, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            if (i + 1) % 100 == 0:
                print(f"{i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)
    print(f"finished in {time.time() - t0:.0f} s", flush=True)


# ----------------------------------------------------------------------------- summaries (B1 code, renamed keys)

def apply_precheck(res, level, pre_calibrated):
    """Fit access of a primary level = synthetic access (O1 or O2, B1.summarize) AND the generator precheck of that
    hemisphere (protocol § 3: a hemisphere not calibrated at the precheck gets no verdict and no fit). The synthetic
    performance is kept separately in fit_access_synthetic."""
    if level not in PRIMARY:
        return res
    res["fit_access_synthetic"] = bool(res.get("fit_access"))
    res["precheck_calibrated"] = pre_calibrated
    res["fit_access"] = bool(res["fit_access_synthetic"] and pre_calibrated is True)
    return res


def access_of(summ, pre):
    """Effective access per primary level, recomputed from the summaries AND the precheck file (checked again in fit)."""
    return {lv: bool(summ[lv].get("fit_access_synthetic") and summ[lv].get("fit_access")
                     and pre["levels"][lv]["calibrated"] is True) for lv in PRIMARY}


def summarize_level(out, level, pre_calibrated=None):
    """B1.summarize on one level: the primary levels go through B1's governing branch ("C2": nine nodes, O1-O3).
    pre_calibrated: the precheck outcome of the level (primary levels; required)."""
    if level in PRIMARY and pre_calibrated is None:
        raise SystemExit(f"S2 summary of {level} needs the precheck outcome")
    rows = [json.loads(l) for l in (out / REPLICATES).read_text().splitlines()]
    key = "C2" if level in PRIMARY else level
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        with (d / "REPLICATES_B1.jsonl").open("w") as fh:
            for r in rows:
                if level in r:
                    base = {k: v for k, v in r.items() if k not in PRIMARY + SECONDARY}
                    base[key] = r[level]
                    fh.write(json.dumps(base, default=float) + "\n")
        res = B1.summarize(d, key)
    res["level"] = level
    apply_precheck(res, level, pre_calibrated)
    (out / f"SUMMARY_S2_{level}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


def adequacy_intervals(out, level):
    """The adequacy intervals of B1.summarize from the slot-1 verification of one level (precheck)."""
    xs = [json.loads(l)[level] for l in (out / REPLICATES).read_text().splitlines()
          if json.loads(l)["slot"] == 1 and json.loads(l)["phase"] == "ver" and level in json.loads(l)]
    adeq = {}
    for name, get in (("log_sd_cell", lambda x: B1.stats_of(x)[0]), ("ar1_cell", lambda x: B1.stats_of(x)[1]),
                      ("kurtosis_within", lambda x: x["extra"]["kurtosis_within"]),
                      ("ar2_cell", lambda x: x["extra"]["ar2_cell"])):
        v = np.array([get(x) for x in xs if get(x) is not None], float)
        v = v[np.isfinite(v)]
        if len(v):
            adeq[name] = [float(np.quantile(v, 0.025, method="lower")), float(np.quantile(v, 0.975, method="higher")),
                          int(len(v))]
    return adeq, len(xs)


def observed_adequacy(y, level):
    """Residual statistics of M1 on the observed response (no dynamic statistic is computed or stored)."""
    lv, P = S["lv"][level], S["P"][level]
    yy = lv.aggregate(y)
    fits = {"M1": E.fit_models(yy, lv, P, np.ones(len(yy), bool))["M1"]}
    a = E.adequacy_stats(yy, lv, P, fits, "M1")
    return dict(adequacy={"M1": a}, extra=B1.extra_stats(yy, lv, P, y))


def aggregation_check(y):
    """Noise-free null means aggregated to the monthly primary levels, refitted with the same model at the level."""
    out = {}
    gen = B1.generator(y, S)
    for level in PRIMARY:
        lv, P = S["lv"][level], S["P"][level]
        yy = lv.aggregate(y)
        f = E.fit_models(yy, lv, P, np.ones(len(yy), bool))
        sse_obs = f["M1"][0]
        out[level] = {}
        for truth in B1.NULLS:
            mu = lv.aggregate(B1.mean_for(truth, gen, S))
            name = {"M0": "M0", "M1": "M1", "M3": "M3", "M5": "M5"}[truth["kind"]]
            fm = E.fit_models(mu, lv, P, np.ones(len(mu), bool))[name]
            out[level][json.dumps(truth)] = dict(sse_ratio=float(fm[0] / sse_obs))
    return out


def precheck(procs):
    verify_receipt()
    setup()
    y = response(S["regions"])
    if not GENERATOR.is_file():
        np.savez(GENERATOR, **B1.generator(y, S))
    power(OUT, procs, GENERATOR, slots={1})
    res = dict(levels={})
    for level in PRIMARY:
        intervals, n = adequacy_intervals(OUT, level)
        x = observed_adequacy(y, level)
        adeq, ok = B1.adequate(x, intervals)
        res["levels"][level] = dict(verification_replicates=n, adequacy=adeq, calibrated=ok)
    res["aggregation_of_nulls"] = aggregation_check(y)
    res["proceed"] = bool(any(v["calibrated"] for v in res["levels"].values()))
    res["note"] = ("verifica preliminare del generatore (slot 1, nullo M1, nodo centrale): solo statistiche dei residui di "
                   "M1; nessuna statistica dinamica letta")
    with PRECHECK.open("x") as fh:
        fh.write(json.dumps(res, indent=1, default=float, ensure_ascii=False) + "\n")
    print(json.dumps({k: v["calibrated"] for k, v in res["levels"].items()}), "proceed:", res["proceed"])


# ----------------------------------------------------------------------------- fit (single, per hemisphere with access)

class MonthlyFileLevel:
    """EFFICIENCIES_BY_MONTH.csv cells of one hemisphere (sensitivity after fit access): intercepts per cycle and log of the
    mean flux per region; equal weights; monthly blocks; guard on the CR span of the month."""
    kind = "MONTHLY_FILE"

    def __init__(self, h):
        d = pd.read_csv(MONTHLY_FILE)
        d = d[d.hemisphere == h].reset_index(drop=True)
        ym = d.month.str.split("-", expand=True).astype(int)
        self.rows = d
        self.month = (12 * ym[0] + ym[1] - 1).to_numpy()
        self.cr = self.month
        self.x = self.cr.astype(float)
        self.hemisphere = np.full(len(d), h)
        self.cycle = d.cycle.to_numpy()
        groups = [(d.cycle == c).to_numpy(float) for c in CYCLES]
        C = np.column_stack(groups + [np.log((d.flux_mx / d.n).to_numpy())])
        self.C = self.Ctotal = C[:, np.abs(C).sum(0) > 0]
        self.w = np.ones(len(d))
        self.sw = self.w
        starts = [pd.Timestamp(year=int(m // 12), month=int(m % 12) + 1, day=1) for m in self.month]
        cr_of = lambda t: int(np.floor((t.to_julian_date() - E.CR_EPOCH_JD) / E.CR_SYNODIC))  # noqa: E731
        self.lo_cr = np.array([cr_of(t) for t in starts])
        self.hi_cr = np.array([cr_of(t + pd.offsets.MonthEnd(0)) for t in starts])
        self.block = (self.month - MONTH0) // 12
        self.fam_sets = [set() for _ in range(len(d))]
        self.time_sign = time_sign(self.month)
        self.y = d.epsilon_flux_mm.to_numpy()

    def predictors(self, raw):
        return predictor_table(raw, self)


def fit():
    verify_receipt()
    summ = {lv: json.loads((OUT / f"SUMMARY_S2_{lv}.json").read_text()) for lv in PRIMARY + SECONDARY}
    pre = json.loads(PRECHECK.read_text())
    access = access_of(summ, pre)                         # precheck AND synthetic access, before any observed fit
    with (OUT / "FIT_STARTED").open("x") as fh:
        fh.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    setup()
    res = dict(access=access)
    y = response(S["regions"]) if any(access.values()) else None
    for level in PRIMARY:
        s2 = summ[level]
        base = dict(fit_access=access[level], fit_access_synthetic=s2.get("fit_access_synthetic"),
                    O1_pass=s2["O1"]["pass"], O2_pass=s2["O2"]["pass_"],
                    O3_passing=[k for k, v in s2["O3"].items() if v["pass_"]],
                    form2_specificity_claimable=s2["form2_specificity"]["claimable"],
                    precheck_calibrated=pre["levels"][level]["calibrated"])
        if not access[level]:
            base["reading"] = ("non calibrato (verifica preliminare del generatore)" if not base["precheck_calibrated"]
                               else "nessun accesso al fit: O1 insensibile e nessun margine dichiarabile (O2)")
            res[level] = base
            continue
        res[level] = dict(base, **fit_level(level, y, s2))
        h = level[-1]
        lvm = MonthlyFileLevel(h)
        Pm = lvm.predictors(S["raw"])
        ok = Pm.notna().all(axis=1).to_numpy()
        res[level]["monthly_file_sensitivity"] = monthly_file_fit(lvm, Pm, ok)
    if any(access.values()):
        for level in SECONDARY:
            lv, P = S["lv"][level], S["P"][level]
            x = B1.procedure(lv.aggregate(y), lv, P, S["ref"], S["masks"][level], None, y)
            o = B1.outcome(x, B1.ctx_of(summ[level]), summ[level].get("adequacy_intervals", {}), None)
            res[level] = dict(descriptive=True, statistics=diagnostic(x, ("O1", "detect_general", "form2", "s0", "eq19",
                                                                         "m1_over_m0", "delta", "a")),
                              decisions=o["decisions"], calibrated=o["calibrated"])
    (OUT / "FIT_S2.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False) + "\n")
    with (OUT / "FIT_RECEIPT_S2.json").open("x") as fh:
        json.dump(dict(freeze_receipt_sha256=sha(RECEIPT),
                       summaries={lv: sha(OUT / f"SUMMARY_S2_{lv}.json") for lv in summ},
                       products={"FIT_S2.json": sha(OUT / "FIT_S2.json")}), fh, indent=1)
    print(json.dumps({k: (v.get("reading") if isinstance(v, dict) else v) for k, v in res.items()}, ensure_ascii=False))


TAU_NOTE = ("valore interno al minimo numerico del profilo, diagnostico: non è una stima di τ; la stima pubblicabile è "
            "solo O3.tau_days (O3 superato)")


def diagnostic(x, keys):
    """Observed statistics; tau at the numerical minimum is renamed as an internal diagnostic (not a tau estimate)."""
    d = {k: x[k] for k in keys}
    d["tau_internal_diagnostic_days"], d["tau_internal_note"] = x["tau"], TAU_NOTE
    return d


def fit_level(level, y, s2):
    lv, P = S["lv"][level], S["P"][level]
    yy = lv.aggregate(y)
    F.install(E)
    xf = B1.procedure(yy, lv, P, S["ref"], S["masks"][level], None, y)
    F.uninstall(E)
    xr = B1.procedure(yy, lv, P, S["ref"], S["masks"][level], None, y)
    F.install(E)
    ctx, intervals = B1.ctx_of(s2), s2.get("adequacy_intervals", {})
    of, orr = B1.outcome(xf, ctx, intervals, s2), B1.outcome(xr, ctx, intervals, s2)
    same = json.dumps(B1._decl(of), sort_keys=True, default=str) == json.dumps(B1._decl(orr), sort_keys=True, default=str)
    x, o = (xf, of) if same else (xr, orr)
    return dict(statistics=diagnostic(x, ("O1", "detect_general", "form2", "s0", "pred1", "eq19", "m1_over_m0", "delta",
                                          "a")),
                margins=x["margins"], tau_profile=x["tau_profile"], fast_equals_runner=same, **o)


def monthly_file_fit(lvm, Pm, ok):
    """Descriptive fit on the full monthly file of one hemisphere (no thresholds apply)."""
    idx = np.flatnonzero(ok)
    sub = MonthlyFileLevel.__new__(MonthlyFileLevel)
    for a in ("rows", "month", "cr", "x", "hemisphere", "cycle", "C", "Ctotal", "w", "sw", "lo_cr", "hi_cr", "block",
              "time_sign", "y"):
        v = getattr(lvm, a)
        setattr(sub, a, v.iloc[idx].reset_index(drop=True) if isinstance(v, pd.DataFrame) else v[idx])
    sub.fam_sets = [set() for _ in idx]
    P = Pm.iloc[idx].reset_index(drop=True)
    x = E.procedure(sub.y, sub, P, S["ref"], with_cv=False)
    sc = B1.scores(B1.heldout(sub.y, sub, P, train_masks(sub)))
    return dict(cells=int(len(idx)), dropped_missing_predictors=int((~ok).sum()), a=x["a"],
                tau_internal_diagnostic_days=x["tau"], tau_internal_note=TAU_NOTE,
                delta=x["delta"], s0=x["s0"], O1=sc["O1"], m1_over_m0=sc["m1_over_m0"], eq19=sc["eq19"],
                families_out_of_block="non applicate: il file mensile non ha l'elenco delle regioni (solo guardia CR)",
                note="solo descrittivo: le soglie del primario non valgono su questo campione")


# ----------------------------------------------------------------------------- freeze

def inputs():
    return [PROTOCOL, Path("scripts/eq8_s2_ssn_forms.py"), Path("scripts/eq8_b1_mwo.py"), Path("scripts/eq8_fast.py"),
            Path("scripts/eq8_hmi_r1.py"), Path("scripts/eq8_hmi_protocolC1.py"), Path("scripts/eq8_hmi_r1_prechecks.py"),
            Path("scripts/eq8_s1_ssn_monthly.py"), S1.MONTHLY, S1.DAILY, S1.SILSO_DIR / "SHA256.txt", S1.MINIMA,
            Path(E.CATALOG), Path(E.COMMON), C1.ROWS_R1, C1.RECEIPT, MONTHLY_FILE, S1_RUN]


def freeze(approval):
    if not GATE.is_file():
        raise SystemExit(f"S2 freeze refused: {GATE} missing (C long not closed)")
    if not S1_RUN.is_file():
        raise SystemExit("S2 freeze refused: S1 has not run")
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("S2 freeze requires the final protocol and an approval")
    C1.verify_receipt()
    S1.check_silso_sha()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_S2_SSN_FORMS", approval=approval, seed_base=SEED, seed_boot_stab=SEED_BOOT_STAB,
                       sha256={str(p): sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("S2 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_S2_SSN_FORMS" or r.get("sha256") != {str(p): sha(p) for p in inputs()}:
        raise SystemExit("S2 refused: receipt or fingerprints differ")
    C1.verify_receipt()
    S1.check_silso_sha()


# ----------------------------------------------------------------------------- selftest

def selftest():
    # monthly columns: SG on an exact quadratic in sqrt SSN, lags as shifts, memory as the runner's
    m = S1.GRID_M
    q = (3 + 0.02 * np.arange(len(m)) - 1e-5 * np.arange(len(m)) ** 2) ** 2
    raw = {h: pd.Series(q, index=m) for h in "NS"}
    cols = monthly_columns(raw)
    root = np.sqrt(q)
    assert np.allclose(cols["N"].A.to_numpy()[3:-3], root[3:-3])
    t = np.arange(len(m)) * S1.DAYS_PER_MONTH
    assert np.allclose(cols["N"].Adot.to_numpy()[3:-3], (0.02 - 2e-5 * np.arange(len(m)))[3:-3] / S1.DAYS_PER_MONTH)
    del t
    assert np.allclose(cols["N"].M3.to_numpy(), E.memory(pd.Series(root, index=m), 3).to_numpy(), equal_nan=True)
    # synthetic regions: three months x two hemispheres plus a sparse month
    rows = []
    fam = 0
    for (y, mo, h, n, cyc) in [(2014, 3, "N", 4, 24), (2014, 3, "S", 3, 24), (2014, 4, "N", 3, 24), (2014, 5, "N", 2, 24),
                               (2021, 6, "S", 5, 25), (2021, 7, "S", 3, 25), (2021, 8, "N", 3, 25)]:
        for i in range(n):
            fam += 1
            ts = pd.Timestamp(year=y, month=mo, day=5 + 5 * i)
            x = (ts.to_julian_date() - E.CR_EPOCH_JD) / E.CR_SYNODIC
            rows.append(dict(HARPNUM=fam, T_REC=ts.strftime("%Y.%m.%d_12:00:00_TAI"), phi_mx=1e21 * (1 + i),
                             lat_mean_deg=(15 + i) * (1 if h == "N" else -1), cycle=cyc, family_id=fam if i else 1,
                             cr=int(np.floor(x)), hemisphere=h, age_days=3.0 + i, x=x))
    reg = pd.DataFrame(rows)
    t = reg.T_REC.str[:7].str.split(".", expand=True).astype(int)
    reg["month"] = 12 * t[0] + t[1] - 1
    reg["family"], reg["flux_window_mx"] = reg.family_id, reg.phi_mx
    lvN = Level("MONTH", reg, ("N",))
    assert len(lvN.rows) == 3 and set(lvN.hemisphere) == {"N"}                      # 2014-05 (2 regions) dropped
    assert lvN.C.shape[1] == 2 + 2 + 2                                              # 2 intercepts, 2 Joy, log phi, age
    e = np.arange(len(reg), dtype=float)
    agg = lvN.aggregate(e)
    sel = reg.index[(reg.hemisphere == "N") & (reg.month == 12 * 2014 + 2)]
    assert np.isclose(agg[0], np.sum(reg.phi_mx[sel] * e[sel]) / reg.phi_mx[sel].sum())
    assert (lvN.block == (lvN.month - MONTH0) // 12).all() and lvN.cr.tolist() == lvN.month.tolist()
    assert np.allclose(lvN.time_sign, [1, 1, -1])
    masks = train_masks(lvN)
    for b, (test, train) in masks.items():
        lo, hi = lvN.lo_cr[test].min(), lvN.hi_cr[test].max()
        assert not np.any(train & test)
        assert np.all((lvN.hi_cr[train] < lo - GUARD) | (lvN.lo_cr[train] > hi + GUARD))
    # the two 2014 months are within the guard of each other: neither trains the other
    b14 = int(lvN.block[0])
    assert not masks[b14][1][0] and not masks[b14][1][1]
    lvC = Level("CR_CELLS", reg)
    assert (lvC.block == (lvC.cr - CR_ORIGIN) // E.BLOCK).all()
    lvR = Level("R1", reg)
    assert np.allclose(lvR.aggregate(e), e) and lvR.cr.tolist() == reg.month.tolist()
    # signed columns use the time sign of S1
    P = pd.DataFrame({"T0": np.full(len(lvN.rows), 2.0), f"R{E.W}": np.full(len(lvN.rows), 0.01)})
    Ts, Rs = E.signed_columns(lvN, P)
    assert np.allclose(Ts, lvN.time_sign * 2.0 / E.T_SCALE) and np.allclose(Rs, lvN.time_sign)
    # tasks: B1 slots and counts, seeds unique and inside the reserved range, secondaries where B1 had R1
    ts = list(tasks())
    seeds = [t["seed"] for t in ts]
    assert len(seeds) == len(set(seeds)) and min(seeds) >= SEED and max(seeds) <= 44_299_999 - 1000
    b1 = list(B1.tasks())
    assert len(ts) == len(b1) and all(a["slot"] == b["slot"] and a["phase"] == b["phase"] for a, b in zip(ts, b1))
    assert all(("R1" in a["levels"]) == ("R1" in b["levels"]) for a, b in zip(ts, b1))
    assert all(a["levels"][:2] == PRIMARY for a in ts)
    assert B1.SEED == SEED and B1.SEED_BOOT_STAB == SEED_BOOT_STAB
    # fit access: precheck AND synthetic access (Codex S2_R2): N not calibrated with O1 passed, S calibrated with O2
    fake = {"MONTH_N": dict(fit_access=True, O1={"pass": True}, O2={"pass_": False}),
            "MONTH_S": dict(fit_access=True, O1={"pass": False}, O2={"pass_": True})}
    pre = {"levels": {"MONTH_N": {"calibrated": False}, "MONTH_S": {"calibrated": True}}}
    for lvl in PRIMARY:
        apply_precheck(fake[lvl], lvl, pre["levels"][lvl]["calibrated"])
    assert fake["MONTH_N"]["fit_access_synthetic"] and not fake["MONTH_N"]["fit_access"]
    assert fake["MONTH_S"]["fit_access_synthetic"] and fake["MONTH_S"]["fit_access"]
    assert access_of(fake, pre) == {"MONTH_N": False, "MONTH_S": True}
    pre_both = {"levels": {lvl: {"calibrated": True} for lvl in PRIMARY}}
    assert access_of(fake, pre_both) == {"MONTH_N": False, "MONTH_S": True}    # summary already gated N
    fake_sum = {lvl: dict(fit_access=True, fit_access_synthetic=True) for lvl in PRIMARY}
    assert access_of(fake_sum, pre) == {"MONTH_N": False, "MONTH_S": True}     # fit re-checks the precheck file
    assert apply_precheck(dict(fit_access=True), "MONTH", False) == dict(fit_access=True)   # secondaries untouched
    try:
        summarize_level(Path(tempfile.mkdtemp()), "MONTH_N", None)
        raise AssertionError("primary summary without precheck accepted")
    except SystemExit:
        pass
    d = diagnostic({"tau": 400.0, "a": 1.0}, ("a",))
    assert "tau" not in d and d["tau_internal_diagnostic_days"] == 400.0
    # receipts refused without the gate
    global GATE
    saved = GATE
    GATE = Path(tempfile.mkdtemp()) / "C_LUNGO_CHIUSO"
    try:
        freeze("x")
        raise AssertionError("freeze without gate accepted")
    except SystemExit:
        pass
    GATE = saved
    print("S2 selftest OK", dict(tasks=len(ts), with_secondaries=sum(len(t["levels"]) > 2 for t in ts)))


# ----------------------------------------------------------------------------- main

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
        (out / "AUDIT_S2.json").write_text(json.dumps(audit(), indent=1, default=float) + "\n")
        print(json.dumps({k: {kk: v[kk] for kk in ("rows", "columns", "rank", "blocks_full_rank", "blocks_total",
                                                    "cells_cycle_differs_from_first",
                                                    "rows_time_sign_differs_from_cycle_sign", "months")}
                          for k, v in audit()["levels"].items()}))
    elif a.stage == "timing":
        setup()
        S["gen"] = B1.generator(synthetic_response(S), S)
        for t in [t for t in tasks({1})][:1] + [t for t in tasks({7})][:1] + [t for t in tasks({141})][:1]:
            t0 = time.time()
            B1.one(t)
            print(f"slot {t['slot']} levels {t['levels']}: {time.time() - t0:.1f} s", flush=True)
        n = {}
        for t in tasks():
            n[t["levels"]] = n.get(t["levels"], 0) + 1
        print("tasks by levels:", {"+".join(k): v for k, v in n.items()})
    elif a.stage == "dry":
        out = Path(a.out or "/tmp/eq8_s2_dry")
        if out.resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dry run must be written outside results/")
        out.mkdir(parents=True, exist_ok=True)
        setup()
        np.savez(out / "GENERATOR_DRY.npz", **B1.generator(synthetic_response(S), S))
        power(out, a.procs, out / "GENERATOR_DRY.npz", a.limit)
        for level in PRIMARY + SECONDARY:
            s = summarize_level(out, level, True)          # dry run: no precheck, declared as calibrated
            print(level, json.dumps({k: s[k] for k in ("O1", "fit_access") if k in s}, default=float)[:600])
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "precheck":
        precheck(a.procs)
    elif a.stage == "power":
        verify_receipt()
        pre = json.loads(PRECHECK.read_text())
        if not pre["proceed"]:
            raise SystemExit("S2 power refused: the precheck found both hemispheres not calibrated")
        power(OUT, a.procs, GENERATOR)
    elif a.stage == "summary":
        out = Path(a.out) if a.out else OUT
        if out.resolve() == OUT.resolve():
            verify_receipt()
            pre = json.loads(PRECHECK.read_text())
            cal = {lv: pre["levels"][lv]["calibrated"] for lv in PRIMARY}
        else:
            cal = {lv: True for lv in PRIMARY}               # outside results/: dry products, no precheck
        for level in PRIMARY + SECONDARY:
            s = summarize_level(out, level, cal.get(level))
            print(level, json.dumps({k: s[k] for k in ("O1", "O2", "O3", "fit_access") if k in s}, default=float)[:3000])
    elif a.stage == "fit":
        fit()


if __name__ == "__main__":
    main()
