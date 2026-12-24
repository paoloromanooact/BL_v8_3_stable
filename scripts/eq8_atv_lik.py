#!/usr/bin/env python3
"""Equation (8), step A-T-V (programme P5b): calibrated likelihood tests of the two forms of Eq. (8) and of tau with T from the
monthly SSN (01b) and from the sunspot areas (09), on the HMI BL efficiency of step A. Rules: docs/PROTOCOL_EQ8_ATV.md (draft:
docs/PROTOCOL_EQ8_ATV_DRAFT.md). POST HOC. A-T (scripts/eq8_at_bayes.py) and step A (scripts/eq8_a_bayes.py) are imported
unchanged: data, levels, fixed-noise likelihood with beta profiled, E-b generator. New: Lambda21, Lambda10, O2 and O3 by inversion
on a truth lattice (as A-L), thresholds from calibration replicates, frequencies from distinct verification replicates; the
calibration is written before the observed response is read. SIGNED_CR_FINAL is never read (audit hook).

Run from the BL repository root.
  selftest | timing | freeze --approval TEXT | run [--procs N] | run --dry-synthetic --out /tmp/DIR [--limit N]
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys  # noqa: E402

FORBIDDEN_OPENED = []


def _audit(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        s = os.fsdecode(args[0])
        base = s.replace("\\", "/").rsplit("/", 1)[-1]
        if "signed" in base.lower():
            FORBIDDEN_OPENED.append(s)
            raise SystemExit(f"A-T-V refused: forbidden input opened ({s}): no SIGNED file may be read")


sys.addaudithook(_audit)

import argparse  # noqa: E402
import fcntl  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_at_bayes as ATB  # noqa: E402
import eq8_a_bayes as A  # noqa: E402

E = A.E
YEAR = A.YEAR
PROTOCOL = Path("docs/PROTOCOL_EQ8_ATV.md")
OUT = Path("results/EQ8_ATV")
S5_DIR = Path("results/EQ8_SSN/S5_LONG")
AL_DIR = Path("results/EQ8_AL")
AL_LOG = Path("reviews/AUTONOMA_20261224_AT/al_corsa.log")
AT_SUMMARY = Path("results/EQ8_AT/SUMMARY_AT.json")
BIC_REPORT = Path("results/EQ8_BIC/BIC_TAU_BY_T_VERSION.csv")
BIC_CURVES = Path("results/EQ8_BIC/BIC_TAU_CURVES.csv")
PROXIES = ATB.PROXIES
LEVELS = ("C2", "R1")
C_N = (0.05, 0.10, 0.25, 0.45)
C_MAIN = 0.10
DELTA0 = (0.10, 0.20, 0.30, 0.50)
TAU_FIXED_YR = (0.05, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0)
TAU_LIM_YR = (0.05, 10.0)
PUB_RANGE = (0.5, 5.0)
N_REP = 1000
SEED_BASE, DRY_BASE, STRIDE = 45_900_000, 93_000_000, 150_000
SEED_RANGE = (45_900_000, 46_199_999)
DRY_RESPONSE_SEED = 93_290_000
FP_MAX, POWER_MIN = 62, 0.80
JOINT_MIN, COV_NMIN, COV_LO, COV_HI = 0.80, 50, 0.80, 0.90
LAMBDA_ZERO = 1e-9
EXPECTED_TAU_YR = ATB.EXPECTED_TAU_YR

S = {}


def sha(p):
    return A.sha(p)


def dumps(obj, **kw):
    return json.dumps(obj, allow_nan=False, default=_js, ensure_ascii=False, **kw)


def _js(v):
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        return float(v)
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, np.bool_):
        return bool(v)
    return str(v)


def wilson(k, n):
    return tuple(float(v) for v in E.wilson(k, n)) if n > 0 else (None, None)


def write_atomic(path, text):
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


# ============================================================================ parameters, grids, truths (per proxy)

def tau_days(c, delta, ref, t2_med):
    """tau(c, delta) in days: exact inversion of the drop at T_med between |Tdot| quartiles (E.tau_for with a = a(c))."""
    if c <= 0:
        return None
    a = A.a_of_c(c, t2_med)
    q1, q3 = ref["q1"] / E.T_SCALE, ref["q3"] / E.T_SCALE
    den = a * ((q3 ** 2 - q1 ** 2) - delta * q3 ** 2)
    if den <= 0:
        return None
    return float(np.sqrt(delta * (1 + a * t2_med) / den))


def delta_of(c, tau_d, ref, t2_med):
    if c <= 0:
        return 0.0
    a = A.a_of_c(c, t2_med)
    return A.delta_ab(a, a * tau_d ** 2, ref)


def grids(p):
    ref, t2 = p["ref"], p["t_med2"]
    t20, t30 = tau_days(C_MAIN, 0.20, ref, t2) / YEAR, tau_days(C_MAIN, 0.30, ref, t2) / YEAR
    cg = np.unique(np.round(np.concatenate([A.C_GRID, C_N]), 10))
    lt = np.unique(np.round(np.concatenate([A.LOGTAU_GRID, np.log10(list(TAU_FIXED_YR) + [t20, t30])]), 12))
    tau_inv = [0.0] + sorted(set(TAU_FIXED_YR) | {t20, t30})
    return dict(c=cg, logtau=lt, tau20=t20, tau30=t30, tau_inv=tau_inv)


def node_table(p, gr):
    ref, t2 = p["ref"], p["t_med2"]
    taus = 10 ** gr["logtau"]
    cpos = gr["c"][gr["c"] > 0]
    nodes, kind = [(0.0, 0.0)], ["M0"]
    nodes += [(c, 0.0) for c in cpos]
    kind += ["M1"] * len(cpos)
    nodes += [(c, t) for c in cpos for t in taus]
    kind += ["M2"] * (len(cpos) * len(taus))
    for c in cpos:
        for d in DELTA0:
            td = tau_days(c, d, ref, t2)
            if td is None:
                continue
            t = td / YEAR
            if not (TAU_LIM_YR[0] - 1e-12 <= t <= TAU_LIM_YR[1] + 1e-12) or np.min(np.abs(taus - t)) <= 1e-12 * t:
                continue
            nodes.append((c, t))
            kind.append("M2x")
    c = np.array([n[0] for n in nodes])
    tau = np.array([n[1] for n in nodes])
    dl = np.array([delta_of(ci, ti * YEAR, ref, t2) if k in ("M2", "M2x") else 0.0 for ci, ti, k in zip(c, tau, kind)])
    return dict(nodes=nodes, kind=np.array(kind), c=c, tau=tau, delta=dl)


def truth_list(p, gr):
    ref, t2 = p["ref"], p["t_med2"]
    T = [dict(name="M0", c=0.0, tau=0.0, family=False)]
    T += [dict(name=f"M1_c{c:g}", c=c, tau=0.0, family=False) for c in C_N]
    nodes = [t for t in gr["tau_inv"] if t > 0]
    for c in C_N:
        for tau in nodes:
            T.append(dict(name=f"M2_c{c:g}_t{tau:.6g}", c=c, tau=float(tau), family=False, o3_node=True))
    for d in DELTA0:
        for c in C_N:
            td = tau_days(c, d, ref, t2)
            if td is None:
                continue
            tau = td / YEAR
            if not (TAU_LIM_YR[0] <= tau <= TAU_LIM_YR[1]) or any(abs(tau - n) <= 1e-9 for n in nodes):
                continue
            T.append(dict(name=f"M2_c{c:g}_d{d:g}", c=c, tau=float(tau), family=False, o3_node=False))
    T += [dict(name="M0_fam", c=0.0, tau=0.0, family=True), dict(name="M1_c0.1_fam", c=C_MAIN, tau=0.0, family=True)]
    for t in T:
        t["kind"] = "M0" if t["c"] == 0 else ("M1" if t["tau"] == 0 else "M2")
        t["delta"] = float(delta_of(t["c"], t["tau"] * YEAR, ref, t2)) if t["kind"] == "M2" else 0.0
    return T


def scenario_sets(T, gr):
    idx = {t["name"]: i for i, t in enumerate(T)}

    def m2(c, tau):
        return [i for i, t in enumerate(T) if t["kind"] == "M2" and abs(t["c"] - c) < 1e-12 and abs(t["tau"] - tau) < 1e-9][0]
    o3 = [m2(C_MAIN, gr["tau20"]), m2(C_MAIN, gr["tau30"]), m2(C_MAIN, 1.0)]
    return dict(o3=o3, m1_main=idx["M1_c0.1"], null21=[0] + [idx[f"M1_c{c:g}"] for c in C_N] + [idx["M0_fam"], idx["M1_c0.1_fam"]],
                null10=[0, idx["M0_fam"]], delta20=o3[0], delta30=o3[1])


def seed_of(p, t, k, r, dry=False):
    return (DRY_BASE if dry else SEED_BASE) + STRIDE * p + 2000 * t + 1000 * k + r


# ============================================================================ setup

def setup(profiles=True):
    S.clear()
    ATB.setup(profiles=False)
    th = A.S["theta"]
    S["proxies"] = {}
    for pi, short in enumerate(PROXIES):
        p = ATB.P[short]
        gr = grids(p)
        NT = node_table(p, gr)
        T = truth_list(p, gr)
        lev = {}
        for level in LEVELS:
            d = p["lev"][level]["d"]
            gs = [A.g_of(d, A.a_of_c(c, d.t2_med) if c > 0 else 0.0, t * YEAR) for c, t in NT["nodes"]]
            lev[level] = dict(d=d, ok=p["lev"][level]["ok"], pre=A.Precomp(d, th, gs))
            if profiles:
                a, b = A.ab_axes(d)
                lev[level]["ab"] = (a, b, A.Precomp(d, th, [A.g_of(d, ai, b=bj) for ai in a for bj in b]))
        S["proxies"][short] = dict(i=pi, p=p, gr=gr, NT=NT, T=T, sets=scenario_sets(T, gr), lev=lev)
    return S


def truth_D(short, t):
    pr = S["proxies"][short]
    tr, p = pr["T"][t], pr["p"]
    if tr["c"] <= 0:
        return np.ones(len(p["t2_full"]))
    a = A.a_of_c(tr["c"], p["t_med2"])
    return 1 + a * (p["t2_full"] + (tr["tau"] * YEAR * p["r_full"]) ** 2)


# ============================================================================ statistics

def zero_clip(v, what):
    if v < -LAMBDA_ZERO:
        raise SystemExit(f"A-T-V stopped: negative likelihood ratio {what} = {v} (grid error)")
    return 0.0 if abs(v) <= LAMBDA_ZERO else float(v)


def lr_stats(lp, NT, gr, est=True):
    kind = NT["kind"]
    l0 = lp[0]
    m1 = max(l0, lp[kind == "M1"].max())
    allm = lp.max()
    out = dict(lam21=zero_clip(2 * (allm - m1), "L21"), lam10=zero_clip(2 * (m1 - l0), "L10"))
    out["lup"] = [zero_clip(2 * (allm - lp[np.isin(kind, ["M2", "M2x"]) & (NT["delta"] >= d - 1e-12)].max()), f"Lup{d}")
                  for d in DELTA0]
    lt = [out["lam21"]]
    for t in gr["tau_inv"][1:]:
        m = (kind == "M2") & (np.abs(NT["tau"] - t) <= 1e-9 * t)
        lt.append(zero_clip(2 * (allm - max(l0, lp[m].max())), f"Ltau{t}"))
    out["ltau"] = lt
    out["lhat"] = dict(M0=float(l0), M1=float(m1), M2=float(allm))
    if est:
        j = int(np.argmax(lp))
        out["argmax"] = dict(c=float(NT["c"][j]), tau=float(NT["tau"][j]), delta=float(NT["delta"][j]), kind=str(kind[j]))
    return out


def analyse(short, level, yy, ab=False, est=True):
    pr = S["proxies"][short]
    lv = pr["lev"][level]
    lp = lv["pre"].ll(yy, profiled=True)
    rec = lr_stats(lp, pr["NT"], pr["gr"], est=est)
    if ab:
        rec["ab_touches"] = ab_touches(yy, lv["ab"])
    return rec, lp


def ab_touches(yy, ab):
    """Only the indicator of the (a, b) profile (step A section 3): does the set {Delta log L <= 3} touch axes or grid limits."""
    a, b, pre = ab
    pl = pre.ll(yy, profiled=True).reshape(len(a), len(b))
    inside = pl >= pl.max() - 3.0
    return bool(inside[0, :].any() or inside[:, 0].any() or inside[-1, :].any() or inside[:, -1].any())


def one_task(task):
    short, t, k, r, dry = task
    pr = S["proxies"][short]
    seed = seed_of(pr["i"], t, k, r, dry)
    rng = np.random.default_rng(seed)
    y = ATB.gen_y(rng, truth_D(short, t), bool(pr["T"][t]["family"]))
    row = dict(proxy=short, t=t, k=k, r=r, seed=seed)
    ab = k == 1 and t in pr["sets"]["o3"]
    for level in LEVELS:
        yy = ATB.level_values(y, level)[pr["lev"][level]["ok"]]
        row[level], _ = analyse(short, level, yy, ab=ab, est=False)
    return row


def task_list(dry=False, limit=None):
    n = limit or N_REP
    return [(short, t, k, r, dry) for short in PROXIES for t in range(len(S["proxies"][short]["T"])) for k in (0, 1)
            for r in range(n)]


def task_key(t):
    return (t[0], int(t[1]), int(t[2]), int(t[3]))


def row_key(x):
    return (x["proxy"], int(x["t"]), int(x["k"]), int(x["r"]))


# ============================================================================ calibration and readings

def q95(v):
    return float(np.quantile(np.asarray(v, float), 0.95, method="higher"))


def count_block(vals, cond):
    k = int(sum(1 for v in vals if cond(v)))
    return dict(n=len(vals), k=k, rate=(k / len(vals) if vals else None), wilson=wilson(k, len(vals)))


def thresholds(by, short, level):
    pr = S["proxies"][short]
    T, sets, gr = pr["T"], pr["sets"], pr["gr"]

    def qmax(truths, f):
        best, arg = -np.inf, None
        for t in truths:
            rs = [x[level] for x in by.get((short, t, 0), [])]
            if rs:
                v = q95([f(r) for r in rs])
                if v > best:
                    best, arg = v, T[t]["name"]
        return best, arg
    th = {}
    th["c21"], th["c21_from"] = qmax(sets["null21"], lambda r: r["lam21"])
    th["c10"], th["c10_from"] = qmax(sets["null10"], lambda r: r["lam10"])
    th["cup"], th["cup_from"] = [], []
    for i, d in enumerate(DELTA0):
        v, a = qmax([t for t, x in enumerate(T) if x["kind"] == "M2" and x["delta"] >= d - 1e-12], lambda r, i=i: r["lup"][i])
        th["cup"].append(v)
        th["cup_from"].append(a)
    th["ctau"], th["ctau_from"] = [th["c21"]], [th["c21_from"]]
    for j, tau in enumerate(gr["tau_inv"][1:], start=1):
        v, a = qmax([t for t, x in enumerate(T) if x.get("o3_node") and abs(x["tau"] - tau) <= 1e-9],
                    lambda r, j=j: r["ltau"][j])
        th["ctau"].append(v)
        th["ctau_from"].append(a)
    return th


def up_rejections(lup, th):
    rej = [lup[i] > th["cup"][i] for i in range(len(DELTA0))]
    return [all(rej[i:]) for i in range(len(DELTA0))]


def inv_identified(rec, th, gr):
    adm = [j for j, v in enumerate(rec["ltau"]) if v <= th["ctau"][j]]
    taus = gr["tau_inv"]
    det = rec["lam21"] > th["c21"]
    conn = bool(adm) and adm == list(range(adm[0], adm[-1] + 1))
    inside = bool(adm) and all(PUB_RANGE[0] - 1e-12 <= taus[j] <= PUB_RANGE[1] + 1e-12 for j in adm)
    prof = rec.get("ab_touches")
    return dict(detected=bool(det), set=adm, connected=conn, inside=inside, profile_ok=(None if prof is None else not prof),
                identified=bool(det and conn and inside and prof is False))


def calibration(rows):
    rows = sorted(rows, key=row_key)
    by = {}
    for x in rows:
        by.setdefault((x["proxy"], x["t"], x["k"]), []).append(x)
    out = {}
    for short in PROXIES:
        pr = S["proxies"][short]
        T, sets, gr = pr["T"], pr["sets"], pr["gr"]
        res = {}
        for level in LEVELS:
            th = thresholds(by, short, level)
            ver = lambda t: [x[level] for x in by.get((short, t, 1), [])]  # noqa: E731
            tv = {}
            for t, tr in enumerate(T):
                rs = ver(t)
                ups = [up_rejections(r["lup"], th) for r in rs]
                tv[tr["name"]] = dict(c=tr["c"], tau=tr["tau"], delta=tr["delta"], kind=tr["kind"], family=tr["family"],
                                      lam21_reject=count_block([r["lam21"] for r in rs], lambda z: z > th["c21"]),
                                      lam10_reject=count_block([r["lam10"] for r in rs], lambda z: z > th["c10"]),
                                      o2_reject=[count_block([u[i] for u in ups], bool) for i in range(len(DELTA0))],
                                      tau_excluded=[count_block([r["ltau"][j] for r in rs], lambda z, j=j: z > th["ctau"][j])
                                                    for j in range(len(gr["tau_inv"]))])
            nm = lambda t: T[t]["name"]  # noqa: E731
            ok_fp = lambda ts, f: all(f(tv[nm(t)]) <= FP_MAX for t in ts)  # noqa: E731
            pw = lambda t, f: bool(f(tv[nm(t)]) >= POWER_MIN)  # noqa: E731
            fl = dict(lam21_cal=ok_fp(sets["null21"], lambda g: g["lam21_reject"]["k"]),
                      lam21_power=pw(sets["delta20"], lambda g: g["lam21_reject"]["wilson"][0]),
                      lam10_cal=ok_fp(sets["null10"], lambda g: g["lam10_reject"]["k"]),
                      lam10_power=pw(sets["m1_main"], lambda g: g["lam10_reject"]["wilson"][0]))
            fl["o2_delta0_calibrated"] = [ok_fp([t for t, x in enumerate(T) if x["kind"] == "M2" and x["delta"] >= d - 1e-12],
                                                lambda g, i=i: g["o2_reject"][i]["k"]) for i, d in enumerate(DELTA0)]
            fl["o2_power_m1"] = pw(sets["m1_main"], lambda g: g["o2_reject"][DELTA0.index(0.20)]["wilson"][0])
            fl["o2_passed"] = bool(all(fl["o2_delta0_calibrated"]) and fl["o2_power_m1"])
            nodes = [dict(tau=0.0, calibrated=fl["lam21_cal"])]
            for j, tau in enumerate(gr["tau_inv"][1:], start=1):
                trs = [t for t, x in enumerate(T) if x.get("o3_node") and abs(x["tau"] - tau) <= 1e-9]
                nodes.append(dict(tau=tau, calibrated=all(tv[nm(t)]["tau_excluded"][j]["k"] <= FP_MAX for t in trs)))
            sc = {}
            for t in sets["o3"]:
                rs = ver(t)
                jt = [j for j, v in enumerate(gr["tau_inv"]) if abs(v - T[t]["tau"]) <= 1e-9][0]
                ids = [inv_identified(r, th, gr) for r in rs]
                joint = [i for i in ids if i["identified"]]
                cov = sum(1 for i in joint if jt in i["set"])
                wj, wc = wilson(len(joint), len(rs)), wilson(cov, len(joint))
                jok = bool(rs and wj[0] >= JOINT_MIN)
                if len(joint) < COV_NMIN:
                    cs, cok = "copertura non verificabile", False
                else:
                    cok = bool(wc[0] >= COV_LO and wc[1] >= COV_HI)
                    cs = "copertura verificata" if cok else "copertura non verificata"
                sc[nm(t)] = dict(n=len(rs), joint=len(joint), joint_wilson=wj, joint_ok=jok, coverage_identified=cov,
                                 coverage_wilson=wc, coverage_state=cs, coverage_ok=cok,
                                 coverage_before_selection=sum(1 for i in ids if jt in i["set"]), passed=bool(jok and cok))
            o3 = dict(scenarios=sc, nodes=nodes, passed=bool(all(v["passed"] for v in sc.values())
                                                               and all(n["calibrated"] for n in nodes)))
            res[level] = dict(thresholds=th, truths=tv, flags=fl, o3_inversion=o3)
        out[short] = dict(version=PROXIES[short], ref=pr["p"]["ref"], tau20_yr=gr["tau20"], tau30_yr=gr["tau30"], levels=res)
    return out


def lam_reading(v, c, cal, power, what):
    if not cal:
        return f"{what}: non calibrato"
    if v > c:
        return f"{what}: rifiuto calibrato ({v:.3f} > {c:.3f})"
    return f"{what}: nessun rifiuto" + (" al livello rilevabile" if power else "; non decidibile per potenza")


def observed_values(dry):
    if dry:
        return ATB.gen_y(np.random.default_rng(DRY_RESPONSE_SEED), np.ones(len(ATB.G["mu0"])), False)
    return A.observed("hmi", False)


def observed_analysis(y, cal, dry):
    out = {}
    if not dry:                                                           # the comparisons are mandatory in the real run
        for f in (AT_SUMMARY, BIC_REPORT, BIC_CURVES):
            if not f.exists():
                raise SystemExit(f"A-T-V stopped: comparison file {f} missing")
    at = None if dry or not AT_SUMMARY.exists() else json.loads(AT_SUMMARY.read_text())
    bic_rep = None if not BIC_REPORT.exists() else pd.read_csv(BIC_REPORT)
    for short in PROXIES:
        pr = S["proxies"][short]
        out[short] = {}
        for level in LEVELS:
            lv = pr["lev"][level]
            c = cal[short]["levels"][level]
            th, fl = c["thresholds"], c["flags"]
            yy = ATB.level_values(y, level)[lv["ok"]]
            rec, lp = analyse(short, level, yy, ab=True, est=False)
            rej = up_rejections(rec["lup"], th)
            usable = [all(fl["o2_delta0_calibrated"][i:]) for i in range(len(DELTA0))]
            dup = next((DELTA0[i] for i in range(len(DELTA0)) if rej[i] and usable[i]), None)
            ident = inv_identified(rec, th, pr["gr"])
            sy = [pr["gr"]["tau_inv"][j] for j in ident["set"]]
            lam_ok = bool(fl["lam21_cal"] and rec["lam21"] > th["c21"])
            o3 = c["o3_inversion"]["passed"]
            if lam_ok and o3 and ident["identified"]:
                tau_txt = "τ stimato (via di verosimiglianza)"
            elif ident["identified"]:
                tau_txt = "τ identificato sul dato, stima non riportabile"
            else:
                tau_txt = "τ non identificato sul dato"
            n, p = lv["d"].n, lv["d"].p
            ncr = int(len(np.unique(lv["d"].cr)))
            lh = rec["lhat"]
            NT = pr["NT"]
            Rt = []
            taus = 10 ** pr["gr"]["logtau"]
            for t in taus:
                m = (NT["kind"] == "M2") & (np.abs(NT["tau"] - t) <= 1e-9 * t)
                Rt.append(float(np.exp(max(lp[0], lp[m].max()) - lh["M2"])))
            mx = NT["kind"] == "M2x"
            off_node = bool(mx.any() and lp[mx].max() > lp[~mx].max())                 # no index of the maximum is read
            r = dict(n=int(n), p=int(p), lambda21=rec["lam21"], lambda10=rec["lam10"], lambda_up=rec["lup"],
                     lambda_tau=rec["ltau"], ab_touches=rec["ab_touches"],
                     readings=dict(lambda21=lam_reading(rec["lam21"], th["c21"], fl["lam21_cal"], fl["lam21_power"],
                                                        "Λ₂₁ (forma 2 contro forma 1)"),
                                   lambda10=lam_reading(rec["lam10"], th["c10"], fl["lam10_cal"], fl["lam10_power"],
                                                        "Λ₁₀ (forma 1 contro M0)"),
                                   O1="O1 non valutato con calibrazione"),
                     O2=dict(rejected=rej, calibrated=fl["o2_delta0_calibrated"], delta_up=dup, passed=fl["o2_passed"],
                             reading=(f"δ < {dup:g} (95 % calibrato sul reticolo verificato)" if dup is not None
                                      else "nessun margine dichiarabile")),
                     tau_inversion=dict(set_years=sy, hull_years=([min(sy), max(sy)] if sy else None), **ident),
                     tau_reading=dict(text=tau_txt, conditions={"Λ₂₁ calibrato e significativo": lam_ok,
                                                                "O3 per inversione superato": bool(o3),
                                                                "τ identificato sul dato (inversione)": ident["identified"]}),
                     BIC=dict(dBIC_M1_M0=-2 * (lh["M1"] - lh["M0"]) + np.log(ncr), dBIC_M2_M1=-2 * (lh["M2"] - lh["M1"]) + np.log(ncr),
                              k=[int(p), int(p) + 1, int(p) + 2], n_CR=ncr, n_rows=int(n),
                              note="BIC = -2 l + k ln n_CR, verosimiglianza gaussiana a rumore fisso (diversa dal BIC del § 6.3)"),
                     R_tau=dict(tau_years=taus.tolist(), R=Rt, denominator="l_hat(M2) sulla griglia estesa",
                                maximum_on_frontier_node_not_shown=off_node))
            bic_m = {"M0": -2 * lh["M0"] + p * np.log(ncr), "M1": -2 * lh["M1"] + (p + 1) * np.log(ncr),
                     "M2": -2 * lh["M2"] + (p + 2) * np.log(ncr)}
            r["BIC"]["preferred"] = min(bic_m, key=bic_m.get)
            if bic_rep is not None:
                row = bic_rep[(bic_rep.version == PROXIES[short]) & (bic_rep.level == level)]
                if len(row) != 1 and not dry:
                    raise SystemExit(f"A-T-V stopped: {len(row)} rows of {PROXIES[short]} {level} in {BIC_REPORT}")
                if len(row) == 1:
                    rr = row.iloc[0]
                    cmp = dict(dBIC_M1_M0=float(rr.dBIC_M1_M0), dBIC_M2_M1=float(rr.dBIC_M2_M1), preferred=str(rr.best_model),
                               tau_bic_years=float(rr.tau_bic_days) / YEAR,
                               note="n ln(SSE/n) + k ln n, n = rotazioni distinte, fit del runner (definizione diversa)")
                    cmp["same_sign_dBIC_M1_M0"] = bool(np.sign(cmp["dBIC_M1_M0"]) == np.sign(r["BIC"]["dBIC_M1_M0"]))
                    cmp["same_sign_dBIC_M2_M1"] = bool(np.sign(cmp["dBIC_M2_M1"]) == np.sign(r["BIC"]["dBIC_M2_M1"]))
                    cmp["same_preferred_model"] = bool(cmp["preferred"] == r["BIC"]["preferred"])
                    if BIC_CURVES.exists():
                        cu = pd.read_csv(BIC_CURVES)
                        cu = cu[(cu.version == PROXIES[short]) & (cu.level == level)]
                        ty = cu.tau_days.to_numpy(float) / YEAR
                        m = (ty >= TAU_LIM_YR[0]) & (ty <= TAU_LIM_YR[1])
                        Rrep = np.exp(-(cu.bic_M2.to_numpy(float) - cu.bic_M2.min()) / 2)[m]
                        Rour = np.interp(np.log10(ty[m]), np.log10(taus), np.array(Rt))
                        if not m.any() and not dry:
                            raise SystemExit(f"A-T-V stopped: no common tau with {BIC_CURVES} for {short} {level}")
                        cmp["R_common_tau_years"] = ty[m].tolist()
                        cmp["R_report"] = Rrep.tolist()
                        cmp["R_ours_interpolated"] = Rour.tolist()
                        cmp["tau_of_max_report_years"] = float(ty[m][np.argmax(Rrep)]) if m.any() else None
                        cmp["tau_of_max_ours_years"] = ((float(ty[m][np.argmax(Rour)]) if m.any() else None) if fl["o2_passed"]
                                                        else "non riportato: il τ puntuale richiede O2 superato")
                    r["BIC_report_section_6_3"] = cmp
            if at is None and not dry:
                raise SystemExit("A-T-V stopped: A-T summary missing")
            if at is not None:
                ar = at["results"][short][level]
                r["A_T"] = dict(bf_primary=ar["bf"]["primary/primary"], verdict=ar["verdict"], tau_reading=ar["tau_reading"])
            if fl["o2_passed"]:
                j = int(np.argmax(lp))
                r["fit"] = dict(c=float(NT["c"][j]), tau_years=float(NT["tau"][j]), delta=float(NT["delta"][j]))
            else:
                r["fit"] = "accesso al fit chiuso (O2 non superato): massimi non letti come stime"
            out[short][level] = r
    return out


# ============================================================================ freeze, verify, chain, run

def all_seeds(dry=False):
    return [seed_of(S["proxies"][s]["i"], t, k, r, dry) for s in PROXIES for t in range(len(S["proxies"][s]["T"]))
            for k in (0, 1) for r in range(N_REP)]


def inputs():
    out, seen = [], set()
    for p in ATB.inputs() + [PROTOCOL, Path("scripts/eq8_atv_lik.py"), Path("scripts/eq8_at_bayes.py"), Path("docs/PROTOCOL_EQ8_AT.md")]:
        k = str(Path(p).resolve())
        if k not in seen:
            seen.add(k)
            out.append(Path(p))
    return out


def design_record():
    return {short: dict(ref=pr["p"]["ref"], tau20_yr=pr["gr"]["tau20"], tau30_yr=pr["gr"]["tau30"], n_nodes=len(pr["NT"]["nodes"]),
                        n_truths=len(pr["T"]), truths=pr["T"],
                        n={lv: int(pr["lev"][lv]["ok"].sum()) for lv in LEVELS}) for short, pr in S["proxies"].items()}


def freeze(approval):
    if not approval.strip() or not PROTOCOL.exists():
        raise SystemExit("A-T-V refused: freeze needs docs/PROTOCOL_EQ8_ATV.md and an approval")
    setup(profiles=False)
    seeds = all_seeds()
    if len(set(seeds)) != len(seeds) or min(seeds) < SEED_RANGE[0] or max(seeds) > SEED_RANGE[1]:
        raise SystemExit("A-T-V refused: expanded seeds not distinct or outside the registered range")
    OUT.mkdir(parents=True, exist_ok=True)
    rec = dict(stage="A-T-V", approval=approval, seed_range=list(SEED_RANGE), n_seeds=len(seeds), n_rep=N_REP,
               frozen=time.strftime("%Y-%m-%d %H:%M:%S"), sha256={str(p): sha(p) for p in inputs()}, design=design_record())
    with open(OUT / "FREEZE_ATV.json", "x") as fh:
        fh.write(dumps(rec, indent=1))
    print(dumps({k: v for k, v in rec.items() if k != "design"}, indent=1))


def verify():
    rec = json.loads((OUT / "FREEZE_ATV.json").read_text())
    if rec.get("stage") != "A-T-V" or not rec.get("approval") or rec.get("n_rep") != N_REP:
        raise SystemExit("A-T-V refused: receipt stage, approval or sizes")
    if set(rec["sha256"]) != {str(p) for p in inputs()}:
        raise SystemExit("A-T-V refused: receipt inputs differ from the code")
    for p, h in rec["sha256"].items():
        if sha(p) != h:
            raise SystemExit(f"A-T-V refused: {p} differs from the receipt")


def hold_s5_lock():
    fh = open(S5_DIR / "run.lock", "a")
    fcntl.flock(fh, fcntl.LOCK_EX)
    if not (S5_DIR / "S5_DONE").exists():
        raise SystemExit("A-T-V: S5 not done (S5_DONE missing); not started")
    return fh


def chain_check():
    """Programme sections 2 and 5: A-L finished with code 0, run receipt with the expected verified products, no stop line."""
    lines = [x for x in (AL_LOG.read_text().splitlines() if AL_LOG.exists() else []) if x.strip()]
    if not lines or not re.search(r"A-L terminato con codice 0\s*$", lines[-1]):
        raise SystemExit("A-T-V: A-L not finished with code 0 (al_corsa.log); not started")
    rr = AL_DIR / "RUN_RECEIPT_AL.json"
    if not rr.exists():
        raise SystemExit("A-T-V: RUN_RECEIPT_AL.json missing; not started")
    rec = json.loads(rr.read_text())
    if rec.get("freeze_receipt_sha256") != sha(AL_DIR / "FREEZE_AL.json"):
        raise SystemExit("A-T-V: FREEZE_AL.json differs from the A-L run receipt; not started")
    base = {"REPLICATES_AL.jsonl", "GENERATOR_AL.json", "REALIZATION_AL.json", "NUMERIC_CHECK_AL.json", "CALIBRATION_AL.json",
            "OBSERVED_AL.json", "SUMMARY_AL.json"}
    if set(rec.get("products", {})) not in (base, base | {"REPLICATES_AL_FINE.jsonl"}):
        raise SystemExit("A-T-V: A-L run receipt does not list the expected products; not started")
    for name, h in rec["products"].items():
        if sha(AL_DIR / name) != h:
            raise SystemExit(f"A-T-V: A-L product {name} differs from its run receipt; not started")
    log = (AL_DIR / "run.log").read_text() if (AL_DIR / "run.log").exists() else ""
    if not log.strip():
        raise SystemExit("A-T-V: A-L run.log missing or empty; not started")
    if re.search(r"A-L stopped|A-L refused|A-L: .*not started|Traceback", log):
        raise SystemExit("A-T-V: stop line in the A-L log; not started")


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
                raise SystemExit(f"A-T-V stopped: corrupted line {i} in {path}")
    return rows


def write_once(path, text, dry):
    if path.exists() and not dry:
        if path.read_text() != text:
            raise SystemExit(f"A-T-V stopped: {path} exists and differs from the recomputed content")
        return
    write_atomic(path, text)


def run(procs, out, dry=False, limit=None):
    out.mkdir(parents=True, exist_ok=True)
    lock = None
    if not dry:
        lock = hold_s5_lock()
        chain_check()
    setup()
    if not dry:
        verify()
        if not (out / "RUN_STARTED").exists():
            write_atomic(out / "RUN_STARTED", time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    tasks = task_list(dry, limit)
    want = {task_key(t): seed_of(S["proxies"][t[0]]["i"], t[1], t[2], t[3], dry) for t in tasks}
    path = out / "REPLICATES_ATV.jsonl"
    rows, seen = [], set()
    for x in read_rows(path):
        if row_key(x) in want and x["seed"] == want[row_key(x)] and row_key(x) not in seen:
            seen.add(row_key(x))
            rows.append(x)
    todo = [t for t in tasks if task_key(t) not in seen]
    print(f"{len(tasks) - len(todo)} tasks done, {len(todo)} to run", flush=True)
    write_atomic(path, "".join(dumps(x) + "\n" for x in rows))
    t0 = time.time()
    if todo:
        with Pool(procs) as pool, open(path, "a") as fh:
            for k, row in enumerate(pool.imap_unordered(one_task, todo, chunksize=8)):
                if row["seed"] != want.get(row_key(row)):
                    raise SystemExit(f"A-T-V stopped: replicate {row_key(row)} with an unexpected seed")
                fh.write(dumps(row) + "\n")
                fh.flush()
                rows.append(row)
                if (k + 1) % 5000 == 0:
                    print(f"{k + 1}/{len(todo)} tasks, {time.time() - t0:.0f} s", flush=True)
    if {row_key(x) for x in rows} != set(want) or len(rows) != len(want):
        raise SystemExit("A-T-V stopped: replicate keys or seeds differ from the expected set")
    cal = calibration(rows)
    write_once(out / "CALIBRATION_ATV.json", dumps(cal, indent=1), dry)
    cal_sha = sha(out / "CALIBRATION_ATV.json")
    print("CALIBRATION_ATV.json written before the response is read:", cal_sha, flush=True)
    if not dry and not (out / "RESPONSE_OPENED").exists():
        write_atomic(out / "RESPONSE_OPENED", time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    y = observed_values(dry)
    if not np.isfinite(y).all():
        raise SystemExit("A-T-V stopped: non-finite responses")
    obs = observed_analysis(y, cal, dry)
    summary = dict(stage="A-T-V", dry_synthetic=dry, calibration_sha256=cal_sha, observed=obs,
                   flags={s: {lv: cal[s]["levels"][lv]["flags"] for lv in LEVELS} for s in PROXIES},
                   o3_passed={s: {lv: cal[s]["levels"][lv]["o3_inversion"]["passed"] for lv in LEVELS} for s in PROXIES})
    write_once(out / "SUMMARY_ATV.json", dumps(summary, indent=1), dry)
    if not dry:
        write_once(out / "RUN_RECEIPT_ATV.json", dumps(dict(freeze_receipt_sha256=sha(OUT / "FREEZE_ATV.json"),
                                                             comparison_files={str(f): sha(f) for f in (AT_SUMMARY, BIC_REPORT,
                                                                                                        BIC_CURVES)},
                                                             products={p: sha(out / p) for p in ("REPLICATES_ATV.jsonl",
                                                                                                 "CALIBRATION_ATV.json",
                                                                                                 "SUMMARY_ATV.json")}),
                                                        indent=1), dry)
    for short in PROXIES:
        for level in LEVELS:
            o = obs[short][level]
            print(short, level, dumps(dict(L21=o["readings"]["lambda21"], L10=o["readings"]["lambda10"], O2=o["O2"]["reading"],
                                           tau=o["tau_reading"]["text"])), flush=True)
    if lock is not None:
        lock.close()


# ============================================================================ selftest, timing

def selftest():
    t0 = time.time()
    setup()
    for short, pr in S["proxies"].items():
        p = pr["p"]
        a1 = A.a_of_c(C_MAIN, p["t_med2"])
        for d in (0.2, 0.3):
            assert abs(tau_days(C_MAIN, d, p["ref"], p["t_med2"]) - E.tau_for(d, a1, p["ref"])) <= 1e-9 * E.tau_for(d, a1, p["ref"])
            assert abs(delta_of(C_MAIN, E.tau_for(d, a1, p["ref"]), p["ref"], p["t_med2"]) - d) < 1e-9
        assert abs(pr["gr"]["tau20"] - EXPECTED_TAU_YR[short][0]) < 5e-4 and abs(pr["gr"]["tau30"] - EXPECTED_TAU_YR[short][1]) < 5e-4
        assert abs(p["a1"] - a1) <= 1e-12 * a1
        assert len(pr["T"]) < 75
        for t, tr in enumerate(pr["T"]):                                 # D of every truth against the direct formula
            D = truth_D(short, t)
            bad = ~(np.isfinite(p["T"]["R1"]) & np.isfinite(p["R"]["R1"]))
            if tr["c"] == 0:
                assert np.all(D == 1)
            else:
                a = A.a_of_c(tr["c"], p["t_med2"])
                Dd = 1 + a * ((p["T"]["R1"] / E.T_SCALE) ** 2 + (tr["tau"] * YEAR * p["R"]["R1"] / E.T_SCALE) ** 2)
                assert np.allclose(D[~bad], Dd[~bad], rtol=1e-12) and np.all(D[bad] == 1)
        for level in LEVELS:                                              # masks and aggregation (as A-T)
            assert int(pr["lev"][level]["ok"].sum()) == ATB.EXPECTED_N[short][level]
        yt = np.arange(len(ATB.G["mu0"]), dtype=float)
        assert np.allclose(ATB.level_values(yt, "C2"), A.S["lv"]["C2"].aggregate(yt))
        NT = pr["NT"]
        for level in LEVELS:
            lv = pr["lev"][level]
            d = lv["d"]
            # c = 0 nodes equal M0; profile equals the direct restricted computation; Lambdas >= 0
            assert np.allclose(A.g_of(d, 0.0, 365.25), 1.0)
            rng = np.random.default_rng(5)
            y = ATB.gen_y(rng, truth_D(short, pr["sets"]["o3"][0]), False)
            yy = ATB.level_values(y, level)[lv["ok"]]
            lp = lv["pre"].ll(yy, profiled=True)
            ref_prof = A.Precomp(d, A.S["theta"], [np.asarray(A.g_of(d, A.a_of_c(NT["c"][k], d.t2_med) if NT["c"][k] > 0 else 0.0,
                                                                          NT["tau"][k] * YEAR))
                                                     for k in (0, 7, 500, len(NT["nodes"]) - 1)]).ll(yy, profiled=True)
            assert np.allclose(lp[[0, 7, 500, len(NT["nodes"]) - 1]], ref_prof, rtol=0, atol=1e-8)
            rec, _ = analyse(short, level, yy, ab=True)
            assert rec["lam21"] >= 0 and rec["lam10"] >= 0 and min(rec["lup"]) >= 0 and min(rec["ltau"]) >= 0
            assert rec["ab_touches"] == ATB.ab_profile_pre(yy, d, lv["ab"])["set_touches_axes_or_limits"]
            assert "argmax" not in analyse(short, level, yy, ab=True, est=False)[0]
        row = one_task((short, pr["sets"]["o3"][0], 1, 0, True))
        assert all("argmax" not in row[level] for level in LEVELS)
        print(short, "tau20/30", round(pr["gr"]["tau20"], 4), round(pr["gr"]["tau30"], 4), "truths", len(pr["T"]),
              "nodes", len(NT["nodes"]), flush=True)
    sd = all_seeds()
    assert len(set(sd)) == len(sd) and min(sd) >= SEED_RANGE[0] and max(sd) <= SEED_RANGE[1]
    sdd = all_seeds(dry=True)
    assert len(set(sdd)) == len(sdd) and not set(sd) & set(sdd) and DRY_RESPONSE_SEED not in set(sd) | set(sdd)
    assert not FORBIDDEN_OPENED
    print(f"{len(sd)} seeds distinct inside {SEED_RANGE}; no SIGNED file opened")
    print(f"selftest OK ({time.time() - t0:.0f} s)")


def timing():
    import resource
    t0 = time.time()
    setup()
    t1 = time.time()
    out = dict(setup_s=t1 - t0)
    for short in PROXIES:
        pr = S["proxies"][short]
        for nm, task in (("plain", (short, 10, 0, 0, True)), ("o3_ver_ab", (short, pr["sets"]["o3"][0], 1, 0, True))):
            one_task(task)
            ts = time.time()
            for r in range(5):
                one_task(task[:3] + (r + 1, True))
            out[f"{short}_{nm}"] = (time.time() - ts) / 5
    out["peak_rss_GiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
    out["n_tasks"] = len(task_list())
    print(dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "timing", "freeze", "run"])
    ap.add_argument("--approval", default="")
    ap.add_argument("--procs", type=int, default=12)
    ap.add_argument("--dry-synthetic", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    elif a.cmd == "timing":
        timing()
    elif a.cmd == "freeze":
        freeze(a.approval)
    elif a.dry_synthetic:
        out = Path(a.out or "/tmp/ATV_DRY")
        if str(out.resolve()).startswith(str(Path("results").resolve())):
            raise SystemExit("dry runs must write outside results/")
        run(a.procs, out, dry=True, limit=a.limit)
    else:
        if a.out or a.limit:
            raise SystemExit("the real run takes no --out or --limit")
        run(a.procs, OUT)


if __name__ == "__main__":
    main()
