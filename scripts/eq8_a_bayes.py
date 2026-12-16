#!/usr/bin/env python3
"""Equation (8), step A: Bayesian comparison of the two forms of Eq. (8) (M0 no quenching, M1 = form 1, M2 = form 2 with
tau), with a common frozen likelihood (dependence per CR and per family) whose noise is fixed BEFORE the response is read,
proper priors on the amplitude drop, prior sensitivity on tau, calibration of false favours and discrimination with the
frozen E-b generator (and a family variant), out-of-block predictive score alongside. Stage 'hmi' (primary, POST HOC):
our HMI R1/C2 rows with the variant-A magnetic T. Stage 'arise' (secondary, after H6): ARISE MDI + HMI, cycles 23-25,
E-a2 predictors. Rules: docs/PROTOCOL_EQ8_A_BAYES.md (draft: ..._DRAFT.md).

Run from the BL repository root.
  selftest                                synthetic checks (no observed response)
  timing [--stage S]                      cost of the precomputation and of one synthetic dataset
  freeze --stage S --approval "<text>"    freeze receipt for the stage
  run --stage S [--procs N]               calibration -> CALIBRATION_A.json -> response -> Bayes factors -> sensitivities
  run --stage S --dry-synthetic --out DIR dry run: synthetic observed response (M0), output outside results/
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.linalg import cho_factor, cho_solve, solve_triangular  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import eq8_hmi_r1 as E  # noqa: E402
import eq8_e_power as EB  # noqa: E402

E.set_scale("sqrt")
assert E.SCALE == "sqrt" and abs(E.T_SCALE - np.sqrt(10.0)) < 1e-15

PROTOCOL = Path("docs/PROTOCOL_EQ8_A_BAYES.md")
OUT = Path("results/EQ8_A_BAYES")
ROWS_R1 = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv")
ROWS_C2 = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_C2_sqrt_masked.csv")
GENERATOR = EB.GENERATOR
GENERATOR_SHA = "f7c48d7d298f2c8058983ccc88ebe883476216687b2950587dc6f197d964a4b9"
RESPONSE_COLUMNS = ("response_e_mm", "tilt_deg", "hale_sign", "alpha_joy_deg", "latitude_joy")
YEAR = 365.25
LN2PI = np.log(2 * np.pi)
PRIORS_C = {"primary": 0.5, "narrow": 0.3, "wide": 0.8}        # uniform drop priors U(0, c_max)
PRIORS_TAU = {"primary": (0.1, 5.0), "short": (0.1, 2.0), "long": (0.5, 10.0), "wide": (0.05, 10.0)}  # years
TAU_ENDS = sorted({v for t in PRIORS_TAU.values() for v in t})


def tau_nodes(n):
    """log10 tau nodes: n regular points on [0.05, 10] years plus the exact prior limits (no truncation)."""
    return np.unique(np.concatenate([np.linspace(np.log10(0.05), np.log10(10.0), n), np.log10(TAU_ENDS)]))


C_GRID = np.round(np.arange(0.0, 0.8001, 0.02), 4)            # amplitude drop at T_med (quasi-static), 41 nodes
LOGTAU_GRID = tau_nodes(31)                                     # 31 regular + exact limits
C_FINE = np.round(np.arange(0.0, 0.8001, 0.01), 4)             # convergence check: doubled resolution
LOGTAU_FINE = tau_nodes(61)
TRUTHS = {"hmi": ({"kind": "M0"}, {"kind": "M1"}, {"kind": "M2", "delta": 0.2}, {"kind": "M2", "delta": 0.3},
                  {"kind": "M2fix", "tau_days": 365.25}, {"kind": "M0", "family": True},
                  {"kind": "M1", "family": True}),
          "arise": ({"kind": "M0"}, {"kind": "M1"}, {"kind": "M2", "delta": 0.2}, {"kind": "M2", "delta": 0.3},
                    {"kind": "M2fix", "tau_days": 365.25})}
N_SIM = 1000
SEED_BASE = {"hmi": 37_760_000, "arise": 37_770_000}
DRY_SEED = 90_760_000
STRONG = 1.0                    # |log10 BF| > 1 (BF > 10 or < 1/10): "favour"
FP_MAX = 62                     # per 1000 replicates (passes 96.2 % at a true 5 % rate, 6.4 % at 7.5 %)
BOUNDS = [(1.0, 200.0), (-1.0, 0.5), (0.0, 4000.0), (0.0, 0.95), (0.0, 4000.0)]   # s0, q, v, phi, w_family


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- data and covariance

class Data:
    """One analysis level: composition C (zero columns dropped), t2 = (T/sqrt10)^2, r = rate/sqrt10, dependence structure.
    R1: Sigma = diag(s0^2 (Phi/Phi_med)^(2q)) + v K_AR1(CR, per hemisphere) + w F(family). C2: Sigma = A Sigma_R1 A' with A
    the flux-weighted aggregation of the member regions (exact aggregation of the R1 likelihood)."""

    def __init__(self, C, t2, r, phi, cr, hemi, fam, ref, parent=None, agg=None):
        self.C = C[:, np.abs(C).sum(axis=0) > 0]
        self.t2, self.r, self.cr, self.hemi = t2, r, cr, hemi
        self.n, self.p = self.C.shape
        self.ref = ref
        self.t2_med = (ref["T_med"] / E.T_SCALE) ** 2
        self.parent, self.agg = parent, agg
        if parent is None:
            self.rel = phi / np.median(phi)
            same_h = hemi[:, None] == hemi[None, :]
            self.lagmat = np.where(same_h, np.abs(cr[:, None] - cr[None, :]), -1)
            self.fam = None if fam is None else (fam[:, None] == fam[None, :]).astype(float)

    def cov(self, theta):
        if self.parent is not None:
            return self.agg @ self.parent.cov(theta) @ self.agg.T
        s0, q, v, phi, w = theta
        K = np.where(self.lagmat >= 0, phi ** np.maximum(self.lagmat, 0), 0.0)
        S = v * K
        S[np.diag_indices(self.n)] += s0 ** 2 * self.rel ** (2 * q)
        if self.fam is not None and w > 0:
            S = S + w * self.fam
        return S


def aggregation(lv, phi):
    """Rows: C2 cells; columns: all R1 rows; weights Phi / sum(Phi) of the member regions (as lv.aggregate)."""
    A = np.zeros((len(lv.rows), len(phi)))
    idx = lv.reg_index
    A[lv.member, idx] = phi[idx]
    return A / A.sum(axis=1, keepdims=True)


def hmi_levels():
    """Our R1 rows (variant A, runner composition) and C2 cells rebuilt with the runner's Level (>= 3 regions,
    flux-weighted means; keys equal to ROWS_C2); predictors T0 and R7 of the frozen exports."""
    header = pd.read_csv(ROWS_R1, nrows=0).columns
    r1 = pd.read_csv(ROWS_R1, usecols=[c for c in header if c not in RESPONSE_COLUMNS])   # response read in observed()
    lv1 = E.Level("R1", r1, None)
    cols = [f"T{k}" for k in range(7)] + ["R7"] + [f"M{k}" for k in (1, 2, 3, 5, 8)]
    P1 = r1[cols]
    ref = E.reference(lv1, P1)
    lv2 = E.Level("C2", r1, None)
    c2 = pd.read_csv(ROWS_C2)
    if not (np.array_equal(c2.cr.to_numpy(), lv2.cr) and np.array_equal(c2.hemisphere.to_numpy(), lv2.hemisphere)):
        raise SystemExit("A refused: C2 cells differ from the frozen ROWS_C2 keys")
    P2 = c2[cols]
    phi = r1.phi_mx.to_numpy()
    d1 = Data(lv1.C, (P1.T0.to_numpy() / E.T_SCALE) ** 2, P1.R7.to_numpy() / E.T_SCALE, phi, r1.cr.to_numpy(),
              r1.hemisphere.to_numpy(), r1.family_id.to_numpy(), ref)
    d2 = Data(lv2.C, (P2.T0.to_numpy() / E.T_SCALE) ** 2, P2.R7.to_numpy() / E.T_SCALE, None, lv2.cr, lv2.hemisphere,
              None, ref, parent=d1, agg=aggregation(lv2, phi))
    return dict(rows=r1, lv={"R1": lv1, "C2": lv2}, data={"R1": d1, "C2": d2}, ref=ref,
                family=r1.family_id.to_numpy())


def arise_levels():
    """ARISE regions of the E-b common sample (cycles 23-25, E-a2 predictors), LevelE R1 and C2; no family term (the
    catalogue has no recurrences)."""
    S = EB.setup(generator=False)
    lv1, lv2 = S["lv"][("three", "R1")], S["lv"][("three", "C2")]
    P1, P2 = S["Pl"][("three", "R1")], S["Pl"][("three", "C2")]
    ref = S["ref"]
    reg = S["regions"]
    phi = reg.phi.to_numpy()
    d1 = Data(lv1.C, (P1.T0.to_numpy() / E.T_SCALE) ** 2, P1.R7.to_numpy() / E.T_SCALE, phi, lv1.cr, lv1.hemisphere,
              None, ref)
    d2 = Data(lv2.C, (P2.T0.to_numpy() / E.T_SCALE) ** 2, P2.R7.to_numpy() / E.T_SCALE, None, lv2.cr, lv2.hemisphere,
              None, ref, parent=d1, agg=aggregation(lv2, phi))
    return dict(rows=reg, lv={"R1": lv1, "C2": lv2}, data={"R1": d1, "C2": d2}, ref=ref, family=None)


def fixed_theta(stage):
    """Noise fixed before the response (protocol section 2): s0, q, v, phi of the frozen E-b generator; family variance
    w = v / 2 for our HMI R1 (recurrent families), 0 for ARISE."""
    g = json.loads(GENERATOR.read_text())
    v = g["cell"]["v"]
    return np.array([g["sigma"]["s0"], g["sigma"]["q"], v, g["cell"]["phi"], v / 2 if stage == "hmi" else 0.0])


# ----------------------------------------------------------------------------- likelihood

def restricted_ll(y, d, theta, g=None):
    """log p(y | g, noise) with a flat prior on beta (beta = efficiency at T_med, zero rate):
    -0.5 [quad + log|Z'S^-1Z| + log|S| + (n - p) log 2 pi], Z = C g."""
    S = d.cov(theta)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        return -np.inf
    Z = d.C if g is None else d.C * g[:, None]
    Ly = solve_triangular(L, y, lower=True, check_finite=False)
    LZ = solve_triangular(L, Z, lower=True, check_finite=False)
    ca = cho_factor(LZ.T @ LZ, lower=True, check_finite=False)
    b = LZ.T @ Ly
    quad = Ly @ Ly - b @ cho_solve(ca, b)
    return -0.5 * (quad + 2 * np.sum(np.log(np.diag(ca[0]))) + 2 * np.sum(np.log(np.diag(L))) + (d.n - d.p) * LN2PI)


def fit_noise(y, d):
    """REML under M0 (flat beta): noise parameters (s0, q, v, phi, w_family). Sensitivity only (observed response)."""
    bounds = list(BOUNDS)
    root = d.parent if d.parent is not None else d
    if root.fam is None:
        bounds[4] = (0.0, 0.0)
    f = (lambda th: -restricted_ll(y, d, th))
    best = None
    sd = float(np.std(y))
    for start in (np.array([sd, 0.0, 0.1 * sd ** 2, 0.3, 0.0]), np.array([0.7 * sd, 0.1, 0.3 * sd ** 2, 0.5, 0.05 * sd ** 2])):
        start = np.clip(start, [b[0] for b in bounds], [b[1] for b in bounds])
        r = minimize(f, start, method="L-BFGS-B", bounds=bounds, options=dict(maxiter=200))
        if best is None or r.fun < best.fun:
            best = r
    return best.x, -best.fun


def a_of_c(c, t2_med):
    return c / ((1 - c) * t2_med)


def g_of(d, a, tau_days=0.0, b=None):
    """Quenching factor normalised at (T_med, zero rate): g = D_ref / D, D = 1 + a t^2 + b r^2, b = a tau^2."""
    b = a * tau_days ** 2 if b is None else b
    return (1 + a * d.t2_med) / (1 + a * d.t2 + b * d.r ** 2)


class Precomp:
    """Fixed noise and fixed list of denominators: U_g = L^-1 (C g) R_g^-1 (orthonormal columns) and log|A_g|; then
    the integrated ll(g) = -0.5 (|Ly|^2 - |U_g' Ly|^2 + log|A_g| + log|S| + (n - p) log 2 pi) and the beta-profiled
    ll(g) = -0.5 (|Ly|^2 - |U_g' Ly|^2 + log|S| + n log 2 pi) cost one matrix product per dataset."""

    def __init__(self, d, theta, gs):
        self.d = d
        self.L = np.linalg.cholesky(d.cov(theta))
        self.logdet = 2 * np.sum(np.log(np.diag(self.L)))
        self.G = len(gs)
        self.U = np.empty((d.n, self.G * d.p))
        self.logdetA = np.empty(self.G)
        for k, g in enumerate(gs):
            LZ = solve_triangular(self.L, d.C * g[:, None], lower=True, check_finite=False)
            R = np.linalg.cholesky(LZ.T @ LZ).T
            self.U[:, k * d.p:(k + 1) * d.p] = solve_triangular(R, LZ.T, trans=1, lower=False, check_finite=False).T
            self.logdetA[k] = 2 * np.sum(np.log(np.diag(R)))

    def ll(self, y, profiled=False):
        Ly = solve_triangular(self.L, y, lower=True, check_finite=False)
        proj = (Ly @ self.U).reshape(self.G, self.d.p)
        q = Ly @ Ly - np.sum(proj ** 2, axis=1)
        if profiled:
            return -0.5 * (q + self.logdet + self.d.n * LN2PI)
        return -0.5 * (q + self.logdetA + self.logdet + (self.d.n - self.d.p) * LN2PI)


def ll_stream(y, d, theta, gs):
    """Integrated ll for many denominators without storing the bases (memory-light; convergence check)."""
    L = np.linalg.cholesky(d.cov(theta))
    logdet = 2 * np.sum(np.log(np.diag(L)))
    Ly = solve_triangular(L, y, lower=True, check_finite=False)
    out = np.empty(len(gs))
    for k, g in enumerate(gs):
        LZ = solve_triangular(L, d.C * g[:, None], lower=True, check_finite=False)
        R = np.linalg.cholesky(LZ.T @ LZ)
        proj = solve_triangular(R, LZ.T @ Ly, lower=True, check_finite=False)
        out[k] = -0.5 * (Ly @ Ly - proj @ proj + 2 * np.sum(np.log(np.diag(R))) + logdet + (d.n - d.p) * LN2PI)
    return out


def model_gs(d, cg=C_GRID, tg=LOGTAU_GRID):
    """Denominators of M0, M1 (c > 0) and M2 (c > 0 x tau nodes), in that order."""
    gs = [np.ones(d.n)] + [g_of(d, a_of_c(c, d.t2_med)) for c in cg[1:]]
    gs += [g_of(d, a_of_c(c, d.t2_med), 10 ** lt * YEAR) for c in cg[1:] for lt in tg]
    return gs


def surfaces(ll, cg=C_GRID, tg=LOGTAU_GRID):
    nc, nt = len(cg) - 1, len(tg)
    l0 = ll[0]
    l1 = np.concatenate([[l0], ll[1:1 + nc]])
    l2 = np.vstack([np.full(nt, l0), ll[1 + nc:].reshape(nc, nt)])
    return l0, l1, l2


def logsumexp_trapz(lv, x):
    m = np.max(lv)
    return m + np.log(np.trapezoid(np.exp(lv - m), x))


def evidences(l0, l1, l2, cmax=0.5, tau=(0.1, 5.0), cg=C_GRID, tg=LOGTAU_GRID):
    """log p(y|M): uniform drop prior U(0, cmax) (both M1 and M2), log-uniform tau prior on [tau0, tau1] years; the prior
    limits are grid nodes (exact supports)."""
    mc = cg <= cmax + 1e-12
    e1 = logsumexp_trapz(l1[mc], cg[mc]) - np.log(cmax)
    lo, hi = np.log10(tau[0]), np.log10(tau[1])
    mt = (tg >= lo - 1e-12) & (tg <= hi + 1e-12)
    if abs(tg[mt][0] - lo) > 1e-12 or abs(tg[mt][-1] - hi) > 1e-12:
        raise ValueError("tau prior limits are not grid nodes")
    inner = np.array([logsumexp_trapz(l2[mc][:, j], cg[mc]) for j in np.where(mt)[0]]) - np.log(cmax)
    e2 = logsumexp_trapz(inner, tg[mt]) - np.log(hi - lo)
    return dict(M0=float(l0), M1=float(e1), M2=float(e2))


def bayes_factors(ev):
    ln10 = np.log(10)
    return dict(log10_BF10=(ev["M1"] - ev["M0"]) / ln10, log10_BF21=(ev["M2"] - ev["M1"]) / ln10,
                log10_BF20=(ev["M2"] - ev["M0"]) / ln10)


def tau_posterior(l2, cmax=0.5, tau=(0.1, 5.0)):
    """Marginal posterior of log10 tau under M2 on the prior support, quantiles 5-50-95 % next to the prior's."""
    mc = C_GRID <= cmax + 1e-12
    lo, hi = np.log10(tau[0]), np.log10(tau[1])
    mt = (LOGTAU_GRID >= lo - 1e-12) & (LOGTAU_GRID <= hi + 1e-12)
    x = LOGTAU_GRID[mt]
    inner = np.array([logsumexp_trapz(l2[mc][:, j], C_GRID[mc]) for j in np.where(mt)[0]])
    w = np.exp(inner - inner.max())
    cdf = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(x))])
    cdf /= cdf[-1]
    q = {f"q{int(p * 100):02d}": float(10 ** np.interp(p, cdf, x)) for p in (0.05, 0.5, 0.95)}
    prior = {f"q{int(p * 100):02d}": float(10 ** (lo + p * (hi - lo))) for p in (0.05, 0.5, 0.95)}
    return dict(posterior_years=q, prior_years=prior)


