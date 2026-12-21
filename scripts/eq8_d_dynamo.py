#!/usr/bin/env python3
"""Equation (8), step D (note sections 1-3, Eqs. 1, 2, 4, 8 and tau; section 12): global dynamo fit with the two forms of
Eq. (8) in the M-AQ family with decay (S25 amendment A1), unscented Kalman quasi-likelihood (scripts/eq8_d_filter.c).
Rules: docs/PROTOCOL_EQ8_D_DYNAMO.md (frozen copy of the reviewed draft). SIGNED_CR_FINAL is only the observation of b.
The MWO repository is read only. Post hoc.

  selftest | timing | dry --out DIR | freeze --approval TEXT | d1 | d1b | (d2, d3: second receipt)
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import ctypes  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import minimize  # noqa: E402
from scipy.stats import qmc  # noqa: E402

BL = Path(__file__).resolve().parents[1]
MWO = Path("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots")
PROTOCOL = BL / "docs/PROTOCOL_EQ8_D_DYNAMO.md"
OUT = BL / "results/EQ8_D_DYNAMO"
RECEIPT = OUT / "FREEZE_D.json"
CSRC = BL / "scripts/eq8_d_filter.c"
INPUTS = {
    "signed": "results/MWO/DATA/SIGNED_CR_FINAL_AND_AUDIT_ALTERNATIVE.csv",
    "faculae": "results/calibration/F2_FACULAE_ANNUAL.csv",
    "faculae_cal": "results/calibration/F2_FACULAE_CALIBRATION.csv",
    "composite": "results/calibration/POLOIDAL_SERIES_FOR_SINDY_BY_CR.csv",
    "coefficients": "results/calibration/CALIBRATION_COEFFICIENTS_HMI_SCALE.csv",
}
SHA_EXPECTED = {   # Codex audit (D_PREPARAZIONE/AUDIT_D.json), checked again at freeze and at every stage
    "signed": "91a3e85127888ea7b307842128a4e4e44f6f6e92bcd87955ae06b20170ec73b4",
    "faculae": "5a9bbc88868af12adbeacd9763003bb8cdeca3599a17871a627334ca6cc3e677",
    "faculae_cal": "05d439447fdae9803174fc91dd8851eab3ed57b53ef63a8358f8847008006108",
    "composite": "eb08537f5880f731bbb2101221cd6dae8611321a55e67810a1549bfb66c94d1b",
    "coefficients": "e89c4b35428c26ab0ea4fdb7f0504ddeaf5d068f16ebd07950968e54e6200ee4",
}
CR_START, CR_COMPOSITE, CR_END = 275, 1516, 2312
SIGMA_B = 1.503
DT_FILTER, DT_SIM = 0.02, 0.01
SPIN, BURN, B0 = 300.0, 100.0, 5.0
BIG = 200.0
# free parameters and bounds (protocol § 4); r only in M2
NAMES = ("k", "mu", "Om", "sig", "lam", "q", "r", "sb", "lb", "sa", "la")
BOUNDS = dict(k=(0.02, 0.12), mu=(0.0, 0.5), Om=(1.2, 2.0), sig=(0.0, 0.6), lam=(0.0, 0.5), q=(0.0, 0.12), r=(0.0, 2.0),
              sb=(0.0, 3.0), lb=(0.05, 3.0), sa=(0.0, 0.5), la=(0.05, 3.0))
FREE = {"M1": tuple(n for n in NAMES if n != "r"), "M2": NAMES}
N_STARTS = 8
FTOL, GTOL, MAXITER = 1e-10, 1e-6, 500
PENALTY = 1e10
STABLE_TOL = 0.5
SEEDS = dict(d1=44_500_000, cal=44_510_000, ver=44_520_000, pert_lo=44_525_000, pert_hi=44_527_000, alt=44_530_000,
             d2b=44_550_000, d3=44_560_000, cov=44_570_000, sobol=44_590_000, sobol_obs2=44_590_001)
REPLACE_OFFSET = 500
DRY_SEED = 90_450_000
N_D1, N_CAL, N_VER, N_PERT, N_ALT = 200, 200, 200, 200, 100
TAU_ALT = (1.0, 2.0, 3.0, 5.0)
B_STAR, V_STAR = 10.0, 3.0


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- C library

def _lib():
    so = Path("/tmp") / f"eq8_d_filter_{sha(CSRC)[:12]}.so"
    if not so.is_file():
        tmp = so.with_suffix(f".{os.getpid()}.so")
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(tmp), str(CSRC), "-lm"], check=True)
        os.replace(tmp, so)
    lib = ctypes.CDLL(str(so))
    D, I = ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_int)
    lib.ukf_loglik.argtypes = [ctypes.c_int, D, I, D, I, D, D, I, ctypes.c_int, D, D, ctypes.c_double, D, D, D]
    lib.ukf_loglik.restype = ctypes.c_int
    lib.sim_latent.argtypes = [ctypes.c_int, D, D, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double, D,
                               D, D]
    lib.sim_latent.restype = ctypes.c_int
    return lib


LIB = None


def lib():
    global LIB
    if LIB is None:
        LIB = _lib()
    return LIB


def _d(a):
    return np.ascontiguousarray(a, dtype=np.float64).ctypes.data_as(ctypes.POINTER(ctypes.c_double))


def _i(a):
    return np.ascontiguousarray(a, dtype=np.int32).ctypes.data_as(ctypes.POINTER(ctypes.c_int))


def cpar(p):
    """C parameter vector (k, mu, Om, sig, lam, q, r, sb, lb, sa, la, sigma_b)."""
    return np.array([p[n] for n in NAMES] + [SIGMA_B], float)


# ----------------------------------------------------------------------------- data (events)

def time_of_cr(cr):
    return 2000.0 + (2398167.329 + 27.2753 * (np.asarray(cr, float) - 0.5) - 2451545.0) / 365.25


def check_inputs():
    for k, rel in INPUTS.items():
        if sha(MWO / rel) != SHA_EXPECTED[k]:
            raise SystemExit(f"D refused: fingerprint of {rel} differs")


def events(read_values=False, conservative=False):
    """Event times, observation flags, external uncertainties, blocks (Codex template, S27 blocks). The observed values are
    read only with read_values=True (observational stages after the freeze)."""
    check_inputs()
    tor = pd.DataFrame({"cr": np.arange(CR_START, CR_END + 1)})
    tor["t"] = time_of_cr(tor.cr)
    tor["obs_b"] = True
    pol = pd.read_csv(MWO / INPUTS["composite"], usecols=["cr", "latitude_deg", "source", "instrument",
                                                          "fill_abs_uncertainty_1e22Mx", "poloidal_hmi_scale_1e22Mx"])
    pol = pol.loc[pol.latitude_deg.eq(60) & pol.cr.between(CR_COMPOSITE, CR_END) & pol.source.ne("interpolated")
                  & pol.poloidal_hmi_scale_1e22Mx.notna()].copy()
    starts = pd.to_datetime(["1976-03-01", "1986-09-01", "1996-08-01", "2008-12-01", "2019-12-01"])
    edges = np.floor(1 + (starts.to_julian_date().to_numpy() - 2398167.329) / 27.2753).astype(int)
    names = []
    for r in pol.itertuples():
        if r.source == "WSO_fill_local":
            names.append("WSO_fill")
        elif r.instrument == "HMI":
            names.append("HMI")
        elif r.instrument == "MDI":
            names.append("MDI")
        elif r.instrument == "MWO_POLFIL":
            names.append(f"MWO_b{np.searchsorted(edges, r.cr, side='right')}")
        else:
            raise SystemExit(f"unknown poloidal source {r.source}/{r.instrument}")
    pol["a_block"] = names
    pol["sd_a"] = np.maximum(0.1495, pol.fill_abs_uncertainty_1e22Mx.fillna(0))
    pol["ya"] = pol.poloidal_hmi_scale_1e22Mx if read_values else np.nan
    ev = tor.merge(pol[["cr", "a_block", "sd_a", "ya"]], on="cr", how="left", validate="one_to_one")
    fac = pd.read_csv(MWO / INPUTS["faculae"], usecols=["t", "F_se", "a_fac_1e22Mx"])
    fac = fac.loc[(fac.t < time_of_cr(CR_COMPOSITE)) & fac.a_fac_1e22Mx.notna()].copy()
    c = pd.read_csv(MWO / INPUTS["faculae_cal"]).set_index("statistic").value
    k, sk, s_res = (float(c[i]) for i in ("k_F_1e22Mx_per_count", "sigma_k", "s_res_1e22Mx"))
    fac = pd.DataFrame({"cr": np.nan, "t": fac.t.to_numpy(), "obs_b": False, "a_block": "faculae",
                        "sd_a": np.hypot(k * fac.F_se, s_res).to_numpy(),
                        "ya": fac.a_fac_1e22Mx.to_numpy() if read_values else np.nan})
    ev = pd.concat([ev, fac], ignore_index=True).sort_values("t", kind="stable").reset_index(drop=True)
    ev["a_block"] = ev.a_block.fillna("")
    ev["obs_a"] = ev.a_block.ne("")
    ev["obs_b"] = ev.obs_b.fillna(False).astype(bool)
    if read_values:
        s = pd.read_csv(MWO / INPUTS["signed"], usecols=["cr", "SIGNED_CR_FINAL"]).set_index("cr").SIGNED_CR_FINAL
        ev["yb"] = ev.cr.map(s).where(ev.obs_b)
    else:
        ev["yb"] = np.nan
    assert np.all(np.diff(ev.t) >= 0) and ev.obs_b.sum() == 2038 and ev.obs_a.sum() == 845
    coef = pd.read_csv(MWO / INPUTS["coefficients"]).query("latitude_deg == 60")
    div = 1.0 if conservative else 1.96
    sd = {"faculae": sk / k}
    for r in coef.itertuples():
        if r.instrument == "MWO_POLFIL":
            sd[f"MWO_b{int(r.block)}"] = float(r.total_rel) / div
        elif r.instrument == "MDI":
            sd["MDI"] = float(r.total_rel) / div
    sd["WSO_fill"] = sd["MWO_b1"]                            # S27: the MWO cycle-21 value
    blocks = sorted(b for b in set(ev.a_block) if b not in ("", "HMI"))
    missing = set(blocks) - sd.keys()
    if missing:
        raise SystemExit(f"D: no external scale sd for blocks {missing}")
    ev["blk"] = [blocks.index(b) if b in blocks else -1 for b in ev.a_block]
    return dict(ev=ev, blocks=blocks, sdc=np.array([sd[b] for b in blocks]))


def arrays(data, yb=None, ya=None):
    ev = data["ev"]
    yb = ev.yb.to_numpy() if yb is None else yb
    ya = ev.ya.to_numpy() if ya is None else ya
    return dict(t=ev.t.to_numpy(float), hb=ev.obs_b.to_numpy(np.int32), hb_ok=ev.obs_b.to_numpy(bool),
                yb=np.nan_to_num(yb), ha=ev.obs_a.to_numpy(np.int32), ya=np.nan_to_num(ya),
                sda=ev.sd_a.fillna(1.0).to_numpy(float), blk=ev.blk.to_numpy(np.int32), sdc=data["sdc"])


# ----------------------------------------------------------------------------- likelihood, simulation

def loglik(p, A, innovations=False):
    n = len(A["t"])
    ll = ctypes.c_double(0.0)
    ib = np.full(n, np.nan) if innovations else None
    ia = np.full(n, np.nan) if innovations else None
    rc = lib().ukf_loglik(n, _d(A["t"]), _i(A["hb"]), _d(A["yb"]), _i(A["ha"]), _d(A["ya"]), _d(A["sda"]), _i(A["blk"]),
                          len(A["sdc"]), _d(A["sdc"]), _d(cpar(p)), DT_FILTER, ctypes.byref(ll),
                          _d(ib) if innovations else None, _d(ia) if innovations else None)
    if rc != 0 or not np.isfinite(ll.value):
        return (None, None, None) if innovations else None
    return (ll.value, ib, ia) if innovations else ll.value


def n_noise(t, dt=DT_SIM):
    spans = np.diff(t)
    return int(np.ceil(BURN / dt) + np.sum(np.ceil(spans[spans > 0] / dt)))


def sim_latent(p, t, z, dt=DT_SIM):
    n = len(t)
    b, v = np.empty(n), np.empty(n)
    rc = lib().sim_latent(n, _d(t), _d(cpar(p)), dt, SPIN, BURN, B0, _d(z), _d(b), _d(v))
    return None if rc != 0 else (b, v)


def simulate(p, data, seed):
    """One synthetic record (protocol § 4, simulator): latent path, OU discrepancies from stationarity, block scales once
    per record, white observation noise. None if the latent path diverges."""
    A = arrays(data)
    rng = np.random.default_rng(seed)
    t = A["t"]
    lat = sim_latent(p, t, rng.standard_normal(n_noise(t)))
    if lat is None:
        return None
    b, v = lat
    scales = 1.0 + data["sdc"] * rng.standard_normal(len(data["sdc"]))
    c = np.where(A["blk"] >= 0, scales[np.maximum(A["blk"], 0)], 1.0)
    ub, ua = np.empty(len(t)), np.empty(len(t))
    xb, xa = p["sb"] * rng.standard_normal(), p["sa"] * rng.standard_normal()
    zb, za = rng.standard_normal(len(t)), rng.standard_normal(len(t))
    for i in range(len(t)):
        h = t[i] - t[i - 1] if i else 0.0
        fb, fa = np.exp(-h / p["lb"]), np.exp(-h / p["la"])
        xb = fb * xb + p["sb"] * np.sqrt(1 - fb * fb) * zb[i]
        xa = fa * xa + p["sa"] * np.sqrt(1 - fa * fa) * za[i]
        ub[i], ua[i] = xb, xa
    yb = np.where(A["hb_ok"], b + ub + SIGMA_B * rng.standard_normal(len(t)), np.nan)
    ya = np.where(A["ha"] == 1, c * v / p["Om"] + ua + A["sda"] * rng.standard_normal(len(t)), np.nan)
    return yb, ya


def simulate_family(p, data, seed0, r):
    """Record r of a family: seed0 + r; a divergent path is replaced by seed0 + REPLACE_OFFSET + r (counted)."""
    y = simulate(p, data, seed0 + r)
    if y is not None:
        return y, False
    y = simulate(p, data, seed0 + REPLACE_OFFSET + r)
    return y, True


# ----------------------------------------------------------------------------- fitting

def to_unit(p, free):
    return np.array([(p[n] - BOUNDS[n][0]) / (BOUNDS[n][1] - BOUNDS[n][0]) for n in free])


def from_unit(u, free, fixed=None):
    p = dict(fixed or {})
    p.setdefault("r", 0.0)
    for n, x in zip(free, u):
        lo, hi = BOUNDS[n]
        p[n] = lo + float(np.clip(x, 0, 1)) * (hi - lo)
    return p


def fit(model, A, seed=SEEDS["sobol"], extra_starts=(), fixed=None, n_starts=N_STARTS):
    """Multi-start L-BFGS-B in the unit box (protocol § 4). fixed: parameters held constant (e.g. r = q tau^2 profile is
    handled by fit_profile). Returns best parameters, ll, stability and counts."""
    free = tuple(n for n in FREE[model] if not (fixed and n in fixed))
    starts = list(qmc.Sobol(len(free), scramble=True, seed=seed).random(n_starts))
    starts += [to_unit(s, free) for s in extra_starts]

    def obj(u):
        ll = loglik(from_unit(u, free, fixed), A)
        return PENALTY if ll is None else -ll

    res = []
    for u0 in starts:
        try:
            r = minimize(obj, np.clip(u0, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                         options=dict(ftol=FTOL, gtol=GTOL, maxiter=MAXITER))
            # one restart from the end point (L-BFGS-B can stop early on flat ridges; rev. 6)
            r = minimize(obj, np.clip(r.x, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                         options=dict(ftol=FTOL, gtol=GTOL, maxiter=MAXITER))
            ok = bool(r.success and r.fun < PENALTY / 2 and np.isfinite(r.fun))   # converged (Codex D_R4)
            res.append((float(r.fun), r.x, ok, int(r.nit)))
        except (ValueError, FloatingPointError):
            res.append((PENALTY, u0, False, 0))
    good = sorted([x for x in res if x[2]], key=lambda x: x[0])
    if not good:
        return dict(ok=False, ll=None, p=None, stable=False, n_failed=len(res), n_starts=len(res))
    best = good[0]
    stable = len(good) >= 2 and good[1][0] - best[0] <= STABLE_TOL
    return dict(ok=True, ll=-best[0], p=from_unit(best[1], free, fixed), stable=bool(stable),
                n_failed=len(res) - len(good), n_starts=len(res), at_bound=[n for n, x in zip(free, best[1])
                                                                         if x < 1e-6 or x > 1 - 1e-6],
                iterations=[x[3] for x in res])


def fit_pair(A, seed=SEEDS["sobol"]):
    """M1 and M2 on the same record; M2 also starts from the M1 optimum with r = 0, so l2 >= l1 by construction."""
    f1 = fit("M1", A, seed)
    if not f1["ok"]:
        return dict(ok=False, f1=f1, f2=None, Lam=None)
    f2 = fit("M2", A, seed, extra_starts=[dict(f1["p"], r=0.0)])
    if not f2["ok"]:
        return dict(ok=False, f1=f1, f2=f2, Lam=None)
    lam = 2 * (f2["ll"] - f1["ll"])
    return dict(ok=True, f1=f1, f2=f2, Lam=max(lam, 0.0), Lam_negative=bool(lam < 0))


# ----------------------------------------------------------------------------- amplitude, delta*

def amplitude(p, years=2000.0):
    """Deterministic limit-cycle amplitude (mu > lam) or sd of b over a 10 000-yr noisy run (mu <= lam)."""
    q = dict(p)
    if p["mu"] > p["lam"]:
        q["sig"] = 0.0
        t = np.arange(0, years, 0.05)
        lat = sim_latent(q, t, np.zeros(n_noise(t)))
        if lat is None:
            return None
        b = lat[0][len(t) // 2:]
        return float(np.max(np.abs(b)))
    t = np.arange(0, 10000.0, 0.05)
    lat = sim_latent(q, t, np.random.default_rng(1).standard_normal(n_noise(t)))
    return None if lat is None else float(np.std(lat[0]))


def delta_star(p):
    return p["r"] * V_STAR ** 2 / (1 + p["q"] * B_STAR ** 2 + p["r"] * V_STAR ** 2)


def matched_alternative(p1, tau):
    """M2 with r = q tau^2 and the amplitude of the M1 parameter p1 (invariance (b, v) -> c(b, v), (q, r) -> (q, r)/c^2):
    q is rescaled by bisection on log q. None if infeasible (outside the domain or divergent)."""
    target = amplitude(p1)
    if target is None:
        return None

    def amp(q):
        return amplitude(dict(p1, q=q, r=q * tau * tau))

    # a divergent path at small q means an amplitude above BIG, i.e. above the target (treated as "too large")
    lo, hi = np.log(1e-6), np.log(BOUNDS["q"][1])
    a_lo, a_hi = amp(np.exp(lo)), amp(np.exp(hi))
    if a_hi is None or a_hi > target or (a_lo is not None and a_lo < target):
        return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        a = amp(np.exp(mid))
        lo, hi = (mid, hi) if (a is None or a > target) else (lo, mid)
    q = float(np.exp(0.5 * (lo + hi)))
    p2 = dict(p1, q=q, r=q * tau * tau)
    if p2["r"] > BOUNDS["r"][1]:
        return None
    return p2


# ----------------------------------------------------------------------------- adequacy statistics (protocol D1)

def _acf(x, k):
    x = x[np.isfinite(x)]
    if len(x) <= k + 2:
        return np.nan
    x = x - x.mean()
    return float(np.sum(x[k:] * x[:-k]) / np.sum(x * x))


def half_cycles(t, b):
    sm = pd.Series(b).rolling(13, center=True).mean().to_numpy()
    ok = np.isfinite(sm)
    tt, ss = t[ok], sm[ok]
    sgn = np.sign(ss)
    cross = [i for i in range(1, len(ss)) if sgn[i] != sgn[i - 1] and sgn[i] != 0]
    kept = []
    for i in cross:
        if not kept or tt[i] - tt[kept[-1]] >= 3.0:
            kept.append(i)
    out = []
    for i0, i1 in zip(kept[:-1], kept[1:]):
        seg = np.abs(ss[i0:i1])
        j = int(np.argmax(seg))
        out.append(dict(max=float(seg[j]), dur=float(tt[i1] - tt[i0]), rise=float(tt[i0 + j] - tt[i0]),
                        fall=float(tt[i1] - tt[i0 + j])))
    return out


def adequacy_stats(p, A, yb, ya):
    """Innovation statistics under the fitted parameter p, cycle shape of b and annual a-b coupling (protocol D1)."""
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    ll, ib, ia = loglik(p, B, innovations=True)
    if ll is None:
        return None
    s = {}
    for name, z in (("b", ib), ("a", ia)):
        z = z[np.isfinite(z)]
        s[f"sd_{name}"] = float(np.std(z))
        s[f"kurt_{name}"] = float(np.mean((z - z.mean()) ** 4) / np.var(z) ** 2 - 3)
        for k in (1, 2, 6, 13):
            s[f"acf{k}_{name}"] = _acf(z, k)
    t = A["t"]
    mb = A["hb_ok"]
    hc = half_cycles(t[mb], yb[mb])
    s.update(cyc_max_mean=np.nan, cyc_max_sd=np.nan, cyc_dur=np.nan, cyc_rise_fall=np.nan, cyc_corr_max_rise=np.nan)
    if len(hc) >= 3:
        mx = np.array([h["max"] for h in hc])
        rise = np.array([h["rise"] for h in hc])
        fall = np.array([h["fall"] for h in hc])
        s.update(cyc_max_mean=float(mx.mean()), cyc_max_sd=float(mx.std()), cyc_dur=float(np.mean([h["dur"] for h in hc])),
                 cyc_rise_fall=float(np.mean(rise / np.maximum(fall, 1e-6))),
                 cyc_corr_max_rise=float(np.corrcoef(mx, rise)[0, 1]))
    yr = np.floor(t).astype(int)
    df = pd.DataFrame(dict(yr=yr, b=np.where(mb, yb, np.nan), a=np.where(A["ha"] == 1, ya, np.nan)))
    g = df.groupby("yr").agg(b=("b", "mean"), nb=("b", "count"), a=("a", "mean"), na=("a", "count"))
    g = g[g.nb >= 13]
    bdot = (g.b.shift(-1) - g.b.shift(1)) / 2.0
    both = g.na >= 1
    s["coup_sd_ratio"] = float(g.a[both].std() / g.b[both].std())
    m = both & bdot.notna()
    s["coup_corr_a_bdot"] = float(np.corrcoef(g.a[m], bdot[m])[0, 1])
    best, lag = -2.0, 0
    for L in range(-6, 7):
        x = pd.concat([g.a, g.b.shift(-L)], axis=1).dropna()
        x = x[x.index.isin(g.index[both])]
        if len(x) > 10:
            c = np.corrcoef(x.iloc[:, 0], x.iloc[:, 1])[0, 1]
            if c > best:
                best, lag = c, L
    s["coup_lag"] = float(lag)
    return s


def _z(x, M):
    """z of x against the columns of M using the defined values only; sd = 0: z = 0 if x equals the constant exactly, else
    inf; x undefined: inf (an undefined statistic is an observed discrepancy, not silently dropped)."""
    out = np.empty(M.shape[1])
    for j in range(M.shape[1]):
        col = M[:, j][np.isfinite(M[:, j])]
        if not np.isfinite(x[j]) or len(col) == 0:
            out[j] = np.inf
            continue
        mu, sd = col.mean(), col.std(ddof=1) if len(col) > 1 else 0.0
        out[j] = (x[j] - mu) / sd if sd > 0 else (0.0 if np.all(col == x[j]) else np.inf)
    return out


def _kept(M):
    return [j for j in range(M.shape[1]) if np.mean(~np.isfinite(M[:, j])) <= 0.05]


def joint_maxz(obs, reps):
    """Protocol D1 (rev. 6): fixed list of statistics (those emitted by adequacy_stats); a statistic undefined in more than
    5% of the reference replicates is dropped and listed; for the kept ones an undefined value gives |z| = inf. Z = max|z|;
    threshold = 95% quantile of Z of each replicate against the others, with the same dropping rule applied to the others
    (leave one out). A non-finite threshold (or fewer than 20 replicates) makes the criterion "non calibrato": adequate is
    False and calibrated False. Returns (Z_obs, threshold, adequate, per-statistic z, dropped, calibrated)."""
    keys = sorted(set(obs) | set().union(*[set(r) for r in reps])) if reps else sorted(obs)
    R = np.array([[np.nan if r.get(k) is None else r.get(k, np.nan) for k in keys] for r in reps], float).reshape(
        len(reps), len(keys))
    if len(R) < 20:
        return np.inf, np.nan, False, {}, [], False
    keep = _kept(R)
    dropped = [k for j, k in enumerate(keys) if j not in keep]
    xo = np.array([np.nan if obs.get(k) is None else obs.get(k, np.nan) for k in keys], float)
    zo = _z(xo[keep], R[:, keep])
    zl = []
    for i in range(len(R)):
        M = np.delete(R, i, axis=0)
        kk = _kept(M)
        zl.append(float(np.max(np.abs(_z(R[i, kk], M[:, kk])))) if kk else np.inf)
    thr = float(np.quantile(zl, 0.95)) if np.all(np.isfinite(np.sort(zl)[:int(np.ceil(0.95 * len(zl)))])) else np.inf
    calibrated = bool(np.isfinite(thr))
    Z = float(np.max(np.abs(zo))) if len(zo) else np.inf
    return Z, thr, bool(calibrated and Z <= thr), {keys[j]: float(v) for j, v in zip(keep, zo)}, dropped, calibrated


# ----------------------------------------------------------------------------- selftest

def synthetic_truth():
    """Previous S25 medians (Codex audit) with OU discrepancies: a synthetic truth for tests only."""
    return dict(k=0.0636, mu=0.3208, Om=1.3337, sig=0.2633, lam=0.2548, q=0.00423, r=0.0, sb=0.5, lb=0.3, sa=0.05, la=0.3)


def selftest():
    data = events()
    A = arrays(data)
    p = synthetic_truth()
    (yb, ya), rep = simulate_family(p, data, DRY_SEED, 0)
    assert not rep and np.isfinite(yb[A["hb_ok"]]).all() and np.isfinite(ya[A["ha"] == 1]).all()
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    l1 = loglik(p, B)
    l2 = loglik(dict(p, r=0.0), B)
    assert l1 is not None and l1 == l2                                       # M2 with r = 0 is M1
    assert loglik(p, B) == l1                                                # reproducible
    import importlib
    global DT_FILTER
    saved = DT_FILTER
    DT_FILTER = saved / 2
    lh = loglik(p, B)
    DT_FILTER = saved
    assert abs(lh - l1) < 0.5, (lh, l1)                                      # halved step
    # harmonic identity of the note (Codex): exact
    A_, w = 10.0, 2 * np.pi / 11
    tt = np.linspace(0, 30, 1000)
    bb, vv = A_ * np.sin(w * tt), A_ * w * np.cos(w * tt)
    q, tau = 0.004, 1.5
    C = 1 + q * tau ** 2 * w ** 2 * A_ ** 2
    assert np.allclose(1 + q * (bb ** 2 + tau ** 2 * vv ** 2), C + q * (1 - tau ** 2 * w ** 2) * bb ** 2)
    # the true parameter has a higher quasi-likelihood than a clearly wrong one
    assert loglik(dict(p, q=0.05), B) < l1 and loglik(dict(p, Om=1.9), B) < l1
    # matched alternative keeps the amplitude
    a1 = amplitude(p)
    p2 = matched_alternative(p, 2.0)
    assert p2 is not None and abs(amplitude(p2) - a1) < 0.02 * a1 and np.isclose(p2["r"], p2["q"] * 4)
    # adequacy statistics are finite and the joint criterion accepts a replicate of the same model
    s = adequacy_stats(p, A, yb, ya)
    assert s is not None and all(np.isfinite(v) for v in s.values()), s
    del importlib
    rng = np.random.default_rng(3)
    reps = [dict(x=rng.normal(), y=rng.normal(), w=np.nan if i < 3 else rng.normal(), c=1.0) for i in range(200)]
    Z, thr, ok, z, dropped, _ = joint_maxz(dict(x=0.1, y=-0.2, w=0.0, c=1.0), reps)
    assert ok and dropped == [] and thr > 1.5 and z["c"] == 0.0
    assert not joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=1.0 + 1e-12), reps)[2]          # exact equality for a constant
    assert joint_maxz(dict(x=0.0), reps[:10])[5] is False                              # too few replicates
    infs = [dict(r, x=np.inf) if i < 8 else r for i, r in enumerate(reps)]          # 4% undefined: kept
    Zi, ti, oki, _, _, cali = joint_maxz(dict(x=np.inf, y=0.0, w=0.0, c=1.0), infs)
    assert not oki and cali and np.isfinite(ti) and not np.isfinite(Zi)
    infs = [dict(r, x=np.inf) if i < 10 else r for i, r in enumerate(reps)]         # 5%: threshold not finite
    Zi, ti, oki, _, _, cali = joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=1.0), infs)
    assert (not cali and not oki) or np.isfinite(ti)
    assert not joint_maxz(dict(x=6.0, y=0.0, w=0.0, c=1.0), reps)[2]                 # far observation rejected
    assert not joint_maxz(dict(x=0.0, y=0.0, w=np.nan, c=1.0), reps)[2]              # undefined observed -> inadequate
    assert not joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=2.0), reps)[2]                 # constant statistic, different value
    reps2 = [dict(r, w=np.nan) if i < 20 else r for i, r in enumerate(reps)]
    assert joint_maxz(dict(x=0.0, y=0.0, w=np.nan, c=1.0), reps2)[4] == ["w"]        # >5% undefined -> dropped, listed
    print("D selftest OK", dict(ll=round(l1, 2), ll_half_step=round(lh, 2), amplitude=round(a1, 3), q_alt_tau2=p2["q"],
                                delta_star_tau2=round(delta_star(p2), 4), n_stats=len(s)))


def pf_loglik(p, A, n_part=4000, seed=DRY_SEED + 900):
    """Bootstrap particle filter (numpy), D0 comparison only (descriptive): same model, observation law and initial law as
    the C filter; systematic resampling at every event."""
    rng = np.random.default_rng(seed)
    t, J = A["t"], len(A["sdc"])
    first = int(np.flatnonzero(A["hb"])[0])
    b = A["yb"][first] + np.sqrt(SIGMA_B ** 2 + 100.0) * rng.standard_normal(n_part)
    v = 5.0 * rng.standard_normal(n_part)
    ub = p["sb"] * rng.standard_normal(n_part)
    ua = p["sa"] * rng.standard_normal(n_part)
    c = 1.0 + A["sdc"][None, :] * rng.standard_normal((n_part, J))
    ll = 0.0
    for i in range(len(t)):
        h = t[i] - t[i - 1] if i else 0.0
        if h > 0:
            ns = int(np.ceil(h / DT_SIM))
            dt = h / ns
            for _ in range(ns):
                xi = p["Om"] * p["sig"] * np.sqrt(dt) * rng.standard_normal(n_part)
                den = 1 + p["q"] * b * b + p["r"] * v * v
                f1b, f1v = v, -p["k"] * p["Om"] * b + (p["mu"] / den - p["lam"]) * v
                bp, vp = b + dt * f1b, v + dt * f1v + xi
                den = 1 + p["q"] * bp * bp + p["r"] * vp * vp
                f2b, f2v = vp, -p["k"] * p["Om"] * bp + (p["mu"] / den - p["lam"]) * vp
                b, v = b + 0.5 * dt * (f1b + f2b), v + 0.5 * dt * (f1v + f2v) + xi
            fb, fa = np.exp(-h / p["lb"]), np.exp(-h / p["la"])
            ub = fb * ub + p["sb"] * np.sqrt(1 - fb * fb) * rng.standard_normal(n_part)
            ua = fa * ua + p["sa"] * np.sqrt(1 - fa * fa) * rng.standard_normal(n_part)
        lw = np.zeros(n_part)
        if A["hb"][i]:
            lw += -0.5 * (np.log(2 * np.pi * SIGMA_B ** 2) + (A["yb"][i] - b - ub) ** 2 / SIGMA_B ** 2)
        if A["ha"][i]:
            cj = c[:, A["blk"][i]] if A["blk"][i] >= 0 else 1.0
            s2 = A["sda"][i] ** 2
            lw += -0.5 * (np.log(2 * np.pi * s2) + (A["ya"][i] - cj * v / p["Om"] - ua) ** 2 / s2)
        if A["hb"][i] or A["ha"][i]:
            m = lw.max()
            w = np.exp(lw - m)
            ll += m + np.log(w.mean())
            w /= w.sum()
            idx = np.minimum(np.searchsorted(np.cumsum(w), (rng.random() + np.arange(n_part)) / n_part), n_part - 1)
            b, v, ub, ua, c = b[idx], v[idx], ub[idx], ua[idx], c[idx]
    return float(ll)


def d0_checks(out):
    """D0 (protocol § 5): parameter recovery for M1 and M2 on synthetic records of the real observation grid, and the
    descriptive comparison of the unscented filter with a particle filter on 5 records. Synthetic only."""
    data, A = _data()
    p1 = synthetic_truth()
    p2 = matched_alternative(p1, 3.0)
    res = dict(truth_M1=p1, truth_M2=p2, recovery=[], ukf_vs_pf=[])
    for name, p, model in (("M1", p1, "M1"), ("M2", p2, "M2")):
        for r in range(2):
            (yb, ya), _ = simulate_family(p, data, DRY_SEED + 100 + 10 * (name == "M2") + r, 0)
            B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
            fp = fit_pair(B)
            res["recovery"].append(dict(truth=name, r=r, Lam=fp["Lam"], fit_M1=fp["f1"]["p"], fit_M2=fp["f2"]["p"],
                                        stable=[fp["f1"]["stable"], fp["f2"]["stable"]],
                                        ll_true=loglik(p, B), ll_M1=fp["f1"]["ll"], ll_M2=fp["f2"]["ll"]))
    for r in range(5):
        p = p1 if r < 3 else p2
        (yb, ya), _ = simulate_family(p, data, DRY_SEED + 200 + r, 0)
        B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
        lu, lpf = loglik(p, B), [pf_loglik(p, B, seed=DRY_SEED + 900 + s) for s in range(3)]
        res["ukf_vs_pf"].append(dict(r=r, truth="M1" if r < 3 else "M2", ukf=lu, pf=lpf, pf_mean=float(np.mean(lpf)),
                                     pf_sd=float(np.std(lpf, ddof=1)), diff=float(lu - np.mean(lpf))))
    (out / "D0_CHECKS.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    for x in res["recovery"]:
        print(x["truth"], x["r"], "Lam", round(x["Lam"], 2), "q", round(x["fit_M2"]["q"], 4), "r", round(x["fit_M2"]["r"], 4),
              "stable", x["stable"])
    for x in res["ukf_vs_pf"]:
        print("UKF-PF", x["truth"], round(x["ukf"], 2), round(x["pf_mean"], 2), "+-", round(x["pf_sd"], 2))
    return res


def timing():
    data = events()
    A = arrays(data)
    p = synthetic_truth()
    (yb, ya), _ = simulate_family(p, data, DRY_SEED, 1)
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    t0 = time.time()
    for _ in range(20):
        loglik(p, B)
    tl = (time.time() - t0) / 20
    t0 = time.time()
    simulate(p, data, DRY_SEED + 2)
    ts = time.time() - t0
    t0 = time.time()
    f = fit("M1", B, n_starts=2)
    tf = time.time() - t0
    print(json.dumps(dict(loglik_s=tl, simulate_s=ts, fit_M1_2starts_s=tf, iterations=f["iterations"],
                          fit_ll=f["ll"], true_ll=loglik(p, B)), default=float))


# ----------------------------------------------------------------------------- stages D1 and D1b

def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None, None]
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return [ph, max(0.0, c - h), min(1.0, c + h)]


def _jsonl(path):
    return [json.loads(l) for l in path.read_text().splitlines()] if path.is_file() else []


def _run_tasks(path, tasks, worker, procs):
    done = {r["key"] for r in _jsonl(path)}
    todo = [x for x in tasks if x["key"] not in done]
    print(f"{path.name}: {len(done)} done, {len(todo)} to run", flush=True)
    t0 = time.time()
    with Pool(procs) as pool, path.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(worker, todo, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            if (i + 1) % 20 == 0:
                print(f"  {i + 1}/{len(todo)} in {time.time() - t0:.0f} s", flush=True)
    return _jsonl(path)


_DATA = {}


def _data():
    if "d" not in _DATA:
        _DATA["d"] = events()
        _DATA["A"] = arrays(_DATA["d"])
    return _DATA["d"], _DATA["A"]


def _d1_worker(task):
    data, A = _data()
    (y, replaced) = simulate_family(task["p"], data, task["seed0"], task["r"])
    out = dict(key=task["key"], r=task["r"], replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    yb, ya = y
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    f = fit("M1", B)
    out.update(diverged=False, ok=f["ok"], stable=f["stable"], ll=f["ll"], p=f["p"], n_failed=f["n_failed"])
    if f["ok"]:
        out["stats"] = adequacy_stats(f["p"], A, yb, ya)
    return out


def d1(out, obs, procs, limit=None):
    """D1 (protocol § 5): M1 on the observed record, adequacy against 200 simulated-and-refitted records. No M2."""
    out.mkdir(parents=True, exist_ok=True)
    data, A = _data()
    yb, ya = obs
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    fobs_path = out / "D1_OBS_FIT.json"
    if fobs_path.is_file():
        f = json.loads(fobs_path.read_text())
    else:
        f = fit("M1", B)
        f = dict(f, stats=adequacy_stats(f["p"], A, yb, ya) if f["ok"] else None)
        fobs_path.write_text(json.dumps(f, indent=1, default=float) + "\n")
    if not f["ok"]:
        raise SystemExit("D1: observed M1 fit failed")
    n = N_D1 if limit is None else min(limit, N_D1)
    tasks = [dict(key=f"d1:{r}", p=f["p"], seed0=SEEDS["d1"], r=r) for r in range(n)]
    reps = _run_tasks(out / "D1_REPLICATES.jsonl", tasks, _d1_worker, procs)
    good = [x for x in reps if not x.get("diverged") and x.get("ok") and x.get("stats")]
    n_fail = sum(1 for x in reps if x.get("diverged") or not x.get("ok"))
    n_unst = sum(1 for x in good if not x["stable"])
    Z, thr, adequate, z, dropped, crit_cal = joint_maxz(f["stats"], [x["stats"] for x in good])
    res = dict(stage="D1", observed_fit=dict(p=f["p"], ll=f["ll"], stable=f["stable"], at_bound=f.get("at_bound")),
               amplitude=amplitude(f["p"]), replicates=len(reps), failed=n_fail, unstable=n_unst,
               replaced=sum(1 for x in reps if x.get("replaced")),
               Z_obs=Z, Z_threshold=thr, z=z, statistics_dropped=dropped, adequate=adequate,
               criterion_calibrated=crit_cal,
               divergence_ok=bool(sum(1 for x in reps if x.get("replaced")) <= 0.05 * len(reps)),
               calibrated=bool(n_fail <= 0.05 * len(reps) and n_unst <= 0.10 * max(len(good), 1) and crit_cal
                               and sum(1 for x in reps if x.get("replaced")) <= 0.05 * len(reps)),
               note="solo M1; nessun fit di M2 né Λ sui dati osservati in D1")
    res["proceed"] = bool(res["adequate"] and res["calibrated"])
    (out / "D1_ADEQUACY.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: res[k] for k in ("adequate", "calibrated", "Z_obs", "Z_threshold", "failed", "unstable",
                                          "proceed")}, default=float))
    return res


def _pair_worker(task):
    data, A = _data()
    (y, replaced) = simulate_family(task["p"], data, task["seed0"], task["r"])
    out = dict(key=task["key"], fam=task["fam"], r=task["r"], replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    yb, ya = y
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    fp = fit_pair(B, seed=task.get("sobol", SEEDS["sobol"]))
    out.update(diverged=False, ok=fp["ok"], Lam=fp["Lam"], Lam_negative=fp.get("Lam_negative"),
               stable1=fp["f1"]["stable"] if fp["f1"] else None, stable2=fp["f2"]["stable"] if fp["f2"] else None,
               p1=fp["f1"]["p"] if fp["f1"] else None, p2=fp["f2"]["p"] if fp["f2"] else None)
    if fp["ok"] and task.get("stats"):
        out["stats1"] = adequacy_stats(fp["f1"]["p"], A, yb, ya)
        if task["fam"].startswith("alt"):
            out["stats2"] = adequacy_stats(fp["f2"]["p"], A, yb, ya)
    return out


def _stab_worker(task):
    data, A = _data()
    (y, _) = simulate_family(task["p"], data, task["seed0"], task["r"])
    yb, ya = y
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    fp = fit_pair(B, seed=SEEDS["sobol_obs2"])
    return dict(key=task["key"], Lam2=fp["Lam"], ok=fp["ok"])


def d1b_families(out, limit=None):
    d1r = json.loads((out / "D1_ADEQUACY.json").read_text())
    p1 = d1r["observed_fit"]["p"]
    reps = [x for x in _jsonl(out / "D1_REPLICATES.jsonl") if x.get("ok") and not x.get("diverged")]
    qs = np.array([x["p"]["q"] for x in reps])
    pert = {}
    for name, qq in (("pert_lo", 0.10), ("pert_hi", 0.90)):
        target = np.quantile(qs, qq, method="lower" if qq < 0.5 else "higher")
        pert[name] = reps[int(np.argmin(np.abs(qs - target)))]["p"]
    fams = [("cal", p1, SEEDS["cal"], N_CAL, False), ("ver", p1, SEEDS["ver"], N_VER, True),
            ("pert_lo", pert["pert_lo"], SEEDS["pert_lo"], N_PERT, False),
            ("pert_hi", pert["pert_hi"], SEEDS["pert_hi"], N_PERT, False)]
    alts = {}
    for j, tau in enumerate(TAU_ALT):
        p2 = matched_alternative(p1, tau)
        alts[f"alt{j}"] = dict(tau_yr=tau, p=p2, feasible=p2 is not None, delta_star=delta_star(p2) if p2 else None)
        if p2 is not None:
            fams.append((f"alt{j}", p2, SEEDS["alt"] + 1000 * j, N_ALT, True))
    tasks = []
    for fam, p, s0, n, stats in fams:
        n = n if limit is None else min(n, limit)
        tasks += [dict(key=f"{fam}:{r}", fam=fam, p=p, seed0=s0, r=r, stats=stats) for r in range(n)]
    return p1, pert, alts, tasks


def d1b(out, procs, limit=None):
    """D1b (protocol § 5): calibration, level checks, power of the whole sequence. No observed M2."""
    d1r = json.loads((out / "D1_ADEQUACY.json").read_text())
    if not d1r["proceed"]:
        raise SystemExit("D1b refused: D1 did not pass (model inadequate or not calibrated)")
    p1, pert, alts, tasks = d1b_families(out, limit)
    (out / "D1B_FAMILIES.json").write_text(json.dumps(dict(p1=p1, perturbed=pert, alternatives=alts), indent=1,
                                                      default=float) + "\n")
    rows = _run_tasks(out / "D1B_REPLICATES.jsonl", tasks, _pair_worker, procs)
    by = {}
    for x in rows:
        by.setdefault(x["fam"], []).append(x)
    good = {f: [x for x in v if x.get("ok") and not x.get("diverged")] for f, v in by.items()}
    lam_cal = np.array([x["Lam"] for x in good.get("cal", [])])
    thr = float(np.quantile(lam_cal, 0.95, method="higher")) if len(lam_cal) >= 20 else np.inf
    # stability refits of the alternative replicates above the threshold
    stab_tasks = []
    tmap = {x["key"]: x for x in tasks}
    for f in [f for f in good if f.startswith("alt")]:
        for x in good[f]:
            if x["Lam"] > thr:
                tk = tmap[x["key"]]
                stab_tasks.append(dict(key=x["key"], p=tk["p"], seed0=tk["seed0"], r=tk["r"]))
    stab = {x["key"]: x for x in _run_tasks(out / "D1B_STABILITY.jsonl", stab_tasks, _stab_worker, procs)}
    d1reps = [x["stats"] for x in _jsonl(out / "D1_REPLICATES.jsonl") if x.get("ok") and x.get("stats")]
    res = dict(stage="D1b", Lam_threshold=thr, families={})
    for f, v in by.items():
        g = good[f]
        n_bad = len(v) - len(g)
        unst = sum(1 for x in g if not (x["stable1"] and x["stable2"]))
        n_rep = sum(1 for x in v if x.get("replaced"))
        e = dict(records=len(v), failed=n_bad, unstable=unst, replaced=n_rep, fits_ok=len(g),
                 divergence_ok=bool(n_rep <= 0.05 * len(v)),
                 calibrated=bool(len(g) > 0 and n_bad <= 0.05 * len(v) and unst <= 0.10 * max(len(g), 1)
                                 and n_rep <= 0.05 * len(v)),
                 Lam_negative=sum(1 for x in g if x.get("Lam_negative")))
        if f != "cal":
            k = sum(1 for x in g if x["Lam"] > thr)
            e["exceed"] = wilson(k, len(g))
        if f in ("ver", "pert_lo", "pert_hi"):
            e["level_ok"] = bool(e["exceed"][2] is not None and e["exceed"][2] <= 0.10)
        if f == "ver":
            rej = [not joint_maxz(x["stats1"], d1reps)[2] for x in g if x.get("stats1")]
            if not rej:
                rej = [True]
            e["adequacy_rejection"] = wilson(sum(rej), len(rej))
            e["adequacy_check"] = ("troppo severo" if e["adequacy_rejection"][2] > 0.10 else
                                   "inefficace" if sum(rej) == 0 else "ok")
        if f.startswith("alt"):
            if not e["divergence_ok"]:
                e["status"] = "irrealizzabile (più del 5% di simulazioni divergenti)"
            seq = 0
            for x in g:
                if not x.get("stats1") or not x.get("stats2"):
                    continue
                m1ok = joint_maxz(x["stats1"], d1reps)[2]
                others = [y["stats2"] for y in g if y is not x and y.get("stats2")]
                m2ok = joint_maxz(x["stats2"], others)[2]
                st = stab.get(x["key"])
                stable_lam = bool(st and st["ok"] and abs(st["Lam2"] - x["Lam"]) <= 0.5)
                seq += bool(m1ok and x["Lam"] > thr and stable_lam and m2ok)
            e.update(alts[f], power_lambda=e["exceed"], power_sequence=wilson(seq, len(g)))
        res["families"][f] = e
    fam = res["families"]
    res["calibrated"] = bool(all(f in fam and fam[f]["calibrated"] and fam[f]["level_ok"]
                                 for f in ("ver", "pert_lo", "pert_hi")) and "cal" in fam and fam["cal"]["calibrated"]
                             and np.isfinite(thr))
    feas = [f for f in fam if f.startswith("alt") and fam[f]["divergence_ok"]]
    if not feas:
        res["power"] = dict(status="potenza non valutabile (tutte le alternative irrealizzabili)")
    else:
        big = [f for f in feas if fam[f]["delta_star"] >= 0.20]
        chosen = min(big, key=lambda f: fam[f]["tau_yr"]) if big else max(feas, key=lambda f: fam[f]["delta_star"])
        res["power"] = dict(alternative=chosen, delta_star=fam[chosen]["delta_star"], tau_yr=fam[chosen]["tau_yr"],
                            delta_star_at_least_20=bool(big), power_sequence=fam[chosen]["power_sequence"],
                            family_calibrated=fam[chosen]["calibrated"],
                            adequate=bool(fam[chosen]["calibrated"] and fam[chosen]["power_sequence"][1] is not None
                                          and fam[chosen]["power_sequence"][1] >= 0.80))
    res["alternatives_infeasible"] = [k for k, v in alts.items() if not v["feasible"]]
    res["note"] = "nessun fit di M2 né Λ sui dati osservati in D1b"
    (out / "D1B_SUMMARY.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(dict(calibrated=res["calibrated"], threshold=thr, power=res["power"]), default=float))
    return res


# ----------------------------------------------------------------------------- stages D2 and D2b (second receipt)

RECEIPT2 = OUT / "FREEZE_D2.json"


def _d2b_worker(task):
    data, A = _data()
    (y, replaced) = simulate_family(task["p"], data, task["seed0"], task["r"])
    out = dict(key=task["key"], r=task["r"], replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    yb, ya = y
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    f = fit("M2", B)
    out.update(diverged=False, ok=f["ok"], stable=f["stable"], p=f["p"])
    if f["ok"]:
        out["stats"] = adequacy_stats(f["p"], A, yb, ya)
    return out


def d2(out, obs, procs, limit=None):
    """D2 (protocol § 5): the single observed comparison, then D2b (adequacy of M2) only if Lambda_obs > Lambda*."""
    d1r = json.loads((out / "D1_ADEQUACY.json").read_text())
    s1b = json.loads((out / "D1B_SUMMARY.json").read_text())
    if not (d1r["proceed"] and s1b["calibrated"]):
        raise SystemExit("D2 refused: D1 or the D1b verifications did not pass")
    with (out / "D2_STARTED").open("x") as fh:
        fh.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    data, A = _data()
    yb, ya = obs
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    f1 = json.loads((out / "D1_OBS_FIT.json").read_text())
    f2 = fit("M2", B, extra_starts=[dict(f1["p"], r=0.0)])
    lam = max(2 * (f2["ll"] - f1["ll"]), 0.0)
    again = fit_pair(B, seed=SEEDS["sobol_obs2"])
    stable = bool(again["ok"] and abs(again["Lam"] - lam) <= 0.5)
    thr = s1b["Lam_threshold"]
    pw = s1b["power"]
    power_ok = bool(pw.get("adequate"))
    res = dict(stage="D2", Lam_obs=lam, Lam_threshold=thr, Lam_stability_refit=again["Lam"], Lam_stable=stable,
               M2_fit=dict(p=f2["p"], ll=f2["ll"], stable=f2["stable"], at_bound=f2.get("at_bound")),
               M1_ll=f1["ll"], power=pw, delta_star_obs=delta_star(f2["p"]),
               tau_internal_diagnostic_yr=float(np.sqrt(f2["p"]["r"] / f2["p"]["q"])) if f2["p"]["q"] > 0 else None,
               tau_note="valore interno, diagnostico: τ si pubblica solo da D3 (copertura verificata)",
               aic_bic=dict(dAIC=2 * 1 - lam, dBIC=np.log(int(A["hb"].sum() + A["ha"].sum())) - lam))
    if not stable:
        res["reading"] = "Λ osservato instabile: nessun verdetto"
    elif lam <= thr:
        res["reading"] = ("dipendenza dal tasso non rilevata (potenza adeguata)" if power_ok
                          else "non decidibile per potenza")
    else:
        n = 100 if limit is None else min(100, limit)
        tasks = [dict(key=f"d2b:{r}", p=f2["p"], seed0=SEEDS["d2b"], r=r) for r in range(n)]
        reps = _run_tasks(out / "D2B_REPLICATES.jsonl", tasks, _d2b_worker, procs)
        good = [x for x in reps if x.get("ok") and x.get("stats")]
        Z, zthr, ok2, z, dropped, ccal = joint_maxz(adequacy_stats(f2["p"], A, yb, ya), [x["stats"] for x in good])
        res["D2b"] = dict(replicates=len(reps), good=len(good), Z_obs=Z, Z_threshold=zthr, adequate=ok2, z=z,
                          statistics_dropped=dropped, criterion_calibrated=ccal)
        if not ok2:
            res["reading"] = "Λ oltre soglia, M2 inadeguato: nessun verdetto"
        elif power_ok:
            res["reading"] = "dipendenza dal tasso rilevata nella famiglia M-AQ (D3 per τ)"
        else:
            res["reading"] = "Λ oltre soglia, non decidibile per potenza"
    (out / "D2_FIT.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False) + "\n")
    print(json.dumps({k: res[k] for k in ("Lam_obs", "Lam_threshold", "Lam_stable", "reading")}, default=float,
                     ensure_ascii=False))
    return res


def freeze2(approval):
    verify_receipt()
    if not approval.strip():
        raise SystemExit("D2 freeze requires an approval")
    with RECEIPT2.open("x") as fh:
        json.dump(dict(stage="EQ8_D_DYNAMO_D2", approval=approval, first_receipt_sha256=sha(RECEIPT),
                       code_sha256=sha(Path(__file__).resolve()), c_sha256=sha(CSRC)), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


# ----------------------------------------------------------------------------- freeze, dry

def inputs():
    return [PROTOCOL, CSRC, Path(__file__).resolve()] + [MWO / v for v in INPUTS.values()]


def freeze(approval):
    if not PROTOCOL.is_file() or not approval.strip():
        raise SystemExit("D freeze requires the final protocol and an approval")
    check_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_D_DYNAMO_D1_D1B", approval=approval, seeds=SEEDS,
                       sha256={str(p): sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def verify_receipt(second=False):
    """First receipt: protocol, inputs and (for D1/D1b) the code. With second=True the code is checked against the second
    receipt (D2 code reviewed after D1b), protocol and inputs still against the first."""
    if not RECEIPT.is_file():
        raise SystemExit("D refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    now = {str(p): sha(p) for p in inputs()}
    code = {str(CSRC), str(Path(__file__).resolve())}
    if r.get("stage") != "EQ8_D_DYNAMO_D1_D1B" or any(r["sha256"].get(k) != v for k, v in now.items()
                                                      if not (second and k in code)):
        raise SystemExit("D refused: receipt or fingerprints differ")
    if second:
        if not RECEIPT2.is_file():
            raise SystemExit("D2 refused: no second receipt")
        r2 = json.loads(RECEIPT2.read_text())
        if (r2.get("first_receipt_sha256") != sha(RECEIPT) or r2.get("code_sha256") != sha(Path(__file__).resolve())
                or r2.get("c_sha256") != sha(CSRC)):
            raise SystemExit("D2 refused: second receipt differs")
    check_inputs()


def observed():
    data = events(read_values=True)
    return data["ev"].yb.to_numpy(), data["ev"].ya.to_numpy()


def dry(out, procs, limit):
    """Whole D1 + D1b on a synthetic 'observed' record (S25 medians, seed outside the registry), outside results/."""
    if out.resolve().is_relative_to(OUT.resolve().parent):
        raise SystemExit("dry run must be written outside results/")
    data, _ = _data()
    (yb, ya), _ = simulate_family(synthetic_truth(), data, DRY_SEED, 7)
    r1 = d1(out, (yb, ya), procs, limit)
    if r1["proceed"]:
        d1b(out, procs, limit)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=("selftest", "timing", "d0", "dry", "freeze", "d1", "d1b", "freeze2", "d2"))
    ap.add_argument("--out", type=Path)
    ap.add_argument("--procs", type=int, default=14)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "timing":
        timing()
    elif a.stage == "d0":
        out = a.out or Path("/tmp/eq8_d_d0")
        out.mkdir(parents=True, exist_ok=True)
        d0_checks(out)
    elif a.stage == "dry":
        dry(a.out or Path("/tmp/eq8_d_dry"), a.procs, a.limit)
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "d1":
        verify_receipt()
        d1(OUT, observed(), a.procs)
    elif a.stage == "d1b":
        verify_receipt()
        d1b(OUT, a.procs)
    elif a.stage == "freeze2":
        freeze2(a.approval)
    elif a.stage == "d2":
        verify_receipt(second=True)
        d2(OUT, observed(), a.procs)


if __name__ == "__main__":
    main()
