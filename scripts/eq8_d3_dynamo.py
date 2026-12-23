#!/usr/bin/env python3
"""Equation (8), dynamo fit D3-R (docs/PROTOCOL_EQ8_D3.md, frozen copy of the reviewed draft): third model family, a
declared extension of the note, new and separate from D-L and M-AQ (programme § 31). Dynamics and closure of D-L (the
literal Eqs. 1-2 of the note on the BL source, D-L rev. 6); observation law of M-AQ rev. 3 (kappa factors of the white sd's,
long and short OU discrepancies for b and a) with contaminated-normal white errors for b and a (pi, nu), filtered with a
two-component Gaussian sum collapsed by moments (scripts/eq8_d3_filter.c, new). Post hoc and not blind.

Imported UNCHANGED: scripts/eq8_d_dynamo.py (data, blocks, statistics helpers), scripts/eq8_dl_dynamo.py (D-L dynamics on its
own C library: admissibility, long runs, linear modes, regime; writer and resumable runner; the admissibility and matching
seeds are replaced at run time by the D3 seeds, the file is not modified), scripts/eq8_maq_dynamo.py (joint criterion with the
constant-statistic fix, D1b decision rules and their tests, kurtosis). SIGNED_CR_FINAL is only the observation of b.

  selftest | timing | d0 --out DIR [--parts ...] | dry --out DIR | freeze --approval TEXT | d1 | d1b
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import ctypes  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import minimize  # noqa: E402
from scipy.stats import qmc  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eq8_d_dynamo as D  # noqa: E402  (data, blocks, statistics helpers; imported, not modified)
import eq8_dl_dynamo as DL  # noqa: E402  (D-L dynamics, writer, runner; imported, not modified)
import eq8_maq_dynamo as MAQ  # noqa: E402  (joint criterion, D1b rules; imported, not modified)

BL = D.BL
PROTOCOL = BL / "docs/PROTOCOL_EQ8_D3.md"
OUT = BL / "results/EQ8_D3"
RECEIPT = OUT / "FREEZE_D3.json"
CSRC = BL / "scripts/eq8_d3_filter.c"
SIGMA_B = D.SIGMA_B
NST = DL.NST                                   # 4 Erlang stages (D-L primary)
DT_FILTER, DT_SIM = DL.DT_FILTER, DL.DT_SIM
SPIN, BURN, B0 = DL.SPIN, DL.BURN, DL.B0
AMP_GRID, AMP_BISECT, AMP_TOL = DL.AMP_GRID, DL.AMP_BISECT, DL.AMP_TOL
TAU_ALT = DL.TAU_ALT

DYN = ("al0", "om", "ta", "tb", "tbl", "tom", "q", "r", "sig")
OU = MAQ.OU                                    # sub, lub, swb, lwb, sua, lua, swa, lwa
KAPPA_A, KAPPA_OF_BLOCK, KAPPA = MAQ.KAPPA_A, MAQ.KAPPA_OF_BLOCK, MAQ.KAPPA
MIX = ("pib", "nub", "pia", "nua")
PARS = DYN + OU + KAPPA + MIX
# fit coordinates: D-L for the dynamics ((al0, om) as (log al0, log al0 om), omega bounds by penalty), M-AQ for the
# observation law, linear contamination probabilities (bound 0 reachable: pi = 0 is the Gaussian law) and log inflation
COORDS = dict(lal0=("log", 0.003, 0.5), lg=("log", 0.01, 2.0), ta=("log", 1.0, 30.0), tb=("log", 1.0, 30.0),
              tbl=("log", 0.5, 8.0), tom=("log", 0.5, 8.0), q=("lin", 0.0, 0.12), r=("lin", 0.0, 2.0),
              sig=("lin", 0.0, 1.5),
              **{k: MAQ.COORDS[k] for k in OU + KAPPA},
              pib=("lin", 0.0, 0.2), nub=("log", 1.5, 10.0), pia=("lin", 0.0, 0.2), nua=("log", 1.5, 10.0))
OM_BOUNDS = DL.OM_BOUNDS
FREE = {"M1": tuple(c for c in COORDS if c != "r"), "M2": tuple(COORDS)}
STRUCT_W = MAQ.STRUCT_W                        # (s_w,a, l_w,a, s_w,b, l_w,b) of the two structured restarts (M-AQ)
N_STARTS, MAX_STARTS = 4, 1024
FTOL, GTOL, MAXITER = 1e-10, 1e-6, 500
PENALTY, OM_PEN, OM_VIOL_TOL = 1e10, 1e6, 1e-6
STABLE_TOL = 0.5
LAM_TOL = 1.0
LAM_FAIL = DL.LAM_FAIL
SEEDS = dict(d1=44_900_000, cal=44_910_000, ver=44_920_000, pert_lo=44_925_000, pert_hi=44_927_000, alt=44_930_000,
             d2b=44_950_000, d3=44_960_000, cov=44_970_000, sobol=44_990_000, sobol_obs2=44_990_001)
ADM_SEED, AMP_SEED = 44_999_000, 44_998_000
REPLACE_OFFSET = 500
DRY_SEED = 90_895_000                         # selftest, timing and D0 records: 90_895_000-90_895_311; draws test 90_895_900
# selftest, timing and D0 (synthetic only) still use the registered Sobol (44_990_000), admissibility (44_999_000) and
# matching (44_998_000 + j) seeds, for those purposes and only on synthetic records; the dry run replaces all of them
DRY_SEEDS = {k: v - 44_900_000 + 90_800_000 for k, v in SEEDS.items()}   # dry run only: 90_800_000-90_890_001
DRY_ADM_SEED, DRY_AMP_SEED = 90_899_000, 90_898_000
N_D1, N_CAL, N_VER, N_PERT, N_ALT = 200, 200, 200, 200, 100

# run-time substitution in the imported D-L module (file unchanged): admissibility and matching use the D3 seeds
DL.ADM_SEED, DL.AMP_SEED = ADM_SEED, AMP_SEED


# ----------------------------------------------------------------------------- C library

def _lib():
    so = Path("/tmp") / f"eq8_d3_filter_{D.sha(CSRC)[:12]}.so"
    if not so.is_file():
        tmp = so.with_suffix(f".{os.getpid()}.so")
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(tmp), str(CSRC), "-lm"], check=True)
        os.replace(tmp, so)
    lib = ctypes.CDLL(str(so))
    Dp, I, c_int, c_dbl = ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_double
    lib.ukf_loglik.argtypes = [c_int, Dp, I, Dp, I, Dp, Dp, I, c_int, Dp, Dp, c_int, c_dbl, c_int, Dp, Dp, Dp]
    lib.ukf_loglik.restype = c_int
    lib.sim_latent.argtypes = [c_int, Dp, Dp, c_int, c_dbl, c_dbl, c_dbl, c_dbl, Dp, Dp, Dp, Dp]
    lib.sim_latent.restype = c_int
    lib.test_update_mix.argtypes = [c_int, Dp, Dp, Dp, c_dbl, c_dbl, c_dbl, c_dbl, c_dbl, c_dbl, Dp, Dp, Dp]
    lib.test_update_mix.restype = c_int
    return lib


LIB = None


def lib():
    global LIB
    if LIB is None:
        LIB = _lib()
    return LIB


_d, _i = D._d, D._i


def cpar(p):
    """C order: AL0 OMG TA TB TBL TOM Q R SIG, SUB LUB SWB LWB SUA LUA SWA LWA, SIGB = kappa_b sigma_b, PIB NUB PIA NUA."""
    return np.array([p[n] for n in DYN + OU] + [p["kb"] * SIGMA_B] + [p[n] for n in MIX], float)


def dl_view(p):
    """The D-L parameter dict of the same dynamics (the D-L observation entries are unused by its dynamics)."""
    return dict({k: p[k] for k in DYN}, sb=0.0, lb=1.0, sa=0.0, la=1.0)


# ----------------------------------------------------------------------------- data

_DATA = {}


def _data():
    """Events, blocks and arrays of the M-AQ draft driver, plus the kappa group of every a observation (as M-AQ)."""
    if "d" not in _DATA:
        data = D.events()
        A = D.arrays(data)
        names = data["ev"].a_block.to_numpy()
        unknown = set(names) - set(KAPPA_OF_BLOCK) - {""}
        if unknown:
            raise SystemExit(f"D3: no kappa group for blocks {unknown}")
        A["grp"] = np.array([KAPPA_A.index(KAPPA_OF_BLOCK[b]) if b else -1 for b in names], np.int32)
        A["block_name"] = names
        _DATA["d"], _DATA["A"] = data, A
    return _DATA["d"], _DATA["A"]


def sda_scaled(p, A):
    kap = np.array([p[k] for k in KAPPA_A])
    return np.where(A["grp"] >= 0, A["sda"] * kap[np.maximum(A["grp"], 0)], A["sda"])


def with_obs(A, yb, ya):
    return dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))


# ----------------------------------------------------------------------------- likelihood and simulators

def loglik(p, A, innovations=False, dt=None, noise_steps=0):
    n = len(A["t"])
    ll = ctypes.c_double(0.0)
    ib = np.full(n, np.nan) if innovations else None
    ia = np.full(n, np.nan) if innovations else None
    rc = lib().ukf_loglik(n, _d(A["t"]), _i(A["hb"]), _d(A["yb"]), _i(A["ha"]), _d(A["ya"]), _d(sda_scaled(p, A)),
                          _i(A["blk"]), len(A["sdc"]), _d(A["sdc"]), _d(cpar(p)), NST, DT_FILTER if dt is None else dt,
                          int(noise_steps), ctypes.byref(ll), _d(ib) if innovations else None,
                          _d(ia) if innovations else None)
    if rc != 0 or not np.isfinite(ll.value):
        return (None, None, None) if innovations else None
    return (ll.value, ib, ia) if innovations else ll.value


def sim_latent(p, t, z, dt=DT_SIM):
    n = len(t)
    a, b, v = np.empty(n), np.empty(n), np.empty(n)
    rc = lib().sim_latent(n, _d(t), _d(cpar(p)), NST, dt, SPIN, BURN, B0, _d(z), _d(a), _d(b), _d(v))
    return None if rc != 0 else (a, b, v)


_ADM = {}


def admissible(p, detail=False):
    """D-L rule (protocol § 2) on the D-L dynamics, with the D3 admissibility seed; cached on the dynamical parameters."""
    key = tuple(float(p[k]) for k in DYN)
    if key not in _ADM:
        if len(_ADM) > 20000:
            _ADM.clear()
        _ADM[key] = DL.admissible(dl_view(p), NST, detail=True)
    ok, det = _ADM[key]
    return (ok, dict(det)) if detail else ok


def regime(p):
    return DL.regime(dl_view(p), NST)


def leading_mode(p):
    return DL.leading_mode(dl_view(p), NST)


def long_run(p, j):
    return DL.long_run(dl_view(p), j, NST)


def contaminated(rng, n, pi, nu):
    """Standard normals scaled by nu with probability pi (contaminated normal, unit variance component 1)."""
    z = rng.standard_normal(n)
    u = rng.random(n)
    return np.where(u < pi, nu * z, z)


def simulate(p, data, seed):
    """One synthetic record: latent path (D-L), long and short OU discrepancies from stationarity, block scales once per
    record, contaminated-normal white noise with the kappa-scaled sd's. None if the latent path diverges."""
    _, A = _data()
    rng = np.random.default_rng(seed)
    t = A["t"]
    lat = sim_latent(p, t, rng.standard_normal(DL.n_noise(t)))
    if lat is None:
        return None
    a, b, _ = lat
    scales = 1.0 + data["sdc"] * rng.standard_normal(len(data["sdc"]))
    c = np.where(A["blk"] >= 0, scales[np.maximum(A["blk"], 0)], 1.0)
    disc = {}
    for s, ell in (("sub", "lub"), ("swb", "lwb"), ("sua", "lua"), ("swa", "lwa")):
        z0 = rng.standard_normal()
        disc[s] = MAQ.ou_path(t, p[s], p[ell], z0, rng.standard_normal(len(t)))
    eb = contaminated(rng, len(t), p["pib"], p["nub"])
    ea = contaminated(rng, len(t), p["pia"], p["nua"])
    yb = np.where(A["hb_ok"], b + disc["sub"] + disc["swb"] + p["kb"] * SIGMA_B * eb, np.nan)
    ya = np.where(A["ha"] == 1, c * a + disc["sua"] + disc["swa"] + sda_scaled(p, A) * ea, np.nan)
    return yb, ya