def drop_posterior(l1, cmax=0.5):
    mc = C_GRID <= cmax + 1e-12
    x, lv = C_GRID[mc], l1[mc]
    w = np.exp(lv - lv.max())
    cdf = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(x))])
    cdf /= cdf[-1]
    return {f"q{int(p * 100):02d}": float(np.interp(p, cdf, x)) for p in (0.05, 0.5, 0.95)}


def analyse(y, pre, full=True):
    """Bayes factors (all prior combinations if full), posteriors of the drop (M1) and of tau (M2)."""
    l0, l1, l2 = surfaces(pre.ll(y))
    out = {"bf": {}}
    for kc, cmax in PRIORS_C.items():
        for kt, tau in PRIORS_TAU.items():
            if full or (kc == "primary" and kt == "primary"):
                out["bf"][f"{kc}/{kt}"] = bayes_factors(evidences(l0, l1, l2, cmax, tau))
    out["drop_M1"] = drop_posterior(l1, PRIORS_C["primary"])
    out["tau"] = tau_posterior(l2)
    if full:
        out["tau_sensitivity"] = {k: tau_posterior(l2, PRIORS_C["primary"], v) for k, v in PRIORS_TAU.items()}
        out["grids"] = dict(c=C_GRID.tolist(), log10_tau_years=LOGTAU_GRID.tolist(), l0=float(l0), l1=l1.tolist(),
                            l2=l2.tolist())
    return out


