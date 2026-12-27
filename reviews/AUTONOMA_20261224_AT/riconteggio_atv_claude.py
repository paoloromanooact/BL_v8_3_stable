"""Independent recount by Claude of the A-T-V run (docs/PROTOCOL_EQ8_ATV.md, section 2).

Reads only results/EQ8_ATV/ (REPLICATES_ATV.jsonl, CALIBRATION_ATV.json, SUMMARY_ATV.json, RUN_RECEIPT_ATV.json) and
results/EQ8_AT/SUMMARY_AT.json; does not import scripts/eq8_atv_lik.py. For each proxy (01b, 09) and level (C2, R1) it
recomputes from the replicate rows: seeds and completeness; thresholds c21, c10, c_up(delta0), c_tau(tau_j) (per-truth 95 %
quantiles, method "higher", calibration replicates); verification counts; flags (calibration, power, O2 with the cascade,
O2 power under M1); O3 by inversion (joint detection + identification, coverage) and node verification; the observed
readings, the O2 limit, the inversion set and the BIC differences. Compares with the run's files and writes
RICONTEGGIO_ATV_CLAUDE.json.
"""
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path("/home/gianluca/BL_v8_3_stable")
OUT = ROOT / "results/EQ8_ATV"
HERE = ROOT / "reviews/AUTONOMA_20261224_AT"
B = 45_900_000
FP = 62
CN = (0.05, 0.10, 0.25, 0.45)
D0 = (0.10, 0.20, 0.30, 0.50)
PROX = ("01b", "09")
LEV = ("C2", "R1")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def lo(k):
    return wilson(k, 1000)[0]


def q95(v):
    return float(np.quantile(np.asarray(v, float), 0.95, method="higher"))


def close(a, b, tol=1e-12):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def cascade(lup, cup):
    rej = [lup[j] > cup[j] for j in range(4)]
    return [all(rej[j:]) for j in range(4)]


