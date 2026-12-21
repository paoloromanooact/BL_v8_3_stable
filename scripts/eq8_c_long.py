#!/usr/bin/env python3
"""Equation (8), C long (note section 7.5, test 5, first form of Eq. 23, area form): hemispheric polar yield on an annual
grid, 1907-2016, cycles 14-24. Rules: docs/PROTOCOL_EQ8_C_LONG.md (draft rev. 7: ..._DRAFT.md, Codex ACCETTO 21/12).

Polar response: MWO polar faculae (native per-pole counts, H1 recipe) and the H1 hemispheric composite (polar columns
only). Source and toroidal proxy: hemispheric sunspot areas (no SSN, no SIGNED). The MWO repository is read only.
The observed yields are computed ONLY by `run`, after the receipt check and after every simulated threshold, verification
and power figure is computed; `design` and `dry` never compute an observed yield (`dry` replaces the polar values by a
synthetic trajectory before any yield is formed).

Run from the BL repository root.
  selftest                          synthetic checks + coincidence with H6 areas and with the H1 facular series
  design                            design audit (cells, cuts, minima, epochs, rank, leverage, overlap) -> stdout/JSON
  dry [--out DIR]                   whole procedure on a synthetic polar response (seed outside the registry)
  freeze --approval "<text>"        freeze receipt (protocol, code, inputs, seeds)
  run                               the single run (results/EQ8_C_LONG/)
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.signal import savgol_coeffs  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_c_test5 as C5  # noqa: E402  (wls_map, wilson, interval)
import eq8_h6_areas as H  # noqa: E402  (area_by_cr, calendar constants, SG width)

PROTOCOL = Path("docs/PROTOCOL_EQ8_C_LONG.md")
OUT = Path("results/EQ8_C_LONG")
RECEIPT = OUT / "FREEZE_C_LONG.json"
MWO = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots")
H1F = MWO / "results/calibration/HEMISPHERIC_SERIES_BY_CR.csv"
POLF = MWO / "results/calibration/POLOIDAL_SERIES_EXTENDED_1906_BY_CR.csv"
COMPF = MWO / "results/calibration/FINAL_COMPOSITE_HMI_SCALE_BY_CR.csv"
F2C = MWO / "results/calibration/F2_FACULAE_CALIBRATION.csv"
FAC = MWO / "data/external/MWO_POLAR_FACULAE"
FACF = {"N": FAC / "cN_Polar_Fac_Calibrated_North_2.0.dat", "S": FAC / "cS_Polar_Fac_Calibrated_South_2.0.dat"}
OFFSET = {"N": 0.67, "S": 0.17}
SIGN_H = {"N": 1.0, "S": -1.0}
CARR_EPOCH_JD, CARR_PERIOD = 2398167.329, 27.2753          # H1 / W1 calendar of the polar series
CR_AREA_FIRST, CR_AREA_LAST = 275, 2182
CR_COMPOSITE = 1516
Y_FIRST, Y_LAST = 1907, 2016
CYCLES = range(14, 25)
MIN_CR, MIN_SUPPORT_HALF, MIN_SEP = 10, 54, (8.0, 15.0)
AREA_CUT = 0.20
N_EPOCH_CR, MIN_MEASURED = 7, 5
L_BLOCK = 3
N_CAL, N_VER, N_BOOT = 1000, 1000, 2000
FP_MAX, JOINT_MAX = 62, 25
POWER_MIN = 0.80
GAMMA_MAIN, GAMMA_DESC = -0.20, (-0.10, -0.30, -0.50)
TAU_GRID = (0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0)
N_AGRID = 200
TAU_D_SENS_DAYS = 10 * 365.25
MEASURED_INSTR = ("MWO_POLFIL", "MDI", "HMI")
SEEDS = dict(g1_cal=39_000_000, g1_ver=39_001_000, g1_pow20=39_002_000, g1_pow_desc=39_003_000, g2_ver=39_005_000,
             g2_pow20=39_006_000, boot=39_007_000, k3=39_009_000, era_fac=(39_010_000, 39_011_000),
             era_mag=(39_012_000, 39_013_000), between=(39_014_000, 39_015_000), s3_null=39_016_000, s3_boot=39_017_000,
             L2=(39_020_000, 39_021_000), L5=(39_022_000, 39_023_000), cut10=(39_024_000, 39_025_000),
             cut30=(39_026_000, 39_027_000), equal=(39_028_000, 39_029_000), g2_taud=39_030_000, s3_tau=39_040_000)
DRY_SEED = 38_999_999_000                                   # outside the registry (dry only)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def year_of_cr(cr):
    """Mid-time of CR in years, H1 calendar."""
    return 2000.0 + (CARR_EPOCH_JD + (np.asarray(cr, float) - 0.5) * CARR_PERIOD - 2451545.0) / 365.25


# ----------------------------------------------------------------------------- areas, T, Tdot (H6 recipe from CR 275)

def area_frame():
    """Per CR x hemisphere: mean area, validity (H6 area_by_cr with the secular start), SG value and derivative per day
    on 7 consecutive valid CR (H6 area_series), T < 0 set to 0."""
    old = H.CR_FIRST
    H.CR_FIRST = CR_AREA_FIRST
    try:
        frame, last = H.area_by_cr()
    finally:
        H.CR_FIRST = old
    if last != CR_AREA_LAST:
        raise SystemExit(f"C long refused: last valid area CR {last} != {CR_AREA_LAST}")
    c0 = savgol_coeffs(H.W, 2, use="dot")
    c1 = savgol_coeffs(H.W, 2, deriv=1, delta=H.CARRINGTON_DAYS, use="dot")
    half = H.W // 2
    frame["T_raw"] = np.sqrt(frame.A / H.AREA_UNIT)
    frame["T"] = np.nan
    frame["Tdot_per_day"] = np.nan
    for _, g in frame.groupby("hemisphere"):
        g = g.sort_values("cr")
        cr, t, ok = g.cr.to_numpy(), g.T_raw.to_numpy(), (g.status == "ok").to_numpy()
        for k in range(half, len(g) - half):
            w = slice(k - half, k + half + 1)
            if ok[w].all() and (np.diff(cr[w]) == 1).all():
                frame.loc[g.index[k], "T"] = c0 @ t[w]
                frame.loc[g.index[k], "Tdot_per_day"] = c1 @ t[w]
    frame.loc[frame["T"] < 0, "T"] = 0.0
    frame["t"] = 2000.0 + (H.JD0 + H.PERIOD * (frame.cr + 0.5) - 2451545.0) / 365.25
    frame["valid"] = (frame.status == "ok") & frame["T"].notna()
    return frame


def minima(frame):
    """Hemispheric minima from areas only (13-CR running mean with >= 10 valid CR; lowest within +-54 CR with full
    support; ties: earliest), cycles numbered from the minimum nearest 1996.5 (cycle 23)."""
    out = {}
    for h in "NS":
        g = frame[frame.hemisphere == h].set_index("cr").sort_index()
        a = g.A.where(g.status == "ok")
        sm = a.rolling(13, center=True, min_periods=10).mean()
        crs, v = sm.index.to_numpy(), sm.to_numpy()
        mins = []
        for i in range(MIN_SUPPORT_HALF, len(v) - MIN_SUPPORT_HALF):
            win = v[i - MIN_SUPPORT_HALF:i + MIN_SUPPORT_HALF + 1]
            if np.isfinite(win).all() and int(np.argmin(win)) == MIN_SUPPORT_HALF:
                mins.append(int(crs[i]))
        tm = np.array([float(g.t.loc[k]) for k in mins])
        near = np.argmin(np.abs(tm - 1996.5))
        if abs(tm[near] - 1996.5) > 2.0:
            raise SystemExit(f"C long stopped: no {h} minimum within 2 yr of 1996.5")
        gaps = np.diff(tm)
        if ((gaps < MIN_SEP[0]) | (gaps > MIN_SEP[1])).any():
            raise SystemExit(f"C long stopped: {h} minima spacing outside 8-15 yr: {np.round(gaps, 2).tolist()}")
        out[h] = dict(cr=mins, t=tm.tolist(), cycle=[23 + i - int(near) for i in range(len(mins))])
    return out


def cycle_of_time(mins, h, t):
    m = mins[h]
    i = np.searchsorted(np.array(m["t"]), t, side="right") - 1
    return None if i < 0 else m["cycle"][i]


def cycle_of_cr(mins, h, cr):
    m = mins[h]
    i = np.searchsorted(np.array(m["cr"]), cr, side="right") - 1
    return None if i < 0 else m["cycle"][i]


# ----------------------------------------------------------------------------- polar series

def facular_counts(path):
    """H1 recipe (counts): mean |count| over count columns, mean SE, sign of the mean count; rows with any undefined dropped."""
    a = np.loadtxt(path, comments="%")
    with np.errstate(all="ignore"):
        c = np.where(np.isfinite(a[:, 1::2]).any(1), np.nanmean(np.abs(a[:, 1::2]), 1), np.nan)
        se = np.where(np.isfinite(a[:, 2::2]).any(1), np.nanmean(a[:, 2::2], 1), np.nan)
        s = np.where(np.isfinite(a[:, 1::2]).any(1), np.sign(np.nanmean(a[:, 1::2], 1)), np.nan)
    return pd.DataFrame(dict(year=np.floor(a[:, 0]).astype(int), c=c, se=se, sign=s)).dropna()


def facular_knots():
    fc = pd.read_csv(F2C).set_index("statistic").value
    kF, sk, sres = fc["k_F_1e22Mx_per_count"], fc["sigma_k"], fc["s_res_1e22Mx"]
    out = {}
    for h in "NS":
        d = facular_counts(FACF[h])
        out[h] = pd.DataFrame(dict(year=d.year.to_numpy(), t=(d.year + OFFSET[h]).to_numpy(),
                                   a=(SIGN_H[h] * kF * d.sign * d.c).to_numpy(), c=d.c.to_numpy(),
                                   u=np.sqrt((kF * d.se) ** 2 + (sk * d.c) ** 2 + 2 * sres ** 2).to_numpy(),
                                   s_epoch=np.sqrt((kF * d.se) ** 2 + 2 * sres ** 2).to_numpy()))
    return out, dict(k_F=float(kF), sigma_k=float(sk), s_res=float(sres))


def composite_table():
    """Per CR >= 1516 and hemisphere: a_h, H1 source flag, instrument, scale group (effective composite coefficient at
    60 deg; reconstructed CR inherit the group of the last measured CR; H1 flag prevails)."""
    h1 = pd.read_csv(H1F, usecols=["cr", "year", "a_N_1e22Mx", "a_N_source", "a_N_uncertainty_1e22Mx",
                                   "a_S_1e22Mx", "a_S_source", "a_S_uncertainty_1e22Mx"])
    pol = pd.read_csv(POLF, usecols=["cr", "latitude_deg", "instrument"])
    if set(pol.latitude_deg) != {60}:
        raise SystemExit("C long refused: polar series not at 60 deg")
    comp = pd.read_csv(COMPF)
    comp = comp[comp.latitude_deg == 60].set_index("cr")
    inst = pol.set_index("cr").instrument
    rows = []
    for h in "NS":
        g = h1[h1.cr >= CR_COMPOSITE].sort_values("cr")
        last_group = None
        for _, r in g.iterrows():
            k, src = int(r.cr), r[f"a_{h}_source"]
            ins = inst.get(k)
            measured = src == "composite" and ins in MEASURED_INSTR
            if measured:
                if k not in comp.index:
                    raise SystemExit(f"C long refused: measured CR {k} missing from the composite")
                c = comp.loc[k]
                if c.instrument != ins:
                    raise SystemExit(f"C long refused: instrument mismatch at CR {k}")
                group = None if ins == "HMI" else (ins, float(c.k_used), float(c.k_total_rel_uncertainty))
                last_group = group
            else:
                group = last_group
            rows.append(dict(cr=k, hemisphere=h, a=float(r[f"a_{h}_1e22Mx"]), source=src, instrument=ins,
                             measured=bool(measured), group=group))
    return pd.DataFrame(rows)


class Polar:
    """Epoch values and metadata. values=None: masks only (design audit)."""

    def __init__(self, knots, comp, k4=False, with_values=True):
        self.knots, self.comp, self.k4, self.with_values = knots, comp, k4, with_values
        self.t_comp = year_of_cr(CR_COMPOSITE)
        self.by_h = {h: comp[comp.hemisphere == h].set_index("cr").sort_index() for h in "NS"}

    def epoch(self, h, t):
        """dict(valid, era, instrument, crs (used CR, magnetograph), span (first, last CR of the 7 nearest; facular:
        times), value)."""
        if t < self.t_comp:
            k = self.knots[h]
            hit = k[np.isclose(k.t, t)]
            if len(hit) == 0:
                return dict(valid=False, era="faculae", instrument="faculae", t0=t - 0.5, t1=t + 0.5)
            r = hit.iloc[0]
            out = dict(valid=True, era="faculae", instrument="faculae", s_epoch=float(r.s_epoch),
                       t0=t - 0.5, t1=t + 0.5, knot_t=float(r.t), key=(h, round(float(r.t), 4)))
            if self.with_values:
                out["value"] = float(r.a)
            return out
        g = self.by_h[h]
        crs_all = np.arange(CR_COMPOSITE - 10, int(g.index.max()) + 1)
        k0 = int(crs_all[np.argmin(np.abs(year_of_cr(crs_all) - t))])
        near = np.arange(k0 - 3, k0 + 4)
        span_t = (float(year_of_cr(near[0])), float(year_of_cr(near[-1])))
        kept = [int(k) for k in near if k >= CR_COMPOSITE and k in g.index]
        if self.k4:
            used = [k for k in kept if g.loc[k, "source"] in ("composite", "WSO_fill_local", "interpolated")
                    and np.isfinite(g.loc[k, "a"])]
        else:
            used = [k for k in kept if g.loc[k, "measured"]]
        valid = len(used) >= MIN_MEASURED
        instr = sorted({g.loc[k, "instrument"] for k in used}) if used else []
        mono = (not self.k4) and len(instr) == 1 and all(g.loc[k, "measured"] for k in used)
        out = dict(valid=valid, era="magnetograph", instrument=instr[0] if len(instr) == 1 else "mixed",
                   mono=mono, crs=used, first_cr=int(near[0]), last_cr=int(near[-1]), t0=span_t[0], t1=span_t[1],
                   key=(h, round(float(t), 4)))
        if valid and self.with_values:
            out["value"] = float(g.loc[used, "a"].mean())
        return out


# ----------------------------------------------------------------------------- cells

def build_cells(frame, mins, polar, area_cut=AREA_CUT, k4=False):
    """Cells (h, y) after the cuts of protocol section 2, in order; returns table and counts per cut."""
    rows, counts = [], {h: dict(window=0, cut1=0, cut2=0, cut3=0, cut4=0, cut5=0, cut6=0) for h in "NS"}
    reach = {h: "window" for h in "NS"}                     # last cut passed by the 2016 window
    pre = []
    for h in "NS":
        f = frame[frame.hemisphere == h].sort_values("cr")
        mcr = np.array(mins[h]["cr"])
        mt = f.set_index("cr").t
        for y in range(Y_FIRST, Y_LAST + 1):
            t = y + OFFSET[h]
            win = f[(f.t >= t - 0.5) & (f.t < t + 0.5)]
            counts[h]["window"] += 1
            sup = win[win.valid]
            if len(sup) < MIN_CR:
                continue
            counts[h]["cut1"] += 1
            if y == 2016:
                reach[h] = "cut1"
            lo, hi = int(win.cr.min()) - 3, int(win.cr.max()) + 3
            if ((mcr >= lo) & (mcr <= hi)).any():
                continue
            e = [polar.epoch(h, t + d) for d in (0, 1, 2)]
            # polar interval in CR numbers: magnetograph ends by their CR, facular ends by time on the area calendar
            c_start = e[0]["first_cr"] if e[0]["era"] == "magnetograph" else int(f.cr[f.t >= e[0]["t0"]].min())
            c_end = e[2]["last_cr"] if e[2]["era"] == "magnetograph" else int(f.cr[f.t <= e[2]["t1"]].max())
            if ((mcr >= c_start) & (mcr <= c_end)).any():
                continue
            counts[h]["cut2"] += 1
            if y == 2016:
                reach[h] = "cut2"
            A = sup.A.to_numpy()
            pre.append(dict(h=h, y=y, t=t, A=A, T=sup["T"].to_numpy(), Td=sup.Tdot_per_day.to_numpy(),
                            crs=sup.cr.to_numpy(), e=e))
    med = {h: np.median([p["A"].mean() for p in pre if p["h"] == h]) for h in "NS"}
    for p in pre:
        h, Abar = p["h"], p["A"].mean()
        if Abar < area_cut * med[h]:
            continue
        counts[h]["cut3"] += 1
        if p["y"] == 2016:
            reach[h] = "cut3"
        e = p["e"]
        if not all(x["valid"] for x in e) or (e[2]["era"] == "magnetograph" and e[2]["last_cr"] > CR_AREA_LAST):
            continue
        counts[h]["cut4"] += 1
        if p["y"] == 2016:
            reach[h] = "cut4"
        if not k4:
            ins = {x["instrument"] for x in e}
            if len(ins) != 1 or "mixed" in ins or not all(x["era"] == "faculae" or x["mono"] for x in e):
                continue
        counts[h]["cut5"] += 1
        if p["y"] == 2016:
            reach[h] = "cut5"
        c = cycle_of_time(mins, h, p["t"])
        if c is None or c not in CYCLES:
            continue
        counts[h]["cut6"] += 1
        if p["y"] == 2016:
            reach[h] = "cut6"
        w = p["A"] / p["A"].sum()
        rows.append(dict(hemisphere=h, y=p["y"], t=p["t"], cycle=c, Abar=Abar, T=float(w @ p["T"]),
                         abs_rate=float(w @ np.abs(p["Td"])), rate_signed=float(w @ p["Td"]), n_support=len(p["A"]),
                         era=e[0]["era"], instrument=e[0]["instrument"], epochs=e, sup_A=p["A"], sup_T=p["T"],
                         sup_Td=p["Td"], sup_cr=p["crs"]))
    df = pd.DataFrame(rows).sort_values(["y", "hemisphere"]).reset_index(drop=True)
    counts["reach_2016"] = reach
    return df, counts, med


def attach_yields(df, values=None):
    """values: function(h, epoch dict) -> polar value (default: the observed epoch value)."""
    get = values or (lambda h, e: e["value"])
    s = np.where(df.cycle % 2 == 0, 1.0, -1.0)
    P = np.array([[get(h, e) for e in E] for h, E in zip(df.hemisphere, df.epochs)])
    a100 = df.Abar.to_numpy() / 100.0
    return s * (P[:, 1] - P[:, 0]) / a100, s * (P[:, 2] - P[:, 0]) / a100


# ----------------------------------------------------------------------------- fits and rules

def groups_of(df, kind="cycle"):
    if kind == "cycle":
        return list(zip(df.cycle, df.hemisphere))
    if kind == "instrument":
        return list(zip(df.instrument, df.hemisphere))
    raise ValueError(kind)


def design(df, z, kind="cycle", extra=None, with_rate=True):
    g = groups_of(df, kind)
    labels = sorted(set(g))
    cols = [np.array([x == lab for x in g], float) for lab in labels]
    cols += [df["T"].to_numpy(), df["T"].to_numpy() ** 2]
    if extra is not None:
        cols.append(extra)
    if with_rate:
        cols.append(z)
    return np.column_stack(cols)


def zscore(df):
    m, sd = float(df.abs_rate.mean()), float(df.abs_rate.std(ddof=1))
    return (df.abs_rate.to_numpy() - m) / sd, m, sd


def wts(df, equal=False):
    return np.ones(len(df)) if equal else (df.Abar / df.Abar.mean()).to_numpy()


def full_rank(X, w, n_slopes=None):
    """Full rank on the kept columns; with n_slopes, only intercept columns (the first ones) may be absent: an all-zero
    slope column makes the fit invalid (the last row would no longer be gamma)."""
    keep = np.abs(X).sum(axis=0) > 0
    if n_slopes is not None and not keep[-n_slopes:].all():
        return False
    Xk = X[:, keep] * np.sqrt(w)[:, None]
    return np.linalg.matrix_rank(Xk) == keep.sum()


class Model:
    """Linear maps of M0 (prediction, residual) and M5 (gamma row) for one design."""

    def __init__(self, df, z, w, kind="cycle", extra=None):
        self.X5 = design(df, z, kind, extra)
        self.X0 = design(df, z, kind, extra, with_rate=False)
        self.w = w
        if not full_rank(self.X5, w, n_slopes=self.X5.shape[1] - self.X0.shape[1] + 2):
            raise SystemExit("C long stopped: M5 not of full rank on the design")
        M5, _ = C5.wls_map(self.X5, w)
        self.g = M5[-1]
        M0, keep0 = C5.wls_map(self.X0, w)
        self.H0 = self.X0[:, keep0] @ M0                    # hat matrix of M0

    def gamma(self, Y):
        return Y.T @ self.g if Y.ndim == 2 else float(self.g @ Y)

    def m0(self, y):
        pred = self.H0 @ y
        return pred, y - pred


def multipliers(rng, years, L):
    """m_y = sum_{a=0}^{L-1} z_{y-a} / sqrt(L) for the calendar years `years` (z from min-L+1 to max)."""
    y0, y1 = int(years.min()) - L + 1, int(years.max())
    z = rng.standard_normal(y1 - y0 + 1)
    c = np.concatenate([[0.0], np.cumsum(z)])
    idx = years - y0
    return (c[idx + 1] - c[idx + 1 - L]) / np.sqrt(L)


def g1_replicates(df, mods, preds, ress, seed0, n, L=L_BLOCK, slope=0.0, zc=None):
    """G1: prediction + slope*zc + residual * m_y (same m for N, S and both lags). Returns gammas (n, 2)."""
    years = df.y.to_numpy()
    out = np.empty((n, 2))
    for r in range(n):
        m = multipliers(np.random.default_rng(seed0 + r), years, L)
        for j in (0, 1):
            y = preds[j] + ress[j] * m
            if slope:
                y = y + slope * zc
            out[r, j] = mods[j].gamma(y)
    return out


def thresholds(cal):
    g1, g2 = cal[:, 0], cal[:, 1]
    c_plus = float(np.quantile(g1, 0.975, method="higher"))
    s1, s2 = np.sort(g1), np.sort(g2)
    best = None
    for i in range(len(s1)):
        if int(((g1 < s1[i]) & (g2 < s2[i])).sum()) <= JOINT_MAX:
            best = i
    if best is None:
        return dict(failed=True)
    return dict(failed=False, c1_plus=c_plus, c1_minus=float(s1[best]), c2_minus=float(s2[best]), index=int(best),
                joint_cal=int(((g1 < s1[best]) & (g2 < s2[best])).sum()))


def verdict(g1, g2, th):
    if g1 < th["c1_minus"] and g2 < th["c2_minus"]:
        return "lower"
    if g1 > th["c1_plus"]:
        return "higher"
    return "undecided"


def count_verdicts(G, th):
    v = [verdict(a, b, th) for a, b in G]
    return dict(lower=v.count("lower"), higher=v.count("higher"), undecided=v.count("undecided"))


# ----------------------------------------------------------------------------- G2: polar trajectory

class G2:
    """CR-level trajectory per hemisphere from the first hemispheric minimum; sources s_c kappa A/100 (A interpolated
    over invalid CR, G2 only); epochs sampled like the data (faculae: linear interpolation between CR mid-times;
    magnetographs: mean over the CR used by the data)."""

    def __init__(self, df, frame, mins, tau_d=None):
        self.df, self.mins, self.tau_d = df, mins, tau_d
        self.tr = {}
        for h in "NS":
            f = frame[frame.hemisphere == h].set_index("cr").sort_index()
            k0 = mins[h]["cr"][0]
            f = f.loc[k0:CR_AREA_LAST]
            A = f.A.where(f.status == "ok").interpolate(limit_area="inside").to_numpy()
            if np.isnan(A).any():
                raise SystemExit("C long stopped: G2 source with an undefined area at an edge")
            cyc = np.array([cycle_of_cr(mins, h, k) for k in f.index])
            Td = f.Tdot_per_day.to_numpy()
            self.tr[h] = dict(cr=f.index.to_numpy(), t=f.t.to_numpy(), A=A, cycle=cyc, Td=Td)
        # shared epochs: one facular and one solar error per hemisphere and epoch, reused by every cell and lag
        keys = sorted({e["key"] for E in df.epochs for e in E})
        pos = {k: i for i, k in enumerate(keys)}
        self.epoch_idx = np.array([[pos[e["key"]] for e in E] for E in df.epochs])
        s_ep = {e["key"]: e.get("s_epoch", 0.0) for E in df.epochs for e in E}
        self.epoch_s = np.array([s_ep[k] for k in keys])
        # last CR that can contribute to a sampled epoch, per hemisphere
        self.last_cr = {}
        for h in "NS":
            last = None
            for E in df.epochs[df.hemisphere == h]:
                for e in E:
                    if e["era"] == "faculae":
                        tr = self.tr[h]
                        k = int(tr["cr"][min(np.searchsorted(tr["t"], e["knot_t"]), len(tr["cr"]) - 1)])
                    else:
                        k = max(e["crs"])
                    last = k if last is None else max(last, k)
            self.last_cr[h] = last
        cyc_cells = {h: sorted(set(df.cycle[df.hemisphere == h])) for h in "NS"}
        self.cols = [(c, h) for h in "NS" for c in cyc_cells[h]]
        self.colmap = {}
        for h in "NS":
            have = cyc_cells[h]
            for c in sorted(set(self.tr[h]["cycle"])):
                prev = [x for x in have if x <= c]
                self.colmap[(c, h)] = (prev[-1] if prev else have[0], h)

    def cumulate(self, src):
        if self.tau_d is None:
            return np.cumsum(src)
        d = np.exp(-H.CARRINGTON_DAYS / self.tau_d)
        out = np.empty_like(src)
        acc = 0.0
        for i, s in enumerate(src):
            acc = acc * d + s
            out[i] = acc
        return out

    def trajectories(self, kappa, mod=None):
        """kappa: dict col -> value; mod: per-hemisphere array multiplying the sources (power)."""
        P = {}
        for h in "NS":
            tr = self.tr[h]
            k = np.array([kappa[self.colmap[(c, h)]] for c in tr["cycle"]])
            s = np.where(tr["cycle"] % 2 == 0, 1.0, -1.0)
            src = s * k * tr["A"] / 100.0
            if mod is not None:
                src = src * mod[h]
            src[0] = 0.0                                    # P = 0 at the CR of the first minimum
            P[h] = self.cumulate(src)
        return P

    def epoch_values(self, P, scale=None, fac=1.0):
        """Noise-free epoch values per cell (n, 3); scale: dict group -> factor (magnetographs), fac: facular factor."""
        out = np.empty((len(self.df), 3))
        for i, (h, E) in enumerate(zip(self.df.hemisphere, self.df.epochs)):
            tr = self.tr[h]
            for j, e in enumerate(E):
                if e["era"] == "faculae":
                    out[i, j] = fac * np.interp(e["knot_t"], tr["t"], P[h])
                else:
                    idx = np.searchsorted(tr["cr"], e["crs"])
                    v = P[h][idx]
                    if scale is not None:
                        g = self.groups[h]
                        v = v * np.array([scale.get(g[k], 1.0) for k in e["crs"]])
                    out[i, j] = v.mean()
        return out

    def epoch_noise(self, rng, sigma_sol):
        """(n, 3) errors drawn once per hemisphere-epoch: facular per-epoch term and solar term."""
        e = rng.standard_normal(len(self.epoch_s)) * self.epoch_s + rng.standard_normal(len(self.epoch_s)) * sigma_sol
        return e[self.epoch_idx]

    def yields(self, V):
        s = np.where(self.df.cycle % 2 == 0, 1.0, -1.0)
        a100 = self.df.Abar.to_numpy() / 100.0
        return s * (V[:, 1] - V[:, 0]) / a100, s * (V[:, 2] - V[:, 0]) / a100

    def fit_kappa(self, target, w):
        """kappa by WLS of the noise-free lag-1 yields (linear in kappa) on the M0 prediction."""
        X = []
        for col in self.cols:
            kap = {c: (1.0 if c == col else 0.0) for c in self.cols}
            X.append(self.yields(self.epoch_values(self.trajectories(kap)))[0])
        X = np.column_stack(X)
        if not full_rank(X, w):
            raise SystemExit("C long stopped: G2 kappa design not of full rank")
        M, keep = C5.wls_map(X, w)
        beta = M @ target
        self.kappa = dict(zip([c for c, k in zip(self.cols, keep) if k], map(float, beta)))
        return self.kappa


def g2_setup(df, frame, mins, comp, model1, y1_obs_pred, knots_meta, w, tau_d=None):
    g = G2(df, frame, mins, tau_d)
    g.groups = {h: comp[comp.hemisphere == h].set_index("cr").group.to_dict() for h in "NS"}
    g.fit_kappa(y1_obs_pred, w)
    g.P0 = g.trajectories(g.kappa)
    return g


def g2_replicates(g, mod_g, seed0, n, sigma_sol, fac_meta, groups_unc, models, g_power=0.0):
    out = np.empty((n, 2))
    P = g.P0 if not g_power else {h: g.P0[h] + g_power * mod_g[h] for h in "NS"}
    for r in range(n):
        rng = np.random.default_rng(seed0 + r)
        fac = 1.0 + rng.standard_normal() * fac_meta["sigma_k"] / fac_meta["k_F"]
        scale = {grp: 1.0 + rng.standard_normal() * grp[2] for grp in groups_unc}
        V = g.epoch_values(P, scale, fac)
        V = V + g.epoch_noise(rng, sigma_sol)
        y1, y2 = g.yields(V)
        out[r] = models[0].gamma(y1), models[1].gamma(y2)
    return out


def g2_power_trajectory(g, zmean, zsd):
    """P1 = trajectory of the source modulation z_k (linear part in g)."""
    P1 = {}
    for h in "NS":
        tr = g.tr[h]
        z = np.where(np.isfinite(tr["Td"]), (np.abs(tr["Td"]) - zmean) / zsd, 0.0)
        k = np.array([g.kappa[g.colmap[(c, h)]] for c in tr["cycle"]])
        s = np.where(tr["cycle"] % 2 == 0, 1.0, -1.0)
        src = s * k * tr["A"] / 100.0 * z
        src[0] = 0.0
        P1[h] = g.cumulate(src)
        tr["z"] = z
    return P1


# ----------------------------------------------------------------------------- bootstrap

def boot_sets(years, n, seed0, block=L_BLOCK):
    lo, hi = int(years.min()), int(years.max())
    span = hi - lo + 1
    by = {y: np.flatnonzero(years == y) for y in range(lo, hi + 1)}
    sets = []
    for b in range(n):
        rng = np.random.default_rng(seed0 + b)
        ys = []
        while len(ys) < span:
            s = int(rng.integers(lo, hi - block + 2))
            ys.extend(range(s, s + block))
        sets.append(np.concatenate([by[y] for y in ys[:span]]).astype(int))
    return sets


def boot_stats(df, z, w, Y, sets, kind="cycle"):
    g1, g2, m1, m2, bad = [], [], [], [], 0
    for idx in sets:
        X = design(df.iloc[idx], z[idx], kind)
        if not full_rank(X, w[idx], n_slopes=3):
            bad += 1
            continue
        M, _ = C5.wls_map(X, w[idx])
        g1.append(M[-1] @ Y[0][idx])
        g2.append(M[-1] @ Y[1][idx])
        ww = w[idx] / w[idx].sum()
        m1.append(ww @ Y[0][idx])
        m2.append(ww @ Y[1][idx])
    n = len(sets)
    rel = bad / n <= 0.05
    f = (lambda v: C5.interval(v)) if g1 else (lambda v: [None, None])
    return dict(invalid=bad, reliable=rel, gamma1=f(g1), gamma2=f(g2), mean1=f(m1), mean2=f(m2))


# ----------------------------------------------------------------------------- secondary 3: Eq. (8) forms on the yield

class Forms:
    def __init__(self, df, w):
        n, L = len(df), int(df.n_support.max())
        self.A = np.zeros((n, L))
        self.T2 = np.zeros((n, L))
        self.Td2 = np.zeros((n, L))
        for i, (A, T, Td) in enumerate(zip(df.sup_A, df.sup_T, df.sup_Td)):
            self.A[i, :len(A)] = A
            self.T2[i, :len(A)] = T ** 2
            self.Td2[i, :len(A)] = (Td * 365.25) ** 2
        self.Asum = self.A.sum(1)
        lab = groups_of(df)
        labels = sorted(set(lab))
        self.G = np.column_stack([np.array([x == g for x in lab], float) for g in labels])
        self.w = w
        self.amax = 100.0 / float(np.max(df["T"] ** 2))
        self.agrid = np.concatenate([[0.0], np.logspace(-4, 2, N_AGRID) / float(np.max(df["T"] ** 2))])

    def E(self, a, tau):
        """a: (R,) -> E (R, n)."""
        a = np.atleast_1d(a)[:, None, None]
        eps = 1.0 / (1.0 + a * (self.T2[None] + tau ** 2 * self.Td2[None]))
        return (self.A[None] * eps).sum(-1) / self.Asum[None]

    def sse(self, E, Y):
        """E (R, n) or (J, n) paired with Y (n, R) column-wise when shapes match; returns SSE and alpha."""
        wy = self.w[:, None] * Y
        num = np.einsum("ig,ri,ir->rg", self.G, E, wy)
        den = np.einsum("ig,ri,i->rg", self.G, E ** 2, self.w)
        with np.errstate(divide="ignore", invalid="ignore"):
            red = np.where(den > 0, num ** 2 / den, 0.0).sum(1)
        return (self.w[:, None] * Y ** 2).sum(0) - red

    def grid_sse(self, tau, Y):
        """SSE on the a grid for every column of Y: (J, R)."""
        Eg = self.E(self.agrid, tau)                       # (J, n)
        wy = self.w[:, None] * Y
        num = np.einsum("ig,ji,ir->jgr", self.G, Eg, wy)
        den = np.einsum("ig,ji,i->jg", self.G, Eg ** 2, self.w)
        with np.errstate(divide="ignore", invalid="ignore"):
            red = np.where(den[:, :, None] > 0, num ** 2 / den[:, :, None], 0.0).sum(1)
        return (self.w[:, None] * Y ** 2).sum(0)[None] - red

    def profile_tau(self, tau, Y, iters=60):
        """Best a per column of Y (protocol 6.3 search): returns sse (R,), a (R,)."""
        S = self.grid_sse(tau, Y)
        R = Y.shape[1]
        j = np.argmin(S, axis=0)
        ag = self.agrid
        lo = np.where(j <= 1, 0.0, np.where(j == N_AGRID, ag[N_AGRID - 1], ag[np.maximum(j - 1, 0)]))
        hi = np.where(j <= 1, ag[2], np.where(j == N_AGRID, ag[N_AGRID], ag[np.minimum(j + 1, N_AGRID)]))
        gr = (np.sqrt(5) - 1) / 2
        x1, x2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
        f = lambda a: np.array([self.sse(self.E(a[r], tau), Y[:, [r]])[0] for r in range(R)])  # noqa: E731
        if R > 1:
            f = lambda a: self._sse_paired(a, tau, Y)  # noqa: E731
        f1, f2 = f(x1), f(x2)
        for _ in range(iters):
            left = f1 < f2
            hi = np.where(left, x2, hi)
            lo = np.where(left, lo, x1)
            x2n = np.where(left, x1, lo + gr * (hi - lo))
            x1n = np.where(left, hi - gr * (hi - lo), x2)
            f2n = np.where(left, f1, np.nan)
            f1n = np.where(left, np.nan, f2)
            need1, need2 = np.isnan(f1n), np.isnan(f2n)
            x1, x2 = x1n, x2n
            if need1.any():
                f1n[need1] = f(x1)[need1]
            if need2.any():
                f2n[need2] = f(x2)[need2]
            f1, f2 = f1n, f2n
        a_ref = np.where(f1 < f2, x1, x2)
        s_ref = np.minimum(f1, f2)
        s0, sT = S[0], S[N_AGRID]
        best_s = np.minimum(np.minimum(s0, s_ref), sT)
        tol = 1e-10 * np.maximum(np.abs(best_s), 1.0)
        # ties: a = 0 first, then the ceiling (a numerical tie with the ceiling counts as saturation), then the interior
        a_best = np.where(s0 <= best_s + tol, 0.0, np.where(sT <= best_s + tol, ag[N_AGRID], a_ref))
        return np.minimum(s0, np.minimum(s_ref, sT)), a_best

    def _sse_paired(self, a, tau, Y):
        E = self.E(a, tau)                                  # (R, n)
        wy = self.w[:, None] * Y
        num = np.einsum("ig,ri,ir->rg", self.G, E, wy)
        den = np.einsum("ig,ri,i->rg", self.G, E ** 2, self.w)
        with np.errstate(divide="ignore", invalid="ignore"):
            red = np.where(den > 0, num ** 2 / den, 0.0).sum(1)
        return (self.w[:, None] * Y ** 2).sum(0) - red

    def profile(self, Y):
        """SSE and a per tau for every column of Y: (7, R), (7, R)."""
        out = [self.profile_tau(t, Y) for t in TAU_GRID]
        return np.array([o[0] for o in out]), np.array([o[1] for o in out])

    def fitted(self, y, a, tau):
        E = self.E(a, tau)[0]
        al = (self.G.T @ (self.w * y * E)) / (self.G.T @ (self.w * E ** 2))
        return (self.G @ al) * E


def secondary3(df, y1, w, nnull=N_CAL, nboot=N_BOOT, ninv=N_CAL, seeds=SEEDS):
    F = Forms(df, w)
    years = df.y.to_numpy()
    S, A = F.profile(y1[:, None])
    S, A = S[:, 0], A[:, 0]
    stat = float(S[0] - S[1:].min())
    jbest = int(np.argmin(S))
    fit0 = F.fitted(y1, A[0], 0.0)
    res0 = y1 - fit0
    Yn = np.column_stack([fit0 + res0 * multipliers(np.random.default_rng(seeds["s3_null"] + r), years, L_BLOCK)
                          for r in range(nnull)])
    Sn, _ = F.profile(Yn)
    null_stat = Sn[0] - Sn[1:].min(0)
    thr = float(np.quantile(null_stat, 0.95, method="higher"))
    a_hat, tau_hat = float(A[jbest]), TAU_GRID[jbest]
    sets = boot_sets(years, nboot, seeds["s3_boot"])
    a_b = []
    for idx in sets:
        Fb = Forms(df.iloc[idx].reset_index(drop=True), w[idx])
        Sb, Ab = Fb.profile(y1[idx][:, None])
        a_b.append(float(Ab[int(np.argmin(Sb[:, 0])), 0]))
    a_int = C5.interval(a_b)
    tau_set = []
    for j, tau in enumerate(TAU_GRID):
        fj = F.fitted(y1, A[j], tau)
        rj = y1 - fj
        Yj = np.column_stack([fj + rj * multipliers(np.random.default_rng(seeds["s3_tau"] + 1000 * j + r), years, L_BLOCK)
                              for r in range(ninv)])
        Sj, _ = F.profile(Yj)
        d = Sj[j] - Sj.min(0)
        c95 = float(np.quantile(d, 0.95, method="higher"))
        if S[j] - S.min() <= c95:
            tau_set.append(tau)
    saturated = a_hat >= F.agrid[N_AGRID] * (1 - 1e-12)
    ident = not (a_hat == 0.0 or a_int[0] <= 0.0 or saturated)
    estimated = ident and tau_set and 0.0 not in tau_set and 5.0 not in tau_set and len(tau_set) < len(TAU_GRID)
    return dict(sse_profile=S.tolist(), a_profile=A.tolist(), stat_delta_sse=stat, threshold_95=thr,
                form2_preferred=bool(stat > thr), a_hat=a_hat, tau_hat_yr=tau_hat, a_boot_interval=a_int,
                saturated=bool(saturated), identifiable=bool(ident), tau_set_yr=tau_set,
                tau_reading=("estimated" if estimated else "not estimated (set reported)"),
                resolution_note=("sub-annual tau values are not resolved by the annual grid"
                                 if any(0 < t_ < 1 for t_ in tau_set) else None))


# ----------------------------------------------------------------------------- analysis

def calibrate(df, Y, w, seeds, kind="cycle", L=L_BLOCK):
    z, _, _ = zscore(df)
    mods = [Model(df, z, w, kind), Model(df, z, w, kind)]
    pr = [mods[j].m0(Y[j]) for j in (0, 1)]
    preds, ress = [p[0] for p in pr], [p[1] for p in pr]
    cal = g1_replicates(df, mods, preds, ress, seeds[0], N_CAL, L)
    th = thresholds(cal)
    out = dict(thresholds=th)
    if th["failed"]:
        out["calibrated"] = False
        return out, mods, preds, ress
    ver = g1_replicates(df, mods, preds, ress, seeds[1], N_VER, L)
    cv = count_verdicts(ver, th)
    out.update(verification=cv, directional=cv["lower"] + cv["higher"],
               calibrated=cv["lower"] + cv["higher"] <= FP_MAX)
    return out, mods, preds, ress


def observed(mods, Y, th):
    g1, g2 = mods[0].gamma(Y[0]), mods[1].gamma(Y[1])
    return dict(gamma1=g1, gamma2=g2, verdict=None if th.get("failed") else verdict(g1, g2, th))


def analyse(df, Y, frame, mins, comp, fac_meta, equal_sets=None):
    """Everything of the protocol for one response Y = (y1, y2); simulated figures first, observed last."""
    res = {}
    w = wts(df)
    z, zm, zsd = zscore(df)
    years = df.y.to_numpy()
    prim, mods, preds, ress = calibrate(df, Y, w, (SEEDS["g1_cal"], SEEDS["g1_ver"]))
    th = prim["thresholds"]
    res["primary_g1"] = prim
    sets = boot_sets(years, N_BOOT, SEEDS["boot"])
    bs = boot_stats(df, z, w, Y, sets)
    ybar1 = float((w / w.sum()) @ Y[0])
    positive = bs["reliable"] and bs["mean1"][0] is not None and bs["mean1"][0] > 0
    ybar2 = float((w / w.sum()) @ Y[1])
    # G2 null and power
    g = g2_setup(df, frame, mins, comp, mods[0], preds[0], fac_meta, w)
    mag = (df.era == "magnetograph").to_numpy()
    sigma_sol = float(1.4826 * np.median(np.abs(ress[0][mag] - np.median(ress[0][mag])))
                      * np.median(df.Abar[mag] / 100.0) / np.sqrt(2))
    groups_unc = sorted({gr for h in "NS" for gr in g.groups[h].values() if gr is not None})
    g2v = g2_replicates(g, None, SEEDS["g2_ver"], N_VER, sigma_sol, fac_meta, groups_unc, mods)
    res["g2_verification"] = None if th["failed"] else count_verdicts(g2v, th)
    calibrated = (not th["failed"]) and prim.get("calibrated", False) and \
        (res["g2_verification"]["lower"] + res["g2_verification"]["higher"] <= FP_MAX)
    res["calibrated"] = bool(calibrated)
    k3 = g2_replicates(g, None, SEEDS["k3"], N_VER, sigma_sol, fac_meta, groups_unc, mods)
    res["K3_g2_null_gamma"] = dict(mean=k3.mean(0).tolist(), q025=np.quantile(k3, 0.025, axis=0).tolist(),
                                   q975=np.quantile(k3, 0.975, axis=0).tolist())
    res["g2"] = dict(kappa={f"{c}{h}": v for (c, h), v in g.kappa.items()}, sigma_sol=sigma_sol,
                     scale_groups=[list(x) for x in groups_unc])
    power = dict(ybar1=ybar1, mean1_interval=bs["mean1"], ybar2=ybar2, mean2_interval=bs["mean2"],
                 evaluable=bool(positive))
    if positive and not th["failed"]:
        slope = GAMMA_MAIN * ybar1
        p20 = g1_replicates(df, mods, preds, ress, SEEDS["g1_pow20"], N_VER, slope=slope, zc=z)
        k = count_verdicts(p20, th)["lower"]
        power["g1_minus20"] = dict(lower=k, n=N_VER, wilson=C5.wilson(k, N_VER))
        for i, gs in enumerate(GAMMA_DESC):
            p = g1_replicates(df, mods, preds, ress, SEEDS["g1_pow_desc"] + 400 * i, 400, slope=gs * ybar1, zc=z)
            kk = count_verdicts(p, th)
            power[f"g1_{int(round(gs * 100))}"] = dict(counts=kk, n=400, wilson_lower=C5.wilson(kk["lower"], 400))
        P1 = g2_power_trajectory(g, zm, zsd)
        V0 = g.yields(g.epoch_values(g.P0))
        V1 = g.yields(g.epoch_values(P1))
        D = mods[0].gamma(V1[0])
        reach = D > 1e-9 * abs(ybar1)
        gp = -0.20 * ybar1 / D if reach else None
        worst = None
        if reach:
            for h in "NS":
                tr = g.tr[h]
                m = tr["cr"] <= g.last_cr[h]
                f_ = 1 + gp * tr["z"][m]
                i = int(np.argmin(f_))
                if worst is None or f_[i] < worst[0]:
                    worst = (float(f_[i]), h, int(tr["cr"][m][i]))
            reach = worst[0] >= 0
        power["g2_tuning"] = dict(D=float(D), g=gp, reachable=bool(reach), min_source_factor=worst,
                                  gamma1_noise_free_null=float(mods[0].gamma(V0[0])),
                                  gamma2_induced=None if gp is None else float(mods[1].gamma(V1[1]) * gp))
        if reach:
            p2 = g2_replicates(g, P1, SEEDS["g2_pow20"], N_VER, sigma_sol, fac_meta, groups_unc, mods, g_power=gp)
            k2 = count_verdicts(p2, th)["lower"]
            power["g2_minus20"] = dict(lower=k2, n=N_VER, wilson=C5.wilson(k2, N_VER))
        lo1 = power["g1_minus20"]["wilson"][0]
        lo2 = power["g2_minus20"]["wilson"][0] if reach else None
        power["adequate"] = bool(lo1 >= POWER_MIN and (lo2 is None or lo2 >= POWER_MIN))
        power["adequacy_basis"] = "G1 and G2" if reach else "G1 only (G2 target unreachable)"
    res["power"] = power
    # sensitivity of G2 to finite decay
    gd = g2_setup(df, frame, mins, comp, mods[0], preds[0], fac_meta, w, tau_d=TAU_D_SENS_DAYS)
    gdv = g2_replicates(gd, None, SEEDS["g2_taud"], N_VER, sigma_sol, fac_meta, groups_unc, mods)
    res["sens_g2_tau_d_10yr"] = None if th["failed"] else count_verdicts(gdv, th)
    # observed (written last)
    obs = observed(mods, Y, th)
    obs.update(boot=bs, gamma1_rel=obs["gamma1"] / ybar1 if ybar1 else None, zscale=dict(mean=zm, sd=zsd))
    res["observed"] = obs
    res["reading"] = reading(res)
    return res


def reading(res):
    if not res["calibrated"]:
        return "non decidibile per mancata calibrazione"
    v = res["observed"]["verdict"]
    if v == "lower":
        return "resa minore associata a |Tdot|"
    if v == "higher":
        return "resa maggiore associata a |Tdot|"
    p = res["power"]
    if p.get("evaluable") and p.get("adequate"):
        return "indeciso: nessuna associazione al livello rilevabile"
    return "indeciso: non decidibile per potenza"


def controls_and_secondaries(df, Y, frame, mins, comp, polar_k4_df, Y_k4):
    out = {}
    w = wts(df)
    z, _, _ = zscore(df)
    rise = (df.rate_signed > 0).to_numpy(float)
    for j, name in ((0, "gamma1"), (1, "gamma2")):
        M, _ = C5.wls_map(design(df, z, extra=rise), w)
        out.setdefault("K1_phase", {})[name] = float(M[-1] @ Y[j])
    # K2 multiplicative scale per cycle x hemisphere x instrument segment
    seg = list(zip(df.cycle, df.hemisphere, df.instrument))
    k2 = {}
    for j, name in ((0, "gamma1"), (1, "gamma2")):
        y = Y[j].copy()
        keep = np.ones(len(df), bool)
        dropped = 0
        for s_ in set(seg):
            m = np.array([x == s_ for x in seg])
            mu = (w[m] @ y[m]) / w[m].sum()
            if m.sum() < 4 or mu <= 0:
                keep &= ~m
                dropped += 1
            else:
                y[m] = y[m] / mu
        d = df[keep]
        labs = [x for x, k in zip(seg, keep) if k]
        if not labs:
            k2[name] = None
            k2[f"{name}_segments_dropped"] = dropped
            continue
        L_ = sorted(set(labs))
        X = np.column_stack([np.array([x == l_ for x in labs], float) for l_ in L_] +
                            [d["T"].to_numpy(), d["T"].to_numpy() ** 2, z[keep]])
        if keep.sum() == 0 or not full_rank(X, w[keep], n_slopes=3):
            k2[name] = None                                   # invalid after the exclusions (reported, run continues)
        else:
            M, _ = C5.wls_map(X, w[keep])
            k2[name] = float(M[-1] @ y[keep])
        k2[f"{name}_segments_dropped"] = dropped
    out["K2_scale"] = k2
    if polar_k4_df is not None:
        zk, _, _ = zscore(polar_k4_df)
        wk = wts(polar_k4_df)
        out["K4"] = dict(n_cells=len(polar_k4_df), **{n: float(C5.wls_map(design(polar_k4_df, zk), wk)[0][-1] @ Y_k4[j])
                                                     for j, n in ((0, "gamma1"), (1, "gamma2"))})
    # secondary 1: eras
    for era, sd in (("faculae", SEEDS["era_fac"]), ("magnetograph", SEEDS["era_mag"])):
        m = (df.era == era).to_numpy()
        d = df[m].reset_index(drop=True)
        cal, mods, _, _ = calibrate(d, (Y[0][m], Y[1][m]), wts(d), sd)
        cal["observed"] = observed(mods, (Y[0][m], Y[1][m]), cal["thresholds"])
        cal["n_cells"] = int(m.sum())
        out[f"S1_{era}"] = cal
    # secondary 2: between cycles
    cal, mods, _, _ = calibrate(df, Y, w, SEEDS["between"], kind="instrument")
    cal["observed"] = observed(mods, Y, cal["thresholds"])
    out["S2_between_cycles"] = cal
    # sensitivity: L = 2, 5; equal weights
    for name, L, sd in (("L2", 2, SEEDS["L2"]), ("L5", 5, SEEDS["L5"])):
        cal, mods, _, _ = calibrate(df, Y, w, sd, L=L)
        cal["observed"] = observed(mods, Y, cal["thresholds"])
        out[f"sens_{name}"] = cal
    cal, mods, _, _ = calibrate(df, Y, np.ones(len(df)), SEEDS["equal"])
    cal["observed"] = observed(mods, Y, cal["thresholds"])
    out["sens_equal_weights"] = cal
    return out


# ----------------------------------------------------------------------------- setup, audit, commands

def setup(with_values=True):
    frame = area_frame()
    mins = minima(frame)
    knots, fac_meta = facular_knots()
    comp = composite_table()
    if not with_values:
        comp = comp.assign(a=np.where(np.isfinite(comp.a), 0.0, np.nan))   # masks only: no observed polar value
    return frame, mins, knots, fac_meta, comp



def audit(df, counts, med, mins, knots):
    z, zm, zsd = zscore(df)
    w = wts(df)
    X = design(df, z)
    keep = np.abs(X).sum(0) > 0
    Xw = X[:, keep] * np.sqrt(w)[:, None]
    Hd = Xw @ np.linalg.pinv(Xw)
    ov = []
    for (c, h), g in df.groupby(["cycle", "hemisphere"]):
        q = (3 * (g.abs_rate.rank(method="first") - 1) // len(g)).astype(int)   # rank terciles, every group
        ov.append(dict(cycle=int(c), h=h, n=len(g),
                       T_range_by_rate_tercile=[[float(g["T"][q == k].min()), float(g["T"][q == k].max())]
                                                if (q == k).any() else None for k in range(3)]))
    missing = {h: sorted(set(range(Y_FIRST, 1967 + 2)) - set(knots[h].year)) for h in "NS"}
    return dict(n_cells=len(df), per_hemisphere=df.hemisphere.value_counts().to_dict(),
                per_cycle={f"{c}{h}": int(n) for (c, h), n in df.groupby(["cycle", "hemisphere"]).size().items()},
                per_era=df.era.value_counts().to_dict(), per_instrument=df.instrument.value_counts().to_dict(),
                counts_by_cut=counts, area_median_uHem=med, minima=mins,
                rank=int(np.linalg.matrix_rank(Xw)), n_columns=int(keep.sum()), condition=float(np.linalg.cond(Xw)),
                leverage_max=float(np.diag(Hd).max()), abs_rate_mean_sd=[zm, zsd], overlap_T_by_rate_tercile=ov,
                facular_epochs_missing=missing, year_2016=df[df.y == 2016][["hemisphere", "n_support"]].to_dict("records"))


def inputs():
    return [PROTOCOL, Path(__file__), Path(C5.__file__), Path(H.__file__), Path(H.EB.__file__), Path(H.E.__file__), H1F, POLF,
            COMPF, F2C, FACF["N"], FACF["S"], H.AREAS]


def seed_list():
    out = []
    for k, v in SEEDS.items():
        out.extend(v if isinstance(v, tuple) else [v])
    return out


def selftest():
    ok = True
    # seeds disjoint blocks within the reserved range
    starts = sorted(seed_list())
    assert starts[0] >= 39_000_000 and starts[-1] + 6 * 1000 + 999 <= 39_099_999
    # thresholds rule on synthetic nulls
    rng = np.random.default_rng(1)
    cal = rng.standard_normal((1000, 2))
    th = thresholds(cal)
    assert not th["failed"] and th["joint_cal"] <= JOINT_MAX
    # areas coincide with H6 from CR 1895, SG from 1898
    frame = area_frame()
    h6, _ = H.area_by_cr()
    m = frame.merge(h6, on=["cr", "hemisphere"], suffixes=("", "_h6"))
    assert len(m) == len(h6) and np.allclose(m.A, m.A_h6, equal_nan=True) and (m.status == m.status_h6).all()
    f6, _, _ = H.area_series()
    m = frame.merge(f6[["cr", "hemisphere", "T", "Tdot_per_day"]], on=["cr", "hemisphere"], suffixes=("", "_h6"))
    m = m[m.cr >= 1898]
    assert np.allclose(m["T"], m["T_h6"], equal_nan=True) and np.allclose(m.Tdot_per_day, m.Tdot_per_day_h6, equal_nan=True)
    print("areas and SG coincide with H6 (A from CR 1895, T/Tdot from CR 1898)")
    # facular knots reproduce the H1 series (np.interp, constant beyond the last node)
    knots, _ = facular_knots()
    h1 = pd.read_csv(H1F, usecols=["cr", "a_N_1e22Mx", "a_N_source", "a_S_1e22Mx", "a_S_source"])
    t0 = max(knots["N"].t.min(), knots["S"].t.min())
    for h in "NS":
        g = h1[h1[f"a_{h}_source"] == "faculae_annual"]
        tp = year_of_cr(g.cr)
        sel = tp >= t0
        a = np.interp(tp[sel], knots[h].t, knots[h].a)
        ref = g[f"a_{h}_1e22Mx"].to_numpy()[sel]
        rel = np.abs(a - ref) / np.maximum(np.abs(ref), 1e-12)
        if not (rel <= 1e-6).all():
            ok = False
            print(f"facular mismatch {h}: max rel {rel.max():.2e}")
    print("facular knots reproduce H1 (relative <= 1e-6)" if ok else "FACULAR CHECK FAILED")
    # G2 linearity in g
    mins = minima(frame)
    print("minima N:", np.round(mins["N"]["t"], 2).tolist(), "cycles", mins["N"]["cycle"])
    print("minima S:", np.round(mins["S"]["t"], 2).tolist(), "cycles", mins["S"]["cycle"])
    assert ok
    print("selftest OK")


def design_cmd(out=None):
    frame, mins, knots, fac_meta, comp = setup(with_values=False)
    df, counts, med = build_cells(frame, mins, Polar(knots, comp, with_values=False))
    a = audit(df, counts, med, mins, knots)
    txt = json.dumps(a, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x), ensure_ascii=False)
    print(txt)
    if out:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "DESIGN_AUDIT_C_LONG.json").write_text(txt + "\n")


def synthetic_values(df, frame, mins, comp, seed):
    """Dry: a synthetic polar response (G2 trajectory with kappa 0.3, shared per-epoch noise 0.3) replaces the epoch values."""
    g = G2(df, frame, mins)
    P = g.trajectories({c: 0.3 for c in g.cols})
    # one draw per hemisphere-epoch key, identical in every variant (K4, area cuts)
    noise = {k: 0.3 * np.random.default_rng([seed, "NS".index(k[0]), int(round(k[1] * 10000))]).standard_normal()
             for E in df.epochs for k in (e["key"] for e in E)}
    V = g.epoch_values(P) + np.array([[noise[e["key"]] for e in E] for E in df.epochs])
    return g.yields(V)


def everything(frame, mins, knots, fac_meta, comp, synthetic):
    """The whole protocol; synthetic=True: every response (primary, K4, area cuts) is synthetic and no observed polar
    value is ever read (polar masks only)."""
    def cells(k4=False, cut=AREA_CUT):
        return build_cells(frame, mins, Polar(knots, comp, k4=k4, with_values=not synthetic), area_cut=cut, k4=k4)

    def resp(d):
        return synthetic_values(d, frame, mins, comp, DRY_SEED) if synthetic else attach_yields(d)

    df, counts, med = cells()
    df4, _, _ = cells(k4=True)
    Y, Y4 = resp(df), resp(df4)
    res = dict(audit=audit(df, counts, med, mins, knots), primary=analyse(df, Y, frame, mins, comp, fac_meta))
    res["controls"] = controls_and_secondaries(df, Y, frame, mins, comp, df4, Y4)
    res["secondary3"] = secondary3(df, Y[0], wts(df))
    for name, cut, sd in (("cut10", 0.10, SEEDS["cut10"]), ("cut30", 0.30, SEEDS["cut30"])):
        d, _, _ = cells(cut=cut)
        Yd = resp(d)
        cal, mods, _, _ = calibrate(d, Yd, wts(d), sd)
        cal["observed"] = observed(mods, Yd, cal["thresholds"])
        cal["n_cells"] = len(d)
        res["controls"][f"sens_{name}"] = cal
    w = wts(df)
    res["sign_audit_mean_yield_lag1"] = {f"{c}{h}": float((w[m] / w[m].sum()) @ Y[0][m])
                                         for (c, h), m in ((k, ((df.cycle == k[0]) & (df.hemisphere == k[1])).to_numpy())
                                                           for k in sorted(set(zip(df.cycle, df.hemisphere))))}
    cells_out = df.drop(columns=["epochs", "sup_A", "sup_T", "sup_Td", "sup_cr"]).assign(yp1=Y[0], yp2=Y[1])
    return res, cells_out


def dumps(x):
    return json.dumps(x, indent=1, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v), ensure_ascii=False)


def dry(out):
    frame, mins, knots, fac_meta, comp = setup(with_values=False)
    res, cells = everything(frame, mins, knots, fac_meta, comp, synthetic=True)
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "DRY_C_LONG.json").write_text(dumps(res) + "\n")
    p = res["primary"]
    print(dumps(dict(reading=p["reading"], g1=p["primary_g1"], g2=p["g2_verification"], power=p["power"],
                     s3={k: res["secondary3"][k] for k in ("form2_preferred", "tau_set_yr", "tau_reading", "identifiable")},
                     K4=res["controls"].get("K4"), cut10=res["controls"]["sens_cut10"].get("calibrated"),
                     cut30=res["controls"]["sens_cut30"].get("calibrated"))))



def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("freeze requires the final protocol and an approval")
    OUT.mkdir(parents=True, exist_ok=True)
    frame, mins, knots, fac_meta, comp = setup(with_values=False)
    df, counts, med = build_cells(frame, mins, Polar(knots, comp, with_values=False))
    aud = OUT / "DESIGN_AUDIT_C_LONG.json"
    with aud.open("x") as fh:
        fh.write(dumps(audit(df, counts, med, mins, knots)) + "\n")
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_C_LONG", approval=approval, seeds=SEEDS, seed_range=[39_000_000, 39_099_999],
                       sha256={str(p): sha(p) for p in inputs()}, design_audit_sha256=sha(aud)), fh, indent=1,
                  ensure_ascii=False)
        fh.write("\n")


def run():
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_C_LONG" or r.get("sha256") != {str(p): sha(p) for p in inputs()} \
            or r.get("design_audit_sha256") != sha(OUT / "DESIGN_AUDIT_C_LONG.json"):
        raise SystemExit("refused: receipt or fingerprints differ")
    with (OUT / "RUN_STARTED").open("x") as fh:
        fh.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    frame, mins, knots, fac_meta, comp = setup()
    res, cells = everything(frame, mins, knots, fac_meta, comp, synthetic=False)
    cells.to_csv(OUT / "CELLS_C_LONG.csv", index=False)
    (OUT / "C_LONG.json").write_text(dumps(res) + "\n")
    with (OUT / "RUN_RECEIPT_C_LONG.json").open("x") as fh:
        json.dump(dict(freeze_receipt_sha256=sha(RECEIPT),
                       products={p: sha(OUT / p) for p in ("C_LONG.json", "CELLS_C_LONG.csv")}), fh, indent=1)
    p = res["primary"]
    print(dumps(dict(reading=p["reading"], observed={k: p["observed"][k] for k in ("gamma1", "gamma2", "verdict")})))



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "design", "dry", "freeze", "run"])
    ap.add_argument("--out")
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "design":
        design_cmd(a.out)
    elif a.cmd == "dry":
        dry(a.out or "/tmp/C_LONG_DRY")
    elif a.cmd == "freeze":
        freeze(a.approval)
    else:
        run()


if __name__ == "__main__":
    main()
