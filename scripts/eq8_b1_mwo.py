#!/usr/bin/env python3
"""Equation (8), step B1: power study and fit rules on the Mount Wilson magnetic tilt catalogue 1976-2012
(docs/PROTOCOL_EQ8_B1_MWO.md; draft with rev. 2 and rev. 3: ..._DRAFT.md). Programme: docs/PROGRAMMA_EQ8_NOTA_20261215.md
sections 16-17.

Response: e_i = d_i cos(lambda_i) sin(gamma_i) H_i in Mm (R1, flux weights); C2 = CR x hemisphere cells with >= 3 regions,
sum(Phi e) / sum(Phi), equal weights. C2 GOVERNS the verdicts; R1 is reported for comparison. Predictors: T = SG7 of
sqrt(A/100) from the daily hemispheric sunspot areas (no SSN), with the frozen runner's predictor_table. Composition
(rev. 3): cycle x hemisphere intercepts, Joy slope per cycle, log Phi (no epoch intercepts; epochs = descriptive
sensitivity). Models from the frozen runner (scripts/eq8_hmi_r1.py, imported unchanged) with the equivalent fast
fitting of scripts/eq8_fast.py. Out-of-block verification with families separated (rev. 2): training cells (C2) or
regions (R1) sharing a reconstructed family with the held-out block are removed.

Generator: mean mu_K = C beta_K / D_K (D_K = truth denominator on the observed predictors, beta_K on the observed
response); noise from the observed M1 residuals: cell part u_c * s * W_L(t) (Bartlett band L per hemisphere) and
within-cell part with Rademacher signs shared by family. Noise grid (rev. 3): s in {0.75, 1, 1.33}, L in {3, 6, 12}.

  selftest | timing | dry --out DIR [--limit L] | freeze --approval TEXT | power [--procs P] | summary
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
import eq8_fast as F  # noqa: E402  (equivalent fast fitting)

PROTOCOL = Path("docs/PROTOCOL_EQ8_B1_MWO.md")
OUT = Path("results/EQ8_B1_MWO")
RECEIPT = OUT / "FREEZE_B1.json"
CAT = Path("results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ALL_1974_2012.csv")
CAT_ISO = Path("results/MWO_TILT_CATALOGUE_RELEASE/MWO_TILT_CATALOGUE_ISOLATED_1974_2012.csv")
META_COLS = ["noaa", "mwo_time_utc", "epoch", "cycle", "lat_flux_weighted_deg", "dpd_lat_deg", "dpd_carrington_lon_deg",
             "dpd_area_msh", "flux_window_mx"]
RESPONSE_COLS = ["separation_deg", "joy_gamma_deg", "leading_polarity_sign", "hale_expected_sign"]
R_SUN_MM = 696.0
START = pd.Timestamp("1976-03-01")
CYCLES = (21, 22, 23, 24)
CR_FIRST_AREAS = 1590
BLOCK_ORIGIN = 1640
TAU_GRID = (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000, 3650, 4400, 5500)
SEED = 37_900_000          # rev. 5: seed = SEED + 400 * slot_index + (0 | 200) + r, slot_index <= 148; bootstrap 37_999_000
SEED_BOOT_STAB = 37_999_000


def slot_index(slot):
    return slot if slot < 100 else 60 + (slot - 100)
NULLS = [{"kind": "M0"}, {"kind": "M1"}, {"kind": "M3", "lag": 3}, {"kind": "M5", "kappa": 3}, {"kind": "M5", "kappa": 8}]
DELTAS = (0.05, 0.10, 0.20, 0.30)
TAUS_YR = (0.25, 0.5, 1, 2, 3, 5)
AMPS, BANDS = (0.75, 1.0, 1.33), (3, 6, 12)
NODES = [(a, b) for a in AMPS for b in BANDS]           # k = 3 i + j; central k = 4
CENTRAL = 4
CORNERS = (0, 2, 6, 8)
VARIANTS = [{"boot": "blocks"}, {"t_error": True}]
PRECISION = 3.0

def signed_columns(lv, P):
    """Note eq. 15-17 on cycles 21-24: s = +1 for even cycles, -1 for odd ones (the runner's rule is +1 only for 24)."""
    s = np.where(np.asarray(lv.cycle) % 2 == 0, 1.0, -1.0)
    return s * P["T0"].to_numpy() / E.T_SCALE, s * P[f"R{E.W}"].to_numpy() / E.RATE_SCALE


E.set_scale("sqrt")
E.signed_columns = signed_columns
E.BLOCK_ORIGIN = BLOCK_ORIGIN
E.TAU_GRID = TAU_GRID
F.install(E)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- inputs

def area_raw():
    H.CR_FIRST, H.GRID = CR_FIRST_AREAS, (CR_FIRST_AREAS, 2190)
    frame, last = H.area_by_cr()
    grid = np.arange(CR_FIRST_AREAS, last + 1)
    raw = {}
    for h in "NS":
        g = frame[frame.hemisphere == h].set_index("cr")
        raw[h] = (g.A.where(g.status == "ok") / 100.0).reindex(grid)
    return raw


def families(c):
    """Recurrence chains (B0 rule): same hemisphere, consecutive CR, |dlat| <= 5 deg, |dL| <= 15 deg, union-find."""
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
    """e_i in Mm (eq. 9/13). Read only by `power` after the freeze (generator) and by the single fit."""
    r = pd.read_csv(path, usecols=["noaa"] + RESPONSE_COLS, dtype={"noaa": str}).set_index("noaa").loc[c.noaa]
    d = r.separation_deg.to_numpy() * np.pi * R_SUN_MM / 180
    H_ = (r.leading_polarity_sign * r.hale_expected_sign).to_numpy()
    lat = np.radians(c.lat_flux_weighted_deg.to_numpy())
    return d * np.cos(lat) * np.sin(np.radians(r.joy_gamma_deg.to_numpy())) * H_


# ----------------------------------------------------------------------------- levels

class Level:
    """Same interface as the runner's Level. Composition: cycle x hemisphere, Joy per cycle, log Phi (+ epochs if asked)."""

    def __init__(self, kind, regions, epochs=False):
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
            self.fam_sets = [{f} for f in r.family]
        else:
            key = regions.cr.astype(str) + regions.hemisphere
            reg = regions[key.map(key.value_counts()).to_numpy() >= 3]
            self.reg_index = reg.index.to_numpy()
            g = reg.assign(wl=reg.flux_window_mx * reg.lat_flux_weighted_deg.abs()).groupby(["cr", "hemisphere"], sort=True)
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
            self.fam_sets = [set() for _ in range(len(cells))]
            for f, cell in zip(reg.family, self.member):
                self.fam_sets[cell].add(f)
        r = self.rows
        groups = [((r.cycle == c) & (r.hemisphere == h)).to_numpy(float) for c in CYCLES for h in "NS"]
        eps = [(epoch == e).astype(float) for e in sorted(set(regions.epoch))[1:]] if epochs else []
        joy = [((lat - 15) * (r.cycle == c)).to_numpy(float) for c in CYCLES]
        C = np.column_stack(groups + eps + joy + [logphi])
        Ct = np.column_stack(groups + eps + [logphi])
        self.C, self.Ctotal = C[:, np.abs(C).sum(0) > 0], Ct[:, np.abs(Ct).sum(0) > 0]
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


# ----------------------------------------------------------------------------- out-of-block verification (families separated)

NAMES = ("M0", "M1", "M2", "M2b", "M3", "M4", "M5", "Mchi")


def train_masks(lv):
    guard = max(3, (E.W - 1) // 2)
    out = {}
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = BLOCK_ORIGIN + E.BLOCK * b, BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
        tf = set().union(*[lv.fam_sets[i] for i in np.flatnonzero(test)])
        shared = np.array([bool(s & tf) for s in lv.fam_sets])
        out[int(b)] = (test, ((lv.cr < lo - guard) | (lv.cr > hi + guard)) & ~shared)
    return out


def heldout(y, lv, P, masks):
    out = {n: {} for n in NAMES}
    lin = E.eq_design(lv, P)
    out.update({k: {} for k in lin})
    for b, (test, train) in masks.items():
        fits = E.fit_models(y, lv, P, train)
        for n in NAMES:
            s, params, beta, extra = fits[n]
            pred = (lv.C[test] @ beta) / E.denominator(n, params, extra, P)[test]
            out[n][b] = float(np.sum(lv.w[test] * (y[test] - pred) ** 2))
        for k, X in lin.items():
            beta = E.sse_for(np.ones(len(y)), y, lv, train, X)[1]
            out[k][b] = float(np.sum(lv.w[test] * (y[test] - X[test] @ beta) ** 2))
    return out


def scores(oob):
    om = [None] + sorted(oob["M1"])
    g = lambda a, b, o: E.gain(oob, a, b, o)  # noqa: E731
    return dict(O1=min(min(g("M2", "M1", o), g("M2", "M3", o), g("M2", "M5", o)) for o in om),
                detect_general=E.detection_score(oob), form2=E.form2_score(oob), pred1=E.pred1_score(oob),
                eq19=E.eq19_score(oob), m1_over_m0=min(g("M1", "M0", o) for o in om))


def extra_stats(y, lv, P, y_reg=None):
    """Adequacy statistics NOT used to tune the generator (protocol § 4): kurtosis of the within-cell M1 residuals and
    lag-2 autocorrelation of the cell-mean M1 residuals (mean of the two hemispheres)."""
    s, params, beta, extra = E.fit_models(y, lv, P, np.ones(len(y), bool))["M1"]
    r = y - (lv.C @ beta) / E.denominator("M1", params, extra, P)
    key = pd.Series(lv.cr.astype(str)) + lv.hemisphere
    df = pd.DataFrame({"k": key, "rw": r * lv.w, "w": lv.w, "cr": lv.cr, "h": lv.hemisphere})
    cmean = key.map(df.groupby("k").rw.sum() / df.groupby("k").w.sum()).to_numpy()
    if lv.kind == "R1":
        within = r - cmean
    else:
        # C2 has one value per cell: the within-cell part is taken from the regional responses of the cell's members
        # (flux-weighted cell mean removed), as in the R1 statistic
        reg = lv.regions.loc[lv.reg_index]
        e = y_reg[lv.reg_index]
        w = reg.flux_window_mx.to_numpy()
        cm = np.bincount(lv.member, weights=w * e, minlength=len(lv.rows)) / np.bincount(lv.member, weights=w, minlength=len(lv.rows))
        within = e - cm[lv.member]
    kurt = None
    if np.std(within) > 0:
        z = (within - within.mean()) / within.std()
        kurt = float(np.mean(z ** 4) - 3)
    cm = df.assign(m=cmean).drop_duplicates("k")
    ar2 = []
    for h, g in cm.groupby("h"):
        g = g.set_index("cr").m.sort_index()
        a, b = g.reindex(g.index - 2).to_numpy(), g.to_numpy()
        ok = np.isfinite(a) & np.isfinite(b)
        if ok.sum() > 3:
            ar2.append(float(np.corrcoef(a[ok], b[ok])[0, 1]))
    return dict(kurtosis_within=kurt, ar2_cell=float(np.mean(ar2)) if ar2 else None)


def procedure(y, lv, P, ref, masks, tau_true=None, y_reg=None):
    r = E.procedure(y, lv, P, ref, with_cv=False, tau_true=tau_true)
    r["extra"] = extra_stats(y, lv, P, y_reg)
    r.update(scores(heldout(y, lv, P, masks)))
    r["margins"] = {str(k): v for k, v in r["margins"].items()}
    return r


# ----------------------------------------------------------------------------- setup and generator

S = {}


def setup(path=CAT):
    regions = sample(path)
    raw = area_raw()
    lv = {"R1": Level("R1", regions), "C2": Level("C2", regions)}
    P = {k: v.predictors(raw) for k, v in lv.items()}
    ok = P["R1"].notna().all(axis=1).to_numpy()
    if not ok.all():
        regions = regions[ok].reset_index(drop=True)
        lv = {"R1": Level("R1", regions), "C2": Level("C2", regions)}
        P = {k: v.predictors(raw) for k, v in lv.items()}
    S.update(regions=regions, raw=raw, lv=lv, P=P, ref=E.reference(lv["R1"], P["R1"]), dropped=int((~ok).sum()),
             masks={k: train_masks(v) for k, v in lv.items()})
    return S


def a1_for(q, ref):
    return (1 / (1 - q) - 1) / (ref["T_med"] / E.T_SCALE) ** 2


def truth_D(truth, P, ref):
    if truth["kind"] == "M2tau":
        t2, rate = E.u_columns(P)
        return 1 + a1_for(truth.get("amp", 0.10), ref) * E.tau_u(t2[0], rate, truth["tau_yr"] * 365.25)
    return E.truth_denominator(truth, P, ref)


def generator(y_obs, S_):
    lv, P = S_["lv"]["R1"], S_["P"]["R1"]
    s, params, beta, extra = E.fit_models(y_obs, lv, P, np.ones(len(y_obs), bool))["M1"]
    resid = y_obs - (lv.C @ beta) / E.denominator("M1", params, extra, P)
    key = pd.Series(lv.cr.astype(str)) + lv.hemisphere
    df = pd.DataFrame({"k": key, "rw": resid * lv.w, "w": lv.w})
    u_i = key.map(df.groupby("k").rw.sum() / df.groupby("k").w.sum()).to_numpy()
    return dict(y_obs=y_obs, u_i=u_i, eps=resid - u_i)


def mean_for(truth, gen, S_):
    lv, P, ref = S_["lv"]["R1"], S_["P"]["R1"], S_["ref"]
    D = truth_D(truth, P, ref)
    beta = E.sse_for(D, gen["y_obs"], lv, np.ones(len(D), bool))[1]
    return (lv.C @ beta) / D


def bartlett(rng, n, band):
    z = rng.standard_normal(n + band - 1)
    c = np.concatenate([[0.0], np.cumsum(z)])
    return (c[band:] - c[:-band]) / np.sqrt(band)


def noise(rng, gen, S_, node, variant):
    lv = S_["lv"]["R1"]
    amp, band = NODES[node]
    crs = np.arange(lv.cr.min(), lv.cr.max() + 1)
    if variant.get("boot") == "blocks":
        cell = pd.DataFrame({"cr": lv.cr, "h": lv.hemisphere, "u": gen["u_i"]}).drop_duplicates(["cr", "h"])
        table = cell.pivot(index="cr", columns="h", values="u").reindex(crs)
        starts = rng.integers(0, len(crs) - band + 1, size=len(crs) // band + 2)
        src = np.concatenate([np.arange(s, s + band) for s in starts])[:len(crs)]
        new = table.to_numpy()[src]
        new = new - np.nanmean(new, axis=0)
        nt = pd.DataFrame(np.where(np.isnan(new), 0.0, new), index=crs, columns=table.columns)
        u_star = amp * np.array([nt.at[c, h] for c, h in zip(lv.cr, lv.hemisphere)])
    else:
        W = {h: pd.Series(bartlett(rng, len(crs), band), index=crs) for h in "NS"}
        u_star = amp * gen["u_i"] * np.array([W[h].at[c] for c, h in zip(lv.cr, lv.hemisphere)])
    _, inv = np.unique(S_["regions"].family.to_numpy(), return_inverse=True)
    v = rng.choice([-1.0, 1.0], size=inv.max() + 1)[inv]
    e = gen["eps"] * v
    # recentre the within-cell part per cell with the flux weights, so that it adds nothing to the cell mean (C1 fix)
    key = pd.Series(lv.cr.astype(str)) + lv.hemisphere
    df = pd.DataFrame({"k": key, "ew": e * lv.w, "w": lv.w})
    e = e - key.map(df.groupby("k").ew.sum() / df.groupby("k").w.sum()).to_numpy()
    return u_star + e


def t_error_raw(rng, raw):
    out = {}
    for h, s in raw.items():
        e = E.ar1(rng, len(s), 0.05 * float(np.nanmedian(s)), 0.25)
        out[h] = (s + e).clip(lower=0).where(s.notna())
    return out


# ----------------------------------------------------------------------------- scenarios and replicates

def scenarios():
    """(slot, truth, variant, node, phase, n, levels)."""
    out = []
    dyn = [{"kind": "M2", "delta": d} for d in DELTAS]
    for i, t in enumerate(NULLS + dyn):                                  # 0-8 central verification
        out.append((i, t, {}, CENTRAL, "ver", 200, ("C2", "R1")))
    for j, ty in enumerate(TAUS_YR):                                     # 9-14
        out.append((9 + j, {"kind": "M2tau", "tau_yr": ty}, {}, CENTRAL, "ver", 200, ("C2",)))
    for j, (amp, ty) in enumerate([(a, t) for a in (0.05, 0.20) for t in (1, 3, 5)]):   # 15-20
        out.append((15 + j, {"kind": "M2tau", "tau_yr": ty, "amp": amp}, {}, CENTRAL, "ver", 200, ("C2",)))
    out.append((21, {"kind": "M4_rise", "delta": 0.2}, {}, CENTRAL, "ver", 200, ("C2",)))
    out.append((22, {"kind": "M2_rate_only", "delta": 0.2}, {}, CENTRAL, "ver", 200, ("C2",)))
    for k, v in enumerate(VARIANTS):                                     # 23-32
        out.append((23 + 5 * k, {"kind": "M1"}, v, CENTRAL, "ver", 200, ("C2",)))
        for j, d in enumerate(DELTAS):
            out.append((24 + 5 * k + j, {"kind": "M2", "delta": d}, v, CENTRAL, "ver", 200, ("C2",)))
    for c_i, node in enumerate(CORNERS):                                 # 50-57
        out.append((50 + 2 * c_i, {"kind": "M1"}, {}, node, "ver", 200, ("C2",)))
        out.append((51 + 2 * c_i, {"kind": "M2", "delta": 0.20}, {}, node, "ver", 200, ("C2",)))
    for node in range(len(NODES)):                                       # 100 + 10 k + j calibration
        for j, t in enumerate(NULLS + dyn):
            n = 199
            levels = ("C2", "R1") if node == CENTRAL else ("C2",)
            out.append((100 + 10 * node + j, t, {}, node, "cal", n, levels))
    return out


def tasks():
    for slot, truth, variant, node, phase, n, levels in scenarios():
        off = 0 if phase == "cal" else 200
        for r in range(n):
            lv = levels if (phase == "cal" and r < 99) or (phase == "ver" and r < 100) else ("C2",)
            yield dict(slot=slot, truth=truth, variant=variant, node=node, phase=phase, levels=lv,
                       seed=SEED + 400 * slot_index(slot) + off + r)


def tau_true_of(truth, ref):
    if truth["kind"] == "M2":
        return E.tau_for(truth["delta"], a1_for(0.10, ref), ref)
    if truth["kind"] == "M2tau":
        return truth["tau_yr"] * 365.25
    return None


def one(t):
    rng = np.random.default_rng(t["seed"])
    gen = S["gen"]
    y = mean_for(t["truth"], gen, S) + noise(rng, gen, S, t["node"], t["variant"])
    out = dict(slot=t["slot"], phase=t["phase"], seed=t["seed"], node=t["node"], truth=t["truth"], variant=t["variant"])
    if t["variant"].get("t_error"):
        raw = t_error_raw(rng, S["raw"])
        lv = S["lv"]
        P = {k: v.predictors(raw) for k, v in lv.items()}
    else:
        lv, P = S["lv"], S["P"]
    for level in t["levels"]:
        yy = lv[level].aggregate(y)
        out[level] = procedure(yy, lv[level], P[level], S["ref"], S["masks"][level], tau_true_of(t["truth"], S["ref"]), y)
    return out


def _init(path, gen_file):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    setup(path)
    g = np.load(gen_file)
    S["gen"] = dict(y_obs=g["y_obs"], u_i=g["u_i"], eps=g["eps"])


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
    # longest first (R1 tasks) to balance the pool
    todo.sort(key=lambda t: -len(t["levels"]))
    t0 = time.time()
    print(f"{len(done)} done, {len(todo)} to run", flush=True)
    with Pool(procs, initializer=_init, initargs=(str(path), str(gen_file))) as pool, rep.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(one, todo, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            if (i + 1) % 100 == 0:
                print(f"{i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)
    print(f"finished in {time.time() - t0:.0f} s", flush=True)


# ----------------------------------------------------------------------------- summary (rev. 2-3 rules)

def q95(v):
    return float(np.quantile(np.asarray(v, float), 0.95, method="higher"))


MARGIN_Q = 0.99   # rev. 4: false-exclusion calibration at 1 %, coherent with the rule <= 3 false exclusions in 200


def q_margin(v):
    return float(np.quantile(np.asarray(v, float), MARGIN_Q, method="higher"))


def stats_of(x):
    sd, ar = x["adequacy"]["M1"]["sd_cell"], x["adequacy"]["M1"]["ar1_cell"]
    return np.log(sd), (np.nan if ar is None else ar)


def decide(x, ctx):
    """Verdicts of one replicate (or of the observed fit) with node-dependent thresholds (rev. 3-4)."""
    thr, centre, scale, lo, hi = ctx["thr"], ctx["centre"], ctx["scale"], np.asarray(ctx["lo"]), np.asarray(ctx["hi"])
    z = np.array(stats_of(x))
    inside = bool(np.all(np.isfinite(z)) and np.all(z >= lo) and np.all(z <= hi))
    dist = {k: np.nansum(((z - np.asarray(c)) / np.asarray(scale)) ** 2) for k, c in centre.items()}
    k = min(dist, key=dist.get)
    t = thr[k]
    segs, cur = [], None
    for i, ok in enumerate(np.asarray(x["tau_profile"]) <= t["tau"]):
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
    idf = bool(x["tau_defined"] and segs and all(s_[0] > 0 and s_[1] < n - 1 for s_ in segs))
    prec = bool(idf and TAU_GRID[segs[-1][1]] / max(TAU_GRID[segs[0][0]], 1) <= PRECISION)
    o1 = x["O1"] > t["O1"]
    v = dict(node=k, inside=inside, O1=o1, detect_general=x["detect_general"] > t["detect_general"],
             m1_over_m0=x["m1_over_m0"] > t["m1_over_m0"], identified=idf, published=bool(o1 and idf and prec and inside),
             form2=bool(o1 and x["form2"] > t["form2"] and x["s0"] > t["s0"] and idf))
    if "tau_true_profile" in x:
        v["covered"] = bool(x["tau_true_profile"] <= t["tau"])
    for m in DELTAS:
        v[f"excl_{m}"] = bool(inside and x["margins"][str(m)] > t["margin"][str(m)] and x["delta"] < m)
    return v


def summarize(out, level="C2"):
    rows = [json.loads(l) for l in (out / "REPLICATES_B1.jsonl").read_text().splitlines()]
    by = {}
    for r in rows:
        if level in r:
            by.setdefault((r["slot"], r["phase"]), []).append(r[level])
    nodes = range(len(NODES)) if level == "C2" else (CENTRAL,)
    stats = ("O1", "detect_general", "form2", "s0", "pred1", "eq19", "m1_over_m0")
    thr, centre = {}, {}
    for k in nodes:
        nul = [by.get((100 + 10 * k + j, "cal"), []) for j in range(len(NULLS))]
        if not all(nul):
            continue
        thr[k] = {s: max(E.TIE, max(q95([x[s] for x in xs]) for xs in nul)) for s in stats}
        thr[k]["margin"] = {str(m): q_margin([x["margins"][str(m)] for x in by.get((100 + 10 * k + 5 + j, "cal"), [])])
                            for j, m in enumerate(DELTAS) if by.get((100 + 10 * k + 5 + j, "cal"))}
        dyn = [x for j in range(len(DELTAS)) for x in by.get((100 + 10 * k + 5 + j, "cal"), [])]
        thr[k]["tau"] = q95([x["tau_true_profile"] for x in dyn]) if dyn else None
        st = np.array([stats_of(x) for x in nul[1]])
        centre[k] = np.nanmedian(st, axis=0)
    st_c = np.array([stats_of(x) for x in by[(100 + 10 * CENTRAL + 1, "cal")]])
    scale = np.nanstd(st_c, axis=0, ddof=1)
    allst = {k: np.array([stats_of(x) for x in by[(100 + 10 * k + 1, "cal")]]) for k in centre}
    lo = np.array([min(np.nanquantile(a[:, i], 0.025, method="lower") for a in allst.values()) for i in range(2)])
    hi = np.array([max(np.nanquantile(a[:, i], 0.975, method="higher") for a in allst.values()) for i in range(2)])

    ctx = dict(thr=thr, centre=centre, scale=scale, lo=lo, hi=hi)
    verdicts = lambda x: decide(x, ctx)  # noqa: E731

    table = {}
    for (slot, phase), xs in sorted(by.items()):
        if phase != "ver":
            continue
        vs = [verdicts(x) for x in xs]
        n = len(vs)
        row = dict(n=n, inside=sum(v["inside"] for v in vs) / n)
        for key in ("O1", "detect_general", "m1_over_m0", "identified", "published", "form2"):
            c = sum(v[key] for v in vs)
            row[key] = [c / n, *E.wilson(c, n)]
        for m in DELTAS:
            c = sum(v[f"excl_{m}"] for v in vs)
            row[f"excl_{m}"] = [c / n, *E.wilson(c, n)]
        pub = [v for v in vs if v["published"]]
        if pub and "covered" in pub[0]:
            c = sum(v["covered"] for v in pub)
            row["coverage_among_published"] = [c / len(pub), *E.wilson(c, len(pub)), len(pub)]
        table[slot] = row
    res = dict(level=level, thresholds={str(k): v for k, v in thr.items()}, node_centres={str(k): c.tolist() for k, c in centre.items()},
               scale=scale.tolist(), envelope=dict(lo=lo.tolist(), hi=hi.tolist()), table=table)
    m1v = by.get((1, "ver"), [])
    adeq = {}
    for name, get in (("log_sd_cell", lambda x: stats_of(x)[0]), ("ar1_cell", lambda x: stats_of(x)[1]),
                      ("kurtosis_within", lambda x: x["extra"]["kurtosis_within"]), ("ar2_cell", lambda x: x["extra"]["ar2_cell"])):
        v = np.array([get(x) for x in m1v if get(x) is not None], float)
        v = v[np.isfinite(v)]
        if len(v):
            adeq[name] = [float(np.quantile(v, 0.025, method="lower")), float(np.quantile(v, 0.975, method="higher")), int(len(v))]
    res["adequacy_intervals"] = adeq
    if level == "C2":
        o1 = dict(false_positive_upper=[table[i]["O1"][2] for i in range(len(NULLS))], power_delta=
                  {str(d): table[5 + j]["O1"] for j, d in enumerate(DELTAS)}, corners={str(s): table[s]["O1"] for s in range(50, 58) if s in table})
        corner_fp = [table[50 + 2 * c]["O1"][2] for c in range(len(CORNERS)) if 50 + 2 * c in table]
        o1["corner_false_positive_upper"] = corner_fp
        o1["pass"] = bool(all(u <= 0.10 for u in o1["false_positive_upper"]) and table[7]["O1"][1] >= 0.80
                          and len(corner_fp) == len(CORNERS) and all(u <= 0.10 for u in corner_fp))
        pairs = [("central", 1, 5)] + [(json.dumps(VARIANTS[k]), 23 + 5 * k, 24 + 5 * k) for k in range(len(VARIANTS))]
        rng_b = np.random.default_rng(SEED_BOOT_STAB)        # O2 stability: bootstrap of the central margin thresholds
        stab = {}
        for j, m in enumerate(DELTAS):
            cal = np.array([x["margins"][str(m)] for x in by.get((100 + 10 * CENTRAL + 5 + j, "cal"), [])])
            if len(cal):
                bt = [q_margin(rng_b.choice(cal, len(cal))) for _ in range(500)]
                stab[str(m)] = dict(threshold=q_margin(cal), bootstrap_q05_q95=np.quantile(bt, [0.05, 0.95]).tolist())
        res["O2_threshold_stability"] = stab
        o2 = {}
        for j, m in enumerate(DELTAS):
            checks = {}
            for name, s_m1, s0 in pairs:
                dyn, m1 = table.get(s0 + j), table.get(s_m1)
                checks[name] = None if dyn is None or m1 is None else dict(
                    false_exclusion_upper=dyn[f"excl_{m}"][2], exclusion_at_zero=m1[f"excl_{m}"][0],
                    ok=bool(dyn[f"excl_{m}"][2] <= 0.05 and m1[f"excl_{m}"][0] >= 0.80))
            o2[str(m)] = dict(checks=checks, declarable=bool(all(c and c["ok"] for c in checks.values())))
        tau_slots = {**{5 + j: f"delta {d}" for j, d in enumerate(DELTAS)}, **{9 + j: f"tau {t} yr" for j, t in enumerate(TAUS_YR)},
                     **{15 + j: f"tau {t} yr, amp {a:.0%}" for j, (a, t) in enumerate([(a, t) for a in (0.05, 0.20) for t in (1, 3, 5)])}}
        o3 = {}
        for s, lab in tau_slots.items():
            cov = table[s].get("coverage_among_published")
            o3[lab] = dict(published=table[s]["published"], coverage_among_published=cov,
                           pass_=bool(table[s]["published"][1] >= 0.80 and cov is not None and cov[0] >= 0.90))
        res.update(O1=o1, O2=dict(margins=o2, pass_=any(v["declarable"] for v in o2.values())), O3=o3,
                   form2_specificity=dict(under_M4_rise=table[21]["form2"], claimable=bool(table[21]["form2"][2] <= 0.10)))
        res["fit_access"] = bool(o1["pass"] or res["O2"]["pass_"])
    (out / f"SUMMARY_B1_{level}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


def tau_segments(prof, t):
    segs, cur = [], None
    for i, ok in enumerate(np.asarray(prof) <= t):
        if ok and cur is None:
            cur = [i, i]
        elif ok:
            cur[1] = i
        elif cur is not None:
            segs.append(cur)
            cur = None
    if cur is not None:
        segs.append(cur)
    return segs


def S_true_tau(label):
    """True tau (days) of an O3 scenario label ("delta 0.2", "tau 3 yr", "tau 3 yr, amp 20%")."""
    if label.startswith("delta"):
        d = float(label.split()[1])
        return E.tau_for(d, a1_for(0.10, S["ref"]), S["ref"])
    return float(label.split()[1]) * 365.25


def ctx_of(summ):
    return dict(thr={int(k): v for k, v in summ["thresholds"].items()}, centre={int(k): v for k, v in summ["node_centres"].items()},
                scale=summ["scale"], lo=summ["envelope"]["lo"], hi=summ["envelope"]["hi"])


def adequate(x, intervals):
    """Observed residual statistics inside the 2.5-97.5 % intervals of the central M1 null verification (protocol § 4)."""
    vals = dict(log_sd_cell=stats_of(x)[0], ar1_cell=stats_of(x)[1], kurtosis_within=x["extra"]["kurtosis_within"],
                ar2_cell=x["extra"]["ar2_cell"])
    out = {}
    for k, (lo, hi, _) in intervals.items():
        v = vals.get(k)
        out[k] = dict(value=v, interval=[lo, hi], inside=bool(v is not None and np.isfinite(v) and lo <= v <= hi))
    need = ("log_sd_cell", "ar1_cell", "kurtosis_within", "ar2_cell")
    return out, bool(all(k in out and out[k]["inside"] for k in need))


def o2_limit(declarable, excluded):
    """Smallest declarable margin m* excluded together with every larger declarable margin; discordant -> none."""
    dec = [m for m in DELTAS if declarable.get(str(m))]
    for i, m in enumerate(dec):
        if all(excluded[str(mm)] for mm in dec[i:]):
            return m
    return None


def outcome(x, ctx, intervals, s2=None):
    """Everything the observed fit declares for one level, from one set of statistics (fast or runner code)."""
    d = decide(x, ctx)
    adeq, ok = adequate(x, intervals) if intervals is not None else ({}, True)   # None: adequacy skipped (tests only)
    out = dict(decisions=d, adequacy=adeq, calibrated=ok)
    if s2 is None:
        return out
    if not ok:
        out["reading"] = "non calibrato: nessun verdetto"
        return out
    out["O1"] = ("derivata utile (forma 2 meglio di forma 1, ritardo e memoria)" if d["O1"] else "derivata non rilevata") \
        if s2["O1"]["pass"] else "O1 insensibile"
    declarable = {m: v["declarable"] for m, v in s2["O2"]["margins"].items()}
    excluded = {str(m): d[f"excl_{m}"] for m in DELTAS}
    lim = o2_limit(declarable, excluded) if s2["O2"]["pass_"] else None
    out["O2"] = dict(declarable=declarable, excluded=excluded,
                     limit=(f"calo dinamico >= {lim:.0%} escluso" if lim is not None else "nessun limite dichiarabile"))
    o3ok = [k for k, v in s2["O3"].items() if v["pass_"]]
    segs = tau_segments(x["tau_profile"], ctx["thr"][d["node"]]["tau"])
    rng_ok = [S_true_tau(lab) for lab in o3ok]
    inside_rng = bool(rng_ok and min(rng_ok) <= x["tau"] <= max(rng_ok))
    pub = bool(o3ok and d["published"] and inside_rng)
    out["O3"] = dict(scenarios_passing=o3ok, passing_true_tau_days=rng_ok, tau_published=pub,
                     tau_days=x["tau"] if pub else None,
                     tau_confidence_set_days=[[TAU_GRID[a], TAU_GRID[b]] for a, b in segs] if pub else None,
                     note=None if pub else "τ non pubblicato: O3 non superato, τ fuori dagli scenari che lo superano, o decisione non pubblicabile")
    out["form2_claimable"] = bool(d["form2"] and s2["form2_specificity"]["claimable"])
    return out


def fit_observed():
    """The single observed fit (programme § 16: only if O1 or O2 passed). C2 governs; R1 for comparison. Every declared
    outcome (verdicts, adequacy, O2 limit, O3 publication, tau and its confidence set) is computed with the fast code and
    with the frozen runner's code: if anything differs, the runner's outcome holds (rev. 6-7)."""
    verify_receipt()
    summ = {lv: json.loads((OUT / f"SUMMARY_B1_{lv}.json").read_text()) for lv in ("C2", "R1")}
    if not summ["C2"].get("fit_access"):
        raise SystemExit("B1 fit refused: neither O1 nor O2 passed (programme § 16)")
    with (OUT / "FIT_STARTED").open("x") as fh:
        fh.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    setup()
    y = response(S["regions"])
    res = {}
    for level in ("C2", "R1"):
        lv, P = S["lv"][level], S["P"][level]
        yy = lv.aggregate(y)
        F.install(E)
        xf = procedure(yy, lv, P, S["ref"], S["masks"][level], None, y)
        F.uninstall(E)
        xr = procedure(yy, lv, P, S["ref"], S["masks"][level], None, y)
        F.install(E)
        ctx, intervals = ctx_of(summ[level]), summ[level].get("adequacy_intervals", {})
        s2 = summ["C2"] if level == "C2" else None
        of, orr = outcome(xf, ctx, intervals, s2), outcome(xr, ctx, intervals, s2)
        same = json.dumps(_decl(of), sort_keys=True, default=str) == json.dumps(_decl(orr), sort_keys=True, default=str)
        x, o = (xf, of) if same else (xr, orr)
        res[level] = dict(statistics={k: x[k] for k in ("O1", "detect_general", "form2", "s0", "pred1", "eq19", "m1_over_m0", "delta", "a", "tau")},
                          margins=x["margins"], tau_profile=x["tau_profile"], fast_equals_runner=same, **o)
    lve = Level("C2", S["regions"], epochs=True)
    res["C2_with_epochs_descriptive"] = {k: v for k, v in E.procedure(lve.aggregate(y), lve, lve.predictors(S["raw"]), S["ref"],
                                                                        with_cv=False).items() if k in ("a", "tau", "delta", "s0")}
    (OUT / "FIT_B1.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False) + "\n")
    with (OUT / "FIT_RECEIPT_B1.json").open("x") as fh:
        json.dump(dict(freeze_receipt_sha256=sha(RECEIPT), summaries={lv: sha(OUT / f"SUMMARY_B1_{lv}.json") for lv in summ},
                       products={"FIT_B1.json": sha(OUT / "FIT_B1.json")}), fh, indent=1)
    print(json.dumps({k: v.get("reading", v.get("O1")) for k, v in res.items() if isinstance(v, dict)}, ensure_ascii=False))


def _decl(o):
    """The declared part of an outcome (decisions and statements, without the statistic values)."""
    d = {k: v for k, v in o.items() if k != "adequacy"}
    d["adequacy_inside"] = {k: v["inside"] for k, v in o.get("adequacy", {}).items()}
    return d


# ----------------------------------------------------------------------------- freeze, selftest, main

def inputs():
    return [PROTOCOL, Path("scripts/eq8_b1_mwo.py"), Path("scripts/eq8_fast.py"), Path("scripts/eq8_hmi_r1.py"),
            Path("scripts/eq8_h6_areas.py"), Path("scripts/eq8_hmi_r1_prechecks.py"), Path("scripts/eq8_e_power.py"),
            CAT, CAT_ISO, H.AREAS]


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


def synthetic_response(S_, seed=90_800_000):
    rng = np.random.default_rng(seed)
    lv = S_["lv"]["R1"]
    D = truth_D({"kind": "M1"}, S_["P"]["R1"], S_["ref"])
    return lv.C @ np.r_[np.full(lv.C.shape[1] - 1, 0.5), 0.0] / D + 12 * rng.standard_normal(len(D))


def selftest():
    S_ = setup()
    lv = S_["lv"]
    for k in ("R1", "C2"):
        assert np.linalg.matrix_rank(lv[k].C) == lv[k].C.shape[1], f"{k} composition not full rank"
        for b, (test, train) in S_["masks"][k].items():
            assert np.linalg.matrix_rank(lv[k].C[train]) == lv[k].C.shape[1], f"{k} block {b}: training rank"
            tf = set().union(*[lv[k].fam_sets[i] for i in np.flatnonzero(test)])
            assert not any(s & tf for s, t in zip(lv[k].fam_sets, train) if t), "family shared between training and test"
    m = np.array([bartlett(np.random.default_rng(i), 30, 6) for i in range(4000)])
    assert abs(m[:, 10].var() - 1) < 0.08 and abs(np.corrcoef(m[:, 10], m[:, 13])[0, 1] - 0.5) < 0.08
    D1 = truth_D({"kind": "M1"}, S_["P"]["R1"], S_["ref"])
    for amp in (0.05, 0.10, 0.20):                                  # tau fixed with amplitude quenching 5, 10, 20 %
        D = truth_D({"kind": "M2tau", "tau_yr": 3, "amp": amp}, S_["P"]["R1"], S_["ref"])
        t2, rate = E.u_columns(S_["P"]["R1"])
        a = a1_for(amp, S_["ref"])
        assert np.allclose(D, 1 + a * E.tau_u(t2[0], rate, 3 * 365.25))
        med = 1 + a * (S_["ref"]["T_med"] / E.T_SCALE) ** 2
        assert abs(1 - 1 / med - amp) < 1e-12
    assert np.any(truth_D({"kind": "M2tau", "tau_yr": 3}, S_["P"]["R1"], S_["ref"]) > D1)
    gen = generator(synthetic_response(S_), S_)
    S_["gen"] = gen
    rng = np.random.default_rng(3)
    for node in (0, CENTRAL, 8):
        assert np.isfinite(noise(rng, gen, S_, node, {})).all() and np.isfinite(noise(rng, gen, S_, node, {"boot": "blocks"})).all()
    # within-cell part recentred: with u_i = 0 the cell flux-weighted mean of the noise is zero
    g0 = dict(gen, u_i=np.zeros_like(gen["u_i"]))
    nz = noise(np.random.default_rng(4), g0, S_, CENTRAL, {})
    lv1 = lv["R1"]
    cm = pd.Series(nz * lv1.w).groupby([lv1.cr, lv1.hemisphere]).sum() / pd.Series(lv1.w).groupby([lv1.cr, lv1.hemisphere]).sum()
    assert np.abs(cm.to_numpy()).max() < 1e-9
    # sign per cycle in eq. 18-19: even cycles +1, odd -1
    Ts, _ = E.signed_columns(lv1, S_["P"]["R1"])
    assert np.all(np.sign(Ts[np.isin(lv1.cycle, (22, 24))]) >= 0) and np.all(np.sign(Ts[np.isin(lv1.cycle, (21, 23))]) <= 0)
    assert o2_limit({"0.05": False, "0.1": True, "0.2": True, "0.3": True}, {"0.05": False, "0.1": False, "0.2": True, "0.3": True}) == 0.2
    assert o2_limit({"0.05": False, "0.1": True, "0.2": True, "0.3": True}, {"0.05": False, "0.1": True, "0.2": True, "0.3": False}) is None
    assert {slot_index(s_) for s_ in (0, 57, 100, 188)} == {0, 57, 60, 148} and SEED + 400 * 148 + 399 <= 37_999_999
    print("selftest ok", dict(regions=len(S_["regions"]), cells=len(lv["C2"].rows), families=int(S_["regions"].family.nunique()),
                              blocks={k: len(v) for k, v in S_["masks"].items()}))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("selftest", "timing", "dry", "freeze", "power", "summary", "fit"))
    p.add_argument("--approval", default="")
    p.add_argument("--out", default=None, help="dry: output directory (default /tmp/eq8_b1_dry); summary: replicates directory")
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "timing":
        setup()
        S["gen"] = generator(synthetic_response(S), S)
        for t in [t for t in tasks() if t["slot"] in (1, 7)][:1] + [t for t in tasks() if t["slot"] == 141][:1]:
            t0 = time.time()
            one(t)
            print(f"slot {t['slot']} levels {t['levels']}: {time.time() - t0:.1f} s", flush=True)
        n = {}
        for t in tasks():
            n[t["levels"]] = n.get(t["levels"], 0) + 1
        print("tasks by levels:", {"+".join(k): v for k, v in n.items()})
    elif a.stage == "dry":
        out = Path(a.out or "/tmp/eq8_b1_dry")
        if out.resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dry run must be written outside results/")
        out.mkdir(parents=True, exist_ok=True)
        setup()
        g = generator(synthetic_response(S), S)
        np.savez(out / "GENERATOR_DRY.npz", **g)
        power(out, a.procs, out / "GENERATOR_DRY.npz", a.limit)
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "power":
        verify_receipt()
        OUT.mkdir(parents=True, exist_ok=True)
        gen = OUT / "GENERATOR_B1.npz"
        if not gen.is_file():
            setup()
            np.savez(gen, **generator(response(S["regions"]), S))
        power(OUT, a.procs, gen)
    elif a.stage == "fit":
        fit_observed()
    else:
        out = Path(a.out) if a.out else OUT
        for level in ("C2", "R1"):
            s = summarize(out, level)
            print(level, json.dumps({k: s[k] for k in ("O1", "O2", "O3", "fit_access") if k in s}, default=float)[:3000])


if __name__ == "__main__":
    main()