# ----------------------------------------------------------------------------- joint (a, b) profile (descriptive)

def ab_axes(d):
    a = np.array([a_of_c(c, d.t2_med) for c in C_GRID])                    # includes a = 0
    amin, amax = a[1], a[-1]
    b = np.concatenate([[0.0], np.logspace(np.log10(amin * (0.05 * YEAR) ** 2), np.log10(amax * (10 * YEAR) ** 2), 40)])
    return a, b


def ab_profile(y, d, theta):
    """beta-profiled log-likelihood on the joint (a, b = a tau^2) grid including the axes a = 0 and b = 0; set
    {Delta log L <= 3}; sqrt(b/a) reported only if that set avoids both axes and the grid limits."""
    a, b = ab_axes(d)
    gs = [g_of(d, ai, b=bj) for ai in a for bj in b]
    pl = Precomp(d, theta, gs).ll(y, profiled=True).reshape(len(a), len(b))
    m = pl.max()
    i, j = np.unravel_index(np.argmax(pl), pl.shape)
    inside = pl >= m - 3.0
    edges = bool(inside[0, :].any() or inside[:, 0].any() or inside[-1, :].any() or inside[:, -1].any())
    out = dict(a_max=float(a[i]), b_max_days2=float(b[j]), ll_max=float(m), ll_M0_minus_max=float(pl[0, 0] - m),
               ll_M1_axis_minus_max=float(pl[:, 0].max() - m), set_touches_axes_or_limits=edges)
    out["sqrt_b_over_a_years"] = (float(np.sqrt(b[j] / a[i]) / YEAR) if (not edges and a[i] > 0) else None)
    out["delta_at_max"] = delta_ab(a[i], b[j], d.ref)
    return out


