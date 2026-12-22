#!/usr/bin/env python3
"""Equation (8), dynamo fit M-AQ with the extended observation law (docs/PROTOCOL_EQ8_D_MAQ.md, frozen copy of the
reviewed draft): secondary closure, different from the note (the literal closure of Eqs. 1-2 is D-L). Unscented Kalman
quasi-likelihood and simulators in C (scripts/eq8_maq_filter.c). Extended observation law (Gianluca's choice, 22/12):
free scale factors kappa of the white observation sd's (kappa_b and one kappa per S27 block group of a), long and short
OU discrepancies for b and a. Data, blocks and the joint adequacy criterion come unchanged from the M-AQ draft driver
(scripts/eq8_d_dynamo.py); the pure D1b decision rules, the atomic writer and the resumable task runner from the frozen
D-L driver (scripts/eq8_dl_dynamo.py). Neither is modified. SIGNED_CR_FINAL is only the observation of b. MWO repository
read only. Post hoc and not blind (protocol header).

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
import eq8_d_dynamo as D  # noqa: E402  (M-AQ draft driver: data, blocks, adequacy criterion; imported, not modified)
import eq8_dl_dynamo as DL  # noqa: E402  (frozen D-L driver: pure D1b rules, writer, runner; imported, not modified)

BL = D.BL
PROTOCOL = BL / "docs/PROTOCOL_EQ8_D_MAQ.md"
OUT = BL / "results/EQ8_D_MAQ"
RECEIPT = OUT / "FREEZE_MAQ.json"
CSRC = BL / "scripts/eq8_maq_filter.c"
SIGMA_B = D.SIGMA_B
DT_FILTER, DT_SIM = 0.02, 0.01
SPIN, BURN, B0 = 300.0, 100.0, 5.0
BIG = 200.0
# admissibility (protocol § 2): 300 yr deterministic from (b, v) = (5, 0), then 1000 yr with the fixed-seed noise
ADM_SEED, ADM_YEARS, ADM_EVERY = 44_799_000, 1000.0, 10
ADM_PERIOD, ADM_SD = (16.0, 30.0), (3.0, 30.0)
# amplitude matching of the alternatives (protocol § 6, D1b): sd of b over 10 000 yr, seed 44_798_000 + j
AMP_SEED, AMP_YEARS, AMP_GRID, AMP_BISECT, AMP_TOL = 44_798_000, 10_000.0, 41, 30, 0.01
TAU_ALT = (1.0, 2.0, 3.0, 5.0)

DYN = ("k", "mu", "Om", "sig", "lam", "q", "r")
OU = ("sub", "lub", "swb", "lwb", "sua", "lua", "swa", "lwa")
# kappa groups (protocol § 4.1): one per S27 block with >= 50 observations; MWO_b3 -> MWO_b2, WSO_fill -> MWO_b1
KAPPA_A = ("kHMI", "kMDI", "kMWO0", "kMWO1", "kMWO2", "kFAC")
KAPPA_OF_BLOCK = {"HMI": "kHMI", "MDI": "kMDI", "MWO_b0": "kMWO0", "MWO_b1": "kMWO1", "WSO_fill": "kMWO1",
                  "MWO_b2": "kMWO2", "MWO_b3": "kMWO2", "faculae": "kFAC"}
KAPPA = ("kb",) + KAPPA_A
PARS = DYN + OU + KAPPA
# fit coordinates (protocol § 2): logarithmic for strictly positive parameters, linear where the zero bound is reachable
COORDS = dict(k=("log", 0.02, 0.12), mu=("lin", 0.0, 0.5), Om=("log", 1.2, 2.0), sig=("lin", 0.0, 0.6),
              lam=("lin", 0.0, 0.5), q=("lin", 0.0, 0.12), r=("lin", 0.0, 2.0),
              sub=("lin", 0.0, 3.0), lub=("log", 0.5, 6.0), swb=("lin", 0.0, 3.0), lwb=("log", 0.02, 0.5),
              sua=("lin", 0.0, 0.5), lua=("log", 0.5, 6.0), swa=("lin", 0.0, 0.5), lwa=("log", 0.02, 0.5),
              **{k: ("log", 0.05, 4.0) for k in KAPPA})
FREE = {"M1": tuple(c for c in PARS if c != "r"), "M2": PARS}
# structured restarts from the best point (protocol § 5): (s_w,a, l_w,a, s_w,b, l_w,b)
STRUCT_W = ((0.05, 0.05, 0.5, 0.05), (0.15, 0.2, 1.0, 0.2))
N_STARTS, MAX_STARTS = 4, 1024
FTOL, GTOL, MAXITER = 1e-10, 1e-6, 500
PENALTY = 1e10
STABLE_TOL = 0.5
LAM_TOL = 1.0
LAM_FAIL = DL.LAM_FAIL
# rev. 2 (Codex, round 1): 44_700_000-44_799_999; the 44_5... block was used by the dry run of the original M-AQ draft
SEEDS = dict(d1=44_700_000, cal=44_710_000, ver=44_720_000, pert_lo=44_725_000, pert_hi=44_727_000, alt=44_730_000,
             d2b=44_750_000, d3=44_760_000, cov=44_770_000, sobol=44_790_000, sobol_obs2=44_790_001)
REPLACE_OFFSET = 500
DRY_SEED = 90_580_000
DRY_SEEDS = {k: v - 44_700_000 + 90_590_000 for k, v in SEEDS.items()}   # dry run only (90_580_000-90_699_999)
DRY_ADM_SEED, DRY_AMP_SEED = 90_699_000, 90_698_000                    # dry run: admissibility and matching (Codex R1)
N_D1, N_CAL, N_VER, N_PERT, N_ALT = 200, 200, 200, 200, 100


# ----------------------------------------------------------------------------- C library

def _lib():
    so = Path("/tmp") / f"eq8_maq_filter_{D.sha(CSRC)[:12]}.so"
    if not so.is_file():
        tmp = so.with_suffix(f".{os.getpid()}.so")
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(tmp), str(CSRC), "-lm"], check=True)
        os.replace(tmp, so)
    lib = ctypes.CDLL(str(so))
    Dp, I, c_int, c_dbl = ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_double
    lib.ukf_loglik.argtypes = [c_int, Dp, I, Dp, I, Dp, Dp, I, c_int, Dp, Dp, c_dbl, c_int, Dp, Dp, Dp]
    lib.ukf_loglik.restype = c_int
    lib.sim_latent.argtypes = [c_int, Dp, Dp, c_dbl, c_dbl, c_dbl, c_dbl, Dp, Dp, Dp]
    lib.sim_latent.restype = c_int
    lib.sim_grid.argtypes = [Dp, c_dbl, c_dbl, c_int, c_int, c_dbl, Dp, Dp, Dp]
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
    """C parameter vector (k, mu, Om, sig, lam, q, r, sub, lub, swb, lwb, sua, lua, swa, lwa, kappa_b sigma_b)."""
    return np.array([p[n] for n in DYN + OU] + [p["kb"] * SIGMA_B], float)


# ----------------------------------------------------------------------------- data

_DATA = {}


def _data():
    """Events, blocks and arrays of the M-AQ draft driver, plus the kappa group of every a observation."""
    if "d" not in _DATA:
        data = D.events()
        A = D.arrays(data)
        names = data["ev"].a_block.to_numpy()
        unknown = set(names) - set(KAPPA_OF_BLOCK) - {""}
        if unknown:
            raise SystemExit(f"M-AQ: no kappa group for blocks {unknown}")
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
                          _i(A["blk"]), len(A["sdc"]), _d(A["sdc"]), _d(cpar(p)), DT_FILTER if dt is None else dt,
                          int(noise_steps), ctypes.byref(ll), _d(ib) if innovations else None,
                          _d(ia) if innovations else None)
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


def sim_grid(p, years, z, dt=DT_SIM, every=ADM_EVERY):
    """b and v every `every` steps over `years` of noisy run after the 300-yr deterministic spin-up from (5, 0)."""
    ns = int(round(years / dt))
    b, v = np.empty(ns // every), np.empty(ns // every)
    rc = lib().sim_grid(_d(cpar(p)), dt, SPIN, ns, every, B0, _d(z), _d(b), _d(v))
    return None if rc != 0 else (b, v)


_Z = {}


def fixed_normals(seed, n):
    key = (seed, n)
    if key not in _Z:
        _Z[key] = np.random.default_rng(seed).standard_normal(n)
    return _Z[key]


_ADM = {}


def admissible(p, detail=False):
    """Protocol § 2: no divergence, dominant magnetic period of b in 16-30 yr (periodogram of the 1000 noisy years), sd of b
    in 3-30. Deterministic (same fixed-seed noise for every point and call); depends only on the dynamical parameters."""
    key = tuple(float(p[k]) for k in DYN)
    if key not in _ADM:
        if len(_ADM) > 20000:
            _ADM.clear()
        z = fixed_normals(ADM_SEED, int(round(ADM_YEARS / DT_SIM)))
        g = sim_grid(p, ADM_YEARS, z)
        if g is None:
            _ADM[key] = (False, dict(diverged=True))
        else:
            b = g[0]
            f = np.fft.rfftfreq(len(b), DT_SIM * ADM_EVERY)
            pw = np.abs(np.fft.rfft(b - b.mean())) ** 2
            kk = 1 + int(np.argmax(pw[1:]))
            period, sd = float(1.0 / f[kk]), float(np.std(b))
            _ADM[key] = (bool(ADM_PERIOD[0] <= period <= ADM_PERIOD[1] and ADM_SD[0] <= sd <= ADM_SD[1]),
                         dict(diverged=False, period=period, sd_b=sd))
    ok, det = _ADM[key]
    return (ok, dict(det)) if detail else ok


def ou_path(t, s, ell, z0, z):
    x = np.empty(len(t))
    xc = s * z0
    for i in range(len(t)):
        h = t[i] - t[i - 1] if i else 0.0
        f = np.exp(-h / ell)
        xc = f * xc + s * np.sqrt(1 - f * f) * z[i]
        x[i] = xc
    return x


def simulate(p, data, seed):
    """One synthetic record (protocol § 5): latent path, long and short OU discrepancies from stationarity, block scales
    once per record, white observation noise with the kappa-scaled sd's. None if the latent path diverges."""
    _, A = _data()
    rng = np.random.default_rng(seed)
    t = A["t"]
    lat = sim_latent(p, t, rng.standard_normal(n_noise(t)))
    if lat is None:
        return None
    b, v = lat
    scales = 1.0 + data["sdc"] * rng.standard_normal(len(data["sdc"]))
    c = np.where(A["blk"] >= 0, scales[np.maximum(A["blk"], 0)], 1.0)
    disc = {}
    for s, ell in (("sub", "lub"), ("swb", "lwb"), ("sua", "lua"), ("swa", "lwa")):
        z0 = rng.standard_normal()
        disc[s] = ou_path(t, p[s], p[ell], z0, rng.standard_normal(len(t)))
    eb, ea = rng.standard_normal(len(t)), rng.standard_normal(len(t))
    yb = np.where(A["hb_ok"], b + disc["sub"] + disc["swb"] + p["kb"] * SIGMA_B * eb, np.nan)
    ya = np.where(A["ha"] == 1, c * v / p["Om"] + disc["sua"] + disc["swa"] + sda_scaled(p, A) * ea, np.nan)
    return yb, ya


