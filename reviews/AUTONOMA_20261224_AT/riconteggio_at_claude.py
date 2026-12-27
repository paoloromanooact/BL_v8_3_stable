"""Independent recount by Claude of the A-T run (docs/PROTOCOL_EQ8_AT.md, sections 4-6).

Reads only results/EQ8_AT/REPLICATES_AT.jsonl, CALIBRATION_AT_<proxy>.json, SUMMARY_AT.json and RUN_RECEIPT_AT.json; does
not import scripts/eq8_at_bayes.py nor its summary functions. Recomputes from the replicate rows: false favours and
discrimination of log10 BF21 / BF10 per level and truth, the reading rules of section 4 applied to the observed primary
Bayes factors, the O3 criterion of section 5 (joint detection + identification, coverage under the primary prior), the
tau reading, and the Brier scores of the reliability exercises; compares everything with the run's files.
Writes reviews/AUTONOMA_20261224_AT/RICONTEGGIO_AT_CLAUDE.json and prints a short table.
"""
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path("/home/gianluca/BL_v8_3_stable")
OUT = ROOT / "results/EQ8_AT"
FP_MAX, STRONG = 62, 1.0
NULLS21 = ["M0", "M1", "M0_fam", "M1_fam"]
NULLS10 = ["M0", "M0_fam"]
TAU_TRUTHS = ["M2_0.2", "M2_0.3", "M2fix_365d"]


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


