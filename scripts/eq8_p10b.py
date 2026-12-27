#!/usr/bin/env python3
"""Equation (8), step P10b: likelihood-ratio test Lambda21 = 2[sup l2 - sup l1] for HMI 03 (form 2 against form 1),
calibrated on a composite null and verified with distinct seeds; Lambda10 for form 1 against M0.

Protocol docs/PROTOCOL_EQ8_P10B_DRAFT.md rev. 3 (frozen copy docs/PROTOCOL_EQ8_P10B.md). Note: eq. (8) in its two forms,
eq. (1)-(2), (7), (13), (18)-(19). Step A likelihood with fixed noise and profiled beta (scripts/eq8_a_bayes.py), the A-T-V
grids (scripts/eq8_atv_lik.py) with the reference of version 03, the derivative-only closure a = 0, b > 0 in sup l2, the E-b
generator of step A with the cell AR(1) coefficient as a parameter. The observed response is NEVER read: no noise adequacy
check is documented for design 03 (protocol section 1), so the access stays closed in every case.

Commands: selftest | timing | freeze | run [--procs N] | run --dry --out DIR
"""
import argparse
import copy
import hashlib
import json
import math
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta as beta_dist

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_atv_lik as V  # noqa: E402  (grids, node_table, tau_days, delta_of; installs its audit hook on SIGNED files)
import eq8_a_bayes as A  # noqa: E402
import eq8_p10a as PA  # noqa: E402

E, EB = A.E, A.EB
YEAR = A.YEAR
DRAFT = Path("docs/PROTOCOL_EQ8_P10B_DRAFT.md")
PROTOCOL = Path("docs/PROTOCOL_EQ8_P10B.md")
OUT = Path("results/EQ8_P10B")
C_N = (0.05, 0.10, 0.25, 0.45)
C_MAIN = 0.10
LZ = 1e-9
N_CAL, N_VER, N_PRI, N_DESC, N_PROXY = 2000, 2000, 2000, 1000, 200
B_CAL, B_VER, B_PRI, B_DESC, B_TIMING = 47_850_000, 47_868_000, 47_886_000, 47_890_000, 47_926_000
B_PROXY_EB, B_PROXY_E2, DRY = 47_930_000, 47_950_000, 50_000_000
K21, K10, KP21, KP10, KSPEC = 75, 79, 1636, 1630, 81
S = {}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def jdump(obj, path):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False, allow_nan=False))
    os.replace(tmp, path)


def zc(v, what):
    if not np.isfinite(v):
        raise SystemExit(f"P10b stopped: non-finite {what}")
    if v < -LZ:
        raise SystemExit(f"P10b stopped: negative likelihood ratio {what} = {v} (nesting error)")
    return 0.0 if abs(v) <= LZ else float(v)


# ============================================================================ nodes and setup

def node_list(d, ref, t_med2, fine=0):
    """A-T-V node table (M0, M1, M2 interior, frontiers) + derivative-only closure (a = 0, b > 0); fine > 0 adds a dense grid
    that contains the original one (fine = 1: c step 0.01, 61 tau, 81 b; fine = 2: half steps)."""
    p = dict(ref=ref, t_med2=t_med2)
    gr = V.grids(p)
    NT = V.node_table(p, gr)
    nodes = [(float(c), float(t), None) for c, t in NT["nodes"]]
    kind = list(NT["kind"])
    _, bax = A.ab_axes(d)
    bpos = list(bax[1:])
    if fine:
        nc, nt, nb = (81, 61, 81) if fine == 1 else (161, 121, 161)
        cf = np.unique(np.round(np.concatenate([np.linspace(0, 0.8, nc), gr["c"]]), 10))
        lt = np.unique(np.round(np.concatenate([np.linspace(np.log10(0.05), 1.0, nt), gr["logtau"]]), 12))
        have = set((round(c, 10), round(t, 12)) for c, t, _ in nodes)
        for c in cf[cf > 0]:
            if (round(c, 10), 0.0) not in have:
                nodes.append((float(c), 0.0, None))
                kind.append("M1")
            for t in 10 ** lt:
                if (round(c, 10), round(t, 12)) not in have:
                    nodes.append((float(c), float(t), None))
                    kind.append("M2")
        bpos = sorted(set(bpos) | set(np.logspace(np.log10(bpos[0]), np.log10(bpos[-1]), nb)))
    for b in bpos:
        nodes.append((0.0, None, float(b)))
        kind.append("SD")
    gs = []
    for c, t, b in nodes:
        if b is not None:
            gs.append(A.g_of(d, 0.0, b=b))
        else:
            gs.append(A.g_of(d, A.a_of_c(c, t_med2) if c > 0 else 0.0, t * YEAR))
    kind = np.array(kind)
    c_arr = np.array([n[0] for n in nodes])
    t_arr = np.array([np.nan if n[1] is None else n[1] for n in nodes])
    b_arr = np.array([np.nan if n[2] is None else n[2] for n in nodes])
    m2 = np.isin(kind, ["M2", "M2x"])          # the tau edges apply only to finite-tau nodes (M0, M1 have tau = 0)
    edge = (c_arr >= 0.8 - 1e-12) | (m2 & ((t_arr <= 0.05 + 1e-12) | (t_arr >= 10 - 1e-9))) | \
           (np.isfinite(b_arr) & (b_arr >= max(bpos) * (1 - 1e-12)))
    return dict(gr=gr, kind=kind, c=c_arr, tau=t_arr, b=b_arr, edge=edge, gs=gs)


