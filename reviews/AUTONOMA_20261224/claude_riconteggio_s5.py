#!/usr/bin/env python3
"""Independent recount of S5 (Claude, 25/12/2026): S5-SSN (MONTH_N, MONTH_S + secondaries/sensitivities + crossed truth)
and S5-Br (CR_N + secondaries/sensitivities).

Reads the replicate files and recomputes, without importing the S2/B1/S5 summary code, receipt fingerprints, completeness
and seed structure, the adequacy intervals and the precheck flags, the calibration thresholds, envelope, O1/O2/O3 verdicts,
form-2 specificity and fit access of the primary levels, the central-node table of the secondary levels and the crossed-truth
table (protocol § 3); compares everything with the SUMMARY_*.json files written by the run.
Rules re-implemented from docs/PROTOCOL_EQ8_S5_LONG_SMOOTHING.md (machine of S2 = B1 rev. 7 with deviation); the verdict
logic is that of reviews/AUTONOMA_20261221_SERA/claude_riconteggio_s2.py (recount of S2, CONFERMO of Codex), copied here.
"""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NULLS = 5
DELTAS = (0.05, 0.10, 0.20, 0.30)
CENTRAL = 4
TAU_GRID = (0, 25, 50, 75, 100, 150, 200, 300, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3000, 3650, 4400, 5500)
TIE = 1e-8
STATS = ("O1", "detect_general", "form2", "s0", "pred1", "eq19", "m1_over_m0")
BASE = {"slot", "phase", "seed", "node", "truth", "variant", "truth_predictors"}

RUNS = {
    "S5-SSN": dict(out=ROOT / "results/EQ8_SSN/S5_LONG", receipt="FREEZE_S5.json", rep="REPLICATES_S5.jsonl",
                   pre="PRECHECK_S5.json", seed=45_200_000, boot=45_299_000, primary=("MONTH_N", "MONTH_S"),
                   secondary=("MONTH", "CR_CELLS", "R1") + tuple(f"{n}_{h}" for n in ("SG13", "SG25", "SG49o2",
                                                                                       "SG49after", "SG7")
                                                                 for h in ("N", "S"))),
    "S5-Br": dict(out=ROOT / "results/EQ8_HMI/S5_BR_LONG", receipt="FREEZE_S5_BR.json", rep="REPLICATES_S5_BR.jsonl",
                  pre="PRECHECK_S5_BR.json", seed=45_100_000, boot=45_199_000, primary=("CR_N",),
                  secondary=("CR_CELLS", "R1", "SG27_N", "SG55o2_N", "SG7s_N")),
}
CROSS_SEED = 45_290_000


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


def recount(rows, level, primary):
    by = {}
    for r in rows:
        if level in r:
            by.setdefault((r["slot"], r["phase"]), []).append(r[level])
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
    # adequacy intervals (slot-1 verification, quantiles 2.5% lower / 97.5% higher)
    adeq = {}
    m1v = by.get((1, "ver"), [])
    for name, get in (("log_sd_cell", lambda x: math.log(x["adequacy"]["M1"]["sd_cell"])),
                      ("ar1_cell", lambda x: x["adequacy"]["M1"]["ar1_cell"]),
                      ("kurtosis_within", lambda x: x["extra"]["kurtosis_within"]),
                      ("ar2_cell", lambda x: x["extra"]["ar2_cell"])):
        v = np.array([get(x) for x in m1v if get(x) is not None], float)
        v = v[np.isfinite(v)]
        if len(v):
            adeq[name] = [ql(v, 0.025), qh(v, 0.975), int(len(v))]
    res = dict(thr=thr, lo=lo, hi=hi, scale=scale, table=table, adeq=adeq, centre=centre)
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


def same(a, b):
    a, b = list(a), list(b)
    return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))


def close(a, b, tol=1e-12):
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(a)), abs(float(b)))


def check_receipt(out, name):
    rec = json.loads((out / name).read_text())
    bad = [p for p, h in rec["sha256"].items()
           if hashlib.sha256((Path(p) if p.startswith("/") else ROOT / p).read_bytes()).hexdigest() != h]
    keys = sorted(out.glob("KEYS_S5*.csv"))
    kok = [hashlib.sha256(k.read_bytes()).hexdigest() == rec["keys_sha256"] for k in keys]
    print(f"  impronta delle chiavi {[k.name for k in keys]}: concorde {kok}")
    print(f"  impronte della ricevuta {name}: {len(rec['sha256'])} file, discordanti: {bad or 'nessuno'}; "
          f"approvazione presente: {bool(rec.get('approval'))}")
    return rec


