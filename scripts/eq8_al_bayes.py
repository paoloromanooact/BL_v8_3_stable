#!/usr/bin/env python3
"""Equation (8), A-L (note section 3, Eq. 8 in its two forms and tau; section 7.5, test 5, first form of Eq. 23): calibrated
Bayesian and likelihood comparison of M0 (no quenching), M1 (form 1, Eq. 1) and M2 (form 2, Eq. 2) on the secular polar yield
of C long (1907-2016, cycles 14-24, N and S). Rules: docs/PROTOCOL_EQ8_AL.md (draft: docs/PROTOCOL_EQ8_AL_DRAFT.md).

Mean: YP_i = alpha_{c,h} (1 + a Tref^2) E_i(a, tau), E_i = sum_k A_k eps_k / sum_k A_k, eps_k = 1 / (1 + a (T_k^2 + tau^2 Tdot_k^2))
(secondary 3 of C long with alpha the quasi-static yield at Tref). Noise: Sigma = Sigma_f + U(kappa) Omega U(kappa)' + sigma_s^2 K
(G2 observation errors propagated to the yields, the six scale factors as an integrated Gaussian random effect, an unknown solar
term per epoch). alpha ~ N(0, 0.3^2) iid (integrated), sigma_s log-uniform on [0.025, 2.5] (41 nodes), c ~ U(0, 0.5), tau
log-uniform 0.1-5 yr. kappa (hence U) is re-estimated from every analysed response (correction (ii) of section 16).

No SSN, no SIGNED_CR_FINAL: an audit hook installed before any project import stops the run if such a file is opened. The MWO
repository is read only. The observed yield is read only by `run`.

Run from the BL repository root.
  selftest | design | timing | freeze --approval TEXT | run [--procs N] | run --dry-synthetic --out /tmp/DIR [--limit N]
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys  # noqa: E402

FORBIDDEN_OPENED = []


def _forbidden(path):
    s = os.fsdecode(path) if isinstance(path, (bytes, os.PathLike)) else path
    if not isinstance(s, str):
        return False
    parts = [p for p in s.replace("\\", "/").split("/") if p]
    base = parts[-1] if parts else ""
    low = [p.lower() for p in parts if p != "MWO-HMI-MDI-Polar-Flux-Signed-Sunspots"]
    return (any("silso" in p or "ssn" in p for p in low) or "signed" in base.lower() or base.upper().startswith("SN_"))


def _audit(event, args):
    if event == "open" and args and _forbidden(args[0]):
        FORBIDDEN_OPENED.append(os.fsdecode(args[0]) if not isinstance(args[0], str) else args[0])
        raise SystemExit(f"A-L refused: forbidden input opened ({args[0]}): no SSN, SILSO or SIGNED file may be read")


sys.addaudithook(_audit)                                     # before every project import (protocol section 0)

import argparse  # noqa: E402
import fcntl  # noqa: E402
import gc  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import minimize_scalar  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_c_long as CL  # noqa: E402  (cells, yields, G2, Forms, multipliers)
import eq8_a_bayes as A  # noqa: E402  (logsumexp_trapz, a_of_c)

C5, H = CL.C5, CL.H

PROTOCOL = Path("docs/PROTOCOL_EQ8_AL.md")
OUT = Path("results/EQ8_AL")
CELLS_REF = Path("results/EQ8_C_LONG/CELLS_C_LONG.csv")
CLONG_JSON = Path("results/EQ8_C_LONG/C_LONG.json")
S5_DIR = Path("results/EQ8_SSN/S5_LONG")
AT_DIR = Path("results/EQ8_AT")
AT_LOG = Path("reviews/AUTONOMA_20261224_AT/at_corsa.log")
YEAR = 365.25
LN2PI = np.log(2 * np.pi)
N_CELLS, N_GROUPS = 127, 22
EXPECTED_REF = (2.53056, 1.30851, 2.21341)          # Tref, q1, q3 (protocol section 1), checked to 5e-6
C_N = (0.05, 0.10, 0.25, 0.45)                       # nuisance values of c in the truth lattice
C_MAIN = 0.10
DELTA0 = (0.10, 0.20, 0.30, 0.50)
TAU_FIXED = (0.05, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0)
TAU_LIM = (0.05, 10.0)
PRIORS_C = {"primary": 0.5, "narrow": 0.3, "wide": 0.8}
PRIORS_TAU = {"primary": (0.1, 5.0), "short": (0.1, 2.0), "long": (0.5, 10.0), "wide": (0.05, 10.0), "1-5": (1.0, 5.0),
              "1-10": (1.0, 10.0)}
AT_PRIORS = ("primary", "short", "long", "wide")     # identifiability rule (A-T section 5)
SIG_LO, SIG_HI = 0.025, 2.5
N_SIG, N_SIG_FINE = 41, 81
ALPHA_SD = 0.30
ALPHA_SENS = {"N(0.10, 0.10^2)": (0.10, 0.10), "N(0, 1^2)": (0.0, 1.0)}
N_REP, N_MIX = 1000, 3000
SEED_BASE, DRY_BASE, DRY_RESPONSE_SEED = 45_600_000, 92_600_000, 92_890_000
SEED_RANGE = (45_600_000, 45_899_999)
STRONG, FP_MAX, POWER_MIN = 1.0, 62, 0.80
WIDTH_RATIO, MED_TOL, DLL_AB = 0.5, 0.15, 3.0
JOINT_MIN, COV_NMIN, COV_LO, COV_HI = 0.80, 50, 0.80, 0.90
LAMBDA_ZERO = 1e-9
PUB_RANGE = (0.5, 5.0)
TOL_BF, TOL_LAM = 0.01, 0.02
CHECK_FIRST, CHECK_MAX = 20, 200
CHUNK = 8                                            # sigma nodes per block in the fast likelihood
TAU_D_DAYS = 10 * YEAR

S = {}                                               # global state (built in the parent, shared by fork)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dumps(obj, **kw):
    return json.dumps(obj, allow_nan=False, default=_js, ensure_ascii=False, **kw)


def _js(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, (np.bool_,)):
        return bool(v)
    return str(v)


def write_atomic(path, text):
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def wilson(k, n):
    return tuple(float(v) for v in C5.wilson(k, n)) if n > 0 else (None, None)


# ============================================================================ references, grids, truths

def c_of_a(a, tref2):
    return a * tref2 / (1 + a * tref2)


def delta_of(c, tau, ref):
    """Dynamic drop at Tref between the quartiles q1, q3 of |Tdot| (protocol section 2; c, tau arrays)."""
    tr2, q1, q3 = ref["Tref"] ** 2, ref["q1"], ref["q3"]
    a = np.where(np.asarray(c) > 0, np.asarray(c, float) / ((1 - np.asarray(c, float)) * tr2), 0.0)
    x = a * np.asarray(tau, float) ** 2
    return x * (q3 ** 2 - q1 ** 2) / (1 + a * tr2 + x * q3 ** 2)


def tau_of(c, delta, ref):
    """tau^2 = delta Tref^2 / (c [(q3^2 - q1^2) - delta q3^2]); None if not admissible."""
    den = c * ((ref["q3"] ** 2 - ref["q1"] ** 2) - delta * ref["q3"] ** 2)
    if c <= 0 or den <= 0:
        return None
    return float(np.sqrt(delta * ref["Tref"] ** 2 / den))


def make_grids(ref):
    t20, t30 = tau_of(C_MAIN, 0.20, ref), tau_of(C_MAIN, 0.30, ref)
    c_grid = np.unique(np.round(np.concatenate([np.arange(0.0, 0.8001, 0.02), C_N]), 10))
    reg = np.linspace(np.log10(TAU_LIM[0]), np.log10(TAU_LIM[1]), 31)
    ends = [v for t in PRIORS_TAU.values() for v in t]
    lt = np.concatenate([reg, np.log10(list(TAU_FIXED) + ends + [t20, t30])])   # frontier tau: extended grid only
    lt = np.unique(np.round(lt, 12))
    tau_inv = [0.0] + sorted(set(TAU_FIXED) | {t20, t30})
    return dict(c=c_grid, logtau=lt, tau20=t20, tau30=t30, tau_inv=tau_inv)


def truth_list(ref, gr):
    """Ordered truths (protocol section 5): M0; M1 with c in C_N; O3 nodes (c, then tau ascending); O2 frontiers not
    coinciding with an O3 node (delta0, then c ascending)."""
    T = [dict(name="M0", kind="M0", c=0.0, tau=0.0)]
    T += [dict(name=f"M1_c{c:g}", kind="M1", c=c, tau=0.0) for c in C_N]
    nodes = [t for t in gr["tau_inv"] if t > 0]
    for c in C_N:
        for tau in nodes:
            T.append(dict(name=f"M2_c{c:g}_t{tau:.6g}", kind="M2", c=c, tau=float(tau), o3_node=True))
    for d in DELTA0:
        for c in C_N:
            tau = tau_of(c, d, ref)
            if tau is None or not (TAU_LIM[0] <= tau <= TAU_LIM[1]):
                continue
            if any(abs(tau - n) <= 1e-9 for n in nodes):
                continue
            T.append(dict(name=f"M2_c{c:g}_d{d:g}", kind="M2", c=c, tau=float(tau), o3_node=False))
    for t in T:
        t["delta"] = float(delta_of(t["c"], t["tau"], ref)) if t["kind"] == "M2" else 0.0
    return T


def scenario_sets(T, gr):
    idx = {t["name"]: i for i, t in enumerate(T)}

    def m2(c, tau):
        return [i for i, t in enumerate(T) if t["kind"] == "M2" and abs(t["c"] - c) < 1e-12 and abs(t["tau"] - tau) < 1e-9][0]
    o3 = [m2(C_MAIN, gr["tau20"]), m2(C_MAIN, gr["tau30"]), m2(C_MAIN, 1.0)]
    m1 = [idx[f"M1_c{c:g}"] for c in C_N]
    return dict(o3=o3, o2_extra=[idx["M2_c0.1_d0.1"], idx["M2_c0.1_d0.5"]], m1_main=idx["M1_c0.1"], m0=0, m1=m1,
                null21=[0] + m1, check=[0, idx["M1_c0.1"]] + o3, d2=[0] + m1 + o3, era=[0] + m1 + [o3[0]],
                delta20=o3[0], delta30=o3[1])


def seed_of(kind, a, b, k, r, dry=False):
    base = DRY_BASE if dry else SEED_BASE
    if kind == "truth":                               # a = truth index t, b = generator, k = 0 cal / 1 ver
        return base + 4000 * a + 2000 * b + 1000 * k + r
    if kind == "mix":                                 # a = 0 model form, 1 G1, 2 G2
        return base + 240_000 + 3000 * a + r
    if kind == "taud":                                # a = 0 M0, 1 M1
        return base + 249_000 + 1000 * a + r
    raise ValueError(kind)


# ============================================================================ data, design, noise

def cells_and_data(with_values=False):
    frame, mins, knots, fac_meta, comp = CL.setup(with_values=with_values)
    df, counts, med = CL.build_cells(frame, mins, CL.Polar(knots, comp, with_values=with_values))
    return frame, mins, knots, fac_meta, comp, df


def check_cells(df):
    ref = pd.read_csv(CELLS_REF, usecols=["hemisphere", "y", "cycle", "Abar", "T", "abs_rate", "era", "instrument"])
    if len(ref) != len(df) or len(df) != N_CELLS:
        raise SystemExit(f"A-L refused: {len(df)} cells, expected {N_CELLS} as CELLS_C_LONG.csv ({len(ref)})")
    for col in ("hemisphere", "y", "cycle", "era", "instrument"):
        if not (ref[col].astype(str).to_numpy() == df[col].astype(str).to_numpy()).all():
            raise SystemExit(f"A-L refused: column {col} differs from CELLS_C_LONG.csv")
    for col in ("Abar", "T", "abs_rate"):
        if not np.allclose(ref[col].to_numpy(), df[col].to_numpy(), rtol=1e-12, atol=0):
            raise SystemExit(f"A-L refused: column {col} differs from CELLS_C_LONG.csv")


def references(df):
    Tref = float(np.median(np.abs(df["T"].to_numpy())))
    q1, q3 = np.quantile(np.abs(df.abs_rate.to_numpy()) * YEAR, [0.25, 0.75])
    return dict(Tref=Tref, q1=float(q1), q3=float(q3))


def g_vectors(F, ref, nodes):
    """g = (1 + a Tref^2) E(a, tau) for each (c, tau) node; also (a, b) nodes when given as ('ab', a, b)."""
    tr2 = ref["Tref"] ** 2
    out = np.empty((len(nodes), F.A.shape[0]))
    for k, nd in enumerate(nodes):
        if nd[0] == "ab":
            _, a, b = nd
            eps = 1.0 / (1.0 + a * F.T2 + b * F.Td2)
        else:
            c, tau = nd
            a = c / ((1 - c) * tr2) if c > 0 else 0.0
            eps = 1.0 / (1.0 + a * (F.T2 + tau ** 2 * F.Td2))
        out[k] = (1 + a * tr2) * (F.A * eps).sum(-1) / F.Asum
    return out


def node_table(gr, ref):
    """Extended grid (protocol section 4): node 0 = M0; M1 nodes (c > 0, tau = 0); product nodes (c > 0 x tau grid);
    exact frontier nodes (c > 0 of the search grid x delta0) not already product nodes."""
    taus = 10 ** gr["logtau"]
    cpos = gr["c"][gr["c"] > 0]
    nodes, kind = [(0.0, 0.0)], ["M0"]
    nodes += [(c, 0.0) for c in cpos]
    kind += ["M1"] * len(cpos)
    nodes += [(c, t) for c in cpos for t in taus]
    kind += ["M2"] * (len(cpos) * len(taus))
    nprod = len(nodes)
    for c in cpos:
        for d in DELTA0:
            t = tau_of(c, d, ref)
            if t is None or not (TAU_LIM[0] - 1e-12 <= t <= TAU_LIM[1] + 1e-12):
                continue
            if np.min(np.abs(taus - t)) <= 1e-12 * t:
                continue
            nodes.append((c, t))
            kind.append("M2x")
    c = np.array([n[0] for n in nodes])
    tau = np.array([n[1] for n in nodes])
    dl = np.where(np.array(kind) == "M2", 0.0, 0.0)
    m2 = np.isin(kind, ["M2", "M2x"])
    dl[m2] = delta_of(c[m2], tau[m2], ref)
    return dict(nodes=nodes, kind=np.array(kind), c=c, tau=tau, delta=dl, nprod=nprod, ncpos=len(cpos), ntau=len(taus))


def ab_axes(gr, ref):
    """(a, b) grid of step A's ab_axes in years: a from c = 0, 0.02, ..., 0.80; b = 0 and 40 log-spaced values."""
    tr2 = ref["Tref"] ** 2
    creg = np.round(np.arange(0.0, 0.8001, 0.02), 10)
    a = np.array([A.a_of_c(c, tr2) for c in creg])
    amin, amax = a[1], a[-1]
    b = np.concatenate([[0.0], np.logspace(np.log10(amin * TAU_LIM[0] ** 2), np.log10(amax * TAU_LIM[1] ** 2), 40)])
    return a, b