def lr(lp, NL):
    kind = NL["kind"]
    l0 = lp[0]
    m1 = max(l0, lp[kind == "M1"].max())
    m2 = lp.max()
    top = np.where(lp >= m2 - LZ)[0]
    return dict(lam21=zc(2 * (m2 - m1), "L21"), lam10=zc(2 * (m1 - l0), "L10"),
                branch=sorted(set(str(kind[i]) for i in top)), edge=bool(NL["edge"][top].any()))


def setup(spline=True):
    S.clear()
    SA = A.setup("hmi")
    th = SA["theta"]
    ref = SA["ref"]
    t_med2 = (ref["T_med"] / E.T_SCALE) ** 2
    S.update(SA=SA, ref=ref, t_med2=t_med2, theta=th)
    R = SA["rows"].assign(phi_tilde=SA["rows"].phi_mx, lat=SA["rows"].lat_mean_deg, CR=SA["rows"].cr, phi=SA["rows"].phi_mx)
    gen = SA["gen"]
    S["G"] = dict(mu0=EB.mean_signal(R, gen), sigma=EB.sigma_of(R, gen), phi=R.phi.to_numpy(),
                  keys=R.CR.to_numpy() * 2 + (R.hemisphere.to_numpy() == "S"),
                  hidx=np.where(R.hemisphere.to_numpy() == "N", 0, 1), cidx=R.CR.to_numpy() - 1890)
    S["G"]["fam_codes"], S["G"]["fam_inv"] = np.unique(SA["family"], return_inverse=True)
    S["T3"], S["M5"] = SA["rows"].T3.to_numpy(), SA["rows"].M5.to_numpy()
    S["lev"] = {}
    for lev in ("C2", "R1"):
        d = SA["data"][lev]
        NL = node_list(d, ref, t_med2)
        S["lev"][lev] = dict(d=d, NL=NL, pre=A.Precomp(d, th, NL["gs"]))
    if spline:
        Dp = PA.Design()
        c2 = SA["data"]["C2"]
        T, Rr = np.full(c2.n, np.nan), np.full(c2.n, np.nan)
        for h in ("N", "S"):
            U = PA.H.transform(Dp.raw[h]).to_numpy()
            t, r = Dp.predictors(U, h, "C2", "SP")
            m = Dp.ops[h]["C2"]["mask"]
            T[m], Rr[m] = t, r
        dsp = copy.copy(c2)
        dsp.t2, dsp.r = (T / E.T_SCALE) ** 2, Rr / E.T_SCALE
        NL = node_list(dsp, ref, t_med2)
        S["lev"]["C2sp"] = dict(d=dsp, NL=NL, pre=A.Precomp(dsp, th, NL["gs"]))
    S["truths"] = truth_list()
    return S


# ============================================================================ generator and truths

def gen_y(rng, D, family, phi_cell):
    """Step-A E-b generator with the cell AR(1) coefficient as a parameter (stationary variance v unchanged)."""
    gen = S["SA"]["gen"]
    G = S["G"]
    eps = rng.standard_normal(len(G["mu0"]))
    z = rng.standard_normal((2, 2400 - 1890 + 1))
    u = (np.sqrt(gen["cell"]["v"]) * EB.ar1_unit(z, phi_cell))[G["hidx"], G["cidx"]]
    y = G["mu0"] / D + EB.recentre(G["sigma"] * eps, G["phi"], G["keys"]) + u
    if family:
        y = y + (rng.standard_normal(len(G["fam_codes"])) * np.sqrt(gen["cell"]["v"] / 2))[G["fam_inv"]]
    return y