def simulate_family(p, data, seed0, r):
    """Record r of a family: seed0 + r; a divergent path is replaced by seed0 + REPLACE_OFFSET + r (counted)."""
    y = simulate(p, data, seed0 + r)
    if y is not None:
        return y, False
    return simulate(p, data, seed0 + REPLACE_OFFSET + r), True


# ----------------------------------------------------------------------------- fitting (protocol § 5)

def from_unit(u, free, fixed=None):
    """Unit box -> physical parameters; fixed: physical values of the non-free parameters (r = 0 in M1)."""
    p = {"r": 0.0, **(fixed or {})}
    for k, x in zip(free, u):
        kind, lo, hi = COORDS[k]
        x = float(np.clip(x, 0.0, 1.0))
        p[k] = float(np.exp(np.log(lo) + x * (np.log(hi) - np.log(lo)))) if kind == "log" else lo + x * (hi - lo)
    return p


def to_unit(p, free):
    out = []
    for k in free:
        kind, lo, hi = COORDS[k]
        x = (np.log(p[k]) - np.log(lo)) / (np.log(hi) - np.log(lo)) if kind == "log" else (p[k] - lo) / (hi - lo)
        out.append(float(np.clip(x, 0.0, 1.0)))
    return np.array(out)


def admissible_starts(model, seed, n_starts=N_STARTS, fixed=None):
    free = tuple(k for k in FREE[model] if not (fixed and k in fixed))
    pts = qmc.Sobol(len(free), scramble=True, seed=seed).random(MAX_STARTS)
    kept = []
    for u in pts:
        if admissible(from_unit(u, free, fixed)):
            kept.append(u)
            if len(kept) == n_starts:
                break
    return free, kept


