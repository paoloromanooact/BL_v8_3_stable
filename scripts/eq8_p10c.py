#!/usr/bin/env python3
"""Equation (8), step P10c: calibrated joint region of (a, b) for HMI 03 by a Neyman construction (inversion of point
likelihood-ratio tests calibrated by simulation at every grid point) and its projection on tau = sqrt(b / a).

Protocol docs/PROTOCOL_EQ8_P10C_DRAFT.md rev. 2 (frozen copy docs/PROTOCOL_EQ8_P10C.md). Note: eq. (8), estimate of tau
(eq. 2, 4, 17). Step A likelihood (fixed noise, profiled beta), level C2, E-b generator of step A (through scripts/eq8_p10b.py).
The observed C2 response is read only after CALIBRATION_P10C.json is written with its hash.

Commands: selftest | timing | freeze | run [--procs N] | run --dry --out DIR --scale s
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.stats import beta as beta_dist

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_p10b as PB  # noqa: E402  (step A setup, local E-b generator)

A, E, V = PB.A, PB.E, PB.V
YEAR = A.YEAR
PROTOCOL = Path("docs/PROTOCOL_EQ8_P10C.md")
OUT = Path("results/EQ8_P10C")
B_CAL, B_VAL, B_BAND, B_TIM, DRY = 48_000_000, 50_100_000, 50_110_000, 50_120_000, 50_000_000
N_CAL, N_VAL, N_BAND = 1000, 1000, 1000
NA, NB = 46, 43
G = {}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def jdump(obj, path):
    tmp = Path(str(path) + ".tmp")
    def conv(o):
        if isinstance(o, np.ndarray):
            return [None if (isinstance(x, float) and not math.isfinite(x)) else x for x in o.tolist()]
        if isinstance(o, (np.floating, np.integer, np.bool_)):
            return o.item()
        raise TypeError(type(o))

    def clean(o):                              # infinities (unbounded widths, tau of the origin) written as strings
        if isinstance(o, float) and not math.isfinite(o):
            return "inf" if o > 0 else ("-inf" if o < 0 else "nan")
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        return o
    tmp.write_text(json.dumps(clean(json.loads(json.dumps(obj, default=conv))), indent=1, ensure_ascii=False, allow_nan=False))
    os.replace(tmp, path)


# ============================================================================ setup and grid

def setup():
    G.clear()
    PB.setup(spline=False)
    SA = PB.S["SA"]
    d = SA["data"]["C2"]
    t2m = PB.S["t_med2"]
    a_ax, b_ax = A.ab_axes(d)
    amin = a_ax[1]
    a_list = np.concatenate([[0.0, amin / 8, amin / 4, amin / 2], a_ax[1:], [A.a_of_c(0.85, t2m), A.a_of_c(0.90, t2m)]])
    b_list = np.concatenate([b_ax, [b_ax[-1] * 4, b_ax[-1] * 16]])
    assert len(a_list) == NA and len(b_list) == NB and np.all(np.diff(a_list) > 0) and np.all(np.diff(b_list) > 0)
    gs = [A.g_of(d, a, b=b) for a in a_list for b in b_list]
    G.update(SA=SA, d=d, a=a_list, b=b_list, pre=A.Precomp(d, PB.S["theta"], gs), gs=gs, t2m=t2m, ref=PB.S["ref"],
             agg=SA["lv"]["C2"].aggregate, d1=SA["data"]["R1"])
    # GLS M0 pieces for the noise statistics (fixed covariance of A at C2)
    Sig = d.cov(PB.S["theta"])
    Si = np.linalg.inv(Sig)
    C = d.C
    M = np.linalg.inv(C.T @ Si @ C)
    G["noise"] = dict(H=M @ C.T @ Si, C=C, sdiag=np.sqrt(np.diag(Sig - C @ M @ C.T)), Sig=Sig, Si=Si,
                      logdet=np.linalg.slogdet(Sig)[1])
    cr, hemi = np.asarray(d.cr), np.asarray(d.hemi)
    nreg = np.bincount(SA["lv"]["C2"].member[SA["lv"]["C2"].member >= 0], minlength=d.n)
    G["pairs1"] = [(i, j) for i in range(d.n) for j in range(d.n) if hemi[i] == hemi[j] and cr[j] == cr[i] + 1]
    G["pairs2"] = [(i, j) for i in range(d.n) for j in range(d.n) if hemi[i] == hemi[j] and cr[j] == cr[i] + 2]
    G["pairs3"] = [(i, j) for i in range(d.n) for j in range(d.n) if hemi[i] == hemi[j] and cr[j] == cr[i] + 3]
    G["pairsNS"] = [(i, j) for i in range(d.n) for j in range(d.n) if hemi[i] == "N" and hemi[j] == "S" and cr[i] == cr[j]]
    med = np.median(nreg)
    G["hi"], G["lo"], G["nreg"] = nreg > med, nreg < med, nreg
    G["truths"] = truths()
    return G


def node(ia, ib):
    return NB * ia + ib


def tau_years(ia, ib):
    a, b = G["a"][ia], G["b"][ib]
    return math.sqrt(b / a) / YEAR if a > 0 and b > 0 else (0.0 if a > 0 else math.inf)


def truths():
    t2m, ref = PB.S["t_med2"], PB.S["ref"]
    a = G["a"]
    gr = PB.S["lev"]["C2"]["NL"]["gr"]
    ia10 = int(np.argmin(np.abs(a - A.a_of_c(0.10, t2m))))
    ia04 = int(np.argmin(np.abs(a - A.a_of_c(0.04, t2m))))

    def nearest_b(ia, tau):
        taus = np.array([tau_years(ia, ib) for ib in range(1, NB)])
        dist = np.abs(np.log(taus) - math.log(tau))
        return 1 + int(np.flatnonzero(dist == dist.min())[0])          # ties -> lower node
    q1, q3 = ref["q1"] / E.T_SCALE, ref["q3"] / E.T_SCALE
    bsd = 0.2 / ((1 - 0.2) * q3 ** 2 - q1 ** 2)
    ib_sd = 1 + int(np.argmin(np.abs(np.log(G["b"][1:]) - math.log(bsd))))
    T = [dict(name="v0_M0", ia=0, ib=0), dict(name="v1_M1", ia=ia10, ib=0), dict(name="v2_SD", ia=0, ib=ib_sd, b_target=bsd),
         dict(name="v3_M2_c0.04_tau20", ia=ia04, ib=nearest_b(ia04, gr["tau20"])),
         dict(name="v4_M2_c0.10_tau1", ia=ia10, ib=nearest_b(ia10, 1.0)),
         dict(name="v5_M2_c0.10_tau20", ia=ia10, ib=nearest_b(ia10, gr["tau20"])),
         dict(name="v6_M2_c0.10_tau30", ia=ia10, ib=nearest_b(ia10, gr["tau30"]))]
    for t in T:
        t.update(a=float(a[t["ia"]]), b=float(G["b"][t["ib"]]), tau_years=tau_years(t["ia"], t["ib"]),
                 delta=float(A.delta_ab(a[t["ia"]], G["b"][t["ib"]], ref)), on_node=True)
    a10 = A.a_of_c(0.10, t2m)
    for nm, tau in (("v7_offnode_tau20", gr["tau20"]), ("v8_offnode_tau1", 1.0)):
        b = a10 * (tau * YEAR) ** 2
        T.append(dict(name=nm, a=float(a10), b=float(b), tau_years=float(tau), delta=float(A.delta_ab(a10, b, ref)),
                      on_node=False, near=(ia10, nearest_b(ia10, tau))))
    return T


def D_of(a, b):
    d1 = G["d1"]
    return 1 + a * d1.t2 + b * d1.r ** 2


def lp_of(yy):
    return G["pre"].ll(yy, profiled=True)


def response(seed, a, b):
    y = PB.gen_y(np.random.default_rng(seed), D_of(a, b), False, 0.18)
    return G["agg"](y)


# ============================================================================ calibration (one grid point per task)

def cal_point(args):
    g, dry, n = args
    ia, ib = divmod(g, NB)
    sh = DRY if dry else 0
    out = np.empty(n)
    for r in range(n):
        lp = lp_of(response(sh + B_CAL + 1000 * g + r, G["a"][ia], G["b"][ib]))
        v = 2 * (lp.max() - lp[g])
        if not np.isfinite(v) or v < -1e-9:
            raise SystemExit(f"P10c stopped: bad Lambda at g={g} r={r}: {v}")
        out[r] = max(v, 0.0)
    return g, out


# ============================================================================ region, noise statistics

def region_of(lp, crit):
    lam = 2 * (lp.max() - lp)
    return (lam <= crit).reshape(NA, NB), lam


def geometry(R):
    lab, nc = ndimage.label(R, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    ia, ib = np.nonzero(R)
    pos = [(i, j) for i, j in zip(ia, ib) if i > 0 and j > 0]
    taus = [tau_years(i, j) for i, j in pos]
    f = dict(n_nodes=int(R.sum()), n_components=int(nc), origin=bool(R[0, 0]), b0=bool(R[1:, 0].any()), sd=bool(R[0, 1:].any()),
             amin8=bool(R[1, 1:].any()), extension=bool(R[NA - 2:, :].any() or R[:, NB - 2:].any()),
             tau_min=min(taus) if taus else None, tau_max=max(taus) if taus else None)
    f["upper_undetermined"] = bool(f["amin8"] or f["sd"])          # grid edge, not a physical conclusion
    f["width_log10"] = None if not taus else math.log10(max(taus) / min(taus))      # discrete, always finite
    comps = []
    for k in range(1, nc + 1):
        ci, cj = np.nonzero(lab == k)
        tk = [tau_years(i, j) for i, j in zip(ci, cj) if i > 0 and j > 0]
        comps.append(dict(n=int(len(ci)), tau_min=min(tk) if tk else None, tau_max=max(tk) if tk else None,
                          width_log10=math.log10(max(tk) / min(tk)) if tk else None, origin=bool((ci == 0).any() and (cj == 0).any()
                          and lab[0, 0] == k), b0=bool(((cj == 0) & (ci > 0)).any()), edge_amin8=bool(((ci == 1) & (cj > 0)).any())))
    f["components"] = comps
    f["geometry_ok"] = bool(nc == 1 and not f["origin"] and not f["b0"] and not f["sd"] and not f["amin8"] and not f["extension"]
                            and taus and 0.5 <= min(taus) and max(taus) <= 5.0)
    deltas = [A.delta_ab(G["a"][i], G["b"][j], G["ref"]) for i, j in zip(ia, ib)]
    f["delta_max_nodes"] = float(max(deltas)) if deltas else None
    return f, lab


def corr_pairs(z, pairs):
    if len(pairs) < 10:
        return None
    a = np.array([z[i] for i, _ in pairs])
    b = np.array([z[j] for _, j in pairs])
    if a.std() <= 1e-10 or b.std() <= 1e-10:            # zero variance (to rounding): degenerate
        return None
    return float(np.corrcoef(a, b)[0, 1])


def noise_stats(yy):
    N = G["noise"]
    e = yy - N["C"] @ (N["H"] @ yy)
    z = e / N["sdiag"]
    hi, lo = z[G["hi"]], z[G["lo"]]
    vl = np.var(lo, ddof=1) if len(lo) >= 10 else 0.0
    s4 = float(np.var(hi, ddof=1) / vl) if len(hi) >= 10 and vl > 1e-20 else None
    return dict(s1=float(np.sqrt(np.mean(z * z))), s2=corr_pairs(z, G["pairs1"]), s3=corr_pairs(z, G["pairsNS"]), s4=s4,
                lag2=corr_pairs(z, G["pairs2"]), lag3=corr_pairs(z, G["pairs3"]))


def bands_from(stats):
    out = {}
    for k in ("s1", "s2", "s3", "s4"):
        v = np.sort([s[k] for s in stats if s[k] is not None])
        if len(v) >= 995:
            out[k] = (float(v[5]), float(v[994]))           # 6th and 995th of 1000 (protocol section 3)
        elif len(v) >= 20:                                   # reduced dry runs only: proportional ranks
            out[k] = (float(v[max(0, int(round(0.006 * len(v))) - 1)]), float(v[min(len(v) - 1, int(round(0.995 * len(v))) - 1)]))
        else:
            out[k] = None
    return out


def adequate(st, bands):
    def inside(bd):
        return all(st[k] is None or bd[k] is None or bd[k][0] <= st[k] <= bd[k][1] for k in ("s1", "s2", "s3", "s4"))
    return bool(inside(bands["M0"]) or inside(bands["M1"]))


def band_task(args):
    m, r, dry = args
    sh = DRY if dry else 0
    a = 0.0 if m == 0 else A.a_of_c(0.10, G["t2m"])
    return m, r, noise_stats(response(sh + B_BAND + 1000 * m + r, a, 0.0))


def val_task(args):
    v, r, dry, crit, bands = args
    sh = DRY if dry else 0
    t = G["truths"][v]
    yy = response(sh + B_VAL + 1000 * v + r, t["a"], t["b"])
    R, _ = region_of(lp_of(yy), crit)
    geo, lab = geometry(R)
    st = noise_stats(yy)
    out = dict(v=v, r=r, adequate=adequate(st, bands), geometry_ok=geo["geometry_ok"], origin=geo["origin"], b0=geo["b0"],
               sd=geo["sd"], amin8=geo["amin8"], width=geo["width_log10"], n_nodes=geo["n_nodes"])
    out["selected"] = bool(out["adequate"] and out["geometry_ok"])
    if t["on_node"]:
        out["covered"] = bool(R[t["ia"], t["ib"]])
    taus_all = [tau_years(i, j) for i, j in zip(*np.nonzero(R)) if i > 0 and j > 0]
    out["tau_in_hull"] = bool(geo["geometry_ok"] and taus_all and min(taus_all) <= t["tau_years"] <= max(taus_all))
    out["b0_or_zero"] = geo["b0"]
    ia, ib = (t["ia"], t["ib"]) if t["on_node"] else t["near"]
    if lab[ia, ib] > 0:                       # hull of the discrete projection of the component holding the (nearest) node
        taus = [tau_years(i, j) for i, j in zip(*np.nonzero(lab == lab[ia, ib])) if i > 0 and j > 0]
        out["tau_in_projection"] = bool(taus and min(taus) <= t["tau_years"] <= max(taus))
    else:
        out["tau_in_projection"] = False      # (nearest) node absent from R: failure
    return out


# ============================================================================ summaries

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


def validation_summary(rows):
    T = G["truths"]
    out = {}
    for v, t in enumerate(T):
        xs = [x for x in rows if x["v"] == v]
        n = len(xs)
        e = dict(n=n, selected=sum(x["selected"] for x in xs), adequate=sum(x["adequate"] for x in xs),
                 geometry_ok=sum(x["geometry_ok"] for x in xs), origin=sum(x["origin"] for x in xs),
                 upper_undetermined=sum(x["amin8"] or x["sd"] for x in xs), with_zero=sum(x["b0_or_zero"] for x in xs),
                 empty=sum(x["width"] is None for x in xs),
                 width_median_finite=float(np.median([x["width"] for x in xs if x["width"] is not None]))
                 if any(x["width"] is not None for x in xs) else None,
                 tau_in_projection=sum(x["tau_in_projection"] for x in xs))
        if t["on_node"]:
            k = sum(x["covered"] for x in xs)
            e.update(covered=k, coverage=k / n, cp_lower=cp_lower(k, n, 0.05 / 7))
        sel = [x for x in xs if x["selected"]]
        k = sum(x["tau_in_hull"] for x in sel)                 # coverage of the discrete hull (decides publication)
        e["coverage_after_selection"] = dict(n=len(sel), k=k, wilson=wilson(k, len(sel)))
        if t["on_node"]:
            e["covered_among_selected"] = sum(x["covered"] for x in sel)
        out[t["name"]] = e
    on = [T[v]["name"] for v in range(7)]
    out["calibrated_region"] = all(out[nm]["cp_lower"] >= 0.90 for nm in on)
    m2 = [T[v]["name"] for v in range(3, 9)]
    cas = [out[nm]["coverage_after_selection"] for nm in m2]
    out["after_selection_verifiable"] = all(c["n"] >= 50 for c in cas)
    out["after_selection_ok"] = out["after_selection_verifiable"] and all(c["wilson"][0] >= 0.80 for c in cas)
    return out


# ============================================================================ commands

def selftest():
    t0 = time.time()
    setup()
    rep = {}
    d = G["d"]
    a_ax, b_ax = A.ab_axes(d)
    rep["grid_contains_ab_axes"] = bool(set(np.round(a_ax, 15)) <= set(np.round(G["a"], 15)) and set(np.round(b_ax, 6)) <= set(np.round(G["b"], 6)))
    rep["grid_size"] = [NA, NB, len(G["gs"])]
    y0 = response(B_TIM, 0.0, 0.0)
    y0b = G["agg"](PB.gen_y(np.random.default_rng(B_TIM), np.ones(G["d1"].n), False, 0.18))
    rep["generator_origin_is_M0"] = bool(np.allclose(y0, y0b))
    lp = lp_of(y0)
    lam = 2 * (lp.max() - lp)
    rep["lambda_nonneg_zero_at_max"] = bool(lam.min() >= -1e-9 and abs(lam[np.argmax(lp)]) < 1e-12)
    # precomputed profiled ll = direct GLS on 20 nodes
    N = G["noise"]
    Si = N["Si"]
    idx = [node(0, 0), node(0, 5), node(10, 0), node(14, 20), node(NA - 1, NB - 1), node(1, 1), node(25, 30)] + \
          list(np.argsort(lam)[1:14])
    worst = 0.0
    for g in idx:
        X = G["gs"][g][:, None] * d.C
        bh = np.linalg.solve(X.T @ Si @ X, X.T @ Si @ y0)
        res = y0 - X @ bh
        ll = -0.5 * (res @ Si @ res + N["logdet"] + d.n * math.log(2 * math.pi))
        worst = max(worst, abs(ll - lp[g]) / (1 + abs(ll)))
    rep["ll_direct_max_rel"] = worst
    st = noise_stats(y0)
    rep["noise_stats_example"] = st
    yc = G["noise"]["C"] @ np.linspace(1, 2, G["noise"]["C"].shape[1])          # pure composition: residuals zero
    k0 = noise_stats(yc)
    rep["noise_known_case"] = bool(k0["s1"] < 1e-8 and k0["s2"] is None and k0["s3"] is None and k0["s4"] is None)
    Rt = np.zeros((NA, NB), bool)
    Rt[10, 18:25] = True
    Rt[10, 21] = False                                                           # true node excluded, hull still spans it
    Rt[10, 21] = True
    Rt[11, 19:23] = True
    Rt[10, 21] = False
    gt, _ = geometry(Rt)
    tt = tau_years(10, 21)
    rep["hull_with_excluded_node"] = bool(gt["tau_min"] <= tt <= gt["tau_max"] and not Rt[10, 21])
    rep["n_pairs"] = dict(lag1=len(G["pairs1"]), NS=len(G["pairsNS"]), hi=int(G["hi"].sum()), lo=int(G["lo"].sum()))
    rep["truths"] = G["truths"]
    cal = {B_CAL + 1000 * g + r for g in range(NA * NB) for r in range(N_CAL)}
    val = {B_VAL + 1000 * v + r for v in range(9) for r in range(N_VAL)}
    band = {B_BAND + 1000 * m + r for m in range(2) for r in range(N_BAND)}
    tim = set(range(B_TIM, B_TIM + 1000))
    allv = cal | val | band | tim
    rep["seeds"] = bool(len(allv) == len(cal) + len(val) + len(band) + len(tim) and min(allv) >= 48_000_000
                        and max(allv) <= 50_199_999 and max(cal) <= 49_977_999)
    rep["ok"] = bool(rep["grid_contains_ab_axes"] and rep["generator_origin_is_M0"] and rep["lambda_nonneg_zero_at_max"]
                     and worst < 1e-8 and rep["seeds"] and rep["noise_known_case"] and rep["hull_with_excluded_node"])
    rep["seconds"] = time.time() - t0
    print(json.dumps(rep, indent=1, ensure_ascii=False, default=float))
    return rep


def gls_check(yy, lp, crit, label):
    """Precomputed profiled l = direct GLS on 20 nodes (origin, axes, interiors, extremes, the 5 nearest to the threshold)."""
    d, N = G["d"], G["noise"]
    lam = 2 * (lp.max() - lp)
    near = list(np.argsort(np.abs(lam - crit))[:5]) if crit is not None else list(np.argsort(lam)[1:6])
    idx = [node(0, 0), node(0, 10), node(0, 30), node(10, 0), node(30, 0), node(14, 20), node(20, 10), node(25, 30), node(8, 25),
           node(1, 1), node(1, 40), node(NA - 1, NB - 1), node(NA - 1, 0), node(0, NB - 1), int(np.argmax(lp))] + near
    worst = 0.0
    for g in idx:
        X = G["gs"][g][:, None] * d.C
        bh = np.linalg.solve(X.T @ N["Si"] @ X, X.T @ N["Si"] @ yy)
        res = yy - X @ bh
        ll = -0.5 * (res @ N["Si"] @ res + N["logdet"] + d.n * math.log(2 * math.pi))
        worst = max(worst, abs(ll - lp[g]) / (1 + abs(ll)))
    if worst > 1e-8:
        raise SystemExit(f"P10c stopped: precomputed likelihood differs from direct GLS ({label}: {worst})")
    return worst


def observed_response():
    import pandas as pd
    SA = G["SA"]
    resp = pd.read_csv(A.ROWS_R1, usecols=["HARPNUM", "T_REC", "response_e_mm"])
    m = SA["rows"][["HARPNUM", "T_REC"]].merge(resp, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    return G["agg"](m.response_e_mm.to_numpy(float))


def run(out, procs, dry=False, scale=1.0):
    out.mkdir(parents=True, exist_ok=True)
    if not dry:
        rec = json.loads((OUT / "FREEZE_P10C.json").read_text())
        for f, h in rec["files"].items():
            if sha(f) != h:
                raise SystemExit(f"frozen file changed: {f}")
    setup()
    ncal = max(10, int(N_CAL * scale))
    nval, nband = max(10, int(N_VAL * scale)), max(10, int(N_BAND * scale))
    meta = dict(mode="dry" if dry else "run", scale=scale, freeze=None if dry else sha(OUT / "FREEZE_P10C.json"),
                code=sha("scripts/eq8_p10c.py"), grid=hashlib.sha256(np.concatenate([G["a"], G["b"]]).tobytes()).hexdigest())
    mp = out / "META_P10C.json"
    lam_p, done_p = out / "CAL_LAMBDA.npy", out / "CAL_DONE.npy"
    if mp.exists() and json.loads(mp.read_text()) != meta:
        raise SystemExit("calibration arrays belong to another freeze, mode, scale, code or grid")
    if (lam_p.exists() or done_p.exists()) and not mp.exists():
        raise SystemExit("calibration arrays without metadata: resume refused")
    if done_p.exists() != lam_p.exists():
        raise SystemExit("CAL_DONE.npy and CAL_LAMBDA.npy must exist together: resume refused")
    jdump(meta, mp)
    L = np.load(lam_p) if lam_p.exists() else np.full((NA * NB, ncal), np.nan)
    done = np.load(done_p) if done_p.exists() else np.zeros(NA * NB, bool)
    todo = [(g, dry, ncal) for g in range(NA * NB) if not done[g]]
    t0 = time.time()
    with Pool(procs) as pool:
        for i, (g, arr) in enumerate(pool.imap_unordered(cal_point, todo, chunksize=2)):
            L[g], done[g] = arr, True
            if i % 50 == 0 or i == len(todo) - 1:
                np.save(str(lam_p) + ".tmp.npy", L)
                os.replace(str(lam_p) + ".tmp.npy", lam_p)
                np.save(str(done_p) + ".tmp.npy", done)
                os.replace(str(done_p) + ".tmp.npy", done_p)
                print(f"calibration {i + 1}/{len(todo)} {time.time() - t0:.0f} s", flush=True)
        if not done.all() or not np.isfinite(L).all():
            raise SystemExit("calibration incomplete")
        Ls = np.sort(L, axis=1)
        k951 = 951 if ncal == 1000 else int(math.ceil(0.951 * ncal))
        kl = 937 if ncal == 1000 else int(math.ceil(0.937 * ncal))
        kh = 964 if ncal == 1000 else min(ncal, int(math.ceil(0.964 * ncal)))
        crit, crit_lo, crit_hi = Ls[:, k951 - 1], Ls[:, kl - 1], Ls[:, kh - 1]
        bs = list(pool.imap_unordered(band_task, [(m, r, dry) for m in range(2) for r in range(nband)], chunksize=20))
        bands = {"M0": bands_from([s for m, _, s in bs if m == 0]), "M1": bands_from([s for m, _, s in bs if m == 1])}
        if any(v is None for b in bands.values() for v in b.values()):
            bands_note = "bande incomplete (statistiche degeneri o repliche insufficienti)"
        else:
            bands_note = "ok"
        vrows = list(pool.imap_unordered(val_task, [(v, r, dry, crit, bands) for v in range(9) for r in range(nval)], chunksize=20))
    vsum = validation_summary(vrows) if not any(v is None for b in bands.values() for v in b.values()) else None
    sh = DRY if dry else 0
    gls_rep = [gls_check(yr, lp_of(yr), crit, f"replica {r}")
               for r in range(5) for yr in [response(sh + B_VAL + 1000 * 5 + r, G["truths"][5]["a"], G["truths"][5]["b"])]]
    m2_exceed = {G["truths"][v]["name"]: 1 - np.mean([x["adequate"] for x in vrows if x["v"] == v]) for v in range(3, 9)}
    cal = dict(stage="P10c", dry=dry, ncal=ncal, grid=dict(a=G["a"], b=G["b"]), crit=crit, crit_lo=crit_lo, crit_hi=crit_hi,
               bands=bands, bands_note=bands_note, validation=vsum, adequacy_exceedance_under_M2=m2_exceed,
               truths=G["truths"], gls_check_replicates=max(gls_rep), products={"CAL_LAMBDA.npy": sha(lam_p)})
    cpath = out / "CALIBRATION_P10C.json"
    if cpath.exists():                         # resume: the signed calibration is preserved and must be reproduced exactly
        newp = out / "CALIBRATION_P10C.recomputed.json"
        jdump(cal, newp)
        same = json.loads(newp.read_text()) == json.loads(cpath.read_text())
        newp.unlink()
        if not same:
            raise SystemExit("existing CALIBRATION_P10C.json differs from the recomputed one (whole file): stop before the observed")
    else:
        jdump(cal, cpath)
    hcal = sha(cpath)
    print("CALIBRATION_P10C.json written before the observed response is read:", hcal, flush=True)
    # ---- observed (only now)
    yy = PB.gen_y(np.random.default_rng(DRY + 9999), np.ones(G["d1"].n), False, 0.18) if dry else None
    yy = G["agg"](yy) if dry else observed_response()
    lp = lp_of(yy)
    gls_obs = gls_check(yy, lp, crit, "osservato")
    R, lam = region_of(lp, crit)
    geo, lab = geometry(R)
    st = noise_stats(yy)
    adq = adequate(st, bands) if bands_note == "ok" else False
    uncertain = int(((lam > crit_lo) & (lam <= crit_hi)).sum())
    nodes = [dict(ia=int(i), ib=int(j), a=float(G["a"][i]), b=float(G["b"][j]), tau_years=tau_years(i, j),
                  delta=float(A.delta_ab(G["a"][i], G["b"][j], G["ref"])), component=int(lab[i, j]))
             for i, j in zip(*np.nonzero(R))]
    conds = {"validazione adeguata": bool(vsum and vsum["calibrated_region"]), "adeguatezza del rumore": adq,
             "geometria": geo["geometry_ok"], "copertura dopo selezione verificabile e ≥ 0,80": bool(vsum and vsum["after_selection_ok"])}
    tau_text = ("τ pubblicabile: nodi e inviluppo della proiezione" if all(conds.values()) else
                "τ non identificato (" + "; ".join(k for k, v in conds.items() if not v) + " non soddisfatto)")
    if geo["origin"]:
        tau_text += "; la regione contiene l'origine: tutti i τ finiti sono compatibili e M0 resta possibile"
    elif geo["upper_undetermined"]:
        tau_text += "; limite superiore di τ non determinato (contatto con a_min/8 o con a = 0)"
    thr = {}
    for nm, cc in (("937", crit_lo), ("964", crit_hi)):
        Rk, _ = region_of(lp, cc)
        gk, _ = geometry(Rk)
        thr[nm] = {k: gk[k] for k in ("n_nodes", "n_components", "origin", "b0", "sd", "amin8", "extension", "tau_min", "tau_max",
                                     "delta_max_nodes", "geometry_ok")}
    thr["changes_vs_951"] = {nm: [k for k in thr[nm] if thr[nm][k] != geo[k]] for nm in ("937", "964")}
    summ = dict(stage="P10c", dry=dry, calibration_sha256=hcal, threshold_uncertainty=thr, gls_check_observed=gls_obs, noise_stats_observed=st, noise_adequate=adq, geometry=geo,
                region_nodes=nodes, uncertain_nodes=uncertain, tau_reading=tau_text, conditions=conds,
                o2=dict(delta_max_nodes=geo["delta_max_nodes"],
                        reading=("δ ≤ δ_max (95 %, Neyman, per verità sulla griglia)" if conds["validazione adeguata"] and not geo["extension"] and adq
                                 else "massimo di δ sui nodi della regione (dicitura condizionata" +
                                 ("; generatore che non ha superato il controllo del rumore" if not adq else "") + ")")))
    jdump(summ, out / "SUMMARY_P10C.json")
    if not dry:
        jdump(dict(freeze_receipt_sha256=sha(OUT / "FREEZE_P10C.json"),
                   products={p: sha(out / p) for p in ("CAL_LAMBDA.npy", "CALIBRATION_P10C.json", "SUMMARY_P10C.json")}),
              out / "RUN_RECEIPT_P10C.json")
    print(json.dumps(dict(n_nodes=geo["n_nodes"], origin=geo["origin"], tau=tau_text, adequate=adq,
                          calibrated=conds["validazione adeguata"]), ensure_ascii=False))


def timing():
    setup()
    t0 = time.time()
    cal_point((node(14, 20), False, 20))
    tc = (time.time() - t0) / 20
    import resource
    print(json.dumps(dict(per_analysis_s=tc, total_cpu_hours=(NA * NB * N_CAL + 9 * N_VAL + 2 * N_BAND) * tc / 3600,
                          peak_rss_GiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2)))


def freeze():
    if not PROTOCOL.exists():
        raise SystemExit("frozen protocol copy missing")
    OUT.mkdir(parents=True, exist_ok=True)
    setup()
    files = [PROTOCOL, Path("scripts/eq8_p10c.py"), Path("scripts/eq8_p10b.py"), Path("scripts/eq8_a_bayes.py"),
             Path("scripts/eq8_atv_lik.py"), Path("scripts/eq8_at_bayes.py"), Path("scripts/eq8_p10a.py"), Path("scripts/eq8_hmi_r1.py"),
             Path("scripts/eq8_e_power.py"), Path("scripts/eq8_hmi_r1_prechecks.py"), Path(A.GENERATOR), A.ROWS_R1, A.ROWS_C2,
             Path("results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv"), Path("results/EQ8_P10B/FREEZE_P10B.json")]
    jdump(dict(stage="P10c", frozen=time.strftime("%Y-%m-%dT%H:%M:%S"), files={str(f): sha(f) for f in files},
               grid=dict(a=G["a"], b=G["b"], units="a per unità di (T/√10)²; b in giorni² per unità di (Ṫ/√10 per giorno)²"),
               truths=G["truths"], seeds="48_000_000-50_199_999 (protocol section 4)"), OUT / "FREEZE_P10C.json")
    print("frozen")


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