def truth_list():
    ref, t2m = S["ref"], S["t_med2"]
    gr = S["lev"]["C2"]["NL"]["gr"]
    T = [dict(name="M0", kind="M0", c=0.0)]
    T += [dict(name=f"M1_c{c:g}", kind="M1", c=c) for c in C_N]
    T += [dict(name="M0_fam", kind="M0", c=0.0, family=True), dict(name="M1_c0.1_fam", kind="M1", c=C_MAIN, family=True),
          dict(name="M0_pers", kind="M0", c=0.0, phi=0.4), dict(name="M1_c0.1_pers", kind="M1", c=C_MAIN, phi=0.4)]
    T += [dict(name="M2_d0.2", kind="M2", c=C_MAIN, tau=gr["tau20"], delta=0.2),
          dict(name="M2_d0.3", kind="M2", c=C_MAIN, tau=gr["tau30"], delta=0.3)]
    for c in C_N:
        for tau in (0.25, 0.5, 1.0, 2.0, gr["tau20"], 3.0, gr["tau30"], 5.0):
            if c == C_MAIN and tau in (gr["tau20"], gr["tau30"]):
                continue
            T.append(dict(name=f"M2_c{c:g}_t{tau:.6g}", kind="M2", c=c, tau=float(tau)))
    for dl in (0.10, 0.50):
        T.append(dict(name=f"M2_d{dl:g}", kind="M2", c=C_MAIN, tau=V.tau_days(C_MAIN, dl, ref, t2m) / YEAR, delta=dl))
    q1, q3 = ref["q1"] / E.T_SCALE, ref["q3"] / E.T_SCALE
    for dl in (0.20, 0.30):
        T.append(dict(name=f"SD_d{dl:g}", kind="SD", c=0.0, b=dl / ((1 - dl) * q3 ** 2 - q1 ** 2), delta=dl))
    T += [dict(name="M3_T3", kind="M3", c=C_MAIN), dict(name="M5_M5", kind="M5", c=C_MAIN)]
    assert len(T) == 47
    for t in T:
        if t["kind"] == "M2":
            t["delta"] = float(V.delta_of(t["c"], t["tau"] * YEAR, ref, t2m))
    return T


def truth_D(t):
    d = S["SA"]["data"]["R1"]
    a = A.a_of_c(t["c"], S["t_med2"]) if t["c"] > 0 else 0.0
    k = t["kind"]
    if k == "M0":
        return np.ones(d.n)
    if k == "M1":
        return 1 + a * d.t2
    if k == "M2":
        return 1 + a * (d.t2 + (t["tau"] * YEAR * d.r) ** 2)
    if k == "SD":
        return 1 + t["b"] * d.r ** 2
    X = S["T3"] if k == "M3" else S["M5"]
    return 1 + a * (X / E.T_SCALE) ** 2


def seed_of(t, k, r, dry=False):
    sh = DRY if dry else 0
    if t <= 8:
        return sh + (B_CAL if k == 0 else B_VER) + 2000 * t + r
    if t <= 10:
        return sh + B_PRI + 2000 * (t - 9) + r
    return sh + B_DESC + 1000 * (t - 11) + r


def n_of(t, k):
    if t <= 8:
        return N_CAL if k == 0 else N_VER
    return N_PRI if t <= 10 else N_DESC


def tasks(dry=False, scale=1.0):
    out = []
    for t in range(47):
        for k in ((0, 1) if t <= 8 else (1,)):
            n = max(1, int(n_of(t, k) * scale))
            out += [("fixed", t, k, r, dry) for r in range(n)]
    return out


def analyse_levels(y, levels=("C2", "R1", "C2sp")):
    res = {}
    agg = S["SA"]["lv"]["C2"].aggregate
    for lev in levels:
        yy = y if lev == "R1" else agg(y)
        L = S["lev"][lev]
        res[lev] = lr(L["pre"].ll(yy, profiled=True), L["NL"])
    return res


def one_fixed(task):
    _, t, k, r, dry = task
    tr = S["truths"][t]
    seed = seed_of(t, k, r, dry)
    y = gen_y(np.random.default_rng(seed), truth_D(tr), tr.get("family", False), tr.get("phi", 0.18))
    return dict(kind="fixed", t=t, k=k, r=r, seed=seed, **analyse_levels(y))


# ============================================================================ proxy-error design (section 4)

def proxy_setup():
    Dp = PA.Design()
    S["Dp"], S["Gp"] = Dp, PA.Grid(Dp)
    S["TP"] = PA.truth_table(Dp)
    S["Sh"] = PA.noise_scale(Dp)


def rows_values(Dp, fn_by_h, lev):
    """Assemble per-hemisphere arrays (positions of lev) into the full order of the A rows / cells."""
    n = len(Dp.r1) if lev == "R1" else len(Dp.c2)
    out = [np.full(n, np.nan), np.full(n, np.nan)]
    for h in ("N", "S"):
        m = Dp.ops[h][lev]["mask"]
        a, b = fn_by_h(h)
        out[0][m], out[1][m] = a, b
    return out