class G2Basis:
    """G2 machinery of C long for one lag: unit-kappa yield basis (kappa map), observation-error columns U_c per kappa column,
    Sigma_f and K on the epochs of the lag."""

    def __init__(self, g, df, w, lag, groups_unc, fac_meta):
        self.lag = lag
        cols = g.cols
        X, Uc = [], []
        for col in cols:
            kap = {c: (1.0 if c == col else 0.0) for c in cols}
            P = g.trajectories(kap)
            base = g.yields(g.epoch_values(P))[lag]
            X.append(base)
            u = [g.yields(g.epoch_values(P, None, 2.0))[lag] - base]
            for grp in groups_unc:
                u.append(g.yields(g.epoch_values(P, {grp: 2.0}, 1.0))[lag] - base)
            Uc.append(np.column_stack(u))
        X = np.column_stack(X)
        if not CL.full_rank(X, w):
            raise SystemExit("A-L stopped: kappa design not of full rank")
        self.M, self.keep = C5.wls_map(X, w)
        self.X = X
        self.Uc = np.array(Uc)[self.keep]                              # (ncol_kept, n, 6)
        self.cols = [c for c, k in zip(cols, self.keep) if k]
        self.omega = np.array([(fac_meta["sigma_k"] / fac_meta["k_F"]) ** 2] + [grp[2] ** 2 for grp in groups_unc])
        n = len(df)
        s = np.where(df.cycle.to_numpy() % 2 == 0, 1.0, -1.0)
        a100 = df.Abar.to_numpy() / 100.0
        j = 1 if lag == 0 else 2
        D = np.zeros((n, len(g.epoch_s)))
        rows = np.arange(n)
        np.add.at(D, (rows, g.epoch_idx[:, j]), s / a100)
        np.add.at(D, (rows, g.epoch_idx[:, 0]), -s / a100)
        self.D = D
        self.K = D @ D.T
        self.Sf = (D * g.epoch_s ** 2) @ D.T

    def kappa_of(self, alpha_cells):
        return self.M @ alpha_cells

    def U_of(self, kappa):
        return np.tensordot(kappa, self.Uc, axes=(0, 0))


class Level:
    """One analysis level (lag 1 full sample, lag 2, an era): simultaneous diagonalisation of (Sigma_f, K), node bases, and
    per (node, sigma) the spectral decomposition of Gzz = Z' Sigma0^-1 Z (fixed: independent of the response)."""

    def __init__(self, name, Sf, K, Gind, gmat, sig, omega, rows=None, gab=None):
        self.name, self.sig = name, np.asarray(sig, float)
        self.rows = rows
        keepg = np.abs(Gind).sum(0) > 0
        self.G = Gind[:, keepg]
        self.n, self.p = self.G.shape
        self.gidx = [np.flatnonzero(self.G[:, j]) for j in range(self.p)]
        self.omega = omega
        self.Oinv = np.diag(1.0 / omega)
        self.logdetOm = float(np.sum(np.log(omega)))
        Lk = np.linalg.cholesky(K)
        Li = np.linalg.inv(Lk)
        Mx = Li @ Sf @ Li.T
        Mx = 0.5 * (Mx + Mx.T)
        lf, V = np.linalg.eigh(Mx)
        if lf.min() < -1e-10 * max(lf.max(), 1e-300):
            raise SystemExit(f"A-L stopped: Sigma_f not positive semidefinite on level {name}")
        self.lf = np.maximum(lf, 0.0)
        self.W = V.T @ Li                                             # Sigma0(s)^-1 = W' diag(1/(lf + s^2)) W
        self.logdetL = float(2 * np.sum(np.log(np.diag(Lk))))
        self.Sf, self.K = Sf, K
        self.set_sigma(self.sig)
        self.g = gmat
        self.Qt, self.lam = self.spectral(gmat)
        self.gab = gab
        self.Qt_ab, self.lam_ab = (self.spectral(gab) if gab is not None else (None, None))

    def set_sigma(self, sig):
        self.sig = np.asarray(sig, float)
        self.d = 1.0 / (self.lf[None, :] + self.sig[:, None] ** 2)    # (S, n)
        self.logdet0 = self.logdetL + np.log(self.lf[None, :] + self.sig[:, None] ** 2).sum(1)
        self.xs = np.log10(self.sig)

    def T_of(self, gmat):
        """T_k = W diag(g_k) G for every node (K, n, p)."""
        out = np.empty((gmat.shape[0], self.n, self.p))
        for j, idx in enumerate(self.gidx):
            out[:, :, j] = gmat[:, idx] @ self.W[:, idx].T
        return out

    def spectral(self, gmat, sig_d=None):
        d = self.d if sig_d is None else sig_d
        Tk = self.T_of(gmat)
        K, Sn = gmat.shape[0], d.shape[0]
        Qt = np.empty((K, Sn, self.p, self.p))
        lam = np.empty((K, Sn, self.p))
        TkT = np.swapaxes(Tk, 1, 2)
        for s in range(Sn):
            Gzz = np.matmul(TkT * d[s][None, None, :], Tk)
            Gzz = 0.5 * (Gzz + np.swapaxes(Gzz, 1, 2))
            w, Q = np.linalg.eigh(Gzz)
            if w.min() <= 0:
                raise SystemExit(f"A-L stopped: singular Gzz on level {self.name}")
            lam[:, s] = w
            Qt[:, s] = np.swapaxes(Q, 1, 2)
        return Qt, lam


def ll_fast(L, y, U, which=("marg", "prof"), ab=False, pa=None, gmat=None, Qt=None, lam=None, quad_out=None, mean=0.0,
            sl=None):
    """Integrated (alpha ~ N(0, 1/pa) iid, scale factors ~ N(0, Omega)) and alpha-profiled log-likelihoods on every
    (node, sigma) pair: dict of (K, S) arrays (protocol section 2)."""
    pa = 1.0 / ALPHA_SD ** 2 if pa is None else pa
    if gmat is None:
        gmat, Qt, lam = (L.gab, L.Qt_ab, L.lam_ab) if ab else (L.g, L.Qt, L.lam)
    lo, hi = (0, len(L.sig)) if sl is None else (sl.start, sl.stop)     # sigma window (protocol section 2)
    K, Sn, p = gmat.shape[0], hi - lo, L.p
    V = np.column_stack([U, y])
    WV = L.W @ V
    WU, Wy = WV[:, :6], WV[:, 6]
    out = {w: np.empty((K, Sn)) for w in which}
    for s0 in range(lo, hi, CHUNK):
        ss = slice(s0, min(hi, s0 + CHUNK))
        so = slice(s0 - lo, min(hi, s0 + CHUNK) - lo)
        d = L.d[ss]
        ns = d.shape[0]
        q = d[:, :, None] * WV[None]
        MV = np.matmul(L.W.T[None], q)                                  # (ns, n, 7) = Sigma0^-1 [U, y]
        Guu = np.matmul(np.swapaxes(WU[None] * d[:, :, None], 1, 2), WU[None])
        b2 = np.einsum("sn,nj,n->sj", d, WU, Wy)
        yMy = d @ (Wy ** 2)
        AB = np.empty((K, ns, p, 7))
        for j, idx in enumerate(L.gidx):
            AB[:, :, j, :] = (gmat[:, idx] @ MV[:, idx, :].transpose(1, 0, 2).reshape(len(idx), -1)).reshape(K, ns, 7)
        C = np.matmul(Qt[:, ss], AB)
        for w in which:
            pv = 0.0 if w == "prof" else pa
            Cw, b2w, yMyw = C, b2[None], yMy[None]
            if mean and w == "marg":                                    # alpha ~ N(mean, 1/pa): y -> y - mean g_k
                qt1 = Qt[:, ss].sum(-1)
                Cw = C.copy()
                Cw[..., 6] -= mean * lam[:, ss] * qt1
                b2w = b2[None] - mean * AB[..., :6].sum(-2)
                yMyw = yMy[None] - 2 * mean * AB[..., 6].sum(-1) + mean ** 2 * (lam[:, ss] * qt1 ** 2).sum(-1)
            H = Cw / np.sqrt(lam[:, ss] + pv)[..., None]
            A7 = -np.matmul(np.swapaxes(H, -1, -2), H)                  # augmented 7 x 7: one Cholesky gives |S| and quad
            A22 = Guu + L.Oinv[None]
            A7[..., :6, :6] += A22[None]
            A7[..., :6, 6] += b2w
            A7[..., 6, :6] += b2w
            A7[..., 6, 6] += yMyw
            dg = np.diagonal(np.linalg.cholesky(A7), axis1=-2, axis2=-1)
            quad = dg[..., 6] ** 2
            ldS = 2 * np.log(dg[..., :6]).sum(-1)
            if w == "prof":
                ld = L.logdet0[ss][None] + L.logdetOm + np.linalg.slogdet(A22)[1][None]
            else:
                ld = (L.logdet0[ss][None] + p * np.log(1.0 / pv) + L.logdetOm + np.log(lam[:, ss] + pv).sum(-1) + ldS)
            out[w][:, so] = -0.5 * (L.n * LN2PI + ld + quad)
            if quad_out is not None and w == "prof":
                quad_out.setdefault("prof", np.empty((K, Sn)))[:, so] = quad
    return out


def ll_direct(L, g, y, U, sigma, alpha=None):
    """Dense reference: alpha=None -> alpha profiled (GLS) with the scale factors integrated; alpha=(m, sd) -> marginal with
    alpha ~ N(m, sd^2) iid."""
    Sig = L.Sf + sigma ** 2 * L.K + (U * L.omega) @ U.T
    Z = L.G * g[:, None]
    if alpha is None:
        Lc = np.linalg.cholesky(Sig)
        Ly = np.linalg.solve(Lc, y)
        LZ = np.linalg.solve(Lc, Z)
        beta, *_ = np.linalg.lstsq(LZ, Ly, rcond=None)
        res = Ly - LZ @ beta
        return float(-0.5 * (L.n * LN2PI + 2 * np.sum(np.log(np.diag(Lc))) + res @ res))
    m, sd = alpha
    C = Sig + sd ** 2 * Z @ Z.T
    Lc = np.linalg.cholesky(C)
    r = np.linalg.solve(Lc, y - m * g)
    return float(-0.5 * (L.n * LN2PI + 2 * np.sum(np.log(np.diag(Lc))) + r @ r))


def ll_node_sigma(L, g, y, U, sigma, pa=None, prof=True):
    """Fast single node at an arbitrary sigma (Brent refinement of the fine procedure)."""
    Ls = L.with_sigma([sigma])
    Qt, lam = Ls.spectral(g[None])
    w = "prof" if prof else "marg"
    return float(ll_fast(Ls, y, U, which=(w,), pa=pa, gmat=g[None], Qt=Qt, lam=lam)[w][0, 0])


# ============================================================================ summaries of one analysis

def sigma_max(lp, xs, positions=False):
    """Per node maximum over sigma by parabolic interpolation in log sigma around the discrete maximum (edge: edge value);
    returns values, an edge flag and (positions=True) the log10 sigma of the maximum (vertex, node or edge)."""
    j = np.argmax(lp, axis=1)
    v = lp[np.arange(len(j)), j]
    inner = (j > 0) & (j < lp.shape[1] - 1)
    out = v.copy()
    xh = np.asarray(xs)[j].astype(float)
    if inner.any():
        ii = np.flatnonzero(inner)
        y0, y1, y2 = lp[ii, j[ii] - 1], lp[ii, j[ii]], lp[ii, j[ii] + 1]
        den = 2 * y1 - y0 - y2
        ok = den > 0
        out[ii[ok]] = y1[ok] + (y2[ok] - y0[ok]) ** 2 / (8 * den[ok])
        h = xs[1] - xs[0]
        xh[ii[ok]] = xs[j[ii[ok]]] + h * (y2[ok] - y0[ok]) / (2 * den[ok])
    return (out, ~inner, xh) if positions else (out, ~inner)


def evid_sigma(lm, xs):
    """log integral over sigma (log-uniform prior on [SIG_LO, SIG_HI]; xs may be a window of the grid)."""
    m = lm.max(axis=1, keepdims=True)
    return (m[:, 0] + np.log(np.trapezoid(np.exp(lm - m), xs, axis=1))) - np.log(np.log10(SIG_HI / SIG_LO))


GAP = 25.0                                           # window guard in log-likelihood units (protocol section 2)


def windowed(L, y, U, which=("marg", "prof"), ab=False, pa=None, mean=0.0, start=None):
    """Sigma window: nodes within +-0.25 dex of the M0 profile maximum, widened by 0.125 dex steps (only the new nodes are
    computed) until, for every node, the values at the inner edges of the window are at least GAP below the node maximum
    (marginal and profile); protocol section 2."""
    Sn = len(L.sig)
    if S.get("no_window"):                                              # selftest reference: the whole grid
        return ll_fast(L, y, U, which, ab=ab, pa=pa, mean=mean), slice(0, Sn)
    hw = int(round(0.25 / (L.xs[1] - L.xs[0])))
    step = max(1, hw // 2)
    if start is None:
        l0 = ll_fast(L, y, U, which=("prof",), gmat=L.g[:1], Qt=L.Qt[:1], lam=L.lam[:1])["prof"][0]
        j = int(np.argmax(l0))
        lo, hi = max(0, j - hw), min(Sn, j + hw + 1)
    else:
        lo, hi = start.start, start.stop
    ll = ll_fast(L, y, U, which, ab=ab, pa=pa, mean=mean, sl=slice(lo, hi))
    while True:
        ext_lo = ext_hi = False
        for v in ll.values():
            mx = v.max(axis=1)
            ext_lo |= bool(lo > 0 and (v[:, 0] > mx - GAP).any())
            ext_hi |= bool(hi < Sn and (v[:, -1] > mx - GAP).any())
        if not (ext_lo or ext_hi):
            return ll, slice(lo, hi)
        if ext_lo:
            nlo = max(0, lo - step)
            add = ll_fast(L, y, U, which, ab=ab, pa=pa, mean=mean, sl=slice(nlo, lo))
            ll = {w: np.hstack([add[w], ll[w]]) for w in ll}
            lo = nlo
        if ext_hi:
            nhi = min(Sn, hi + step)
            add = ll_fast(L, y, U, which, ab=ab, pa=pa, mean=mean, sl=slice(hi, nhi))
            ll = {w: np.hstack([ll[w], add[w]]) for w in ll}
            hi = nhi


def surfaces(e, NT):
    """l0, l1 (c grid), l2 (c grid x tau grid, row c = 0 = M0) from node evidences (product nodes only)."""
    nc, nt = NT["ncpos"], NT["ntau"]
    l0 = e[0]
    l1 = np.concatenate([[l0], e[1:1 + nc]])
    l2 = np.vstack([np.full(nt, l0), e[1 + nc:1 + nc + nc * nt].reshape(nc, nt)])
    return l0, l1, l2


def evidences(l0, l1, l2, cg, lt, cmax, tau):
    mc = cg <= cmax + 1e-12
    e1 = A.logsumexp_trapz(l1[mc], cg[mc]) - np.log(cmax)
    lo, hi = np.log10(tau[0]), np.log10(tau[1])
    mt = (lt >= lo - 1e-12) & (lt <= hi + 1e-12)
    if abs(lt[mt][0] - lo) > 1e-12 or abs(lt[mt][-1] - hi) > 1e-12:
        raise ValueError("tau prior limits are not grid nodes")
    inner = np.array([A.logsumexp_trapz(l2[mc][:, j], cg[mc]) for j in np.where(mt)[0]]) - np.log(cmax)
    e2 = A.logsumexp_trapz(inner, lt[mt]) - np.log(hi - lo)
    return dict(M0=float(l0), M1=float(e1), M2=float(e2))


def bayes_factors(ev):
    ln10 = np.log(10)
    return dict(log10_BF10=(ev["M1"] - ev["M0"]) / ln10, log10_BF21=(ev["M2"] - ev["M1"]) / ln10,
                log10_BF20=(ev["M2"] - ev["M0"]) / ln10)


def model_probs(ev):
    e = np.array([ev["M0"], ev["M1"], ev["M2"]])
    p = np.exp(e - e.max())
    return (p / p.sum()).tolist()


def tau_posterior(l2, cg, lt, cmax, tau):
    mc = cg <= cmax + 1e-12
    lo, hi = np.log10(tau[0]), np.log10(tau[1])
    mt = (lt >= lo - 1e-12) & (lt <= hi + 1e-12)
    x = lt[mt]
    inner = np.array([A.logsumexp_trapz(l2[mc][:, j], cg[mc]) for j in np.where(mt)[0]])
    w = np.exp(inner - inner.max())
    cdf = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(x))])
    cdf /= cdf[-1]
    q = [float(10 ** np.interp(p, cdf, x)) for p in (0.05, 0.5, 0.95)]
    plt1 = float(np.interp(0.0, x, cdf)) if lo < 0 < hi else (1.0 if hi <= 0 else 0.0)
    prior_lt1 = float(np.clip((0.0 - lo) / (hi - lo), 0, 1))
    prior_q = [float(10 ** (lo + p * (hi - lo))) for p in (0.05, 0.5, 0.95)]
    return dict(q=q, P_lt_1yr=plt1, prior_q=prior_q, prior_P_lt_1yr=prior_lt1)


