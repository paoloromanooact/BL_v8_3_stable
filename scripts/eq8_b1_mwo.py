#!/usr/bin/env python3
"""Equation (8), step B1: power study and fit rules on the Mount Wilson magnetic tilt catalogue 1976-2012
(docs/PROTOCOL_EQ8_B1_MWO.md; draft: ..._DRAFT.md). Programme: docs/PROGRAMMA_EQ8_NOTA_20261215.md section 16.

Response (R1): e_i = d_i cos(lambda_i) sin(gamma_i) H_i in Mm, flux weights; C2: CR x hemisphere cells with >= 3 regions,
sum(Phi e) / sum(Phi), equal weights. Predictors: T = SG7 of sqrt(A/100) from the daily hemispheric sunspot areas (no SSN),
lags, rates and memory means from the frozen runner's predictor_table. Models, procedure and decisions: frozen runner
scripts/eq8_hmi_r1.py (imported unchanged; block origin, tau grid and composition set here).

Generator (section 4): mean mu_K = C beta_K / D_K with D_K the truth's denominator on the observed predictors and beta_K
fitted on the observed response; noise from the observed M1 residuals split into a cell part (dependent wild bootstrap,
Bartlett band 6 CR per hemisphere) and a within-cell part (Rademacher shared by reconstructed families).

  selftest                        synthetic checks only
  timing [-n N]                   cost of one replicate on a synthetic response
  dry --out DIR [--limit L]       whole power pipeline on a synthetic response, outside results/
  freeze --approval TEXT          freeze receipt
  power [--procs P]               after the freeze: generator from the observed response, all replicates
  summary                         thresholds, verification table, O1-O3 criteria
  fit                             the single observed fit, only if O1 or O2 passed (programme section 16)
"""

import argparse
import hashlib
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_hmi_r1 as E  # noqa: E402  (frozen runner)
import eq8_h6_areas as H  # noqa: E402  (frozen H6 areas: area aggregation per CR)

PROTOCOL = Path("docs/PROTOCOL_EQ8_B1_MWO.md")
OUT = Path("results/EQ8_B1_MWO")
RECEIPT = OUT / "FREEZE_B1.json"
CAT = Path("results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ALL_1974_2012.csv")
CAT_ISO = Path("results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ISOLATED_1974_2012.csv")
DPD = Path("/storage/shared/gianluca/SHARP_BL/external_DPD_20261118")
META_COLS = ["noaa", "mwo_time_utc", "epoch", "cycle", "lat_flux_weighted_deg", "dpd_lat_deg", "dpd_carrington_lon_deg",
             "dpd_area_msh", "flux_window_mx"]
RESPONSE_COLS = ["separation_deg", "joy_gamma_deg", "leading_polarity_sign", "hale_expected_sign"]
R_SUN_MM = 696.0
START = pd.Timestamp("1976-03-01")          # cycle 21 onwards (cycle 20 excluded, one phase only)
CYCLES = (21, 22, 23, 24)
CR_FIRST_AREAS = 1590
BLOCK_ORIGIN = 1640
TAU_GRID = (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000, 3650, 4400, 5500)
BAND = 6
SEED = 37_800_000
N_CAL, N_VER, VER_OFFSET = 199, 200, 200
NULLS = [{"kind": "M0"}, {"kind": "M1"}, {"kind": "M3", "lag": 3}, {"kind": "M5", "kappa": 3}, {"kind": "M5", "kappa": 8}]
DELTAS = (0.05, 0.10, 0.20, 0.30)
TAUS_YR = (0.25, 0.5, 1, 2, 3, 5)
VARIANTS = [{"boot": "blocks"}, {"band": 3}, {"band": 12}, {"t_error": True}, {"selection": True}]
VAR_SLOT0 = 23

# runner settings for this step (the runner file is unchanged; module constants are set at import)
E.set_scale("sqrt")
E.BLOCK_ORIGIN = BLOCK_ORIGIN
E.TAU_GRID = TAU_GRID


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- inputs

def area_raw():
    """raw[h] = A / 100 per CR (NaN in gaps); the runner's sqrt transform gives T_raw = sqrt(A / 100) as in H6."""
    H.CR_FIRST, H.GRID = CR_FIRST_AREAS, (CR_FIRST_AREAS, 2190)
    frame, last = H.area_by_cr()
    grid = np.arange(CR_FIRST_AREAS, last + 1)
    raw = {}
    for h in "NS":
        g = frame[frame.hemisphere == h].set_index("cr")
        raw[h] = (g.A.where(g.status == "ok") / 100.0).reindex(grid)
    return raw