def one_proxy(task):
    _, l, r, dry = task
    sh = DRY if dry else 0
    Dp, Gp, TP = S["Dp"], S["Gp"], S["TP"]
    j = PA.PRIMARY[l]
    row = TP.iloc[j].to_dict()
    lv1 = S["SA"]["lv"]["R1"]
    # latent truth at the R1 rows and its reference (rule of A)
    Ul, dUl = rows_values(Dp, lambda h: PA.truth_eval(row, h, Dp.ops[h]["R1"]["x"])[:2], "R1")
    ref_l = E.reference(lv1, pd.DataFrame({"T0": np.abs(Ul), "R7": dUl}))
    t2m_l = (ref_l["T_med"] / E.T_SCALE) ** 2
    t2l, rl = (Ul / E.T_SCALE) ** 2, dUl / E.T_SCALE
    # reconstructed predictors from the noisy proxy (E2 of P10a, separate stream), shared by the six response truths
    Astar = np.column_stack([PA.truth_eval(row, h, Gp.x)[0] ** 2 for h in ("N", "S")])
    Z = PA.draw_Z(Gp.n, 0.0, 0.0, [(sh + B_PROXY_E2 + 200 * l + r, j, 2)])[0]
    Arep = np.clip(Astar + np.array([S["Sh"]["N"]["S"], S["Sh"]["S"]["S"]]) * Z, 0, None)
    U = {}
    for k, h in enumerate(("N", "S")):
        u = np.sqrt(Arep[Gp.sl[h], k])
        u[~Dp.ops[h]["valid"]] = 0.0
        U[h] = u
    T1, R1 = rows_values(Dp, lambda h: Dp.predictors(U[h], h, "R1", "SG"), "R1")
    T2, R2 = rows_values(Dp, lambda h: Dp.predictors(U[h], h, "C2", "SG"), "C2")
    ref_r = E.reference(lv1, pd.DataFrame({"T0": np.abs(T1), "R7": R1}))
    t2m_r = (ref_r["T_med"] / E.T_SCALE) ** 2
    out = dict(kind="proxy", l=l, j=j, r=r, ref_latent=ref_l, ref_rec=ref_r, resp={})
    d2 = copy.copy(S["SA"]["data"]["C2"])
    d2.t2, d2.r, d2.ref, d2.t2_med = (T2 / E.T_SCALE) ** 2, R2 / E.T_SCALE, ref_r, t2m_r
    t20r, t30r = V.tau_days(C_MAIN, 0.20, ref_r, t2m_r), V.tau_days(C_MAIN, 0.30, ref_r, t2m_r)
    if t20r is None or t30r is None or not all(0.05 <= t / YEAR <= 10.0 for t in (t20r, t30r)):
        out["reconstruction_failed"] = True
        out["tau20_tau30_rec_days"] = [t20r, t30r]
        return out
    NL = node_list(d2, ref_r, t2m_r)
    pre = A.Precomp(d2, S["theta"], NL["gs"])
    agg = S["SA"]["lv"]["C2"].aggregate
    for m, (c, kind) in enumerate([(0.0, "M0"), (0.05, "M1"), (0.10, "M1"), (0.25, "M1"), (0.45, "M1"), (0.10, "M2")]):
        a = A.a_of_c(c, t2m_l) if c > 0 else 0.0
        if kind == "M2":
            td = V.tau_days(C_MAIN, 0.20, ref_l, t2m_l)
            if td is None or not (0.05 <= td / YEAR <= 10.0):
                out["resp"][str(m)] = dict(skipped=True, tau_years=None if td is None else td / YEAR,
                                           reason="delta irraggiungibile" if td is None else "tau fuori da [0,05; 10] anni")
                continue
            D = 1 + a * (t2l + (td * rl) ** 2)
            out["latent_M2"] = dict(tau_years=td / YEAR, delta=float(V.delta_of(C_MAIN, td, ref_l, t2m_l)), a_per_unit_t2=a)
        else:
            D = 1 + a * t2l
        seed = sh + B_PROXY_EB + 1200 * l + 200 * m + r
        y = gen_y(np.random.default_rng(seed), D, False, 0.18)
        out["resp"][str(m)] = dict(seed=seed, **lr(pre.ll(agg(y), profiled=True), NL))
    return out


# ============================================================================ calibration and summary

def q975(v):
    return float(np.quantile(np.asarray(v, float), 0.975, method="higher"))


def cp_upper(k, n, alpha):
    return 1.0 if k >= n else float(beta_dist.ppf(1 - alpha, k + 1, n - k))


def cp_lower(k, n, alpha):
    return 0.0 if k <= 0 else float(beta_dist.ppf(alpha, k, n - k + 1))