def delta_ab(a, b, ref):
    """Drop at equal T (T_med) between |rate| q1 and q3, directly from (a, b), also on the axes."""
    t2 = (ref["T_med"] / E.T_SCALE) ** 2
    d1 = 1 + a * t2 + b * (ref["q1"] / E.T_SCALE) ** 2
    d3 = 1 + a * t2 + b * (ref["q3"] / E.T_SCALE) ** 2
    return float(1 - d1 / d3)


# ----------------------------------------------------------------------------- generator (frozen E-b) and calibration

S = {}


def setup(stage):
    S.clear()
    S["stage"] = stage
    S.update(hmi_levels() if stage == "hmi" else arise_levels())
    if sha(GENERATOR) != GENERATOR_SHA:
        raise SystemExit("A refused: E-b generator differs from its receipt")
    S["gen"] = json.loads(GENERATOR.read_text())
    ref = S["ref"]
    S["a1"] = (1 / 0.9 - 1) / (ref["T_med"] / E.T_SCALE) ** 2
    S["taus"] = {t["delta"]: E.tau_for(t["delta"], S["a1"], ref) for t in TRUTHS[stage] if t["kind"] == "M2"}
    S["theta"] = fixed_theta(stage)
    return S


def precompute():
    S["pre"] = {k: Precomp(S["data"][k], S["theta"], model_gs(S["data"][k])) for k in ("R1", "C2")}