def c_density(l1, cg, cmax=0.5, quantiles=False):
    """Posterior density of c on the grid next to the prior density; quantiles only on request (after O2 for the observed)."""
    mc = cg <= cmax + 1e-12
    x, lv = cg[mc], l1[mc]
    w = np.exp(lv - lv.max())
    w /= np.trapezoid(w, x)
    out = dict(c=x.tolist(), density=w.tolist(), prior_density=float(1 / cmax))
    if quantiles:
        cdf = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(x))])
        out["q"] = [float(np.interp(p, cdf / cdf[-1], x)) for p in (0.05, 0.5, 0.95)]
    return out


def zero_clip(v, what):
    if v < -LAMBDA_ZERO:
        raise SystemExit(f"A-L stopped: negative likelihood ratio {what} = {v} (grid error)")
    return 0.0 if abs(v) <= LAMBDA_ZERO else float(v)


def lr_stats(lp, NT, gr, est=True):
    """Lambda21, Lambda10, Lambda_up(delta0), Lambda_tau(tau_j) on the extended grid (protocol section 4)."""
    kind = NT["kind"]
    l0 = lp[0]
    m1 = max(l0, lp[kind == "M1"].max())
    allm = lp.max()
    out = dict(lam21=zero_clip(2 * (allm - m1), "L21"), lam10=zero_clip(2 * (m1 - l0), "L10"))
    lup = []
    for d in DELTA0:
        mask = np.isin(kind, ["M2", "M2x"]) & (NT["delta"] >= d - 1e-12)
        lup.append(zero_clip(2 * (allm - lp[mask].max()), f"Lup{d}"))
    out["lup"] = lup
    lt = [out["lam21"]]
    for t in gr["tau_inv"][1:]:
        mask = (kind == "M2") & (np.abs(NT["tau"] - t) <= 1e-9 * t)
        lt.append(zero_clip(2 * (allm - max(l0, lp[mask].max())), f"Ltau{t}"))
    out["ltau"] = lt
    if est:                                                             # simulated replicates only (protocol section 7)
        j = int(np.argmax(lp))
        out["argmax"] = dict(c=float(NT["c"][j]), tau=float(NT["tau"][j]), delta=float(NT["delta"][j]), kind=str(kind[j]))
    out["lhat"] = dict(M0=float(l0), M1=float(m1), M2=float(allm))
    return out


def ab_touches(lpab, na, nb):
    pl = lpab.reshape(na, nb)
    inside = pl >= pl.max() - DLL_AB
    return bool(inside[0, :].any() or inside[:, 0].any() or inside[-1, :].any() or inside[:, -1].any())


def identification(taus, touches):
    c1 = {}
    for k in AT_PRIORS:
        lo, hi = PRIORS_TAU[k]
        q = taus[k]["q"]
        c1[k] = bool(np.log10(q[2]) - np.log10(q[0]) <= WIDTH_RATIO * 0.9 * np.log10(hi / lo) + 1e-12)
    m0 = np.log10(taus["primary"]["q"][1])
    c2 = {k: bool(abs(np.log10(taus[k]["q"][1]) - m0) <= MED_TOL + 1e-12) for k in ("short", "long", "wide")}
    c3 = None if touches is None else (not touches)
    return dict(identified=bool(all(c1.values()) and all(c2.values()) and bool(c3)), width_ok=c1, median_ok=c2, profile_ok=c3)


def max_masks(NT, gr):
    kind = NT["kind"]
    m = [np.arange(len(kind)) == 0, np.isin(kind, ["M0", "M1"]), np.ones(len(kind), bool)]
    m += [np.isin(kind, ["M2", "M2x"]) & (NT["delta"] >= d - 1e-12) for d in DELTA0]
    m += [(kind == "M2") & (np.abs(NT["tau"] - t) <= 1e-9 * t) for t in gr["tau_inv"][1:]]
    return m


def refine(L, y, U, lp, ll_prof, masks, top=3, xh=None, xs=None):
    """Fine procedure (protocol section 8): bounded Brent on log10 sigma for the top three nodes of every maximum, then for
    every new winner of a maximum until each winner is refined. Value and position of the winning candidate are kept
    together (xh: log10 sigma of each node's maximum)."""
    out, done = lp.copy(), set()

    def brent(k):
        res = minimize_scalar(lambda x: -ll_node_sigma(L, L.g[k], y, U, 10 ** x), bounds=(np.log10(SIG_LO),
                              np.log10(SIG_HI)), method="bounded", options=dict(xatol=1e-6))
        jg = int(np.argmax(ll_prof[k]))
        if -float(res.fun) >= float(ll_prof[k, jg]):
            out[k] = -float(res.fun)
            if xh is not None:
                xh[k] = float(res.x)
        else:
            out[k] = float(ll_prof[k, jg])
            if xh is not None:
                xh[k] = float(xs[jg])
        done.add(k)
    for m in masks:
        idx = np.flatnonzero(m)
        for k in idx[np.argsort(lp[idx])[-top:]].tolist():
            if k not in done:
                brent(k)
    while True:
        new = [int(np.flatnonzero(m)[np.argmax(out[m])]) for m in masks]
        new = [k for k in new if k not in done]
        if not new:
            return out
        for k in set(new):
            brent(k)


def analyse(L, y, U, full=False, ab=False, fine=False, est=True):
    """All statistics of one analysis on level L (protocol sections 3, 4, 7); fine=True adds the Brent refinement;
    est=False (observed, before O2) computes no argument of a maximum and no quantile of c."""
    NT, gr = S["NT"], S["gr"]
    ll, win = windowed(L, y, U)
    xs = L.xs[win]
    e = evid_sigma(ll["marg"][:NT["nprod"]], xs)
    l0, l1, l2 = surfaces(e, NT)
    cg, lt = gr["c"], gr["logtau"]
    ev = evidences(l0, l1, l2, cg, lt, PRIORS_C["primary"], PRIORS_TAU["primary"])
    lp, edge, xh = sigma_max(ll["prof"], xs, positions=True)
    if fine:
        lp = refine(L, y, U, lp, ll["prof"], max_masks(NT, gr), xh=xh, xs=xs)
    rec = dict(bf=bayes_factors(ev), P=model_probs(ev))
    rec.update(lr_stats(lp, NT, gr, est=est))
    rec["sigma_edge"] = bool(any(edge[int(np.flatnonzero(m)[np.argmax(lp[m])])] for m in max_masks(NT, gr)))
    rec["tau"] = {k: tau_posterior(l2, cg, lt, PRIORS_C["primary"], v) for k, v in PRIORS_TAU.items()}
    if est:
        rec["c_q50_M1"] = c_density(l1, cg, quantiles=True)["q"][1]
    if ab:
        lab, wab = windowed(L, y, U, which=("prof",), ab=True, start=win)
        lpab, _ = sigma_max(lab["prof"], L.xs[wab])
        rec["ab_touches"] = ab_touches(lpab, *S["ab_shape"])
    rec["sigma_window"] = [int(win.start), int(win.stop)]
    if full:
        rec["_l"] = (l0, l1, l2, lp, ll, xs, xh)
    return rec


def analyse_small(L, y, U, fine=False):
    """Delta = 2 and eras: primary-prior Bayes factors and Lambda21, Lambda10."""
    NT, gr = S["NT"], S["gr"]
    ll, win = windowed(L, y, U)
    l0, l1, l2 = surfaces(evid_sigma(ll["marg"][:NT["nprod"]], L.xs[win]), NT)
    ev = evidences(l0, l1, l2, gr["c"], gr["logtau"], PRIORS_C["primary"], PRIORS_TAU["primary"])
    lp, _ = sigma_max(ll["prof"], L.xs[win])
    if fine:
        lp = refine(L, y, U, lp, ll["prof"], max_masks(NT, gr)[:3])
    kind = NT["kind"]
    m1 = max(lp[0], lp[kind == "M1"].max())
    return dict(bf=bayes_factors(ev), P=model_probs(ev), lam21=zero_clip(2 * (lp.max() - m1), "L21"),
                lam10=zero_clip(2 * (m1 - lp[0]), "L10"))


# ============================================================================ generators

def m1_wls(y):
    """M1 by weighted least squares (secondary 3 of C long with tau = 0): a on C long's grid with golden refinement,
    alpha per group in closed form; alpha_ref = quasi-static yield at Tref; residuals."""
    F, ref = S["F"], S["ref"]
    _, a = F.profile_tau(0.0, y[:, None])
    a = float(a[0])
    E = F.E(a, 0.0)[0]
    al = (F.G.T @ (F.w * y * E)) / (F.G.T @ (F.w * E ** 2))
    fit = (F.G @ al) * E
    tr2 = ref["Tref"] ** 2
    alpha_ref = al / (1 + a * tr2)
    return dict(a=a, c=float(c_of_a(a, tr2)), alpha_ref=alpha_ref, alpha_cells=F.G @ alpha_ref, resid=y - fit)


def U_for(y, lag):
    """Noise columns re-estimated from the analysed response (protocol section 2)."""
    B = S["B"][lag]
    return B.U_of(B.kappa_of(m1_wls(y)["alpha_cells"]))


def g_true(c, tau):
    if c <= 0:
        return np.ones(S["n"])
    return g_vectors(S["F"], S["ref"], [(c, tau)])[0]


def q_source(h, c, tau, tr_T, tr_Td):
    """Source factor q_k = (1 + a Tref^2) / (1 + a (T_k^2 + tau^2 Tdot_k^2)) per CR of the trajectory (protocol section 5)."""
    tr2 = S["ref"]["Tref"] ** 2
    a = c / ((1 - c) * tr2) if c > 0 else 0.0
    return (1 + a * tr2) / (1 + a * (tr_T[h] ** 2 + tau ** 2 * tr_Td[h] ** 2))


def g2_trajectory(g, kappa, c, tau):
    if c <= 0:
        return g.trajectories(kappa)
    mod = {h: q_source(h, c, tau, S["trT"], S["trTd"]) for h in "NS"}
    return g.trajectories(kappa, mod)


def g2_draw(g, P, rng):
    """One G2 replicate (C long g2_replicates order): facular factor, scale factors, epoch noise -> (y1, y2)."""
    fm = S["fac_meta"]
    fac = 1.0 + rng.standard_normal() * fm["sigma_k"] / fm["k_F"]
    scale = {grp: 1.0 + rng.standard_normal() * grp[2] for grp in S["groups_unc"]}
    V = g.epoch_values(P, scale, fac) + g.epoch_noise(rng, S["gen"]["sigma_sol"])
    return g.yields(V)


def g1_draw(c, tau, rng):
    m = CL.multipliers(rng, S["years"], CL.L_BLOCK)
    gt = g_true(c, tau)
    G = S["gen"]
    return G["alpha_cells"][0] * gt + G["resid"][0] * m, G["alpha_cells"][1] * gt + G["resid"][1] * m


def truth_P(t, decay=False):
    key = (t, decay)
    if key not in S["Pcache"]:
        tr = S["T"][t]
        g = S["g2d"] if decay else S["g2"]
        kap = S["gen"]["kappa_d" if decay else "kappa"]
        S["Pcache"][key] = g2_trajectory(g, kap, tr["c"], tr["tau"])
    return S["Pcache"][key]


def gen_check(y):
    """Generator controls (protocol section 5): weighted SD of the M1 residuals per era, lag-1 autocorrelation within each
    hemisphere, N-S correlation of common years."""
    r = m1_wls(y)["resid"]
    df, w = S["df"], S["w"]
    out = {}
    for era in ("faculae", "magnetograph"):
        m = (df.era == era).to_numpy()
        out[f"sd_{era}"] = float(np.sqrt(np.sum(w[m] * r[m] ** 2) / np.sum(w[m])))
    key = {(h, y_): i for i, (h, y_) in enumerate(zip(df.hemisphere, df.y))}
    pa = [(key[(h, y_)], key[(h, y_ + 1)]) for (h, y_) in key if (h, y_ + 1) in key]
    ns = [(key[("N", y_)], key[("S", y_)]) for (h, y_) in key if h == "N" and ("S", y_) in key]
    out["lag1"] = float(np.corrcoef(r[[a for a, _ in pa]], r[[b for _, b in pa]])[0, 1])
    out["ns"] = float(np.corrcoef(r[[a for a, _ in ns]], r[[b for _, b in ns]])[0, 1])
    return out


def mixture_draw(rng):
    m = int(rng.integers(3))
    c = float(rng.uniform(0.0, PRIORS_C["primary"])) if m > 0 else 0.0
    lo, hi = np.log10(PRIORS_TAU["primary"][0]), np.log10(PRIORS_TAU["primary"][1])
    tau = float(10 ** rng.uniform(lo, hi)) if m == 2 else 0.0
    return m, c, tau


# ============================================================================ one replicate

def response(task):
    """Response of a task (seeded; same order of draws in every call)."""
    kind, a, b, k, r, dry = task
    seed = seed_of(kind, a, b, k, r, dry)
    rng = np.random.default_rng(seed)
    T, sets = S["T"], S["sets"]
    row = dict(kind=kind, a=a, b=b, k=k, r=r, seed=seed)
    y2, ab = None, False
    if kind == "truth":
        tr = T[a]
        y1, y2 = (g1_draw(tr["c"], tr["tau"], rng) if b == 0 else g2_draw(S["g2"], truth_P(a), rng))
        ab = k == 1 and a in sets["o3"]
    elif kind == "mix":
        m, c, tau = mixture_draw(rng)
        row.update(m=m, c_true=c, tau_true=tau)
        if a == 0:
            L = S["L"]["d1"]
            al = rng.standard_normal(L.p) * ALPHA_SD
            sig = float(10 ** rng.uniform(np.log10(SIG_LO), np.log10(SIG_HI)))
            eta = rng.standard_normal(6) * np.sqrt(L.omega)
            Lc = np.linalg.cholesky(L.Sf + sig ** 2 * L.K)
            y1 = (L.G @ al) * g_true(c, tau) + S["gen"]["U1"] @ eta + Lc @ rng.standard_normal(L.n)
            row["sigma_true"] = sig
        elif a == 1:
            y1, _ = g1_draw(c, tau, rng)
        else:
            y1, _ = g2_draw(S["g2"], g2_trajectory(S["g2"], S["gen"]["kappa"], c, tau), rng)
    else:                                                               # taud: G2 with 10-yr decay, M0 or M1 (c = 0.10)
        t = 0 if a == 0 else sets["m1_main"]
        y1, _ = g2_draw(S["g2d"], truth_P(t, decay=True), rng)
    return row, y1, y2, ab


