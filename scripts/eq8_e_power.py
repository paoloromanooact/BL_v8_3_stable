#!/usr/bin/env python3
"""Equation (8), step E-b: design and power for tau with ARISE on MDI + HMI (cycles 23-25), predictors only.

No observed ARISE response is read: only catalogue metadata (CR, Label, Lat(whole), Lon(whole), Flux(pos), Flux(neg)),
the E-a2 predictors and, for the generator, our HMI R1 rows (already analysed). Rules: section 3 of
docs/PROTOCOL_EQ8_E_ARISE_THREE_CYCLES.md with docs/PROTOCOL_EQ8_E_B_AMENDMENT.md.

Run from the BL repository root.
  selftest                       synthetic checks only
  calibrate                      generator: Phi map, mu0, sigma(Phi), cell AR(1) (v, phi); writes GENERATOR_E_B.json
  freeze --approval "<text>"     freeze receipt (protocol, amendment, code, inputs, generator)
  run [--procs N] [--limit K]    replicates (resumable; --limit = smoke run without receipt)
  summarize                      thresholds, verdicts, controls and the rule
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import zipfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import eq8_hmi_r1 as E  # noqa: E402  (runner: models, procedure, reference, tau_for, wilson, q95)
from sharpbl.cycle_boundary import (MIN_GROUP, MIN_WEIGHT, P1C_MAX_MU_OLD, P1C_MIN_MU_NEW,  # noqa: E402
                                    P1C_MIN_SEPARATION, gmm2, merge_small, p_new, semesters)

PROTOCOL = Path("docs/PROTOCOL_EQ8_E_ARISE_THREE_CYCLES.md")
AMENDMENT = Path("docs/PROTOCOL_EQ8_E_B_AMENDMENT.md")
OUT = Path("results/EQ8_E/POWER_E_B")
GENERATOR = OUT / "GENERATOR_E_B.json"
RECEIPT = OUT / "FREEZE_E_B.json"
ARISE = Path("/storage/shared/gianluca/ARISE/A-live-homogeneous-database-of-solar-active-regions-4.0/"
             "database_remove_repeat_ARs.xlsx")
PREDICTORS = Path("results/EQ8_E/PREDICTORS_MDI_HMI.csv")
ROWS_R1 = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv")
CATALOG = Path("results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv")
COMMON = Path("results/EQ8_HMI/R1_PRECHECKS/COMMON_SAMPLE.csv")
ARISE_COLUMNS = {"A": "CR", "B": "Label", "G": "lat", "H": "lon", "K": "fpos", "L": "fneg"}
ARISE_HEADER = ["CR", "Label", "Lat(whole)", "Lon(whole)", "Flux(pos, Mx)", "Flux(neg, Mx)"]
CR_MAX = 2303
SWITCH_CR = 2097
FACTOR_ARISE = 1.36                      # regional fluxes, MDI -> HMI (ARISE)
JD0, PERIOD = 2398140.2270, 27.2752316   # runner constants
DATE_MIN = pd.Timestamp("1996-08-01")
WINDOWS_P1 = [(pd.Timestamp("2006-07-01"), pd.Timestamp("2010-07-01"), 23, 24),
              (pd.Timestamp("2017-01-01"), pd.Timestamp("2022-01-01"), 24, 25)]
DATE_SWITCH = [(pd.Timestamp("2008-12-01"), 23, 24), (pd.Timestamp("2019-12-01"), 24, 25)]
CYCLES = (23, 24, 25)
GRID_CR = (1909, 2316)
SEED = 37_520_000
N_TUNE, N_CAL, N_VER = 200, 200, 200
SD_TARGET, SD_TOL = 13.9, 0.278
AR_TARGET, AR_TOL = 0.16, 0.02
PHI_GRID = np.round(np.arange(0, 0.6001, 0.02), 2)
V_MAX = 400.0
Q_GRID = np.round(np.arange(-1.0, 0.5001, 0.01), 2)
C2_MIN_CELLS = 100
NULLS = [{"kind": "M0"}, {"kind": "M1"}, {"kind": "M3", "lag": 3}, {"kind": "M5", "kappa": 3}, {"kind": "M5", "kappa": 8}]
DYNAMIC = [{"kind": "M2", "delta": d} for d in E.MARGINS]
TRUTHS = NULLS + DYNAMIC
MANDATORY = [{"noise": 2.0}, {"phi": 0.4}] + [{"jump": [s, b]} for s in (0.9, 1.1) for b in (-1.0, 1.0)]
DESIGNS = ("three", "hmi")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- catalogue and cycles

def read_arise(path=ARISE):
    """Columns A, B, G, H, K, L of the first worksheet only (no D_i, D_f, polarity positions)."""
    with zipfile.ZipFile(path) as z:
        strings = [re.sub(r"<[^>]+>", "", s) for s in
                   re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    rows = []
    for row in re.findall(r"<row [^>]*>(.*?)</row>", sheet, re.S):
        values = {}
        for ref, attrs, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            if ref in ARISE_COLUMNS:
                v = re.search(r"<v>(.*?)</v>", body or "")
                v = v.group(1) if v else None
                values[ARISE_COLUMNS[ref]] = strings[int(v)] if v is not None and 't="s"' in attrs else v
        rows.append(values)
    if [rows[1].get(k) for k in ARISE_COLUMNS.values()] != ARISE_HEADER:
        raise ValueError("unexpected ARISE header")
    f = pd.DataFrame(rows[2:]).astype({"CR": int, "Label": int, "lat": float, "lon": float, "fpos": float, "fneg": float})
    if f.duplicated(["CR", "Label"]).any():
        raise ValueError("ARISE (CR, Label) is not unique")
    f = f[f.CR <= CR_MAX].copy()
    f["X"] = f.CR + 1 - f.lon / 360                       # central-meridian passage
    f["date"] = pd.to_datetime(JD0 + PERIOD * f.X - 2440587.5, unit="D")
    f = f[f.date >= DATE_MIN].copy()
    f["hemisphere"] = np.where(f.lat >= 0, "N", "S")
    f["phi"] = (f.fpos + f.fneg.abs()) / np.where(f.CR <= SWITCH_CR - 1, FACTOR_ARISE, 1.0)   # HMI scale
    return f.sort_values(["CR", "Label"]).reset_index(drop=True)


def assign_cycles(f):
    """P1/P1c on ARISE |Lat(whole)| only: semesters in the overlap windows, groups < 15 merged, gmm2; in bimodal
    groups new cycle if p_new >= 0.5 and AMBIGUOUS if 0.2 < p_new < 0.8; elsewhere by date."""
    cyc = pd.Series(np.nan, index=f.index)
    by_date = np.where(f.date < DATE_SWITCH[0][0], 23, np.where(f.date < DATE_SWITCH[1][0], 24, 25))
    cyc[:] = by_date
    groups_out = []
    for a, b, old, new in WINDOWS_P1:
        sem = semesters(a.to_pydatetime(), b.to_pydatetime())
        counts = [int(((f.date >= s) & (f.date < e)).sum()) for s, e in sem]
        groups, counts = merge_small(sem, counts)
        for (s, e), n in zip(groups, counts):
            m = (f.date >= s) & (f.date < e)
            x = f.loc[m, "lat"].abs().to_numpy()
            if len(x) < MIN_GROUP:          # no regions in the window (or too few): decided by date
                groups_out.append(dict(window=f"{old}/{new}", start=str(s.date()), end=str(e.date()), n=n, state="DATE"))
                continue
            w, mu, sd, ll = gmm2(x)
            single = (w.min() < MIN_WEIGHT or mu[0] > P1C_MAX_MU_OLD or mu[1] < P1C_MIN_MU_NEW
                      or mu[1] - mu[0] < P1C_MIN_SEPARATION)
            row = dict(window=f"{old}/{new}", start=str(s.date()), end=str(e.date()), n=n, w_old=w[0], mu_old=mu[0],
                       sd_old=sd[0], w_new=w[1], mu_new=mu[1], sd_new=sd[1], state="DATE" if single else "LATITUDE")
            groups_out.append(row)
            if single:
                continue
            p = np.array([p_new(v, row) for v in x])
            idx = f.index[m]
            cyc[idx] = np.where(p >= 0.5, new, old)
            cyc[idx[(p > 0.2) & (p < 0.8)]] = np.nan          # AMBIGUOUS
    return cyc, groups_out


# ----------------------------------------------------------------------------- predictors (E-a2)

def ea_series():
    """Per hemisphere, on consecutive CR: T7, Tdot7 (E-a2 columns T, Tdot_per_day) and raw T = sqrt(A)."""
    p = pd.read_csv(PREDICTORS)
    grid = np.arange(GRID_CR[0], GRID_CR[1] + 1)
    out = {}
    for h in "NS":
        g = p[p.hemisphere == h].set_index("cr")
        out[h] = dict(T7=g["T"].reindex(grid), R7=g["Tdot_per_day"].reindex(grid), raw=g["T_raw"].reindex(grid))
    return out


def predictor_table(series, hemisphere, x):
    """Columns of the runner: T0-T6 (lags of the E-a2 T7), R7 (E-a2 rate), M1-M8 (causal memory of raw T)."""
    n = len(x)
    cols = {}
    for h in "NS":
        m = hemisphere == h
        s = series[h]
        for lag in E.LAGS:
            cols.setdefault(f"T{lag}", np.full(n, np.nan))[m] = E.interp_at(s["T7"], x[m] - lag)
        cols.setdefault(f"R{E.W}", np.full(n, np.nan))[m] = E.interp_at(s["R7"], x[m])
        for k in E.KAPPAS:
            cols.setdefault(f"M{k}", np.full(n, np.nan))[m] = E.interp_at(E.memory(s["raw"], k), x[m])
    return pd.DataFrame(cols)


# ----------------------------------------------------------------------------- levels

class LevelE:
    """Same interface as eq8_hmi_r1.Level: composition = cycle x hemisphere intercepts, Joy slope per cycle, log Phi_A
    (no age); columns absent from the design are dropped."""

    def __init__(self, kind, regions):
        self.kind, self.regions = kind, regions
        if kind == "R1":
            r = regions
            self.rows, self.x = r, r.X.to_numpy()
            self.w = (r.phi / r.phi.mean()).to_numpy()
            lat, logphi = r.lat.abs().to_numpy(), np.log(r.phi.to_numpy())
            self.member = np.arange(len(r))
            self.reg_index = np.arange(len(r))
        else:
            key = regions.CR.astype(str) + regions.hemisphere
            counts = key.map(key.value_counts())
            reg = regions[counts.to_numpy() >= 3]
            self.reg_index = reg.index.to_numpy()
            tot = reg.groupby(["CR", "hemisphere", "cycle"]).phi.sum().reset_index()
            tot = tot.sort_values(["CR", "hemisphere", "phi", "cycle"], ascending=[True, True, False, True])
            cyc = tot.drop_duplicates(["CR", "hemisphere"]).set_index(["CR", "hemisphere"]).cycle  # tie: older cycle
            g = reg.assign(wl=reg.phi * reg.lat.abs()).groupby(["CR", "hemisphere"], sort=True)
            cells = g.agg(phi=("phi", "sum"), wl=("wl", "sum"), n=("phi", "size"), mphi=("phi", "mean")).reset_index()
            cells["cycle"] = cyc.loc[list(zip(cells.CR, cells.hemisphere))].to_numpy()
            self.rows, self.x = cells, cells.CR.to_numpy() + 0.5
            self.w = np.ones(len(cells))
            lat, logphi = (cells.wl / cells.phi).to_numpy(), np.log(cells.mphi.to_numpy())
            ckey = cells.CR.astype(str) + cells.hemisphere
            self.member = pd.Index(ckey).get_indexer(reg.CR.astype(str) + reg.hemisphere)
        r = self.rows
        groups = [((r.cycle == c) & (r.hemisphere == h)).to_numpy(float) for c in CYCLES for h in "NS"]
        joy = [((lat - 15) * (r.cycle == c)).to_numpy(float) for c in CYCLES]
        C = np.column_stack(groups + joy + [logphi])
        self.C = C[:, np.abs(C).sum(axis=0) > 0]
        self.cr = r.CR.to_numpy()
        self.hemisphere = r.hemisphere.to_numpy()
        self.cycle = r.cycle.to_numpy()
        self.block = (self.cr - E.BLOCK_ORIGIN) // E.BLOCK
        self.sw = np.sqrt(self.w)

    def aggregate(self, e_regions):
        if self.kind == "R1":
            return e_regions
        reg = self.regions.loc[self.reg_index]
        num = np.bincount(self.member, weights=reg.phi.to_numpy() * e_regions[self.reg_index], minlength=len(self.rows))
        return num / self.rows.phi.to_numpy()


# ----------------------------------------------------------------------------- generator ingredients

def our_r1():
    r = pd.read_csv(ROWS_R1)
    return r


def phi_map(regions):
    """Phi_tilde: ARISE Phi_A -> our Phi by quantiles within the era (average ranks, (rank - 0.5)/n, linear quantile of
    our common-integral Phi)."""
    cat = pd.read_csv(CATALOG, usecols=["HARPNUM", "phi_mx"])
    common = pd.read_csv(COMMON)
    ours = cat.phi_mx.to_numpy()[common.common_integral.to_numpy().astype(bool)]
    out = np.empty(len(regions))
    era = (regions.CR >= SWITCH_CR).to_numpy()
    for e in (False, True):
        m = era == e
        u = (regions.phi[m].rank(method="average").to_numpy() - 0.5) / m.sum()
        out[m] = np.quantile(ours, u, method="linear")
    return out


class Fake:
    """Minimal level for fitting our R1 rows with a given composition."""

    def __init__(self, w, C):
        self.w, self.sw, self.C = w, np.sqrt(w), C


def mu0_coefficients(r1):
    """Numerator of a pooled M1 on our HMI R1: intercept, common Joy, log(Phi/Phi_med), weights of the runner."""
    phi_med = float(r1.phi_mx.median())
    C = np.column_stack([np.ones(len(r1)), r1.lat_mean_deg.abs() - 15, np.log(r1.phi_mx / phi_med)])
    t2 = (r1.T0.to_numpy() / E.T_SCALE) ** 2
    lv = Fake(r1.weight.to_numpy(), C)
    s, c, beta = E.fit_denominator(t2[:, None], r1.response_e_mm.to_numpy(), lv, np.ones(len(r1), bool), C)
    return dict(b0=float(beta[0]), bJ=float(beta[1]), bPhi=float(beta[2]), a=float(c[0]), phi_med=phi_med)


def helmert(n):
    """(n - 1) x n orthonormal rows orthogonal to the ones vector."""
    H = np.zeros((n - 1, n))
    for k in range(1, n):
        H[k - 1, :k] = 1.0
        H[k - 1, k] = -k
        H[k - 1] /= np.sqrt(k * (k + 1))
    return H


def sigma_model(r1):
    """sigma(Phi) = s0 (Phi/Phi_med)^q from within-cell contrasts of the weighted M1 residuals of our R1 (runner
    composition), projected off the Jacobian of M1; profile likelihood over q (tie: smaller q)."""
    phi_med = float(r1.phi_mx.median())
    C = r1[[f"C{i}" for i in range(8)]].to_numpy()
    w = r1.weight.to_numpy()
    y = r1.response_e_mm.to_numpy()
    t2 = (r1.T0.to_numpy() / E.T_SCALE) ** 2
    lv = Fake(w, C)
    s, c, beta = E.fit_denominator(t2[:, None], y, lv, np.ones(len(y), bool), C)
    D = 1 + c[0] * t2
    num = C @ beta
    r = y - num / D
    X = np.column_stack([C / D[:, None], -(num * t2) / D ** 2])
    key = r1.cr.astype(str) + r1.hemisphere
    blocks = []
    for k, idx in r1.groupby(key).indices.items():
        if len(idx) >= 2:
            blocks.append((idx, helmert(len(idx))))
    m = sum(len(i) - 1 for i, _ in blocks)
    L = np.zeros((m, len(y)))
    row = 0
    for idx, H in blocks:
        L[row:row + len(idx) - 1, idx] = H
        row += len(idx) - 1
    LX = L @ X
    # null space of (L X)^T by SVD (Codex: QR without pivoting can miss it when Helmert zeroes the intercept columns)
    Uf, sv, _ = np.linalg.svd(LX, full_matrices=True)
    rank_lx = int(np.sum(sv > 1e-10 * sv.max()))
    U = Uf[:, rank_lx:].T
    K = U @ L
    if not np.allclose(K @ X, 0, atol=1e-8 * max(1.0, np.abs(X).max())):
        raise ValueError("contrasts not orthogonal to the M1 Jacobian")
    z = K @ r
    rank = K.shape[0]
    rel = (r1.phi_mx.to_numpy() / phi_med)
    best = None
    prof = []
    for q in Q_GRID:
        Vq = (K * rel ** (2 * q)) @ K.T
        ch = np.linalg.cholesky(Vq)
        sol = np.linalg.solve(ch, z)
        s02 = float(sol @ sol) / rank
        ll = -0.5 * (rank * np.log(s02) + 2 * np.sum(np.log(np.diag(ch))))
        prof.append((float(q), ll, s02))
        if best is None or ll > best[1] + 1e-12:
            best = (float(q), ll, s02)
    slope = float(np.polyfit(np.log(rel), np.log(np.maximum(r ** 2, 1e-12)), 1)[0])
    return dict(q=best[0], s0=float(np.sqrt(best[2])), phi_med=phi_med, rank=rank, descriptive_half_slope=slope / 2,
                profile=prof)


def ar1_unit(z, phi):
    """Stationary unit-variance AR(1) from standard normal innovations z (last axis)."""
    out = np.empty_like(z)
    out[..., 0] = z[..., 0]
    s = np.sqrt(1 - phi ** 2)
    for i in range(1, z.shape[-1]):
        out[..., i] = phi * out[..., i - 1] + s * z[..., i]
    return out


# ----------------------------------------------------------------------------- setup

S = {}


def setup(generator=True):
    f = read_arise()
    cyc, groups = assign_cycles(f)
    f["cycle"] = cyc
    series = ea_series()
    f = f[f.cycle.notna()].copy()
    f["cycle"] = f.cycle.astype(int)
    P = predictor_table(series, f.hemisphere.to_numpy(), f.X.to_numpy())
    ok = P.notna().all(axis=1).to_numpy()
    regions = f[ok].reset_index(drop=True)
    P = P[ok].reset_index(drop=True)
    regions["phi_tilde"] = phi_map(regions)
    hmi = (regions.CR >= SWITCH_CR).to_numpy()
    lv = {("three", "R1"): LevelE("R1", regions)}
    lv[("hmi", "R1")] = LevelE("R1", regions[hmi].reset_index(drop=True))
    for d, sub in (("three", regions), ("hmi", regions[hmi].reset_index(drop=True))):
        c2 = LevelE("C2", sub)
        if len(c2.rows) >= C2_MIN_CELLS:
            lv[(d, "C2")] = c2
    Pl = {}
    for (d, k), L in lv.items():
        Pl[(d, k)] = predictor_table(series, L.hemisphere, L.x)
    ref = E.reference(lv[("three", "R1")], Pl[("three", "R1")])
    a1 = (1 / 0.9 - 1) / (ref["T_med"] / E.T_SCALE) ** 2
    taus = {d["delta"]: E.tau_for(d["delta"], a1, ref) for d in DYNAMIC}
    if not all(np.isfinite(t) and 0 <= t <= E.TAU_GRID[-1] for t in taus.values()):
        raise SystemExit(f"E-b refused: true tau outside the grid {taus}")
    S.update(regions=regions, P=P, hmi=hmi, lv=lv, Pl=Pl, ref=ref, a1=a1, taus=taus, groups=groups, series=series)
    if generator:
        S["gen"] = json.loads(GENERATOR.read_text())
    return S


def check_centres():
    """T0 and R7 at CR centres equal the E-a2 T and Tdot (exact interpolation at n + 0.5)."""
    series = S["series"]
    for h in "NS":
        x = series[h]["T7"].index.to_numpy() + 0.5
        P = predictor_table(series, np.full(len(x), h), x)
        for got, want in ((P["T0"].to_numpy(), series[h]["T7"].to_numpy()),
                          (P[f"R{E.W}"].to_numpy(), series[h]["R7"].to_numpy())):
            if not (np.array_equal(np.isfinite(got), np.isfinite(want))
                    and np.array_equal(got[np.isfinite(got)], want[np.isfinite(want)])):
                raise SystemExit("E-b refused: T0/R7 at centres differ from E-a2")


def mean_signal(regions, gen):
    m = gen["mu0"]
    return m["b0"] + m["bJ"] * (regions.lat.abs().to_numpy() - 15) + m["bPhi"] * np.log(regions.phi_tilde.to_numpy()
                                                                                          / m["phi_med"])


def sigma_of(regions, gen, scale=1.0):
    g = gen["sigma"]
    return scale * g["s0"] * (regions.phi_tilde.to_numpy() / g["phi_med"]) ** g["q"]


def recentre(noise, w, cell_keys):
    """Amendment E-b section 5 (as C1): within-cell recentring of the regional noise with the R1 weights, so that the
    weighted cell mean of the replicate is exactly the mean signal plus the cell component."""
    codes, inv = np.unique(cell_keys, return_inverse=True)
    num = np.bincount(inv, weights=w * noise)
    den = np.bincount(inv, weights=w)
    return noise - (num / den)[inv]


def draws(seed, n_regions):
    """One replicate's draws: region normals indexed by (CR, Label) order of the three-cycle sample, and cell innovations
    per hemisphere on the full CR grid; the nine truths and all configurations share them."""
    rng = np.random.default_rng(seed)
    eps = rng.standard_normal(n_regions)
    z = rng.standard_normal((2, GRID_CR[1] - GRID_CR[0] + 1))
    return eps, z


def response(truth, eps, z, config, gen):
    """Synthetic region response on the three-cycle sample: mu0 / D_truth + sigma eps + u_{h,CR} (+ jump)."""
    R, P = S["regions"], S["P"]
    noise = config.get("noise", 1.0)
    phi = config.get("phi", gen["cell"]["phi"])
    v = gen["cell"]["v"]
    D = E.truth_denominator(truth, P, S["ref"])
    u_grid = noise * np.sqrt(v) * ar1_unit(z, phi)
    hrow = np.where(R.hemisphere.to_numpy() == "N", 0, 1)
    u = u_grid[hrow, R.CR.to_numpy() - GRID_CR[0]]
    keys = R.CR.to_numpy() * 2 + (R.hemisphere.to_numpy() == "S")
    reg = recentre(sigma_of(R, gen, noise) * eps, R.phi.to_numpy(), keys)
    y = mean_signal(R, gen) / D + reg + u
    if "jump" in config:
        s, b = config["jump"]
        y = np.where(S["hmi"], s * y + b, y)
    return y


# ----------------------------------------------------------------------------- calibration of the cell component

def r1_tuning_design(gen_partial):
    """Amendment E-b section 5: the cell component is tuned on OUR HMI R1 rows, where the targets (13.9 Mm, 0.16) were
    measured: truth M1 with a1 at 10 % at the median T of our R1 cells, mu0 and sigma(Phi) with our Phi, runner
    composition (C0-C7) and weights; then (v, phi) are applied to ARISE. No ARISE response is involved."""
    r1 = our_r1()
    C = r1[[f"C{i}" for i in range(8)]].to_numpy()
    P = r1[[f"T{l}" for l in E.LAGS] + [f"R{E.W}"] + [f"M{k}" for k in E.KAPPAS]].reset_index(drop=True)

    class L:
        pass
    lv = L()
    lv.C, lv.w = C, r1.weight.to_numpy()
    lv.sw, lv.cr, lv.hemisphere = np.sqrt(lv.w), r1.cr.to_numpy(), r1.hemisphere.to_numpy()
    lv.cycle = r1.cycle.to_numpy()
    lv.block = (lv.cr - E.BLOCK_ORIGIN) // E.BLOCK
    ref = E.reference(lv, P)
    a1 = (1 / 0.9 - 1) / (ref["T_med"] / E.T_SCALE) ** 2
    D = 1 + a1 * (P["T0"].to_numpy() / E.T_SCALE) ** 2
    m, g = gen_partial["mu0"], gen_partial["sigma"]
    mu = m["b0"] + m["bJ"] * (r1.lat_mean_deg.abs().to_numpy() - 15) + m["bPhi"] * np.log(r1.phi_mx.to_numpy() / m["phi_med"])
    sig = g["s0"] * (r1.phi_mx.to_numpy() / g["phi_med"]) ** g["q"]
    hrow = np.where(lv.hemisphere == "N", 0, 1)
    col = lv.cr - GRID_CR[0]
    keys = lv.cr * 2 + (lv.hemisphere == "S")
    return dict(lv=lv, P=P, D=D, mu=mu, sig=sig, hrow=hrow, col=col, n=len(r1), ref=ref, a1=a1, keys=keys,
                w=r1.phi_mx.to_numpy())


def tune_stats(phi, v, eps_all, z_all, gen_partial):
    """Mean adequacy statistics (M1 refit, our HMI R1 rows, truth M1) over the 200 tuning replicates."""
    T = S["r1_tune"]
    lv, Pl = T["lv"], T["P"]
    t2 = (Pl["T0"].to_numpy() / E.T_SCALE) ** 2
    mask = np.ones(T["n"], bool)
    sds, ars = [], []
    for eps, z in zip(eps_all, z_all):
        u = np.sqrt(v) * ar1_unit(z, phi)[T["hrow"], T["col"]]
        y = T["mu"] / T["D"] + recentre(T["sig"] * eps, T["w"], T["keys"]) + u
        fit = E.fit_denominator(t2[:, None], y, lv, mask)
        a = E.adequacy_stats(y, lv, Pl, {"M1": (*fit, {})}, "M1")
        sds.append(a["sd_cell"])
        ars.append(a["ar1_cell"])
    return float(np.mean(sds)), float(np.mean(ars))


def tune_phi(phi):
    gen = S["gen_partial"]
    eps_all = [t[0] for t in S["tune_draws"]]
    z_all = [t[1] for t in S["tune_draws"]]
    ev = {}

    def at(v):
        v = float(v)
        if v not in ev:
            ev[v] = tune_stats(phi, v, eps_all, z_all, gen)
        return ev[v]

    lo_band, hi_band = SD_TARGET - SD_TOL, SD_TARGET + SD_TOL
    s0, s1 = at(0.0)[0], at(V_MAX)[0]
    if s0 > hi_band:
        return dict(phi=phi, evaluated=ev, stop="regional noise alone exceeds the target")
    fallback = False
    if s0 <= SD_TARGET <= s1:
        lo, hi = 0.0, V_MAX
        for _ in range(10):
            mid = (lo + hi) / 2
            if at(mid)[0] < SD_TARGET:
                lo = mid
            else:
                hi = mid
    pts = sorted(ev.items())
    if any(b[1][0] < a[1][0] for a, b in zip(pts, pts[1:])):
        fallback = True
    if not fallback and not any(ok(s) for s in ev.values()):
        below = [v for v, s in ev.items() if s[0] < lo_band]
        above = [v for v, s in ev.items() if s[0] > hi_band]
        if s0 <= SD_TARGET <= s1:
            lo_v = max(below) if below else 0.0          # Codex: a missing side is bounded by 0 or 400
            hi_v = min(above) if above else V_MAX
            for v in range(int(np.ceil(lo_v)), int(np.floor(hi_v)) + 1):
                at(v)
        elif not (s0 <= SD_TARGET <= s1):
            for v in range(0, int(V_MAX) + 1):
                at(v)
        pts = sorted(ev.items())
        if any(b[1][0] < a[1][0] for a, b in zip(pts, pts[1:])):
            fallback = True
    if fallback:
        ev = {v: s for v, s in ev.items() if v in set(np.arange(0, V_MAX + 1, 10.0))}
        for v in np.arange(0, V_MAX + 1, 10.0):
            at(v)
    return dict(phi=phi, evaluated={str(k): list(s) for k, s in ev.items()}, fallback=fallback)


def ok(s):
    return abs(s[0] - SD_TARGET) <= SD_TOL and s[1] is not None and abs(s[1] - AR_TARGET) <= AR_TOL


def _tune_init(gen_partial, tune):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    setup(generator=False)
    S["gen_partial"] = gen_partial
    S["tune_draws"] = tune
    S["r1_tune"] = r1_tuning_design(gen_partial)


def calibrate(procs):
    setup(generator=False)
    check_centres()
    r1 = our_r1()
    gen = dict(mu0=mu0_coefficients(r1), sigma=sigma_model(r1))
    n = len(S["regions"])
    n_r1 = len(r1)
    tune = [draws(SEED + 100 * k, n_r1) for k in range(N_TUNE)]   # tuning seeds k = 0-199, on our R1 rows
    with Pool(procs, initializer=_tune_init, initargs=(gen, tune)) as pool:
        res = pool.map(tune_phi, list(PHI_GRID))
    cands = []
    for r in res:
        for v, s in r.get("evaluated", {}).items():
            if ok(s):
                d = ((s[0] - SD_TARGET) / SD_TOL) ** 2 + ((s[1] - AR_TARGET) / AR_TOL) ** 2
                cands.append((d, r["phi"], float(v), s))
    if not cands:
        GENERATOR.parent.mkdir(parents=True, exist_ok=True)
        (OUT / "GENERATOR_TUNING_FAILED.json").write_text(json.dumps(dict(gen=gen, tuning=res), indent=1, default=float))
        raise SystemExit("E-b stops: no admissible (phi, v); amendment needed")
    best = min(cands, key=lambda c: (c[0], c[1], c[2]))
    gen["cell"] = dict(phi=best[1], v=best[2], sd=best[3][0], ar1=best[3][1], distance=best[0])
    gen["design"] = dict(n_three=n, n_hmi=int(S["hmi"].sum()), levels=[f"{d}/{k}" for d, k in S["lv"]],
                         cycles=S["regions"].cycle.value_counts().to_dict(), taus=S["taus"], ref=S["ref"], a1=S["a1"],
                         groups=S["groups"], leverage=leverage())
    GENERATOR.parent.mkdir(parents=True, exist_ok=True)
    (OUT / "GENERATOR_TUNING.json").write_text(json.dumps(res, indent=1, default=float))
    GENERATOR.write_text(json.dumps(gen, indent=1, default=float) + "\n")
    print(json.dumps({k: gen[k] for k in ("mu0", "cell")}, indent=1, default=float))
    print(json.dumps({k: v for k, v in gen["sigma"].items() if k != "profile"}, default=float))


def leverage():
    """Predictors only: dispersion of R7 within quintiles of T0 and corr(T0^2, R7^2) within cycle x hemisphere."""
    out = {}
    for d in DESIGNS:
        L, P = S["lv"][(d, "R1")], S["Pl"][(d, "R1")]
        t, r = P["T0"].to_numpy(), P[f"R{E.W}"].to_numpy()
        q = pd.qcut(t, 5, labels=False, duplicates="drop")
        disp = float(pd.Series(r).groupby(q).std().mean())
        rho = [np.corrcoef(t[m] ** 2, r[m] ** 2)[0, 1] for c in CYCLES for h in "NS"
               if (m := (L.cycle == c) & (L.hemisphere == h)).sum() > 10]
        out[d] = dict(n=int(len(t)), rate_sd_within_T_quintiles=disp, corr_T2_R2_within=float(np.mean(rho)))
    return out


# ----------------------------------------------------------------------------- replicates

def tasks():
    """(phase, slot, truth index, config, replica). Calibration of thresholds: 200 per truth (all nine), primary; verification:
    200 per truth, primary and every mandatory configuration (paired by replica)."""
    out = []
    for r in range(N_CAL):
        out.append(("cal", 0, None, r))
    for r in range(N_VER):
        out.append(("ver", 0, None, r))
    for j, cfg in enumerate(MANDATORY):
        for r in range(N_VER):
            out.append(("ver", j + 1, cfg, r))
    return out


def seed_of(phase, r):
    return SEED + 100 * ((200 if phase == "cal" else 400) + r)


def one_task(t):
    phase, slot, cfg, r = t
    cfg = cfg or {}
    gen = S["gen"]
    eps, z = draws(seed_of(phase, r), len(S["regions"]))
    rows = []
    hmi = S["hmi"]
    for ti, truth in enumerate(TRUTHS):
        y_reg = response(truth, eps, z, cfg, gen)
        tt = S["taus"][truth["delta"]] if truth["kind"] == "M2" else None
        cv = not (phase == "cal" and truth["kind"] == "M2")
        for (d, k), L in S["lv"].items():
            y_d = y_reg if d == "three" else y_reg[hmi]
            y = L.aggregate(y_d)
            res = E.procedure(y, L, S["Pl"][(d, k)], S["ref"], cv, tt)
            res["margins"] = {str(m): v for m, v in res["margins"].items()}
            res.update(phase=phase, slot=slot, config=cfg, replica=r, truth=ti, design=d, level=k)
            rows.append(res)
    return rows


def _run_init():
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    E.set_scale("sqrt")
    setup()


def run_meta():
    return dict(runner_sha256=sha(__file__), eq8_hmi_r1_sha256=sha(E.__file__), protocol_sha256=sha(PROTOCOL),
                amendment_sha256=sha(AMENDMENT) if AMENDMENT.is_file() else None, generator_sha256=sha(GENERATOR),
                receipt_sha256=sha(RECEIPT) if RECEIPT.is_file() else None)


def run(procs, limit=None):
    OUT.mkdir(parents=True, exist_ok=True)
    if limit is None:
        verify_receipt()
    setup()
    path = OUT / ("REPLICATES_E_B.jsonl" if limit is None else "SMOKE_E_B.jsonl")
    meta_path = OUT / ("META_E_B.json" if limit is None else "SMOKE_META.json")
    meta = run_meta()
    if meta_path.is_file() and json.loads(meta_path.read_text()) != meta:
        raise SystemExit("resume refused: code, protocol, generator or receipt differ")
    meta_path.write_text(json.dumps(meta, indent=1))
    done = set()
    if path.is_file():  # Codex: keep only complete replicates (exact key set), drop partial or truncated rows, rewrite
        want = {(ti, d, k) for ti in range(len(TRUTHS)) for d, k in S["lv"]}
        groups = {}
        for line in path.read_text().splitlines():
            try:
                x = json.loads(line)
            except json.JSONDecodeError:
                continue                                   # truncated last line
            groups.setdefault((x["phase"], x["slot"], x["replica"]), []).append((line, x))
        kept = []
        for key, items in groups.items():
            keys = [(x["truth"], x["design"], x["level"]) for _, x in items]
            if len(keys) == len(set(keys)) and set(keys) == want:
                done.add(key)
                kept += [line for line, _ in items]
        tmp = path.with_suffix(".tmp")
        tmp.write_text("".join(l + "\n" for l in kept))
        os.replace(tmp, path)
    todo = [t for t in tasks() if (t[0], t[1], t[3]) not in done]
    if limit is not None:
        cnt, kept = {}, []
        for t in todo:
            cnt[(t[0], t[1])] = cnt.get((t[0], t[1]), 0) + 1
            if cnt[(t[0], t[1])] <= limit:
                kept.append(t)
        todo = kept
    print(f"E-b: {len(done)} done, {len(todo)} to run", flush=True)
    t0 = time.time()
    with Pool(procs, initializer=_run_init) as pool, path.open("a") as fh:
        for i, rows in enumerate(pool.imap_unordered(one_task, todo, chunksize=1)):
            for x in rows:
                fh.write(json.dumps(x, default=float) + "\n")
            fh.flush()
            if (i + 1) % 20 == 0:
                print(f"E-b: {i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)
    print(f"E-b: finished in {time.time() - t0:.0f} s", flush=True)


# ----------------------------------------------------------------------------- summary

def summarize(path=None, smoke=False):
    path = path or OUT / "REPLICATES_E_B.jsonl"
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    if not smoke:  # Codex: receipt, metadata and the exact key set (no duplicates, every expected group complete)
        verify_receipt()
        if json.loads((OUT / "META_E_B.json").read_text()) != run_meta():
            raise SystemExit("summary refused: output not tied to the current code, protocol, generator and receipt")
        combos = [k for k in S.get("lv", {})] or [(d, k) for d in DESIGNS for k in ("R1", "C2")]
        want = {(t[0], t[1], t[3], ti, d, k) for t in tasks() for ti in range(len(TRUTHS)) for d, k in combos}
        got = [(r["phase"], r["slot"], r["replica"], r["truth"], r["design"], r["level"]) for r in rows]
        if len(got) != len(set(got)) or set(got) != want:
            raise SystemExit(f"summary refused: key set differs (missing {len(want - set(got))}, unexpected "
                             f"{len(set(got) - want)}, duplicates {len(got) - len(set(got))})")
    out = {}
    for d in DESIGNS:
        for k in ("R1", "C2"):
            rs = [r for r in rows if r["design"] == d and r["level"] == k]
            if not rs:
                out[f"{d}/{k}"] = "non eseguito"
                continue
            cal = [r for r in rs if r["phase"] == "cal"]
            stats = ("detect", "form2", "s0", "pred1", "eq19")
            thr = {s: max(E.TIE, max(E.q95([r[s] for r in cal if r["truth"] == i]) for i in range(len(NULLS))))
                   for s in stats}
            thr["margin"] = {str(m): E.q95([r["margins"][str(m)] for r in cal if r["truth"] == len(NULLS) + j])
                             for j, m in enumerate(E.MARGINS)}
            thr["tau"] = E.q95([r["tau_true_profile"] for r in cal if r["truth"] >= len(NULLS)])

            def verdicts(r):
                prof = np.asarray(r["tau_profile"])
                inside = prof <= thr["tau"]
                ident = bool(r["tau_defined"] and not inside[0] and not inside[-1])
                v = dict(detect=r["detect"] > thr["detect"], identified=ident, pred1=r["pred1"] > thr["pred1"],
                         eq19=r["eq19"] > thr["eq19"],
                         form2=bool(r["detect"] > thr["detect"] and r["form2"] > thr["form2"] and r["s0"] > thr["s0"]
                                    and ident))
                v["detect_identified"] = bool(v["detect"] and ident)
                if "tau_true_profile" in r:
                    v["covered"] = bool(r["tau_true_profile"] <= thr["tau"])
                for m in E.MARGINS:
                    v[f"excl_{m}"] = bool(r["margins"][str(m)] > thr["margin"][str(m)] and r["delta"] < m)
                return v

            table = {}
            for slot in sorted({r["slot"] for r in rs if r["phase"] == "ver"}):
                for ti, truth in enumerate(TRUTHS):
                    vs = [verdicts(r) for r in rs if r["phase"] == "ver" and r["slot"] == slot and r["truth"] == ti]
                    if not vs:
                        continue
                    row = dict(truth=truth, n=len(vs))
                    for key in vs[0]:
                        if key == "covered":
                            continue
                        c = sum(v[key] for v in vs)
                        row[key] = [c / len(vs), *E.wilson(c, len(vs))]
                    if truth["kind"] == "M2":
                        idv = [v for v in vs if v["identified"]]
                        c = sum(v["covered"] for v in idv)
                        row["coverage"] = [c / len(idv), *E.wilson(c, len(idv))] if idv else "non verificata"
                    table[f"{slot}/{ti}"] = row
            controls = {}
            for slot in sorted({int(s.split('/')[0]) for s in table}):
                # amendment E-b section 1: Wilson LOWER bound <= 5 % (no evidence of excess over the nominal rate)
                fp = all(table[f"{slot}/{i}"]["detect"][1] <= 0.05 for i in range(len(NULLS)) if f"{slot}/{i}" in table)
                cov = [table[f"{slot}/{len(NULLS) + j}"]["coverage"] for j in range(len(E.MARGINS))
                       if f"{slot}/{len(NULLS) + j}" in table]
                cov_ok = all(c != "non verificata" and c[1] >= 0.80 for c in cov)
                controls[slot] = dict(false_positives_ok=bool(fp), coverage_ok=bool(cov_ok),
                                      coverage_unverified=any(c == "non verificata" for c in cov))
            declarable = {}
            for j, m in enumerate(E.MARGINS):   # rule of stage A (point frequency at delta = 0), primary and mandatory
                checks = {}
                for slot in sorted({int(x.split("/")[0]) for x in table}):
                    fe, m1 = table.get(f"{slot}/{len(NULLS) + j}"), table.get(f"{slot}/1")
                    if fe and m1:
                        checks[slot] = dict(false_exclusion=fe[f"excl_{m}"], exclusion_at_zero=m1[f"excl_{m}"],
                                            ok=bool(fe[f"excl_{m}"][2] <= 0.05 and m1[f"excl_{m}"][0] >= 0.80))
                declarable[str(m)] = dict(checks=checks, declarable=bool(checks and all(c["ok"] for c in checks.values())))
            out[f"{d}/{k}"] = dict(thresholds=thr, table=table, controls=controls, margins_declarable=declarable)
    main = out["three/R1"]
    j20 = len(NULLS) + list(E.MARGINS).index(0.20)
    p20 = main["table"][f"0/{j20}"]["detect_identified"]
    controls_ok = all(c["false_positives_ok"] and c["coverage_ok"] for c in main["controls"].values())
    passed = bool(controls_ok and p20[1] > 0.50)
    out["rule"] = dict(detect_identified_delta20_three_R1=p20, controls_all_configurations=controls_ok,
                       reading="potenza sufficiente: E-d possibile (dopo D, con il via)" if passed
                       else "potenza insufficiente nelle condizioni simulate")
    (OUT / "POWER_E_B.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out["rule"], indent=1, default=float))
    return out


# ----------------------------------------------------------------------------- freeze

def inputs():
    files = [PROTOCOL, AMENDMENT, Path(__file__).resolve().relative_to(Path.cwd()),
             Path(E.__file__).resolve().relative_to(Path.cwd()), PREDICTORS, ROWS_R1, CATALOG, COMMON, GENERATOR,
             Path("python/sharpbl/cycle_boundary.py")]
    out = {str(p): sha(p) for p in files}
    out[str(ARISE)] = sha(ARISE)
    return out


def freeze(approval):
    if not approval.strip() or not AMENDMENT.is_file() or not GENERATOR.is_file():
        raise SystemExit("E-b freeze requires the amendment, the generator and Gianluca's approval")
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_E_B", approval=approval, seed_base=SEED, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("E-b refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_E_B" or not r.get("approval", "").strip() or r.get("sha256") != inputs():
        raise SystemExit("E-b refused: receipt or fingerprints differ")


# ----------------------------------------------------------------------------- selftest

def selftest():
    # Helmert rows orthonormal and orthogonal to ones
    for n in (2, 3, 7):
        H = helmert(n)
        assert np.allclose(H @ H.T, np.eye(n - 1)) and np.allclose(H @ np.ones(n), 0)
    # AR(1): unit variance and lag-1 correlation
    z = np.random.default_rng(1).standard_normal((4000, 60))
    a = ar1_unit(z, 0.4)
    assert abs(a[:, 30].var() - 1) < 0.06 and abs(np.corrcoef(a[:, 30], a[:, 31])[0, 1] - 0.4) < 0.05
    # quantile map: monotone, average ranks for ties
    ours = np.arange(1, 101, dtype=float)
    reg = pd.DataFrame(dict(phi=[1, 2, 2, 3], CR=[2000, 2000, 2000, 2000]))
    u = (reg.phi.rank(method="average").to_numpy() - 0.5) / 4
    q = np.quantile(ours, u, method="linear")
    assert q[1] == q[2] and q[0] < q[1] < q[3]
    # draws: same seed same numbers; HMI subset uses the same region draws
    e1, z1 = draws(5, 10)
    e2, z2 = draws(5, 10)
    assert np.array_equal(e1, e2) and np.array_equal(z1, z2)
    # sigma profile on synthetic data recovers q
    rng = np.random.default_rng(2)
    n = 900
    cr = np.repeat(np.arange(2100, 2400), 3)
    phi = np.exp(rng.normal(np.log(2e21), 0.8, n))
    r1 = pd.DataFrame(dict(cr=cr, hemisphere="N", phi_mx=phi, weight=phi / phi.mean(), T0=rng.uniform(1, 2, n),
                           lat_mean_deg=rng.uniform(5, 30, n)))
    for i in range(8):
        r1[f"C{i}"] = 1.0 if i == 0 else (r1.lat_mean_deg - 15 if i == 1 else 0.0)
    true_q = -0.3
    r1["response_e_mm"] = 5 + 0.1 * (r1.lat_mean_deg - 15) + 8 * (phi / np.median(phi)) ** true_q * rng.standard_normal(n)
    for i in range(2, 8):
        r1[f"C{i}"] = rng.normal(0, 1e-9, n)  # negligible extra columns keep the shape of the runner composition
    sm = sigma_model(r1)
    assert abs(sm["q"] - true_q) < 0.12 and abs(sm["s0"] - 8) < 1.0, (sm["q"], sm["s0"])
    # tuning admissibility
    assert ok((13.9, 0.16)) and not ok((14.5, 0.16)) and not ok((13.9, 0.2))
    # cycle rule on synthetic latitudes: clear old (8 deg) and new (28 deg) populations in an overlap window
    dates = pd.date_range("2018-01-05", periods=400, freq="D")
    f = pd.DataFrame(dict(date=list(dates) * 2, lat=np.r_[rng.normal(8, 2, 400), rng.normal(28, 3, 400)]))
    cyc, groups = assign_cycles(f)
    lab = cyc.to_numpy()
    assert np.nanmean(lab[:400] == 24) > 0.9 and np.nanmean(lab[400:] == 25) > 0.9, groups[:2]
    print("E-b selftest ok (synthetic only)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", choices=("selftest", "calibrate", "freeze", "run", "summarize"))
    p.add_argument("--approval", default="")
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    E.set_scale("sqrt")
    if a.stage == "selftest":
        selftest()
    elif a.stage == "calibrate":
        calibrate(a.procs)
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "run":
        run(a.procs, a.limit)
    else:
        setup()
        summarize()


if __name__ == "__main__":
    main()
