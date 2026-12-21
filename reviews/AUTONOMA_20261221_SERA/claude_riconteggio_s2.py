#!/usr/bin/env python3
"""Independent recount of the S2 long run (Claude, 21/12/2026 evening).

Reads REPLICATES_S2.jsonl and recomputes, without importing the S2/B1 summary code, the calibration thresholds, the
envelope, the O1/O2/O3 verdicts, form-2 specificity and fit access for MONTH_N and MONTH_S, plus the central-node
thresholds and verification table of the secondary levels; compares everything with SUMMARY_S2_<level>.json.
Rules re-implemented from the frozen protocol (docs/PROTOCOL_EQ8_S2_SSN_FORMS.md, rules of B1 rev. 7 with deviation).
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/EQ8_SSN/S2_FORMS"
NULLS = 5
DELTAS = (0.05, 0.10, 0.20, 0.30)
TAUS_YR = (0.25, 0.5, 1, 2, 3, 5)
CORNERS = (0, 2, 6, 8)
CENTRAL = 4
TAU_GRID = (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000, 3650, 4400, 5500)
TIE = 1e-8
STATS = ("O1", "detect_general", "form2", "s0", "pred1", "eq19", "m1_over_m0")


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [p, c - h, c + h]


def qh(v, q):
    v = np.sort(np.asarray(v, float))
    return float(v[int(math.ceil(q * (len(v) - 1)))])          # numpy "higher"


def ql(v, q):
    v = np.sort(np.asarray(v, float))
    return float(v[int(math.floor(q * (len(v) - 1)))])         # numpy "lower"


def zstat(x):
    ar = x["adequacy"]["M1"]["ar1_cell"]
    return np.array([math.log(x["adequacy"]["M1"]["sd_cell"]), np.nan if ar is None else ar])


def segments(prof, t):
    segs, cur = [], None
    for i, ok in enumerate(np.asarray(prof) <= t):
        if ok:
            cur = [i, i] if cur is None else [cur[0], i]
        elif cur is not None:
            segs.append(cur)
            cur = None
    if cur is not None:
        segs.append(cur)
    return segs


def recount(rows, level):
    by = {}
    for r in rows:
        if level in r:
            by.setdefault((r["slot"], r["phase"]), []).append(r[level])
    primary = level in ("MONTH_N", "MONTH_S")
    nodes = range(9) if primary else (CENTRAL,)
    thr, centre, m1cal = {}, {}, {}
    for k in nodes:
        nul = [by[(100 + 10 * k + j, "cal")] for j in range(NULLS)]
        thr[k] = {s: max(TIE, max(qh([x[s] for x in xs], 0.95) for xs in nul)) for s in STATS}
        thr[k]["margin"] = {m: qh([x["margins"][str(m)] for x in by[(100 + 10 * k + 5 + j, "cal")]], 0.99)
                            for j, m in enumerate(DELTAS)}
        dyn = [x["tau_true_profile"] for j in range(4) for x in by[(100 + 10 * k + 5 + j, "cal")]]
        thr[k]["tau"] = qh(dyn, 0.95)
        m1cal[k] = np.array([zstat(x) for x in nul[1]])
        centre[k] = np.nanmedian(m1cal[k], axis=0)
    scale = np.nanstd(m1cal[CENTRAL], axis=0, ddof=1)
    lo = np.array([min(ql(a[:, i][np.isfinite(a[:, i])], 0.025) for a in m1cal.values()) for i in range(2)])
    hi = np.array([max(qh(a[:, i][np.isfinite(a[:, i])], 0.975) for a in m1cal.values()) for i in range(2)])

    def verdict(x):
        z = zstat(x)
        inside = bool(np.all(np.isfinite(z)) and np.all(z >= lo) and np.all(z <= hi))
        k = min(centre, key=lambda c: np.nansum(((z - centre[c]) / scale) ** 2))
        t = thr[k]
        segs = segments(x["tau_profile"], t["tau"])
        n = len(x["tau_profile"])
        idf = bool(x["tau_defined"] and segs and all(s[0] > 0 and s[1] < n - 1 for s in segs))
        prec = bool(idf and TAU_GRID[segs[-1][1]] / max(TAU_GRID[segs[0][0]], 1) <= 3.0)
        o1 = x["O1"] > t["O1"]
        v = dict(O1=o1, published=bool(o1 and idf and prec and inside),
                 form2=bool(o1 and x["form2"] > t["form2"] and x["s0"] > t["s0"] and idf), inside=inside)
        if "tau_true_profile" in x:
            v["covered"] = bool(x["tau_true_profile"] <= t["tau"])
        for m in DELTAS:
            v[m] = bool(inside and x["margins"][str(m)] > t["margin"][m] and x["delta"] < m)
        return v

    table = {}
    for (slot, phase), xs in by.items():
        if phase != "ver":
            continue
        vs = [verdict(x) for x in xs]
        n = len(vs)
        row = dict(n=n, inside=sum(v["inside"] for v in vs) / n)
        for key in ("O1", "published", "form2"):
            row[key] = wilson(sum(v[key] for v in vs), n)
        for m in DELTAS:
            row[m] = wilson(sum(v[m] for v in vs), n)
        pub = [v for v in vs if v["published"]]
        if pub and "covered" in pub[0]:
            row["cov"] = wilson(sum(v["covered"] for v in pub), len(pub)) + [len(pub)]
        table[slot] = row
    res = dict(thr=thr, lo=lo, hi=hi, scale=scale, table=table)
    if not primary:
        return res
    fp = [table[i]["O1"][2] for i in range(NULLS)]
    cfp = [table[50 + 2 * c]["O1"][2] for c in range(4)]
    res["O1_pass"] = bool(all(u <= 0.10 for u in fp) and all(u <= 0.10 for u in cfp) and table[7]["O1"][1] >= 0.80)
    res["fp"], res["cfp"] = fp, cfp
    res["power"] = {d: table[5 + j]["O1"] for j, d in enumerate(DELTAS)}
    pairs = [("central", 1, 5), ("boot", 23, 24), ("t_error", 28, 29)]
    res["O2"] = {}
    for j, m in enumerate(DELTAS):
        res["O2"][m] = all(table[s0 + j][m][2] <= 0.05 and table[s1][m][0] >= 0.80 for _, s1, s0 in pairs)
    res["O2_pass"] = any(res["O2"].values())
    tau_slots = list(range(5, 9)) + list(range(9, 21))
    res["O3"] = {s: bool(table[s]["published"][1] >= 0.80 and "cov" in table[s] and table[s]["cov"][0] >= 0.90)
                 for s in tau_slots}
    res["form2_spec"] = table[21]["form2"]
    res["access_synthetic"] = res["O1_pass"] or res["O2_pass"]
    return res


def close(a, b, tol=1e-12):
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(a)), abs(float(b)))


def main():
    rec = json.loads((OUT / "FREEZE_S2.json").read_text())
    bad = [p for p, h in rec["sha256"].items()
           if hashlib.sha256((Path(p) if p.startswith("/") else ROOT / p).read_bytes()).hexdigest() != h]
    print(f"impronte della ricevuta: {len(rec['sha256'])} file, discordanti: {bad}")
    rows = [json.loads(l) for l in (OUT / "REPLICATES_S2.jsonl").read_text().splitlines()]
    seeds = [r["seed"] for r in rows]
    print(f"repliche: {len(rows)}, semi unici {len(set(seeds))}, intervallo {min(seeds)}–{max(seeds)}")
    pre = json.loads((OUT / "PRECHECK_S2.json").read_text())
    for level in ("MONTH_N", "MONTH_S", "MONTH", "CR_CELLS", "R1"):
        s = json.loads((OUT / f"SUMMARY_S2_{level}.json").read_text())
        r = recount(rows, level)
        mism = []
        for k, t in r["thr"].items():
            st = s["thresholds"][str(k)]
            for name in STATS + ("tau",):
                if not close(t[name], st[name]):
                    mism.append(f"thr[{k}].{name}")
            for m in DELTAS:
                if not close(t["margin"][m], st["margin"][str(m)]):
                    mism.append(f"thr[{k}].margin {m}")
        for a, b, nm in ((r["lo"], s["envelope"]["lo"], "lo"), (r["hi"], s["envelope"]["hi"], "hi"), (r["scale"], s["scale"], "scale")):
            if not all(close(x, y) for x, y in zip(a, b)):
                mism.append(nm)
        for slot, row in r["table"].items():
            sr = s["table"][str(slot)]
            if row["n"] != sr["n"] or not close(row["inside"], sr["inside"]):
                mism.append(f"table[{slot}].n/inside")
            for key in ("O1", "published", "form2"):
                if not all(close(x, y) for x, y in zip(row[key], sr[key])):
                    mism.append(f"table[{slot}].{key}")
            for m in DELTAS:
                if not all(close(x, y) for x, y in zip(row[m], sr[f"excl_{m}"])):
                    mism.append(f"table[{slot}].excl_{m}")
            if ("cov" in row) != ("coverage_among_published" in sr):
                mism.append(f"table[{slot}].coverage")
        print(f"\n{level}: celle di verifica {len(r['table'])}, discordanze col riepilogo: {mism or 'nessuna'}")
        if level in ("MONTH_N", "MONTH_S"):
            cal = pre["levels"][level]["calibrated"]
            acc = bool(r["access_synthetic"] and cal is True)
            print(f"  precheck calibrato {cal}; falsi positivi O1 (Wilson sup.) nulli {np.round(r['fp'], 3).tolist()}, "
                  f"angoli {np.round(r['cfp'], 3).tolist()}")
            print("  potenza O1: " + ", ".join(f"δ={d}: {v[0]:.3f} [{v[1]:.3f}; {v[2]:.3f}]" for d, v in r["power"].items()))
            print(f"  O1 {r['O1_pass']} (riepilogo {s['O1']['pass']}); O2 per margine {r['O2']} → {r['O2_pass']} "
                  f"(riepilogo {s['O2']['pass_']}); O3 superati {[k for k, v in r['O3'].items() if v]} "
                  f"(riepilogo {[k for k, v in s['O3'].items() if v['pass_']]})")
            print(f"  specificità forma 2 sotto M4 {np.round(r['form2_spec'], 3).tolist()}; accesso sintetico "
                  f"{r['access_synthetic']} (riepilogo {s['fit_access_synthetic']}); accesso effettivo {acc} "
                  f"(riepilogo {s['fit_access']})")
            best = max(r["table"][5 + j]["published"][0] for j in range(4))
            print(f"  massima frazione «pubblicato» negli scenari δ: {best:.3f}")
        else:
            t0 = r["table"][0]
            print(f"  nodo centrale: soglia O1 {r['thr'][CENTRAL]['O1']:.6g}; nullo M0: O1 {t0['O1'][0]:.3f}, inside {t0['inside']:.2f}; "
                  f"δ=20%: O1 {r['table'][7]['O1'][0]:.3f}")


if __name__ == "__main__":
    main()