def main():
    mism = []
    rec = json.loads((OUT / "RUN_RECEIPT_ATV.json").read_text())
    checks = {f"sha {n}": sha(OUT / n) == h for n, h in rec["products"].items()}
    checks["sha FREEZE_ATV.json"] = sha(OUT / "FREEZE_ATV.json") == rec["freeze_receipt_sha256"]
    for f, h in rec["comparison_files"].items():
        checks[f"sha {f}"] = sha(ROOT / f) == h
    cal = json.loads((OUT / "CALIBRATION_ATV.json").read_text())
    summ = json.loads((OUT / "SUMMARY_ATV.json").read_text())
    checks["calibration sha in summary"] = summ["calibration_sha256"] == rec["products"]["CALIBRATION_ATV.json"]
    R = defaultdict(list)
    seeds, nrows = set(), 0
    with open(OUT / "REPLICATES_ATV.jsonl") as f:
        for line in f:
            x = json.loads(line)
            nrows += 1
            seeds.add(x["seed"])
            p = PROX.index(x["proxy"])
            if x["seed"] != B + 150_000 * p + 2000 * x["t"] + 1000 * x["k"] + x["r"]:
                mism.append(f"seed {x['proxy']} {x['t']} {x['k']} {x['r']}")
            R[(x["proxy"], x["t"], x["k"])].append(x)
    checks["rows 244000"] = nrows == 244_000
    checks["seeds distinct"] = len(seeds) == nrows
    report = {}
    for px in PROX:
        cp = cal[px]
        tnames = list(cp["levels"]["C2"]["truths"].keys())
        T = len(tnames)
        info = cp["levels"]["C2"]["truths"]
        for t in range(T):
            for k in (0, 1):
                rs = R[(px, t, k)]
                if len(rs) != 1000 or sorted(x["r"] for x in rs) != list(range(1000)):
                    mism.append(f"completeness {px} {tnames[t]} k{k}: {len(rs)}")
        tid = {n: i for i, n in enumerate(tnames)}
        nulls21 = [tid["M0"]] + [tid[f"M1_c{c:g}"] for c in CN] + [tid["M0_fam"], tid["M1_c0.1_fam"]]
        nulls10 = [tid["M0"], tid["M0_fam"]]
        t20 = cp["tau20_yr"]
        t30 = cp["tau30_yr"]
        nodes = summ["observed"][px]["C2"]["tau_inversion"]["set_years"]
        S20 = [t for t in range(T) if info[tnames[t]]["kind"] == "M2" and close(info[tnames[t]]["c"], 0.10)
               and close(info[tnames[t]]["tau"], t20, 1e-9)][0]
        S30 = [t for t in range(T) if info[tnames[t]]["kind"] == "M2" and close(info[tnames[t]]["c"], 0.10)
               and close(info[tnames[t]]["tau"], t30, 1e-9)][0]
        S1 = tid["M2_c0.1_t1"]
        M1_10 = tid["M1_c0.1"]
        up_truths = [[t for t in range(T) if info[tnames[t]]["kind"] == "M2" and info[tnames[t]]["delta"] >= d0 - 1e-12]
                     for d0 in D0]
        tau_truths = [nulls21] + [[t for t in range(T) if info[tnames[t]]["kind"] == "M2"
                                   and close(info[tnames[t]]["tau"], nodes[j], 1e-9)
                                   and any(close(info[tnames[t]]["c"], c) for c in CN)] for j in range(1, 11)]
        report[px] = {}
        for lv in LEV:
            L = cp["levels"][lv]

            def col(t, k, key, j=None):
                return [(x[lv][key] if j is None else x[lv][key][j]) for x in R[(px, t, k)]]
            th = dict(c21=max(q95(col(t, 0, "lam21")) for t in nulls21),
                      c10=max(q95(col(t, 0, "lam10")) for t in nulls10),
                      cup=[max(q95(col(t, 0, "lup", j)) for t in up_truths[j]) for j in range(4)])
            th["ctau"] = [th["c21"]] + [max(q95(col(t, 0, "ltau", j)) for t in tau_truths[j]) for j in range(1, 11)]
            for key in ("c21", "c10"):
                if not close(th[key], L["thresholds"][key]):
                    mism.append(f"{px} {lv} threshold {key}: {L['thresholds'][key]} vs {th[key]}")
            for key in ("cup", "ctau"):
                for j, (a, b) in enumerate(zip(L["thresholds"][key], th[key])):
                    if not close(a, b):
                        mism.append(f"{px} {lv} threshold {key}[{j}]: {a} vs {b}")
            ver = {}
            for t in range(T):
                rs = [x[lv] for x in R[(px, t, 1)]]
                c = dict(lam21=sum(x["lam21"] > th["c21"] for x in rs), lam10=sum(x["lam10"] > th["c10"] for x in rs),
                         o2=[sum(cascade(x["lup"], th["cup"])[j] for x in rs) for j in range(4)],
                         tex=[sum((x["lam21"] if j == 0 else x["ltau"][j]) > th["ctau"][j] for x in rs) for j in range(11)])
                ver[t] = c
                rt = L["truths"][tnames[t]]
                for key in ("lam21", "lam10"):
                    if rt[f"{key}_reject"]["k"] != c[key]:
                        mism.append(f"{px} {lv} {tnames[t]} {key}: {rt[key + '_reject']['k']} vs {c[key]}")
                for j in range(4):
                    if rt["o2_reject"][j]["k"] != c["o2"][j]:
                        mism.append(f"{px} {lv} {tnames[t]} o2[{j}]: {rt['o2_reject'][j]['k']} vs {c['o2'][j]}")
                for j in range(11):
                    if rt["tau_excluded"][j]["k"] != c["tex"][j]:
                        mism.append(f"{px} {lv} {tnames[t]} tex[{j}]: {rt['tau_excluded'][j]['k']} vs {c['tex'][j]}")
            fl = dict(
                lam21_cal=all(ver[t]["lam21"] <= FP for t in nulls21),
                lam21_power=lo(ver[S20]["lam21"]) >= 0.80,
                lam10_cal=all(ver[t]["lam10"] <= FP for t in nulls10),
                lam10_power=lo(ver[M1_10]["lam10"]) >= 0.80,
                o2_delta0_calibrated=[all(ver[t]["o2"][j] <= FP for t in up_truths[j]) for j in range(4)],
                o2_power_m1=lo(ver[M1_10]["o2"][1]) >= 0.80)
            fl["o2_passed"] = all(fl["o2_delta0_calibrated"]) and fl["o2_power_m1"]
            for key, v in fl.items():
                if L["flags"][key] != v:
                    mism.append(f"{px} {lv} flag {key}: {L['flags'][key]} vs {v}")

            # O3 by inversion
            def iset(x):
                return [j for j in range(11) if (x["lam21"] if j == 0 else x["ltau"][j]) <= th["ctau"][j]]

            def ident(x):
                if not x["lam21"] > th["c21"]:
                    return False
                s = iset(x)
                if not s or s != list(range(s[0], s[-1] + 1)):
                    return False
                return 0.5 <= nodes[s[0]] and nodes[s[-1]] <= 5.0 and x["ab_touches"] is False
            o3 = {}
            for s, tv in ((S20, t20), (S30, t30), (S1, 1.0)):
                jt = [j for j in range(11) if close(nodes[j], tv, 1e-9)][0]
                rs = [x[lv] for x in R[(px, s, 1)]]
                if any("ab_touches" not in x for x in rs):
                    mism.append(f"{px} {lv} {tnames[s]}: profile missing")
                ji = [x for x in rs if ident(x)]
                cov = sum(jt in iset(x) for x in ji)
                covb = sum(jt in iset(x) for x in rs)
                o3[tnames[s]] = dict(joint=len(ji), coverage=cov, coverage_before=covb, power_lam21=ver[s]["lam21"])
                ref = L["o3_inversion"]["scenarios"][tnames[s]]
                if (ref["joint"], ref["coverage_identified"], ref["coverage_before_selection"]) != (len(ji), cov, covb):
                    mism.append(f"{px} {lv} O3 {tnames[s]}: {ref['joint']}/{ref['coverage_identified']}/"
                                f"{ref['coverage_before_selection']} vs {len(ji)}/{cov}/{covb}")
            o3_passed = all(lo(v["joint"]) >= 0.80 for v in o3.values())
            ncal = [all(ver[t]["tex"][j] <= FP for t in tau_truths[j]) for j in range(11)]
            for j in range(11):
                if L["o3_inversion"]["nodes"][j]["calibrated"] != ncal[j]:
                    mism.append(f"{px} {lv} node {j}: {L['o3_inversion']['nodes'][j]['calibrated']} vs {ncal[j]}")
            if lv == "C2" and summ["o3_passed"][px]["C2"] != o3_passed:
                mism.append(f"{px} O3 passed")

            # observed
            ob = summ["observed"][px][lv]
            L21, L10 = ob["lambda21"], ob["lambda10"]
            r21 = ("non calibrato" if not fl["lam21_cal"] else
                   ("forma 2 preferita" if L21 > th["c21"] else
                    "nessun rifiuto" + ("; al livello rilevabile" if fl["lam21_power"] else "; non decidibile per potenza")))
            r10 = ("non calibrato" if not fl["lam10_cal"] else
                   ("forma 1 preferita a M0" if L10 > th["c10"] else
                    "nessun rifiuto" + ("; al livello rilevabile" if fl["lam10_power"] else "; non decidibile per potenza")))
            for key, txt in (("lambda21", r21), ("lambda10", r10)):
                a = ob["readings"][key]
                if not all(part.strip() in a for part in txt.split(";")):
                    mism.append(f"{px} {lv} reading {key}: '{a}' vs '{txt}'")
            orj = cascade(ob["lambda_up"], th["cup"])
            if orj != ob["O2"]["rejected"]:
                mism.append(f"{px} {lv} O2 rejected: {ob['O2']['rejected']} vs {orj}")
            dup = None
            rj = [j for j in range(4) if orj[j]]
            if rj and all(fl["o2_delta0_calibrated"][j] for j in range(rj[0], 4)):
                dup = D0[rj[0]]
            if dup != ob["O2"]["delta_up"]:
                mism.append(f"{px} {lv} delta_up: {ob['O2']['delta_up']} vs {dup}")
            so = [j for j in range(11) if (L21 if j == 0 else ob["lambda_tau"][j]) <= th["ctau"][j]]
            if so != ob["tau_inversion"]["set"]:
                mism.append(f"{px} {lv} inversion set: {ob['tau_inversion']['set']} vs {so}")
            nCR = ob["BIC"]["n_CR"]
            d10, d21 = -L10 + math.log(nCR), -L21 + math.log(nCR)
            if not (close(d10, ob["BIC"]["dBIC_M1_M0"], 1e-9) and close(d21, ob["BIC"]["dBIC_M2_M1"], 1e-9)):
                mism.append(f"{px} {lv} BIC")
            report[px][lv] = dict(
                thresholds=th, flags=fl, readings=dict(lambda21=r21, lambda10=r10), O2_rejected=orj, delta_up=dup,
                o3=o3, o3_passed=o3_passed, nodes_calibrated=ncal, inversion_set=so, ab_touches=ob["ab_touches"],
                Lambda21=L21, Lambda10=L10, Lambda_up=ob["lambda_up"], dBIC_M1_M0=d10, dBIC_M2_M1=d21, n_CR=nCR,
                null_lam21=[ver[t]["lam21"] for t in nulls21], null_lam10=[ver[t]["lam10"] for t in nulls10],
                power_lam10_M1=ver[M1_10]["lam10"], o2_power_M1=ver[M1_10]["o2"][1],
                o2_max_false=[max(ver[t]["o2"][j] for t in up_truths[j]) for j in range(4)])
    out = dict(checks=checks, all_checks_ok=all(checks.values()), mismatches=mism, n_mismatches=len(mism), report=report)
    (HERE / "RICONTEGGIO_ATV_CLAUDE.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(dict(checks=checks, n_mismatches=len(mism), mismatches=mism[:40]), indent=1, ensure_ascii=False))
    for px in PROX:
        for lv in LEV:
            r = report[px][lv]
            print(px, lv, r["readings"], "O2", r["O2_rejected"], r["delta_up"], r["flags"]["o2_delta0_calibrated"],
                  "pM1", r["o2_power_M1"], "maxfalse", r["o2_max_false"], "nullL21", r["null_lam21"], "nullL10",
                  r["null_lam10"], "powL10", r["power_lam10_M1"], "O3", r["o3"], "set", r["inversion_set"])


if __name__ == "__main__":
    main()