def simulate_family(p, data, seed0, r):
    y = simulate(p, data, seed0 + r)
    if y is not None:
        return y, False
    return simulate(p, data, seed0 + REPLACE_OFFSET + r), True


# ----------------------------------------------------------------------------- fitting (D-L § 4 with the M-AQ restarts)

def om_violation(c):
    lom = c["lg"] - c["lal0"]
    lo, hi = np.log(OM_BOUNDS[0]), np.log(OM_BOUNDS[1])
    return float(max(0.0, lo - lom) + max(0.0, lom - hi))


def from_unit(u, free, fixed=None):
    """Unit box -> coordinates -> physical parameters (D-L rule for (al0, om)); returns (p, omega violation)."""
    fx = {"r": 0.0, **(fixed or {})}
    c = {}
    for k, x in zip(free, u):
        kind, lo, hi = COORDS[k]
        x = float(np.clip(x, 0.0, 1.0))
        c[k] = float(np.log(lo) + x * (np.log(hi) - np.log(lo))) if kind == "log" else lo + x * (hi - lo)
    if "lal0" not in c:
        c["lal0"] = float(np.log(fx["al0"]))
    if "lg" not in c:
        c["lg"] = float(np.log(fx["al0"] * fx["om"]))
    for k in COORDS:
        if k not in c:
            c[k] = float(fx[k] if COORDS[k][0] == "lin" else np.log(fx[k]))
    p = {k: (float(np.exp(c[k])) if COORDS[k][0] == "log" else c[k]) for k in COORDS if k not in ("lal0", "lg")}
    p["al0"] = float(np.exp(c["lal0"]))
    p["om"] = float(np.exp(c["lg"] - c["lal0"]))
    return p, om_violation(c)