def one_task(task):
    row, y1, y2, ab = response(task)
    fine = S.get("fine", False)
    sets = S["sets"]
    U1 = U_for(y1, 0)
    row["d1"] = analyse(S["L"]["d1"], y1, U1, ab=ab, fine=fine)
    if row["kind"] == "truth":
        a, k = row["a"], row["k"]
        if a in sets["d2"]:
            row["d2"] = analyse_small(S["L"]["d2"], y2, U_for(y2, 1), fine=fine)
        if a in sets["era"]:
            for era in ("fac", "mag"):
                L = S["L"][era]
                row[era] = analyse_small(L, y1[L.rows], U1[L.rows], fine=fine)
        if k == 1 and a in (0, sets["m1_main"]):
            row["gencheck"] = gen_check(y1)
    return row


def task_list(dry=False, limit=None):
    n, nm = (limit or N_REP), (limit or N_MIX)
    tasks = [("truth", t, gen, k, r, dry) for t in range(len(S["T"])) for gen in (0, 1) for k in (0, 1) for r in range(n)]
    tasks += [("mix", m, 0, 0, r, dry) for m in range(3) for r in range(nm)]
    tasks += [("taud", m, 0, 0, r, dry) for m in range(2) for r in range(n)]
    return tasks


def task_key(t):
    return (t[0], int(t[1]), int(t[2]), int(t[3]), int(t[4]))


def row_key(x):
    return (x["kind"], int(x["a"]), int(x["b"]), int(x["k"]), int(x["r"]))


# ============================================================================ setup

def traj_predictors(frame, g2):
    """T and Tdot (per year) on the CR of each G2 trajectory; CR without SG: linear interpolation between valid neighbours,
    nearest valid value before the first and after the last valid CR (protocol section 5)."""
    T, Td, info = {}, {}, {}
    for h in "NS":
        cr = g2.tr[h]["cr"]
        f = frame[frame.hemisphere == h].set_index("cr").reindex(cr)
        t, td = f["T"].to_numpy(float), f.Tdot_per_day.to_numpy(float) * YEAR
        ok = np.isfinite(t) & np.isfinite(td)
        T[h] = np.interp(cr, cr[ok], t[ok])
        Td[h] = np.interp(cr, cr[ok], td[ok])
        info[h] = dict(n_cr=int(len(cr)), n_interpolated=int((~ok).sum()), first_cr=int(cr[0]), last_cr=int(cr[-1]),
                       interpolated_mask=~ok)
    return T, Td, info


def build_levels(nsig, which=("d1", "d2", "fac", "mag"), ab=True):
    F, ref, NT, B, df = S["F"], S["ref"], S["NT"], S["B"], S["df"]
    sig = np.logspace(np.log10(SIG_LO), np.log10(SIG_HI), nsig)
    L = {}
    if "d1" in which:
        L["d1"] = Level("d1", B[0].Sf, B[0].K, F.G, S["gm"], sig, B[0].omega, gab=S["gab"] if ab else None)
    if "d2" in which:
        L["d2"] = Level("d2", B[1].Sf, B[1].K, F.G, S["gm"], sig, B[1].omega)
    for era, nm in (("faculae", "fac"), ("magnetograph", "mag")):
        if nm in which:
            rows = np.flatnonzero((df.era == era).to_numpy())
            Gi = F.G[rows]
            if not CL.full_rank(Gi, np.ones(len(rows))):
                raise SystemExit(f"A-L stopped: era {era} design not of full rank")
            L[nm] = Level(nm, B[0].Sf[np.ix_(rows, rows)], B[0].K[np.ix_(rows, rows)], Gi, S["gm"][:, rows], sig,
                          B[0].omega, rows=rows)
    return L


def setup(with_values=False, nsig=N_SIG, levels=("d1", "d2", "fac", "mag"), ab=True):
    S.clear()
    frame, mins, knots, fac_meta, comp, df = cells_and_data(with_values)
    check_cells(df)
    ref = references(df)
    gr = make_grids(ref)
    T = truth_list(ref, gr)
    w = CL.wts(df)
    F = CL.Forms(df, w)
    NT = node_table(gr, ref)
    g2 = CL.G2(df, frame, mins)
    g2.groups = {h: comp[comp.hemisphere == h].set_index("cr").group.to_dict() for h in "NS"}
    groups_unc = sorted({x for h in "NS" for x in g2.groups[h].values() if x is not None})
    g2d = CL.G2(df, frame, mins, tau_d=TAU_D_DAYS)
    g2d.groups = g2.groups
    B = {0: G2Basis(g2, df, w, 0, groups_unc, fac_meta), 1: G2Basis(g2, df, w, 1, groups_unc, fac_meta)}
    trT, trTd, trinfo = traj_predictors(frame, g2)
    a_ab, b_ab = ab_axes(gr, ref)
    S.update(frame=frame, mins=mins, knots=knots, fac_meta=fac_meta, comp=comp, df=df, ref=ref, gr=gr, T=T,
             sets=scenario_sets(T, gr), w=w, F=F, NT=NT, g2=g2, g2d=g2d, groups_unc=groups_unc, B=B, trT=trT, trTd=trTd,
             trinfo=trinfo, years=df.y.to_numpy(), n=len(df), ab_shape=(len(a_ab), len(b_ab)), ab_axes=(a_ab, b_ab),
             Pcache={})
    S["gm"] = g_vectors(F, ref, NT["nodes"])
    S["gab"] = g_vectors(F, ref, [("ab", a, b) for a in a_ab for b in b_ab])
    S["L"] = build_levels(nsig, levels, ab) if levels else {}
    return S


def generator_params(y1, y2):
    """Generator parameters from the analysed (observed or dry-synthetic) response (protocol section 5): M1 by weighted least
    squares at both lags, residuals, kappa of the reference trajectory (with and without decay), sigma_sol."""
    f1, f2 = m1_wls(y1), m1_wls(y2)
    B, df = S["B"], S["df"]
    kv = B[0].kappa_of(f1["alpha_cells"])
    kappa = dict(zip(B[0].cols, map(float, kv)))
    S["g2d"].fit_kappa(f1["alpha_cells"], S["w"])
    mag = (df.era == "magnetograph").to_numpy()
    r = f1["resid"][mag]
    sigma_sol = float(1.4826 * np.median(np.abs(r - np.median(r))) * np.median(df.Abar[mag] / 100.0) / np.sqrt(2))
    share = {}
    for h in "NS":
        tr = S["g2"].tr[h]
        k = np.array([kappa[S["g2"].colmap[(c, h)]] for c in tr["cycle"]])
        src = np.abs(k * tr["A"]) / 100.0
        share[h] = float(src[S["trinfo"][h]["interpolated_mask"]].sum() / src.sum())
    S["gen"] = dict(alpha_cells=(f1["alpha_cells"], f2["alpha_cells"]), resid=(f1["resid"], f2["resid"]), kappa=kappa,
                    kappa_d=dict(S["g2d"].kappa), sigma_sol=sigma_sol, U1=B[0].U_of(kv))
    return dict(m1_lag1=dict(a=f1["a"], c=f1["c"], alpha_ref=f1["alpha_ref"]), m1_lag2=dict(a=f2["a"], c=f2["c"],
                alpha_ref=f2["alpha_ref"]), kappa={f"{c}{h}": v for (c, h), v in kappa.items()},
                kappa_decay={f"{c}{h}": v for (c, h), v in S["gen"]["kappa_d"].items()}, sigma_sol=sigma_sol,
                source_share_interpolated_cr=share,
                note="generator parameters (protocol section 5), not estimates of the observed fit")


def realization():
    """Effective drop on the noise-free G2 yield of every truth (protocol section 5, rev. 4.1): M0 under G2 is the physical
    null (its apparent drop c0, delta0 is reported); for the other truths the contrast with M0 is compared with the injection:
    amplitude in c/(1-c) (= a Tref^2) and dynamic drop delta. realized_dyn: |(delta - delta0) - delta_true| <= max(0.25
    delta_true, 0.01); realized_amp: |(x - x0) - x_true| <= max(0.25 x_true, 0.02) with x = c/(1-c)."""
    L = S["L"]["d1"]
    Ls = L.with_sigma([S["gen"]["sigma_sol"]])
    Qt, lam = Ls.spectral(L.g)
    NT, out = S["NT"], []
    fits = []
    for t, tr in enumerate(S["T"]):
        y = S["g2"].yields(S["g2"].epoch_values(truth_P(t)))[0]
        qo = {}
        lp = ll_fast(Ls, y, S["gen"]["U1"], which=("prof",), gmat=L.g, Qt=Qt, lam=lam, quad_out=qo)["prof"][:, 0]
        quad = qo["prof"][:, 0]                                         # GLS quadratic form (same constant for every node)
        j = int(np.argmax(lp))
        ties = np.flatnonzero(quad <= quad[j] * (1 + 1e-6) + 1e-12)
        fits.append((j, ties))
    x_of = lambda c: c / (1 - c)  # noqa: E731
    j0 = fits[0][0]
    c0, d0 = float(NT["c"][j0]), float(NT["delta"][j0])               # reported; the rule uses every equivalent node
    for t, tr in enumerate(S["T"]):
        j, ties = fits[t]
        ch, dh = float(NT["c"][j]), float(NT["delta"][j])
        xt = x_of(tr["c"])
        t0s = fits[0][1]                                                # every equivalent node of the truth and of M0
        amp = all(abs((x_of(NT["c"][a]) - x_of(NT["c"][b])) - xt) <= max(0.25 * xt, 0.02) for a in ties for b in t0s)
        dyn = all(abs((NT["delta"][a] - NT["delta"][b]) - tr["delta"]) <= max(0.25 * tr["delta"], 0.01)
                  for a in ties for b in t0s)
        if t == 0:
            amp = dyn = True                                            # physical null of G2
        out.append(dict(t=t, name=tr["name"], c=tr["c"], tau=tr["tau"], delta=tr["delta"], c_hat=ch,
                        tau_hat=float(NT["tau"][j]), delta_hat=dh, c_hat_M0=c0, delta_hat_M0=d0, n_ties=int(len(ties)),
                        ties_c=[float(NT["c"][ties].min()), float(NT["c"][ties].max())],
                        ties_tau=[float(NT["tau"][ties].min()), float(NT["tau"][ties].max())],
                        realized_dyn=bool(dyn), realized_amp=bool(amp), realized=bool(dyn)))
    return out


def _with_sigma(self, sig):
    import copy
    o = copy.copy(self)
    o.set_sigma(sig)
    return o


Level.with_sigma = _with_sigma


# ============================================================================ calibration summaries (protocol sections 4-8)

def q95(v):
    return float(np.quantile(np.asarray(v, float), 0.95, method="higher"))


def index_rows(rows):
    by = {}
    for x in rows:
        by.setdefault(row_key(x)[:4], []).append(x)
    for k in by:
        by[k].sort(key=lambda x: x["r"])
    return by


def realized_map(real):
    return {x["t"]: x["realized"] for x in real}


def thresholds(by, rk="d1"):
    T, sets = S["T"], S["sets"]
    out = {}

    def qmax(truths, f, rk_=rk):
        best, arg = -np.inf, None
        for t in truths:
            for gen in (0, 1):
                rs = [x[rk_] for x in by.get(("truth", t, gen, 0), []) if rk_ in x]
                if not rs:
                    continue
                v = q95([f(r) for r in rs])
                if v > best:
                    best, arg = v, (T[t]["name"], gen)
        return best, arg
    out["c21"], out["c21_from"] = qmax(sets["null21"], lambda r: r["lam21"])
    out["c10"], out["c10_from"] = qmax([0], lambda r: r["lam10"])
    if rk != "d1":
        return out
    out["cup"], out["cup_from"] = [], []
    for i, d in enumerate(DELTA0):
        tr = [t for t, x in enumerate(T) if x["kind"] == "M2" and x["delta"] >= d - 1e-12]
        v, a = qmax(tr, lambda r, i=i: r["lup"][i])
        out["cup"].append(v)
        out["cup_from"].append(a)
    out["ctau"], out["ctau_from"] = [out["c21"]], [out["c21_from"]]
    for j, tau in enumerate(S["gr"]["tau_inv"][1:], start=1):
        tr = [t for t, x in enumerate(T) if x.get("o3_node") and abs(x["tau"] - tau) <= 1e-9]
        v, a = qmax(tr, lambda r, j=j: r["ltau"][j])
        out["ctau"].append(v)
        out["ctau_from"].append(a)
    return out


def up_rejections(lup, th):
    """Cascade rule: delta >= delta0 rejected only if Lambda_up > c for delta0 and every larger delta0."""
    rej = [lup[i] > th["cup"][i] for i in range(len(DELTA0))]
    return [all(rej[i:]) for i in range(len(DELTA0))]


def inversion_set(rec, th):
    adm = [j for j, v in enumerate(rec["ltau"]) if v <= th["ctau"][j]]
    return adm


def inv_identified(rec, th):
    adm = inversion_set(rec, th)
    taus = S["gr"]["tau_inv"]
    det = rec["lam21"] > th["c21"]
    conn = bool(adm) and adm == list(range(adm[0], adm[-1] + 1))
    inside = bool(adm) and all(PUB_RANGE[0] - 1e-12 <= taus[j] <= PUB_RANGE[1] + 1e-12 for j in adm)
    prof = rec.get("ab_touches")
    return dict(detected=bool(det), set=adm, connected=conn, inside=inside, profile_ok=(None if prof is None else not prof),
                identified=bool(det and conn and inside and prof is False))


def count_block(vals, cond):
    k = int(sum(1 for v in vals if cond(v)))
    return dict(n=len(vals), k=k, rate=(k / len(vals) if vals else None), wilson=wilson(k, len(vals)))


def tau_metrics(rs, tt, prior):
    lo, hi = PRIORS_TAU[prior]
    pw = 0.9 * np.log10(hi / lo)

    def block(xs):
        n = len(xs)
        if n == 0:
            return dict(n=0)
        q = np.array([x["tau"][prior]["q"] for x in xs])
        cov = int(np.sum((q[:, 0] <= tt) & (tt <= q[:, 2])))
        wd = np.log10(q[:, 2]) - np.log10(q[:, 0])
        err = np.log10(q[:, 1]) - np.log10(tt)
        return dict(n=n, coverage=cov, coverage_rate=cov / n, coverage_wilson=wilson(cov, n),
                    width_dex_median=float(np.median(wd)), median_error_dex_median=float(np.median(err)),
                    median_error_dex_q05=float(np.quantile(err, .05)), median_error_dex_q95=float(np.quantile(err, .95)),
                    narrower_than_prior=int(np.sum(wd < pw - 1e-12)))
    return dict(all=block(rs), selected=block([x for x in rs if x["bf"]["log10_BF21"] > STRONG]))


def reliability(rs):
    if not rs:
        return None
    Pm = np.array([x["d1"]["P"] for x in rs])
    truth = np.array([x["m"] for x in rs])
    onehot = np.eye(3)[truth]
    rec = dict(n=len(rs), brier=float(np.mean(np.sum((Pm - onehot) ** 2, axis=1))), models={})
    for k in range(3):
        cls = np.minimum((Pm[:, k] * 10).astype(int), 9)
        classes, small = [], 0
        for b in range(10):
            m = cls == b
            n = int(m.sum())
            if n == 0:
                continue
            hit = int(onehot[m, k].sum())
            mp = float(Pm[m, k].mean())
            wl = wilson(hit, n)
            classes.append(dict(cls=f"{b / 10:.1f}-{(b + 1) / 10:.1f}", n=n, mean_pred=mp, true_freq=hit / n,
                                wilson_true_freq=wl, signed_dev=hit / n - mp, signed_dev_wilson=(wl[0] - mp, wl[1] - mp),
                                compatible=bool(wl[0] <= mp <= wl[1])))
            small += n if n < 30 else 0
        rec["models"][f"M{k}"] = dict(classes=classes, share_in_small_classes=small / len(rs))
    return rec