def wilson(k, n):
    if n == 0:
        return (None, None)
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def calibration(rows, T):
    by = {}
    for x in rows:
        if x["kind"] == "fixed":
            by.setdefault((x["t"], x["k"]), []).append(x)
    out = {}
    for lev in ("C2", "R1", "C2sp"):
        c21 = max(q975([x[lev]["lam21"] for x in by[(t, 0)]]) for t in range(9))
        c10 = max(q975([x[lev]["lam10"] for x in by[(t, 0)]]) for t in (0, 5, 7))
        ver = {}
        for (t, k), xs in by.items():
            if k != 1:
                continue
            n = len(xs)
            k21 = sum(x[lev]["lam21"] > c21 for x in xs)
            k10 = sum(x[lev]["lam10"] > c10 for x in xs)
            br = {}
            for x in xs:
                for b in x[lev]["branch"]:
                    br[b] = br.get(b, 0) + 1
            ver[T[t]["name"]] = dict(n=n, rej21=k21, rej10=k10, wilson21=wilson(k21, n), wilson10=wilson(k10, n), branch=br,
                                     edge=sum(x[lev]["edge"] for x in xs))
        nulls21 = [T[t]["name"] for t in range(9)]
        nulls10 = [T[t]["name"] for t in (0, 5, 7)]
        cal21 = all(ver[nm]["rej21"] <= K21 for nm in nulls21)
        cal10 = all(ver[nm]["rej10"] <= K10 for nm in nulls10)
        pow21 = all(ver[nm]["rej21"] >= KP21 for nm in ("M2_d0.2", "M2_d0.3"))
        pow10 = ver["M1_c0.1"]["rej10"] >= KP10
        spec = all(ver[nm]["rej21"] <= KSPEC for nm in ("M3_T3", "M5_M5"))
        out[lev] = dict(c21=c21, c10=c10, verification=ver, calibrated21=cal21, calibrated10=cal10, power21=pow21, power10=pow10,
                        specificity_controlled=spec,
                        cp=dict(fp21_upper={nm: cp_upper(ver[nm]["rej21"], ver[nm]["n"], 0.05 / 9) for nm in nulls21},
                                fp10_upper={nm: cp_upper(ver[nm]["rej10"], ver[nm]["n"], 0.05 / 3) for nm in nulls10},
                                pow21_lower={nm: cp_lower(ver[nm]["rej21"], ver[nm]["n"], 0.05 / 2) for nm in ("M2_d0.2", "M2_d0.3")},
                                pow10_lower=cp_lower(ver["M1_c0.1"]["rej10"], ver["M1_c0.1"]["n"], 0.05),
                                spec_upper={nm: cp_upper(ver[nm]["rej21"], ver[nm]["n"], 0.05 / 2) for nm in ("M3_T3", "M5_M5")}))
    out["specificity_reading"] = ("falsa attribuzione controllata" if out["C2"]["specificity_controlled"]
                                  else "ambiguità con ritardo o memoria")
    return out


def numeric_check(rows, cal, T, dry=False):
    """C2: verification replicates on a grid edge or near the threshold of their test, up to 200 per scenario; recomputed on
    a fine grid containing the original one (and, for deviations > 0.02, on a second grid with half steps)."""
    d = S["lev"]["C2"]["d"]
    NLf = node_list(d, S["ref"], S["t_med2"], fine=1)
    pref = A.Precomp(d, S["theta"], NLf["gs"])
    c21, c10 = cal["C2"]["c21"], cal["C2"]["c10"]
    agg = S["SA"]["lv"]["C2"].aggregate

    def near(v, c):
        return (abs(v - c) / c < 0.1) if c > 0 else (v <= 0.02)
    cand = {}
    for x in rows:
        if x["kind"] != "fixed" or x["k"] != 1:
            continue
        v = x["C2"]
        if v["edge"] or near(v["lam21"], c21) or near(v["lam10"], c10):
            cand.setdefault(x["t"], []).append(x)
    sel = {t: sorted(xs, key=lambda z: z["r"])[:200] for t, xs in cand.items()}   # first 200 in order of r
    res, changed, unresolved, maxdev = {}, {}, [], 0.0
    pref2 = None
    for t, xs in sel.items():
        ch = 0
        for x in sorted(xs, key=lambda z: z["r"]):
            tr = T[t]
            y = gen_y(np.random.default_rng(x["seed"]), truth_D(tr), tr.get("family", False), tr.get("phi", 0.18))
            f = lr(pref.ll(agg(y), profiled=True), NLf)
            dev = max(abs(f["lam21"] - x["C2"]["lam21"]), abs(f["lam10"] - x["C2"]["lam10"]))
            maxdev = max(maxdev, dev)
            if (f["lam21"] > c21) != (x["C2"]["lam21"] > c21) or (f["lam10"] > c10) != (x["C2"]["lam10"] > c10):
                ch += 1
            if dev > 0.02:
                if pref2 is None:
                    NL2 = node_list(d, S["ref"], S["t_med2"], fine=2)
                    pref2 = (A.Precomp(d, S["theta"], NL2["gs"]), NL2)
                f2 = lr(pref2[0].ll(agg(y), profiled=True), pref2[1])
                if max(abs(f2["lam21"] - f["lam21"]), abs(f2["lam10"] - f["lam10"])) > 0.02:
                    unresolved.append((t, x["r"]))
        changed[T[t]["name"]] = dict(n=len(xs), changed=ch)
    stop = bool(unresolved) or any(v["changed"] > 0.01 * v["n"] for v in changed.values())
    return dict(n_selected=sum(len(v) for v in sel.values()), max_dev=maxdev, changed=changed, unresolved=unresolved,
                stop=stop, n_fine_nodes=len(NLf["gs"]), selected_keys={T[t]["name"]: [x["r"] for x in xs] for t, xs in sel.items()})