def to_unit(p, free):
    c = dict(p, lal0=p["al0"], lg=p["al0"] * p["om"])
    out = []
    for k in free:
        kind, lo, hi = COORDS[k]
        x = (np.log(c[k]) - np.log(lo)) / (np.log(hi) - np.log(lo)) if kind == "log" else (c[k] - lo) / (hi - lo)
        out.append(float(np.clip(x, 0.0, 1.0)))
    return np.array(out)


def admissible_starts(model, seed, n_starts=N_STARTS, fixed=None):
    free = tuple(k for k in FREE[model] if not (fixed and k in fixed))
    pts = qmc.Sobol(len(free), scramble=True, seed=seed).random(MAX_STARTS)
    kept = []
    for u in pts:
        p, viol = from_unit(u, free, fixed)
        if viol == 0.0 and admissible(p):
            kept.append(u)
            if len(kept) == n_starts:
                break
    return free, kept


def fit(model, A, seed=SEEDS["sobol"], extra_starts=(), fixed=None, n_starts=N_STARTS):
    """Multi-start L-BFGS-B in the unit box (D-L § 4: penalty 1e10 only for divergent or non-finite likelihoods, omega
    bounds by the quadratic penalty, admissibility at the starts and at the end point). A start converges only if the
    restart declares success, the end point is admissible, the omega violation is <= 1e-6 and the likelihood is finite.
    After the Sobol (+ extra) starts, the two structured restarts of M-AQ (short discrepancies) from the best point; if not
    stable (0.5 of log-likelihood between the two best), the next n_starts admissible Sobol points (rescue)."""
    free, pool = admissible_starts(model, seed, 2 * n_starts, fixed)
    if len(pool) < n_starts:
        return dict(ok=False, ll=None, p=None, stable=False, n_failed=0, n_starts=0,
                    reason=f"solo {len(pool)} partenze ammissibili su {MAX_STARTS} punti di Sobol")

    def obj(u):
        p, viol = from_unit(u, free, fixed)
        ll = loglik(p, A)
        return PENALTY if ll is None else -ll + OM_PEN * viol * viol

    res, n_end_inadmissible = [], 0

    def run(starts):
        nonlocal n_end_inadmissible
        for u0 in starts:
            try:
                r = minimize(obj, np.clip(u0, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                             options=dict(ftol=FTOL, gtol=GTOL, maxiter=MAXITER))
                r = minimize(obj, np.clip(r.x, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                             options=dict(ftol=FTOL, gtol=GTOL, maxiter=MAXITER))
                p, viol = from_unit(r.x, free, fixed)
                adm = admissible(p)
                ll = loglik(p, A) if adm and viol <= OM_VIOL_TOL else None
                ok = bool(r.success and ll is not None and r.fun < PENALTY / 2)
                n_end_inadmissible += int(r.success and not adm)
                res.append((-ll if ok else PENALTY, r.x, ok, int(r.nit)))
            except (ValueError, FloatingPointError):
                res.append((PENALTY, u0, False, 0))

    def judge():
        good = sorted([x for x in res if x[2]], key=lambda x: x[0])
        return good, bool(len(good) >= 2 and good[1][0] - good[0][0] <= STABLE_TOL)

    run(list(pool[:n_starts]) + [to_unit(s, free) for s in extra_starts])
    good, stable = judge()
    if good:
        bp = from_unit(good[0][1], free, fixed)[0]
        run([to_unit(dict(bp, swa=a1, lwa=a2, swb=b1, lwb=b2), free) for a1, a2, b1, b2 in STRUCT_W])
        good, stable = judge()
    rescued, n_rescue = False, 0
    if not stable:
        n_rescue = len(pool) - n_starts
        rescued = True
        if n_rescue > 0:
            run(pool[n_starts:])
            good, stable = judge()
    common = dict(n_failed=len(res) - len(good), n_starts=len(res), n_end_inadmissible=n_end_inadmissible,
                  rescue=rescued, rescue_starts=n_rescue, rescue_incomplete=bool(rescued and n_rescue < n_starts))
    if not good:
        return dict(ok=False, ll=None, p=None, stable=False, **common)
    best = good[0]
    return dict(ok=True, ll=-best[0], p=from_unit(best[1], free, fixed)[0], stable=stable, **common,
                at_bound=[k for k, x in zip(free, best[1]) if x < 1e-6 or x > 1 - 1e-6],
                iterations=[x[3] for x in res])


def fit_pair(A, seed=SEEDS["sobol"]):
    """M1 and M2 on the same record; M2 also from the M1 optimum with r = 0; Lambda < -1 is a failure of M2 (D-L rev. 5)."""
    f1 = fit("M1", A, seed)
    if not f1["ok"]:
        return dict(ok=False, f1=f1, f2=None, Lam=None)
    f2 = fit("M2", A, seed, extra_starts=[dict(f1["p"], r=0.0)])
    if not f2["ok"]:
        return dict(ok=False, f1=f1, f2=f2, Lam=None)
    lam = 2 * (f2["ll"] - f1["ll"])
    if lam < -LAM_TOL:
        return dict(ok=False, f1=f1, f2=f2, Lam=None, Lam_raw=lam, reason=LAM_FAIL)
    return dict(ok=True, f1=f1, f2=f2, Lam=max(lam, 0.0), Lam_raw=lam, Lam_negative=bool(lam < 0))


# ----------------------------------------------------------------------------- matched alternatives (D1b)

def delta_star(p, b_star, v_star):
    return DL.delta_star(p, b_star, v_star)


def matched_alternative(p1, tau, j):
    """D1b (M-AQ rule, logarithmic grid in q, on the D-L dynamics): M2 with tau and every parameter but q equal to the M1
    fit; r = q tau^2; q on [1e-4 q_max, q_max] such that the sd of b over 10 000 yr (seed 44_998_000 + j) equals that of
    the null within 1%."""
    null = long_run(p1, j)
    rec = dict(tau_yr=tau, j=j)
    if null is None:
        return None, dict(rec, status="nullo divergente")
    target = float(np.std(null[0]))
    b_star, v_star = float(np.median(np.abs(null[0]))), float(np.quantile(np.abs(null[1]), 0.90))
    rec.update(target_sd=target, b_star=b_star, bdot_star=v_star)
    q_max = min(COORDS["q"][2], COORDS["r"][2] / tau ** 2)

    def sd_of(q):
        p2 = dict(p1, q=float(q), r=float(q * tau * tau))
        if not admissible(p2):
            return None
        g = long_run(p2, j)
        return None if g is None else float(np.std(g[0]))

    qs = q_max * np.logspace(-4.0, 0.0, AMP_GRID)
    sds = [sd_of(q) for q in qs]
    pairs = [k for k in range(AMP_GRID - 1) if sds[k] is not None and sds[k + 1] is not None
             and (sds[k] - target) * (sds[k + 1] - target) <= 0]
    rec.update(q_grid=qs.tolist(), sd_grid=sds, bracketing_pairs=pairs)
    if not pairs:
        return None, dict(rec, status="irrealizzabile: nessuna coppia di nodi ammissibili racchiude il bersaglio")
    k = pairs[0]
    lo, hi, s_lo = qs[k], qs[k + 1], sds[k]
    q_best, s_best = (lo, s_lo) if abs(s_lo - target) <= abs(sds[k + 1] - target) else (hi, sds[k + 1])
    for _ in range(AMP_BISECT):
        if abs(s_best - target) <= AMP_TOL * target:
            break
        mid = float(np.sqrt(lo * hi))
        s_mid = sd_of(mid)
        if s_mid is None:
            return None, dict(rec, status="irrealizzabile: punto della bisezione non ammissibile", q_failed=mid)
        if abs(s_mid - target) < abs(s_best - target):
            q_best, s_best = mid, s_mid
        if (s_lo - target) * (s_mid - target) <= 0:
            hi = mid
        else:
            lo, s_lo = mid, s_mid
    rec.update(q=float(q_best), sd=float(s_best), other_solutions=[qs[i] for i in pairs[1:]])
    if abs(s_best - target) > AMP_TOL * target:
        return None, dict(rec, status="irrealizzabile: nessuna soluzione entro l'1%")
    p2 = dict(p1, q=float(q_best), r=float(q_best * tau * tau))
    rec.update(status="realizzabile", delta_star=delta_star(p2, b_star, v_star))
    return p2, rec


# ----------------------------------------------------------------------------- adequacy statistics (D1, unchanged list)

def adequacy_stats(p, A, yb, ya):
    """The fixed list of statistics of D-L / M-AQ D1 with the D3 innovations (standardized by the total variance of the
    predictive mixture); a innovations of all blocks together."""
    ll, ib, ia = loglik(p, with_obs(A, yb, ya), innovations=True)
    if ll is None:
        return None
    s = {}
    for name, z in (("b", ib), ("a", ia)):
        z = z[np.isfinite(z)]
        s[f"sd_{name}"] = float(np.std(z))
        s[f"kurt_{name}"] = MAQ._kurt(z)
        for k in (1, 2, 6, 13):
            s[f"acf{k}_{name}"] = D._acf(z, k)
    t = A["t"]
    mb = A["hb_ok"]
    hc = D.half_cycles(t[mb], yb[mb])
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


joint_maxz = MAQ.joint_maxz


def block_stats(p, A, yb, ya):
    """Descriptive only: sd and excess kurtosis of the a innovations by S27 block (not in the criterion)."""
    ll, _, ia = loglik(p, with_obs(A, yb, ya), innovations=True)
    if ll is None:
        return None
    out = {}
    for b in sorted(set(A["block_name"]) - {""}):
        z = ia[(A["block_name"] == b) & np.isfinite(ia)]
        out[b] = dict(n=int(len(z)), sd=float(np.std(z)), mean=float(np.mean(z)),
                      kurt=MAQ._kurt(z) if len(z) > 3 else None)
    return out


def check_collapse(rng, n_cases=200):
    """D0 (Codex, choice round 1): the C update with moment collapse against the direct two-component mixture computed in
    numpy (joint Gaussian of state and observation, conditioning per component, mixture mean and covariance and the
    predictive mixture density), on random moments; cases with c < 0 (dispersion of the posterior means larger than the
    average reduction) included and counted. Returns (max |dx|, max |dP|, max |dll|, cases with c < 0)."""
    worst, n_neg = [0.0, 0.0, 0.0], 0
    for k in range(n_cases):
        m = 5
        G = rng.standard_normal((m + 1, m + 1))
        J = G @ G.T + 0.1 * np.eye(m + 1)                    # joint covariance of (x, y_state)
        P, Pxy, Pyy = J[:m, :m].copy(), J[:m, m].copy(), float(J[m, m])
        x, yh = rng.standard_normal(m), float(rng.standard_normal())
        R, pi, nuf = float(rng.uniform(0.05, 2.0)), float(rng.uniform(0.0, 0.2)), float(rng.uniform(1.5, 10.0))
        y = yh + float(rng.standard_normal()) * np.sqrt(Pyy + R) * (6.0 if k % 4 == 0 else 1.0)
        S1, S2 = Pyy + R, Pyy + nuf * nuf * R
        nu = y - yh
        lw = np.array([np.log1p(-pi) - 0.5 * (np.log(2 * np.pi * S1) + nu * nu / S1),
                       (np.log(pi) if pi > 0 else -np.inf) - 0.5 * (np.log(2 * np.pi * S2) + nu * nu / S2)])
        ll = float(np.logaddexp(lw[0], lw[1]))
        w = np.exp(lw - ll)
        xs = [x + Pxy * nu / S for S in (S1, S2)]
        Ps = [P - np.outer(Pxy, Pxy) / S for S in (S1, S2)]
        xm = w[0] * xs[0] + w[1] * xs[1]
        Pm = sum(w[i] * (Ps[i] + np.outer(xs[i] - xm, xs[i] - xm)) for i in range(2))
        xc, Pc = x.copy(), P.copy()
        oll, oz, oc = ctypes.c_double(), ctypes.c_double(), ctypes.c_double()
        rc = lib().test_update_mix(m, _d(xc), _d(Pc), _d(Pxy.copy()), Pyy, yh, y, R, pi, nuf, ctypes.byref(oll),
                                   ctypes.byref(oz), ctypes.byref(oc))
        assert rc == 0
        n_neg += int(oc.value < 0)
        worst = [max(worst[0], float(np.max(np.abs(xc - xm)))), max(worst[1], float(np.max(np.abs(Pc - Pm)))),
                 max(worst[2], abs(oll.value - ll))]
        assert np.isclose(oz.value, nu / np.sqrt((1 - pi) * S1 + pi * S2))
    return worst, n_neg


# ----------------------------------------------------------------------------- synthetic truths

OBS_TRUTH = dict(MAQ.OBS_TRUTH, pib=0.05, nub=3.0, pia=0.05, nua=3.0)


def synthetic_truth():
    """Test truth only (D0, dry run): the D-L synthetic dynamics above threshold with the M-AQ observation truth and 5 %
    contamination inflated 3 times for b and a."""
    return dict({k: DL.synthetic_truth()[k] for k in DYN}, r=0.0, **OBS_TRUTH)


def below_truth():
    return dict({k: DL.BELOW[k] for k in DYN}, **OBS_TRUTH)


# ----------------------------------------------------------------------------- selftest, timing

def record(p, seed):
    data, A = _data()
    (yb, ya), rep = simulate_family(p, data, seed, 0)
    return yb, ya, with_obs(A, yb, ya), rep


def selftest():
    data, A = _data()
    p = synthetic_truth()
    ok, det = admissible(p, detail=True)
    assert ok, det
    yb, ya, B, rep = record(p, DRY_SEED)
    assert not rep and np.isfinite(yb[A["hb_ok"]]).all() and np.isfinite(ya[A["ha"] == 1]).all()
    l1 = loglik(p, B)
    assert l1 is not None and loglik(dict(p, r=0.0), B) == l1 and loglik(p, B) == l1     # M2(r = 0) = M1; reproducible
    lh = loglik(p, B, dt=DT_FILTER / 2)
    assert abs(lh - l1) < 0.5, (lh, l1)                                                     # halved step
    for wrong in (dict(q=0.05), dict(tbl=6.0), dict(kb=2.0), dict(kHMI=1.5), dict(pia=0.2, nua=10.0), dict(nub=8.0)):
        assert loglik(dict(p, **wrong), B) < l1, wrong                                     # truth beats wrong points
    # pi = 0: the Gaussian law, nu irrelevant
    g0 = loglik(dict(p, pia=0.0, pib=0.0), B)
    assert g0 == loglik(dict(p, pia=0.0, pib=0.0, nua=7.0, nub=7.0), B)
    # contamination draws: excess kurtosis of the mixture 3 (1 - pi) pi (nu^2 - 1)^2 / (1 - pi + pi nu^2)^2 ... > 0
    zz = contaminated(np.random.default_rng(DRY_SEED + 900), 400_000, 0.05, 3.0)
    k_th = 3 * (0.05 * 81 + 0.95) / (0.05 * 9 + 0.95) ** 2 - 3
    assert abs(MAQ._kurt(zz) - k_th) < 0.15 * k_th, (MAQ._kurt(zz), k_th)
    # moment collapse against the direct mixture (cases with c < 0 included)
    worst, n_neg = check_collapse(np.random.default_rng(DRY_SEED + 901))
    assert max(worst) < 1e-9 and n_neg > 0, (worst, n_neg)
    # coordinates: round trip, M1 has r = 0
    u = to_unit(p, FREE["M2"])
    pb, viol = from_unit(u, FREE["M2"])
    assert viol == 0.0 and all(np.isclose(pb[k], p[k]) for k in PARS), {k: (pb[k], p[k]) for k in PARS}
    assert from_unit(to_unit(p, FREE["M1"]), FREE["M1"])[0]["r"] == 0.0
    assert len(admissible_starts("M2", SEEDS["sobol"], 2 * N_STARTS)[1]) == 2 * N_STARTS
    # statistics list identical to D-L / M-AQ; sign convention
    s = adequacy_stats(p, A, yb, ya)
    assert s is not None and all(np.isfinite(v) for v in s.values()), s
    assert sorted(s) == sorted(D.adequacy_stats(D.synthetic_truth(), D.arrays(data), yb, ya)), "statistics list differs"
    assert s["coup_corr_a_bdot"] > 0.3, s["coup_corr_a_bdot"]
    # D1b rules (frozen M-AQ tests) and the joint criterion edge cases
    n_seq = MAQ.test_d1b_logic()
    assert MAQ.test_joint_maxz()
    # matched alternative keeps the sd of b within 1%
    p2, rec = matched_alternative(p, 2.0, 0)
    assert p2 is not None and rec["status"] == "realizzabile" and np.isclose(p2["r"], 4 * p2["q"]), rec["status"]
    assert abs(float(np.std(long_run(p2, 0)[0])) - rec["target_sd"]) <= AMP_TOL * rec["target_sd"]
    bs = block_stats(p, A, yb, ya)
    print("D3 selftest OK", dict(ll=round(l1, 2), ll_half_step=round(lh, 2), ll_gauss=round(g0, 2), admissible=det,
                                 regime=regime(p)["regime"], d1b_test_sequence=n_seq, q_alt_tau2=rec["q"],
                                 delta_star_tau2=round(rec["delta_star"], 4), kurt_a=round(s["kurt_a"], 3),
                                 kurt_b=round(s["kurt_b"], 3), corr_a_bdot=round(s["coup_corr_a_bdot"], 3),
                                 block_sd={k: round(v["sd"], 2) for k, v in bs.items()},
                                 collapse_max_err=max(worst), collapse_cases_c_negative=n_neg))


def timing():
    p = synthetic_truth()
    yb, ya, B, _ = record(p, DRY_SEED + 1)
    t0 = time.time()
    for _ in range(10):
        loglik(p, B)
    tl = (time.time() - t0) / 10
    t0 = time.time()
    f = fit("M1", B, n_starts=2)
    tf = time.time() - t0
    print(json.dumps(dict(loglik_s=tl, fit_M1_2starts_s=tf, iterations=f.get("iterations"), fit_ll=f["ll"],
                          true_ll=loglik(p, B), stable=f["stable"], n_failed=f.get("n_failed")), default=float))


# ----------------------------------------------------------------------------- D0 checks (synthetic only)

def d0_checks(out, parts=("cycles", "noise", "recovery", "profiles")):
    """D0, synthetic only: regimes, process-noise variant, recovery (2 M1 + 2 M2 records), profiles. Writes D0_<part>.json."""
    out.mkdir(parents=True, exist_ok=True)
    p1 = synthetic_truth()
    res = {}
    if "cycles" in parts:
        cyc = []
        for name, pp in (("sopra soglia", p1), ("sopra soglia, q alto", dict(p1, q=0.03)), ("sotto soglia", below_truth()),
                         ("M2 tau 3 anni", dict(p1, r=p1["q"] * 9))):
            entry = dict(case=name, p=pp, regime=regime(pp), noisy=admissible(pp, detail=True)[1])
            cyc.append(entry)
            print("ciclo", name, "regime", entry["regime"]["regime"], "rumore", entry["noisy"], flush=True)
        res["cycles"] = cyc
        DL.write_json(out / "D0_cycles.json", cyc)
    if "noise" in parts:
        p2, _ = matched_alternative(p1, 3.0, 0)
        nz = []
        for r in range(6):
            pp = p1 if r < 3 else p2
            yb, ya, B, _ = record(pp, DRY_SEED + 60 + r)
            e = dict(r=r, truth="M1" if r < 3 else "M2")
            for k, ns in (("interval", 0), ("step", 1)):
                e[f"ll1_{k}"], e[f"ll2_{k}"] = loglik(p1, B, noise_steps=ns), loglik(p2, B, noise_steps=ns)
                e[f"two_dll_{k}"] = 2 * (e[f"ll2_{k}"] - e[f"ll1_{k}"])
            e["change_ll1"], e["change_two_dll"] = e["ll1_step"] - e["ll1_interval"], e["two_dll_step"] - e["two_dll_interval"]
            nz.append(e)
            print("rumore", e["truth"], "Δℓ1", round(e["change_ll1"], 3), "Δ(2Δℓ)", round(e["change_two_dll"], 3), flush=True)
        res["noise"] = nz
        DL.write_json(out / "D0_noise.json", nz)
    if "recovery" in parts:
        p2, rec2 = matched_alternative(p1, 3.0, 0)
        rec = dict(truth_M1=p1, truth_M2=p2, alt=rec2, fits=[])
        for name, pp in (("M1", p1), ("M2", p2)):
            for r in range(2):
                yb, ya, B, _ = record(pp, DRY_SEED + 100 + 10 * (name == "M2") + r)
                t0 = time.time()
                fp = fit_pair(B)
                f1, f2 = fp["f1"] or {}, fp["f2"] or {}
                rec["fits"].append(dict(truth=name, r=r, seconds=time.time() - t0, Lam=fp["Lam"],
                                        Lam_raw=fp.get("Lam_raw"), fit_M1=f1.get("p"), fit_M2=f2.get("p"),
                                        stable=[f1.get("stable"), f2.get("stable")],
                                        rescue=[f1.get("rescue"), f2.get("rescue")],
                                        at_bound=[f1.get("at_bound"), f2.get("at_bound")],
                                        ll_true=loglik(pp, B), ll_M1=f1.get("ll"), ll_M2=f2.get("ll")))
                x = rec["fits"][-1]
                print("recupero", name, r, "s", round(x["seconds"]), "Lam", x["Lam"], "ll vero", round(x["ll_true"], 1),
                      "ll M1", x["ll_M1"], "ll M2", x["ll_M2"], "stabili", x["stable"], flush=True)
                if x["fit_M1"]:
                    print("   M1:", {k: round(x["fit_M1"][k], 4) for k in PARS}, flush=True)
                DL.write_json(out / "D0_recovery.json", rec)
        res["recovery"] = rec
    if "profiles" in parts:
        yb, ya, B, _ = record(p1, DRY_SEED + 300)
        prof = {}
        grids = dict(q=np.linspace(0.0, 0.02, 11), r=np.linspace(0.0, 0.2, 9), sig=np.linspace(0.05, 1.0, 10),
                     tbl=np.geomspace(0.5, 6.0, 9), kb=np.geomspace(0.05, 1.6, 12), swb=np.linspace(0.0, 2.0, 9),
                     sub=np.linspace(0.0, 2.0, 9), kMWO0=np.geomspace(0.5, 3.0, 9), swa=np.linspace(0.0, 0.3, 7),
                     sua=np.linspace(0.0, 0.4, 9), pia=np.linspace(0.0, 0.2, 9), nua=np.geomspace(1.5, 10.0, 9),
                     pib=np.linspace(0.0, 0.2, 9), nub=np.geomspace(1.5, 10.0, 9))
        for k, g in grids.items():
            vals = []
            for x in g:
                pp = dict(p1, **{k: float(x)})
                vals.append(loglik(pp, B) if admissible(pp) else None)
            prof[k] = dict(grid=g.tolist(), ll=vals, truth=p1[k])
            ll = [np.nan if x is None else x for x in vals]
            print("profilo", k, "vero", p1[k], "argmax", round(float(g[int(np.nanargmax(ll))]), 4), flush=True)
        # degeneracies (Codex, choice round 1): contamination against kappa, short discrepancies and sigma on the same
        # record: the profile of pi is taken with the other parameter set to several values (the rest at the truth); a shift
        # of the argmax marks a degeneracy (descriptive)
        deg = []
        for pk, gk, vals in (("pib", "kb", (0.05, 0.2, 0.4, 0.8, 1.6)), ("pib", "swb", (0.0, 0.8, 1.6)),
                             ("pia", "kMWO0", (0.75, 1.5, 3.0)), ("pia", "sig", (0.1, 0.2, 0.4)),
                             ("nub", "kb", (0.05, 0.2, 0.4, 0.8, 1.6)), ("pib", "nub", (1.5, 3.0, 6.0, 10.0)),
                             ("pia", "nua", (1.5, 3.0, 6.0, 10.0))):
            g = np.linspace(0.0, 0.2, 9) if pk.startswith("pi") else np.geomspace(1.5, 10.0, 9)
            for v in vals:
                pd_ = dict(p1, **{gk: float(v)})
                ll = [loglik(dict(pd_, **{pk: float(x)}), B) for x in g]
                lv = [np.nan if x is None else x for x in ll]
                deg.append(dict(par=pk, other=gk, other_value=float(v), grid=g.tolist(), ll=ll,
                                argmax=float(g[int(np.nanargmax(lv))]), truth=p1[pk]))
                print("degenerazione", pk, "con", gk, "=", v, "argmax", round(deg[-1]["argmax"], 4), "vero", p1[pk],
                      flush=True)
        prof["contamination_degeneracies"] = deg
        # long discrepancies against q, r and sigma on the same record, for an M1 and an M2 (tau = 3 yr, matched) record
        # (as M-AQ rev. 3, Codex): the long-discrepancy amplitude is set to several values and the quasi-likelihood is
        # profiled (sections) in q, r and sigma, the rest at the truth (descriptive)
        p2, _ = matched_alternative(p1, 3.0, 0)
        degl = []
        for truth, pt in (("M1", p1), ("M2", p2)):
            yb2, ya2, B2, _ = record(pt, DRY_SEED + 310 + (truth == "M2"))
            gl = (("q", np.linspace(0.0, 2.5 * max(pt["q"], 0.004), 11)), ("r", np.linspace(0.0, 2.5 * max(pt["r"], 0.01), 11)),
                  ("sig", np.linspace(0.05, 0.6, 10)))
            for dk, dvals in (("sub", (0.0, pt["sub"], 2.0)), ("sua", (0.0, pt["sua"], 0.4))):
                for dv in dvals:
                    pd_ = dict(pt, **{dk: float(dv)})
                    for k, g in gl:
                        vals = [loglik(dict(pd_, **{k: float(x)}), B2) if admissible(dict(pd_, **{k: float(x)})) else None
                                for x in g]
                        lv = [np.nan if x is None else x for x in vals]
                        degl.append(dict(truth=truth, disc=dk, disc_value=float(dv), par=k, par_true=pt[k], grid=g.tolist(),
                                         ll=vals, argmax=float(g[int(np.nanargmax(lv))]), max_ll=float(np.nanmax(lv))))
                        print("degenerazione", truth, dk, "=", dv, k, "vero", round(pt[k], 5), "argmax",
                              round(degl[-1]["argmax"], 5), flush=True)
        prof["long_discrepancy_vs_q_r_sig"] = degl
        res["profiles"] = prof
        DL.write_json(out / "D0_profiles.json", prof)
    return res


# ----------------------------------------------------------------------------- stages D1 and D1b (first receipt)

def _d1_worker(task):
    data, A = _data()
    (y, replaced) = simulate_family(task["p"], data, task["seed0"], task["r"])
    out = dict(key=task["key"], r=task["r"], replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    yb, ya = y
    f = fit("M1", with_obs(A, yb, ya), seed=task["sobol"])
    out.update(diverged=False, ok=f["ok"], stable=f["stable"], ll=f["ll"], p=f["p"], n_failed=f["n_failed"],
               n_end_inadmissible=f.get("n_end_inadmissible"), rescue=f.get("rescue"),
               rescue_incomplete=f.get("rescue_incomplete"), reason=f.get("reason"))
    if f["ok"]:
        out["stats"] = adequacy_stats(f["p"], A, yb, ya)
    return out


def d1(out, obs, procs, limit=None, seeds=SEEDS):
    """D1: M1 on the observed record, adequacy against 200 simulated-and-refitted records. No M2."""
    out.mkdir(parents=True, exist_ok=True)
    data, A = _data()
    yb, ya = obs
    fobs_path = out / "D1_OBS_FIT.json"
    if fobs_path.is_file():
        f = json.loads(fobs_path.read_text())
    else:
        f = fit("M1", with_obs(A, yb, ya), seed=seeds["sobol"])
        f = dict(f, stats=adequacy_stats(f["p"], A, yb, ya) if f["ok"] else None,
                 block_stats=block_stats(f["p"], A, yb, ya) if f["ok"] else None)
        DL.write_json(fobs_path, f)
    if not f["ok"]:
        res = dict(stage="D1", proceed=False, adequate=False, calibrated=False, observed_fit_stable=False,
                   reason=f"fit osservato di M1 fallito: {f.get('reason') or 'nessuna partenza convergente'}",
                   observed_fit=dict(n_failed=f.get("n_failed"), n_starts=f.get("n_starts")))
        DL.write_json(out / "D1_ADEQUACY.json", res)
        print(json.dumps(res, ensure_ascii=False), flush=True)
        return res
    n = N_D1 if limit is None else min(limit, N_D1)
    tasks = [dict(key=f"d1:{r}", p=f["p"], seed0=seeds["d1"], r=r, sobol=seeds["sobol"]) for r in range(n)]
    reps = DL.run_tasks(out / "D1_REPLICATES.jsonl", tasks, _d1_worker, procs)
    good = [x for x in reps if not x.get("diverged") and x.get("ok") and x.get("stats")]
    n_fail = sum(1 for x in reps if x.get("diverged") or not x.get("ok"))
    n_unst = sum(1 for x in good if not x["stable"])
    n_repl = sum(1 for x in reps if x.get("replaced"))
    Z, thr, adequate, z, dropped, crit_cal = joint_maxz(f["stats"], [x["stats"] for x in good])
    res = dict(stage="D1", observed_fit=dict(p=f["p"], ll=f["ll"], stable=f["stable"], at_bound=f.get("at_bound"),
                                             n_failed=f.get("n_failed"), n_end_inadmissible=f.get("n_end_inadmissible"),
                                             rescue=f.get("rescue"), rescue_incomplete=f.get("rescue_incomplete")),
               regime=regime(f["p"]), block_stats_descriptive=f.get("block_stats"),
               replicates=len(reps), failed=n_fail, unstable=n_unst, replaced=n_repl,
               starts_failed_total=int(sum(x.get("n_failed") or 0 for x in reps)),
               rescue_used=int(sum(bool(x.get("rescue")) for x in reps)),
               rescue_incomplete=int(sum(bool(x.get("rescue_incomplete")) for x in reps)),
               Z_obs=Z, Z_threshold=thr, z=z, statistics_dropped=dropped, adequate=adequate,
               criterion_calibrated=crit_cal, divergence_ok=bool(n_repl <= 0.05 * len(reps)),
               calibrated=bool(n_fail <= 0.05 * len(reps) and n_unst <= 0.10 * max(len(good), 1) and crit_cal
                               and n_repl <= 0.05 * len(reps)),
               note="solo M1; nessun fit di M2 né Λ sui dati osservati in D1")
    res["observed_fit_stable"] = bool(f["stable"])
    res["proceed"] = bool(res["adequate"] and res["calibrated"] and f["stable"])
    DL.write_json(out / "D1_ADEQUACY.json", res)
    print(json.dumps({k: res[k] for k in ("adequate", "calibrated", "Z_obs", "Z_threshold", "failed", "unstable",
                                          "proceed")}, default=float))
    print("regime:", res["regime"]["regime"], flush=True)
    return res


def _pair_worker(task):
    data, A = _data()
    (y, replaced) = simulate_family(task["p"], data, task["seed0"], task["r"])
    out = dict(key=task["key"], fam=task["fam"], r=task["r"], replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    yb, ya = y
    fp = fit_pair(with_obs(A, yb, ya), seed=task["sobol"])
    f1, f2 = fp["f1"] or {}, fp["f2"] or {}
    out.update(diverged=False, ok=fp["ok"], Lam=fp["Lam"], Lam_raw=fp.get("Lam_raw"), Lam_negative=fp.get("Lam_negative"),
               reason=fp.get("reason"), stable1=f1.get("stable"), stable2=f2.get("stable"), p1=f1.get("p"), p2=f2.get("p"),
               n_failed1=f1.get("n_failed"), n_failed2=f2.get("n_failed"), rescue1=f1.get("rescue"), rescue2=f2.get("rescue"),
               rescue_incomplete=bool(f1.get("rescue_incomplete") or f2.get("rescue_incomplete")),
               n_end_inadmissible=(f1.get("n_end_inadmissible") or 0) + (f2.get("n_end_inadmissible") or 0))
    if fp["ok"] and task.get("stats"):
        out["stats1"] = adequacy_stats(f1["p"], A, yb, ya)
        if task["fam"].startswith("alt"):
            out["stats2"] = adequacy_stats(f2["p"], A, yb, ya)
    return out


def _stab_worker(task):
    data, A = _data()
    (y, _) = simulate_family(task["p"], data, task["seed0"], task["r"])
    yb, ya = y
    fp = fit_pair(with_obs(A, yb, ya), seed=task["sobol2"])
    f1, f2 = fp["f1"] or {}, fp["f2"] or {}
    return dict(key=task["key"], Lam2=fp["Lam"], ok=fp["ok"], Lam_raw=fp.get("Lam_raw"), Lam_negative=fp.get("Lam_negative"),
                reason=fp.get("reason"), stable1=f1.get("stable"), stable2=f2.get("stable"), rescue1=f1.get("rescue"),
                rescue2=f2.get("rescue"), n_failed1=f1.get("n_failed"), n_failed2=f2.get("n_failed"),
                rescue_incomplete=bool(f1.get("rescue_incomplete") or f2.get("rescue_incomplete")))


def d1b_families(out, seeds=SEEDS):
    fam_path = out / "D1B_FAMILIES.json"
    if fam_path.is_file():
        return json.loads(fam_path.read_text())
    d1r = json.loads((out / "D1_ADEQUACY.json").read_text())
    p1 = d1r["observed_fit"]["p"]
    reps = sorted([x for x in D._jsonl(out / "D1_REPLICATES.jsonl") if x.get("ok") and not x.get("diverged")],
                  key=lambda x: x["r"])
    qs = np.array([x["p"]["q"] for x in reps])
    pert = {}
    for name, qq in (("pert_lo", 0.10), ("pert_hi", 0.90)):
        target = np.quantile(qs, qq, method="lower" if qq < 0.5 else "higher")
        pert[name] = reps[int(np.argmin(np.abs(qs - target)))]["p"]
    alts = {}
    for j, tau in enumerate(TAU_ALT):
        p2, rec = matched_alternative(p1, tau, j)
        alts[f"alt{j}"] = dict(rec, p=p2, feasible=p2 is not None)
    fams = dict(p1=p1, perturbed=pert, alternatives=alts, seeds=seeds)
    DL.write_json(fam_path, fams)
    return fams


def d1b_tasks(fams, limit=None, limit_cal=None):
    seeds, p1, pert, alts = fams["seeds"], fams["p1"], fams["perturbed"], fams["alternatives"]
    spec = [("cal", p1, seeds["cal"], N_CAL, False), ("ver", p1, seeds["ver"], N_VER, True),
            ("pert_lo", pert["pert_lo"], seeds["pert_lo"], N_PERT, False),
            ("pert_hi", pert["pert_hi"], seeds["pert_hi"], N_PERT, False)]
    for j in range(len(TAU_ALT)):
        a = alts[f"alt{j}"]
        if a["feasible"]:
            spec.append((f"alt{j}", a["p"], seeds["alt"] + 1000 * j, N_ALT, True))
    tasks = []
    for fam, p, s0, n, stats in spec:
        lim = limit_cal if (fam == "cal" and limit_cal is not None) else limit
        n = n if lim is None else min(n, lim)
        tasks += [dict(key=f"{fam}:{r}", fam=fam, p=p, seed0=s0, r=r, stats=stats, sobol=seeds["sobol"],
                       sobol2=seeds["sobol_obs2"]) for r in range(n)]
    return tasks


def d1b(out, procs, limit=None, dry_run=False, seeds=SEEDS, limit_cal=None):
    """D1b: calibration, level checks, power of the whole sequence (decision rules of M-AQ rev. 3). No observed M2."""
    d1r = json.loads((out / "D1_ADEQUACY.json").read_text())
    if not d1r["proceed"] and not dry_run:
        raise SystemExit("D1b refused: D1 did not pass (model inadequate, not calibrated or unstable observed fit)")
    fams = d1b_families(out, seeds)
    tasks = d1b_tasks(fams, limit, limit_cal)
    rows = DL.run_tasks(out / "D1B_REPLICATES.jsonl", tasks, _pair_worker, procs)
    good_cal = [x for x in rows if x["fam"] == "cal" and x.get("ok") and not x.get("diverged")]
    lam_cal = np.array([x["Lam"] for x in good_cal])
    thr = float(np.quantile(lam_cal, 0.95, method="higher")) if len(lam_cal) >= 20 else np.inf
    tmap = {x["key"]: x for x in tasks}
    stab_tasks = [dict(tmap[x["key"]]) for x in rows if x["fam"].startswith("alt") and x.get("ok")
                  and not x.get("diverged") and x["Lam"] > thr]
    stab = {x["key"]: x for x in DL.run_tasks(out / "D1B_STABILITY.jsonl", stab_tasks, _stab_worker, procs)}
    d1reps = [x["stats"] for x in D._jsonl(out / "D1_REPLICATES.jsonl") if x.get("ok") and x.get("stats")]
    res = MAQ.summarize_d1b(tasks, rows, stab, thr, d1reps, fams["alternatives"])
    DL.write_json(out / "D1B_SUMMARY.json", res)
    print(json.dumps(dict(calibrated=res["calibrated"], threshold=thr, power=res["power"]), default=float))
    return res


# ----------------------------------------------------------------------------- freeze, receipts, dry run

def inputs():
    return ([PROTOCOL, CSRC, Path(__file__).resolve(), Path(D.__file__).resolve(), Path(DL.__file__).resolve(),
             Path(MAQ.__file__).resolve(), DL.CSRC] + [D.MWO / v for v in D.INPUTS.values()])


def freeze(approval):
    if not PROTOCOL.is_file() or not approval.strip():
        raise SystemExit("D3 freeze requires the final protocol and an approval")
    D.check_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_D3_D1_D1B", approval=approval, seeds=SEEDS, adm_seed=ADM_SEED, amp_seed=AMP_SEED,
                       sha256={str(p): D.sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("D3 refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    now = {str(p): D.sha(p) for p in inputs()}
    if r.get("stage") != "EQ8_D3_D1_D1B" or r["sha256"] != now:
        raise SystemExit("D3 refused: receipt or fingerprints differ")
    D.check_inputs()


def observed():
    data = D.events(read_values=True)
    return data["ev"].yb.to_numpy(), data["ev"].ya.to_numpy()


def dry(out, procs, limit_d1, limit_d1b, limit_cal=20):
    """Reduced D1 + D1b on a synthetic 'observed' record (test truth), outside results/, with seeds outside the registry;
    D1b runs in any case."""
    if out.resolve().is_relative_to(OUT.resolve().parent):
        raise SystemExit("dry run must be written outside results/")
    global ADM_SEED, AMP_SEED
    ADM_SEED, AMP_SEED = DRY_ADM_SEED, DRY_AMP_SEED
    DL.ADM_SEED, DL.AMP_SEED = DRY_ADM_SEED, DRY_AMP_SEED            # no seed of the registered block in a dry run
    _ADM.clear()
    DL._Z.clear()
    data, _ = _data()
    (yb, ya), _ = simulate_family(synthetic_truth(), data, DRY_SEED, 7)
    d1(out, (yb, ya), procs, limit_d1, seeds=DRY_SEEDS)
    d1b(out, procs, limit_d1b, dry_run=True, seeds=DRY_SEEDS, limit_cal=limit_cal)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=("selftest", "timing", "d0", "dry", "freeze", "d1", "d1b"))
    ap.add_argument("--out", type=Path)
    ap.add_argument("--procs", type=int, default=14)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--limit-d1b", type=int, default=3)
    ap.add_argument("--limit-cal", type=int, default=20)
    ap.add_argument("--parts", default="cycles,noise,recovery,profiles")
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "timing":
        timing()
    elif a.stage == "d0":
        d0_checks(a.out or Path("/tmp/eq8_d3_d0"), tuple(a.parts.split(",")))
    elif a.stage == "dry":
        dry(a.out or Path("/tmp/eq8_d3_dry"), a.procs, a.limit, a.limit_d1b, a.limit_cal)
    elif a.stage == "freeze":
        freeze(a.approval)
    elif a.stage == "d1":
        verify_receipt()
        d1(OUT, observed(), a.procs)
    elif a.stage == "d1b":
        verify_receipt()
        d1b(OUT, a.procs)


if __name__ == "__main__":
    main()