def calibration(rows, real, th=None):
    """Thresholds from calibration replicates, every frequency from verification replicates (protocol sections 4-8)."""
    T, sets, gr = S["T"], S["sets"], S["gr"]
    rows = sorted(rows, key=row_key)
    by = index_rows(rows)
    rz = realized_map(real)
    rza = {x["t"]: x["realized_amp"] for x in real}
    th = th or thresholds(by)
    th_d2, th_fac, th_mag = thresholds(by, "d2"), thresholds(by, "fac"), thresholds(by, "mag")
    ver = lambda t, gen, rk="d1": [x[rk] for x in by.get(("truth", t, gen, 1), []) if rk in x]  # noqa: E731
    cal = dict(thresholds=th, thresholds_d2=th_d2, thresholds_fac=th_fac, thresholds_mag=th_mag, realized=real, truths={})
    for t, tr in enumerate(T):
        rec = {}
        for gen in (0, 1):
            rs = ver(t, gen)
            g = dict(realized=bool(gen == 0 or rz[t]), realized_amp=bool(gen == 0 or rza[t]))
            for key in ("log10_BF10", "log10_BF21", "log10_BF20"):
                v = [r["bf"][key] for r in rs]
                g[key] = dict(favour=count_block(v, lambda z: z > STRONG), against=count_block(v, lambda z: z < -STRONG),
                              median=float(np.median(v)), q05=float(np.quantile(v, .05)), q95=float(np.quantile(v, .95)))
            g["lam21_reject"] = count_block([r["lam21"] for r in rs], lambda z: z > th["c21"])
            g["lam10_reject"] = count_block([r["lam10"] for r in rs], lambda z: z > th["c10"])
            ups = [up_rejections(r["lup"], th) for r in rs]
            g["o2_reject"] = [count_block([u[i] for u in ups], bool) for i in range(len(DELTA0))]
            g["tau_excluded"] = [count_block([r["ltau"][j] for r in rs], lambda z, j=j: z > th["ctau"][j])
                                 for j in range(len(gr["tau_inv"]))]
            Pm = np.array([r["P"] for r in rs])
            g["P"] = {f"M{k}": dict(mean=float(Pm[:, k].mean()), q05=float(np.quantile(Pm[:, k], .05)),
                                    q50=float(np.quantile(Pm[:, k], .5)), q95=float(np.quantile(Pm[:, k], .95)))
                      for k in range(3)}
            if tr["kind"] == "M2":
                g["tau_metrics"] = {k: tau_metrics(rs, tr["tau"], k) for k in PRIORS_TAU}
            for rk, thx in (("d2", th_d2), ("fac", th_fac), ("mag", th_mag)):
                xs = ver(t, gen, rk)
                if xs:
                    g[rk] = dict(bf21_favour=count_block([x["bf"]["log10_BF21"] for x in xs], lambda z: z > STRONG),
                                 bf21_against=count_block([x["bf"]["log10_BF21"] for x in xs], lambda z: z < -STRONG),
                                 bf10_favour=count_block([x["bf"]["log10_BF10"] for x in xs], lambda z: z > STRONG),
                                 bf10_against=count_block([x["bf"]["log10_BF10"] for x in xs], lambda z: z < -STRONG),
                                 lam21_reject=count_block([x["lam21"] for x in xs], lambda z: z > thx["c21"]),
                                 lam10_reject=count_block([x["lam10"] for x in xs], lambda z: z > thx["c10"]))
            gc_ = [x["gencheck"] for x in by.get(("truth", t, gen, 1), []) if "gencheck" in x]
            if gc_:
                g["gencheck"] = {k: [float(np.quantile([z[k] for z in gc_], p)) for p in (.05, .5, .95)] for k in gc_[0]}
            rec[f"G{gen + 1}"] = g
        cal["truths"][tr["name"]] = dict(c=tr["c"], tau=tr["tau"], delta=tr["delta"], kind=tr["kind"], **rec)
    cal["o3_inversion"] = o3_inversion(by, th, rz)
    cal["o3_bayes"] = o3_bayes(by, rz)
    cal["flags"] = calibration_flags(cal, rz)
    mix = [x for x in rows if x["kind"] == "mix"]
    cal["reliability"] = {nm: reliability([x for x in mix if x["a"] == i]) for i, nm in
                          enumerate(("model_form", "G1", "G2"))}
    td = [x for x in rows if x["kind"] == "taud"]
    cal["taud_secondary"] = {nm: dict(bf21_favour=count_block([x["d1"]["bf"]["log10_BF21"] for x in td if x["a"] == i],
                                                              lambda z: z > STRONG),
                                      bf10_favour=count_block([x["d1"]["bf"]["log10_BF10"] for x in td if x["a"] == i],
                                                              lambda z: z > STRONG),
                                      lam21_reject=count_block([x["d1"]["lam21"] for x in td if x["a"] == i],
                                                               lambda z: z > th["c21"]),
                                      lam10_reject=count_block([x["d1"]["lam10"] for x in td if x["a"] == i],
                                                               lambda z: z > th["c10"]))
                             for i, nm in enumerate(("M0", "M1_c0.1"))}
    return cal


def o3_inversion(by, th, rz):
    T, sets, gr = S["T"], S["sets"], S["gr"]
    out = {}
    for t in sets["o3"]:
        tr = T[t]
        jt = [j for j, v in enumerate(gr["tau_inv"]) if abs(v - tr["tau"]) <= 1e-9][0]
        rec = {}
        for gen in (0, 1):
            rs = [x["d1"] for x in by.get(("truth", t, gen, 1), [])]
            ids = [inv_identified(r, th) for r in rs]
            joint = [i for i in ids if i["identified"]]
            cov = sum(1 for i in joint if jt in i["set"])
            cov_all = sum(1 for i in ids if jt in i["set"])
            wj, wc = wilson(len(joint), len(rs)), wilson(cov, len(joint))
            joint_ok = bool(rs and wj[0] >= JOINT_MIN)
            if len(joint) < COV_NMIN:
                cs, cok = "copertura non verificabile", False
            else:
                cok = bool(wc[0] >= COV_LO and wc[1] >= COV_HI)
                cs = "copertura verificata" if cok else "copertura non verificata"
            real = bool(gen == 0 or rz[t])
            rec[f"G{gen + 1}"] = dict(n=len(rs), joint=len(joint), joint_wilson=wj, joint_ok=joint_ok,
                                      coverage_identified=cov, coverage_wilson=wc, coverage_state=cs, coverage_ok=cok,
                                      coverage_before_selection=dict(k=cov_all, n=len(rs), wilson=wilson(cov_all, len(rs))),
                                      realized=real, passed=bool(joint_ok and cok and real))
        out[tr["name"]] = rec
    n21 = all(sum(1 for x in by.get(("truth", t, gen, 1), []) if x["d1"]["lam21"] > th["c21"]) <= FP_MAX
              and (gen == 0 or rz[t]) for t in sets["null21"] for gen in (0, 1))
    nodes_ok = [dict(tau=0.0, calibrated=bool(n21), note="tau = 0 node: Lambda21 calibration on the composite null")]
    for j, tau in enumerate(gr["tau_inv"]):
        if j == 0:
            continue
        trs = [t for t, x in enumerate(T) if x.get("o3_node") and abs(x["tau"] - tau) <= 1e-9]
        ok = all(sum(1 for x in by.get(("truth", t, gen, 1), []) if x["d1"]["ltau"][j] > th["ctau"][j]) <= FP_MAX
                 and (gen == 0 or rz[t]) for t in trs for gen in (0, 1))
        nodes_ok.append(dict(tau=tau, calibrated=bool(ok)))
    out["nodes"] = nodes_ok
    out["passed"] = bool(all(v[g]["passed"] for k, v in out.items() if k not in ("nodes",) for g in ("G1", "G2"))
                         and all(n["calibrated"] for n in nodes_ok))
    return out


def o3_bayes(by, rz):
    T, sets = S["T"], S["sets"]
    out = {}
    for t in sets["o3"]:
        tr = T[t]
        rec = {}
        lo, hi = PRIORS_TAU["primary"]
        for gen in (0, 1):
            rs = [x["d1"] for x in by.get(("truth", t, gen, 1), [])]
            joint = [r for r in rs if r["bf"]["log10_BF21"] > STRONG and r.get("ab_touches") is not None
                     and identification(r["tau"], r["ab_touches"])["identified"]]
            cov = sum(1 for r in joint if r["tau"]["primary"]["q"][0] <= tr["tau"] <= r["tau"]["primary"]["q"][2])
            wj, wc = wilson(len(joint), len(rs)), wilson(cov, len(joint))
            joint_ok = bool(rs and wj[0] >= JOINT_MIN)
            if len(joint) < COV_NMIN:
                cs, cok = "copertura non verificabile", False
            else:
                cok = bool(wc[0] >= COV_LO and wc[1] >= COV_HI)
                cs = "copertura verificata" if cok else "copertura non verificata"
            real = bool(gen == 0 or rz[t])
            rec[f"G{gen + 1}"] = dict(n=len(rs), joint=len(joint), joint_wilson=wj, joint_ok=joint_ok,
                                      coverage_identified=cov, coverage_wilson=wc, coverage_state=cs, coverage_ok=cok,
                                      tau_in_primary_support=bool(lo <= tr["tau"] <= hi), realized=real,
                                      passed=bool(joint_ok and cok and real and lo <= tr["tau"] <= hi))
        out[tr["name"]] = rec
    out["passed"] = bool(all(v[g]["passed"] for v in out.values() for g in ("G1", "G2")))
    return out


def calibration_flags(cal, rz):
    """Calibration and power flags of every reading (protocol sections 4 and 6); G2 needs realized truths."""
    T, sets = S["T"], S["sets"]
    tv = cal["truths"]
    nm = lambda t: T[t]["name"]  # noqa: E731

    def ok_fp(truths, f, role="realized"):
        return all(f(tv[nm(t)][g]) <= FP_MAX and tv[nm(t)][g][role] for t in truths for g in ("G1", "G2"))

    def pw(t, f, role="realized"):
        return all(tv[nm(t)][g][role] and f(tv[nm(t)][g]) >= POWER_MIN for g in ("G1", "G2"))
    d20, m1 = sets["delta20"], sets["m1_main"]
    fl = dict(
        bf21_favour_cal=ok_fp(sets["null21"], lambda g: g["log10_BF21"]["favour"]["k"]),
        bf21_against_cal=ok_fp([d20], lambda g: g["log10_BF21"]["against"]["k"]),
        bf21_power=pw(d20, lambda g: g["log10_BF21"]["favour"]["wilson"][0]),
        bf10_favour_cal=ok_fp([0], lambda g: g["log10_BF10"]["favour"]["k"]),
        bf10_against_cal=ok_fp([m1], lambda g: g["log10_BF10"]["against"]["k"], "realized_amp"),
        bf10_power=pw(m1, lambda g: g["log10_BF10"]["favour"]["wilson"][0], "realized_amp"),
        lam21_cal=ok_fp(sets["null21"], lambda g: g["lam21_reject"]["k"]),
        lam21_power=pw(d20, lambda g: g["lam21_reject"]["wilson"][0]),
        lam10_cal=ok_fp([0], lambda g: g["lam10_reject"]["k"]),
        lam10_power=pw(m1, lambda g: g["lam10_reject"]["wilson"][0], "realized_amp"))
    o2 = []
    for i, d in enumerate(DELTA0):
        trs = [t for t, x in enumerate(T) if x["kind"] == "M2" and x["delta"] >= d - 1e-12]
        o2.append(bool(ok_fp(trs, lambda g, i=i: g["o2_reject"][i]["k"])))
    fl["o2_delta0_calibrated"] = o2
    fl["o2_power_m1"] = pw(m1, lambda g: g["o2_reject"][DELTA0.index(0.20)]["wilson"][0])
    fl["o2_passed"] = bool(all(o2) and fl["o2_power_m1"])
    for rk in ("d2", "fac", "mag"):
        nulls = [t for t in sets["null21"] if rk in tv[nm(t)]["G1"]]
        fl[f"{rk}_lam21_cal"] = ok_fp(nulls, lambda g, rk=rk: g[rk]["lam21_reject"]["k"])
        fl[f"{rk}_bf21_favour_cal"] = ok_fp(nulls, lambda g, rk=rk: g[rk]["bf21_favour"]["k"])
        fl[f"{rk}_bf10_favour_cal"] = ok_fp([0], lambda g, rk=rk: g[rk]["bf10_favour"]["k"])
        fl[f"{rk}_lam10_cal"] = ok_fp([0], lambda g, rk=rk: g[rk]["lam10_reject"]["k"])
        if rk in tv[nm(m1)]["G1"]:
            fl[f"{rk}_lam10_power"] = pw(m1, lambda g, rk=rk: g[rk]["lam10_reject"]["wilson"][0], "realized_amp")
            fl[f"{rk}_bf10_against_cal"] = ok_fp([m1], lambda g, rk=rk: g[rk]["bf10_against"]["k"], "realized_amp")
            fl[f"{rk}_bf10_power"] = pw(m1, lambda g, rk=rk: g[rk]["bf10_favour"]["wilson"][0], "realized_amp")
        if rk in tv[nm(d20)]["G1"]:
            fl[f"{rk}_bf21_power"] = pw(d20, lambda g, rk=rk: g[rk]["bf21_favour"]["wilson"][0])
            fl[f"{rk}_lam21_power"] = pw(d20, lambda g, rk=rk: g[rk]["lam21_reject"]["wilson"][0])
            fl[f"{rk}_bf21_against_cal"] = ok_fp([d20], lambda g, rk=rk: g[rk]["bf21_against"]["k"])
    return fl


# ============================================================================ readings (protocol sections 4, 6, 7)

COND = " (condizionato ai prior e al modello di rumore)"


def bf_reading(v, fav_cal, ag_cal, power, big, small):
    if v > STRONG:
        txt = f"favore a {big}" if fav_cal else f"favore apparente a {big}, non calibrato"
    elif v < -STRONG:
        txt = f"favore a {small}" if ag_cal else f"favore apparente a {small}, non calibrato"
    else:
        txt = (f"{A.band(v)} ({'verso ' + big if v > 0 else 'verso ' + small}); evidenza non decisiva"
               + ("" if power else "; non decidibile per potenza"))
    return txt + COND


def lam_reading(v, c, cal, power, what):
    if not cal:
        return f"{what}: non calibrato"
    if v > c:
        return f"{what}: rifiuto calibrato ({v:.3f} > {c:.3f})"
    return f"{what}: nessun rifiuto " + ("al livello rilevabile" if power else "; non decidibile per potenza")


def verdict(b21, b10, fl):
    if b21 > STRONG and fl["bf21_favour_cal"]:
        return "forma 2 favorita (calibrata)"
    if b21 < -STRONG and fl["bf21_against_cal"]:
        if b10 > STRONG and fl["bf10_favour_cal"]:
            return "forma 1 favorita (calibrata)"
        if b10 > STRONG:
            return "M1 favorita su M2, quenching non sostenuto contro M0 (favore apparente a M1 su M0, non calibrato)"
        return "M1 favorita su M2, quenching non sostenuto contro M0"
    return bf_reading(b21, fl["bf21_favour_cal"], fl["bf21_against_cal"], fl["bf21_power"], "M2", "M1")