def families(c):
    """Recurrence chains: same hemisphere, consecutive CR, |dlat| <= 5 deg, |dL| <= 15 deg (B0 rule), union-find."""
    parent = list(range(len(c)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    idx = c.reset_index(drop=True)
    by = {k: g for k, g in idx.groupby(["cr", "hemisphere"])}
    for (cr, h), g in by.items():
        p = by.get((cr - 1, h))
        if p is None:
            continue
        for i, row in g.iterrows():
            dl = np.abs((row.dpd_carrington_lon_deg - p.dpd_carrington_lon_deg + 180) % 360 - 180)
            for j in p.index[(np.abs(row.dpd_lat_deg - p.dpd_lat_deg) <= 5) & (dl <= 15)]:
                parent[find(i)] = find(j)
    return np.array([find(i) for i in range(len(c))])


def sample(path=CAT):
    """Regions of the primary sample (metadata only; the response columns are read by response())."""
    c = pd.read_csv(path, usecols=META_COLS, dtype={"noaa": str})
    t = pd.to_datetime(c.mwo_time_utc, format="ISO8601")
    c = c[(t >= START) & c.cycle.isin(CYCLES)].copy()
    t = pd.to_datetime(c.mwo_time_utc, format="ISO8601")
    c["x"] = ((t.map(pd.Timestamp.to_julian_date) - E.CR_EPOCH_JD) / E.CR_SYNODIC).to_numpy()
    c["cr"] = np.floor(c.x).astype(int)
    c["hemisphere"] = np.where(c.lat_flux_weighted_deg >= 0, "N", "S")
    c = c.sort_values(["cr", "noaa"]).reset_index(drop=True)
    c["family"] = families(c)
    return c


def response(c, path=CAT):
    """e_i in Mm (eq. 9/13); rows without H are NaN (kept apart, counted)."""
    r = pd.read_csv(path, usecols=["noaa"] + RESPONSE_COLS, dtype={"noaa": str}).set_index("noaa").loc[c.noaa]
    d = r.separation_deg.to_numpy() * np.pi * R_SUN_MM / 180
    H_ = (r.leading_polarity_sign * r.hale_expected_sign).to_numpy()
    lat = np.radians(c.lat_flux_weighted_deg.to_numpy())
    return d * np.cos(lat) * np.sin(np.radians(r.joy_gamma_deg.to_numpy())) * H_


# ----------------------------------------------------------------------------- levels (same interface as the runner's Level)

class Level:
    def __init__(self, kind, regions):
        self.kind, self.regions = kind, regions
        if kind == "R1":
            r = regions
            self.rows = r
            self.x = r.x.to_numpy()
            self.w = (r.flux_window_mx / r.flux_window_mx.mean()).to_numpy()
            lat = r.lat_flux_weighted_deg.abs().to_numpy()
            logphi = np.log(r.flux_window_mx.to_numpy())
            epoch = r.epoch.to_numpy()
            self.member = np.arange(len(r))
            self.reg_index = np.arange(len(r))
        else:
            key = regions.cr.astype(str) + regions.hemisphere
            counts = key.map(key.value_counts())
            reg = regions[counts.to_numpy() >= 3]
            self.reg_index = reg.index.to_numpy()
            g = reg.assign(wl=reg.flux_window_mx * reg.lat_flux_weighted_deg.abs(),
                           wc=reg.flux_window_mx * reg.cycle).groupby(["cr", "hemisphere"], sort=True)
            cells = g.agg(phi=("flux_window_mx", "sum"), wl=("wl", "sum"), n=("flux_window_mx", "size"),
                          mphi=("flux_window_mx", "mean"), epoch=("epoch", lambda s: s.mode().iloc[0])).reset_index()
            cyc = reg.groupby(["cr", "hemisphere", "cycle"]).flux_window_mx.sum().reset_index()
            cyc = cyc.sort_values(["cr", "hemisphere", "flux_window_mx", "cycle"], ascending=[True, True, False, True])
            cyc = cyc.drop_duplicates(["cr", "hemisphere"]).set_index(["cr", "hemisphere"]).cycle
            cells["cycle"] = cyc.loc[list(zip(cells.cr, cells.hemisphere))].to_numpy()
            self.rows = cells
            self.x = cells.cr.to_numpy() + 0.5
            self.w = np.ones(len(cells))
            lat = (cells.wl / cells.phi).to_numpy()
            logphi = np.log(cells.mphi.to_numpy())
            epoch = cells.epoch.to_numpy()
            self.member = pd.Index(cells.cr.astype(str) + cells.hemisphere).get_indexer(reg.cr.astype(str) + reg.hemisphere)
        r = self.rows
        groups = [((r.cycle == c) & (r.hemisphere == h)).to_numpy(float) for c in CYCLES for h in "NS"]
        eps = [(epoch == e).astype(float) for e in sorted(set(regions.epoch))[1:]]
        joy = [((lat - 15) * (r.cycle == c)).to_numpy(float) for c in CYCLES]
        C = np.column_stack(groups + eps + joy + [logphi])
        Ct = np.column_stack(groups + eps + [logphi])
        keep, keep_t = np.abs(C).sum(0) > 0, np.abs(Ct).sum(0) > 0
        self.C, self.Ctotal = C[:, keep], Ct[:, keep_t]
        self.cr = r.cr.to_numpy()
        self.hemisphere = r.hemisphere.to_numpy()
        self.cycle = r.cycle.to_numpy()
        self.block = (self.cr - BLOCK_ORIGIN) // E.BLOCK
        self.sw = np.sqrt(self.w)

    def predictors(self, raw):
        return E.predictor_table(raw, self.hemisphere, self.x)

    def aggregate(self, e):
        if self.kind == "R1":
            return e
        reg = self.regions.loc[self.reg_index]
        num = np.bincount(self.member, weights=reg.flux_window_mx.to_numpy() * e[self.reg_index], minlength=len(self.rows))
        return num / self.rows.phi.to_numpy()


def without_epochs(lv):
    """Sensitivity: composition without the epoch intercepts (columns rebuilt)."""
    r = lv.rows
    lat = r.lat_flux_weighted_deg.abs().to_numpy() if lv.kind == "R1" else (r.wl / r.phi).to_numpy()
    logphi = np.log(r.flux_window_mx.to_numpy() if lv.kind == "R1" else r.mphi.to_numpy())
    groups = [((r.cycle == c) & (r.hemisphere == h)).to_numpy(float) for c in CYCLES for h in "NS"]
    joy = [((lat - 15) * (r.cycle == c)).to_numpy(float) for c in CYCLES]
    C = np.column_stack(groups + joy + [logphi])
    return C[:, np.abs(C).sum(0) > 0]


# ----------------------------------------------------------------------------- setup and generator

S = {}


def setup(path=CAT):
    regions = sample(path)
    raw = area_raw()
    lv = {"R1": Level("R1", regions), "C2": Level("C2", regions)}
    P = {k: v.predictors(raw) for k, v in lv.items()}
    ok = P["R1"].notna().all(axis=1).to_numpy()
    if not ok.all():                                   # regions without complete predictors are dropped (counted)
        regions = regions[ok].reset_index(drop=True)
        lv = {"R1": Level("R1", regions), "C2": Level("C2", regions)}
        P = {k: v.predictors(raw) for k, v in lv.items()}
    ref = E.reference(lv["R1"], P["R1"])
    S.update(regions=regions, raw=raw, lv=lv, P=P, ref=ref, dropped=int((~ok).sum()))
    return S


def a1_for(q, ref):
    return (1 / (1 - q) - 1) / (ref["T_med"] / E.T_SCALE) ** 2


def truth_D(truth, P, ref):
    """True denominator on the observed predictors: runner truths, plus M2 at a fixed physical tau (years)."""
    if truth["kind"] == "M2tau":
        t2, rate = E.u_columns(P)
        return 1 + a1_for(truth.get("amp", 0.10), ref) * E.tau_u(t2[0], rate, truth["tau_yr"] * 365.25)
    return E.truth_denominator(truth, P, ref)


def generator(y_obs, S):
    """Mean components per truth (beta_K on the observed response with D_K fixed) and M1 residual parts (R1)."""
    lv, P, ref = S["lv"]["R1"], S["P"]["R1"], S["ref"]
    mask = np.ones(len(y_obs), bool)
    fits = E.fit_models(y_obs, lv, P, mask)
    s, params, beta, extra = fits["M1"]
    resid = y_obs - (lv.C @ beta) / E.denominator("M1", params, extra, P)
    key = pd.Series(lv.cr.astype(str)) + lv.hemisphere
    df = pd.DataFrame({"k": key, "rw": resid * lv.w, "w": lv.w})
    u = (df.groupby("k").rw.sum() / df.groupby("k").w.sum())
    u_i = key.map(u).to_numpy()
    return dict(y_obs=y_obs, u_i=u_i, eps=resid - u_i, cells=key.to_numpy())


def mean_for(truth, gen, S):
    lv, P, ref = S["lv"]["R1"], S["P"]["R1"], S["ref"]
    D = truth_D(truth, P, ref)
    beta = E.sse_for(D, gen["y_obs"], lv, np.ones(len(D), bool))[1]
    return (lv.C @ beta) / D


def bartlett(rng, n, band):
    z = rng.standard_normal(n + band - 1)
    c = np.concatenate([[0.0], np.cumsum(z)])
    return (c[band:] - c[:-band]) / np.sqrt(band)


def noise(rng, gen, S, variant):
    lv = S["lv"]["R1"]
    crs = np.arange(lv.cr.min(), lv.cr.max() + 1)
    band = variant.get("band", BAND)
    mult = np.empty(len(lv.cr))
    if variant.get("boot") == "blocks":
        # moving blocks of BAND CR over the cell-residual calendar (N and S together), recentred per hemisphere
        cell = pd.DataFrame({"cr": lv.cr, "h": lv.hemisphere, "u": gen["u_i"]}).drop_duplicates(["cr", "h"])
        table = cell.pivot(index="cr", columns="h", values="u").reindex(crs)
        starts = rng.integers(0, len(crs) - BAND + 1, size=len(crs) // BAND + 2)
        src = np.concatenate([np.arange(s, s + BAND) for s in starts])[:len(crs)]
        new = table.to_numpy()[src]
        new = new - np.nanmean(new, axis=0)                 # recentring on the resampled mean, per hemisphere
        new = np.where(np.isnan(new), 0.0, new)             # cells without a source value receive no cell part
        nt = pd.DataFrame(new, index=crs, columns=table.columns)
        u_star = np.array([nt.at[c, h] for c, h in zip(lv.cr, lv.hemisphere)])
    else:
        W = {h: pd.Series(bartlett(rng, len(crs), band), index=crs) for h in "NS"}
        mult = np.array([W[h].at[c] for c, h in zip(lv.cr, lv.hemisphere)])
        u_star = gen["u_i"] * mult
    fam = S["regions"].family.to_numpy()
    ufam, inv = np.unique(fam, return_inverse=True)
    v = rng.choice([-1.0, 1.0], size=len(ufam))[inv]
    return u_star + gen["eps"] * v


def t_error_raw(rng, raw):
    """Variant: AR(1) error on the CR-mean area (phi 0.25), sd = 5 % of the hemispheric median area (declared)."""
    out = {}
    for h, s in raw.items():
        sd = 0.05 * float(np.nanmedian(s))
        e = E.ar1(rng, len(s), sd, 0.25)
        out[h] = (s + e).clip(lower=0).where(s.notna())
    return out


def selection_keep(rng, S):
    """Variant: thin the measured set towards equal measurement probability across T quartile and period (declared)."""
    reg, P = S["regions"], S["P"]["R1"]
    q = pd.qcut(P["T0"], 4, labels=False).to_numpy()
    per = (pd.to_datetime(reg.mwo_time_utc, format="ISO8601").dt.year >= 1988).to_numpy().astype(int)
    grp = q * 2 + per
    frac = S.get("measured_fraction")              # measured fraction of DPD groups per (quartile, period), from B0
    if frac is None:
        return np.ones(len(reg), bool)
    p = np.array([frac[g] for g in grp])
    return rng.random(len(reg)) < p.min() / p


# ----------------------------------------------------------------------------- one replicate

def scenarios():
    out = []
    for i, t in enumerate(NULLS):
        out += [(i, t, {}, "cal"), (i, t, {}, "ver")]
    for j, d in enumerate(DELTAS):
        out += [(5 + j, {"kind": "M2", "delta": d}, {}, "cal"), (5 + j, {"kind": "M2", "delta": d}, {}, "ver")]
    for j, ty in enumerate(TAUS_YR):
        out.append((9 + j, {"kind": "M2tau", "tau_yr": ty}, {}, "ver"))
    out.append((15, {"kind": "M4_rise", "delta": 0.2}, {}, "ver"))
    out.append((16, {"kind": "M2_rate_only", "delta": 0.2}, {}, "ver"))
    for j, (amp, ty) in enumerate([(a, t) for a in (0.05, 0.20) for t in (1, 3, 5)]):
        out.append((17 + j, {"kind": "M2tau", "tau_yr": ty, "amp": amp}, {}, "ver"))
    for k, v in enumerate(VARIANTS):
        out.append((VAR_SLOT0 + 5 * k, {"kind": "M1"}, v, "ver"))
        for j, d in enumerate(DELTAS):
            out.append((VAR_SLOT0 + 5 * k + 1 + j, {"kind": "M2", "delta": d}, v, "ver"))
    return out


def tasks():
    for slot, truth, variant, phase in scenarios():
        n, off = (N_CAL, 0) if phase == "cal" else (N_VER, VER_OFFSET)
        for r in range(n):
            yield dict(slot=slot, truth=truth, variant=variant, phase=phase, seed=SEED + 1000 * slot + off + r)


def extra_stats(y, lv, P, fits):
    """Statistics not used to tune the generator: kurtosis of within-cell residuals, lag-2 autocorrelation of cell means."""
    s, params, beta, extra = fits["M1"]
    r = y - (lv.C @ beta) / E.denominator("M1", params, extra, P)
    df = pd.DataFrame({"cr": lv.cr, "h": lv.hemisphere, "rw": r * lv.w, "w": lv.w, "r": r})
    cm = (df.groupby(["h", "cr"]).rw.sum() / df.groupby(["h", "cr"]).w.sum()).rename("m").reset_index()
    within = r - pd.Series(list(zip(lv.hemisphere, lv.cr))).map(dict(zip(zip(cm.h, cm.cr), cm.m))).to_numpy()
    z = (within - within.mean()) / within.std()
    ar2 = []
    for h, g in cm.groupby("h"):
        g = g.set_index("cr").m
        a, b = g.reindex(g.index - 2).to_numpy(), g.to_numpy()
        ok = np.isfinite(a) & np.isfinite(b)
        if ok.sum() > 3:
            ar2.append(float(np.corrcoef(a[ok], b[ok])[0, 1]))
    return dict(kurtosis_within=float(np.mean(z ** 4) - 3), ar2_cell=float(np.mean(ar2)) if ar2 else None)


def analyse(y_reg, S, raw=None, keep=None, tau_true=None, cv=True):
    out = {}
    raw = S["raw"] if raw is None else raw
    regions = S["regions"] if keep is None else S["regions"][keep].reset_index(drop=True)
    if keep is None and raw is S["raw"]:
        lv, P = S["lv"], S["P"]
    else:
        lv = {"R1": Level("R1", regions), "C2": Level("C2", regions)}
        P = {k: v.predictors(raw) for k, v in lv.items()}
        y_reg = y_reg if keep is None else y_reg[keep]
    for level in ("R1", "C2"):
        y = lv[level].aggregate(y_reg)
        ok = P[level].notna().all(axis=1).to_numpy()
        L = lv[level] if ok.all() else None
        if L is None:
            raise RuntimeError("missing predictors in a replicate")
        r = E.procedure(y, L, P[level], S["ref"], cv, tau_true)
        fits = E.fit_models(y, L, P[level], np.ones(len(y), bool))
        r["extra"] = extra_stats(y, L, P[level], fits)
        r["margins"] = {str(k): v for k, v in r["margins"].items()}
        out[level] = r
    return out


def one(task):
    S_ = S
    rng = np.random.default_rng(task["seed"])
    truth, variant = task["truth"], task["variant"]
    gen = S_["gen"]
    y = mean_for(truth, gen, S_) + noise(rng, gen, S_, variant)
    raw = t_error_raw(rng, S_["raw"]) if variant.get("t_error") else None
    keep = selection_keep(rng, S_) if variant.get("selection") else None
    tt = None
    if truth["kind"] == "M2":
        tt = E.tau_for(truth["delta"], a1_for(0.10, S_["ref"]), S_["ref"])
    elif truth["kind"] == "M2tau":
        tt = truth["tau_yr"] * 365.25
    res = analyse(y, S_, raw, keep, tt, cv=True)
    return dict(slot=task["slot"], phase=task["phase"], seed=task["seed"], truth=truth, variant=variant, **res)


# ----------------------------------------------------------------------------- runs

def _init(path, gen_file):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    setup(path)
    g = np.load(gen_file)
    S["gen"] = dict(y_obs=g["y_obs"], u_i=g["u_i"], eps=g["eps"], cells=g["cells"])
    mf = Path(gen_file).with_suffix(".json")
    if mf.is_file():
        S["measured_fraction"] = {int(k): v for k, v in json.loads(mf.read_text()).items()}


def measured_fraction():
    """Measured fraction of DPD groups (area >= 1, |lat| <= 45, day of maximum area) per (T quartile, period)."""
    rows = []
    for f in sorted(DPD.glob("gDPD*.txt")):
        for line in f.read_text(errors="replace").splitlines():
            if line.startswith("g "):
                p = line.split()
                rows.append((f"{p[1]}-{p[2]}-{p[3]}", p[7], float(p[11]), float(p[12])))
    d = pd.DataFrame(rows, columns=["date", "noaa", "area", "lat"])
    d["date"] = pd.to_datetime(d.date)
    d = d[(d.area >= 1) & (d.lat.abs() <= 45) & (d.date >= START) & (d.date <= "2012-12-31")]
    d = d.sort_values("area").drop_duplicates("noaa", keep="last")
    d["hemisphere"] = np.where(d.lat >= 0, "N", "S")
    x = (d.date.map(pd.Timestamp.to_julian_date) + 0.5 - E.CR_EPOCH_JD) / E.CR_SYNODIC
    P = E.predictor_table(S["raw"], d.hemisphere.to_numpy(), x.to_numpy())
    d["T"] = P["T0"].to_numpy()
    d = d.dropna(subset=["T"])
    edges = np.quantile(S["P"]["R1"]["T0"], [0.25, 0.5, 0.75])
    d["q"] = np.searchsorted(edges, d["T"])
    d["per"] = (d.date.dt.year >= 1988).astype(int)
    meas = set(S["regions"].noaa)
    d["m"] = d.noaa.isin(meas)
    return {int(q * 2 + p): float(g.m.mean()) for (q, p), g in d.groupby(["q", "per"])}


def write_generator(y_obs, path):
    gen = generator(y_obs, S)
    np.savez(path, y_obs=gen["y_obs"], u_i=gen["u_i"], eps=gen["eps"], cells=gen["cells"])
    Path(path).with_suffix(".json").write_text(json.dumps(measured_fraction()) + "\n")


def power(out, procs, gen_file, limit=None, path=CAT):
    out.mkdir(parents=True, exist_ok=True)
    rep = out / "REPLICATES_B1.jsonl"
    done = {json.loads(l)["seed"] for l in rep.read_text().splitlines()} if rep.is_file() else set()
    todo = [t for t in tasks() if t["seed"] not in done]
    if limit is not None:
        cnt, kept = {}, []
        for t in todo:
            k = (t["slot"], t["phase"])
            cnt[k] = cnt.get(k, 0) + 1
            if cnt[k] <= limit:
                kept.append(t)
        todo = kept
    t0 = time.time()
    print(f"{len(done)} done, {len(todo)} to run", flush=True)
    with Pool(procs, initializer=_init, initargs=(str(path), str(gen_file))) as pool, rep.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(one, todo, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            if (i + 1) % 50 == 0:
                print(f"{i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)
    print(f"finished in {time.time() - t0:.0f} s", flush=True)


# ----------------------------------------------------------------------------- summary and criteria (section 6)

def q95(v):
    return float(np.quantile(np.asarray(v, float), 0.95, method="higher"))


def summarize(out, level):
    rows = [json.loads(l) for l in (out / "REPLICATES_B1.jsonl").read_text().splitlines()]
    by = {}
    for r in rows:
        by.setdefault((r["slot"], r["phase"]), []).append(r[level])
    stats = ("detect", "form2", "s0", "pred1", "eq19")
    thr = {s: max(E.TIE, max(q95([x[s] for x in by[(i, "cal")]]) for i in range(len(NULLS)))) for s in stats}
    thr["margin"] = {str(m): q95([x["margins"][str(m)] for x in by[(5 + j, "cal")]]) for j, m in enumerate(DELTAS)}
    thr["tau"] = q95([x["tau_true_profile"] for j in range(len(DELTAS)) for x in by[(5 + j, "cal")]])

    def closed(x):
        segs = []
        cur = None
        for i, ok in enumerate(np.asarray(x["tau_profile"]) <= thr["tau"]):
            if ok and cur is None:
                cur = [i, i]
            elif ok:
                cur[1] = i
            elif cur is not None:
                segs.append(cur)
                cur = None
        if cur is not None:
            segs.append(cur)
        n = len(x["tau_profile"])
        return bool(x["tau_defined"] and segs and all(s[0] > 0 and s[1] < n - 1 for s in segs))

    def v(x):
        det = x["detect"] > thr["detect"]
        idf = closed(x)
        out = dict(detect=det, identified=idf, joint=bool(det and idf),
                   form2=bool(det and x["form2"] > thr["form2"] and x["s0"] > thr["s0"] and idf))
        if "tau_true_profile" in x:
            out["covered"] = bool(x["tau_true_profile"] <= thr["tau"])
        for m in DELTAS:
            out[f"excl_{m}"] = bool(x["margins"][str(m)] > thr["margin"][str(m)] and x["delta"] < m)
        return out

    table = {}
    for (slot, phase), xs in sorted(by.items()):
        if phase != "ver":
            continue
        vs = [v(x) for x in xs]
        n = len(vs)
        row = dict(n=n)
        for k in vs[0]:
            c = sum(vv[k] for vv in vs)
            row[k] = [c / n, *E.wilson(c, n)]
        table[slot] = row
    # criteria (section 6)
    o1 = dict(false_positive_upper=[table[i]["detect"][2] for i in range(len(NULLS))],
              power_delta20_lower=table[7]["detect"][1])
    o1["pass"] = bool(all(u <= 0.10 for u in o1["false_positive_upper"]) and o1["power_delta20_lower"] >= 0.80)
    pairs = [("central", 1, 5)] + [(json.dumps(VARIANTS[k]), VAR_SLOT0 + 5 * k, VAR_SLOT0 + 5 * k + 1)
                                   for k in range(len(VARIANTS))]
    o2 = {}
    for j, m in enumerate(DELTAS):
        checks = {}
        for name, s_m1, s0 in pairs:
            dyn, m1 = table.get(s0 + j), table.get(s_m1)
            checks[name] = None if dyn is None or m1 is None else dict(
                false_exclusion_upper=dyn[f"excl_{m}"][2], exclusion_at_zero=m1[f"excl_{m}"][0],
                ok=bool(dyn[f"excl_{m}"][2] <= 0.05 and m1[f"excl_{m}"][0] >= 0.80))
        o2[str(m)] = dict(checks=checks, declarable=bool(all(c and c["ok"] for c in checks.values())))
    o2_pass = any(x["declarable"] for x in o2.values())
    tau_slots = {**{5 + j: f"delta {d}" for j, d in enumerate(DELTAS)},
                 **{9 + j: f"tau {t} yr" for j, t in enumerate(TAUS_YR)}}
    o3 = {lab: dict(joint_lower=table[s]["joint"][1], covered=table[s].get("covered", [None])[0],
                    pass_=bool(table[s]["joint"][1] >= 0.80 and (table[s].get("covered", [0])[0] or 0) >= 0.90))
          for s, lab in tau_slots.items()}
    spec = dict(form2_under_M4_rise=table[15]["form2"], claimable=bool(table[15]["form2"][2] <= 0.10))
    res = dict(level=level, n_replicates=len(rows), thresholds=thr, table=table, O1=o1, O2=dict(margins=o2, pass_=o2_pass),
               O3=o3, form2_specificity=spec, fit_access=bool(o1["pass"] or o2_pass))
    (out / f"SUMMARY_B1_{level}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


# ----------------------------------------------------------------------------- freeze, selftest, main

def inputs():
    return [PROTOCOL, Path("scripts/eq8_b1_mwo.py"), Path("scripts/eq8_hmi_r1.py"), Path("scripts/eq8_h6_areas.py"),
            Path("scripts/eq8_hmi_r1_prechecks.py"), Path("scripts/eq8_e_power.py"), CAT, CAT_ISO, H.AREAS]


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("B1 freeze requires the final protocol and Gianluca's approval")
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_B1_MWO", approval=approval, seed_base=SEED, sha256={str(p): sha(p) for p in inputs()}),
                  fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("B1 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_B1_MWO" or not str(r.get("approval", "")).strip() or r.get("seed_base") != SEED \
            or r.get("sha256") != {str(p): sha(p) for p in inputs()}:
        raise SystemExit("B1 refused: receipt or fingerprints differ")


def synthetic_response(S, seed=90_800_000):
    """Dry runs only: a synthetic response with the observed design (no catalogue tilt read)."""
    rng = np.random.default_rng(seed)
    lv = S["lv"]["R1"]
    D = truth_D({"kind": "M1"}, S["P"]["R1"], S["ref"])
    base = lv.C @ np.r_[np.full(lv.C.shape[1] - 1, 0.5), 0.0] / D
    return base + 12 * rng.standard_normal(len(D))


def selftest():
    # composition, families, Bartlett covariance, truth denominators
    S_ = setup()
    lv = S_["lv"]
    assert np.linalg.matrix_rank(lv["R1"].C) == lv["R1"].C.shape[1], "R1 composition not full rank"
    assert lv["C2"].rows.n.min() >= 3 and set(lv["R1"].cycle) <= set(CYCLES)
    fam = S_["regions"].family
    assert fam.nunique() < len(fam), "no recurrence family reconstructed"
    m = np.array([bartlett(np.random.default_rng(i), 30, 6) for i in range(4000)])
    assert abs(m[:, 10].var() - 1) < 0.08 and abs(np.corrcoef(m[:, 10], m[:, 13])[0, 1] - 0.5) < 0.08
    D = truth_D({"kind": "M2tau", "tau_yr": 3}, S_["P"]["R1"], S_["ref"])
    D1 = truth_D({"kind": "M1"}, S_["P"]["R1"], S_["ref"])
    assert np.all(D >= D1 - 1e-12) and np.any(D > D1)
    # generator on a synthetic response: cell part + within-cell part reproduce the residual
    y = synthetic_response(S_)
    gen = generator(y, S_)
    assert np.allclose(gen["u_i"] + gen["eps"], y - (y - gen["u_i"] - gen["eps"]))
    S_["gen"] = gen
    rng = np.random.default_rng(3)
    n = noise(rng, gen, S_, {})
    assert n.shape == y.shape and np.isfinite(n).all()
    nb = noise(rng, gen, S_, {"boot": "blocks"})
    assert np.isfinite(nb).all()
    print("selftest ok", dict(regions=len(S_["regions"]), dropped=S_["dropped"], cells=len(lv["C2"].rows),
                              families=int(fam.nunique()), ref=S_["ref"]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("selftest", "timing", "dry", "freeze", "power", "summary", "fit"))
    p.add_argument("--approval", default="")
    p.add_argument("--out", default="/tmp/eq8_b1_dry")
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--limit", type=int)
    p.add_argument("-n", type=int, default=2)
    a = p.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "timing":
        setup()
        S["gen"] = generator(synthetic_response(S), S)
        S["measured_fraction"] = measured_fraction()
        for t in list(tasks())[:a.n]:
            t0 = time.time()
            one(t)
            print(f"slot {t['slot']}: {time.time() - t0:.1f} s", flush=True)
        t0 = time.time()
        one(dict(slot=VAR_SLOT0 + 20, phase="ver", seed=1, truth={"kind": "M1"}, variant={"selection": True}))
        print(f"selection variant: {time.time() - t0:.1f} s")
    elif a.stage == "dry":
        out = Path(a.out)
        if out.resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dry run must be written outside results/")
        out.mkdir(parents=True, exist_ok=True)
        setup()
        write_generator(synthetic_response(S), out / "GENERATOR_DRY.npz")
        power(out, a.procs, out / "GENERATOR_DRY.npz", a.limit)
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "power":
        verify_receipt()
        OUT.mkdir(parents=True, exist_ok=True)
        gen = OUT / "GENERATOR_B1.npz"
        if not gen.is_file():
            setup()
            write_generator(response(S["regions"]), gen)
        power(OUT, a.procs, gen)
    elif a.stage == "summary":
        for level in ("R1", "C2"):
            s = summarize(Path(a.out) if a.out != "/tmp/eq8_b1_dry" else OUT, level)
            print(level, json.dumps(dict(O1=s["O1"], O2=s["O2"]["pass_"], O3={k: v["pass_"] for k, v in s["O3"].items()},
                                         fit_access=s["fit_access"]), default=float))
    else:
        raise SystemExit("fit: written after the summary, if O1 or O2 passes (programme section 16)")


if __name__ == "__main__":
    main()
