#!/usr/bin/env python3
"""Equation (8), dynamo fit D-L: the note's Eqs. (1)-(2) applied literally to the Babcock-Leighton source of a reduced
dynamo with transport delays (docs/PROTOCOL_EQ8_D_L.md, frozen copy of the reviewed draft). Unscented Kalman
quasi-likelihood and simulators in C (scripts/eq8_dl_filter.c). Declared extension of the note (programme sections 27-27.1),
not one of its points. Data, observation blocks, adequacy statistics and the joint criterion are imported unchanged from the
M-AQ driver (scripts/eq8_d_dynamo.py, not modified). SIGNED_CR_FINAL is only the observation of b. MWO repository read only.
Post hoc.

  selftest | timing | d0 --out DIR | dry --out DIR [--limit N] | freeze --approval TEXT | d1 | d1b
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
import eq8_d_dynamo as D  # noqa: E402  (M-AQ driver: data, blocks, adequacy criterion; imported, not modified)

BL = D.BL
PROTOCOL = BL / "docs/PROTOCOL_EQ8_D_L.md"
OUT = BL / "results/EQ8_D_L"
RECEIPT = OUT / "FREEZE_DL.json"
CSRC = BL / "scripts/eq8_dl_filter.c"
SIGMA_B = D.SIGMA_B
NST = 4                                    # Erlang stages of both delay chains (protocol § 1; n = 8 is a sensitivity)
DT_FILTER, DT_SIM = 0.02, 0.01
SPIN, BURN, B0 = 300.0, 100.0, 5.0
# admissibility (protocol § 2): 300 yr deterministic from (b, a) = (5, 0), then 1000 yr with the fixed-seed noise
ADM_SEED, ADM_YEARS, ADM_EVERY = 44_699_000, 1000.0, 10
ADM_PERIOD, ADM_SD = (16.0, 30.0), (3.0, 30.0)
# amplitude matching of the alternatives (protocol § 5, D1b): sd of b over 10 000 yr, seed 44_698_000 + j
AMP_SEED, AMP_YEARS, AMP_GRID, AMP_BISECT, AMP_TOL = 44_698_000, 10_000.0, 41, 30, 0.01
TAU_ALT = (1.0, 2.0, 3.0, 5.0)

# C parameter order: AL0, OMG, TA, TB, TBL, TOM, Q_, R_, SIG, SB, LB, SA, LA, SIGB
PARS = ("al0", "om", "ta", "tb", "tbl", "tom", "q", "r", "sig", "sb", "lb", "sa", "la")
# fit coordinates (protocol § 4): logarithmic for strictly positive parameters, linear for q, r, sigma (and the OU
# amplitudes sb, sa, whose lower bound 0 is part of the M-AQ domain); (al0, om) as (log al0, log al0*om)
COORDS = dict(lal0=("log", 0.003, 0.5), lg=("log", 0.01, 2.0), ta=("log", 1.0, 30.0), tb=("log", 1.0, 30.0),
              tbl=("log", 0.5, 8.0), tom=("log", 0.5, 8.0), q=("lin", 0.0, 0.12), r=("lin", 0.0, 2.0),
              sig=("lin", 0.0, 1.5), sb=("lin", 0.0, 3.0), lb=("log", 0.05, 3.0), sa=("lin", 0.0, 0.5),
              la=("log", 0.05, 3.0))
OM_BOUNDS = (0.2, 30.0)
FREE = {"M1": tuple(c for c in COORDS if c != "r"), "M2": tuple(COORDS)}
STRUCT_A = ((0.05, 0.05), (0.15, 0.10))   # rev. 6: (s_a, lambda_a) of the two structured restarts from the best point
N_STARTS, MAX_STARTS = 4, 1024           # rev. 4: 4 admissible Sobol starts (+ the M1 optimum in M2), up to 1024 draws
FTOL, GTOL, MAXITER = 1e-10, 1e-6, 500
PENALTY, OM_PEN, OM_VIOL_TOL = 1e10, 1e6, 1e-6
STABLE_TOL = 0.5
LAM_TOL = 1.0                              # rev. 5: Lambda < -1 is an optimization failure of M2, not set to 0
LAM_FAIL = "Λ < −1: ottimizzazione di M2 fallita"
SEEDS = dict(d1=44_600_000, cal=44_610_000, ver=44_620_000, pert_lo=44_625_000, pert_hi=44_627_000, alt=44_630_000,
             d2b=44_650_000, d3=44_660_000, cov=44_670_000, sobol=44_690_000, sobol_obs2=44_690_001)
REPLACE_OFFSET = 500
DRY_SEED = 90_460_000
DRY_SEEDS = {k: v - 44_600_000 + 90_470_000 for k, v in SEEDS.items()}   # dry run only, outside the registry
N_D1, N_CAL, N_VER, N_PERT, N_ALT = 200, 200, 200, 200, 100


# ----------------------------------------------------------------------------- C library

def _lib():
    so = Path("/tmp") / f"eq8_dl_filter_{D.sha(CSRC)[:12]}.so"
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
    lib.sim_grid.argtypes = [Dp, c_int, c_dbl, c_dbl, c_int, c_int, c_dbl, Dp, Dp, Dp]
    lib.sim_grid.restype = c_int
    return lib


LIB = None


def lib():
    global LIB
    if LIB is None:
        LIB = _lib()
    return LIB


_d, _i = D._d, D._i


def cpar(p):
    return np.array([p[n] for n in PARS] + [SIGMA_B], float)


# ----------------------------------------------------------------------------- likelihood and simulators

def loglik(p, A, innovations=False, nst=NST, dt=None, noise_steps=0):
    n = len(A["t"])
    ll = ctypes.c_double(0.0)
    ib = np.full(n, np.nan) if innovations else None
    ia = np.full(n, np.nan) if innovations else None
    rc = lib().ukf_loglik(n, _d(A["t"]), _i(A["hb"]), _d(A["yb"]), _i(A["ha"]), _d(A["ya"]), _d(A["sda"]), _i(A["blk"]),
                          len(A["sdc"]), _d(A["sdc"]), _d(cpar(p)), nst, DT_FILTER if dt is None else dt,
                          int(noise_steps), ctypes.byref(ll), _d(ib) if innovations else None, _d(ia) if innovations else None)
    if rc != 0 or not np.isfinite(ll.value):
        return (None, None, None) if innovations else None
    return (ll.value, ib, ia) if innovations else ll.value


def n_noise(t, dt=DT_SIM):
    spans = np.diff(t)
    return int(np.ceil(BURN / dt) + np.sum(np.ceil(spans[spans > 0] / dt)))


def sim_latent(p, t, z, nst=NST, dt=DT_SIM):
    n = len(t)
    a, b, v = np.empty(n), np.empty(n), np.empty(n)
    rc = lib().sim_latent(n, _d(t), _d(cpar(p)), nst, dt, SPIN, BURN, B0, _d(z), _d(a), _d(b), _d(v))
    return None if rc != 0 else (a, b, v)


def sim_grid(p, years, z, nst=NST, dt=DT_SIM, every=ADM_EVERY):
    """b and bdot every `every` steps over `years` of noisy run after the 300-yr deterministic spin-up from (5, 0)."""
    ns = int(round(years / dt))
    b, v = np.empty(ns // every), np.empty(ns // every)
    rc = lib().sim_grid(_d(cpar(p)), nst, dt, SPIN, ns, every, B0, _d(z), _d(b), _d(v))
    return None if rc != 0 else (b, v)


_Z = {}


def fixed_normals(seed, n):
    key = (seed, n)
    if key not in _Z:
        _Z[key] = np.random.default_rng(seed).standard_normal(n)
    return _Z[key]


def admissible(p, nst=NST, detail=False):
    """Protocol § 2: no divergence, dominant magnetic period of b in 16-30 yr (periodogram of the last 1000 yr), sd of b in
    3-30. Deterministic: the same fixed-seed noise for every point and every call."""
    z = fixed_normals(ADM_SEED, int(round(ADM_YEARS / DT_SIM)))
    g = sim_grid(p, ADM_YEARS, z, nst)
    if g is None:
        return (False, dict(diverged=True)) if detail else False
    b = g[0]
    f = np.fft.rfftfreq(len(b), DT_SIM * ADM_EVERY)
    pw = np.abs(np.fft.rfft(b - b.mean())) ** 2
    k = 1 + int(np.argmax(pw[1:]))
    period, sd = float(1.0 / f[k]), float(np.std(b))
    ok = bool(ADM_PERIOD[0] <= period <= ADM_PERIOD[1] and ADM_SD[0] <= sd <= ADM_SD[1])
    return (ok, dict(diverged=False, period=period, sd_b=sd)) if detail else ok


def simulate(p, data, seed, nst=NST):
    """One synthetic record (protocol § 4): latent path, OU discrepancies from stationarity, block scales once per record,
    white observation noise. None if the latent path diverges."""
    A = D.arrays(data)
    rng = np.random.default_rng(seed)
    t = A["t"]
    lat = sim_latent(p, t, rng.standard_normal(n_noise(t)), nst)
    if lat is None:
        return None
    a, b, _ = lat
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
    ya = np.where(A["ha"] == 1, c * a + ua + A["sda"] * rng.standard_normal(len(t)), np.nan)
    return yb, ya


def simulate_family(p, data, seed0, r, nst=NST):
    """Record r of a family: seed0 + r; a divergent path is replaced by seed0 + REPLACE_OFFSET + r (counted)."""
    y = simulate(p, data, seed0 + r, nst)
    if y is not None:
        return y, False
    return simulate(p, data, seed0 + REPLACE_OFFSET + r, nst), True


# ----------------------------------------------------------------------------- fitting (protocol § 4)

def om_violation(c):
    lom = c["lg"] - c["lal0"]
    lo, hi = np.log(OM_BOUNDS[0]), np.log(OM_BOUNDS[1])
    return float(max(0.0, lo - lom) + max(0.0, lom - hi))


def from_unit(u, free, fixed=None):
    """Unit box -> coordinates -> physical parameters. fixed: physical values of the non-free coordinates (r = 0 in M1).
    Returns (p, omega violation in log units)."""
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


def objective(p, viol, A, nst=NST):
    """-ll + 1e6 viol^2; PENALTY for divergent paths or non-finite likelihood. Admissibility is checked at the starts and
    at the end point, not inside the objective (rev. 4: the discontinuous penalty stops the L-BFGS-B line search)."""
    ll = loglik(p, A, nst=nst)
    if ll is None:
        return PENALTY
    return -ll + OM_PEN * viol * viol


def admissible_starts(model, seed, n_starts=N_STARTS, fixed=None, nst=NST):
    """Sobol points of the unit box kept only if admissible (and inside the individual omega bounds), replaced by the next
    points of the same sequence up to n_starts (at most MAX_STARTS draws)."""
    free = tuple(k for k in FREE[model] if not (fixed and k in fixed))
    pts = qmc.Sobol(len(free), scramble=True, seed=seed).random(MAX_STARTS)
    kept = []
    for u in pts:
        p, viol = from_unit(u, free, fixed)
        if viol == 0.0 and admissible(p, nst):
            kept.append(u)
            if len(kept) == n_starts:
                break
    return free, kept


def fit(model, A, seed=SEEDS["sobol"], extra_starts=(), fixed=None, n_starts=N_STARTS, nst=NST):
    """Multi-start L-BFGS-B in the unit box of the protocol coordinates. A start is convergent only if the restart declares
    success and its end point is admissible, has a finite likelihood and an omega violation <= 1e-6. Rev. 5: if the fit is
    not stable after the first n_starts Sobol starts (+ extra starts), the next n_starts admissible points of the same
    sequence are added and stability is judged on all of them (same rule for observed and simulated records)."""
    free, pool = admissible_starts(model, seed, 2 * n_starts, fixed, nst)
    if len(pool) < n_starts:
        return dict(ok=False, ll=None, p=None, stable=False, n_failed=0, n_starts=0,
                    reason=f"solo {len(pool)} partenze ammissibili su {MAX_STARTS} punti di Sobol")

    def obj(u):
        p, viol = from_unit(u, free, fixed)
        return objective(p, viol, A, nst)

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
                adm = admissible(p, nst)
                ll = loglik(p, A, nst=nst) if adm else None
                ok = bool(r.success and ll is not None and viol <= OM_VIOL_TOL and r.fun < PENALTY / 2)
                n_end_inadmissible += int(r.success and not adm)
                res.append((-ll if ok else PENALTY, r.x, ok, int(r.nit)))
            except (ValueError, FloatingPointError):
                res.append((PENALTY, u0, False, 0))

    def judge():
        good = sorted([x for x in res if x[2]], key=lambda x: x[0])
        return good, bool(len(good) >= 2 and good[1][0] - good[0][0] <= STABLE_TOL)

    run(list(pool[:n_starts]) + [to_unit(s, free) for s in extra_starts])
    good, stable = judge()
    if good:                               # rev. 6: structured restarts in the white-noise mode of the a discrepancy
        bp = from_unit(good[0][1], free, fixed)[0]
        run([to_unit(dict(bp, sa=sa, la=la), free) for sa, la in STRUCT_A])
        good, stable = judge()
    rescued = False
    if not stable and len(pool) > n_starts:
        run(pool[n_starts:])
        good, stable = judge()
        rescued = True
    if not good:
        return dict(ok=False, ll=None, p=None, stable=False, n_failed=len(res), n_starts=len(res),
                    n_end_inadmissible=n_end_inadmissible, rescue=rescued)
    best = good[0]
    return dict(ok=True, ll=-best[0], p=from_unit(best[1], free, fixed)[0], stable=stable,
                n_failed=len(res) - len(good), n_starts=len(res), n_end_inadmissible=n_end_inadmissible,
                rescue=rescued, at_bound=[k for k, x in zip(free, best[1]) if x < 1e-6 or x > 1 - 1e-6],
                iterations=[x[3] for x in res])


def fit_pair(A, seed=SEEDS["sobol"], nst=NST):
    """M1 and M2 on the same record; M2 also starts from the M1 optimum with r = 0, so l2 >= l1 up to the optimizer."""
    f1 = fit("M1", A, seed, nst=nst)
    if not f1["ok"]:
        return dict(ok=False, f1=f1, f2=None, Lam=None)
    f2 = fit("M2", A, seed, extra_starts=[dict(f1["p"], r=0.0)], nst=nst)
    if not f2["ok"]:
        return dict(ok=False, f1=f1, f2=f2, Lam=None)
    lam = 2 * (f2["ll"] - f1["ll"])
    if lam < -LAM_TOL:                     # rev. 5: M2 (which starts from the M1 optimum) ended clearly below M1
        return dict(ok=False, f1=f1, f2=f2, Lam=None, Lam_raw=lam, reason=LAM_FAIL)
    return dict(ok=True, f1=f1, f2=f2, Lam=max(lam, 0.0), Lam_raw=lam, Lam_negative=bool(lam < 0))


# ----------------------------------------------------------------------------- linear theory, alternatives, delta*

def char_roots(p, nst=NST):
    """Roots of (s + 1/ta)(s + 1/tb)(1 + s T_BL/n)^n (1 + s T_Om/n)^n + al0 om = 0 (protocol § 1)."""
    poly = np.polymul([1.0, 1.0 / p["ta"]], [1.0, 1.0 / p["tb"]])
    for T in (p["tbl"], p["tom"]):
        for _ in range(nst):
            poly = np.polymul(poly, [T / nst, 1.0])
    poly = np.polyadd(poly, [p["al0"] * p["om"]])
    return np.roots(poly)


def leading_mode(p, nst=NST):
    r = char_roots(p, nst)
    osc = r[np.abs(r.imag) > 1e-9]
    k = int(np.argmax(osc.real))
    return dict(growth=float(osc[k].real), period=float(2 * np.pi / abs(osc[k].imag)))


def long_run(p, j, nst=NST):
    """10 000-yr run with the fixed seed 44_698_000 + j (same for every q of the search and for the null): b, bdot."""
    z = fixed_normals(AMP_SEED + j, int(round(AMP_YEARS / DT_SIM)))
    return sim_grid(p, AMP_YEARS, z, nst)


def matched_alternative(p1, tau, j, nst=NST):
    """Protocol § 5, D1b: M2 with tau and every parameter but q equal to the M1 fit; r = q tau^2; q on [0, q_max] such
    that the sd of b over 10 000 yr (seed 44_698_000 + j) equals that of the null within 1%. 41-node grid, smallest
    bracketing pair of admissible consecutive nodes, bisection (<= 30 steps). Returns (p2 or None, record)."""
    null = long_run(p1, j, nst)
    rec = dict(tau_yr=tau, j=j)
    if null is None:
        return None, dict(rec, status="nullo divergente")
    target = float(np.std(null[0]))
    b_star, v_star = float(np.median(np.abs(null[0]))), float(np.quantile(np.abs(null[1]), 0.90))
    rec.update(target_sd=target, b_star=b_star, bdot_star=v_star)
    q_max = min(COORDS["q"][2], COORDS["r"][2] / tau ** 2)

    def sd_of(q):
        p2 = dict(p1, q=float(q), r=float(q * tau * tau))
        if not admissible(p2, nst):
            return None
        g = long_run(p2, j, nst)
        return None if g is None else float(np.std(g[0]))

    qs = np.linspace(0.0, q_max, AMP_GRID)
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
        mid = 0.5 * (lo + hi)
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


def delta_star(p, b_star, v_star):
    """Relative drop of alpha_eff due to the dynamic term at the emergence quantities b* and bdot* (protocol § 5)."""
    return float(p["r"] * v_star ** 2 / (1 + p["q"] * b_star ** 2 + p["r"] * v_star ** 2))


# ----------------------------------------------------------------------------- adequacy statistics (protocol D1)

def adequacy_stats(p, A, yb, ya, nst=NST):
    """Same statistics as M-AQ D1 (eq8_d_dynamo.adequacy_stats), with the D-L innovations: innovations of b and a,
    half cycles of b smoothed over 13 CR, annual a-b coupling. The data part is computed from the observations only."""
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    ll, ib, ia = loglik(p, B, innovations=True, nst=nst)
    if ll is None:
        return None
    s = {}
    for name, z in (("b", ib), ("a", ia)):
        z = z[np.isfinite(z)]
        s[f"sd_{name}"] = float(np.std(z))
        s[f"kurt_{name}"] = float(np.mean((z - z.mean()) ** 4) / np.var(z) ** 2 - 3)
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


# ----------------------------------------------------------------------------- synthetic truth, particle filter

BELOW = dict(al0=0.03, om=3.0, ta=8.0, tb=8.0, tbl=2.0, tom=1.0, q=0.005, r=0.0, sig=0.2, sb=0.5, lb=0.3, sa=0.05,
             la=0.3)                  # D0 only: below the oscillatory threshold, noise-sustained (checked admissible in D0)


def synthetic_truth():
    """Test truth only (D0, dry run): a limit-cycle point of the domain with magnetic period ~22 yr, |b| ~ 10, |a| ~ 1.5."""
    return dict(al0=0.05, om=3.0, ta=8.0, tb=8.0, tbl=2.0, tom=1.0, q=0.005, r=0.0, sig=0.2, sb=0.5, lb=0.3, sa=0.05,
                la=0.3)


def pf_loglik(p, A, n_part=4000, seed=DRY_SEED + 900, nst=NST):
    """Bootstrap particle filter (numpy), D0 comparison only (descriptive): same model, observation law and initial law as
    the C filter; stochastic Heun with step <= DT_SIM; systematic resampling at every event with data."""
    rng = np.random.default_rng(seed)
    t, J, n = A["t"], len(A["sdc"]), nst
    fb_ = int(np.flatnonzero(A["hb"])[0])
    fa_ = int(np.flatnonzero(A["ha"])[0])
    b0 = A["yb"][fb_]
    a0 = A["ya"][fa_] if fa_ == fb_ else 0.0
    a = a0 + 1.5 * rng.standard_normal(n_part)
    b = b0 + np.sqrt(SIGMA_B ** 2 + 100.0) * rng.standard_normal(n_part)
    bd0 = p["om"] * a0 - b0 / p["tb"]
    s0 = p["al0"] * b0 / (1 + p["q"] * b0 ** 2 + p["r"] * bd0 ** 2)
    S = s0 + 0.5 * rng.standard_normal((n, n_part))
    G = a0 + 1.5 * rng.standard_normal((n, n_part))
    ub = p["sb"] * rng.standard_normal(n_part)
    ua = p["sa"] * rng.standard_normal(n_part)
    c = 1.0 + A["sdc"][None, :] * rng.standard_normal((n_part, J))
    ks, kg = n / p["tbl"], n / p["tom"]

    def drift(a, b, S, G):
        bd = p["om"] * G[-1] - b / p["tb"]
        src = p["al0"] * b / (1 + p["q"] * b * b + p["r"] * bd * bd)
        dS = np.empty_like(S)
        dG = np.empty_like(G)
        dS[0] = ks * (src - S[0])
        dS[1:] = ks * (S[:-1] - S[1:])
        dG[0] = kg * (a - G[0])
        dG[1:] = kg * (G[:-1] - G[1:])
        return -S[-1] - a / p["ta"], bd, dS, dG

    ll = 0.0
    for i in range(len(t)):
        h = t[i] - t[i - 1] if i else 0.0
        if h > 0:
            ns = int(np.ceil(h / DT_SIM))
            dt = h / ns
            for _ in range(ns):
                xi = p["sig"] * np.sqrt(dt) * rng.standard_normal(n_part)
                da1, db1, dS1, dG1 = drift(a, b, S, G)
                ap, bp, Sp, Gp = a + dt * da1 + xi, b + dt * db1, S + dt * dS1, G + dt * dG1
                da2, db2, dS2, dG2 = drift(ap, bp, Sp, Gp)
                a = a + 0.5 * dt * (da1 + da2) + xi
                b = b + 0.5 * dt * (db1 + db2)
                S = S + 0.5 * dt * (dS1 + dS2)
                G = G + 0.5 * dt * (dG1 + dG2)
            fb, fa = np.exp(-h / p["lb"]), np.exp(-h / p["la"])
            ub = fb * ub + p["sb"] * np.sqrt(1 - fb * fb) * rng.standard_normal(n_part)
            ua = fa * ua + p["sa"] * np.sqrt(1 - fa * fa) * rng.standard_normal(n_part)
        lw = np.zeros(n_part)
        if A["hb"][i]:
            lw += -0.5 * (np.log(2 * np.pi * SIGMA_B ** 2) + (A["yb"][i] - b - ub) ** 2 / SIGMA_B ** 2)
        if A["ha"][i]:
            cj = c[:, A["blk"][i]] if A["blk"][i] >= 0 else 1.0
            s2 = A["sda"][i] ** 2
            lw += -0.5 * (np.log(2 * np.pi * s2) + (A["ya"][i] - cj * a - ua) ** 2 / s2)
        if A["hb"][i] or A["ha"][i]:
            m = lw.max()
            w = np.exp(lw - m)
            ll += m + np.log(w.mean())
            w /= w.sum()
            idx = np.minimum(np.searchsorted(np.cumsum(w), (rng.random() + np.arange(n_part)) / n_part), n_part - 1)
            a, b, S, G, ub, ua, c = a[idx], b[idx], S[:, idx], G[:, idx], ub[idx], ua[idx], c[idx]
    return float(ll)


# ----------------------------------------------------------------------------- selftest

_DATA = {}


def _data():
    if "d" not in _DATA:
        _DATA["d"] = D.events()
        _DATA["A"] = D.arrays(_DATA["d"])
    return _DATA["d"], _DATA["A"]


def record(p, seed, nst=NST):
    data, A = _data()
    (yb, ya), rep = simulate_family(p, data, seed, 0, nst)
    return yb, ya, dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya)), rep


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
    assert loglik(dict(p, q=0.05), B) < l1 and loglik(dict(p, om=1.5), B) < l1            # truth beats wrong points
    # coordinates: round trip, omega violation, M1 has r = 0
    u = to_unit(p, FREE["M2"])
    p_back, viol = from_unit(u, FREE["M2"])
    assert viol == 0.0 and all(np.isclose(p_back[k], p[k]) for k in PARS)
    pm1, _ = from_unit(to_unit(p, FREE["M1"]), FREE["M1"])
    assert pm1["r"] == 0.0
    c = dict(lal0=np.log(0.5), lg=np.log(0.05))                                           # omega = 0.1 < 0.2
    assert np.isclose(om_violation(c), np.log(2.0))
    assert objective(p, 0.0, B) == -l1 and objective(p, 0.01, B) > -l1
    assert len(admissible_starts("M2", SEEDS["sobol"], 2 * N_STARTS)[1]) == 2 * N_STARTS    # starts + rescue starts
    # sign convention (protocol rev. 4): on the synthetic record the annual a correlates positively with bdot
    s = adequacy_stats(p, A, yb, ya)
    assert s is not None and all(np.isfinite(v) for v in s.values()), s
    assert s["coup_corr_a_bdot"] > 0.3, s["coup_corr_a_bdot"]
    # linear theory against the deterministic linear simulation (q = r = 0, sig = 0)
    lin = dict(p, q=0.0, r=0.0, sig=0.0, al0=0.02, om=1.5)
    mode = leading_mode(lin)
    g = sim_grid(lin, 400.0, np.zeros(40000), every=1)
    assert g is not None
    bb = g[0][-20000:]
    zc = np.flatnonzero(np.diff(np.sign(bb)) != 0)
    per_sim = 2 * np.mean(np.diff(zc)) * DT_SIM
    assert abs(per_sim - mode["period"]) < 0.02 * mode["period"], (per_sim, mode)
    peaks = [(zc[k] + np.argmax(np.abs(bb[zc[k]:zc[k + 1]]))) for k in range(len(zc) - 1)]
    growth_sim = float(np.polyfit(np.array(peaks) * DT_SIM, np.log(np.abs(bb[peaks])), 1)[0])
    assert abs(growth_sim - mode["growth"]) < 0.02 * abs(mode["growth"]) + 1e-3, (growth_sim, mode)
    up = dict(lin, al0=0.035, om=3.0)                                    # slowly growing linear mode (no divergence)
    m_up = leading_mode(up)
    gu = sim_grid(up, 200.0, np.zeros(20000), every=1)[0]
    zu = np.flatnonzero(np.diff(np.sign(gu)) != 0)
    pk = [(zu[k] + np.argmax(np.abs(gu[zu[k]:zu[k + 1]]))) for k in range(len(zu) - 1)]
    g_up = float(np.polyfit(np.array(pk) * DT_SIM, np.log(np.abs(gu[pk])), 1)[0])
    assert m_up["growth"] > 0 and abs(g_up - m_up["growth"]) < 0.05 * m_up["growth"] + 1e-3, (g_up, m_up)
    # D1b decision rules, stability path included (synthetic rows, no fits); Lambda tolerance
    n_seq = test_d1b_logic()
    # matched alternative keeps the sd of b within 1%
    p2, rec = matched_alternative(p, 2.0, 0)
    assert p2 is not None and rec["status"] == "realizzabile" and np.isclose(p2["r"], 4 * p2["q"]), rec["status"]
    sd2 = float(np.std(long_run(p2, 0)[0]))
    assert abs(sd2 - rec["target_sd"]) <= AMP_TOL * rec["target_sd"]
    print("D-L selftest OK", dict(ll=round(l1, 2), ll_half_step=round(lh, 2), admissible=det,
                                  linear_mode=mode, period_linear_sim=round(per_sim, 3), growth_linear_sim=round(growth_sim, 5),
                                  growing_mode=m_up, growth_up_sim=round(g_up, 5), d1b_test_sequence=n_seq, q_alt_tau2=rec["q"],
                                  delta_star_tau2=round(rec["delta_star"], 4), corr_a_bdot=round(s["coup_corr_a_bdot"], 3)))


def timing():
    data, A = _data()
    p = synthetic_truth()
    yb, ya, B, _ = record(p, DRY_SEED + 1)
    t0 = time.time()
    for _ in range(20):
        loglik(p, B)
    tl = (time.time() - t0) / 20
    t0 = time.time()
    for _ in range(20):
        admissible(p)
    ta = (time.time() - t0) / 20
    t0 = time.time()
    f = fit("M1", B, n_starts=2)
    tf = time.time() - t0
    print(json.dumps(dict(loglik_s=tl, admissible_s=ta, fit_M1_2starts_s=tf, iterations=f.get("iterations"),
                          fit_ll=f["ll"], true_ll=loglik(p, B)), default=float))


# ----------------------------------------------------------------------------- D0 checks (synthetic only)

def d0_checks(out, parts=("cycles", "recovery", "pf", "profiles")):
    """D0 (protocol § 5), synthetic only: limit cycles above threshold and noise-sustained oscillations below; recovery of
    the parameters and Lambda on two M1 and two M2 records (tau = 3 yr, matched amplitude); particle filter comparison
    (4000 particles, three seeds, five records); profiles of the degeneracies of § 2. Writes D0_<part>.json."""
    out.mkdir(parents=True, exist_ok=True)
    data, A = _data()
    p1 = synthetic_truth()
    res = {}
    if "cycles" in parts:
        cyc = []
        for name, pp in (("sopra soglia", p1), ("sopra soglia, q alto", dict(p1, q=0.05)),
                         ("sotto soglia, ammissibile", BELOW), ("sotto soglia, non ammissibile", dict(p1, al0=0.01, om=1.0)),
                         ("M2 tau 3 anni", dict(p1, r=p1["q"] * 9))):
            mode = leading_mode(pp)
            det = sim_grid(dict(pp, sig=0.0), 2000.0, np.zeros(200000))
            noisy = admissible(pp, detail=True)[1]
            entry = dict(case=name, p=pp, linear_mode=mode, al0_om=pp["al0"] * pp["om"], noisy=noisy, regime=regime(pp))
            if det is not None:
                b = det[0]
                m1, m2 = np.max(np.abs(b[-5000:])), np.max(np.abs(b[-10000:-5000]))
                entry.update(det_last500_max=float(m1), det_prev500_max=float(m2), det_sd_last=float(np.std(b[-5000:])))
            cyc.append(entry)
        res["cycles"] = cyc
        (out / "D0_cycles.json").write_text(json.dumps(cyc, indent=1, default=float) + "\n")
        for e in cyc:
            print("ciclo", e["case"], "crescita lineare", round(e["linear_mode"]["growth"], 4), "periodo",
                  round(e["linear_mode"]["period"], 2), "max |b| det", round(e.get("det_last500_max", np.nan), 3),
                  round(e.get("det_prev500_max", np.nan), 3), "rumore", e["noisy"])
    if "noise" in parts:
        # process noise once per interval between events (primary) against new sigma points and noise at every step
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
        (out / "D0_noise.json").write_text(json.dumps(nz, indent=1, default=float) + "\n")
    if "recovery" in parts:
        p2, rec2 = matched_alternative(p1, 3.0, 0)
        rec = dict(truth_M1=p1, truth_M2=p2, alt=rec2, fits=[])
        for name, pp in (("M1", p1), ("M2", p2)):
            for r in range(2):
                yb, ya, B, _ = record(pp, DRY_SEED + 100 + 10 * (name == "M2") + r)
                t0 = time.time()
                fp = fit_pair(B)
                rec["fits"].append(dict(truth=name, r=r, seconds=time.time() - t0, Lam=fp["Lam"],
                                        fit_M1=fp["f1"]["p"] if fp["f1"] else None, fit_M2=fp["f2"]["p"] if fp["f2"] else None,
                                        stable=[fp["f1"]["stable"] if fp["f1"] else None,
                                                fp["f2"]["stable"] if fp["f2"] else None],
                                        ll_true=loglik(pp, B), ll_M1=fp["f1"]["ll"] if fp["f1"] else None,
                                        ll_M2=fp["f2"]["ll"] if fp["f2"] else None))
                x = rec["fits"][-1]
                print("recupero", name, r, "s", round(x["seconds"]), "Lam", x["Lam"], "ll vero", round(x["ll_true"], 1),
                      "ll M1", x["ll_M1"], "ll M2", x["ll_M2"], flush=True)
                (out / "D0_recovery.json").write_text(json.dumps(rec, indent=1, default=float) + "\n")
        res["recovery"] = rec
    if "pf" in parts:
        p2, _ = matched_alternative(p1, 3.0, 0)
        pf = []
        for r in range(5):
            pp = p1 if r < 3 else p2
            yb, ya, B, _ = record(pp, DRY_SEED + 200 + r)
            lu, lpf = loglik(pp, B), [pf_loglik(pp, B, seed=DRY_SEED + 900 + s) for s in range(3)]
            pf.append(dict(r=r, truth="M1" if r < 3 else "M2", ukf=lu, pf=lpf, pf_mean=float(np.mean(lpf)),
                           pf_sd=float(np.std(lpf, ddof=1)), diff=float(lu - np.mean(lpf))))
            print("UKF-PF", pf[-1]["truth"], round(lu, 2), round(pf[-1]["pf_mean"], 2), "+-", round(pf[-1]["pf_sd"], 2),
                  flush=True)
        res["pf"] = pf
        (out / "D0_pf.json").write_text(json.dumps(pf, indent=1, default=float) + "\n")
    if "profiles" in parts:
        # one-dimensional profiles of the quasi-likelihood on a synthetic M1 record, the other parameters at the truth
        # (cheap screen of the degeneracies of § 2; the full profiles with re-optimization are run by d0 --profiles-full)
        yb, ya, B, _ = record(p1, DRY_SEED + 300)
        prof = {}
        grids = dict(al0_om=np.linspace(0.6, 1.6, 11), q=np.linspace(0.0, 0.03, 13), sig=np.linspace(0.0, 0.4, 9),
                     tbl=np.linspace(0.5, 4.0, 8), tom=np.linspace(0.5, 4.0, 8), ta=np.linspace(2.0, 15.0, 8),
                     r=np.linspace(0.0, 0.2, 9))
        for k, g in grids.items():
            vals = []
            for x in g:
                pp = dict(p1, al0=p1["al0"] * x) if k == "al0_om" else dict(p1, **{k: float(x)})
                vals.append(loglik(pp, B) if admissible(pp) else None)
            prof[k] = dict(grid=g.tolist(), ll=vals)
        res["profiles"] = prof
        (out / "D0_profiles.json").write_text(json.dumps(prof, indent=1, default=float) + "\n")
        for k, v in prof.items():
            ll = [x for x in v["ll"] if x is not None]
            print("profilo", k, "ammissibili", len(ll), "/", len(v["ll"]), "argmax",
                  v["grid"][int(np.nanargmax([np.nan if x is None else x for x in v["ll"]]))] if ll else None)
    return res


# ----------------------------------------------------------------------------- stages D1 and D1b (first receipt)

def write_json(path, obj):
    """Atomic JSON write (temporary file, then rename)."""
    tmp = path.with_suffix(path.suffix + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(obj, indent=1, default=float, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def run_tasks(path, tasks, worker, procs):
    """D._run_tasks (resume by key) after dropping a truncated last line left by a run stopped at the end of a night."""
    if path.is_file():
        raw = path.read_bytes()
        if raw and not raw.endswith(b"\n"):
            os.truncate(path, raw.rfind(b"\n") + 1)          # complete lines are kept in place
            print(f"{path.name}: truncated last line dropped", flush=True)
    return D._run_tasks(path, tasks, worker, procs)


def regime(p, nst=NST):
    """Protocol § 1: linear mode and, at the given point, the deterministic behaviour (2000 yr, sigma = 0): stable limit
    cycle if the maximum |b| of the last two 500-yr windows agree within 1% and exceeds 0.5; damped oscillation if the
    leading mode decays; otherwise 'ciclo limite non verificato'."""
    mode = leading_mode(p, nst)
    g = sim_grid(dict(p, sig=0.0), 2000.0, np.zeros(200000), nst)
    out = dict(linear_mode=mode, admissible=admissible(p, nst, detail=True)[1])
    if g is None:
        return dict(out, regime="divergente")
    m1, m2 = float(np.max(np.abs(g[0][-5000:]))), float(np.max(np.abs(g[0][-10000:-5000])))
    out.update(det_max_last500=m1, det_max_prev500=m2)
    if mode["growth"] > 0:
        stable = bool(m1 > 0.5 and abs(m1 - m2) <= 0.01 * m1)
        out["regime"] = "ciclo limite stabile" if stable else "ciclo limite non verificato"
    else:
        out["regime"] = "oscillazioni smorzate sostenute dal rumore"
    return out


def _d1_worker(task):
    data, A = _data()
    (y, replaced) = simulate_family(task["p"], data, task["seed0"], task["r"])
    out = dict(key=task["key"], r=task["r"], replaced=replaced)
    if y is None:
        return dict(out, diverged=True)
    yb, ya = y
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    f = fit("M1", B, seed=task["sobol"])
    out.update(diverged=False, ok=f["ok"], stable=f["stable"], ll=f["ll"], p=f["p"], n_failed=f["n_failed"],
               n_end_inadmissible=f.get("n_end_inadmissible"), rescue=f.get("rescue"), reason=f.get("reason"))
    if f["ok"]:
        out["stats"] = adequacy_stats(f["p"], A, yb, ya)
    return out


def d1(out, obs, procs, limit=None, seeds=SEEDS):
    """D1 (protocol § 5): M1 on the observed record, adequacy against 200 simulated-and-refitted records. No M2."""
    out.mkdir(parents=True, exist_ok=True)
    data, A = _data()
    yb, ya = obs
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    fobs_path = out / "D1_OBS_FIT.json"
    if fobs_path.is_file():
        f = json.loads(fobs_path.read_text())
    else:
        f = fit("M1", B, seed=seeds["sobol"])
        f = dict(f, stats=adequacy_stats(f["p"], A, yb, ya) if f["ok"] else None)
        write_json(fobs_path, f)
    if not f["ok"]:                        # R3: recorded as an outcome, not an error repeated at every resume
        res = dict(stage="D1", proceed=False, adequate=False, calibrated=False, observed_fit_stable=False,
                   reason=f"fit osservato di M1 fallito: {f.get('reason') or 'nessuna partenza convergente'}",
                   observed_fit=dict(n_failed=f.get("n_failed"), n_starts=f.get("n_starts")))
        write_json(out / "D1_ADEQUACY.json", res)
        print(json.dumps(res, ensure_ascii=False), flush=True)
        return res
    n = N_D1 if limit is None else min(limit, N_D1)
    tasks = [dict(key=f"d1:{r}", p=f["p"], seed0=seeds["d1"], r=r, sobol=seeds["sobol"]) for r in range(n)]
    reps = run_tasks(out / "D1_REPLICATES.jsonl", tasks, _d1_worker, procs)
    good = [x for x in reps if not x.get("diverged") and x.get("ok") and x.get("stats")]
    n_fail = sum(1 for x in reps if x.get("diverged") or not x.get("ok"))
    n_unst = sum(1 for x in good if not x["stable"])
    n_repl = sum(1 for x in reps if x.get("replaced"))
    Z, thr, adequate, z, dropped, crit_cal = D.joint_maxz(f["stats"], [x["stats"] for x in good])
    res = dict(stage="D1", observed_fit=dict(p=f["p"], ll=f["ll"], stable=f["stable"], at_bound=f.get("at_bound"),
                                             n_failed=f.get("n_failed"), n_end_inadmissible=f.get("n_end_inadmissible")),
               regime=regime(f["p"]), replicates=len(reps), failed=n_fail, unstable=n_unst, replaced=n_repl,
               starts_failed_total=int(sum(x.get("n_failed") or 0 for x in reps)),
               Z_obs=Z, Z_threshold=thr, z=z, statistics_dropped=dropped, adequate=adequate,
               criterion_calibrated=crit_cal, divergence_ok=bool(n_repl <= 0.05 * len(reps)),
               calibrated=bool(n_fail <= 0.05 * len(reps) and n_unst <= 0.10 * max(len(good), 1) and crit_cal
                               and n_repl <= 0.05 * len(reps)),
               note="solo M1; nessun fit di M2 né Λ sui dati osservati in D1")
    res["observed_fit_stable"] = bool(f["stable"])
    res["proceed"] = bool(res["adequate"] and res["calibrated"] and f["stable"])     # rev. 5: unstable observed fit stops
    write_json(out / "D1_ADEQUACY.json", res)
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
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    fp = fit_pair(B, seed=task["sobol"])
    f1, f2 = fp["f1"] or {}, fp["f2"] or {}
    out.update(diverged=False, ok=fp["ok"], Lam=fp["Lam"], Lam_raw=fp.get("Lam_raw"), Lam_negative=fp.get("Lam_negative"),
               reason=fp.get("reason"), stable1=f1.get("stable"), stable2=f2.get("stable"), p1=f1.get("p"), p2=f2.get("p"),
               n_failed1=f1.get("n_failed"), n_failed2=f2.get("n_failed"), rescue1=f1.get("rescue"), rescue2=f2.get("rescue"),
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
    B = dict(A, yb=np.nan_to_num(yb), ya=np.nan_to_num(ya))
    fp = fit_pair(B, seed=task["sobol2"])
    f1, f2 = fp["f1"] or {}, fp["f2"] or {}
    return dict(key=task["key"], Lam2=fp["Lam"], ok=fp["ok"], Lam_raw=fp.get("Lam_raw"), Lam_negative=fp.get("Lam_negative"),
                reason=fp.get("reason"), stable1=f1.get("stable"), stable2=f2.get("stable"), rescue1=f1.get("rescue"),
                rescue2=f2.get("rescue"), n_failed1=f1.get("n_failed"), n_failed2=f2.get("n_failed"))


def d1b_families(out, seeds=SEEDS):
    """Null, verification, perturbed nulls and matched alternatives. Saved once in D1B_FAMILIES.json and reused on resume.
    The perturbed nulls are chosen on the D1 refits sorted by record index (independent of completion order)."""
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
    write_json(fam_path, fams)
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


def summarize_d1b(tasks, rows, stab, thr, d1reps, alts):
    """Decision rules of D1b (protocol § 5). Power is reported on the fitted records and on the whole programmed procedure
    (failed or divergent records count as non-detections); the verdict uses the whole procedure (rev. 5)."""
    programmed = {}
    for x in tasks:
        programmed[x["fam"]] = programmed.get(x["fam"], 0) + 1
    by = {}
    for x in rows:
        by.setdefault(x["fam"], []).append(x)
    res = dict(stage="D1b", Lam_threshold=thr, families={})
    for f, v in sorted(by.items()):
        g = [x for x in v if x.get("ok") and not x.get("diverged")]
        n_bad = len(v) - len(g)
        unst = sum(1 for x in g if not (x["stable1"] and x["stable2"]))
        n_rep = sum(1 for x in v if x.get("replaced"))
        e = dict(programmed=programmed.get(f, len(v)), records=len(v), failed=n_bad, unstable=unst, replaced=n_rep,
                 fits_ok=len(g), divergence_ok=bool(n_rep <= 0.05 * len(v)),
                 calibrated=bool(len(g) > 0 and n_bad <= 0.05 * len(v) and unst <= 0.10 * max(len(g), 1)
                                 and n_rep <= 0.05 * len(v)),
                 Lam_negative=sum(1 for x in g if x.get("Lam_negative")),
                 Lam_negative_beyond_tol=sum(1 for x in v if x.get("reason") == LAM_FAIL),
                 starts_failed=int(sum((x.get("n_failed1") or 0) + (x.get("n_failed2") or 0) for x in v)),
                 end_points_inadmissible=int(sum(x.get("n_end_inadmissible") or 0 for x in v)))
        if f != "cal":
            k = sum(1 for x in g if x["Lam"] > thr)
            e["exceed"] = D.wilson(k, len(g))
        if f in ("ver", "pert_lo", "pert_hi"):
            e["level_ok"] = bool(e["exceed"][2] is not None and e["exceed"][2] <= 0.10)
        if f == "ver":
            rej = [not D.joint_maxz(x["stats1"], d1reps)[2] for x in g if x.get("stats1")]
            if not rej:
                rej = [True]
            e["adequacy_rejection"] = D.wilson(sum(rej), len(rej))
            e["adequacy_check"] = ("troppo severo" if e["adequacy_rejection"][2] > 0.10 else
                                   "inefficace" if sum(rej) == 0 else "ok")
        if f.startswith("alt"):
            if not e["divergence_ok"]:
                e["status"] = "irrealizzabile (più del 5% di simulazioni divergenti)"
            seq = 0
            for x in g:
                if not x.get("stats1") or not x.get("stats2"):
                    continue
                m1ok = D.joint_maxz(x["stats1"], d1reps)[2]
                others = [y["stats2"] for y in g if y is not x and y.get("stats2")]
                m2ok = D.joint_maxz(x["stats2"], others)[2]
                st = stab.get(x["key"])
                stable_lam = bool(st and st["ok"] and abs(st["Lam2"] - x["Lam"]) <= 0.5)
                seq += bool(m1ok and x["Lam"] > thr and stable_lam and m2ok)
            e.update({k: alts[f][k] for k in ("tau_yr", "delta_star", "q") if k in alts[f]},
                     power_lambda=e["exceed"], power_sequence_fitted=D.wilson(seq, len(g)),
                     power_sequence=D.wilson(seq, e["programmed"]), sequence_detections=seq)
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
        ps = fam[chosen]["power_sequence"]
        res["power"] = dict(alternative=chosen, delta_star=fam[chosen]["delta_star"], tau_yr=fam[chosen]["tau_yr"],
                            delta_star_at_least_20=bool(big), power_sequence=ps,
                            power_sequence_fitted=fam[chosen]["power_sequence_fitted"],
                            family_calibrated=fam[chosen]["calibrated"],
                            adequate=bool(fam[chosen]["calibrated"] and ps[1] is not None and ps[1] >= 0.80))
    res["alternatives_infeasible"] = [k for k, v in alts.items() if not v["feasible"]]
    res["note"] = "nessun fit di M2 né Λ sui dati osservati in D1b"
    return res


def d1b(out, procs, limit=None, dry_run=False, seeds=SEEDS, limit_cal=None):
    """D1b (protocol § 5): calibration, level checks, power of the whole sequence. No observed M2. dry_run: the reduced
    dry run outside results/ exercises D1b even when its small D1 does not pass."""
    d1r = json.loads((out / "D1_ADEQUACY.json").read_text())
    if not d1r["proceed"] and not dry_run:
        raise SystemExit("D1b refused: D1 did not pass (model inadequate or not calibrated)")
    fams = d1b_families(out, seeds)
    tasks = d1b_tasks(fams, limit, limit_cal)
    rows = run_tasks(out / "D1B_REPLICATES.jsonl", tasks, _pair_worker, procs)
    good_cal = [x for x in rows if x["fam"] == "cal" and x.get("ok") and not x.get("diverged")]
    lam_cal = np.array([x["Lam"] for x in good_cal])
    thr = float(np.quantile(lam_cal, 0.95, method="higher")) if len(lam_cal) >= 20 else np.inf
    tmap = {x["key"]: x for x in tasks}
    stab_tasks = [dict(tmap[x["key"]]) for x in rows if x["fam"].startswith("alt") and x.get("ok")
                  and not x.get("diverged") and x["Lam"] > thr]
    stab = {x["key"]: x for x in run_tasks(out / "D1B_STABILITY.jsonl", stab_tasks, _stab_worker, procs)}
    d1reps = [x["stats"] for x in D._jsonl(out / "D1_REPLICATES.jsonl") if x.get("ok") and x.get("stats")]
    res = summarize_d1b(tasks, rows, stab, thr, d1reps, fams["alternatives"])
    write_json(out / "D1B_SUMMARY.json", res)
    print(json.dumps(dict(calibrated=res["calibrated"], threshold=thr, power=res["power"]), default=float))
    return res


def test_d1b_logic():
    """Synthetic unit test of the D1b decision rules, stability path included (no fits)."""
    rng = np.random.default_rng(11)
    st = lambda: dict(x=float(rng.normal()), y=float(rng.normal()))  # noqa: E731
    d1reps = [st() for _ in range(60)]
    alts = {"alt0": dict(tau_yr=1.0, delta_star=0.25, q=0.01, feasible=True), "alt1": dict(tau_yr=2.0, feasible=False)}
    tasks, rows, stab = [], [], {}
    for f in ("cal", "ver", "pert_lo", "pert_hi", "alt0"):
        for r in range(40):
            key = f"{f}:{r}"
            tasks.append(dict(key=key, fam=f))
            if (f == "ver" and r == 0) or (f == "alt0" and r == 39):
                rows.append(dict(key=key, fam=f, r=r, diverged=True) if f == "ver" else
                            dict(key=key, fam=f, r=r, ok=False, diverged=False, reason=LAM_FAIL))
                continue
            lam = float(rng.chisquare(1)) * 0.3 if f != "alt0" else 20.0 + r
            row = dict(key=key, fam=f, r=r, ok=True, diverged=False, Lam=lam, stable1=True, stable2=True,
                       stats1=st(), stats2=st() if f == "alt0" else None)
            rows.append(row)
            if f == "alt0":
                stab[key] = dict(key=key, ok=True, Lam2=lam + (0.1 if r < 30 else 2.0))
    res = summarize_d1b(tasks, rows, stab, 3.0, d1reps, alts)
    a = res["families"]["alt0"]
    assert res["families"]["ver"]["programmed"] == 40 and res["families"]["ver"]["fits_ok"] == 39
    assert a["exceed"][0] == 1.0 and a["sequence_detections"] <= 30 and a["sequence_detections"] >= 20
    assert res["power"]["alternative"] == "alt0" and res["alternatives_infeasible"] == ["alt1"]
    assert a["programmed"] == 40 and a["fits_ok"] == 39 and a["Lam_negative_beyond_tol"] == 1
    assert np.isclose(a["power_sequence"][0], a["sequence_detections"] / 40)
    assert np.isclose(a["power_sequence_fitted"][0], a["sequence_detections"] / 39)
    return a["sequence_detections"]


# ----------------------------------------------------------------------------- freeze, receipts, dry run

def inputs():
    return [PROTOCOL, CSRC, Path(__file__).resolve(), Path(D.__file__).resolve()] + [D.MWO / v for v in D.INPUTS.values()]


def freeze(approval):
    if not PROTOCOL.is_file() or not approval.strip():
        raise SystemExit("D-L freeze requires the final protocol and an approval")
    D.check_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_D_L_D1_D1B", approval=approval, seeds=SEEDS, adm_seed=ADM_SEED, amp_seed=AMP_SEED,
                       sha256={str(p): D.sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("D-L refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    now = {str(p): D.sha(p) for p in inputs()}
    if r.get("stage") != "EQ8_D_L_D1_D1B" or any(r["sha256"].get(k) != v for k, v in now.items()):
        raise SystemExit("D-L refused: receipt or fingerprints differ")
    D.check_inputs()


def observed():
    data = D.events(read_values=True)
    return data["ev"].yb.to_numpy(), data["ev"].ya.to_numpy()


def dry(out, procs, limit_d1, limit_d1b, limit_cal=20):
    """Reduced D1 + D1b on a synthetic 'observed' record (test truth), outside results/, with seeds outside the registry
    (DRY_SEEDS): limit_d1 records in D1 (>= 20 for the joint criterion), limit_cal null records (finite threshold) and
    limit_d1b records for the other D1b families; D1b runs in any case."""
    if out.resolve().is_relative_to(OUT.resolve().parent):
        raise SystemExit("dry run must be written outside results/")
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
    ap.add_argument("--parts", default="cycles,noise,recovery,pf,profiles")
    ap.add_argument("--approval", default="")
    a = ap.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "timing":
        timing()
    elif a.stage == "d0":
        d0_checks(a.out or Path("/tmp/eq8_dl_d0"), tuple(a.parts.split(",")))
    elif a.stage == "dry":
        dry(a.out or Path("/tmp/eq8_dl_dry"), a.procs, a.limit, a.limit_d1b, a.limit_cal)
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