def fit(model, A, seed=SEEDS["sobol"], extra_starts=(), fixed=None, n_starts=N_STARTS):
    """Multi-start L-BFGS-B in the unit box (protocol § 5). A start converges only if the restart declares success and its
    end point is admissible with a finite likelihood. After the Sobol (+ extra) starts, two structured restarts from the
    best point (short discrepancies in two fixed modes); if not stable, the next n_starts admissible Sobol points."""
    free, pool = admissible_starts(model, seed, 2 * n_starts, fixed)
    if len(pool) < n_starts:
        return dict(ok=False, ll=None, p=None, stable=False, n_failed=0, n_starts=0,
                    reason=f"solo {len(pool)} partenze ammissibili su {MAX_STARTS} punti di Sobol")

    def obj(u):
        ll = loglik(from_unit(u, free, fixed), A)
        return PENALTY if ll is None else -ll

    res, n_end_inadmissible = [], 0

    def run(starts):
        nonlocal n_end_inadmissible
        for u0 in starts:
            try:
                r = minimize(obj, np.clip(u0, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                             options=dict(ftol=FTOL, gtol=GTOL, maxiter=MAXITER))
                r = minimize(obj, np.clip(r.x, 0, 1), method="L-BFGS-B", bounds=[(0, 1)] * len(free),
                             options=dict(ftol=FTOL, gtol=GTOL, maxiter=MAXITER))
                p = from_unit(r.x, free, fixed)
                adm = admissible(p)
                ll = loglik(p, A) if adm else None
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
        bp = from_unit(good[0][1], free, fixed)
        run([to_unit(dict(bp, swa=a1, lwa=a2, swb=b1, lwb=b2), free) for a1, a2, b1, b2 in STRUCT_W])
        good, stable = judge()
    rescued = False
    n_rescue = 0
    if not stable:
        # rev. 2 (Codex, code round 1): the rescue uses the next admissible points of the same Sobol sequence that exist
        # within MAX_STARTS draws; fewer than n_starts (sequence exhausted) is recorded as an incomplete rescue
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
    return dict(ok=True, ll=-best[0], p=from_unit(best[1], free, fixed), stable=stable, **common,
                at_bound=[k for k, x in zip(free, best[1]) if x < 1e-6 or x > 1 - 1e-6],
                iterations=[x[3] for x in res])


def fit_pair(A, seed=SEEDS["sobol"]):
    """M1 and M2 on the same record; M2 also starts from the M1 optimum with r = 0, so l2 >= l1 up to the optimizer."""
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


# ----------------------------------------------------------------------------- linear theory, regime, alternatives

def leading_mode(p):
    """b'' = -k Om b + (mu - lam) b': growth (mu - lam)/2 and magnetic period 2 pi / sqrt(k Om - (mu - lam)^2 / 4)."""
    g = 0.5 * (p["mu"] - p["lam"])
    w2 = p["k"] * p["Om"] - g * g
    return dict(growth=float(g), period=float(2 * np.pi / np.sqrt(w2)) if w2 > 0 else float("inf"))


def regime(p):
    """Protocol § 6, D1: stable limit cycle if mu > lam and the maximum |b| of the deterministic run agrees within 1% in two
    successive 500-yr windows (no extra amplitude threshold: Codex, code round 1); noise-sustained damped oscillations if
    mu < lam; marginal if mu = lam within 1e-9 (rev. 2, Codex round 1)."""
    mode = leading_mode(p)
    g = sim_grid(dict(p, sig=0.0), 2000.0, np.zeros(200000))
    out = dict(linear_mode=mode, admissible=admissible(p, detail=True)[1])
    if g is None:
        return dict(out, regime="divergente")
    m1, m2 = float(np.max(np.abs(g[0][-5000:]))), float(np.max(np.abs(g[0][-10000:-5000])))
    out.update(det_max_last500=m1, det_max_prev500=m2)
    if abs(p["mu"] - p["lam"]) <= 1e-9:
        out["regime"] = "marginale (μ = λ): nessuna crescita lineare"
    elif mode["growth"] > 0:
        out["regime"] = ("ciclo limite stabile" if (m1 > 0 and abs(m1 - m2) <= 0.01 * m1)
                         else "ciclo limite non verificato")
    else:
        out["regime"] = "oscillazioni smorzate sostenute dal rumore"
    return out


def long_run(p, j):
    z = fixed_normals(AMP_SEED + j, int(round(AMP_YEARS / DT_SIM)))
    return sim_grid(p, AMP_YEARS, z)


def delta_star(p, b_star, v_star):
    return float(p["r"] * v_star ** 2 / (1 + p["q"] * b_star ** 2 + p["r"] * v_star ** 2))


def matched_alternative(p1, tau, j):
    """Protocol § 6, D1b (as D-L, logarithmic grid): M2 with tau and every parameter but q equal to the M1 fit;
    r = q tau^2; q on [1e-4 q_max, q_max] such that the sd of b over 10 000 yr (seed 44_598_000 + j) equals that of the
    null within 1%."""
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

    # protocol § 6 (M-AQ): 41 nodes equally spaced in log q on [1e-4 q_max, q_max] (the M-AQ q's are ~1e-3, far below
    # q_max = 0.12: a linear grid would step by 0.003); bisection in log q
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


# ----------------------------------------------------------------------------- adequacy statistics (protocol D1)

def _kurt(z):
    return float(np.mean((z - z.mean()) ** 4) / np.var(z) ** 2 - 3)


def adequacy_stats(p, A, yb, ya):
    """The fixed list of statistics of M-AQ D1 / D-L D1 (protocol § 6), with the M-AQ innovations. a innovations of all
    blocks together (the criterion is unchanged; per-block values are only descriptive, block_stats)."""
    ll, ib, ia = loglik(p, with_obs(A, yb, ya), innovations=True)
    if ll is None:
        return None
    s = {}
    for name, z in (("b", ib), ("a", ia)):
        z = z[np.isfinite(z)]
        s[f"sd_{name}"] = float(np.std(z))
        s[f"kurt_{name}"] = _kurt(z)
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


def _z(x, M):
    """As eq8_d_dynamo._z (rules of the M-AQ draft rev. 5-6), with the exact equality for a constant statistic decided on
    the values themselves (all defined values equal), not on a floating-point sd: with 200 replicates all equal to 0.03 the
    inherited version found sd ~ 1e-18 > 0 and rejected the identical value (Codex, code round 1). Frozen drivers unchanged."""
    out = np.empty(M.shape[1])
    for j in range(M.shape[1]):
        col = M[:, j][np.isfinite(M[:, j])]
        if not np.isfinite(x[j]) or len(col) == 0:
            out[j] = np.inf
            continue
        if np.all(col == col[0]):
            out[j] = 0.0 if x[j] == col[0] else np.inf
            continue
        mu, sd = col.mean(), col.std(ddof=1) if len(col) > 1 else 0.0
        out[j] = (x[j] - mu) / sd if sd > 0 else np.inf
    return out


def joint_maxz(obs, reps):
    """eq8_d_dynamo.joint_maxz (protocol D1: fixed list, >5% undefined dropped and listed, undefined observed -> inf, leave-
    one-out 95% threshold, non-finite threshold or < 20 replicates -> 'non calibrato') with the local _z above. Returns
    (Z_obs, threshold, adequate, per-statistic z, dropped, calibrated)."""
    keys = sorted(set(obs) | set().union(*[set(r) for r in reps])) if reps else sorted(obs)
    R = np.array([[np.nan if r.get(k) is None else r.get(k, np.nan) for k in keys] for r in reps], float).reshape(
        len(reps), len(keys))
    if len(R) < 20:
        return np.inf, np.nan, False, {}, [], False
    keep = D._kept(R)
    dropped = [k for j, k in enumerate(keys) if j not in keep]
    xo = np.array([np.nan if obs.get(k) is None else obs.get(k, np.nan) for k in keys], float)
    zo = _z(xo[keep], R[:, keep])
    zl = []
    for i in range(len(R)):
        M = np.delete(R, i, axis=0)
        kk = D._kept(M)
        zl.append(float(np.max(np.abs(_z(R[i, kk], M[:, kk])))) if kk else np.inf)
    thr = float(np.quantile(zl, 0.95)) if np.all(np.isfinite(np.sort(zl)[:int(np.ceil(0.95 * len(zl)))])) else np.inf
    calibrated = bool(np.isfinite(thr))
    Z = float(np.max(np.abs(zo))) if len(zo) else np.inf
    return Z, thr, bool(calibrated and Z <= thr), {keys[j]: float(v) for j, v in zip(keep, zo)}, dropped, calibrated


def test_joint_maxz():
    """Edge cases of the criterion (Codex R5 on M-AQ and code round 1 here)."""
    rng = np.random.default_rng(3)
    reps = [dict(x=rng.normal(), y=rng.normal(), w=np.nan if i < 3 else rng.normal(), c=1.0) for i in range(200)]
    Z, thr, ok, z, dropped, _ = joint_maxz(dict(x=0.1, y=-0.2, w=0.0, c=1.0), reps)
    assert ok and dropped == [] and thr > 1.5 and z["c"] == 0.0
    assert not joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=1.0 + 1e-12), reps)[2]
    assert joint_maxz(dict(x=0.0), reps[:10])[5] is False
    infs = [dict(r, x=np.inf) if i < 8 else r for i, r in enumerate(reps)]
    Zi, ti, oki, _, _, cali = joint_maxz(dict(x=np.inf, y=0.0, w=0.0, c=1.0), infs)
    assert not oki and cali and np.isfinite(ti) and not np.isfinite(Zi)
    infs = [dict(r, x=np.inf) if i < 10 else r for i, r in enumerate(reps)]
    Zi, ti, oki, _, _, cali = joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=1.0), infs)
    assert (not cali and not oki) or np.isfinite(ti)
    assert not joint_maxz(dict(x=6.0, y=0.0, w=0.0, c=1.0), reps)[2]
    assert not joint_maxz(dict(x=0.0, y=0.0, w=np.nan, c=1.0), reps)[2]
    assert not joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=2.0), reps)[2]
    reps2 = [dict(r, w=np.nan) if i < 20 else r for i, r in enumerate(reps)]
    assert joint_maxz(dict(x=0.0, y=0.0, w=np.nan, c=1.0), reps2)[4] == ["w"]
    # constant 0.03 in all replicates (not exactly representable): the identical value is accepted, the next one rejected
    reps3 = [dict(r, c=0.03) for r in reps]
    assert joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=0.03), reps3)[2]
    assert not joint_maxz(dict(x=0.0, y=0.0, w=0.0, c=np.nextafter(0.03, 1.0)), reps3)[2]
    return True