def truth_D(truth):
    d = S["data"]["R1"]
    if truth["kind"] == "M0":
        return np.ones(d.n)
    if truth["kind"] == "M2fix":
        tau = truth["tau_days"]
    elif truth["kind"] == "M2":
        tau = S["taus"][truth["delta"]]
    else:
        tau = 0.0
    return 1 + S["a1"] * (d.t2 + (tau * d.r) ** 2)


def synthetic(truth, seed):
    """E-b generator on the R1 rows of the stage: mu0 / D + recentred sigma(Phi~) eps + cell AR(1) u (frozen values);
    family variant: + f_family, f ~ N(0, v / 2) per family (our HMI R1)."""
    gen = S["gen"]
    rng = np.random.default_rng(seed)
    R = S["rows"]
    if S["stage"] == "hmi":
        R = R.assign(phi_tilde=R.phi_mx, lat=R.lat_mean_deg, CR=R.cr, phi=R.phi_mx)
    eps = rng.standard_normal(len(R))
    z = rng.standard_normal((2, 2400 - 1890 + 1))
    u_grid = np.sqrt(gen["cell"]["v"]) * EB.ar1_unit(z, gen["cell"]["phi"])
    u = u_grid[np.where(R.hemisphere.to_numpy() == "N", 0, 1), R.CR.to_numpy() - 1890]
    keys = R.CR.to_numpy() * 2 + (R.hemisphere.to_numpy() == "S")
    reg = EB.recentre(EB.sigma_of(R, gen) * eps, R.phi.to_numpy(), keys)
    y = EB.mean_signal(R, gen) / truth_D(truth) + reg + u
    if truth.get("family"):
        fam_codes, inv = np.unique(S["family"], return_inverse=True)
        f = rng.standard_normal(len(fam_codes)) * np.sqrt(gen["cell"]["v"] / 2)
        y = y + f[inv]
    return y


def truth_name(t):
    return (t["kind"] + (f"_{t['delta']}" if "delta" in t else "") + (f"_{int(t['tau_days'])}d" if "tau_days" in t else "")
            + ("_fam" if t.get("family") else ""))


def seed_of(ti, r, dry=False):
    return (DRY_SEED if dry else SEED_BASE[S["stage"]]) + 1000 * ti + r


def one_sim(task):
    ti, r, dry = task
    t = TRUTHS[S["stage"]][ti]
    seed = seed_of(ti, r, dry)
    y = synthetic(t, seed)
    out = []
    for level in ("R1", "C2"):
        res = analyse(S["lv"][level].aggregate(y), S["pre"][level], full=False)
        out.append(dict(truth=truth_name(t), r=r, seed=seed, level=level, bf=res["bf"]["primary/primary"],
                        tau_q50=res["tau"]["posterior_years"]["q50"], drop_q50=res["drop_M1"]["q50"]))
    return out


def _init(stage):
    setup(stage)
    precompute()


def calibration_summary(rows):
    df = pd.DataFrame(rows)
    out = {}
    for (level, truth), g in df.groupby(["level", "truth"]):
        rec = {}
        for k in ("log10_BF10", "log10_BF21", "log10_BF20"):
            v = g.bf.map(lambda b: b[k]).to_numpy(float)
            fav, against = int(np.sum(v > STRONG)), int(np.sum(v < -STRONG))
            rec[k] = dict(n=len(v), favour=fav, favour_wilson=E.wilson(fav, len(v)), against=against,
                          against_wilson=E.wilson(against, len(v)), median=float(np.median(v)),
                          q05=float(np.quantile(v, .05)), q95=float(np.quantile(v, .95)))
        out[f"{level}/{truth}"] = rec
    return out


def band(v):
    a = abs(v)
    return "evidenza simile sotto i prior scelti" if a < 0.5 else ("moderata" if a <= 1 else "forte")


def reading(bf, cal, level, stage):
    """Protocol section 4. BF > 10 for the larger model read as favour only if its false favours under every null are
    <= 62/1000; BF < 1/10 read as favour to the smaller model only if, under the reference alternative, BF < 1/10 occurs
    <= 62/1000; otherwise 'apparente, non calibrato'. A non-decisive BF with discrimination (Wilson lower bound) < 80 %
    under the reference alternative is 'non decidibile per potenza'."""
    fam = stage == "hmi"
    spec = (("log10_BF21", ["M0", "M1"] + (["M0_fam", "M1_fam"] if fam else []), "M2_0.2", "M2", "M1"),
            ("log10_BF10", ["M0"] + (["M0_fam"] if fam else []), "M1", "M1", "M0"))
    out = {}
    for k, nulls, alt, big, small in spec:
        cal_fav = all(cal[f"{level}/{n}"][k]["favour"] <= FP_MAX * cal[f"{level}/{n}"][k]["n"] / 1000 for n in nulls)
        ra = cal[f"{level}/{alt}"][k]
        cal_against = ra["against"] <= FP_MAX * ra["n"] / 1000
        power = ra["favour_wilson"][0] >= 0.80
        v = bf[k]
        if v > STRONG:
            txt = f"favore a {big}" if cal_fav else f"favore apparente a {big}, non calibrato"
        elif v < -STRONG:
            txt = f"favore a {small}" if cal_against else f"favore apparente a {small}, non calibrato"
        else:
            txt = (f"{band(v)} ({'verso ' + big if v > 0 else 'verso ' + small}); evidenza non decisiva"
                   + ("" if power else "; non decidibile per potenza"))
        out[k] = dict(value=float(v), calibrated_favour=cal_fav, calibrated_against=cal_against,
                      power_adequate=power, reading=txt + " (condizionato ai prior)")
    return out


