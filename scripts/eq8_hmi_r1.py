"""Equation 8, R1 (regions) and C2 (cells): runner for docs/PROTOCOL_EQ8_HMI_R1_C2_DRAFT.md (rev. 2).

Modes:
  selftest   synthetic checks only (no catalogue response is read)
  timing     cost of one full procedure on simulated responses (predictors only)
  power      calibration, false positives, power, tau recovery and margins (predictors only)
  observed   the single observational fit; refuses to run without the frozen receipt

The power and timing modes read only keys, latitude, flux, separation, cycle and record times.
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
from scipy.optimize import minimize, minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eq8_hmi_r1_prechecks import CATALOG, CR_EPOCH_JD, CR_SYNODIC, MASKED, series, sg  # noqa: E402

PROTOCOL = "docs/PROTOCOL_EQ8_HMI_R1_C2_DRAFT.md"
COMMON = "results/EQ8_HMI/R1_PRECHECKS/COMMON_SAMPLE.csv"
OUT = Path("results/EQ8_HMI/R1")
KEY_COLUMNS = ["HARPNUM", "T_REC", "phi_mx", "d_cm", "lat_mean_deg", "cycle", "cr", "hemisphere", "family_id"]
RESPONSE_COLUMNS = ["source_flux_mx_cm", "tilt_deg", "hale_sign", "joy_residual_deg"]

W = 7
WINDOWS = (3, 5, 7, 11, 15)
LAGS = tuple(range(7))
KAPPAS = (1, 2, 3, 5, 8)
TAU_GRID = (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000)  # rev. 3: sqrt scale doubles tau
MARGINS = (0.05, 0.10, 0.20, 0.30)
# Scale of T (rev. 3, faithful to the April note): the note's T = +-sqrt(SSN) is proportional to B_phi, and SSN measures
# emerged flux (~ B_phi^2). The HMI counterpart of that flux measure is T_syn (mean |Br| >= 50 G in 0-40 deg), so the
# note's T is sqrt(T_syn) (primary, "sqrt"); T_syn itself is a declared descriptive sensitivity ("direct"). SSN is not used.
# The transform is applied when the predictors are built, so simulated errors are added on the physical scale (G) first.
SCALES = {"sqrt": (float(np.sqrt(10.0)), 0.01), "direct": (10.0, 0.05)}  # fixed (T_SCALE, RATE_SCALE), no centring
SCALE = os.environ.get("EQ8_SCALE", "sqrt")
T_SCALE, RATE_SCALE = SCALES[SCALE]


def set_scale(name):
    global SCALE, T_SCALE, RATE_SCALE
    SCALE = name
    T_SCALE, RATE_SCALE = SCALES[name]
    os.environ["EQ8_SCALE"] = name


def transform(s):
    """Physical T_syn series (G) -> analysis scale; sqrt of the non-negative part (NaN kept)."""
    return np.sqrt(s.clip(lower=0)) if SCALE == "sqrt" else s
A_MAX, BORDER, TIE = 100.0, 1e-8, 1e-8
BLOCK_ORIGIN, BLOCK = 2100, 12
CYCLE_START_CR = {24: 2078, 25: 2223}  # 24: Dec 2008 (outside HMI); 25: minimum of the masked HMI series
SEED_R1, SEED_C2 = 37_300_000, 37_350_000

# literature generator values (docs/LITERATURE_FULLTEXT_QUENCHING_20261202.md, _BL_SOURCE_20261202.md)
JOY_GAMMA0 = 30.0       # deg; 32.1 (Stenflo & Kosovichev 2012), 30.8 (Jha et al. 2020, HMI), 28.6 (Nogueira et al. 2026)
ANTI_HALE = 0.085       # McClintock 2014 via review; range 4-10 %
SIGMA_TILT = (25.57, -3.75)  # deg, Nogueira et al. 2026: sigma = 25.57 - 3.75 log10(Phi / 1e21 Mx)
SIGMA_FLOOR = 10.0
ETA = {"low": (0.5, 0.25), "high": (1.6, 0.5)}  # G per CR, AR(1); R1 preliminary checks


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- predictors

def interp_at(s, x):
    """Linear interpolation between CR centres (n + 0.5); exact CR value at a centre.

    Same values as the preliminary checks for regions; at a centre (cells) the next CR is not needed.
    """
    n0 = np.floor(x - 0.5).astype(int)
    f = x - 0.5 - n0
    a = s.reindex(n0).to_numpy()
    b = s.reindex(n0 + 1).to_numpy()
    return np.where(f == 0, a, (1 - f) * a + f * b)


def memory(raw, kappa):
    """Causal exponential mean of raw T, truncated at 3 kappa, renormalised; NaN if < 2/3 of the weight."""
    v = raw.to_numpy()
    k = np.arange(3 * kappa + 1)
    wk = np.exp(-k / kappa)
    out = np.full(len(v), np.nan)
    for n in range(len(v)):
        idx = n - k
        ok = idx >= 0
        vals = np.where(ok, v[np.clip(idx, 0, None)], np.nan)
        good = np.isfinite(vals)
        if wk[good].sum() >= 2 / 3 * wk.sum():
            out[n] = np.sum(wk[good] * vals[good]) / wk[good].sum()
    return pd.Series(out, index=raw.index)


def predictor_table(raw_by_h, hemisphere, x):
    """Level (SG 7), lags, rates for every window, memory means, at fractional CR positions x."""
    cols = {}
    n = len(x)
    for h in ("N", "S"):
        raw = transform(raw_by_h[h])
        m = hemisphere == h
        T7 = sg(raw, W, 0)
        for lag in LAGS:
            cols.setdefault(f"T{lag}", np.full(n, np.nan))[m] = interp_at(T7, x[m] - lag)
        for w in WINDOWS:
            cols.setdefault(f"R{w}", np.full(n, np.nan))[m] = interp_at(sg(raw, w, 1), x[m])
        for kappa in KAPPAS:
            cols.setdefault(f"M{kappa}", np.full(n, np.nan))[m] = interp_at(memory(raw, kappa), x[m])
    return pd.DataFrame(cols)


def fractional_cr(t_rec):
    t = pd.to_datetime(pd.Series(t_rec).str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
    return ((t.map(pd.Timestamp.to_julian_date) - CR_EPOCH_JD) / CR_SYNODIC).to_numpy()


def load_design(proxy="masked"):
    """Common sample keys and covariates (no response column)."""
    cat = pd.read_csv(CATALOG, usecols=KEY_COLUMNS)
    common = pd.read_csv(COMMON)
    assert (common.HARPNUM.to_numpy() == cat.HARPNUM.to_numpy()).all()
    cat["age_days"] = common.age_days
    cat["x"] = fractional_cr(cat.T_REC)
    act = pd.read_csv(MASKED)
    act = act[act.status == "ok"]
    method = {"masked": "source_mask", "integral": "unmasked"}[proxy]
    raw = series(act[act.method == method], "raw_activity_g")
    pred = predictor_table(raw, cat.hemisphere.to_numpy(), cat.x.to_numpy())
    keep = pred.notna().all(axis=1).to_numpy() & common[f"common_{proxy}"].to_numpy()
    return cat[keep].reset_index(drop=True), raw, keep


# ----------------------------------------------------------------------------- levels

class Level:
    """One analysis level: response rows, weights, composition, CR blocks and predictor positions."""

    def __init__(self, kind, regions, raw):
        self.kind = kind
        self.regions = regions
        if kind == "R1":
            self.rows = regions
            self.x = regions.x.to_numpy()
            self.w = (regions.phi_mx / regions.phi_mx.mean()).to_numpy()
            lat = regions.lat_mean_deg.abs().to_numpy()
            logphi = np.log(regions.phi_mx.to_numpy())
            age = regions.age_days.to_numpy()
            self.member = np.arange(len(regions))
        else:
            key = regions.cr.astype(str) + regions.hemisphere
            counts = key.map(key.value_counts())
            reg = regions[counts.to_numpy() >= 3]
            self.reg_index = reg.index.to_numpy()
            g = reg.assign(wl=reg.phi_mx * reg.lat_mean_deg.abs()).groupby(["cr", "hemisphere"], sort=True)
            cells = g.agg(phi=("phi_mx", "sum"), wl=("wl", "sum"), n=("phi_mx", "size"), mphi=("phi_mx", "mean"),
                          age=("age_days", "mean"), cycle=("cycle", "first")).reset_index()
            self.rows = cells
            self.x = cells.cr.to_numpy() + 0.5
            self.w = np.ones(len(cells))
            lat = (cells.wl / cells.phi).to_numpy()
            logphi = np.log(cells.mphi.to_numpy())
            age = cells.age.to_numpy()
            ckey = cells.cr.astype(str) + cells.hemisphere
            self.member = pd.Index(ckey).get_indexer(reg.cr.astype(str) + reg.hemisphere)
        r = self.rows
        groups = np.column_stack([(r.cycle == c) & (r.hemisphere == h) for c in (24, 25) for h in ("N", "S")]).astype(float)
        joy = np.column_stack([(lat - 15) * (r.cycle == c) for c in (24, 25)])
        self.C = np.column_stack([groups, joy, logphi, age])
        self.Ctotal = np.column_stack([groups, logphi, age])
        self.cr = r.cr.to_numpy()
        self.hemisphere = r.hemisphere.to_numpy()
        self.cycle = r.cycle.to_numpy()
        self.block = (self.cr - BLOCK_ORIGIN) // BLOCK
        self.sw = np.sqrt(self.w)

    def predictors(self, raw):
        return predictor_table(raw, self.hemisphere, self.x)

    def aggregate(self, e_regions):
        """Response at this level from region values (flux-weighted cell mean for C2)."""
        if self.kind == "R1":
            return e_regions
        reg = self.regions.loc[self.reg_index]
        num = np.bincount(self.member, weights=reg.phi_mx.to_numpy() * e_regions[self.reg_index], minlength=len(self.rows))
        return num / self.rows.phi.to_numpy()


# ----------------------------------------------------------------------------- fitting

def sse_for(D, y, lv, mask, C=None):
    """Weighted SSE of y ~ (C beta) / D with beta profiled; returns sse, beta."""
    C = lv.C if C is None else C
    Z = C[mask] / D[mask, None] * lv.sw[mask, None]
    beta, *_ = np.linalg.lstsq(Z, y[mask] * lv.sw[mask], rcond=None)
    r = y[mask] * lv.sw[mask] - Z @ beta
    return float(r @ r), beta


def fit_denominator(U, y, lv, mask, C=None):
    """D = 1 + U @ c with 0 <= c <= A_MAX; returns (sse, c, beta)."""
    k = U.shape[1]
    if k == 0:
        s, b = sse_for(np.ones(len(y)), y, lv, mask, C)
        return s, np.zeros(0), b

    def f(c):
        return sse_for(1 + U @ c, y, lv, mask, C)[0]

    if k == 1:
        grid = np.concatenate([[0.0], np.logspace(-3, np.log10(A_MAX), 16)])
        vals = [f(np.array([g])) for g in grid]
        i = int(np.argmin(vals))
        lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
        best = (vals[i], grid[i])
        if hi > lo:
            r = minimize_scalar(lambda a: f(np.array([a])), bounds=(lo, hi), method="bounded",
                                options=dict(xatol=1e-6))
            if r.fun < best[0]:
                best = (float(r.fun), float(r.x))
        c = np.array([best[1]])
    else:
        starts = [np.zeros(k), np.full(k, 0.1), np.full(k, 1.0)]
        for j in range(k):
            e = np.zeros(k)
            e[j] = 1.0
            starts.append(e)
        res = [minimize(f, s0, method="L-BFGS-B", bounds=[(0, A_MAX)] * k) for s0 in starts]
        c = min(res, key=lambda r: r.fun).x
    s, b = sse_for(1 + U @ c, y, lv, mask, C)
    return s, c, b


def u_columns(P):
    """Scaled squared predictors used by the denominators."""
    t2 = {lag: (P[f"T{lag}"].to_numpy() / T_SCALE) ** 2 for lag in LAGS}
    rate = P[f"R{W}"].to_numpy()
    return t2, rate


def tau_u(t2, rate, tau):
    """u = (T/10)^2 + (tau dT/dt / 10)^2, so that D = 1 + a u is form (2) with tau in days."""
    return t2 + (tau * rate / T_SCALE) ** 2


def fit_models(y, lv, P, mask, C=None):
    """All models on rows `mask`. Returns dict of (sse, params, predictor function)."""
    t2, rate = u_columns(P)
    m = {}
    m["M0"] = (*fit_denominator(np.zeros((len(y), 0)), y, lv, mask, C), {})
    m["M1"] = (*fit_denominator(t2[0][:, None], y, lv, mask, C), {})
    prof = []
    for tau in TAU_GRID:
        prof.append((tau, *fit_denominator(tau_u(t2[0], rate, tau)[:, None], y, lv, mask, C)))
    best = min(prof, key=lambda p: (p[1] * (1 - TIE), p[0]))
    best = min([p for p in prof if p[1] <= best[1] * (1 + TIE)], key=lambda p: p[0])
    m["M2"] = (best[1], best[2], best[3], {"tau": best[0], "profile": [(p[0], p[1], float(p[2][0])) for p in prof]})
    rs = (rate / RATE_SCALE) ** 2
    m["M2b"] = (*fit_denominator(np.column_stack([t2[0], rs]), y, lv, mask, C), {})
    m["Mchi"] = (*fit_denominator(rs[:, None], y, lv, mask, C), {})  # note prediction 1: rate only
    lag_fits = [(lag, *fit_denominator(t2[lag][:, None], y, lv, mask, C)) for lag in LAGS]
    lb = min(lag_fits, key=lambda p: (p[1], p[0]))
    m["M3"] = (lb[1], lb[2], lb[3], {"lag": lb[0]})
    up, dn = np.where(rate > 0, rs, 0.0), np.where(rate < 0, rs, 0.0)
    m["M4"] = (*fit_denominator(np.column_stack([t2[0], up, dn]), y, lv, mask, C), {})
    mem = [(k, *fit_denominator(((P[f"M{k}"].to_numpy() / T_SCALE) ** 2)[:, None], y, lv, mask, C)) for k in KAPPAS]
    mb = min(mem, key=lambda p: (p[1], p[0]))
    m["M5"] = (mb[1], mb[2], mb[3], {"kappa": mb[0]})
    return m


def denominator(name, params, extra, P):
    t2, rate = u_columns(P)
    rs = (rate / RATE_SCALE) ** 2
    if name == "M0":
        return np.ones(len(rate))
    if name == "Mchi":
        return 1 + params[0] * rs
    if name == "M1":
        return 1 + params[0] * t2[0]
    if name == "M2":
        return 1 + params[0] * tau_u(t2[0], rate, extra["tau"])
    if name == "M2b":
        return 1 + params[0] * t2[0] + params[1] * rs
    if name == "M3":
        return 1 + params[0] * t2[extra["lag"]]
    if name == "M4":
        return 1 + params[0] * t2[0] + params[1] * np.where(rate > 0, rs, 0) + params[2] * np.where(rate < 0, rs, 0)
    if name == "M5":
        return 1 + params[0] * (P[f"M{extra['kappa']}"].to_numpy() / T_SCALE) ** 2
    raise KeyError(name)


def signed_columns(lv, P):
    """Note Eq. 15-17 with HMI only: T_s = s T, rate_s = s dT/dt, s = +1 cycle 24, -1 cycle 25 (Hale cycle of the row;
    no minimum subtracted, Codex 14/12). The rate is the derivative of the unsigned hemispheric series, so its sign is fixed
    within a cycle; during the overlap rows of the two cycles in the same CR carry opposite signs. Fixed scales."""
    T0 = P["T0"].to_numpy()
    s = np.where(lv.cycle == 24, 1.0, -1.0)
    Ts = s * T0 / T_SCALE
    Rs = s * P[f"R{W}"].to_numpy() / RATE_SCALE
    return Ts, Rs


def eq_design(lv, P, C=None):
    """Note test 1: Eq. 18 = composition + T + T^2; Eq. 19 = Eq. 18 + chi + chi^2 + T chi (chi = tau dT/dt; tau only
    rescales the linear coefficients, so the rate columns are used directly)."""
    C = lv.C if C is None else C
    Ts, Rs = signed_columns(lv, P)
    e18 = np.column_stack([C, Ts, Ts ** 2])
    e19 = np.column_stack([e18, Rs, Rs ** 2, Ts * Rs])
    return {"E18": e18, "E19": e19}


def heldout(y, lv, P, C=None):
    """Out-of-block SSE per block and model (both hemispheres held out, guard max(3, (W-1)/2))."""
    C = lv.C if C is None else C
    guard = max(3, (W - 1) // 2)
    names = ("M0", "M1", "M2", "M2b", "M3", "M4", "M5", "Mchi")
    out = {n: {} for n in names}
    lin = eq_design(lv, P, C)
    out.update({k: {} for k in lin})
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = BLOCK_ORIGIN + BLOCK * b, BLOCK_ORIGIN + BLOCK * b + BLOCK - 1
        train = (lv.cr < lo - guard) | (lv.cr > hi + guard)
        fits = fit_models(y, lv, P, train, C)
        for n in names:
            s, params, beta, extra = fits[n]
            pred = (C[test] @ beta) / denominator(n, params, extra, P)[test]
            out[n][int(b)] = float(np.sum(lv.w[test] * (y[test] - pred) ** 2))
        for k, X in lin.items():
            beta = sse_for(np.ones(len(y)), y, lv, train, X)[1]
            out[k][int(b)] = float(np.sum(lv.w[test] * (y[test] - X[test] @ beta) ** 2))
    return out


def gain(oob, a, b, omit=None):
    sa = sum(v for k, v in oob[a].items() if k != omit)
    sb = sum(v for k, v in oob[b].items() if k != omit)
    return 1 - sa / sb


def detection_score(oob):
    """max over {M2, M4} of min over competitors {M1, M3, M5} and over single-block omissions."""
    blocks = [None] + list(oob["M1"].keys())
    return max(min(gain(oob, x, c, o) for c in ("M1", "M3", "M5") for o in blocks) for x in ("M2", "M4"))


def pred1_score(oob):
    """Note prediction 1: rate-only (Mchi) against amplitude-only (M1), robust to single-block omission."""
    blocks = [None] + list(oob["M1"].keys())
    return min(gain(oob, "Mchi", "M1", o) for o in blocks)


def eq19_score(oob):
    """Note test 1: Eq. 19 against Eq. 18 out of block, robust to single-block omission."""
    blocks = [None] + list(oob["E18"].keys())
    return min(gain(oob, "E19", "E18", o) for o in blocks)


def form2_score(oob):
    blocks = [None] + list(oob["M1"].keys())
    return min(gain(oob, "M2", c, o) for c in ("M1", "M3", "M4", "M5") for o in blocks)


def delta_of(a, tau, ref):
    """delta = 1 - D(T_med, |rate| Q1) / D(T_med, |rate| Q3) for form (2)."""
    u1 = (ref["T_med"] / T_SCALE) ** 2 + (tau * ref["q1"] / T_SCALE) ** 2
    u3 = (ref["T_med"] / T_SCALE) ** 2 + (tau * ref["q3"] / T_SCALE) ** 2
    return 1 - (1 + a * u1) / (1 + a * u3)


def a_for_delta(m, tau, ref):
    u1 = (ref["T_med"] / T_SCALE) ** 2 + (tau * ref["q1"] / T_SCALE) ** 2
    u3 = (ref["T_med"] / T_SCALE) ** 2 + (tau * ref["q3"] / T_SCALE) ** 2
    den = (1 - m) * u3 - u1
    return m / den if den > 0 else None


def margin_stats(y, lv, P, fits, ref):
    """(SSE(delta = m) - SSE_M2) / SSE_M2 for every margin, profiled over tau."""
    t2, rate = u_columns(P)
    mask = np.ones(len(y), bool)
    s2 = fits["M2"][0]
    out = {}
    for m in MARGINS:
        best = np.inf
        for tau in TAU_GRID:
            a = a_for_delta(m, tau, ref)
            if a is None or a > A_MAX:
                continue
            best = min(best, sse_for(1 + a * tau_u(t2[0], rate, tau), y, lv, mask)[0])
        out[m] = (best - s2) / s2
    return out


def adequacy_stats(y, lv, P, fits, name):
    """Residual statistics used by the adequacy rule: SD of the flux-weighted cell-mean residuals and their lag-1
    autocorrelation between consecutive CRs (mean of the two hemispheres)."""
    s, params, beta, extra = fits[name]
    r = y - (lv.C @ beta) / denominator(name, params, extra, P)
    df = pd.DataFrame({"cr": lv.cr, "h": lv.hemisphere, "rw": r * lv.w, "w": lv.w})
    cell = df.groupby(["h", "cr"]).sum()
    cm = (cell.rw / cell.w).rename("m").reset_index()
    ar = []
    for h, g in cm.groupby("h"):
        g = g.sort_values("cr")
        consec = np.diff(g.cr.to_numpy()) == 1
        a, b = g.m.to_numpy()[:-1][consec], g.m.to_numpy()[1:][consec]
        if len(a) > 2:
            ar.append(float(np.corrcoef(a, b)[0, 1]))
    return dict(sd_cell=float(cm.m.std(ddof=1)), ar1_cell=float(np.mean(ar)) if ar else None)


def procedure(y, lv, P, ref, with_cv=True, tau_true=None):
    """Full procedure on one response vector: fits, tau profile, delta, margins, out-of-block scores."""
    mask = np.ones(len(y), bool)
    fits = fit_models(y, lv, P, mask)
    s2, c2, _, ex2 = fits["M2"]
    a2, tau = float(c2[0]), ex2["tau"]
    prof = np.array([p[1] for p in ex2["profile"]])
    res = dict(sse={k: v[0] for k, v in fits.items()}, a=a2, tau=tau,
               tau_defined=bool(a2 > BORDER and tau > 0),
               tau_profile=((prof - prof.min()) / prof.min()).tolist(),
               delta=float(delta_of(a2, tau, ref)),
               s0=(fits["M1"][0] - s2) / s2,
               margins=margin_stats(y, lv, P, fits, ref),
               lag=fits["M3"][3]["lag"], kappa=fits["M5"][3]["kappa"],
               adequacy={k: adequacy_stats(y, lv, P, fits, k) for k in ("M1", "M2")})
    if tau_true is not None:
        t2, rate = u_columns(P)
        st = fit_denominator(tau_u(t2[0], rate, tau_true)[:, None], y, lv, mask)[0]
        res["tau_true"] = tau_true
        res["tau_true_profile"] = (st - prof.min()) / prof.min()  # same grid minimum as the reported set (Codex)
    if with_cv:
        oob = heldout(y, lv, P)
        res["detect"] = detection_score(oob)
        res["form2"] = form2_score(oob)
        res["pred1"] = pred1_score(oob)
        res["eq19"] = eq19_score(oob)
        res["oob_total"] = {k: sum(v.values()) for k, v in oob.items()}
    return res


# ----------------------------------------------------------------------------- generator

def ar1(rng, n, sd, phi):
    e = rng.standard_normal(n)
    out = np.empty(n)
    out[0] = e[0]
    for i in range(1, n):
        out[i] = phi * out[i - 1] + np.sqrt(1 - phi ** 2) * e[i]
    return sd * out


def latent(raw):
    """Latent T*: observed raw series smoothed with SG 11 (complete windows; SG 7 / raw at the edges)."""
    out = {}
    for h, s in raw.items():
        a, b = sg(s, 11, 0), sg(s, 7, 0)
        out[h] = a.fillna(b).fillna(s)
    return out


def truth_denominator(truth, Pstar, ref):
    """True D on the latent predictors."""
    t2, rate = u_columns(Pstar)
    a1 = (1 / 0.9 - 1) / (ref["T_med"] / T_SCALE) ** 2  # 10 % at the median T, zero rate
    kind = truth["kind"]
    if kind == "M0":
        return np.ones(len(rate))
    if kind == "M1":
        return 1 + a1 * t2[0]
    if kind == "M3":
        return 1 + a1 * t2[truth["lag"]]
    if kind == "M5":
        return 1 + a1 * (Pstar[f"M{truth['kappa']}"].to_numpy() / T_SCALE) ** 2
    if kind == "M2":
        tau = tau_for(truth["delta"], a1, ref)
        return 1 + a1 * tau_u(t2[0], rate, tau)
    if kind == "M2_rate_only":
        r1, r3 = ref["q1"] / RATE_SCALE, ref["q3"] / RATE_SCALE
        d = truth["delta"]
        b = d / ((1 - d) * r3 ** 2 - r1 ** 2)
        return 1 + b * (rate / RATE_SCALE) ** 2
    if kind == "M4_rise":
        r1, r3 = ref["q1"] / RATE_SCALE, ref["q3"] / RATE_SCALE
        d = truth["delta"]
        b = d * (1 + a1 * (ref["T_med"] / T_SCALE) ** 2) / ((1 - d) * r3 ** 2 - r1 ** 2)
        return 1 + a1 * t2[0] + b * np.where(rate > 0, (rate / RATE_SCALE) ** 2, 0)
    raise KeyError(kind)


def tau_for(delta, a1, ref):
    t2 = (ref["T_med"] / T_SCALE) ** 2
    q1, q3 = ref["q1"] / T_SCALE, ref["q3"] / T_SCALE
    return float(np.sqrt(-delta * (1 + a1 * t2) / (a1 * (q1 ** 2 - (1 - delta) * q3 ** 2))))


def simulate(rng, regions, raw, Pstar_reg, truth, variant, ref):
    """One synthetic region response and one observed predictor series (errors in variables)."""
    lat = regions.lat_mean_deg.to_numpy()
    alat = np.abs(lat)
    phi = regions.phi_mx.to_numpy()
    d = regions.d_cm.to_numpy() / 1e8  # Mm
    if variant.get("joy") == "sqrt":
        joy = JOY_GAMMA0 * np.sin(np.radians(15)) / np.sqrt(15) * np.sqrt(alat)
    elif variant.get("joy") == "phase":
        start = regions.cycle.map(CYCLE_START_CR).to_numpy()
        frac = np.clip((regions.x.to_numpy() - start) / (11 * 365.25 / CR_SYNODIC), 0, 1)
        joy = (34 - 8 * frac) * np.sin(np.radians(alat))
    else:
        joy = JOY_GAMMA0 * np.sin(np.radians(alat))
    D = truth_denominator(truth, Pstar_reg, ref)
    sigma = np.maximum(SIGMA_TILT[0] + SIGMA_TILT[1] * np.log10(phi / 1e21), SIGMA_FLOOR)
    if variant.get("tails") == "t4":
        eps = rng.standard_t(4, len(phi)) / np.sqrt(2)
    else:
        eps = rng.standard_normal(len(phi))
    gamma = joy / D + sigma * eps
    if variant.get("antihale") == "flux":
        p = np.clip(0.12 - 0.08 * np.log10(phi / 1e21), 0.04, 0.12)  # declared hypothesis, not a measured law
    else:
        p = np.full(len(phi), ANTI_HALE)
    H = np.where(rng.random(len(phi)) < p, -1.0, 1.0)
    e = d * np.cos(np.radians(lat)) * np.sin(np.radians(gamma)) * H
    # cell effect: AR(1) over CR per hemisphere
    scale = variant.get("cell_scale", 0.15) * abs(np.mean(e))
    phi_c = variant.get("cell_phi", 0.5)
    crs = np.arange(regions.cr.min(), regions.cr.max() + 1)
    for h in ("N", "S"):
        u = pd.Series(ar1(rng, len(crs), scale, phi_c), index=crs)
        m = regions.hemisphere.to_numpy() == h
        e[m] += u.reindex(regions.cr[m]).to_numpy()
    sd_eta, phi_eta = ETA[variant.get("eta", "low")]
    obs = {}
    stars = latent(raw)
    for h, s in raw.items():
        star = stars[h]
        noise = pd.Series(ar1(rng, len(star), sd_eta, phi_eta), index=star.index)
        obs[h] = (star + noise).where(s.notna())
    return e, obs


# ----------------------------------------------------------------------------- runs

def reference(lv_r1, P):
    cells = pd.DataFrame({"cr": lv_r1.cr, "h": lv_r1.hemisphere, "T": P["T0"].to_numpy(),
                          "r": np.abs(P[f"R{W}"].to_numpy())}).groupby(["cr", "h"]).mean()
    return dict(T_med=float(cells["T"].median()), q1=float(cells.r.quantile(.25)), q3=float(cells.r.quantile(.75)))


SETUP = {}


def setup(proxy="masked"):
    regions, raw, _ = load_design(proxy)
    lv = {"R1": Level("R1", regions, raw), "C2": Level("C2", regions, raw)}
    P_obs = {k: v.predictors(raw) for k, v in lv.items()}
    ref = reference(lv["R1"], P_obs["R1"])
    star = latent(raw)
    Pstar = predictor_table(star, regions.hemisphere.to_numpy(), regions.x.to_numpy())
    SETUP.update(regions=regions, raw=raw, lv=lv, ref=ref, Pstar=Pstar)
    return SETUP


def one_replicate(args):
    level, truth, variant, seed, with_cv = args
    S = SETUP
    rng = np.random.default_rng(seed)
    e, obs = simulate(rng, S["regions"], S["raw"], S["Pstar"], truth, variant, S["ref"])
    lv = S["lv"][level]
    P = lv.predictors(obs)
    y = lv.aggregate(e)
    ok = P.notna().all(axis=1).to_numpy()
    if not ok.all():
        # eta can only add noise where the observed series exists; positions are unchanged
        raise RuntimeError("missing simulated predictors")
    a1 = (1 / 0.9 - 1) / (S["ref"]["T_med"] / T_SCALE) ** 2
    tt = tau_for(truth["delta"], a1, S["ref"]) if truth["kind"] == "M2" else None
    r = procedure(y, lv, P, S["ref"], with_cv, tt)
    r.update(seed=seed, level=level, truth=truth, variant=variant, margins={str(k): v for k, v in r["margins"].items()})
    return r


NULLS = [{"kind": "M0"}, {"kind": "M1"}, {"kind": "M3", "lag": 3}, {"kind": "M5", "kappa": 3}, {"kind": "M5", "kappa": 8}]
DYNAMIC = [{"kind": "M2", "delta": d} for d in MARGINS]
OTHER = [{"kind": "M2_rate_only", "delta": 0.2}, {"kind": "M4_rise", "delta": 0.2}]
VARIANTS = [{"tails": "t4"}, {"cell_phi": 0.0}, {"cell_scale": 0.3}, {"joy": "sqrt"}, {"joy": "phase"},
            {"antihale": "flux"}, {"eta": "high"}]
N_CAL, N_VER, VER_OFFSET = 199, 200, 200
VAR_SLOT0 = 11  # variant k: slot 11 + 5k (M1), 12 + 5k ... 15 + 5k (M2 at the four margins); max slot 45 < 50 (seed zone)


def scenarios():
    """(slot, truth, variant, phase, with_cv). Seed = base + 1000 * slot + replica (+200 for verification)."""
    out = []
    for i, t in enumerate(NULLS):
        out += [(i, t, {}, "cal", True), (i, t, {}, "ver", True)]
    for j, t in enumerate(DYNAMIC):
        out += [(5 + j, t, {}, "cal", False), (5 + j, t, {}, "ver", True)]
    for j, t in enumerate(OTHER):
        out.append((9 + j, t, {}, "ver", True))
    for k, v in enumerate(VARIANTS):  # rev. 3 (Codex): every margin also in every variant
        out.append((VAR_SLOT0 + 5 * k, {"kind": "M1"}, v, "ver", True))
        for j, d in enumerate(MARGINS):
            out.append((VAR_SLOT0 + 5 * k + 1 + j, {"kind": "M2", "delta": d}, v, "ver", True))
    return out


def expected_counts():
    return {(slot, phase): (N_CAL if phase == "cal" else N_VER) for slot, _, _, phase, _ in scenarios()}


def tasks(level):
    base = SEED_R1 if level == "R1" else SEED_C2
    for slot, truth, variant, phase, cv in scenarios():
        n, off = (N_CAL, 0) if phase == "cal" else (N_VER, VER_OFFSET)
        for r in range(n):
            yield dict(level=level, slot=slot, phase=phase, truth=truth, variant=variant, cv=cv,
                       seed=base + 1000 * slot + off + r)


def _init():
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    set_scale(os.environ.get("EQ8_SCALE", "sqrt"))
    setup()


def _run(t):
    r = one_replicate((t["level"], t["truth"], t["variant"], t["seed"], t["cv"]))
    r.update(slot=t["slot"], phase=t["phase"])
    return r


STAGE_A = OUT / "FREEZE_STAGE_A.json"


def stage_a_files():
    """Everything stage A fingerprints: runner, protocol, the note, data inputs and every repository module loaded."""
    files = {__file__, PROTOCOL, "docs/sharp_bl_diagnostics.pdf", CATALOG, COMMON, MASKED}
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and os.path.isfile(f) and os.path.abspath(f).startswith(os.getcwd()) and "/.venv/" not in f:
            files.add(os.path.relpath(f))
    return sorted({os.path.relpath(str(f)) for f in files})


def verify_stage_a():
    if not STAGE_A.is_file():
        raise SystemExit("refused: no stage-A freeze receipt")
    rec = json.loads(STAGE_A.read_text())
    bad = [f for f, h in rec["sha256"].items() if not os.path.isfile(f) or sha(f) != h]
    unlisted = [f for f in stage_a_files() if f not in rec["sha256"]]
    if bad or unlisted:
        raise SystemExit(f"refused: stage-A fingerprints differ {bad} or files not fingerprinted {unlisted}")
    return rec


def write_stage_a(approval, freeze_commit):
    """Stage-A receipt, written after the freeze commit of protocol, generator and code (with the user's go)."""
    if STAGE_A.is_file():
        raise SystemExit("refused: stage-A receipt already exists")
    if not (len(freeze_commit) == 40 and approval.strip()):
        raise SystemExit("refused: full freeze commit SHA and approval required")
    setup()
    rec = dict(stage="A", protocol=PROTOCOL, freeze_commit=freeze_commit, approval=approval,
               sha256={f: sha(f) for f in stage_a_files()},
               seeds=dict(R1=SEED_R1, C2=SEED_C2), replicates_per_level=sum(expected_counts().values()))
    STAGE_A.parent.mkdir(parents=True, exist_ok=True)
    STAGE_A.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print("stage-A receipt written:", STAGE_A)


def run_meta():
    """What a power output is tied to: runner, protocol and stage-A receipt fingerprints, scale."""
    return dict(scale=SCALE, runner_sha256=sha(__file__), protocol_sha256=sha(PROTOCOL),
                stage_a_sha256=sha(STAGE_A) if STAGE_A.is_file() else None)


def power(level, procs, out, limit=None):
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"REPLICATES_{level}_{SCALE}.jsonl"
    meta_path = out / f"META_{level}_{SCALE}.json"
    meta = run_meta()
    if limit is None:
        if meta["stage_a_sha256"] is None:
            raise SystemExit("full power run refused: no stage-A freeze receipt")
        verify_stage_a()
    if meta_path.is_file() and json.loads(meta_path.read_text()) != meta:
        raise SystemExit(f"resume refused: runner, protocol, receipt or scale differ from {meta_path}")
    meta_path.write_text(json.dumps(meta, indent=1))
    done = set()
    if path.is_file():
        for line in path.read_text().splitlines():
            done.add(json.loads(line)["seed"])
    todo = [t for t in tasks(level) if t["seed"] not in done]
    if limit is not None:  # smoke run: the first `limit` replicates of every scenario and phase
        kept, count = [], {}
        for t in todo:
            k = (t["slot"], t["phase"])
            count[k] = count.get(k, 0) + 1
            if count[k] <= limit:
                kept.append(t)
        todo = kept
    print(f"{level}: {len(done)} done, {len(todo)} to run", flush=True)
    t0 = time.time()
    with Pool(procs, initializer=_init) as pool, path.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(_run, todo, chunksize=2)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            if (i + 1) % 100 == 0:
                print(f"{level}: {i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)
    print(f"{level}: finished in {time.time() - t0:.0f} s", flush=True)


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [float(c - h), float(c + h)]


def q95(v):
    return float(np.quantile(np.asarray(v, float), 0.95, method="higher"))


def summarize(level, out, allow_incomplete=False):
    rows = [json.loads(l) for l in (out / f"REPLICATES_{level}_{SCALE}.jsonl").read_text().splitlines()]
    by = {}
    for r in rows:
        by.setdefault((r["slot"], r["phase"]), []).append(r)
    expected = {(t["slot"], t["phase"], t["seed"]) for t in tasks(level)}
    got = [(r["slot"], r["phase"], r["seed"]) for r in rows]
    exact = len(got) == len(set(got)) and set(got) == expected
    if not exact and not allow_incomplete:
        missing, extra = len(expected - set(got)), len(set(got) - expected)
        raise SystemExit(f"summary refused: seed set differs (missing {missing}, unexpected {extra}, "
                         f"duplicates {len(got) - len(set(got))})")
    if not allow_incomplete:
        verify_stage_a()
        meta_path = out / f"META_{level}_{SCALE}.json"
        if not meta_path.is_file() or json.loads(meta_path.read_text()) != run_meta():
            raise SystemExit("summary refused: output not tied to the current runner, protocol, stage-A receipt and scale")
    # rev. 3 (Codex): each decision is calibrated at 5 % in EVERY null scenario (max of the per-scenario 95 % quantiles);
    # the pooled quantile is reported beside it for reference only
    stats = ("detect", "form2", "s0", "pred1", "eq19")
    per_null = {s: [q95([r[s] for r in by.get((i, "cal"), [])]) for i in range(len(NULLS)) if by.get((i, "cal"))]
                for s in stats}
    cal_null = [r for i in range(len(NULLS)) for r in by.get((i, "cal"), [])]
    thr = {s: max(TIE, max(per_null[s])) for s in stats}
    thr["pooled_reference"] = {s: max(TIE, q95([r[s] for r in cal_null])) for s in stats}
    thr["margin"] = {str(m): q95([r["margins"][str(m)] for r in by.get((5 + j, "cal"), [])])
                     for j, m in enumerate(MARGINS)}
    thr["tau"] = q95([r["tau_true_profile"] for j in range(len(MARGINS)) for r in by.get((5 + j, "cal"), [])])

    def verdicts(r):
        prof = np.asarray(r["tau_profile"])
        inside = prof <= thr["tau"]
        identified = bool(r["tau_defined"] and not inside[0] and not inside[-1])
        v = dict(detect=r["detect"] > thr["detect"], identified=identified,
                 pred1=r["pred1"] > thr["pred1"], eq19=r["eq19"] > thr["eq19"],
                 form2=bool(r["detect"] > thr["detect"] and r["form2"] > thr["form2"] and r["s0"] > thr["s0"]
                            and identified))
        if "tau_true_profile" in r:
            v["covered"] = r["tau_true_profile"] <= thr["tau"]
        for m in MARGINS:
            v[f"excl_{m}"] = bool(r["margins"][str(m)] > thr["margin"][str(m)] and r["delta"] < m)
        return v

    table = []
    for (slot, phase), rs in sorted(by.items()):
        if phase != "ver":
            continue
        vs = [verdicts(r) for r in rs]
        n = len(vs)
        row = dict(slot=slot, truth=rs[0]["truth"], variant=rs[0]["variant"], n=n)
        for k in vs[0]:
            c = sum(v[k] for v in vs)
            row[k] = [c / n, *wilson(c, n)]
        if rs[0]["truth"]["kind"] == "M2":
            taus = [r["tau"] for r, v in zip(rs, vs) if v["identified"]]
            row["tau_true_days"] = rs[0].get("tau_true")
            row["tau_hat_q10_50_90"] = np.quantile(taus, [.1, .5, .9]).tolist() if taus else None
        table.append(row)
    declarable = {}
    tab = {t["slot"]: t for t in table}
    # rule (rev. 3): Wilson two-sided 95 % upper bound of the false exclusion <= 5 % (with 200 replicates at most 3 false
    # exclusions; 4 already give 5.72 %) AND exclusion at delta = 0 in >= 80 %, in the central generator and every variant
    pairs = [("central", 1, 5)] + [(json.dumps(v), VAR_SLOT0 + 5 * k, VAR_SLOT0 + 5 * k + 1) for k, v in enumerate(VARIANTS)]
    for j, m in enumerate(MARGINS):
        checks = {}
        for name, s_m1, s_dyn0 in pairs:
            dyn, m1 = tab.get(s_dyn0 + j), tab.get(s_m1)
            if dyn is None or m1 is None:
                checks[name] = None
                continue
            checks[name] = dict(false_exclusion=dyn[f"excl_{m}"], exclusion_at_zero=m1[f"excl_{m}"],
                                ok=bool(dyn[f"excl_{m}"][2] <= 0.05 and m1[f"excl_{m}"][0] >= 0.80))
        declarable[str(m)] = dict(checks=checks, declarable=bool(all(c and c["ok"] for c in checks.values())))
    # specificity of form (2) against the asymmetric alternative M4 (rise only), Codex 14/12: form (2) may be claimed only
    # if the Wilson upper bound of P(form 2 | M4 rise-only, delta 20 %) is <= 10 %; otherwise a detection is reported as
    # "dinamica rilevata, forma non distinta"
    m4 = tab.get(10)
    spec = dict(form2_under_M4_rise=m4["form2"] if m4 else None,
                form2_claimable=bool(m4 and m4["form2"][2] <= 0.10))
    summary = dict(level=level, thresholds=thr, scenarios=table, margins_declarable=declarable,
                   form2_specificity=spec, n_replicates=len(rows))
    (out / f"POWER_{level}_{SCALE}.json").write_text(json.dumps(summary, indent=1, default=float))
    return summary


def selftest():
    rng = np.random.default_rng(1)
    n = 400
    cr = np.repeat(np.arange(2100, 2200), 4)[:n]
    hem = np.tile(["N", "S"], n // 2)
    regions = pd.DataFrame(dict(HARPNUM=np.arange(n), cr=cr, hemisphere=hem, cycle=np.where(cr < 2150, 24, 25),
                                lat_mean_deg=rng.uniform(5, 30, n) * np.where(hem == "N", 1, -1),
                                phi_mx=10 ** rng.uniform(21, 22.5, n), d_cm=rng.uniform(2e9, 8e9, n),
                                age_days=rng.uniform(1, 8, n), x=cr + rng.uniform(0.1, 0.9, n)))
    crs = np.arange(2080, 2220)
    raw = {h: pd.Series(5 + 4 * np.sin(2 * np.pi * (crs - 2080) / 140 + (0.3 if h == "S" else 0)), index=crs)
           for h in ("N", "S")}
    lv = Level("R1", regions, raw)
    P = lv.predictors(raw)
    assert P.notna().all().all()
    ref = reference(lv, P)
    t2, rate = u_columns(P)
    a_true, tau_true = 0.5, 400
    g = lv.C @ np.array([10, 11, 12, 13, 0.2, 0.25, 0.5, 0.1]) * 0.1
    y = g / (1 + a_true * tau_u(t2[0], rate, tau_true))
    r = procedure(y, lv, P, ref, with_cv=False)
    assert r["tau"] == tau_true and abs(r["a"] - a_true) < 1e-4, r
    d = delta_of(a_true, tau_true, ref)
    a_back = a_for_delta(d, tau_true, ref)
    assert abs(a_back - a_true) < 1e-9
    assert abs(tau_for(d, a_true, ref) - tau_true) < 1e-6
    # near the upper end of the extended tau grid (rev. 3, Codex): a true tau on a node is recovered exactly
    yb = g / (1 + 0.02 * tau_u(t2[0], rate, 2400))
    rb = procedure(yb, lv, P, ref, with_cv=False)
    assert rb["tau"] == 2400 and abs(rb["a"] - 0.02) < 1e-4, (rb["tau"], rb["a"])
    y1 = g / (1 + a_true * t2[0])
    r1 = procedure(y1, lv, P, ref, with_cv=False)
    assert r1["tau"] == 0 and r1["sse"]["M1"] < 1e-12 * r1["sse"]["M0"], r1
    # memory mean: constant series is unchanged; causal (no future values)
    s = pd.Series(np.r_[np.full(30, 2.0), np.full(10, 9.0)])
    mm = memory(s, 3)
    assert abs(mm.iloc[29] - 2.0) < 1e-12 and np.isnan(mm.iloc[0]) and mm.iloc[30] < 9.0
    # guard band of the held-out blocks
    oob = heldout(y, lv, P)
    assert set(oob["M1"]) == set(np.unique(lv.block).tolist())
    assert sum(oob["M2"].values()) < 1e-6 * sum(oob["M1"].values())
    # note prediction 1: a rate-only truth is fitted exactly by Mchi and beats M1 out of block
    rs = (rate / RATE_SCALE) ** 2
    yc = g / (1 + 0.3 * rs)
    rc = procedure(yc, lv, P, ref, with_cv=True)
    assert rc["sse"]["Mchi"] < 1e-12 * rc["sse"]["M0"] and rc["pred1"] > 0, rc["pred1"]
    assert procedure(y1, lv, P, ref, with_cv=True)["pred1"] < 0
    # note test 1 (Eq. 18-19): signed columns flip with the cycle; a linear rate term is detected, none is not
    Ts, Rs = signed_columns(lv, P)
    assert np.all(np.sign(Ts[lv.cycle == 25]) <= 0) and np.all(np.sign(Ts[lv.cycle == 24]) >= 0)
    noise = 0.002 * rng.standard_normal(len(g))
    y18 = g + 0.05 * Ts + 0.02 * Ts ** 2 + noise
    y19 = y18 + 0.05 * Rs
    e19, e18 = (procedure(v, lv, P, ref, with_cv=True)["eq19"] for v in (y19, y18))
    assert e19 > 0.5 and e18 < 0.05 and e19 > e18, (e19, e18)
    print("selftest passed")


def timing(level, n):
    setup()
    t0 = time.time()
    for i in range(n):
        one_replicate((level, {"kind": "M1"}, {}, 999_000 + i, True))
    dt = (time.time() - t0) / n
    print(json.dumps(dict(level=level, seconds_per_replicate=round(dt, 2), regions=len(SETUP["regions"]),
                          rows=len(SETUP["lv"][level].cr), ref=SETUP["ref"])))


def observed():
    receipt = OUT / "FREEZE_STAGE_B.json"
    if not receipt.is_file():
        raise SystemExit("observed fit refused: no stage-B freeze receipt")
    frozen = json.loads(receipt.read_text())
    for path, digest in frozen["sha256"].items():
        if sha(path) != digest:
            raise SystemExit(f"observed fit refused: {path} changed since the freeze")
    raise SystemExit("observed mode is written after stage B")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["selftest", "timing", "power", "summary", "observed", "freeze-a"])
    p.add_argument("--approval", default="")
    p.add_argument("--freeze-commit", default="")
    p.add_argument("--level", default="R1")
    p.add_argument("-n", type=int, default=3)
    p.add_argument("--procs", type=int, default=12)
    p.add_argument("--out", default=str(OUT / "POWER"))
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--scale", choices=sorted(SCALES), default="sqrt")
    p.add_argument("--allow-incomplete", action="store_true", help="summary of a smoke run (no declaration)")
    a = p.parse_args()
    set_scale(a.scale)
    if a.mode == "selftest":
        selftest()
    elif a.mode == "timing":
        timing(a.level, a.n)
    elif a.mode == "power":
        power(a.level, a.procs, Path(a.out), a.limit)
    elif a.mode == "summary":
        setup()
        print(json.dumps(summarize(a.level, Path(a.out), a.allow_incomplete), indent=1, default=float)[:4000])
    elif a.mode == "freeze-a":
        write_stage_a(a.approval, a.freeze_commit)
    else:
        observed()


if __name__ == "__main__":
    main()