def block_stats(p, A, yb, ya):
    """Descriptive only (protocol § 4.3): sd and excess kurtosis of the a innovations by S27 block; not in the criterion."""
    ll, _, ia = loglik(p, with_obs(A, yb, ya), innovations=True)
    if ll is None:
        return None
    out = {}
    for b in sorted(set(A["block_name"]) - {""}):
        z = ia[(A["block_name"] == b) & np.isfinite(ia)]
        out[b] = dict(n=int(len(z)), sd=float(np.std(z)), mean=float(np.mean(z)),
                      kurt=_kurt(z) if len(z) > 3 else None)
    return out


# ----------------------------------------------------------------------------- synthetic truths, particle filter

OBS_TRUTH = dict(sub=0.8, lub=2.0, swb=0.8, lwb=0.15, sua=0.1, lua=2.0, swa=0.08, lwa=0.1, kb=0.8, kHMI=0.3, kMDI=0.5,
                 kMWO0=1.5, kMWO1=0.6, kMWO2=0.6, kFAC=1.0)


def synthetic_truth():
    """Test truth only (D0, dry run): S25 medians (Codex audit) with kappa's different from 1 and both discrepancy scales."""
    return dict(k=0.0636, mu=0.3208, Om=1.3337, sig=0.2633, lam=0.2548, q=0.00423, r=0.0, **OBS_TRUTH)