# ----------------------------------------------------------------------------- out-of-block predictive score (observed)

def subset(d, m):
    """Rows m of an R1 level (C2 subsets are built from the subset of their member regions: not needed, C2 is
    evaluated on its own cells with the aggregated covariance restricted to m)."""
    out = Data.__new__(Data)
    out.C = d.C[m]
    out.t2, out.r, out.cr, out.hemi = d.t2[m], d.r[m], d.cr[m], d.hemi[m]
    out.ref, out.t2_med = d.ref, d.t2_med
    out.parent, out.agg = None, None
    full_cov = d.cov(S["theta"])[np.ix_(m, m)]
    out.cov = (lambda theta, M=full_cov: M)          # fixed noise: the restriction of the level's covariance
    keep = np.abs(out.C).sum(axis=0) > 0
    out.C = out.C[:, keep]
    out.n, out.p = out.C.shape
    out.keep = keep
    return out


def oob_task(args):
    level, b, y_list = args
    d_full = S["data"][level]
    y = np.asarray(y_list)
    lv = S["lv"][level]
    guard = 3
    lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
    test = lv.block == b
    train = (lv.cr < lo - guard) | (lv.cr > hi + guard)
    both = train | test
    res = {}
    keeps = []
    for name, m in (("train", train), ("both", both)):
        d = subset(d_full, m)
        keeps.append(d.keep)
        if np.linalg.matrix_rank(d.C) < d.p:
            return level, int(b), None
        l0, l1, l2 = surfaces(Precomp(d, S["theta"], model_gs(d)).ll(y[m]))
        res[name] = evidences(l0, l1, l2, PRIORS_C["primary"], PRIORS_TAU["primary"])
    if not np.array_equal(keeps[0], keeps[1]):
        return level, int(b), None                   # different beta spaces: block not evaluable
    return level, int(b), {k: res["both"][k] - res["train"][k] for k in ("M0", "M1", "M2")}


def _init_oob(stage):
    setup(stage)


# ----------------------------------------------------------------------------- observed response, receipts, run

def observed(stage, dry):
    if dry:
        return synthetic({"kind": "M0"}, DRY_SEED + 9000)
    if stage == "hmi":
        resp = pd.read_csv(ROWS_R1, usecols=["HARPNUM", "T_REC", "response_e_mm"])
        m = S["rows"][["HARPNUM", "T_REC"]].merge(resp, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
        return m.response_e_mm.to_numpy(float)
    import eq8_arise_efficiency_e1 as E1
    v = E1.read_arise_values()
    R = S["rows"]
    m = R[["CR", "Label", "cycle"]].merge(v[["CR", "Label", "flux_pos", "flux_neg", "Di"]], on=["CR", "Label"],
                                          how="left", validate="one_to_one")
    sigma = m.cycle.map({23: -1.0, 24: 1.0, 25: -1.0})
    return E1.efficiency(sigma, m.Di, m.flux_pos + m.flux_neg.abs(), E1.R_ARISE).to_numpy(float)


def inputs(stage):
    base = [PROTOCOL, Path("scripts/eq8_a_bayes.py"), Path("scripts/eq8_hmi_r1.py"), Path("scripts/eq8_hmi_r1_prechecks.py"),
            Path("scripts/eq8_e_power.py"), Path("python/sharpbl/cycle_boundary.py"), Path("python/sharpbl/cycle.py"),
            Path("python/sharpbl/provenance.py"), GENERATOR, EB.RECEIPT, ROWS_R1, ROWS_C2]
    if stage == "arise":
        base += [Path("scripts/eq8_arise_efficiency_e1.py"), Path("scripts/eq8_arise_match_p0.py"), EB.ARISE,
                 EB.PREDICTORS, EB.CATALOG, EB.COMMON]
    return base


def freeze(stage, approval):
    out = OUT / stage.upper()
    out.mkdir(parents=True, exist_ok=True)
    eb = json.loads(EB.RECEIPT.read_text())["sha256"]
    if eb.get(str(GENERATOR)) != sha(GENERATOR) or (stage == "arise" and eb.get(str(EB.ARISE)) != sha(EB.ARISE)):
        raise SystemExit("A refused: generator or ARISE differ from the E-b freeze receipt")
    rec = dict(stage=f"A {stage}", approval=approval, seed_base=SEED_BASE[stage], n_sim=N_SIM,
               frozen=time.strftime("%Y-%m-%d %H:%M:%S"), sha256={str(p): sha(p) for p in inputs(stage)})
    with open(out / "FREEZE_A.json", "x") as f:
        f.write(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))


def verify(stage, out):
    rec = json.loads((out / "FREEZE_A.json").read_text())
    if rec.get("stage") != f"A {stage}" or not rec.get("approval") or rec.get("seed_base") != SEED_BASE[stage]:
        raise SystemExit("A refused: receipt stage, approval or seed base")
    if set(rec["sha256"]) != {str(p) for p in inputs(stage)}:
        raise SystemExit("A refused: receipt inputs differ from the code")
    for p, h in rec["sha256"].items():
        if sha(p) != h:
            raise SystemExit(f"A refused: {p} differs from the receipt")
    if (out / "RUN_STARTED").exists():
        raise SystemExit("A refused: a run was already started (one run only)")


def write_x(path, text, dry):
    if dry:
        path.write_text(text)
    else:
        with open(path, "x") as f:
            f.write(text)