def main():
    rec = json.loads((OUT / "RUN_RECEIPT_AT.json").read_text())
    checks = {}
    for name, h in rec["products"].items():
        checks[f"sha {name}"] = sha(OUT / name) == h
    rows = [json.loads(line) for line in open(OUT / "REPLICATES_AT.jsonl")]
    summ = json.loads((OUT / "SUMMARY_AT.json").read_text())
    report = dict(n_rows=len(rows), proxies={})
    mism = []
    for short in ("01b", "09"):
        cal = json.loads((OUT / f"CALIBRATION_AT_{short}.json").read_text())
        rt = [x for x in rows if x["proxy"] == short and x["kind"] == "truth"]
        g = defaultdict(list)
        for x in rt:
            g[(x["level"], x["truth"])].append(x)
        counts = {}
        for (level, truth), rs in sorted(g.items()):
            c = {}
            for k in ("log10_BF10", "log10_BF21", "log10_BF20"):
                v = np.array([x["bf"][k] for x in rs])
                c[k] = dict(n=len(v), favour=int((v > STRONG).sum()), against=int((v < -STRONG).sum()),
                            median=float(np.median(v)))
                ref = cal["bf"][f"{level}/{truth}"][k]
                for f in ("n", "favour", "against"):
                    if ref[f] != c[k][f]:
                        mism.append(f"{short} {level} {truth} {k} {f}: {ref[f]} vs {c[k][f]}")
                if abs(ref["median"] - c[k]["median"]) > 1e-12:
                    mism.append(f"{short} {level} {truth} {k} median")
            seeds = {x["seed"] for x in rs}
            if len(seeds) != len(rs) or len(rs) != 1000:
                mism.append(f"{short} {level} {truth}: {len(rs)} rows, {len(seeds)} seeds")
            counts[f"{level}/{truth}"] = c
        prox = dict(counts=counts, levels={})
        for level in ("C2", "R1"):
            def cnt(t, k, f):
                return counts[f"{level}/{t}"][k][f]
            cal21 = all(cnt(n, "log10_BF21", "favour") <= FP_MAX for n in NULLS21)
            cal10 = all(cnt(n, "log10_BF10", "favour") <= FP_MAX for n in NULLS10)
            against21 = cnt("M2_0.2", "log10_BF21", "against") <= FP_MAX
            against10 = cnt("M1", "log10_BF10", "against") <= FP_MAX
            pow21 = wilson(cnt("M2_0.2", "log10_BF21", "favour"), 1000)[0] >= 0.80
            pow10 = wilson(cnt("M1", "log10_BF10", "favour"), 1000)[0] >= 0.80
            obs = summ["results"][short][level]
            b21 = obs["bf"]["primary/primary"]["log10_BF21"]
            b10 = obs["bf"]["primary/primary"]["log10_BF10"]

            def read(v, calfav, calag, powok, big, small):
                if v > STRONG:
                    return f"favore a {big}" if calfav else f"favore apparente a {big}, non calibrato"
                if v < -STRONG:
                    return f"favore a {small}" if calag else f"favore apparente a {small}, non calibrato"
                return "evidenza non decisiva" + ("" if powok else "; non decidibile per potenza")
            r21 = read(b21, cal21, against21, pow21, "M2", "M1")
            r10 = read(b10, cal10, against10, pow10, "M1", "M0")
            for k, mine, theirs in (("log10_BF21", r21, obs["reading"]["log10_BF21"]["reading"]),
                                    ("log10_BF10", r10, obs["reading"]["log10_BF10"]["reading"])):
                core = mine.split(";")[0]
                if core not in theirs or (("potenza" in mine) != ("potenza" in theirs)):
                    mism.append(f"{short} {level} reading {k}: mine «{mine}» vs «{theirs}»")
            # O3 (section 5)
            o3 = {}
            for t in TAU_TRUTHS:
                rs = g[(level, t)]
                tt = rs[0]["tau_true_days"] / 365.25
                joint = [x for x in rs if x["selected"] and x.get("ident", {}).get("identified")]
                sel = [x for x in rs if x["bf"]["log10_BF21"] > STRONG]
                if len(sel) != sum(1 for x in rs if x["selected"]):
                    mism.append(f"{short} {level} {t}: selected flag")
                cov = sum(1 for x in joint if x["tau"]["primary"]["q05"] <= tt <= x["tau"]["primary"]["q95"])
                wj, wc = wilson(len(joint), len(rs)), wilson(cov, len(joint))
                jok = wj[0] >= 0.80
                cok = len(joint) >= 50 and wc[0] >= 0.80 and wc[1] >= 0.90
                inside = 0.1 <= tt <= 5.0
                cov_all = sum(1 for x in rs if x["tau"]["primary"]["q05"] <= tt <= x["tau"]["primary"]["q95"])
                o3[t] = dict(tau_true_years=tt, selected=len(sel), joint=len(joint), joint_wilson_lo=wj[0],
                             coverage_identified=cov, coverage_all=cov_all, passed=bool(jok and cok and inside))
                ref = cal["o3"][level]["scenarios"][t]
                for f, v in (("joint", len(joint)), ("coverage_identified", cov), ("passed", o3[t]["passed"])):
                    if ref[f] != v:
                        mism.append(f"{short} {level} {t} O3 {f}: {ref[f]} vs {v}")
                if abs(ref["tau_true_years"] - tt) > 1e-9:
                    mism.append(f"{short} {level} {t} tau_true")
            o3_pass = all(v["passed"] for v in o3.values())
            if o3_pass != cal["o3"][level]["passed"] or o3_pass != obs["o3_passed"]:
                mism.append(f"{short} {level} O3 passed")
            ident = obs["identification"]["identified"]
            fav = b21 > STRONG and cal21
            if fav and o3_pass and ident:
                tr = "τ stimato"
            elif ident:
                tr = "τ identificato sul dato, stima non riportabile"
            else:
                tr = "τ non identificato sul dato"
            if tr != obs["tau_reading"]["text"]:
                mism.append(f"{short} {level} tau reading: {tr} vs {obs['tau_reading']['text']}")
            prox["levels"][level] = dict(
                obs_log10_BF21=b21, obs_log10_BF10=b10, P_primary=obs["P"]["primary/primary"],
                reading21=r21, reading10=r10, calibrated21=cal21, calibrated10=cal10, against21_ok=against21,
                power21_ok=pow21, power10_ok=pow10,
                fp21={n: cnt(n, "log10_BF21", "favour") for n in NULLS21},
                fp10={n: cnt(n, "log10_BF10", "favour") for n in NULLS10},
                disc21_M2_0_2=cnt("M2_0.2", "log10_BF21", "favour"), disc21_M2_0_3=cnt("M2_0.3", "log10_BF21", "favour"),
                disc10_M1=cnt("M1", "log10_BF10", "favour"),
                against21_M2_0_2=cnt("M2_0.2", "log10_BF21", "against"),
                o3=o3, o3_passed=o3_pass, identified_obs=ident, identification_obs=obs["identification"],
                tau_reading=tr, verdict_run=obs["verdict"],
                tau_primary_obs=obs["tau"]["primary"])
        # reliability: Brier recomputed
        for kind in ("mix1", "mix2"):
            for level in ("R1", "C2"):
                rs = [x for x in rows if x["proxy"] == short and x["kind"] == kind and x["level"] == level]
                Pm = np.array([x["P"] for x in rs])
                oh = np.eye(3)[[int(x["truth"][1]) for x in rs]]
                b = float(np.mean(np.sum((Pm - oh) ** 2, axis=1)))
                ref = cal[f"reliability_{kind}"][level]["brier"]
                if abs(b - ref) > 1e-12 or len(rs) != 3000:
                    mism.append(f"{short} {kind} {level} brier/n")
                prox.setdefault("brier", {})[f"{kind}/{level}"] = dict(n=len(rs), brier=b,
                                                                        truth_share=np.bincount(
                                                                            oh.argmax(1), minlength=3).tolist())
        report["proxies"][short] = prox
    report["checks"] = checks
    report["mismatches"] = mism
    (ROOT / "reviews/AUTONOMA_20261224_AT/RICONTEGGIO_AT_CLAUDE.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False))
    print("hash checks:", all(checks.values()), "mismatches:", len(mism))
    for m in mism[:40]:
        print("  ", m)
    for short, p in report["proxies"].items():
        for level, v in p["levels"].items():
            print(short, level, f"BF21 {v['obs_log10_BF21']:+.3f} BF10 {v['obs_log10_BF10']:+.3f}",
                  "fp21", v["fp21"], "fp10", v["fp10"], "disc21", v["disc21_M2_0_2"], v["disc21_M2_0_3"],
                  "disc10", v["disc10_M1"], "| O3", v["o3_passed"],
                  {t: (o["selected"], o["joint"], o["coverage_identified"]) for t, o in v["o3"].items()},
                  "| ident", v["identified_obs"], "|", v["reading21"], "|", v["reading10"], "|", v["tau_reading"])


if __name__ == "__main__":
    main()