BELOW = dict(k=0.0636, mu=0.15, Om=1.3337, sig=0.45, lam=0.25, q=0.00423, r=0.0, **OBS_TRUTH)   # mu < lam (D0 only)


def pf_loglik(p, A, n_part=4000, seed=DRY_SEED + 900):
    """Bootstrap particle filter (numpy), D0 comparison only (descriptive): same model, observation law and initial law as
    the C filter; stochastic Heun with step <= DT_SIM; systematic resampling at every event with data."""
    rng = np.random.default_rng(seed)
    t, J = A["t"], len(A["sdc"])
    first = int(np.flatnonzero(A["hb"])[0])
    sb = p["kb"] * SIGMA_B
    sda = sda_scaled(p, A)
    b = A["yb"][first] + np.sqrt(sb ** 2 + 100.0) * rng.standard_normal(n_part)
    v = 5.0 * rng.standard_normal(n_part)
    d = {k: p[k] * rng.standard_normal(n_part) for k in ("sub", "swb", "sua", "swa")}
    c = 1.0 + A["sdc"][None, :] * rng.standard_normal((n_part, J))

    def drift(b, v):
        den = 1 + p["q"] * b * b + p["r"] * v * v
        return v, -p["k"] * p["Om"] * b + (p["mu"] / den - p["lam"]) * v

    ll = 0.0
    for i in range(len(t)):
        h = t[i] - t[i - 1] if i else 0.0
        if h > 0:
            ns = int(np.ceil(h / DT_SIM))
            dt = h / ns
            for _ in range(ns):
                xi = p["Om"] * p["sig"] * np.sqrt(dt) * rng.standard_normal(n_part)
                f1b, f1v = drift(b, v)
                bp, vp = b + dt * f1b, v + dt * f1v + xi
                f2b, f2v = drift(bp, vp)
                b, v = b + 0.5 * dt * (f1b + f2b), v + 0.5 * dt * (f1v + f2v) + xi
            for s, ell in (("sub", "lub"), ("swb", "lwb"), ("sua", "lua"), ("swa", "lwa")):
                f = np.exp(-h / p[ell])
                d[s] = f * d[s] + p[s] * np.sqrt(1 - f * f) * rng.standard_normal(n_part)
        lw = np.zeros(n_part)
        if A["hb"][i]:
            lw += -0.5 * (np.log(2 * np.pi * sb ** 2) + (A["yb"][i] - b - d["sub"] - d["swb"]) ** 2 / sb ** 2)
        if A["ha"][i]:
            cj = c[:, A["blk"][i]] if A["blk"][i] >= 0 else 1.0
            s2 = sda[i] ** 2
            lw += -0.5 * (np.log(2 * np.pi * s2) + (A["ya"][i] - cj * v / p["Om"] - d["sua"] - d["swa"]) ** 2 / s2)
        if A["hb"][i] or A["ha"][i]:
            m = lw.max()
            w = np.exp(lw - m)
            ll += m + np.log(w.mean())
            w /= w.sum()
            idx = np.minimum(np.searchsorted(np.cumsum(w), (rng.random() + np.arange(n_part)) / n_part), n_part - 1)
            b, v, c = b[idx], v[idx], c[idx]
            d = {k: x[idx] for k, x in d.items()}
    return float(ll)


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
    for wrong in (dict(q=0.05), dict(Om=1.9), dict(kb=2.0), dict(kHMI=1.5), dict(kMWO0=0.3)):
        assert loglik(dict(p, **wrong), B) < l1, wrong                                     # truth beats wrong points
    # kappa groups: every a observation has a group; MWO_b3 and WSO_fill share
    assert np.all((A["grp"] >= 0) == (A["ha"] == 1))
    assert KAPPA_OF_BLOCK["MWO_b3"] == "kMWO2" and KAPPA_OF_BLOCK["WSO_fill"] == "kMWO1"
    sd2 = sda_scaled(dict(p, kHMI=2.0), A)
    hmi = A["block_name"] == "HMI"
    assert np.allclose(sd2[hmi], 2.0 * A["sda"][hmi]) and np.allclose(sd2[~hmi & (A["ha"] == 1)],
                                                                      sda_scaled(p, A)[~hmi & (A["ha"] == 1)])
    # coordinates: round trip, M1 has r = 0
    u = to_unit(p, FREE["M2"])
    assert all(np.isclose(from_unit(u, FREE["M2"])[k], p[k]) for k in PARS)
    assert from_unit(to_unit(p, FREE["M1"]), FREE["M1"])["r"] == 0.0
    assert len(admissible_starts("M2", SEEDS["sobol"], 2 * N_STARTS)[1]) == 2 * N_STARTS
    # sign convention: the annual a correlates positively with bdot on the synthetic record
    s = adequacy_stats(p, A, yb, ya)
    assert s is not None and all(np.isfinite(v) for v in s.values()), s
    assert sorted(s) == sorted(D.adequacy_stats(D.synthetic_truth(), D.arrays(data), yb, ya)), "statistics list differs"
    assert s["coup_corr_a_bdot"] > 0.3, s["coup_corr_a_bdot"]
    # linear theory against the deterministic linear simulation (q = r = 0, sig = 0): period and growth
    for lin in (dict(p, q=0.0, sig=0.0, mu=0.22, lam=0.25), dict(p, q=0.0, sig=0.0, mu=0.256, lam=0.25)):
        mode = leading_mode(lin)
        g = sim_grid(lin, 200.0, np.zeros(20000), every=1)
        assert g is not None
        bb = g[0]
        zc = np.flatnonzero(np.diff(np.sign(bb)) != 0)
        per_sim = 2 * np.mean(np.diff(zc)) * DT_SIM
        assert abs(per_sim - mode["period"]) < 0.02 * mode["period"], (per_sim, mode)
        pk = [(zc[k] + np.argmax(np.abs(bb[zc[k]:zc[k + 1]]))) for k in range(len(zc) - 1)]
        gr = float(np.polyfit(np.array(pk) * DT_SIM, np.log(np.abs(bb[pk])), 1)[0])
        assert abs(gr - mode["growth"]) < 0.05 * abs(mode["growth"]) + 1e-3, (gr, mode)
    # D1b decision rules (frozen D-L logic, synthetic rows) and the joint criterion edge cases (Codex R5)
    n_seq = test_d1b_logic()
    assert test_joint_maxz()
    # matched alternative keeps the sd of b within 1%
    p2, rec = matched_alternative(p, 2.0, 0)
    assert p2 is not None and rec["status"] == "realizzabile" and np.isclose(p2["r"], 4 * p2["q"]), rec["status"]
    assert abs(float(np.std(long_run(p2, 0)[0])) - rec["target_sd"]) <= AMP_TOL * rec["target_sd"]
    bs = block_stats(p, A, yb, ya)
    print("M-AQ selftest OK", dict(ll=round(l1, 2), ll_half_step=round(lh, 2), admissible=det, regime=regime(p)["regime"],
                                   d1b_test_sequence=n_seq, q_alt_tau2=rec["q"],
                                   delta_star_tau2=round(rec["delta_star"], 4),
                                   corr_a_bdot=round(s["coup_corr_a_bdot"], 3),
                                   block_sd={k: round(v["sd"], 2) for k, v in bs.items()}))