def convergence(y, d, theta):
    """Doubled resolution of both grids (direct computation): max |difference| of log10 BF over the 12 prior pairs."""
    lc, l1c, l2c = surfaces(Precomp(d, theta, model_gs(d)).ll(y))
    lf, l1f, l2f = surfaces(ll_stream(y, d, theta, model_gs(d, C_FINE, LOGTAU_FINE)), C_FINE, LOGTAU_FINE)
    diff = 0.0
    for cmax in PRIORS_C.values():
        for tau in PRIORS_TAU.values():
            a = bayes_factors(evidences(lc, l1c, l2c, cmax, tau))
            b = bayes_factors(evidences(lf, l1f, l2f, cmax, tau, C_FINE, LOGTAU_FINE))
            diff = max(diff, max(abs(a[k] - b[k]) for k in a))
    return float(diff)


def run(stage, procs, out, dry=False, limit=None):
    """Order (protocol): receipt -> calibration with the fixed noise (no response) -> CALIBRATION_A.json written ->
    response -> Bayes factors -> joint (a, b) profile -> convergence -> sensitivities (noise by REML under M0, w = 0) ->
    out-of-block predictive score -> SUMMARY_A.json and run receipt."""
    out.mkdir(parents=True, exist_ok=True)
    if not dry:
        verify(stage, out)
        with open(out / "RUN_STARTED", "x") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    setup(stage)
    n = limit or N_SIM
    truths = TRUTHS[stage]
    tasks = [(ti, r, dry) for ti in range(len(truths)) for r in range(n)]
    rows = []
    t0 = time.time()
    with Pool(procs, initializer=_init, initargs=(stage,)) as pool:
        for i, res in enumerate(pool.imap_unordered(one_sim, tasks, chunksize=8)):
            rows.extend(res)
            if (i + 1) % 1000 == 0:
                print(f"{i + 1}/{len(tasks)} datasets, {time.time() - t0:.0f} s", flush=True)
    keys = [(r["truth"], r["r"], r["level"]) for r in rows]
    want = {(truth_name(truths[ti]), r, lv) for ti in range(len(truths)) for r in range(n) for lv in ("R1", "C2")}
    if set(keys) != want or len(set(keys)) != len(keys):
        raise SystemExit("A stopped: calibration keys differ from the expected set (response not opened)")
    write_x(out / "CALIBRATION_ROWS_A.jsonl", "".join(json.dumps(r) + "\n" for r in rows), dry)
    cal = calibration_summary(rows)
    write_x(out / "CALIBRATION_A.json", json.dumps(cal, indent=1), dry)
    cal_sha = sha(out / "CALIBRATION_A.json")
    print("calibration written before the response is read:", cal_sha, flush=True)
    # ---- the response (once) ----
    precompute()
    y = observed(stage, dry)
    if not np.isfinite(y).all():
        raise SystemExit(f"A stopped: {int((~np.isfinite(y)).sum())} non-finite responses")
    summary = dict(stage=stage, dry_synthetic=dry, calibration_sha256=cal_sha, theta_fixed=S["theta"].tolist(),
                   ref=S["ref"], a1=S["a1"], taus_true=S["taus"], results={})
    for level in ("R1", "C2"):
        d = S["data"][level]
        yy = S["lv"][level].aggregate(y)
        res = analyse(yy, S["pre"][level])
        res["reading"] = reading(res["bf"]["primary/primary"], cal, level, stage)
        res["ab_profile"] = ab_profile(yy, d, S["theta"])
        res["convergence_max_abs_dlog10BF"] = convergence(yy, d, S["theta"])
        th, ll = fit_noise(yy, d)
        res["sensitivity_reml_noise"] = dict(theta=dict(zip(("s0", "q", "v", "phi", "w_family"), map(float, th))),
                                             reml=float(ll), **{k: v for k, v in analyse(
                                                 yy, Precomp(d, th, model_gs(d)), full=False).items()})
        if stage == "hmi":
            th0 = S["theta"].copy()
            th0[4] = 0.0
            res["sensitivity_no_family"] = {k: v for k, v in analyse(yy, Precomp(d, th0, model_gs(d)),
                                                                     full=False).items()}
        summary["results"][level] = res
    tasks = [(level, int(b), S["lv"][level].aggregate(y).tolist()) for level in ("R1", "C2")
             for b in np.unique(S["lv"][level].block)]
    with Pool(procs, initializer=_init_oob, initargs=(stage,)) as pool:
        oob = pool.map(oob_task, tasks)
    for level in ("R1", "C2"):
        per = {b: v for lv_, b, v in oob if lv_ == level}
        ok = {b: v for b, v in per.items() if v is not None}
        tot = {k: float(sum(v[k] for v in ok.values())) for k in ("M0", "M1", "M2")}
        summary["results"][level]["oob_log_score"] = dict(
            per_block=per, not_evaluable=[b for b, v in per.items() if v is None], total_nats=tot,
            M1_minus_M0=tot["M1"] - tot["M0"], M2_minus_M1=tot["M2"] - tot["M1"])
    write_x(out / "SUMMARY_A.json", json.dumps(summary, indent=1, default=float), dry)
    if not dry:
        rec = dict(freeze_receipt_sha256=sha(out / "FREEZE_A.json"), products={
            k: sha(out / k) for k in ("CALIBRATION_ROWS_A.jsonl", "CALIBRATION_A.json", "SUMMARY_A.json")})
        write_x(out / "RUN_RECEIPT_A.json", json.dumps(rec, indent=1), dry)
    for level in ("R1", "C2"):
        r = summary["results"][level]
        print(level, json.dumps(dict(reading=r["reading"], tau=r["tau"], drop=r["drop_M1"],
                                     oob=r["oob_log_score"]["total_nats"], ab=r["ab_profile"],
                                     conv=r["convergence_max_abs_dlog10BF"]), default=float, ensure_ascii=False))


# ----------------------------------------------------------------------------- selftest, timing