def decide(cal):
    """Protocol section 3: the first applicable stop, in order; the observed access stays closed in every case."""
    c = cal["C2"]
    if not c["calibrated21"]:
        return "Λ₂₁ non calibrato: nessun test osservato"
    if not c["power21"]:
        return "Λ₂₁ non decidibile per il contrasto previsto (potenza insufficiente): nessun test osservato"
    if cal["numeric_check"]["stop"]:
        return "errore numerico irrisolto: arresto del verdetto; nessun test osservato"
    return "calibrazione e potenza superate; adeguatezza del rumore non documentata: nessun test osservato"


def proxy_summary(rows, c21):
    out = {}
    for x in rows:
        if x["kind"] != "proxy":
            continue
        key = f"l{x['l']}"
        e = out.setdefault(key, dict(j=x["j"], failed=0, resp={}))
        if x.get("reconstruction_failed"):
            e["failed"] += 1
            continue
        for m, v in x["resp"].items():
            s = e["resp"].setdefault(m, dict(n=0, rej=0, skipped=0))
            if v.get("skipped"):
                s["skipped"] += 1
                continue
            s["n"] += 1
            s["rej"] += int(v["lam21"] > c21)
    for e in out.values():
        for s in e["resp"].values():
            s["wilson"] = wilson(s["rej"], s["n"])
            s["flag_gt5pct"] = bool(s["n"] and s["wilson"][0] is not None and s["wilson"][0] > 0.05)
    return out


# ============================================================================ commands

def selftest():
    t0 = time.time()
    rep = {}
    setup(spline=True)
    SA = S["SA"]
    # generator = step A synthetic (phi = 0.18) for M0 and M1 at c = 0.10
    ok_gen = True
    for tr_a, tr_b in (({"kind": "M0"}, S["truths"][0]), ({"kind": "M1"}, S["truths"][2])):
        ya = A.synthetic(tr_a, 12345)
        yb = gen_y(np.random.default_rng(12345), truth_D(tr_b), False, 0.18)
        ok_gen &= bool(np.allclose(ya, yb, rtol=0, atol=1e-10))
    rep["generator_equals_A"] = ok_gen
    d = SA["data"]["C2"]
    NL = S["lev"]["C2"]["NL"]
    rep["node0_is_M0"] = bool(NL["kind"][0] == "M0" and np.allclose(NL["gs"][0], 1.0))
    sd = np.where(NL["kind"] == "SD")[0]
    rep["sd_branch"] = bool(len(sd) == 40 and np.allclose(NL["gs"][sd[3]], 1 / (1 + NL["b"][sd[3]] * d.r ** 2)))
    gr = NL["gr"]
    rep["tau20_tau30_years"] = [gr["tau20"], gr["tau30"]]
    q1, q3 = S["ref"]["q1"] / E.T_SCALE, S["ref"]["q3"] / E.T_SCALE
    rep["sd_truth_drop"] = [float(1 - (1 + t["b"] * q1 ** 2) / (1 + t["b"] * q3 ** 2)) for t in S["truths"] if t["kind"] == "SD"]
    rep["T3_M5_finite"] = bool(np.isfinite(S["T3"]).all() and np.isfinite(S["M5"]).all())
    # A-T-V reproduction (01b, C2): my lr on the original nodes equals A-T-V's statistics; the extended maximum can only grow
    V.setup(profiles=False)
    pr = V.S["proxies"]["01b"]
    y = V.ATB.gen_y(np.random.default_rng(777), V.truth_D("01b", 3), False)
    yy = V.ATB.level_values(y, "C2")[pr["lev"]["C2"]["ok"]]
    rec, lp = V.analyse("01b", "C2", yy, est=False)
    NT = pr["NT"]
    mine = lr(lp, dict(kind=NT["kind"], edge=np.zeros(len(lp), bool)))
    rep["atv_reproduced"] = bool(abs(mine["lam21"] - rec["lam21"]) < 1e-12 and abs(mine["lam10"] - rec["lam10"]) < 1e-12)
    # extended (with SD) for our 03 data on a synthetic: Lambda21 >= the one without SD
    yh = gen_y(np.random.default_rng(99), truth_D(S["truths"][9]), False, 0.18)
    lp3 = S["lev"]["C2"]["pre"].ll(SA["lv"]["C2"].aggregate(yh), profiled=True)
    noSD = NL["kind"] != "SD"
    a1 = lr(lp3[noSD], dict(kind=NL["kind"][noSD], edge=NL["edge"][noSD]))
    a2 = lr(lp3, NL)
    rep["extended_max_grows"] = bool(a2["lam21"] >= a1["lam21"] - 1e-12)
    seeds = [seed_of(t, k, r) for (_, t, k, r, _) in tasks()]
    proxy = [B_PROXY_EB + 1200 * l + 200 * m + r for l in range(9) for m in range(6) for r in range(N_PROXY)]
    e2 = [B_PROXY_E2 + 200 * l + r for l in range(9) for r in range(N_PROXY)]
    allv = seeds + proxy + e2 + list(range(B_TIMING, B_TIMING + 1000))
    rep["seeds"] = bool(len(seeds) == 76000 and len(set(allv)) == len(allv) and min(allv) >= 47_850_000 and max(allv) <= 47_999_999
                        and max(seeds) <= 47_925_999 and max(proxy) <= 47_940_799 and max(e2) <= 47_951_799)
    rep["truths"] = [t["name"] for t in S["truths"]]
    rep["no_response_read"] = "response_e_mm" not in SA["rows"].columns
    rep["ok"] = bool(ok_gen and rep["node0_is_M0"] and rep["sd_branch"] and rep["T3_M5_finite"] and rep["atv_reproduced"]
                     and rep["extended_max_grows"] and rep["seeds"] and rep["no_response_read"]
                     and all(abs(x - y) < 1e-12 for x, y in zip(rep["sd_truth_drop"], (0.2, 0.3))))
    rep["seconds"] = time.time() - t0
    print(json.dumps(rep, indent=1, ensure_ascii=False, default=float))
    return rep