def tau_reading(b21, fl, ident_b, o3b, ident_i, o3i, lam_ok):
    """Protocol section 7: two publication paths, each with its own conditions and the reason of any block; otherwise the
    identification statement with what is missing."""
    fav = bool(b21 > STRONG and fl["bf21_favour_cal"])
    paths = dict(
        bayes={"favore calibrato a M2": fav, "O3 bayesiano superato": bool(o3b),
               "τ identificato sul dato (regola bayesiana)": bool(ident_b["identified"])},
        likelihood={"Λ₂₁ calibrato e significativo": bool(lam_ok), "O3 per inversione superato": bool(o3i),
                    "τ identificato sul dato (inversione)": bool(ident_i["identified"])})
    status = {k: dict(passed=all(v.values()), blocked_by=[c for c, ok in v.items() if not ok]) for k, v in paths.items()}
    if status["bayes"]["passed"]:
        text = "τ stimato (via bayesiana)"
    elif status["likelihood"]["passed"]:
        text = "τ stimato (via di verosimiglianza)"
    elif ident_b["identified"] or ident_i["identified"]:
        text = "τ identificato sul dato, stima non riportabile"
    else:
        text = "τ non identificato sul dato"
    fail = ([f"ampiezza ({k})" for k, v in ident_b["width_ok"].items() if not v]
            + [f"mediana ({k})" for k, v in ident_b["median_ok"].items() if not v]
            + (["profilo (a, b) su assi o bordi"] if not ident_b["profile_ok"] else [])
            + ([] if ident_i["detected"] else ["τ = 0 non escluso (Λ₂₁)"])
            + ([] if ident_i["set"] else ["insieme di inversione vuoto"])
            + ([] if ident_i["connected"] or not ident_i["set"] else ["insieme di inversione non connesso"])
            + ([] if ident_i["inside"] or not ident_i["set"] else ["insieme fuori da [0,5; 5] anni"]))
    return dict(text=text, paths=status, identification_failing=fail)


# ============================================================================ numeric check (protocol section 8)

def classes(rec, th):
    c = [rec["bf"]["log10_BF21"] > STRONG, rec["bf"]["log10_BF21"] < -STRONG, rec["bf"]["log10_BF10"] > STRONG,
         rec["bf"]["log10_BF10"] < -STRONG, rec["lam21"] > th["c21"], rec["lam10"] > th["c10"]]
    c += [v > th["cup"][i] for i, v in enumerate(rec["lup"])]
    c += [v > th["ctau"][j] for j, v in enumerate(rec["ltau"])]
    if rec.get("ab_touches") is not None:
        c += [identification(rec["tau"], rec["ab_touches"])["identified"], inv_identified(rec, th)["identified"]]
    return c


def near_threshold(rec, th):
    if rec["sigma_edge"]:
        return True
    for v in (rec["bf"]["log10_BF21"], rec["bf"]["log10_BF10"]):
        if min(abs(v - 1), abs(v + 1)) < 0.1:
            return True
    pairs = [(rec["lam21"], th["c21"]), (rec["lam10"], th["c10"])] + list(zip(rec["lup"], th["cup"])) + \
        list(zip(rec["ltau"], th["ctau"]))
    return any((abs(v - c) / c < 0.1) if c > 0 else (v <= TOL_LAM) for v, c in pairs)


def check_sample(rows, th):
    by = index_rows(rows)
    sel = []
    for t in S["sets"]["check"]:
        for gen in (0, 1):
            rs = by.get(("truth", t, gen, 1), [])
            chosen = [x for x in rs if x["r"] < CHECK_FIRST]
            for x in rs:
                if len(chosen) >= CHECK_MAX:
                    break
                if x["r"] >= CHECK_FIRST and near_threshold(x["d1"], th):
                    chosen.append(x)
            sel += chosen
    return sel


def fine_task(task):
    row, y1, y2, ab = response(task)
    return row_key(row), analyse(S["L"]["d1"], y1, U_for(y1, 0), ab=ab, fine=True)


def numeric_check(rows, th, procs, dry):
    sel = check_sample(rows, th)
    tasks = [(x["kind"], x["a"], x["b"], x["k"], x["r"], dry) for x in sel]
    with Pool(procs) as pool:
        res = dict(pool.map(fine_task, tasks, chunksize=1))
    dbf, dlam, changed = 0.0, 0.0, []
    for x in sel:
        a, b = x["d1"], res[row_key(x)]
        dbf = max(dbf, *(abs(a["bf"][k] - b["bf"][k]) for k in ("log10_BF21", "log10_BF10", "log10_BF20")))
        dlam = max(dlam, abs(a["lam21"] - b["lam21"]), abs(a["lam10"] - b["lam10"]),
                   *(abs(u - v) for u, v in zip(a["lup"], b["lup"])), *(abs(u - v) for u, v in zip(a["ltau"], b["ltau"])))
        if classes(a, th) != classes(b, th):
            changed.append(list(row_key(x)))
    return dict(n_sample=len(sel), max_abs_dlog10BF=dbf, max_abs_dLambda=dlam, tol_bf=TOL_BF, tol_lambda=TOL_LAM,
                within_tolerance=bool(dbf <= TOL_BF and dlam <= TOL_LAM), changed_classifications=changed,
                triggered=bool(changed))


# ============================================================================ observed (protocol sections 3, 4, 7)

def sigma_posterior(ll_marg, NT, gr, xs):
    out = {}
    curves = {"M0": [], "M1": [], "M2": []}
    for s in range(ll_marg.shape[1]):
        l0, l1, l2 = surfaces(ll_marg[:NT["nprod"], s], NT)
        ev = evidences(l0, l1, l2, gr["c"], gr["logtau"], PRIORS_C["primary"], PRIORS_TAU["primary"])
        for k in curves:
            curves[k].append(ev[k])
    for k, v in curves.items():
        v = np.array(v)
        w = np.exp(v - v.max())
        cdf = np.concatenate([[0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(xs))])
        cdf /= cdf[-1]
        out[k] = [float(10 ** np.interp(p, cdf, xs)) for p in (0.05, 0.5, 0.95)]
    return out


def all_bf(l0, l1, l2, gr):
    bf, pr = {}, {}
    for kc, cmax in PRIORS_C.items():
        for kt, tau in PRIORS_TAU.items():
            ev = evidences(l0, l1, l2, gr["c"], gr["logtau"], cmax, tau)
            bf[f"{kc}/{kt}"] = bayes_factors(ev)
            pr[f"{kc}/{kt}"] = model_probs(ev)
    return bf, pr


def convergence(y, U, rec_bf):
    """Observed only: doubled resolution (c step 0.01, 61 regular tau nodes plus the exact ones, 81 sigma nodes)."""
    ref, gr = S["ref"], S["gr"]
    cf = np.unique(np.round(np.concatenate([np.arange(0.0, 0.8001, 0.01), C_N]), 10))
    reg = np.linspace(np.log10(TAU_LIM[0]), np.log10(TAU_LIM[1]), 61)
    extra = np.log10(list(TAU_FIXED) + [v for t in PRIORS_TAU.values() for v in t] + [gr["tau20"], gr["tau30"]])
    ltf = np.unique(np.round(np.concatenate([reg, extra]), 12))
    nodes = [(0.0, 0.0)] + [(c, 0.0) for c in cf[cf > 0]] + [(c, 10 ** t) for c in cf[cf > 0] for t in ltf]
    L = S["L"]["d1"].with_sigma(np.logspace(np.log10(SIG_LO), np.log10(SIG_HI), N_SIG_FINE))
    e = np.empty(len(nodes))
    for i0 in range(0, len(nodes), 400):
        gm = g_vectors(S["F"], ref, nodes[i0:i0 + 400])
        Qt, lam = L.spectral(gm)
        e[i0:i0 + len(gm)] = evid_sigma(ll_fast(L, y, U, which=("marg",), gmat=gm, Qt=Qt, lam=lam)["marg"], L.xs)
    nc = int((cf > 0).sum())
    NTf = dict(ncpos=nc, ntau=len(ltf))
    l0, l1, l2 = surfaces(e, NTf)
    out, worst = {}, 0.0
    for kc, cmax in PRIORS_C.items():
        for kt, tau in PRIORS_TAU.items():
            b = bayes_factors(evidences(l0, l1, l2, cf, ltf, cmax, tau))
            out[f"{kc}/{kt}"] = b
            worst = max(worst, *(abs(b[k] - rec_bf[f"{kc}/{kt}"][k]) for k in b))
    return dict(max_abs_dlog10BF=worst, bf_fine=out)


def trap_weights(x):
    """Trapezoid weights on a (non-uniform) grid: half steps at both ends."""
    w = np.zeros(len(x))
    d = np.diff(x)
    w[:-1] += d / 2
    w[1:] += d / 2
    return w


def weighted_quantiles(v, w, ps=(0.05, 0.5, 0.95)):
    """Quantiles of a discrete distribution; weights of equal values are summed before interpolating."""
    vals, inv = np.unique(np.round(np.asarray(v, float).ravel(), 12), return_inverse=True)
    ww = np.bincount(inv, weights=np.asarray(w, float).ravel())
    cw = np.cumsum(ww)
    cw /= cw[-1]
    return [float(np.interp(p, cw, vals)) for p in ps]


def posterior_c_delta(l1, l2, gr, ref):
    """After O2 only (protocol section 7): 5-95 % posterior quantiles of c under M1 and M2 and of delta under M2 (primary
    priors, trapezoid rule as in section 3)."""
    cg, lt = gr["c"], gr["logtau"]
    mc = cg <= PRIORS_C["primary"] + 1e-12
    lo, hi = np.log10(PRIORS_TAU["primary"][0]), np.log10(PRIORS_TAU["primary"][1])
    mt = (lt >= lo - 1e-12) & (lt <= hi + 1e-12)
    x, z = cg[mc], lt[mt]
    L2 = l2[np.ix_(mc, mt)]
    E = np.exp(L2 - L2.max())
    cm2 = np.log(E @ trap_weights(z))                                   # marginal over log10 tau, as a function of c
    W = E * trap_weights(x)[:, None] * trap_weights(z)[None, :]
    C, Tt = np.meshgrid(x, 10 ** z, indexing="ij")
    D = delta_of(C, Tt, ref)
    return dict(c_M1=c_density(l1, cg, quantiles=True)["q"], c_M2=c_density(np.concatenate([cm2, l1[~mc]]), cg,
                                                                            quantiles=True)["q"],
                delta_M2=weighted_quantiles(D, W))


def observed_analysis(y1, y2, cal, fine):
    L, NT, gr, ref = S["L"], S["NT"], S["gr"], S["ref"]
    th, fl = cal["thresholds"], cal["flags"]
    U1 = U_for(y1, 0)
    rec = analyse(L["d1"], y1, U1, full=True, ab=True, fine=fine, est=False)
    l0, l1, l2, lp, ll, xsw, xh = rec.pop("_l")
    bf, pr = all_bf(l0, l1, l2, gr)
    b21, b10 = bf["primary/primary"]["log10_BF21"], bf["primary/primary"]["log10_BF10"]
    res = dict(bf=bf, P=pr, tau=rec["tau"], c_density_M1=c_density(l1, gr["c"]),
               sigma_posterior=sigma_posterior(ll["marg"], NT, gr, xsw), lambda21=rec["lam21"],
               lambda10=rec["lam10"], lambda_up=rec["lup"], lambda_tau=rec["ltau"], ab_touches=rec["ab_touches"])
    sens = {}
    for nm, (m, sd) in ALPHA_SENS.items():
        llm, wm = windowed(L["d1"], y1, U1, which=("marg",), pa=1.0 / sd ** 2, mean=m)
        a0, a1, a2 = surfaces(evid_sigma(llm["marg"][:NT["nprod"]], L["d1"].xs[wm]), NT)
        sens[nm] = bayes_factors(evidences(a0, a1, a2, gr["c"], gr["logtau"], PRIORS_C["primary"], PRIORS_TAU["primary"]))
    res["alpha_prior_sensitivity"] = sens
    res["convergence"] = convergence(y1, U1, bf)
    res["readings"] = dict(
        bf21=bf_reading(b21, fl["bf21_favour_cal"], fl["bf21_against_cal"], fl["bf21_power"], "M2", "M1"),
        bf10=bf_reading(b10, fl["bf10_favour_cal"], fl["bf10_against_cal"], fl["bf10_power"], "M1", "M0"),
        verdict=verdict(b21, b10, fl),
        lambda21=lam_reading(rec["lam21"], th["c21"], fl["lam21_cal"], fl["lam21_power"], "Λ₂₁ (forma 2 contro forma 1)"),
        lambda10=lam_reading(rec["lam10"], th["c10"], fl["lam10_cal"], fl["lam10_power"], "Λ₁₀ (forma 1 contro M0)"),
        O1="O1 non valutato con calibrazione")
    rej = up_rejections(rec["lup"], th)
    usable = [all(fl["o2_delta0_calibrated"][i:]) for i in range(len(DELTA0))]
    dup = next((DELTA0[i] for i in range(len(DELTA0)) if rej[i] and usable[i]), None)
    res["O2"] = dict(rejected=rej, calibrated=fl["o2_delta0_calibrated"], delta_up=dup, passed=fl["o2_passed"],
                     reading=(f"δ < {dup:g} (95 % calibrato sul reticolo verificato)" if dup is not None
                              else "nessun margine dichiarabile"))
    ident_b = identification(rec["tau"], rec["ab_touches"])
    ident_i = inv_identified(rec, th)
    sy = [gr["tau_inv"][j] for j in ident_i["set"]]
    res["tau_inversion"] = dict(set_years=sy, hull_years=([min(sy), max(sy)] if sy else None), **ident_i)
    res["tau_identification_bayes"] = ident_b
    lam_ok = bool(fl["lam21_cal"] and rec["lam21"] > th["c21"])
    res["tau_reading"] = tau_reading(b21, fl, ident_b, cal["o3_bayes"]["passed"], ident_i, cal["o3_inversion"]["passed"],
                                     lam_ok)
    lh = rec["lhat"]
    n = L["d1"].n
    k0 = L["d1"].p + 1
    res["BIC"] = dict(dBIC_M1_M0=-2 * (lh["M1"] - lh["M0"]) + np.log(n), dBIC_M2_M1=-2 * (lh["M2"] - lh["M1"]) + np.log(n),
                      k=[k0, k0 + 1, k0 + 2], n=n)
    taus = 10 ** gr["logtau"]
    Rt = []
    for t in taus:
        m = (NT["kind"] == "M2") & (np.abs(NT["tau"] - t) <= 1e-9 * t)
        Rt.append(float(np.exp(max(lp[0], lp[m].max()) - lh["M2"])))
    res["R_tau"] = dict(tau_years=taus.tolist(), R=Rt)
    U2 = U_for(y2, 1)
    d2 = analyse_small(L["d2"], y2, U2, fine=fine)
    t2 = cal["thresholds_d2"]
    res["lag2"] = dict(stats=d2, readings=dict(
        bf10=bf_reading(d2["bf"]["log10_BF10"], fl["d2_bf10_favour_cal"], fl.get("d2_bf10_against_cal", False),
                        fl.get("d2_bf10_power", False), "M1", "M0"),
        bf21=bf_reading(d2["bf"]["log10_BF21"], fl["d2_bf21_favour_cal"], fl.get("d2_bf21_against_cal", False),
                        fl.get("d2_bf21_power", False), "M2", "M1"),
        lambda21=lam_reading(d2["lam21"], t2["c21"], fl["d2_lam21_cal"], fl.get("d2_lam21_power", False), "Λ₂₁ (Δ = 2)"),
        lambda10=lam_reading(d2["lam10"], t2["c10"], fl["d2_lam10_cal"], fl.get("d2_lam10_power", False), "Λ₁₀ (Δ = 2)")))
    for era in ("fac", "mag"):
        Le = L[era]
        e = analyse_small(Le, y1[Le.rows], U1[Le.rows], fine=fine)
        te = cal[f"thresholds_{era}"]
        res[f"era_{era}"] = dict(n=int(Le.n), groups=int(Le.p), stats=e, readings=dict(
            bf10=bf_reading(e["bf"]["log10_BF10"], fl[f"{era}_bf10_favour_cal"], fl.get(f"{era}_bf10_against_cal", False),
                            fl.get(f"{era}_bf10_power", False), "M1", "M0"),
            bf21=bf_reading(e["bf"]["log10_BF21"], fl[f"{era}_bf21_favour_cal"], fl.get(f"{era}_bf21_against_cal", False),
                            fl.get(f"{era}_bf21_power", False), "M2", "M1"),
            lambda21=lam_reading(e["lam21"], te["c21"], fl[f"{era}_lam21_cal"], fl.get(f"{era}_lam21_power", False),
                                 f"Λ₂₁ ({era})"),
            lambda10=lam_reading(e["lam10"], te["c10"], fl[f"{era}_lam10_cal"], fl.get(f"{era}_lam10_power", False),
                                 f"Λ₁₀ ({era})")))
    res["gencheck"] = gen_check(y1)
    if fl["o2_passed"]:                                                 # access to the fit (protocol section 7)
        F = S["F"]
        Sc, _ = F.profile(y1[:, None])
        ref_s3 = json.loads(CLONG_JSON.read_text())["secondary3"]["sse_profile"]
        dev = float(np.max(np.abs(Sc[:, 0] - np.array(ref_s3)) / np.maximum(np.abs(np.array(ref_s3)), 1e-300)))
        if dev > 1e-9:
            raise SystemExit(f"A-L stopped: SSE profile differs from C long secondary 3 by {dev}")
        j = int(np.argmax(lp))
        cj, tj = float(NT["c"][j]), float(NT["tau"][j])
        sj = float(10 ** xh[j])                                         # position of the recorded maximum
        Ld = L["d1"]
        Sig = Ld.Sf + sj ** 2 * Ld.K + (U1 * Ld.omega) @ U1.T
        Z = Ld.G * Ld.g[j][:, None]
        Si = np.linalg.solve(Sig, Z)
        alpha = np.linalg.solve(Z.T @ Si, Si.T @ y1)
        res["fit"] = dict(argmax=dict(c=cj, tau_years=tj, delta=float(NT["delta"][j]), kind=str(NT["kind"][j]),
                                      sigma_s=sj, alpha_gls_at_Tref=alpha.tolist()),
                          posterior_intervals_90=posterior_c_delta(l1, l2, gr, ref),
                          c_long_sse_check_max_rel=dev)
    else:
        res["fit"] = "accesso al fit chiuso (O2 non superato): massimi non letti come stime"
    return res


