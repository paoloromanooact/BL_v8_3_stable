#!/usr/bin/env python3
"""Equation (8), prospective HMI test: HORIZON STUDY (synthetic only; no observed response is read).

How many years of new HMI regions (from CR 2320, 13 Jan 2027, to the end of 2034) are needed before the integrated
predictive ratio of form 2 (M2) over form 1 (M1) can detect a dynamic drop, with the familywise false-verdict rate held
by alpha spending over eight annual looks? Draft protocol docs/PROTOCOL_EQ8_PROSPECTIVE_HMI_DRAFT.md (REV. 2) and
Codex's operational specification reviews/REVISIONE_MUTUA_EQ8_20261220/SPECIFICA_ORIZZONTE_R2_CODEX.txt.

Reused unchanged (imported, hashes checked): the likelihood algebra, grids and priors of step A (eq8_a_bayes), the E-b
generator pieces (eq8_e_power: mean_signal, sigma_of, recentre, ar1_unit) and the truths of the frozen runner
(eq8_hmi_r1.truth_denominator).

Design (fixed for the whole study, built once from a registered design seed):
  history  = our HMI R1 rows, CR 2106-2309 (predictors and composition only; the response columns are never read);
  future   = for each CR 2320-2426 an expected number of regions (Codex's yearly means), drawn from the historical R1
             rows of the matching phase (template CR = CR - SHIFT, +-6 CR), with their predictors; template families
             become new families; template cycle 24 -> future cycle 25, template 25 -> future 26.
Analysis likelihood (as A): Sigma = s0^2 (Phi/Phi_med)^2q I + v K_AR1(CR, hemisphere) + w_fam F + w26 H26, flat prior on
the composition (history identifies every column), cycle-26 rows on the cycle-25 columns plus a hemisphere offset with
prior variance w26 (the cycle-26 intercepts with fixed uncertainty). Rows are ordered history first, then future by CR,
so every annual look is a leading block: log Z_k from prefix sums of the whitened design (one triangular solve per
replicate). Statistic at look k: l_m(k) = log Z_m(history + new up to k) - log Z_m(history); O1 uses
LR21(k) = (l_2 - l_1) / ln 10 with A's primary priors (drop U(0, 0.5), tau log-uniform [0.1, 5] yr).
Noise: 9 nodes (amplitude x cell AR(1)); each replicate regenerates the history, computes two statistics of its M1
residual cells (ln sd, AR(1)) and uses the nearest node; outside the envelope (protocol text rule of B1: quantile
2.5 % of the node with the lowest centre, 97.5 % of the node with the highest centre, per coordinate) -> "non calibrato".

Run from the BL repository root.
  selftest                     expected-outcome tests (synthetic, small)
  timing [--procs N]           precomputation cost and 64 full trajectories
  run --procs N [--limit K]    node centres -> calibration -> thresholds -> verification -> SUMMARY (checkpointed)
  summary                      summary from the replicate file
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.linalg import solve_triangular  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import eq8_hmi_r1 as E  # noqa: E402
import eq8_e_power as EB  # noqa: E402
import eq8_a_bayes as A  # noqa: E402

E.set_scale("sqrt")

OUT = Path("results/EQ8_PROSPECTIVE_HMI/HORIZON")
ROWS_R1 = A.ROWS_R1
PROTOCOL = Path("docs/PROTOCOL_EQ8_PROSPECTIVE_HORIZON.md")      # frozen copy of the draft (rev. 4)
RECEIPT = OUT / "FREEZE_HORIZON.json"
DESIGN_CSV = OUT / "DESIGN_FUTURE.csv"
FROZEN_FILES = ["scripts/eq8_prospective_horizon.py", "scripts/eq8_a_bayes.py", "scripts/eq8_e_power.py",
                "scripts/eq8_hmi_r1.py", "scripts/eq8_hmi_r1_prechecks.py", "python/sharpbl/__init__.py",
                "python/sharpbl/cycle.py", "python/sharpbl/cycle_boundary.py", "python/sharpbl/provenance.py",
                str(A.GENERATOR), str(ROWS_R1), str(PROTOCOL)]

# ----------------------------------------------------------------------------- frozen choices (to be reviewed)

FIRST_CR, LAST_CR = 2320, 2426          # 13 Jan 2027 .. CR 2426 (starts 13 Dec 2034): data = rotations STARTING by 31/12/2034
CYCLE26_START = 2223 + 128              # fixed destination boundary: cycle-25 start of the masked series (CR 2223) + SHIFT
SHIFT = 128                             # cycle-24 analogue of cycle 25 (masked proxy maxima CR 2151 and 2279)
YEAR_MEANS = {2027: 2.71, 2028: 1.32, 2029: 0.98, 2030: 3.99, 2031: 10.80, 2032: 17.40, 2033: 18.71, 2034: 18.15}
TEMPLATE_HALF = 6                       # template rows drawn within +-6 CR of the template rotation
TEMPLATE_MAX_HALF = 26                  # widened (symmetrically, recorded) only where the masked series has no rows
AVAIL = 4                               # a region of CR n needs the maps up to n + 4 (SG 7 CR + R1 interpolation)
LOOK_YEARS = tuple(range(2027, 2035))   # look k = all rows of the years up to 2026 + k (maps available)
DESIGN_SEED = 38_000_000
SEED_BASE = 38_100_000                  # replicate seeds: SEED_BASE + 100_000 phase + 10_000 truth + r (r < 4096)
SEED_RESERVE = (38_000_000, 38_999_999)  # registered; 40_000_000-43_600_000 is taken (hmi_followups, t3_mwo_analysis)
C_MAX, TAU_PRIOR = 0.5, (0.1, 5.0)      # A's primary priors
CG = A.C_GRID[A.C_GRID <= C_MAX + 1e-12]
TG = A.LOGTAU_GRID[(A.LOGTAU_GRID >= np.log10(TAU_PRIOR[0]) - 1e-12) & (A.LOGTAU_GRID <= np.log10(TAU_PRIOR[1]) + 1e-12)]
AMPS, PHIS = (0.75, 1.0, 1.33), (0.05, 0.18, 0.35)
NODES = [(m, p) for m in AMPS for p in PHIS]   # k = 3 i + j, central node 4
CENTRAL = 4
W26_OVER_V = 1.0                        # cycle-26 offset prior variance / cell variance
WFAM_OVER_V = 0.5                       # family variance / cell variance (as A, stage hmi)
ALPHA1, ALPHA_O2 = 0.04, 0.01           # O1 spending A_k = 0.04 (k/8)^2; O2 reserve (final look; not in this file yet)
CAL_FACTOR = 0.8                        # calibration: (1 + first crossings) / N_cal <= 0.8 A_k
N_CENTRE, N_CAL, N_VER, N_POW = 200, 4095, 4096, 2048
NULLS = [{"kind": "M0"}, {"kind": "M1"}, {"kind": "M3", "lag": 3}, {"kind": "M4_rise", "delta": 0.2},
         {"kind": "M5", "kappa": 3}, {"kind": "M5", "kappa": 8}]
DYNAMIC = [{"kind": "M2", "delta": d} for d in (0.1, 0.2, 0.3)]
TRUTHS = NULLS + DYNAMIC
YEAR_DAYS = 365.25


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cr_start(n):
    """Start of Carrington rotation n (Meeus, mean rotation; periodic terms < 0.2 d neglected)."""
    return dt.datetime(2000, 1, 1, 12) + dt.timedelta(days=2398140.2270 + 27.2752316 * n - 2451545.0)


def spending(k):
    return ALPHA1 * (k / len(LOOK_YEARS)) ** 2


# ----------------------------------------------------------------------------- design

def read_history():
    header = pd.read_csv(ROWS_R1, nrows=0).columns
    return pd.read_csv(ROWS_R1, usecols=[c for c in header if c not in A.RESPONSE_COLUMNS])


def future_rows(hist, shift=SHIFT, seed=DESIGN_SEED, year_means=YEAR_MEANS):
    """Fixed future design: per year, round(mean x number of CR) regions (largest remainder over the CR of the year),
    each drawn from the historical rows within +-TEMPLATE_HALF CR of the template rotation CR - shift."""
    rng = np.random.default_rng(seed)
    crs = np.arange(FIRST_CR, LAST_CR + 1)
    years = np.array([cr_start(c).year for c in crs])
    counts = np.zeros(len(crs), int)
    for y, m in year_means.items():
        idx = np.where(years == y)[0]
        exact = np.full(len(idx), m)
        base = np.floor(exact).astype(int)
        rest = int(round(m * len(idx))) - base.sum()
        order = np.argsort(-(exact - base) + 1e-9 * np.arange(len(idx)))
        base[order[:rest]] += 1
        counts[idx] = base
    out = []
    for c, n in zip(crs, counts):
        if n == 0:
            continue
        half = TEMPLATE_HALF
        pool = hist[(hist.cr - (c - shift)).abs() <= half]
        while len(pool) == 0 and half < TEMPLATE_MAX_HALF:      # masked stretches: widen symmetrically
            half += 1
            pool = hist[(hist.cr - (c - shift)).abs() <= half]
        if len(pool) == 0:
            raise ValueError(f"no template rows for CR {c}")
        pick = pool.iloc[rng.choice(len(pool), n, replace=len(pool) < n)].copy()
        pick["template_cr"] = pick.cr
        pick["template_half"] = half
        pick["x"] = pick.x + (c - pick.cr)          # fractional position moves with the rotation
        pick["cr"] = c
        out.append(pick)
    f = pd.concat(out, ignore_index=True)
    f["cycle"] = np.where(f.cr >= CYCLE26_START, 26, 25)   # destination calendar, one boundary for every row
    fam_codes, inv = np.unique(f.family_id.to_numpy(), return_inverse=True)
    f["family_id"] = 10_000_000 + inv                      # new families, distinct from the history's
    f["year"] = [cr_start(c).year for c in f.cr]
    return f.sort_values("cr", kind="stable").reset_index(drop=True)


def composition(df):
    """R1 composition of the frozen runner (E.Level, kind R1): groups cycle x hemisphere (24, 25), Joy slope per cycle,
    log Phi, age. Cycle-26 rows use the cycle-25 columns (their offset is in the covariance)."""
    cyc = np.minimum(df.cycle.to_numpy(), 25)
    h = df.hemisphere.to_numpy()
    lat = df.lat_mean_deg.abs().to_numpy()
    groups = np.column_stack([(cyc == c) & (h == hh) for c in (24, 25) for hh in ("N", "S")]).astype(float)
    joy = np.column_stack([(lat - 15) * (cyc == c) for c in (24, 25)])
    return np.column_stack([groups, joy, np.log(df.phi_mx.to_numpy()), df.age_days.to_numpy()])


def look_of(cr, map_ready=None):
    """Look index (1..8) at which a region of rotation cr enters: the first look whose year closes after the year of
    cr and after the production of the maps up to cr + AVAIL; None if beyond the last look. map_ready (optional,
    datetime) overrides the nominal end of rotation cr + AVAIL (late maps)."""
    ready = cr_start(cr + AVAIL + 1) if (map_ready is None or pd.isna(map_ready)) else pd.Timestamp(map_ready).to_pydatetime()
    y = cr_start(cr).year
    for k, ly in enumerate(LOOK_YEARS, start=1):
        look_date = cr_start(max(c for c in range(FIRST_CR, LAST_CR + 1) if cr_start(c).year == ly) + AVAIL + 1)
        if y <= ly and ready <= look_date:
            return k
    return None


class Design:
    """History + future rows in look order; everything the likelihood, the generator and the truths need."""

    def __init__(self, hist, fut, t_error_seed=None):
        if "map_ready" in fut:                   # late maps (tests): actual look of each row
            fut = fut.assign(look=[look_of(c, m) for c, m in zip(fut.cr, fut.map_ready)])
        else:
            fut = fut.assign(look=[look_of(c) for c in fut.cr])
        if fut.look.isna().any():
            raise ValueError("future rows beyond the last look")
        fut = fut.sort_values(["look", "cr"], kind="stable").reset_index(drop=True)   # every look is a leading block
        self.rows = pd.concat([hist.assign(look=0), fut], ignore_index=True)
        R = self.rows
        self.n_hist = len(hist)
        self.cuts = [self.n_hist] + [int(self.n_hist + (fut.look <= k).sum()) for k in range(1, len(LOOK_YEARS) + 1)]
        self.C = composition(R)
        self.p = self.C.shape[1]
        lv1 = E.Level("R1", hist, None)
        cols = [f"T{k}" for k in range(7)] + ["R7"] + [f"M{k}" for k in (1, 2, 3, 5, 8)]
        self.ref = E.reference(lv1, hist[cols])
        self.P = R[cols].reset_index(drop=True)
        T_obs, R_obs = R.T0.to_numpy().copy(), R.R7.to_numpy().copy()
        if t_error_seed is not None:               # stress: correlated error on the future T before the SG derivative
            T_obs, R_obs = t_error(R, self.n_hist, self.ref, t_error_seed)
        self.t2 = (T_obs / E.T_SCALE) ** 2         # analysis predictors (observed)
        self.r = R_obs / E.T_SCALE                 # the truths use the latent predictors self.P
        self.t2_med = (self.ref["T_med"] / E.T_SCALE) ** 2
        self.cr = R.cr.to_numpy()
        self.hemi = R.hemisphere.to_numpy()
        self.c26 = (R.cycle.to_numpy() == 26)
        self.phi = R.phi_mx.to_numpy()
        self.rel = self.phi / np.median(self.phi[:self.n_hist])
        self.fam = R.family_id.to_numpy()
        same_h = self.hemi[:, None] == self.hemi[None, :]
        self.lag = np.where(same_h, np.abs(self.cr[:, None] - self.cr[None, :]), -1)
        self.F = (self.fam[:, None] == self.fam[None, :]).astype(float)
        self.H26 = (self.c26[:, None] & self.c26[None, :] & same_h).astype(float)
        self.gen_rows = R.assign(phi_tilde=R.phi_mx, lat=R.lat_mean_deg, CR=R.cr, phi=R.phi_mx)
        self.cell_keys = self.cr * 2 + (self.hemi == "S")
        hk = self.cell_keys[:self.n_hist]
        codes, inv, cnt = np.unique(hk, return_inverse=True, return_counts=True)
        self.stat_cells = (codes, inv, cnt >= 3)

    def cov(self, theta):
        s0, q, v, phi, wf, w26 = theta
        K = np.where(self.lag >= 0, phi ** np.maximum(self.lag, 0), 0.0)
        S = v * K + wf * self.F + w26 * self.H26
        S[np.diag_indices(len(S))] += s0 ** 2 * self.rel ** (2 * q)
        return S


T_ERR_PHI, T_ERR_SD = 0.9, 0.05            # AR(1) per CR and hemisphere; sd = 5 % of T_med


def t_error(R, n_hist, ref, seed):
    """Future rows only: one error trajectory e (AR(1) per hemisphere on the CR grid, in T units) passed through the
    runner's filter and interpolation: T0 + interp(SG7 order 0 of e), R7 + interp(SG7 order 1 of e) at the rows' x."""
    rng = np.random.default_rng(seed)
    x = R.x.to_numpy()
    grid = np.arange(int(np.floor(x[n_hist:].min())) - 12, int(np.ceil(x.max())) + 13)
    e = T_ERR_SD * ref["T_med"] * EB.ar1_unit(rng.standard_normal((2, len(grid))), T_ERR_PHI)
    T, Rt = R.T0.to_numpy().copy(), R.R7.to_numpy().copy()
    hemi = R.hemisphere.to_numpy()
    f = np.arange(len(R)) >= n_hist
    for i, h in enumerate(("N", "S")):
        es = pd.Series(e[i], index=grid)
        m = f & (hemi == h)
        T[m] += E.interp_at(E.sg(es, E.W, 0), x[m])
        Rt[m] += E.interp_at(E.sg(es, E.W, 1), x[m])
    if not (np.isfinite(T[f]).all() and np.isfinite(Rt[f]).all()):
        raise ValueError("T error not defined on every future row")
    return T, Rt


def theta_of(node, gen):
    m, phi = NODES[node]
    v = gen["cell"]["v"]
    return np.array([m * gen["sigma"]["s0"], gen["sigma"]["q"], m ** 2 * v, phi, m ** 2 * WFAM_OVER_V * v,
                     m ** 2 * W26_OVER_V * v])


def g_of(d, a, tau_days=0.0):
    return (1 + a * d.t2_med) / (1 + a * d.t2 + a * tau_days ** 2 * d.r ** 2)


def model_gs(d, cg=CG, tg=TG):
    gs = [np.ones(len(d.t2))] + [g_of(d, A.a_of_c(c, d.t2_med)) for c in cg[1:]]
    gs += [g_of(d, A.a_of_c(c, d.t2_med), 10 ** lt * YEAR_DAYS) for c in cg[1:] for lt in tg]
    return gs


CG_FINE = A.C_FINE[A.C_FINE <= C_MAX + 1e-12]
TG_FINE = A.LOGTAU_FINE[(A.LOGTAU_FINE >= np.log10(TAU_PRIOR[0]) - 1e-12) & (A.LOGTAU_FINE <= np.log10(TAU_PRIOR[1]) + 1e-12)]
GRID_TOL = 0.05                          # max |change of log10 LR21| with the doubled grid (full design)


def grid_convergence(n_traj=8):
    """Full design, central node: log10 LR21 at every look with A's grid and with the doubled grid (A's fine nodes)."""
    d, gen = S["d"], S["gen"]
    theta = theta_of(CENTRAL, gen)
    coarse = S["inc"][CENTRAL] if "inc" in S and CENTRAL in S["inc"] else Incremental(d, theta, S["gs"])
    fine = Incremental(d, theta, model_gs(d, CG_FINE, TG_FINE))
    pairs = []
    for r in range(n_traj):
        truth = TRUTHS[7] if r % 2 == 0 else TRUTHS[0]
        y = synthetic(truth, CENTRAL, SEED_BASE - 1000 + r)
        pairs.append((statistics(coarse.ll(y))["LR21"], statistics(fine.ll(y), CG_FINE, TG_FINE)["LR21"]))
    del fine
    worst, ok = grid_verdict(pairs)
    return dict(max_abs_change_log10_LR21=worst, tolerance=GRID_TOL, ok=ok, trajectories=n_traj,
                seeds=[SEED_BASE - 1000, SEED_BASE - 1000 + n_traj - 1])


def grid_verdict(pairs):
    """Max |coarse - fine| over trajectories and looks; any non-finite value fails."""
    a = np.array([p[0] for p in pairs], float)
    b = np.array([p[1] for p in pairs], float)
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        return None, False
    worst = float(np.max(np.abs(a - b)))
    return worst, bool(worst <= GRID_TOL)


# ----------------------------------------------------------------------------- incremental integrated likelihood

class Incremental:
    """Fixed noise node: L = chol(Sigma) on the ordered rows; for every denominator g the whitened design LZ_g and, at
    every cut j (history, looks 1..8), the inverse Cholesky factor of LZ_g[:n_j]' LZ_g[:n_j]. Per dataset:
    ll_jg = -0.5 (|Ly_{:n_j}|^2 - |R_jg^-1 b_jg|^2 + log|A_jg| + log|S_{:n_j}| + (n_j - p) log 2 pi),
    b_jg = LZ_g[:n_j]' Ly[:n_j] (prefix sums). Identical to A's restricted likelihood on each prefix."""

    def __init__(self, d, theta, gs):
        self.d, self.G, self.p = d, len(gs), d.p
        L = np.linalg.cholesky(d.cov(theta))
        self.L = L
        ld = 2 * np.log(np.diag(L))
        self.cuts = np.array(d.cuts)
        self.logdetS = np.array([ld[:n].sum() for n in self.cuts])
        Z = np.hstack([d.C * g[:, None] for g in gs])
        self.LZ = solve_triangular(L, Z, lower=True, check_finite=False)       # n x (G p)
        J = len(self.cuts)
        self.Rinv = np.empty((J, self.G, self.p, self.p))
        self.logdetA = np.empty((J, self.G))
        LZr = self.LZ.reshape(len(ld), self.G, self.p)
        for j, n in enumerate(self.cuts):
            M = np.einsum("ngp,ngq->gpq", LZr[:n], LZr[:n])
            R = np.linalg.cholesky(M)
            self.logdetA[j] = 2 * np.log(np.diagonal(R, axis1=1, axis2=2)).sum(axis=1)
            self.Rinv[j] = np.linalg.inv(R)
        self.const = (self.cuts - self.p) * A.LN2PI

    def ll(self, y):
        Ly = solve_triangular(self.L, y, lower=True, check_finite=False)
        bounds = np.concatenate([[0], self.cuts])
        seg = np.array([Ly[a:b] @ self.LZ[a:b] for a, b in zip(bounds[:-1], bounds[1:])])   # empty look -> zeros
        b = np.cumsum(seg, axis=0).reshape(len(self.cuts), self.G, self.p)
        proj = np.einsum("jgab,jgb->jga", self.Rinv, b)
        yy = np.cumsum(Ly ** 2)[self.cuts - 1]
        quad = yy[:, None] - np.sum(proj ** 2, axis=2)
        return -0.5 * (quad + self.logdetA + self.logdetS[:, None] + self.const[:, None])     # (cuts, G)


def evid(llrow, cg=CG, tg=TG):
    l0, l1, l2 = A.surfaces(llrow, cg, tg)
    return A.evidences(l0, l1, l2, C_MAX, TAU_PRIOR, cg, tg), l2


def tau_quantiles(l2, cg=CG, tg=TG):
    """Marginal posterior of log10 tau under M2 (primary priors), quantiles 5-50-95 % (years)."""
    inner = np.array([A.logsumexp_trapz(l2[:, j], cg) for j in range(len(tg))])
    w = np.exp(inner - inner.max())
    cdf = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(tg))])
    cdf /= cdf[-1]
    return [float(10 ** np.interp(p, cdf, tg)) for p in (0.05, 0.5, 0.95)]


def statistics(ll, cg=CG, tg=TG):
    """Per look k: log10 predictive ratios LR21, LR10 (new data only); tau posterior quantiles at the last look."""
    ev = [evid(ll[j], cg, tg) for j in range(ll.shape[0])]
    e = np.array([[x[0]["M0"], x[0]["M1"], x[0]["M2"]] for x in ev])
    lm = e[1:] - e[0]                                  # l_m(k) = log Z_m(hist + new_k) - log Z_m(hist)
    return dict(LR21=((lm[:, 2] - lm[:, 1]) / np.log(10)).tolist(), LR10=((lm[:, 1] - lm[:, 0]) / np.log(10)).tolist(),
                tau_q=tau_quantiles(ev[-1][1], cg, tg))


# ----------------------------------------------------------------------------- generator and noise-node assignment

S = {}


def truth_D(truth):
    return E.truth_denominator(truth, S["d"].P, S["d"].ref)


def synthetic(truth, node, seed):
    """E-b generator on history + future: mu0 / D + recentred sigma eps + cell AR(1) + family + cycle-26 offset."""
    d, gen = S["d"], S["gen"]
    m, phi = NODES[node]
    rng = np.random.default_rng(seed)
    R = d.gen_rows
    eps = rng.standard_normal(len(R))
    z = rng.standard_normal((2, LAST_CR + 20 - 1890 + 1))
    u_grid = m * np.sqrt(gen["cell"]["v"]) * EB.ar1_unit(z, phi)
    u = u_grid[np.where(d.hemi == "N", 0, 1), d.cr - 1890]
    reg = EB.recentre(EB.sigma_of(R, gen, m) * eps, d.phi, d.cell_keys)
    fam_codes, inv = np.unique(d.fam, return_inverse=True)
    f = rng.standard_normal(len(fam_codes)) * m * np.sqrt(WFAM_OVER_V * gen["cell"]["v"])
    o26 = rng.standard_normal(2) * m * np.sqrt(W26_OVER_V * gen["cell"]["v"])
    off = np.where(d.c26, o26[np.where(d.hemi == "N", 0, 1)], 0.0)
    return EB.mean_signal(R, gen) / truth_D(truth) + reg + u + f[inv] + off


def noise_stats(y):
    """History only: weighted LS residuals under M1 at the 10 % reference drop, flux-weighted cell means (cells with
    >= 3 regions); returns (ln sd of the cell means, lag-1 AR(1) of consecutive cells per hemisphere)."""
    d = S["d"]
    n = d.n_hist
    g = g_of(d, S["a1"])[:n]
    Z = d.C[:n] * g[:, None]
    w = d.phi[:n] / d.phi[:n].mean()
    sw = np.sqrt(w)
    beta = np.linalg.lstsq(Z * sw[:, None], y[:n] * sw, rcond=None)[0]
    res = y[:n] - Z @ beta
    codes, inv, keep = d.stat_cells
    cm = np.bincount(inv, weights=w * res) / np.bincount(inv, weights=w)
    return cell_stats(codes[keep], cm[keep])


def cell_stats(codes, cm):
    """codes = 2 CR + (hemisphere == S); cm = cell means. ln sd (ddof 1) and the lag-1 correlation over ALL pairs of
    cells exactly one CR apart in the same hemisphere: sum (a - m)(b - m) / sqrt(sum (a - m)^2 sum (b - m)^2), m = mean of
    all cell means. NaN (-> outside the envelope, no verdict) with fewer than 3 pairs or zero spread."""
    pos = {int(c): i for i, c in enumerate(codes)}
    pairs = [(i, pos[int(c) + 2]) for i, c in enumerate(codes) if int(c) + 2 in pos]
    sd = np.std(cm, ddof=1) if len(cm) > 1 else 0.0
    if len(pairs) < 3 or not sd > 0:
        return np.array([np.nan, np.nan])
    a = cm[[i for i, _ in pairs]] - cm.mean()
    b = cm[[j for _, j in pairs]] - cm.mean()
    den = np.sqrt(np.sum(a ** 2) * np.sum(b ** 2))
    return np.array([float(np.log(sd)), float(np.sum(a * b) / den) if den > 0 else np.nan])


def envelope_text(stats_by_node, centres):
    """Protocol text rule (B1 lesson): per coordinate, 2.5 % quantile (method lower) of the node with the lowest centre
    and 97.5 % quantile (method higher) of the node with the highest centre; ties -> smaller node index."""
    keys = sorted(centres)
    lo, hi = [], []
    for i in range(len(next(iter(centres.values())))):
        k_lo = min(keys, key=lambda k: centres[k][i])
        k_hi = max(keys, key=lambda k: (centres[k][i], -k))
        lo.append(float(np.quantile(np.asarray(stats_by_node[k_lo])[:, i], 0.025, method="lower")))
        hi.append(float(np.quantile(np.asarray(stats_by_node[k_hi])[:, i], 0.975, method="higher")))
    return np.array(lo), np.array(hi)


def assign(st):
    """Nearest node in the space standardised by the central node's dispersion; inside the text envelope? (borders
    included)."""
    if not np.all(np.isfinite(st)):
        return CENTRAL, False
    c = S["centres"]
    dist = {k: float(np.sum(((st - c[k]) / S["scale"]) ** 2)) for k in sorted(c)}
    node = min(sorted(dist), key=lambda k: dist[k])
    inside = bool(np.all(np.isfinite(st)) and np.all(st >= S["lo"]) and np.all(st <= S["hi"]))
    return node, inside


# ----------------------------------------------------------------------------- tasks

PHASES = {"centre": 0, "cal": 1, "ver": 2, "phase_m13": 3, "phase_p13": 4, "flux_sel": 5, "t_error": 6,
          "noise_node0": 7, "noise_node8": 8}
STRESSES = ("phase_m13", "phase_p13", "flux_sel", "t_error", "noise_node0", "noise_node8")
GEN_NODE = {"noise_node0": 0, "noise_node8": 8}       # stress: true noise at a corner node (central design)
N_STRESS = 1024
FLUX_SEL_Q = 0.25                          # stress: future regions below the history's 25th flux percentile not selected


def build_design(stress=None):
    hist = read_history()
    if stress in (None, "flux_sel", "t_error", "noise_node0", "noise_node8"):
        fut = future_rows(hist)
    else:
        fut = future_rows(hist, shift=SHIFT + (13 if stress == "phase_m13" else -13))
    if stress == "flux_sel":
        fut = fut[fut.phi_mx >= np.quantile(hist.phi_mx, FLUX_SEL_Q)].reset_index(drop=True)
    return Design(hist, fut, t_error_seed=(DESIGN_SEED + 1 if stress == "t_error" else None))


def seed_of(phase, ti, r):
    if not (0 <= r < 4096 and 0 <= ti < 10):
        raise ValueError("seed index out of range")
    seed = SEED_BASE + 100_000 * PHASES[phase] + 10_000 * ti + r
    if not SEED_RESERVE[0] <= seed <= SEED_RESERVE[1]:
        raise ValueError("seed outside the registered reserve")
    return seed


def setup(selftest_design=None, stress=None):
    S.clear()
    if sha(A.GENERATOR) != A.GENERATOR_SHA:
        raise SystemExit("horizon refused: E-b generator differs from its receipt")
    S["gen"] = json.loads(A.GENERATOR.read_text())
    if selftest_design is None:
        S["d"] = build_design(stress)
    else:
        S["d"] = selftest_design
    S["a1"] = (1 / 0.9 - 1) / S["d"].t2_med
    S["gs"] = model_gs(S["d"])
    S["stress"] = stress
    return S


def precompute(nodes=None):
    nodes = range(len(NODES)) if nodes is None else nodes
    S["inc"] = {k: Incremental(S["d"], theta_of(k, S["gen"]), S["gs"]) for k in nodes}


def one_centre(task):
    node, r = task
    y = synthetic({"kind": "M1"}, node, seed_of("centre", node, r))
    return dict(phase="centre", node=node, r=r, stats=noise_stats(y).tolist())


def one_sim(task):
    phase, ti, r = task
    seed = seed_of(phase, ti, r)
    y = synthetic(TRUTHS[ti], GEN_NODE.get(phase, CENTRAL), seed)          # truths on the latent predictors
    st = noise_stats(y)
    node, inside = assign(st)
    out = dict(phase=phase, truth=ti, r=r, seed=seed, stats=st.tolist(), node=node, inside=inside)
    out.update(statistics(S["inc"][node].ll(y)))
    return out


def check_grid(grid):
    """Centres and envelope finite, scales strictly positive, all nine nodes present (else the run stops)."""
    c = grid["centres"]
    vals = [np.asarray(v, float) for v in c.values()]
    ok = (len(c) == len(NODES) and all(np.isfinite(v).all() for v in vals)
          and np.isfinite(grid["lo"]).all() and np.isfinite(grid["hi"]).all()
          and np.all(np.asarray(grid["scale"], float) > 0) and np.isfinite(grid["scale"]).all())
    if not ok:
        raise ValueError("noise grid not valid: non-finite centres or envelope, or non-positive scale")


def prepare(grid, stress=None):
    """In the parent, before the fork: the workers share the precomputed nodes (copy-on-write, read only)."""
    check_grid(grid)
    setup(stress=stress)
    S.update(centres={int(k): np.array(v) for k, v in grid["centres"].items()}, scale=np.array(grid["scale"]),
             lo=np.array(grid["lo"]), hi=np.array(grid["hi"]))
    precompute()


def leverage(d):
    """Per look: new regions and the spread of (1 yr x rate)^2 at equal T among them (residual sd on t2, OLS)."""
    out = []
    for k in range(1, len(d.cuts)):
        a, b = d.cuts[0], d.cuts[k]
        if b - a < 3:
            out.append(dict(n_new=int(b - a), resid_sd_r2=None))
            continue
        X = np.column_stack([np.ones(b - a), d.t2[a:b]])
        r2 = (YEAR_DAYS * d.r[a:b]) ** 2               # (1 year x rate)^2, the tau = 1 yr scale of the form-2 term
        res = r2 - X @ np.linalg.lstsq(X, r2, rcond=None)[0]
        out.append(dict(n_new=int(b - a), resid_sd_r2=float(np.std(res, ddof=2))))
    return out


# ----------------------------------------------------------------------------- thresholds, verification, power

def first_cross(lr, thr):
    """First look with LR > threshold (strict: a tie does not cross); 0 if none."""
    for k, (x, t) in enumerate(zip(lr, thr), start=1):
        if x > t:
            return k
    return 0


def calibrate(cal):
    """Common thresholds per look on the worst null: (1 + first crossings up to k) / (N + 1) <= CAL_FACTOR A_k for every
    null, N = 4095 calibration replicates (denominator 4096). The threshold is the (allowed + 1)-th largest statistic
    among the replicates not yet crossed; crossing needs LR > threshold (a tie does not cross). Replicates outside the
    envelope give no verdict (never cross)."""
    K = len(LOOK_YEARS)
    by = {ti: [x for x in cal if x["truth"] == ti] for ti in range(len(NULLS))}
    crossed = {ti: np.zeros(len(v), bool) for ti, v in by.items()}
    thr = []
    for k in range(1, K + 1):
        cand = []
        for ti, xs in by.items():
            n = len(xs)
            allowed = int(np.floor(CAL_FACTOR * spending(k) * (n + 1) - 1e-12)) - 1 - int(crossed[ti].sum())
            vals = np.array([x["LR21"][k - 1] if (x["inside"] and not crossed[ti][i]) else -np.inf
                             for i, x in enumerate(xs)])
            vals = np.sort(vals)[::-1]
            if allowed < 0:
                cand.append(np.inf)
            elif allowed >= len(vals) or not np.isfinite(vals[allowed]):
                cand.append(-np.inf)
            else:
                cand.append(float(vals[allowed]))     # crossing needs LR > this value: at most `allowed` new
        t = max(cand)
        t = t if np.isfinite(t) else (np.inf if t > 0 else -1e9)
        thr.append(float(t))
        for ti, xs in by.items():
            for i, x in enumerate(xs):
                if not crossed[ti][i] and x["inside"] and x["LR21"][k - 1] > t:
                    crossed[ti][i] = True
    return thr


def rates(rows, thr):
    K = len(LOOK_YEARS)
    n = len(rows)
    if n == 0:
        raise ValueError("empty verification cell")
    fc = np.array([first_cross(x["LR21"], thr) if x["inside"] else 0 for x in rows])
    cum = [int(np.sum((fc > 0) & (fc <= k))) for k in range(1, K + 1)]
    return dict(n=n, outside=int(sum(not x["inside"] for x in rows)), cumulative=[[c / n, *E.wilson(c, n)] for c in cum])


def descriptive_monitoring(power_d20):
    """Rule REV. 2 point 7: Wilson lower of the 8-year power at delta = 20 % below 0.80 -> descriptive monitoring."""
    return bool(power_d20["cumulative"][-1][1] < 0.80)


# ----------------------------------------------------------------------------- run

def write_jsonl(path, rows):
    with open(path, "a") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")


def read_jsonl(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines()] if Path(path).exists() else []


DESIGN_COLS = ["HARPNUM", "cr", "template_cr", "template_half", "x", "cycle", "family_id", "hemisphere", "phi_mx",
               "lat_mean_deg", "age_days", "T0", "R7"]


def design_table():
    hist = read_history()
    return future_rows(hist)[DESIGN_COLS]


def freeze(approval):
    """Receipt: SHA-256 of protocol, runner, imported local modules, generator, R1 rows and the future design; seeds."""
    if RECEIPT.exists():
        raise SystemExit("horizon freeze refused: receipt already exists")
    OUT.mkdir(parents=True, exist_ok=True)
    design_table().to_csv(DESIGN_CSV, index=False)
    files = FROZEN_FILES + [str(DESIGN_CSV)]
    rec = dict(stage="EQ8_PROSPECTIVE_HORIZON", approval=approval, sha256={f: sha(f) for f in files},
               seeds=dict(design=DESIGN_SEED, t_error=DESIGN_SEED + 1, grid_convergence=[SEED_BASE - 1000, SEED_BASE - 993],
                          replicates="38_100_000 + 100_000 phase + 10_000 truth + r, r < 4096",
                          reserve=list(SEED_RESERVE)),
               counts=dict(centre=N_CENTRE, cal=N_CAL, ver=N_VER, power=N_POW, stress=N_STRESS))
    RECEIPT.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


def verify_receipt():
    """Every frozen file unchanged and the regenerated design identical to the frozen one."""
    if not RECEIPT.exists():
        raise SystemExit("horizon run refused: no freeze receipt")
    rec = json.loads(RECEIPT.read_text())
    bad = [f for f, h in rec["sha256"].items() if sha(f) != h]
    if bad:
        raise SystemExit(f"horizon run refused: changed since the freeze: {bad}")
    if not design_table().reset_index(drop=True).equals(pd.read_csv(DESIGN_CSV)[DESIGN_COLS].reset_index(drop=True)):
        # value check with tolerance (CSV round trip of floats)
        a, b = design_table().reset_index(drop=True), pd.read_csv(DESIGN_CSV)[DESIGN_COLS]
        num = [c for c in DESIGN_COLS if c != "hemisphere"]
        if not (np.allclose(a[num].to_numpy(float), b[num].to_numpy(float), rtol=1e-12, atol=0)
                and (a.hemisphere.to_numpy() == b.hemisphere.to_numpy()).all()):
            raise SystemExit("horizon run refused: regenerated future design differs from the frozen one")


def run(procs, out=OUT, limit=None):
    if Path(out).resolve() == OUT.resolve():
        if limit is not None:
            raise SystemExit("horizon run refused: --limit is not allowed in the results folder")
        verify_receipt()
    out.mkdir(parents=True, exist_ok=True)
    rep = out / "REPLICATES_HORIZON.jsonl"
    done = {(x["phase"], x.get("truth", x.get("node")), x["r"]) for x in read_jsonl(rep)}
    n_centre = N_CENTRE if limit is None else min(N_CENTRE, limit)
    tasks = [(k, r) for k in range(len(NODES)) for r in range(n_centre) if ("centre", k, r) not in done]
    t0 = time.time()
    setup()
    with Pool(procs) as pool:
        for x in pool.imap_unordered(one_centre, tasks, chunksize=8):
            write_jsonl(rep, [x])
    rows = read_jsonl(rep)
    st = {k: [x["stats"] for x in rows if x["phase"] == "centre" and x["node"] == k] for k in range(len(NODES))}
    centres = {k: np.nanmedian(np.array(v), axis=0) for k, v in st.items()}
    scale = np.nanstd(np.array(st[CENTRAL]), axis=0, ddof=1)
    lo, hi = envelope_text(st, centres)
    grid = dict(centres={k: v.tolist() for k, v in centres.items()}, scale=scale.tolist(), lo=lo.tolist(), hi=hi.tolist())
    (out / "NOISE_GRID.json").write_text(json.dumps(grid, indent=1) + "\n")
    print(f"centres done {time.time() - t0:.0f} s", flush=True)
    n_cal, n_ver, n_pow = (N_CAL, N_VER, N_POW) if limit is None else (limit, limit, limit)
    tasks = [("cal", ti, r) for ti in range(len(NULLS)) for r in range(n_cal)]
    tasks += [("ver", ti, r) for ti in range(len(NULLS)) for r in range(n_ver)]
    tasks += [("ver", ti, r) for ti in range(len(NULLS), len(TRUTHS)) for r in range(n_pow)]
    tasks = [t for t in tasks if t not in done]
    n_st = N_STRESS if limit is None else limit
    stress_tasks = {st: [(st, ti, r) for ti in range(len(TRUTHS)) for r in range(n_st) if (st, ti, r) not in done]
                    for st in STRESSES}
    lev = {}
    for stress, tl in [(None, tasks)] + [(st, stress_tasks[st]) for st in STRESSES]:
        prepare(grid, stress)
        if stress is None and not (out / "GRID_CONVERGENCE.json").exists():
            gc = grid_convergence()
            (out / "GRID_CONVERGENCE.json").write_text(json.dumps(gc, indent=1) + "\n")
            print(f"grid convergence {gc}", flush=True)
        lev[stress or "central"] = leverage(S["d"])
        with Pool(procs) as pool:
            buf = []
            for i, x in enumerate(pool.imap_unordered(one_sim, tl, chunksize=8), start=1):
                buf.append(x)
                if len(buf) >= 500:
                    write_jsonl(rep, buf)
                    buf = []
                    print(f"{stress or 'central'} {i}/{len(tl)} {time.time() - t0:.0f} s", flush=True)
            write_jsonl(rep, buf)
    (out / "LEVERAGE.json").write_text(json.dumps(lev, indent=1) + "\n")
    return summarize(out, limit)


def integrity(rows, limit=None):
    """Every expected replicate present exactly once (else nothing is declared calibrated)."""
    n = lambda full: full if limit is None else min(full, limit)  # noqa: E731
    want = {("cal", ti): n(N_CAL) for ti in range(len(NULLS))}
    want.update({("ver", ti): n(N_VER) for ti in range(len(NULLS))})
    want.update({("ver", ti): n(N_POW) for ti in range(len(NULLS), len(TRUTHS))})
    want.update({(st, ti): n(N_STRESS) for st in STRESSES for ti in range(len(TRUTHS))})
    want.update({("centre", k): n(N_CENTRE) for k in range(len(NODES))})
    seen = {}
    for x in rows:
        key = ("centre", x["node"]) if x["phase"] == "centre" else (x["phase"], x["truth"])
        seen.setdefault(key, []).append(x["r"])
    bad = []
    for key, m in want.items():
        rs = seen.get(key, [])
        if sorted(rs) != list(range(m)):
            bad.append(f"{key}: {len(rs)} rows, {len(set(rs))} distinct, expected 0..{m - 1}")
    bad += [f"unexpected {k}" for k in seen if k not in want]
    return bad


def summarize(out=OUT, limit=None):
    """Integrity first: with a missing or duplicated replicate (centres included) nothing is computed or declared.
    'calibrated' and the monitoring rule exist only for the full run (limit None); the monitoring rule is read only
    when the O1 calibration has passed (Codex R2)."""
    rows = read_jsonl(out / "REPLICATES_HORIZON.jsonl")
    problems = integrity(rows, limit)
    grid_file = out / "GRID_CONVERGENCE.json"
    gc = json.loads(grid_file.read_text()) if grid_file.exists() else None
    res = dict(full_run=limit is None, integrity_problems=problems, grid_convergence=gc,
               spending=[spending(k) for k in range(1, len(LOOK_YEARS) + 1)], look_years=list(LOOK_YEARS))
    if problems:
        res.update(calibrated=False, descriptive_monitoring=None, note="replicates missing or duplicated: no rates")
        (out / "SUMMARY_HORIZON.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
        return res
    cal = [x for x in rows if x["phase"] == "cal"]
    ver = [x for x in rows if x["phase"] == "ver"]
    thr = calibrate(cal)
    res.update(thresholds_log10_LR21=thr, nulls={}, power={})
    for ti, t in enumerate(NULLS):
        r = rates([x for x in ver if x["truth"] == ti], thr)
        r["ok"] = bool(r["cumulative"][-1][2] <= ALPHA1)
        res["nulls"][json.dumps(t)] = r
    for ti, t in enumerate(DYNAMIC, start=len(NULLS)):
        res["power"][f"delta {t['delta']}"] = rates([x for x in ver if x["truth"] == ti], thr)
    res["calibrated"] = bool(limit is None and all(v["ok"] for v in res["nulls"].values())
                             and gc is not None and gc["ok"] is True)
    d20 = res["power"].get("delta 0.2")
    res["descriptive_monitoring"] = descriptive_monitoring(d20) if (res["calibrated"] and d20) else None
    res["nodes_used"] = {str(k): int(sum(x["node"] == k for x in ver)) for k in range(len(NODES))}
    res["stress"] = {}
    for st in STRESSES:
        xs = [x for x in rows if x["phase"] == st]
        if xs:
            res["stress"][st] = {json.dumps(t): rates([x for x in xs if x["truth"] == ti], thr) for ti, t in enumerate(TRUTHS)}
            res["stress"][st]["not_robust_nulls"] = [json.dumps(t) for ti, t in enumerate(NULLS)
                                                     if res["stress"][st][json.dumps(t)]["cumulative"][-1][2] > ALPHA1]
    fin = [x for x in ver if x["truth"] >= len(NULLS)]
    res["tau_q50_final_median_years"] = {f"delta {t['delta']}": float(np.median([x["tau_q"][1] for x in fin
                                         if x["truth"] == ti])) for ti, t in enumerate(DYNAMIC, start=len(NULLS))} if fin else {}
    (out / "SUMMARY_HORIZON.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    return res


# ----------------------------------------------------------------------------- selftest

def direct_ll(y, d, theta, g, n):
    """A's restricted likelihood on the first n rows (direct Gaussian algebra)."""
    Sg = d.cov(theta)[:n, :n]
    L = np.linalg.cholesky(Sg)
    Z = d.C[:n] * g[:n, None]
    Ly = solve_triangular(L, y[:n], lower=True)
    LZ = solve_triangular(L, Z, lower=True)
    M = LZ.T @ LZ
    b = LZ.T @ Ly
    quad = Ly @ Ly - b @ np.linalg.solve(M, b)
    return -0.5 * (quad + np.linalg.slogdet(M)[1] + 2 * np.sum(np.log(np.diag(L))) + (n - d.p) * A.LN2PI)