def selftest():
    rng = np.random.default_rng(5)
    n = 300
    cr = np.sort(rng.integers(2100, 2200, n))
    hemi = rng.choice(np.array(["N", "S"]), n)
    T = 1.5 + np.sin((cr - 2100) / 15.0)
    rate = np.gradient(T) / 27.2753
    C = np.column_stack([np.ones(n), rng.normal(size=n)])
    ref = dict(T_med=float(np.median(T)), q1=0.001, q3=0.003)
    fam = rng.integers(0, 200, n)
    d = Data(C, (T / E.T_SCALE) ** 2, rate / E.T_SCALE, rng.lognormal(0, .5, n), cr, hemi, fam, ref)
    theta = np.array([3.0, 0.0, 1.0, 0.3, 0.5])
    y0 = C @ np.array([10.0, 1.0]) + rng.normal(0, 3, n)
    # precomputed likelihood equals the direct one (integrated), on M0, M1 and M2 nodes
    gs = model_gs(d)
    pre = Precomp(d, theta, gs)
    ll = pre.ll(y0)
    for k in (0, 5, 40, 300, len(gs) - 1):
        assert abs(ll[k] - restricted_ll(y0, d, theta, gs[k])) < 1e-6
    # profiled likelihood equals -0.5 (min GLS residual + log|S| + n log 2 pi)
    Lc = np.linalg.cholesky(d.cov(theta))
    Z = d.C * gs[40][:, None]
    Wz, Wy = solve_triangular(Lc, Z, lower=True), solve_triangular(Lc, y0, lower=True)
    beta = np.linalg.lstsq(Wz, Wy, rcond=None)[0]
    direct = -0.5 * (np.sum((Wy - Wz @ beta) ** 2) + 2 * np.sum(np.log(np.diag(Lc))) + n * LN2PI)
    assert abs(pre.ll(y0, profiled=True)[40] - direct) < 1e-6
    # streamed likelihood equals the precomputed one
    assert np.allclose(ll_stream(y0, d, theta, gs[:50]), ll[:50], atol=1e-6)
    # C2 aggregated covariance = A S A'
    A = np.zeros((10, n))
    A[np.arange(10), np.arange(10)] = 1.0
    d2 = Data(C[:10], d.t2[:10], d.r[:10], None, cr[:10], hemi[:10], None, ref, parent=d, agg=A)
    assert np.allclose(d2.cov(theta), d.cov(theta)[:10, :10])
    # constant likelihood: BF = 0 for every prior pair, tau posterior = prior (exact supports)
    flat_l1, flat_l2 = np.zeros(len(C_GRID)), np.zeros((len(C_GRID), len(LOGTAU_GRID)))
    for cmax in PRIORS_C.values():
        for tau in PRIORS_TAU.values():
            ev = evidences(0.0, flat_l1, flat_l2, cmax, tau)
            assert abs(ev["M1"]) < 1e-9 and abs(ev["M2"]) < 1e-9, (cmax, tau, ev)
            tp = tau_posterior(flat_l2, cmax, tau)
            for q in ("q05", "q50", "q95"):
                assert abs(tp["posterior_years"][q] / tp["prior_years"][q] - 1) < 1e-6
    # REML recovers the scale; BF10 on M0 data not strongly positive; strong M1 data gives BF10 > 1
    d0 = Data(C, (T / E.T_SCALE) ** 2, rate / E.T_SCALE, rng.lognormal(0, .5, n), cr, hemi, None, ref)
    th, _ = fit_noise(y0, d0)
    assert 2.0 < th[0] < 4.0, th
    l0, l1, l2 = surfaces(Precomp(d0, th, model_gs(d0)).ll(y0))
    assert bayes_factors(evidences(l0, l1, l2))["log10_BF10"] < 1.0
    y1 = (C @ np.array([10.0, 1.0])) * g_of(d0, a_of_c(0.45, d0.t2_med)) + rng.normal(0, 0.5, n)
    th1, _ = fit_noise(y1, d0)
    l0, l1, l2 = surfaces(Precomp(d0, th1, model_gs(d0)).ll(y1))
    assert bayes_factors(evidences(l0, l1, l2))["log10_BF10"] > 1.0
    assert np.allclose(l2[0], l0)
    # joint profile: the M0 corner and the axes are on the grid
    a, b = ab_axes(d0)
    assert a[0] == 0 and b[0] == 0
    assert delta_ab(0.0, 0.0, ref) == 0.0 and delta_ab(0.0, 1e5, ref) > 0
    assert abs(delta_ab(0.3, 0.3 * 400.0 ** 2, ref) - E.delta_of(0.3, 400.0, ref)) < 1e-12
    assert "response_e_mm" in RESPONSE_COLUMNS
    print("selftest ok")


def timing(stage):
    t = time.time()
    _init(stage)
    print(f"setup + precomputation: {time.time() - t:.1f} s; theta {S['theta']}")
    t = time.time()
    res = one_sim((1, 0, True))
    print(f"one synthetic dataset (R1 + C2): {time.time() - t:.2f} s", res[0]["bf"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "timing", "freeze", "run"])
    ap.add_argument("--stage", choices=["hmi", "arise"], default="hmi")
    ap.add_argument("--approval")
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--out")
    ap.add_argument("--dry-synthetic", action="store_true")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "timing":
        timing(a.stage)
    elif a.cmd == "freeze":
        if not a.approval:
            raise SystemExit("--approval required")
        freeze(a.stage, a.approval)
    elif a.cmd == "run":
        if a.dry_synthetic:
            out = Path(a.out or f"/tmp/A_{a.stage.upper()}_DRY")
            if str(out.resolve()).startswith(str(Path("results").resolve())):
                raise SystemExit("dry run must write outside results/")
            run(a.stage, a.procs, out, dry=True, limit=a.limit)
        else:
            run(a.stage, a.procs, OUT / a.stage.upper())


if __name__ == "__main__":
    main()