# ============================================================================ freeze, verify, chain, run

def all_seeds(dry=False):
    s = [seed_of("truth", t, g, k, r, dry) for t in range(len(S["T"])) for g in (0, 1) for k in (0, 1) for r in range(N_REP)]
    s += [seed_of("mix", m, 0, 0, r, dry) for m in range(3) for r in range(N_MIX)]
    s += [seed_of("taud", m, 0, 0, r, dry) for m in range(2) for r in range(N_REP)]
    return s


def inputs():
    extra = [PROTOCOL, Path("scripts/eq8_al_bayes.py"), Path(A.__file__), Path(A.E.__file__), Path(A.EB.__file__), CELLS_REF,
             CLONG_JSON]
    out, seen = [], set()
    for p in list(CL.inputs()) + extra:
        k = str(Path(p).resolve())
        if k not in seen:
            seen.add(k)
            out.append(Path(p))
    return out


def keys_table():
    return S["df"][["hemisphere", "y", "cycle", "era", "instrument", "n_support", "Abar", "T", "abs_rate"]].copy()


def keys_bytes():
    return keys_table().to_csv(index=False).encode()


def keys_ok(path, h):
    b = Path(path).read_bytes()
    return b == keys_bytes() and hashlib.sha256(b).hexdigest() == h


def design_record():
    T, gr, ref, NT = S["T"], S["gr"], S["ref"], S["NT"]
    L = S["L"].get("d1")
    rec = dict(n_cells=S["n"], groups=int(S["F"].G.shape[1]), ref=ref, tau20=gr["tau20"], tau30=gr["tau30"],
               n_c=len(gr["c"]), n_tau=len(gr["logtau"]), n_nodes=len(NT["nodes"]), n_product=NT["nprod"],
               n_frontier_extra=int((NT["kind"] == "M2x").sum()), ab_shape=S["ab_shape"], tau_inv=gr["tau_inv"],
               truths=[dict(t=i, **{k: v for k, v in x.items()}) for i, x in enumerate(T)],
               support_matrix={x["name"]: {k: bool(v[0] <= x["tau"] <= v[1]) for k, v in PRIORS_TAU.items()}
                               for x in T if x["kind"] == "M2"},
               sets={k: ([T[i]["name"] for i in v] if isinstance(v, list) else T[v]["name"]) for k, v in S["sets"].items()},
               trajectory_sg_interpolated={h: {k: v for k, v in S["trinfo"][h].items() if k != "interpolated_mask"}
                                           for h in "NS"},
               scale_groups=[list(g) for g in S["groups_unc"]], omega=S["B"][0].omega.tolist())
    if L is not None:
        rec["eig_K"] = [float(np.linalg.eigvalsh(L.K).min()), float(np.linalg.eigvalsh(L.K).max())]
        rec["eig_Sf_rel_K"] = [float(L.lf.min()), float(L.lf.max())]
    rec["predictors_sha256"] = hashlib.sha256(keys_table().to_csv(index=False).encode()).hexdigest()
    return rec


def freeze(approval):
    if not approval.strip() or not PROTOCOL.exists():
        raise SystemExit("A-L refused: freeze needs the frozen protocol docs/PROTOCOL_EQ8_AL.md and an approval")
    setup(levels=("d1",), ab=False)
    seeds = all_seeds()
    if len(set(seeds)) != len(seeds) or min(seeds) < SEED_RANGE[0] or max(seeds) > SEED_RANGE[1]:
        raise SystemExit("A-L refused: expanded seeds not distinct or outside the registered range")
    OUT.mkdir(parents=True, exist_ok=True)
    kf = OUT / "KEYS_AL.csv"
    with open(kf, "xb") as fh:
        fh.write(keys_bytes())
    rec = dict(stage="A-L", approval=approval, seed_range=list(SEED_RANGE), n_seeds=len(seeds), n_rep=N_REP, n_mix=N_MIX,
               n_sig=N_SIG, frozen=time.strftime("%Y-%m-%d %H:%M:%S"), sha256={str(p): sha(p) for p in inputs()},
               keys_sha256=sha(kf), design=design_record())
    with open(OUT / "FREEZE_AL.json", "x") as fh:
        fh.write(dumps(rec, indent=1))
    print(dumps({k: v for k, v in rec.items() if k != "design"}, indent=1))


def verify():
    rec = json.loads((OUT / "FREEZE_AL.json").read_text())
    if rec.get("stage") != "A-L" or not rec.get("approval") or rec.get("n_rep") != N_REP or rec.get("n_mix") != N_MIX:
        raise SystemExit("A-L refused: receipt stage, approval or sizes")
    if set(rec["sha256"]) != {str(p) for p in inputs()}:
        raise SystemExit("A-L refused: receipt inputs differ from the code")
    for p, h in rec["sha256"].items():
        if sha(p) != h:
            raise SystemExit(f"A-L refused: {p} differs from the receipt")
    if not keys_ok(OUT / "KEYS_AL.csv", rec["keys_sha256"]):
        raise SystemExit("A-L refused: keys differ from the frozen keys")
    if design_record()["predictors_sha256"] != rec["design"]["predictors_sha256"]:
        raise SystemExit("A-L refused: predictors differ from the receipt")


def hold_s5_lock():
    """Waits for the S5 lock and keeps it for the whole run (no gap between release by another run and acquisition)."""
    fh = open(S5_DIR / "run.lock", "a")
    fcntl.flock(fh, fcntl.LOCK_EX)
    if not (S5_DIR / "S5_DONE").exists():
        raise SystemExit("A-L: S5 not done (S5_DONE missing); not started")
    return fh


def chain_check():
    """Programme sections 2 and 5: A-T finished with code 0, its run receipt present with verified products, no stop line."""
    lines = [x for x in (AT_LOG.read_text().splitlines() if AT_LOG.exists() else []) if x.strip()]
    if not lines or not re.search(r"A-T terminato con codice 0\s*$", lines[-1]):
        raise SystemExit("A-L: A-T not finished with code 0 (at_corsa.log); not started")
    rr = AT_DIR / "RUN_RECEIPT_AT.json"
    if not rr.exists():
        raise SystemExit("A-L: RUN_RECEIPT_AT.json missing; not started")
    rec = json.loads(rr.read_text())
    if rec.get("freeze_receipt_sha256") != sha(AT_DIR / "FREEZE_AT.json"):
        raise SystemExit("A-L: FREEZE_AT.json differs from the A-T run receipt; not started")
    expected = {"REPLICATES_AT.jsonl", "SUMMARY_AT.json", "CALIBRATION_AT_01b.json", "CALIBRATION_AT_09.json"}
    if set(rec.get("products", {})) != expected:
        raise SystemExit("A-L: A-T run receipt does not list exactly the expected products; not started")
    for name, h in rec["products"].items():
        if sha(AT_DIR / name) != h:
            raise SystemExit(f"A-L: A-T product {name} differs from its run receipt; not started")
    log = (AT_DIR / "run.log").read_text() if (AT_DIR / "run.log").exists() else ""
    if re.search(r"A-T stopped|A-T refused|Traceback", log):
        raise SystemExit("A-L: stop line in the A-T log; not started")


def read_rows(path):
    rows = []
    if path.exists():
        text = path.read_text()
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                if i == len(lines) - 1 and not text.endswith("\n"):
                    continue
                raise SystemExit(f"A-L stopped: corrupted line {i} in {path}")
    return rows


def run_tasks(tasks, path, procs, dry):
    want = {task_key(t): seed_of(t[0], t[1], t[2], t[3], t[4], dry) for t in tasks}
    rows = [x for x in read_rows(path) if row_key(x) in want and x["seed"] == want[row_key(x)]]
    seen, uniq = set(), []
    for x in rows:
        if row_key(x) not in seen:
            seen.add(row_key(x))
            uniq.append(x)
    rows = uniq
    todo = [t for t in tasks if task_key(t) not in seen]
    print(f"{len(tasks) - len(todo)} tasks done, {len(todo)} to run ({path.name})", flush=True)
    write_atomic(path, "".join(dumps(x) + "\n" for x in rows))
    t0 = time.time()
    if todo:
        with Pool(procs) as pool, open(path, "a") as fh:
            for k, row in enumerate(pool.imap_unordered(one_task, todo, chunksize=2)):
                if row["seed"] != want.get(row_key(row)):
                    raise SystemExit(f"A-L stopped: replicate {row_key(row)} with an unexpected seed")
                fh.write(dumps(row) + "\n")
                fh.flush()
                rows.append(row)
                if (k + 1) % 1000 == 0:
                    print(f"{k + 1}/{len(todo)} tasks, {time.time() - t0:.0f} s", flush=True)
    if {row_key(x) for x in rows} != set(want) or len(rows) != len(want):
        raise SystemExit("A-L stopped: replicate keys or seeds differ from the expected set")
    return rows


def write_once(path, text, dry):
    if path.exists() and not dry:
        if path.read_text() != text:
            raise SystemExit(f"A-L stopped: {path} exists and differs from the recomputed content")
        return
    write_atomic(path, text)