def small_design():
    hist = read_history()
    fut = future_rows(hist)
    h = hist[hist.cr.isin(range(2130, 2142)) | hist.cr.isin(range(2240, 2252))]     # both cycles: every column identified
    f = fut[fut.cr <= 2400]
    f = f.groupby("look", group_keys=False).head(12) if "look" in f else f.groupby(
        f.cr.map(lambda c: cr_start(c).year), group_keys=False).head(12)
    return Design(h.reset_index(drop=True), f.reset_index(drop=True))


def selftest():
    ok = []

    def check(name, cond):
        ok.append(bool(cond))
        print(("PASS " if cond else "FAIL ") + name, flush=True)

    # 1. B1 envelope lesson: text rule vs all-node extremes
    st = {0: [[1.0], [2.0], [2.0], [3.0]], 1: [[-5.0], [4.0], [4.0], [11.0]], 2: [[5.0], [6.0], [6.0], [7.0]]}
    cen = {k: np.median(np.array(v), axis=0) for k, v in st.items()}
    lo, hi = envelope_text(st, cen)
    union = (min(np.quantile(np.array(v)[:, 0], 0.025, method="lower") for v in st.values()),
             max(np.quantile(np.array(v)[:, 0], 0.975, method="higher") for v in st.values()))
    check("envelope text rule [1, 7] vs union [-5, 11]", lo[0] == 1 and hi[0] == 7 and union == (-5, 11))
    S.update(centres={0: np.array([2.0, 0.0]), 1: np.array([4.0, 0.0])}, scale=np.array([1.0, 1.0]),
             lo=np.array([1.0, -1.0]), hi=np.array([7.0, 1.0]))
    check("envelope borders included, 0 and 8 outside", assign(np.array([1.0, 0]))[1] and assign(np.array([7.0, 0]))[1]
          and not assign(np.array([0.0, 0]))[1] and not assign(np.array([8.0, 0]))[1])
    check("tie between equidistant nodes -> smaller index", assign(np.array([3.0, 0]))[0] == 0)
    cen_tie = {0: np.array([2.0]), 1: np.array([2.0])}
    st_tie = {0: [[1.0], [3.0]], 1: [[0.0], [4.0]]}
    lo_t, hi_t = envelope_text(st_tie, cen_tie)
    check("tie of centres -> smaller node index for both ends", lo_t[0] == 1.0 and hi_t[0] == 3.0)
    # 2. first crossing, tie at the threshold, late map
    check("first crossing strict (tie does not cross)", first_cross([0.0, 1.0, 2.0], [1.0, 1.0, 1.0]) == 3
          and first_cross([1.5, 0, 0], [1.0, 1.0, 1.0]) == 1 and first_cross([0, 0, 0], [1, 1, 1]) == 0)
    k_nom = look_of(2330)
    k_late = look_of(2330, map_ready=cr_start(2400))
    check("late map defers the region to a later look", k_nom == 1 and k_late is not None and k_late > k_nom)
    # 3. evidence algebra: constant likelihood -> ratio 1, prior of tau recovered
    llc = np.zeros(1 + (len(CG) - 1) * (1 + len(TG)))
    ev, l2 = evid(llc)
    q = tau_quantiles(l2)
    lo_t, hi_t = np.log10(TAU_PRIOR[0]), np.log10(TAU_PRIOR[1])
    prior_q = [10 ** (lo_t + p * (hi_t - lo_t)) for p in (0.05, 0.5, 0.95)]
    check("constant likelihood: log BF21 = log BF10 = 0", abs(ev["M2"] - ev["M1"]) < 1e-12 and abs(ev["M1"] - ev["M0"]) < 1e-12)
    check("constant likelihood: tau prior quantiles recovered", np.allclose(q, prior_q, rtol=1e-9))
    # 4. design, composition, b = 0
    setup(selftest_design=small_design())
    d = S["d"]
    hist = read_history()
    lv = E.Level("R1", hist, None)
    check("history composition equals the frozen runner's", np.array_equal(composition(hist), lv.C))
    c = 0.2
    check("b = 0 (tau = 0): M2 denominator equals M1", np.array_equal(g_of(d, A.a_of_c(c, d.t2_med), 0.0),
                                                                     g_of(d, A.a_of_c(c, d.t2_med))))
    # 5. fast incremental likelihood = direct Gaussian, with family, AR(1) across history and future, cycle-26 offset
    theta = theta_of(CENTRAL, S["gen"]) * np.array([1, 1, 1, 1, 1, 1])
    check("small design has families shared, cycle-26 rows and several looks",
          d.c26.any() and len(set(d.cuts)) > 3 and (d.F.sum() > len(d.F)))
    y = synthetic({"kind": "M2", "delta": 0.2}, CENTRAL, 12345)
    inc = Incremental(d, theta, S["gs"])
    ll = inc.ll(y)
    worst = 0.0
    for j in (0, 3, len(d.cuts) - 1):
        for gi in (0, 5, len(S["gs"]) - 1):
            worst = max(worst, abs(ll[j, gi] - direct_ll(y, d, theta, S["gs"][gi], d.cuts[j])))
    check(f"incremental = direct Gaussian (max diff {worst:.2e})", worst < 1e-8)
    # 6. strong M2 with reduced noise -> LR21 grows; a = 0 or b = 0 truths keep the tau interval on the prior's edge
    theta_small = theta * np.array([0.25, 1, 0.0625, 1, 0.0625, 0.0625])
    inc_s = Incremental(d, theta_small, S["gs"])
    gen = S["gen"]
    rng = np.random.default_rng(7)
    D = truth_D({"kind": "M2", "delta": 0.3})
    lrs = []
    for _ in range(20):
        L = np.linalg.cholesky(d.cov(theta_small))
        y = EB.mean_signal(d.gen_rows, gen) / D + L @ rng.standard_normal(len(D))
        lrs.append(statistics(inc_s.ll(y))["LR21"][-1])
    check(f"strong M2, noise x0.25: median final log10 LR21 > 0 ({np.median(lrs):.2f})", np.median(lrs) > 0)
    # 7. monitoring rule
    check("Wilson lower < 0.80 -> descriptive monitoring",
          descriptive_monitoring({"cumulative": [[0.75, 0.70, 0.80]]}) and not descriptive_monitoring({"cumulative": [[0.9, 0.85, 0.94]]}))
    # 8. calibration respects the spending on a toy set
    toy = [dict(truth=ti, inside=True, LR21=list(np.random.default_rng(100 * ti + r).standard_normal(8)))
           for ti in range(len(NULLS)) for r in range(4095)]
    thr = calibrate(toy)
    cum_ok = True
    for ti in range(len(NULLS)):
        fc = np.array([first_cross(x["LR21"], thr) for x in toy if x["truth"] == ti])
        for k in range(1, 9):
            cum_ok &= (1 + np.sum((fc > 0) & (fc <= k))) / 4096 <= CAL_FACTOR * spending(k) + 1e-12
    check("calibration: (1 + first crossings)/N <= 0.8 A_k at every look and null", cum_ok)
    # 9. AR(1) of interleaved N/S cells uses every pair exactly one CR apart in the same hemisphere
    codes = np.array([2 * c + h for c in range(100, 140) for h in (0, 1)])
    rng = np.random.default_rng(3)
    zN, zS = EB.ar1_unit(rng.standard_normal((2, 40)), 0.6)
    cm = np.array([v for pair in zip(zN, zS) for v in pair])
    st = cell_stats(codes, cm)
    a, b = np.concatenate([zN[:-1], zS[:-1]]) - cm.mean(), np.concatenate([zN[1:], zS[1:]]) - cm.mean()
    ref_ar = np.sum(a * b) / np.sqrt(np.sum(a ** 2) * np.sum(b ** 2))
    check("interleaved N/S: AR(1) over all 78 pairs", abs(st[1] - ref_ar) < 1e-12)
    check("too few pairs or zero spread -> NaN -> outside", np.isnan(cell_stats(codes[:4], cm[:4])).all()
          and np.isnan(cell_stats(codes, np.ones(len(codes)))).all() and not assign(np.array([np.nan, 0.0]))[1])
    # 10. calibration with ties and rows outside the envelope
    toy = [dict(truth=ti, inside=(r % 7 != 0), LR21=[float(np.round(v, 1)) for v in
                                                      np.random.default_rng(1000 * ti + r).standard_normal(8)])
           for ti in range(len(NULLS)) for r in range(4095)]
    thr = calibrate(toy)
    cum_ok = True
    for ti in range(len(NULLS)):
        fc = np.array([first_cross(x["LR21"], thr) if x["inside"] else 0 for x in toy if x["truth"] == ti])
        for k in range(1, 9):
            cum_ok &= (1 + np.sum((fc > 0) & (fc <= k))) / 4096 <= CAL_FACTOR * spending(k) + 1e-12
    check("calibration with ties (rounded statistics) and outside rows respects the spending", cum_ok)
    # 11. late maps reorder the rows by actual look (leading blocks preserved)
    hist = read_history()
    fut = future_rows(hist)
    fut = fut[fut.cr <= 2345].copy()
    fut["map_ready"] = [cr_start(2400) if i == 0 else None for i in range(len(fut))]
    dl = Design(hist[hist.cr.isin(range(2130, 2142)) | hist.cr.isin(range(2240, 2252))].reset_index(drop=True), fut)
    looks = dl.rows.look.to_numpy()[dl.n_hist:]
    check("late map: row moved to a later look, rows ordered by look", looks[-1] > 1 and np.all(np.diff(looks) >= 0))
    # 12. Codex R2: integrity before anything, full run only, non-finite grid check, invalid noise grid
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        rows = [dict(phase="centre", node=k, r=r, stats=[0.0, 0.0]) for k in range(len(NODES)) for r in range(2)]
        rows += [dict(phase=ph, truth=ti, r=r, inside=True, node=CENTRAL, LR21=[0.0] * 8, LR10=[0.0] * 8, tau_q=[1, 1, 1])
                 for ph, tis in (("cal", range(len(NULLS))), ("ver", range(len(TRUTHS)))) for ti in tis for r in range(2)]
        rows += [dict(phase=st, truth=ti, r=r, inside=True, node=CENTRAL, LR21=[0.0] * 8, LR10=[0.0] * 8, tau_q=[1, 1, 1])
                 for st in STRESSES for ti in range(len(TRUTHS)) for r in range(2)]
        (tmp / "GRID_CONVERGENCE.json").write_text(json.dumps(dict(ok=True)))
        write_jsonl(tmp / "REPLICATES_HORIZON.jsonl", [x for x in rows if not (x["phase"] == "ver" and x["truth"] == 7)])
        r1 = summarize(tmp, limit=2)
        check("missing verification cell: no crash, not calibrated, problem listed",
              r1["calibrated"] is False and any("('ver', 7)" in p for p in r1["integrity_problems"]))
        (tmp / "REPLICATES_HORIZON.jsonl").unlink()
        write_jsonl(tmp / "REPLICATES_HORIZON.jsonl", [x for x in rows if not (x["phase"] == "centre" and x["node"] == 3)])
        check("missing centre replicates are an integrity problem", summarize(tmp, limit=2)["integrity_problems"] != [])
        (tmp / "REPLICATES_HORIZON.jsonl").unlink()
        write_jsonl(tmp / "REPLICATES_HORIZON.jsonl", rows)
        r3 = summarize(tmp, limit=2)
        check("complete reduced run (limit): never 'calibrated', no monitoring decision",
              r3["integrity_problems"] == [] and r3["calibrated"] is False and r3["descriptive_monitoring"] is None)
    check("grid check fails on non-finite values", grid_verdict([([np.nan] * 8, [np.nan] * 8)])[1] is False
          and grid_verdict([([0.0] * 8, [0.01] * 8)])[1] is True and grid_verdict([([0.0] * 8, [0.1] * 8)])[1] is False)
    bad = dict(centres={k: [0.0, 0.0] for k in range(len(NODES))}, scale=[0.0, 1.0], lo=[0, 0], hi=[1, 1])
    try:
        check_grid(bad)
        raised = False
    except ValueError:
        raised = True
    bad2 = dict(bad, scale=[1.0, 1.0], centres={**bad["centres"], 4: [np.nan, 0.0]})
    try:
        check_grid(bad2)
        raised2 = False
    except ValueError:
        raised2 = True
    check("invalid noise grid (zero scale, NaN centre) stops the run", raised and raised2)
    # 13. seeds: inside the registered reserve, all distinct
    seeds = [seed_of("centre", k, r) for k in range(len(NODES)) for r in range(N_CENTRE)]
    seeds += [seed_of(ph, ti, r) for ph, tis, n in (("cal", range(len(NULLS)), N_CAL), ("ver", range(len(NULLS)), N_VER),
                                                      ("ver", range(len(NULLS), len(TRUTHS)), N_POW))
              for ti in tis for r in range(n)]
    seeds += [seed_of(st, ti, r) for st in STRESSES for ti in range(len(TRUTHS)) for r in range(N_STRESS)]
    seeds += [SEED_BASE - 1000 + r for r in range(8)] + [DESIGN_SEED, DESIGN_SEED + 1]
    check(f"{len(seeds)} seeds distinct and inside {SEED_RESERVE}", len(set(seeds)) == len(seeds)
          and min(seeds) >= SEED_RESERVE[0] and max(seeds) <= SEED_RESERVE[1])
    try:
        seed_of("cal", 0, 4095)
        seed_of("cal", 0, 4096)
        r_ok = False
    except ValueError:
        r_ok = seed_of("cal", 0, 4095) == SEED_BASE + 100_000 + 4095
    check("seed index r: 4095 accepted, 4096 refused", r_ok)
    print(f"{sum(ok)}/{len(ok)} passed")
    return all(ok)