def init_worker():
    pass


def run(out, procs, dry=False, scale=1.0, proxy=True):
    out.mkdir(parents=True, exist_ok=True)
    if not dry:
        rec = json.loads((OUT / "FREEZE_P10B.json").read_text())
        for f, h in rec["files"].items():
            if sha(f) != h:
                raise SystemExit(f"frozen file changed: {f}")
    setup(spline=True)
    proxy_setup()
    path = out / "REPLICATES_P10B.jsonl"
    meta = dict(mode="dry" if dry else "run", scale=scale,
                freeze=None if dry else sha(OUT / "FREEZE_P10B.json"), code=sha("scripts/eq8_p10b.py"))
    mpath = out / "REPLICATES_META.json"
    if mpath.exists() and json.loads(mpath.read_text()) != meta:
        raise SystemExit("replicate file belongs to another freeze, mode or scale")
    if path.exists() and path.stat().st_size > 0 and not mpath.exists():
        raise SystemExit("replicates without metadata: resume refused")
    jdump(meta, mpath)
    nproxy = max(1, int(N_PROXY * scale))
    expected = {("fixed", t, k, r): seed_of(t, k, r, dry) for (_, t, k, r, _) in tasks(dry, scale)}
    expected.update({("proxy", l, -1, r): None for l in range(9) for r in range(nproxy)})
    done = set()
    if path.exists():
        lines = path.read_text().splitlines(keepends=True)
        good = [ln for ln in lines if ln.endswith("\n")]
        if len(good) != len(lines):
            path.write_text("".join(good))
        for ln in good:
            x = json.loads(ln)
            key = (x["kind"], x.get("t", x.get("l")), x.get("k", -1), x["r"])
            if key not in expected or key in done or not row_ok(x, dry, expected):
                raise SystemExit(f"unexpected, duplicate or inconsistent replicate {key}")
            done.add(key)
    todo = [tk for tk in tasks(dry, scale) if ("fixed", tk[1], tk[2], tk[3]) not in done]
    ptodo = [("proxy", l, r, dry) for l in range(9) for r in range(nproxy) if ("proxy", l, -1, r) not in done] if proxy else []
    t0 = time.time()
    with Pool(procs) as pool, open(path, "a") as f:
        for i, x in enumerate(pool.imap_unordered(one_fixed, todo, chunksize=20)):
            f.write(json.dumps(x) + "\n")
            if i % 2000 == 0:
                f.flush()
                print(f"fixed {i}/{len(todo)} {time.time() - t0:.0f} s", flush=True)
        for i, x in enumerate(pool.imap_unordered(one_proxy, ptodo, chunksize=2)):
            f.write(json.dumps(x, default=float) + "\n")
            if i % 100 == 0:
                f.flush()
                print(f"proxy {i}/{len(ptodo)} {time.time() - t0:.0f} s", flush=True)
    rows = [json.loads(ln) for ln in path.read_text().splitlines()]
    keys = [(x["kind"], x.get("t", x.get("l")), x.get("k", -1), x["r"]) for x in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(expected) or not all(row_ok(x, dry, expected) for x in rows):
        raise SystemExit("replicate set incomplete, with duplicates or inconsistent: no calibration written")
    T = S["truths"]
    cal = calibration(rows, T)
    cal["numeric_check"] = numeric_check(rows, cal, T, dry)
    cal["decision_C2"] = decide(cal)
    if dry:
        cal["note"] = "prova a secco ridotta: i conteggi decisionali valgono solo per la corsa completa"
    cal["proxy"] = proxy_summary(rows, cal["C2"]["c21"])
    cal["truths"] = T
    cal["tau20_tau30_years"] = [S["lev"]["C2"]["NL"]["gr"]["tau20"], S["lev"]["C2"]["NL"]["gr"]["tau30"]]
    cal["observed_access"] = "chiuso (adeguatezza del rumore non documentata per il disegno 03; protocollo § 1)"
    jdump(json.loads(json.dumps(cal, default=float)), out / "CALIBRATION_P10B.json")
    if not dry:
        jdump(dict(freeze_receipt_sha256=sha(OUT / "FREEZE_P10B.json"),
                   products={p.name: sha(p) for p in (path, out / "CALIBRATION_P10B.json")}), out / "RUN_RECEIPT_P10B.json")
    print("CALIBRATION_P10B.json:", sha(out / "CALIBRATION_P10B.json"))
    print(json.dumps(dict(decision=cal["decision_C2"], c21=cal["C2"]["c21"], specificity=cal["specificity_reading"],
                          numeric=cal["numeric_check"]["stop"]), ensure_ascii=False))


def row_ok(x, dry, expected):
    """Fixed rows: expected seed. Proxy rows: latent j = PA.PRIMARY[l]; unless the reconstruction failed, the six responses
    0-5 present, each with its seed, and only M2 (m = 5) may be skipped, with a reason."""
    if x["kind"] == "fixed":
        return x["seed"] == expected[("fixed", x["t"], x["k"], x["r"])]
    if x["j"] != PA.PRIMARY[x["l"]]:
        return False
    if x.get("reconstruction_failed"):
        return True
    if sorted(x["resp"]) != [str(m) for m in range(6)]:
        return False
    sh = DRY if dry else 0
    for m, v in x["resp"].items():
        if v.get("skipped"):
            if m != "5" or "reason" not in v:
                return False
        elif v.get("seed") != sh + B_PROXY_EB + 1200 * x["l"] + 200 * int(m) + x["r"]:
            return False
    return True


def timing():
    setup(spline=True)
    proxy_setup()
    t0 = time.time()
    for r in range(20):
        y = gen_y(np.random.default_rng(B_TIMING + r), truth_D(S["truths"][9]), False, 0.18)
        analyse_levels(y)
    tf = (time.time() - t0) / 20
    t0 = time.time()
    for r in range(3):
        one_proxy(("proxy", 0, r, True))
    tp = (time.time() - t0) / 3
    import resource
    print(json.dumps(dict(fixed_per_response_s=tf, proxy_per_replicate_6_responses_s=tp,
                          peak_rss_GiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2,
                          cpu_hours=(76000 * tf + 9 * N_PROXY * tp) / 3600)))


def freeze():
    if not PROTOCOL.exists():
        raise SystemExit("frozen protocol copy missing")
    OUT.mkdir(parents=True, exist_ok=True)
    setup(spline=False)
    files = [PROTOCOL, Path("scripts/eq8_p10b.py"), Path("scripts/eq8_a_bayes.py"), Path("scripts/eq8_atv_lik.py"),
             Path("scripts/eq8_at_bayes.py"), Path("scripts/eq8_p10a.py"), Path("results/EQ8_P10A/FREEZE_P10A.json"),
             Path("results/EQ8_A_BAYES/HMI/SUMMARY_A.json")]
    gr = S["lev"]["C2"]["NL"]["gr"]
    rec = dict(stage="P10b", frozen=time.strftime("%Y-%m-%dT%H:%M:%S"), files={str(f): sha(f) for f in files},
               truths=S["truths"], tau20_years=gr["tau20"], tau30_years=gr["tau30"],
               a_c010=A.a_of_c(C_MAIN, S["t_med2"]), ref=S["ref"],
               units=dict(a="per unità di (T/√10 G)², T in √G", b="giorni² per unità di (Ṫ/√10 G per giorno)²", tau="anni (giorni = anni × 365,25)",
                          ref="T_med in √G, q1 e q3 di |Ṫ| in √G per giorno"),
               noise_adequacy=dict(source="results/EQ8_A_BAYES/HMI/SUMMARY_A.json:sensitivity_reml_noise",
                                   outcome="sensibilità descrittiva, nessun criterio d'adeguatezza per il disegno 03: accesso osservato chiuso"), counts=dict(K21=K21, K10=K10, KP21=KP21, KP10=KP10, KSPEC=KSPEC),
               seeds="47_850_000-47_999_999 (protocol section 5)", observed_access="chiuso in ogni caso (protocollo § 1)")
    jdump(json.loads(json.dumps(rec, default=float)), OUT / "FREEZE_P10B.json")
    print(json.dumps(dict(tau20=gr["tau20"], tau30=gr["tau30"], n_files=len(files)), indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "timing", "freeze", "run"])
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(0 if selftest()["ok"] else 1)
    if a.cmd == "timing":
        timing()
    elif a.cmd == "freeze":
        freeze()
    elif a.cmd == "run":
        if a.dry:
            if a.out is None or (Path.cwd() / "results").resolve() in a.out.resolve().parents:
                raise SystemExit("--dry needs --out outside results/")
            run(a.out, a.procs, dry=True, scale=a.scale)
        else:
            run(OUT, a.procs)


if __name__ == "__main__":
    main()