def check_seeds(rows, base, boot, primary, secondary):
    levels_all = primary + secondary
    seeds = [r["seed"] for r in rows]
    print(f"  repliche: {len(rows)}, semi unici {len(set(seeds))}, intervallo {min(seeds)}–{max(seeds)} "
          f"(base {base}, sotto il seme del bootstrap {boot}: {max(seeds) < boot})")
    groups, problems = {}, []
    for r in rows:
        groups.setdefault((r["slot"], r["phase"]), []).append(r)
    idx_seen, ext = {}, []
    for (slot, phase), rs in sorted(groups.items()):
        off = sorted(r["seed"] - base for r in rs)
        i = {o // 400 for o in off}
        half = {(o % 400) >= 200 for o in off}
        rr = [o % 200 for o in off]
        if len(i) != 1 or half != {phase == "ver"} or rr != list(range(len(rr))):
            problems.append(f"slot {slot} {phase}: struttura dei semi")
        else:
            idx_seen.setdefault(i.pop(), []).append((slot, phase))
        if len({json.dumps(r["truth"], sort_keys=True) for r in rs}) != 1 or len({json.dumps(r["variant"], sort_keys=True) for r in rs}) != 1 \
                or len({r["node"] for r in rs}) != 1:
            problems.append(f"slot {slot} {phase}: verità/variante/nodo non costanti")
        # secondaries and sensitivities ride on a prefix of the replicates of a group (protocol § 2: slots 0-8 of the
        # verification and the central-node calibration, 99-100 replicates); every other row carries the primaries only
        lv = Counter(tuple(sorted(set(r) - BASE)) for r in rs)
        full = [(r["seed"] - base) % 200 for r in rs if len(set(r) - BASE) > len(primary)]
        if len(lv) > 2 or (len(lv) == 2 and sorted(full) != list(range(len(full)))):
            problems.append(f"slot {slot} {phase}: livelli non costanti {dict(lv)}")
        if full:
            ext.append((slot, phase, len(full), len(rs)))
    dup = {k: v for k, v in idx_seen.items() if len(v) > 1}
    if dup:
        problems.append(f"indici di slot condivisi: {dup}")
    nlev = Counter(len(set(r) - BASE) for r in rows)
    print(f"  gruppi (slot, fase): {len(groups)}; righe per numero di livelli: {dict(nlev)}; "
          f"problemi: {problems or 'nessuno'}")
    print(f"  gruppi con secondari e sensibilità (prefisso delle repliche): {len(ext)}, "
          f"{sorted({(p, n, m) for _, p, n, m in ext})} (fase, con secondari, totale); slot {sorted({s for s, *_ in ext})}")
    unknown = {k for r in rows for k in set(r) - BASE} - set(levels_all)
    if unknown:
        print(f"  ATTENZIONE livelli inattesi: {unknown}")
    return groups


def compare(r, s, primary):
    mism = []
    for k, t in r["thr"].items():
        st = s["thresholds"][str(k)]
        for name in STATS + ("tau",):
            if not close(t[name], st[name]):
                mism.append(f"thr[{k}].{name}")
        for m in DELTAS:
            if not close(t["margin"][m], st["margin"][str(m)]):
                mism.append(f"thr[{k}].margin {m}")
        if not same(r["centre"][k], s["node_centres"][str(k)]):
            mism.append(f"centre[{k}]")
    for a, b, nm in ((r["lo"], s["envelope"]["lo"], "lo"), (r["hi"], s["envelope"]["hi"], "hi"),
                     (r["scale"], s["scale"], "scale")):
        if not same(a, b):
            mism.append(nm)
    for name, v in r["adeq"].items():
        sv = s["adequacy_intervals"].get(name)
        if sv is None or not same(v, sv):
            mism.append(f"adequacy_intervals.{name}")
    if set(r["table"]) != {int(k) for k in s["table"]}:
        mism.append("insieme degli slot")
    for slot, row in r["table"].items():
        sr = s["table"][str(slot)]
        if row["n"] != sr["n"] or not close(row["inside"], sr["inside"]):
            mism.append(f"table[{slot}].n/inside")
        for key in ("O1", "published", "form2"):
            if not same(row[key], sr[key]):
                mism.append(f"table[{slot}].{key}")
        for m in DELTAS:
            if not same(row[m], sr[f"excl_{m}"]):
                mism.append(f"table[{slot}].excl_{m}")
        if ("cov" in row) != ("coverage_among_published" in sr):
            mism.append(f"table[{slot}].coverage")
        elif "cov" in row and not same(row["cov"], sr["coverage_among_published"]):
            mism.append(f"table[{slot}].coverage values")
    if primary:
        if r["O1_pass"] != s["O1"]["pass"] or r["O2_pass"] != s["O2"]["pass_"]:
            mism.append("O1/O2")
        for j, m in enumerate(DELTAS):
            if r["O2"][m] != s["O2"]["margins"][str(m)]["declarable"]:
                mism.append(f"O2 {m}")
        so3 = list(s["O3"].values())             # labelled scenarios in slot order 5-8, 9-20
        if len(so3) != len(r["O3"]) or any(r["O3"][k] != v["pass_"] or not same(r["table"][k]["published"], v["published"])
                                           for k, v in zip(r["O3"], so3)):
            mism.append("O3")
        if not same(r["form2_spec"], s["form2_specificity"]["under_M4_rise"]):
            mism.append("form2_spec")
        if r["access_synthetic"] != s["fit_access_synthetic"]:
            mism.append("access_synthetic")
        if bool(r["access_synthetic"] and s["precheck_calibrated"] is True) != s["fit_access"]:
            mism.append("fit_access")
        if set(r["table"]) != set(range(33)) | set(range(50, 58)):
            mism.append("slot attesi dei primari")
    return mism


def report_primary(name, level, r, s, pre):
    p = pre["levels"][level]
    flags = []
    for st, v in p["adequacy"].items():
        a, b = v["interval"]
        ok = a <= v["value"] <= b
        flags.append(ok == v["inside"] and [a, b] == r["adeq"][st][:2])
    cal = bool(all(v["inside"] for v in p["adequacy"].values()))
    acc = bool(r["access_synthetic"] and cal)
    print(f"  precheck: calibrato {p['calibrated']} (ricalcolato dai flag {cal}; intervalli e flag coerenti: {all(flags)}, "
          f"{p['verification_replicates']} repliche)")
    print(f"  falsi positivi O1 (Wilson sup.) nulli {np.round(r['fp'], 3).tolist()}, angoli {np.round(r['cfp'], 3).tolist()}")
    print("  potenza O1: " + ", ".join(f"δ={d}: {v[0]:.3f} [{v[1]:.3f}; {v[2]:.3f}]" for d, v in r["power"].items()))
    o2d = {m: (round(r["table"][1][m][0], 3), round(r["table"][5 + j][m][2], 3)) for j, m in enumerate(DELTAS)}
    print(f"  O2 (esclusione sotto M1 centrale, sup. falsa esclusione sotto M2 δ): {o2d}")
    print(f"  O1 {r['O1_pass']} (riepilogo {s['O1']['pass']}); O2 {r['O2_pass']} (riepilogo {s['O2']['pass_']}); "
          f"O3 superati {[k for k, v in r['O3'].items() if v]}")
    print(f"  specificità forma 2 sotto M4 {np.round(r['form2_spec'], 3).tolist()}; accesso sintetico "
          f"{r['access_synthetic']} (riepilogo {s['fit_access_synthetic']}); accesso effettivo {acc} "
          f"(riepilogo {s['fit_access']})")
    best = max(r["table"][5 + j]["published"][0] for j in range(4))
    print(f"  massima frazione «pubblicato» negli scenari δ: {best:.3f}; inside al nullo M1: {r['table'][1]['inside']:.3f}")


def cross(run, central_thr):
    out = run["out"]
    rows = [json.loads(l) for l in (out / "REPLICATES_S5_CROSS.jsonl").read_text().splitlines()]
    main = [json.loads(l) for l in (out / run["rep"]).read_text().splitlines()]
    main = [r for r in main if r["phase"] == "ver" and r["slot"] <= 8 and r["node"] == CENTRAL]
    seeds = sorted(r["seed"] for r in rows)
    want = sorted(CROSS_SEED + 100 * j + q for j in range(9) for q in range(100))
    truth_main = {r["slot"]: r["truth"] for r in main}
    bad = [r["seed"] for r in rows if r["slot"] != 300 + (r["seed"] - CROSS_SEED) // 100 or r["phase"] != "ver"
           or r["node"] != CENTRAL or r["variant"] != {} or r.get("truth_predictors") != "SG7"
           or r["truth"] != truth_main[r["slot"] - 300] or set(r) - BASE != set(run["primary"] + run["secondary"])]
    print(f"  incrociate: {len(rows)} righe, semi attesi esatti {seeds == want}, righe incoerenti {len(bad)}")
    summ = json.loads((out / "SUMMARY_S5_CROSS.json").read_text())
    mism, table = [], {}
    for level in run["primary"] + run["secondary"]:
        thr = central_thr[level]
        table[level] = {}
        for j in range(9):
            for tp, xs in (("SG49", [r[level] for r in main if r["slot"] == j and level in r]),
                           ("SG7", [r[level] for r in rows if r["slot"] == 300 + j])):
                k = sum(bool(x["O1"] > thr) for x in xs)
                w = wilson(k, len(xs))
                table[level][(j, tp)] = (k, len(xs), w)
                sr = summ[level][f"{j}_{tp}"]
                if sr["O1"] != k or sr["n"] != len(xs) or not all(close(a, b) for a, b in zip([w[0]] + w[1:], [sr["rate"]] + sr["wilson"])):
                    mism.append(f"{level} {j}_{tp}")
    print(f"  tabella della verità incrociata: discordanze col riepilogo {mism or 'nessuna'}")
    for level in run["primary"] + ("MONTH", "SG7_N", "SG7_S"):
        t = table[level]
        fp = {tp: max(t[(j, tp)][2][2] for j in range(5)) for tp in ("SG49", "SG7")}
        pw = {tp: [f"{t[(j, tp)][2][0]:.2f}" for j in range(5, 9)] for tp in ("SG49", "SG7")}
        print(f"    {level}: max Wilson sup. FP nulli SG49 {fp['SG49']:.3f} / SG7 {fp['SG7']:.3f}; potenza δ=5,10,20,30%: "
              f"SG49 {pw['SG49']} (n={t[(5, 'SG49')][1]}), SG7 {pw['SG7']} (n={t[(5, 'SG7')][1]})")


def main():
    for name, run in RUNS.items():
        out = run["out"]
        print(f"\n===== {name} ({out.relative_to(ROOT)})")
        check_receipt(out, run["receipt"])
        rows = [json.loads(l) for l in (out / run["rep"]).read_text().splitlines()]
        check_seeds(rows, run["seed"], run["boot"], run["primary"], run["secondary"])
        print(f"  file di fit presenti: {sorted(p.name for p in out.iterdir() if 'FIT' in p.name.upper()) or 'nessuno'}")
        pre = json.loads((out / run["pre"]).read_text())
        central = {}
        for level in run["primary"] + run["secondary"]:
            primary = level in run["primary"]
            s = json.loads((out / f"SUMMARY_S2_{level}.json").read_text())
            r = recount(rows, level, primary)
            central[level] = r["thr"][CENTRAL]["O1"]
            mism = compare(r, s, primary)
            print(f"\n {level}: slot di verifica {len(r['table'])}, discordanze col riepilogo: {mism or 'nessuna'}")
            if primary:
                report_primary(name, level, r, s, pre)
            else:
                t = r["table"]
                print(f"  nodo centrale: soglia O1 {central[level]:.6g}; nulli M0..M5κ8 O1 "
                      f"{[round(t[i]['O1'][0], 3) for i in range(5)]}; δ=5,10,20,30%: "
                      f"{[round(t[i]['O1'][0], 3) for i in range(5, 9)]} (n={t[7]['n']}); inside M1 {t[1]['inside']:.2f}")
        if name == "S5-SSN":
            cross(run, central)


if __name__ == "__main__":
    main()