def timing():
    p = synthetic_truth()
    yb, ya, B, _ = record(p, DRY_SEED + 1)
    t0 = time.time()
    for _ in range(20):
        loglik(p, B)
    tl = (time.time() - t0) / 20
    t0 = time.time()
    _ADM.clear()
    for i in range(20):
        admissible(dict(p, q=p["q"] * (1 + 1e-3 * i)))
    ta = (time.time() - t0) / 20
    t0 = time.time()
    f = fit("M1", B, n_starts=2)
    tf = time.time() - t0
    print(json.dumps(dict(loglik_s=tl, admissible_s=ta, fit_M1_2starts_s=tf, iterations=f.get("iterations"),
                          fit_ll=f["ll"], true_ll=loglik(p, B), stable=f["stable"]), default=float))


# ----------------------------------------------------------------------------- D0 checks (synthetic only)

def d0_checks(out, parts=("cycles", "noise", "recovery", "pf", "profiles")):
    """D0 (protocol § 6), synthetic only. Writes D0_<part>.json in out."""
    out.mkdir(parents=True, exist_ok=True)
    p1 = synthetic_truth()
    res = {}
    if "cycles" in parts:
        cyc = []
        for name, pp in (("mu > lam", p1), ("mu > lam, q alto", dict(p1, q=0.03)), ("mu < lam", BELOW),
                         ("mu < lam, poco rumore", dict(BELOW, sig=0.05)), ("mu = lam (marginale)", dict(p1, lam=p1["mu"])),
                         ("M2 tau 3 anni", dict(p1, r=p1["q"] * 9))):
            mode = leading_mode(pp)
            det = sim_grid(dict(pp, sig=0.0), 2000.0, np.zeros(200000))
            entry = dict(case=name, p=pp, linear_mode=mode, noisy=admissible(pp, detail=True)[1], regime=regime(pp))
            if det is not None:
                b = det[0]
                entry.update(det_last500_max=float(np.max(np.abs(b[-5000:]))),
                             det_prev500_max=float(np.max(np.abs(b[-10000:-5000]))))
            cyc.append(entry)
            print("ciclo", name, "crescita", round(mode["growth"], 4), "periodo", round(mode["period"], 2),
                  "regime", entry["regime"]["regime"], "rumore", entry["noisy"], flush=True)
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
                                        stable=[f1.get("stable"), f2.get("stable")], rescue=[f1.get("rescue"),
                                                                                             f2.get("rescue")],
                                        at_bound=[f1.get("at_bound"), f2.get("at_bound")],
                                        ll_true=loglik(pp, B), ll_M1=f1.get("ll"), ll_M2=f2.get("ll")))
                x = rec["fits"][-1]
                print("recupero", name, r, "s", round(x["seconds"]), "Lam", x["Lam"], "ll vero", round(x["ll_true"], 1),
                      "ll M1", x["ll_M1"], "ll M2", x["ll_M2"], "stabili", x["stable"], flush=True)
                if x["fit_M1"]:
                    print("   M1:", {k: round(x["fit_M1"][k], 4) for k in PARS}, flush=True)
                DL.write_json(out / "D0_recovery.json", rec)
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
        DL.write_json(out / "D0_pf.json", pf)
    if "profiles" in parts:
        yb, ya, B, _ = record(p1, DRY_SEED + 300)
        prof = {}
        grids = dict(q=np.linspace(0.0, 0.02, 11), r=np.linspace(0.0, 0.2, 9), sig=np.linspace(0.05, 0.5, 10),
                     mu=np.linspace(0.26, 0.4, 8), kb=np.geomspace(0.4, 1.6, 9), swb=np.linspace(0.0, 2.0, 9),
                     lwb=np.geomspace(0.02, 0.5, 8), sub=np.linspace(0.0, 2.0, 9), lub=np.geomspace(0.5, 6.0, 8),
                     kMWO0=np.geomspace(0.5, 3.0, 9), swa=np.linspace(0.0, 0.3, 7), sua=np.linspace(0.0, 0.4, 9))
        for k, g in grids.items():
            vals = []
            for x in g:
                pp = dict(p1, **{k: float(x)})
                vals.append(loglik(pp, B) if admissible(pp) else None)
            prof[k] = dict(grid=g.tolist(), ll=vals, truth=p1[k])
            ll = [np.nan if x is None else x for x in vals]
            print("profilo", k, "vero", p1[k], "argmax", round(float(g[int(np.nanargmax(ll))]), 4), flush=True)
        # rev. 2 (Codex, protocol round 1 and code round 1): long discrepancies against q, r and sigma on the SAME record,
        # for an M1 and an M2 (tau = 3 yr, matched) record: the long-discrepancy amplitude used in the likelihood is set to
        # several values and the quasi-likelihood is profiled (sections) in q, r and sigma, the rest at the truth. A shift
        # of the argmax with the discrepancy amplitude marks a degeneracy (descriptive).
        p2, _ = matched_alternative(p1, 3.0, 0)
        deg = []
        for truth, pt in (("M1", p1), ("M2", p2)):
            yb, ya, B, _ = record(pt, DRY_SEED + 310 + (truth == "M2"))
            grids = (("q", np.linspace(0.0, 2.5 * max(pt["q"], 0.004), 11)), ("r", np.linspace(0.0, 2.5 * max(pt["r"], 0.01), 11)),
                     ("sig", np.linspace(0.05, 0.5, 10)))
            for dk, dvals in (("sub", (0.0, pt["sub"], 2.0)), ("sua", (0.0, pt["sua"], 0.4))):
                for dv in dvals:
                    pd_ = dict(pt, **{dk: float(dv)})
                    for k, g in grids:
                        vals = [loglik(dict(pd_, **{k: float(x)}), B) if admissible(dict(pd_, **{k: float(x)})) else None
                                for x in g]
                        ll = [np.nan if x is None else x for x in vals]
                        deg.append(dict(truth=truth, disc=dk, disc_value=float(dv), par=k, par_true=pt[k], grid=g.tolist(),
                                        ll=vals, argmax=float(g[int(np.nanargmax(ll))]), max_ll=float(np.nanmax(ll))))
                        print("degenerazione", truth, dk, "=", dv, k, "vero", round(pt[k], 5), "argmax",
                              round(deg[-1]["argmax"], 5), "ℓ max", round(deg[-1]["max_ll"], 1), flush=True)
        prof["long_discrepancy_vs_q_r"] = deg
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
    """D1 (protocol § 6): M1 on the observed record, adequacy against 200 simulated-and-refitted records. No M2."""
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
    """Null, verification, perturbed nulls (D1 refits sorted by record index) and matched alternatives; saved once in
    D1B_FAMILIES.json and reused on resume."""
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