def timing(procs):
    t0 = time.time()
    setup()
    d = S["d"]
    print(f"design: history {d.n_hist}, future {len(d.cr) - d.n_hist}, cuts {d.cuts}, G {len(S['gs'])}", flush=True)
    t1 = time.time()
    precompute([CENTRAL])
    t2 = time.time()
    print(f"setup {t1 - t0:.1f} s, one node precompute {t2 - t1:.1f} s, LZ {S['inc'][CENTRAL].LZ.nbytes / 1e6:.0f} MB",
          flush=True)
    S.update(centres={CENTRAL: np.array([0.0, 0.0])}, scale=np.array([1.0, 1.0]), lo=np.array([-9.0, -9.0]),
             hi=np.array([9.0, 9.0]))
    t3 = time.time()
    for r in range(64):
        one_sim(("ver", 7, r))
    t4 = time.time()
    print(f"64 full trajectories on one core: {t4 - t3:.1f} s ({(t4 - t3) / 64 * 1000:.0f} ms each)", flush=True)
    n_tasks = len(NULLS) * (N_CAL + N_VER) + len(DYNAMIC) * N_POW
    n_tasks += len(STRESSES) * len(TRUTHS) * N_STRESS
    print(f"tasks {n_tasks}: about {n_tasks * (t4 - t3) / 64 / procs / 60:.1f} min on {procs} processes "
          f"+ 9 node precomputations in the parent per design ({9 * (t2 - t1) / 60:.1f} min x 5 designs)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "timing", "run", "summary", "freeze"])
    ap.add_argument("--approval")
    ap.add_argument("--procs", type=int, default=14)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(0 if selftest() else 1)
    if a.cmd == "freeze":
        if not a.approval:
            raise SystemExit("freeze needs --approval")
        freeze(a.approval)
    elif a.cmd == "timing":
        timing(a.procs)
    elif a.cmd == "run":
        print(json.dumps(run(a.procs, a.out, a.limit), indent=1, default=float)[:4000])
    else:
        print(json.dumps(summarize(a.out, a.limit), indent=1, default=float)[:4000])


if __name__ == "__main__":
    main()
