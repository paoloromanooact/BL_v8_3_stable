#!/usr/bin/env python3
"""Equation (8), step P11a: Claude's separate recount (does NOT import scripts/eq8_p11a.py).

Recounts from the original synthetic replicates and the frozen thresholds: per family m0, m2, simultaneous alpha, maximum false
positives of Lambda21 on the nulls with the simultaneous Clopper-Pearson upper limit, level control, and for every M2 curve the
MDE80/MDE50 first and stable nodes; B1 derived thresholds Lambda = N ln(SSE ratio); MWO design diagnostic with W = I (full series
and cut <= 2009, variant ii). Compares everything with results/EQ8_P11A and prints the differences.
Protocol docs/PROTOCOL_EQ8_P11A.md (frozen rev. 3). Read only; writes nothing.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import sys  # noqa: E402
sys.dont_write_bytecode = True
import json  # noqa: E402
import math  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import beta  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = Path("results/EQ8_P11A")
TOL = 1e-9


def cp_lo(k, n, a):
    return 0.0 if k == 0 else float(beta.ppf(a, k, n - k + 1))


def cp_hi(k, n, a):
    return 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))


def qh(v, q):
    return float(np.quantile(np.asarray(v, float), q, method="higher"))


def curve(nodes, thr):
    """nodes: list of dict(delta, tau, n, k, hole, name) sorted; returns (first, stable, stability)."""
    st = ["buco" if nd["hole"] else ("passa" if nd["lo"] >= thr else "non passa") for nd in nodes]
    first = next((i for i, s in enumerate(st) if s == "passa"), None)
    stab = next((i for i, s in enumerate(st) if s == "passa" and "non passa" not in st[i + 1:]), None)
    return (None if first is None else nodes[first]["name"]), (None if stab is None else nodes[stab]["name"])


def family(fid, nulls, m2nodes, n10=()):
    """nulls: list of (name, n, k21); m2nodes: list of dict(gen, c, delta, tau, n, k, hole, name)."""
    m0, m2 = len(nulls), len(m2nodes)
    a = 0.05 / (m0 + m2)
    hi = [(cp_hi(k, n, a), k, name, n) for name, n, k in nulls]
    worst = max(hi)
    for nd in m2nodes:
        nd["lo"] = cp_lo(nd["k"], nd["n"], a) if nd["n"] else -1
    curves = {}
    by = defaultdict(list)
    for nd in m2nodes:
        by[(nd["gen"], round(nd["c"], 10))].append(nd)
    for key, ns in by.items():
        ns.sort(key=lambda x: (x["delta"], x["tau"] if x["tau"] is not None else 0.0))
        curves[key] = dict(f80=curve(ns, 0.8), f50=curve(ns, 0.5))
    return dict(id=fid, m0=m0, m2=m2, alpha=a, worst=dict(name=worst[2], k=worst[1], n=worst[3], cp=worst[0]),
                controlled=all(h[0] <= 0.05 for h in hi), curves=curves)


def stream(p):
    with open(p) as fh:
        for line in fh:
            yield json.loads(line)


def p10b():
    cal = json.load(open("results/EQ8_P10B/CALIBRATION_P10B.json"))
    T = json.load(open("results/EQ8_P10B/FREEZE_P10B.json"))["truths"]
    lam = defaultdict(list)
    for x in stream("results/EQ8_P10B/REPLICATES_P10B.jsonl"):
        if x["kind"] == "fixed" and x["k"] == 1:
            for lev in ("C2", "R1", "C2sp"):
                lam[(lev, x["t"])].append(x[lev]["lam21"])
    fams = []
    for lev in ("C2", "R1", "C2sp"):
        c21 = cal[lev]["c21"]
        nulls, m2 = [], []
        for t, tr in enumerate(T):
            v = np.asarray(lam[(lev, t)])
            n, k = len(v), int((v > c21).sum())
            if tr["kind"] in ("M0", "M1"):
                nulls.append((tr["name"], n, k))
            elif tr["kind"] == "M2":
                m2.append(dict(gen="", c=tr["c"], delta=tr["delta"], tau=tr["tau"], n=n, k=k, hole=n == 0, name=tr["name"]))
        fams.append(family(f"P10b|03|{lev}", nulls, m2))
    return fams


def atv():
    cal = json.load(open("results/EQ8_ATV/CALIBRATION_ATV.json"))
    frz = json.load(open("results/EQ8_ATV/FREEZE_ATV.json"))
    lam = defaultdict(list)
    for x in stream("results/EQ8_ATV/REPLICATES_ATV.jsonl"):
        if x["k"] == 1:
            for lev in ("C2", "R1"):
                lam[(x["proxy"], lev, x["t"])].append(x[lev]["lam21"])
    fams = []
    for p in ("01b", "09"):
        T = frz["design"][p]["truths"]
        for lev in ("C2", "R1"):
            c21 = cal[p]["levels"][lev]["thresholds"]["c21"]
            nulls, m2 = [], []
            for t, tr in enumerate(T):
                v = np.asarray(lam[(p, lev, t)])
                n, k = len(v), int((v > c21).sum())
                if tr["kind"] in ("M0", "M1"):
                    nulls.append((tr["name"], n, k))
                else:
                    m2.append(dict(gen="", c=tr["c"], delta=tr["delta"], tau=tr["tau"], n=n, k=k, hole=n == 0, name=tr["name"]))
            fams.append(family(f"ATV|{p}|{lev}", nulls, m2))
    return fams


def al():
    cal = json.load(open("results/EQ8_AL/CALIBRATION_AL.json"))
    T = json.load(open("results/EQ8_AL/FREEZE_AL.json"))["design"]["truths"]
    real = {x["t"]: bool(x["realized_dyn"]) for x in json.load(open("results/EQ8_AL/REALIZATION_AL.json"))}
    c21 = cal["thresholds"]["c21"]
    lam = defaultdict(list)
    for x in stream("results/EQ8_AL/REPLICATES_AL_FINE.jsonl"):
        if x["kind"] == "truth" and x["k"] == 1:
            lam[(x["a"], x["b"])].append(x["d1"]["lam21"])
    nulls, m2 = [], []
    for t, tr in enumerate(T):
        for b, g in ((0, "G1"), (1, "G2")):
            v = np.asarray(lam[(t, b)])
            n, k = len(v), int((v > c21).sum())
            if tr["kind"] in ("M0", "M1"):
                nulls.append((f"{tr['name']} {g}", n, k))
            else:
                hole = n == 0 or (g == "G2" and not real[t])
                m2.append(dict(gen=g, c=tr["c"], delta=tr["delta"], tau=tr["tau"], n=n, k=k, hole=hole, name=tr["name"]))
    return [family("AL|secolare|d1|G1+G2", nulls, m2)]


def b1():
    import eq8_b1_mwo as B
    S_ = B.setup()
    N = {"C2": len(S_["lv"]["C2"].rows), "R1": len(S_["lv"]["R1"].rows)}
    sc = {(s, ph): (t, v, nd) for s, t, v, nd, ph, n, lv in B.scenarios()}
    lam = defaultdict(list)
    seen = set()
    for x in stream("results/EQ8_B1_MWO/REPLICATES_B1.jsonl"):
        if x["seed"] in seen:
            raise SystemExit("B1 duplicate seed")
        seen.add(x["seed"])
        for lev in ("C2", "R1"):
            if lev in x:
                s = x[lev]["sse"]
                l21, l10 = math.log(s["M1"] / s["M2"]), math.log(s["M0"] / s["M1"])
                assert l21 > -TOL and l10 > -TOL
                lam[(x["slot"], x["phase"], lev, 21)].append(N[lev] * max(l21, 0.0))
                lam[(x["slot"], x["phase"], lev, 10)].append(N[lev] * max(l10, 0.0))
    th = {}
    for lev in ("C2", "R1"):
        for k in range(len(B.NODES)):
            a0, a1 = lam.get((100 + 10 * k, "cal", lev, 21)), lam.get((100 + 10 * k + 1, "cal", lev, 21))
            if a0 and a1:
                th[(lev, k)] = (max(qh(a0, .95), qh(a1, .95)), qh(lam[(100 + 10 * k, "cal", lev, 10)], .95))
    ref = S_["ref"]

    def coords(slot):
        t = sc[(slot, "ver")][0]
        c = t.get("amp", 0.10) if t["kind"] == "M2tau" else 0.10
        tau_d = B.tau_true_of(t, ref)
        d = t["delta"] if t["kind"] == "M2" else float(B.E.delta_of(B.a1_for(c, ref), tau_d, ref))
        return c, d, tau_d / 365.25

    def fam(fid, lev, k, nulls, m2s):
        c21 = th[(lev, k)][0]
        nn, mm = [], []
        for s in nulls:
            v = np.asarray(lam[(s, "ver", lev, 21)])
            nn.append((f"slot{s}", len(v), int((v > c21).sum())))
        for s in m2s:
            v = np.asarray(lam[(s, "ver", lev, 21)])
            c, d, tau = coords(s)
            mm.append(dict(gen=f"nodo {k}", c=c, delta=d, tau=tau, n=len(v), k=int((v > c21).sum()), hole=len(v) == 0,
                           name=f"slot{s}"))
        return family(fid, nn, mm)
    C = B.CENTRAL
    out = [fam(f"B1|C2|nodo{C}|base", "C2", C, [0, 1], range(5, 21)), fam(f"B1|R1|nodo{C}|base", "R1", C, [0, 1], range(5, 9)),
           fam(f"B1|C2|nodo{C}|boot=blocks", "C2", C, [23], range(24, 28)),
           fam(f"B1|C2|nodo{C}|t_error=true", "C2", C, [28], range(29, 33))]
    for i, k in enumerate(B.CORNERS):
        out.append(fam(f"B1|C2|nodo{k}|angolo", "C2", k, [50 + 2 * i], [51 + 2 * i]))
    # design diagnostic, MWO C2, W = I (full series and cut ii)
    import eq8_a_bayes as A
    E = A.E
    lvb, Pb = S_["lv"]["C2"], S_["P"]["C2"]
    t2 = (Pb.T0.to_numpy() / E.T_SCALE) ** 2
    z = (Pb[f"R{E.W}"].to_numpy() / E.T_SCALE) ** 2
    jd = E.CR_EPOCH_JD + (lvb.rows.cr.to_numpy() + 0.5) * E.CR_SYNODIC
    m_cut = np.asarray(pd.to_datetime(jd - 2440587.5, unit="D") <= pd.Timestamp("2009-12-31 23:59:59.999999"))
    des = {}
    for nm, m in (("Mount Wilson C2 (B1) 1976-2012", np.ones(len(z), bool)), ("Mount Wilson C2 ≤ 2009, (ii) seconda", m_cut)):
        C_ = lvb.C[m]
        C_ = C_[:, np.abs(C_).sum(axis=0) > 0]
        X = np.column_stack([C_, t2[m]])
        Qx, _ = np.linalg.qr(X)
        r = z[m] - Qx @ (Qx.T @ z[m])
        g = np.column_stack([C_[:, j] for j in range(C_.shape[1]) if set(np.unique(C_[:, j])) <= {0.0, 1.0}])
        Qg, _ = np.linalg.qr(g)
        r0 = z[m] - Qg @ (Qg.T @ z[m])
        des[nm] = dict(n=int(m.sum()), Q=float(r @ r), Q0=float(r0 @ r0))
    return out, th, des


def main():
    fams = p10b() + atv() + al()
    fb, th, des = b1()
    fams += fb
    summ = json.load(open(OUT / "MDE_SUMMARY_P11A.json"))
    S = {f["id"]: f for f in summ["families"]}
    diffs = []
    for f in fams:
        s = S[f["id"]]
        lc = s["level_control"]
        mf = lc["max_fp"]
        if (f["m0"], f["m2"]) != (s["m0"], s["m2"]) or abs(f["alpha"] - s["alpha_sim"]) > 1e-15:
            diffs.append(f"{f['id']}: m0/m2/alpha {f['m0'], f['m2'], f['alpha']} vs {s['m0'], s['m2'], s['alpha_sim']}")
        if (f["worst"]["k"], f["worst"]["n"]) != (mf["k"], mf["n"]) or abs(f["worst"]["cp"] - mf["cp_upper_sim"]) > 1e-12 \
                or f["controlled"] != lc["controlled"]:
            diffs.append(f"{f['id']}: max FP {f['worst']} ctrl {f['controlled']} vs {mf} ctrl {lc['controlled']}")
        for (gen, c), cv in f["curves"].items():
            key = (f"{gen} " if gen else "") + f"c={c:g}"
            sc = s["curves"][key]
            mine = (cv["f80"][0], cv["f80"][1], cv["f50"][0], cv["f50"][1])
            theirs = tuple(None if sc[x] is None else (sc[x]["truth"].split(":")[0] if sc[x]["truth"].startswith("slot")
                                                         else sc[x]["truth"])
                           for x in ("MDE80_primo", "MDE80_stabile", "MDE50_primo", "MDE50_stabile"))
            if mine != theirs:
                diffs.append(f"{f['id']} {key}: MDE {mine} vs {theirs}")
        print(f"{f['id']}: m0={f['m0']} m2={f['m2']} maxFP={f['worst']['name']} {f['worst']['k']}/{f['worst']['n']} "
              f"CP={f['worst']['cp']:.4f} controlled={f['controlled']}")
    bl = json.load(open(OUT / "B1_LAMBDA_P11A.json"))["thresholds"]
    for (lev, k), (c21, c10) in th.items():
        t = bl[lev][str(k)]
        if abs(t["c21"] - c21) > 1e-12 or abs(t["c10"] - c10) > 1e-12:
            diffs.append(f"B1 threshold {lev} node {k}: {c21, c10} vs {t['c21'], t['c10']}")
    print("B1 C2 node 4 c21 =", th[("C2", 4)][0])
    d = pd.read_csv(OUT / "DESIGN_P11A.csv").set_index("design")
    for nm, v in des.items():
        r = d.loc[nm]
        if int(r.n) != v["n"] or abs(r.Q - v["Q"]) > 1e-9 * v["Q"] or abs(r.Q0 - v["Q0"]) > 1e-9 * v["Q0"]:
            diffs.append(f"design {nm}: {v} vs n={r.n} Q={r.Q} Q0={r.Q0}")
        print(f"DESIGN {nm}: n={v['n']} Q={v['Q']:.10g} Q0={v['Q0']:.10g} Q/Q0={v['Q'] / v['Q0']:.10f}")
    print("DIFFERENZE:", len(diffs))
    for x in diffs:
        print("  ", x)


if __name__ == "__main__":
    main()