def summarize_d1b(tasks, rows, stab, thr, d1reps, alts):
    """Decision rules of D1b (protocol § 6): local copy of the frozen D-L summary (eq8_dl_dynamo.summarize_d1b) with two
    rev. 2 changes (Codex): the joint criterion is the local joint_maxz, and a detection of the whole sequence counts only
    if the M1 and M2 fits are stable with both Sobol seeds and |Lam1 - Lam2| <= 0.5. Power on the fitted records and on the
    whole programmed procedure (failed or divergent records count as non-detections); the verdict uses the latter."""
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
                 end_points_inadmissible=int(sum(x.get("n_end_inadmissible") or 0 for x in v)),
                 rescue_incomplete=int(sum(bool(x.get("rescue_incomplete")) for x in v)))
        if f != "cal":
            k = sum(1 for x in g if x["Lam"] > thr)
            e["exceed"] = D.wilson(k, len(g))
        if f in ("ver", "pert_lo", "pert_hi"):
            e["level_ok"] = bool(e["exceed"][2] is not None and e["exceed"][2] <= 0.10)
        if f == "ver":
            rej = [not joint_maxz(x["stats1"], d1reps)[2] for x in g if x.get("stats1")]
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
                m1ok = joint_maxz(x["stats1"], d1reps)[2]
                others = [y["stats2"] for y in g if y is not x and y.get("stats2")]
                m2ok = joint_maxz(x["stats2"], others)[2]
                st = stab.get(x["key"])
                stable_lam = bool(st and st.get("ok") and st.get("stable1") and st.get("stable2")
                                  and x["stable1"] and x["stable2"] and abs(st["Lam2"] - x["Lam"]) <= 0.5)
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
    res["stability_refits"] = dict(n=len(stab), rescue_incomplete=int(sum(bool(x.get("rescue_incomplete"))
                                                                         for x in stab.values())))
    res["note"] = "nessun fit di M2 né Λ sui dati osservati in D1b"
    return res