def run(procs, out, dry=False, limit=None):
    out.mkdir(parents=True, exist_ok=True)
    lock = None
    if not dry:
        lock = hold_s5_lock()
        chain_check()
    setup(with_values=not dry)
    if not dry:
        verify()
        if not (out / "RUN_STARTED").exists():
            write_atomic(out / "RUN_STARTED", time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    # ---- the response: only for the M1 fit that fixes the generators (protocol sections 1 and 5) ----
    if dry:
        y1, y2 = CL.synthetic_values(S["df"], S["frame"], S["mins"], S["comp"], DRY_RESPONSE_SEED)
    else:
        if not (out / "RESPONSE_OPENED").exists():
            write_atomic(out / "RESPONSE_OPENED", time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
        y1, y2 = CL.attach_yields(S["df"])
    y1, y2 = np.asarray(y1, float), np.asarray(y2, float)
    if not (np.isfinite(y1).all() and np.isfinite(y2).all()):
        raise SystemExit("A-L stopped: non-finite yields")
    gp = generator_params(y1, y2)
    write_once(out / "GENERATOR_AL.json", dumps(gp, indent=1), dry)
    real = realization()
    write_once(out / "REALIZATION_AL.json", dumps(real, indent=1), dry)
    for t in range(len(S["T"])):
        truth_P(t)
    for t in (0, S["sets"]["m1_main"]):
        truth_P(t, decay=True)
    tasks = task_list(dry, limit)
    rows = run_tasks(tasks, out / "REPLICATES_AL.jsonl", procs, dry)
    th = thresholds(index_rows(rows))
    print("provisional thresholds:", dumps({k: v for k, v in th.items() if not k.endswith("_from")}), flush=True)
    # ---- numeric check (protocol section 8) ----
    S["L"] = {}
    gc.collect()
    S["L"] = build_levels(N_SIG_FINE, ("d1",), ab=True)
    chk = numeric_check(rows, th, procs, dry)
    fine = chk["triggered"]
    if fine:
        print("numeric check: classification changed, every statistic recomputed with the fine procedure", flush=True)
        S["L"] = build_levels(N_SIG_FINE)
        S["fine"] = True
        rows = run_tasks(tasks, out / "REPLICATES_AL_FINE.jsonl", procs, dry)
    else:
        S["L"] = {}
        gc.collect()
        S["L"] = build_levels(N_SIG)
    write_once(out / "NUMERIC_CHECK_AL.json", dumps(chk, indent=1), dry)
    cal = calibration(rows, real)
    cal.update(numeric_check=chk, fine_procedure=bool(fine))
    cal_text = dumps(cal, indent=1)
    write_once(out / "CALIBRATION_AL.json", cal_text, dry)
    cal_sha = sha(out / "CALIBRATION_AL.json")
    print("CALIBRATION_AL.json written before every observed test, evidence, posterior and inversion:", cal_sha, flush=True)
    # ---- observed (after the calibration) ----
    obs = observed_analysis(y1, y2, cal, fine)
    write_once(out / "OBSERVED_AL.json", dumps(obs, indent=1), dry)
    summary = dict(stage="A-L", dry_synthetic=dry, calibration_sha256=cal_sha, fine_procedure=bool(fine),
                   readings=obs["readings"], O2=obs["O2"], tau_reading=obs["tau_reading"],
                   tau_inversion=obs["tau_inversion"]["set_years"], BIC=obs["BIC"],
                   bf_primary=obs["bf"]["primary/primary"], P_primary=obs["P"]["primary/primary"],
                   o3_bayes_passed=cal["o3_bayes"]["passed"], o3_inversion_passed=cal["o3_inversion"]["passed"],
                   flags=cal["flags"], thresholds={k: v for k, v in cal["thresholds"].items() if not k.endswith("_from")})
    write_once(out / "SUMMARY_AL.json", dumps(summary, indent=1), dry)
    if not dry:
        prods = ["REPLICATES_AL.jsonl", "GENERATOR_AL.json", "REALIZATION_AL.json", "NUMERIC_CHECK_AL.json",
                 "CALIBRATION_AL.json", "OBSERVED_AL.json", "SUMMARY_AL.json"] + (["REPLICATES_AL_FINE.jsonl"] if fine else [])
        write_once(out / "RUN_RECEIPT_AL.json", dumps(dict(freeze_receipt_sha256=sha(OUT / "FREEZE_AL.json"),
                                                            products={p: sha(out / p) for p in prods}), indent=1), dry)
    print(dumps(summary, indent=1), flush=True)
    if lock is not None:
        lock.close()


# ============================================================================ selftest, design, timing

def realistic_response():
    """Selftest and timing only: G2 trajectory with kappa 0.007 (the order of C long's kappa) and epoch noise 0.25 (the
    order of C long's sigma_sol); no observed value."""
    g2 = S["g2"]
    Pr = g2.trajectories({c: 0.007 for c in g2.cols})
    Vr = g2.epoch_values(Pr) + g2.epoch_noise(np.random.default_rng(DRY_RESPONSE_SEED + 1), 0.25)
    return g2.yields(Vr)


def selftest():
    t0 = time.time()
    setup(levels=("d1", "d2", "fac", "mag"), ab=True)
    print(f"setup and precomputation {time.time() - t0:.0f} s", flush=True)
    ref, gr, T, NT, sets = S["ref"], S["gr"], S["T"], S["NT"], S["sets"]
    # references, truths, sets
    for v, e in zip((ref["Tref"], ref["q1"], ref["q3"]), EXPECTED_REF):
        assert abs(v - e) <= 5e-6, (v, e)
    assert abs(gr["tau20"] - 2.4089) < 5e-5 and abs(gr["tau30"] - 3.3448) < 5e-5
    assert abs(delta_of(C_MAIN, 1.0, ref) - 0.04623) < 5e-6
    assert abs(tau_of(C_MAIN, 0.10, ref) - 1.5409) < 5e-5 and abs(tau_of(C_MAIN, 0.50, ref) - 6.5896) < 5e-5
    assert len(T) == 59, len(T)
    for t in sets["o3"]:
        assert T[t]["c"] == C_MAIN
    print("references, implied tau and truths:", ref, gr["tau20"], gr["tau30"], len(T), flush=True)
    # seeds
    sd = all_seeds()
    assert len(set(sd)) == len(sd) and min(sd) >= SEED_RANGE[0] and max(sd) <= SEED_RANGE[1]
    sdd = all_seeds(dry=True)
    assert len(set(sdd)) == len(sdd) and not set(sd) & set(sdd)
    print(f"{len(sd)} seeds distinct inside {SEED_RANGE}; dry seeds disjoint", flush=True)
    # grids: prior limits are nodes; extended grid
    for lo, hi in PRIORS_TAU.values():
        assert np.min(np.abs(gr["logtau"] - np.log10(lo))) < 1e-12 and np.min(np.abs(gr["logtau"] - np.log10(hi))) < 1e-12
    for t in gr["tau_inv"][1:]:
        assert np.min(np.abs(10 ** gr["logtau"] - t)) <= 1e-9 * t
    # c = 0 row of M2 equals M0; g at c = 0 is one
    assert np.allclose(g_vectors(S["F"], ref, [(0.0, 2.0), (0.0, 0.0)]), 1.0)
    # constant likelihood -> BF = 1 and posterior = prior
    l0c, l1c, l2c = 0.0, np.zeros(len(gr["c"])), np.zeros((len(gr["c"]), len(gr["logtau"])))
    for kc, cmax in PRIORS_C.items():
        for kt, tau in PRIORS_TAU.items():
            b = bayes_factors(evidences(l0c, l1c, l2c, gr["c"], gr["logtau"], cmax, tau))
            assert max(abs(v) for v in b.values()) < 1e-12
            tp = tau_posterior(l2c, gr["c"], gr["logtau"], cmax, tau)
            assert np.allclose(tp["q"], tp["prior_q"], rtol=1e-9) and abs(tp["P_lt_1yr"] - tp["prior_P_lt_1yr"]) < 1e-9
    pcd = posterior_c_delta(l1c, l2c, gr, ref)
    assert np.allclose(pcd["c_M1"], [0.025, 0.25, 0.475], atol=1e-9) and np.allclose(pcd["c_M2"], [0.025, 0.25, 0.475], atol=1e-9)
    # sigma_max: maximum at the edge keeps value and position of the edge; interior vertex
    xs_ = np.linspace(0, 1, 11)
    v_, e_, x_ = sigma_max(np.array([-(xs_ - 1.3) ** 2, -(xs_ - 0.43) ** 2]), xs_, positions=True)
    assert e_[0] and not e_[1] and abs(x_[0] - 1.0) < 1e-12 and abs(v_[0] + 0.09) < 1e-12
    assert abs(x_[1] - 0.43) < 1e-12 and abs(v_[1]) < 1e-12
    print("constant likelihood: BF = 1 and posterior = prior for all 18 prior pairs; c quantiles under M1 and M2 equal the "
          "uniform prior; sigma maximum at the edge keeps the edge position", flush=True)
    # fast likelihood against the dense reference
    rng = np.random.default_rng(7)
    syn = CL.synthetic_values(S["df"], S["frame"], S["mins"], S["comp"], DRY_RESPONSE_SEED)
    for lvn, y in (("d1", syn[0]), ("d2", syn[1]), ("fac", syn[0]), ("mag", syn[0])):
        L = S["L"][lvn]
        yy = y if L.rows is None else y[L.rows]
        U = U_for(syn[0 if lvn != "d2" else 1], 0 if lvn != "d2" else 1)
        U = U if L.rows is None else U[L.rows]
        ll = ll_fast(L, yy, U)
        llm = ll_fast(L, yy, U, which=("marg",), pa=1 / 0.1 ** 2, mean=0.1)["marg"]
        worst = 0.0                                                   # tolerance 1e-8 + 1e-11 |l| (double precision)
        for k in rng.choice(L.g.shape[0], 6, replace=False).tolist() + [0, L.g.shape[0] - 1]:
            for s in (0, 17, len(L.sig) - 1):
                for v, ref_ in ((ll["prof"][k, s], ll_direct(L, L.g[k], yy, U, L.sig[s])),
                                (ll["marg"][k, s], ll_direct(L, L.g[k], yy, U, L.sig[s], alpha=(0.0, ALPHA_SD))),
                                (llm[k, s], ll_direct(L, L.g[k], yy, U, L.sig[s], alpha=(0.1, 0.1)))):
                    worst = max(worst, abs(v - ref_) / (1e-8 + 1e-11 * abs(ref_)))
        assert worst <= 1.0, (lvn, worst)
        if lvn == "d1":
            lab = ll_fast(L, yy, U, which=("prof",), ab=True)["prof"]
            k = 777
            r_ = ll_direct(L, L.gab[k], yy, U, L.sig[5])
            assert abs(lab[k, 5] - r_) <= 1e-8 + 1e-11 * abs(r_)
            v, r_ = ll_node_sigma(L, L.g[k], yy, U, 0.3137), ll_direct(L, L.g[k], yy, U, 0.3137)
            assert abs(v - r_) <= 1e-8 + 1e-11 * abs(r_)
        print(f"level {lvn}: fast likelihoods equal the dense reference (max diff / (1e-8 + 1e-11 |l|) = {worst:.2f})", flush=True)
    # SSE with weights w and alpha profiled equals Forms.grid_sse of C long on the whole C long grid
    F = S["F"]
    Y = np.column_stack([syn[0], syn[0] * 1.3 + 0.01 * rng.standard_normal(S["n"])])
    tr2 = ref["Tref"] ** 2
    worst = 0.0
    for tau in CL.TAU_GRID:
        Sg = F.grid_sse(tau, Y)
        gm = g_vectors(F, ref, [(c_of_a(a, tr2), tau) for a in F.agrid])
        for j in range(len(F.agrid)):
            g = gm[j]
            al = (F.G.T @ (F.w[:, None] * Y * g[:, None])) / (F.G.T @ (F.w * g ** 2))[:, None]
            sse = (F.w[:, None] * (Y - (F.G @ al) * g[:, None]) ** 2).sum(0)
            worst = max(worst, float(np.max(np.abs(sse - Sg[j]) / np.abs(Sg[j]))))
    assert worst <= 1e-9, worst
    print(f"SSE with weights w equals Forms.grid_sse on the whole C long grid (max rel {worst:.1e})", flush=True)
    # G2 with q = 1 equals C long; source factor formula; G1 with g = 1 equals C long multipliers
    kap = {c: 0.3 for c in S["g2"].cols}
    P0 = S["g2"].trajectories(kap)
    P1 = g2_trajectory(S["g2"], kap, 0.0, 0.0)
    P2 = S["g2"].trajectories(kap, {h: np.ones(len(S["g2"].tr[h]["cr"])) for h in "NS"})
    assert all(np.array_equal(P0[h], P1[h]) and np.allclose(P0[h], P2[h], rtol=0, atol=0) for h in "NS")
    q = q_source("N", 0.2, 2.0, S["trT"], S["trTd"])
    a = 0.2 / (0.8 * tr2)
    assert np.allclose(q, (1 + a * tr2) / (1 + a * (S["trT"]["N"] ** 2 + 4.0 * S["trTd"]["N"] ** 2)))
    gp = generator_params(*syn)
    r1 = np.random.default_rng(123)
    y1g, _ = g1_draw(0.0, 0.0, r1)
    m = CL.multipliers(np.random.default_rng(123), S["years"], CL.L_BLOCK)
    assert np.allclose(y1g, S["gen"]["alpha_cells"][0] + S["gen"]["resid"][0] * m)
    print("G2 with q = 1 and G1 with g = 1 equal C long", flush=True)
    # observation-error covariance against 20 000 G2 draws (sigma_sol = 0)
    B = S["B"][0]
    kv = B.kappa_of(S["gen"]["alpha_cells"][0])
    kd = dict(zip(B.cols, kv))
    P = S["g2"].trajectories(kd)
    base = S["g2"].yields(S["g2"].epoch_values(P))[0]
    U = B.U_of(kv)
    Sig = B.Sf + (U * B.omega) @ U.T
    ss = S["gen"]["sigma_sol"]
    S["gen"]["sigma_sol"] = 0.0
    rr = np.random.default_rng(99)
    Ys = np.array([g2_draw(S["g2"], P, rr)[0] - base for _ in range(20000)])
    S["gen"]["sigma_sol"] = ss
    emp = np.cov(Ys.T)
    se = np.sqrt((np.outer(np.diag(Sig), np.diag(Sig)) + Sig ** 2) / 20000)
    z = np.abs(emp - Sig) / np.maximum(se, 1e-300)
    assert z.max() <= 5.5, z.max()
    print(f"Sigma_f + U Omega U' equals the empirical covariance of 20 000 G2 draws (max |z| {z.max():.2f} <= 5.5)",
          flush=True)
    # sigma window equals the whole grid (protocol section 2), with generators from a realistic synthetic response
    # (G2 trajectory with kappa 0.007, the order of C long's kappa, and epoch noise 0.25, the order of C long's sigma_sol)
    generator_params(*realistic_response())
    S["Pcache"] = {}
    worst, wins = 0.0, []
    for t in (0, sets["m1_main"], sets["o3"][0], sets["o3"][2]):
        truth_P(t)
        for gen in (0, 1):
            for r in range(2):
                _, y1, y2, _ = response(("truth", t, gen, 1, r, True))
                for lvn, yy, lag in (("d1", y1, 0), ("d2", y2, 1)):
                    U = U_for(yy, lag)
                    a_ = analyse(S["L"][lvn], yy, U, ab=(lvn == "d1"))
                    S["no_window"] = True
                    b_ = analyse(S["L"][lvn], yy, U, ab=(lvn == "d1"))
                    S["no_window"] = False
                    d = max([abs(a_["bf"][k] - b_["bf"][k]) for k in a_["bf"]] + [abs(a_["lam21"] - b_["lam21"]),
                            abs(a_["lam10"] - b_["lam10"])] + [abs(u - v) for u, v in zip(a_["lup"] + a_["ltau"],
                                                                                         b_["lup"] + b_["ltau"])])
                    assert a_.get("ab_touches") == b_.get("ab_touches")
                    worst = max(worst, d)
                    wins.append(tuple(a_["sigma_window"]))
    assert worst <= 1e-9, worst
    print(f"sigma window equals the whole sigma grid on 32 synthetic analyses (max diff {worst:.1e}; windows "
          f"{sorted(set(wins))})", flush=True)
    # lambdas non-negative on synthetic data, realization runs
    rec = analyse(S["L"]["d1"], syn[0], U_for(syn[0], 0), ab=True)
    assert rec["lam21"] >= 0 and rec["lam10"] >= 0 and min(rec["lup"]) >= 0 and min(rec["ltau"]) >= 0
    # forbidden inputs
    for pth in ("/x/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/data/silso/SN_m_tot_V2.0.txt", "results/EQ8_SSN/S1/a.csv",
                "/a/SIGNED_CR_FINAL.csv", "/a/SN_d_hem_V2.0.csv"):
        assert _forbidden(pth), pth
    for pth in ("/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots/results/calibration/HEMISPHERIC_SERIES_BY_CR.csv",
                "results/EQ8_C_LONG/CELLS_C_LONG.csv"):
        assert not _forbidden(pth), pth
    assert not FORBIDDEN_OPENED
    print("no SSN, SILSO or SIGNED file opened since start; hook patterns checked", flush=True)
    # keys written and verified byte by byte (freeze / verify path)
    kf = Path("/tmp/al_selftest_KEYS_AL.csv")
    kf.write_bytes(keys_bytes())
    assert keys_ok(kf, hashlib.sha256(keys_bytes()).hexdigest())
    print("keys written and verified byte by byte", flush=True)
    print(f"selftest OK ({time.time() - t0:.0f} s)")


def design():
    setup(levels=("d1",), ab=False)
    print(dumps(design_record(), indent=1))


def timing():
    import resource
    t0 = time.time()
    setup(levels=())
    t1 = time.time()
    S["L"] = build_levels(N_SIG)
    t2 = time.time()
    generator_params(*realistic_response())
    for t in range(len(S["T"])):
        truth_P(t)
    for t in (0, S["sets"]["m1_main"]):
        truth_P(t, decay=True)
    t3 = time.time()
    out = dict(setup_s=t1 - t0, levels_s=t2 - t1, generators_s=t3 - t2)
    cases = dict(truth_G1_cal_M2=("truth", 10, 0, 0, 0, True), truth_G2_cal_M2=("truth", 10, 1, 0, 0, True),
                 truth_G1_null_d2_era=("truth", 0, 0, 0, 0, True), truth_G2_o3_ver_ab=("truth", S["sets"]["o3"][0], 1, 1, 0, True),
                 mix_model=("mix", 0, 0, 0, 0, True), mix_G2=("mix", 2, 0, 0, 0, True), taud=("taud", 1, 0, 0, 0, True))
    for nm, task in cases.items():
        one_task(task)
        ts = time.time()
        for r in range(3):
            one_task(task[:4] + (r + 1, True))
        out[nm] = (time.time() - ts) / 3
    ts = time.time()
    row, y1, _, ab = response(("truth", S["sets"]["o3"][0], 1, 1, 0, True))
    S["L"] = build_levels(N_SIG_FINE, ("d1",), ab=True)
    tf = time.time()
    analyse(S["L"]["d1"], y1, U_for(y1, 0), ab=True, fine=True)
    out["fine_levels_s"] = tf - ts
    out["fine_analysis_s"] = time.time() - tf
    out["peak_rss_GiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
    n_main = len(task_list())
    out["n_tasks"] = n_main
    print(dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "design", "timing", "freeze", "run"])
    ap.add_argument("--approval", default="")
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--dry-synthetic", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "design":
        design()
    elif a.cmd == "timing":
        timing()
    elif a.cmd == "freeze":
        freeze(a.approval)
    else:
        if a.dry_synthetic:
            out = Path(a.out or "/tmp/AL_DRY")
            if str(out.resolve()).startswith(str(Path("results").resolve())):
                raise SystemExit("dry runs must write outside results/")
            run(a.procs, out, dry=True, limit=a.limit)
        else:
            if a.out or a.limit:
                raise SystemExit("the real run takes no --out or --limit")
            run(a.procs, OUT)


if __name__ == "__main__":
    main()