def test_d1b_logic():
    """Synthetic test of the D1b rules (as the D-L test, plus the rev. 2 stability rule): divergent and failed records,
    infeasible alternative, programmed vs fitted power; a detection with an unstable fit under either seed does not count."""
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
                       stats1=dict(x=0.0, y=0.0), stats2=dict(x=0.0, y=0.0) if f == "alt0" else None)
            if f == "alt0" and r == 0:
                row["stable1"] = False                                  # unstable fit of the first seed
            rows.append(row)
            if f == "alt0":
                stab[key] = dict(key=key, ok=True, Lam2=lam + (0.1 if r < 30 else 2.0), stable1=r != 1, stable2=True)
    res = summarize_d1b(tasks, rows, stab, 3.0, d1reps, alts)
    a = res["families"]["alt0"]
    assert res["families"]["ver"]["programmed"] == 40 and res["families"]["ver"]["fits_ok"] == 39
    assert a["exceed"][0] == 1.0 and a["sequence_detections"] == 28, a["sequence_detections"]   # 30 - 2 unstable
    assert res["power"]["alternative"] == "alt0" and res["alternatives_infeasible"] == ["alt1"]
    assert a["programmed"] == 40 and a["fits_ok"] == 39 and a["Lam_negative_beyond_tol"] == 1 and a["unstable"] == 1
    assert np.isclose(a["power_sequence"][0], 28 / 40) and np.isclose(a["power_sequence_fitted"][0], 28 / 39)
    return a["sequence_detections"]


def d1b(out, procs, limit=None, dry_run=False, seeds=SEEDS, limit_cal=None):
    """D1b (protocol § 6): calibration, level checks, power of the whole sequence. No observed M2."""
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
    res = summarize_d1b(tasks, rows, stab, thr, d1reps, fams["alternatives"])
    DL.write_json(out / "D1B_SUMMARY.json", res)
    print(json.dumps(dict(calibrated=res["calibrated"], threshold=thr, power=res["power"]), default=float))
    return res


# ----------------------------------------------------------------------------- freeze, receipts, dry run

def inputs():
    return ([PROTOCOL, CSRC, Path(__file__).resolve(), Path(D.__file__).resolve(), Path(DL.__file__).resolve()]
            + [D.MWO / v for v in D.INPUTS.values()])


def freeze(approval):
    if not PROTOCOL.is_file() or not approval.strip():
        raise SystemExit("M-AQ freeze requires the final protocol and an approval")
    D.check_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_D_MAQ_D1_D1B", approval=approval, seeds=SEEDS, adm_seed=ADM_SEED, amp_seed=AMP_SEED,
                       sha256={str(p): D.sha(p) for p in inputs()}), fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("M-AQ refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    now = {str(p): D.sha(p) for p in inputs()}
    if r.get("stage") != "EQ8_D_MAQ_D1_D1B" or any(r["sha256"].get(k) != v for k, v in now.items()):
        raise SystemExit("M-AQ refused: receipt or fingerprints differ")
    D.check_inputs()


def observed():
    data = D.events(read_values=True)
    return data["ev"].yb.to_numpy(), data["ev"].ya.to_numpy()


def dry(out, procs, limit_d1, limit_d1b, limit_cal=20):
    """Reduced D1 + D1b on a synthetic 'observed' record (test truth), outside results/, with seeds outside the registry
    (DRY_SEEDS); D1b runs in any case."""
    if out.resolve().is_relative_to(OUT.resolve().parent):
        raise SystemExit("dry run must be written outside results/")
    global ADM_SEED, AMP_SEED
    ADM_SEED, AMP_SEED = DRY_ADM_SEED, DRY_AMP_SEED                     # no seed of the registered block in a dry run
    _ADM.clear()
    _Z.clear()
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
        d0_checks(a.out or Path("/tmp/eq8_maq_d0"), tuple(a.parts.split(",")))
    elif a.stage == "dry":
        dry(a.out or Path("/tmp/eq8_maq_dry"), a.procs, a.limit, a.limit_d1b, a.limit_cal)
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
