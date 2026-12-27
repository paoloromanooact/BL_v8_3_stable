"""Independent recount by Claude of the P10b run (docs/PROTOCOL_EQ8_P10B.md). Does not import scripts/eq8_p10b.py.

From results/EQ8_P10B/REPLICATES_P10B.jsonl: seeds (protocol section 5), completeness, thresholds (97.5 % quantile 'higher',
max over the 9 nulls / 3 nulls of Lambda10) for C2, R1 and C2-spline, verification counts, the exact-count rules
(75, 79, 1636, 1630, 81), the decision order of section 3, the proxy-design counts; compares with CALIBRATION_P10B.json and
checks the hashes of the run receipt. Writes RICONTEGGIO_P10B_CLAUDE.json.
"""
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path("/home/gianluca/BL_v8_3_stable")
OUT = ROOT / "results/EQ8_P10B"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def seed(t, k, r):
    if t <= 8:
        return (47_850_000 if k == 0 else 47_868_000) + 2000 * t + r
    if t <= 10:
        return 47_886_000 + 2000 * (t - 9) + r
    return 47_890_000 + 1000 * (t - 11) + r


def main():
    mm = []
    rec = json.loads((OUT / "RUN_RECEIPT_P10B.json").read_text())
    rep = dict(receipt_ok=all(sha(OUT / p) == h for p, h in rec["products"].items())
               and rec["freeze_receipt_sha256"] == sha(OUT / "FREEZE_P10B.json"))
    fr = json.loads((OUT / "FREEZE_P10B.json").read_text())
    rep["freeze_files_ok"] = all(sha(ROOT / f) == h for f, h in fr["files"].items())
    cal = json.loads((OUT / "CALIBRATION_P10B.json").read_text())
    names = [t["name"] for t in cal["truths"]]
    by, proxy = {}, []
    for line in (OUT / "REPLICATES_P10B.jsonl").read_text().splitlines():
        x = json.loads(line)
        if x["kind"] == "fixed":
            if x["seed"] != seed(x["t"], x["k"], x["r"]):
                mm.append(f"seed {x['t']} {x['k']} {x['r']}")
            by.setdefault((x["t"], x["k"]), {})[x["r"]] = x
        else:
            proxy.append(x)
    for t in range(47):
        for k in ((0, 1) if t <= 8 else (1,)):
            n = 2000 if t <= 10 else 1000
            if sorted(by.get((t, k), {})) != list(range(n)):
                mm.append(f"completeness {t} {k}")
    rep["n_fixed"] = sum(len(v) for v in by.values())
    rep["n_proxy"] = len(proxy)
    out = {}
    for lev in ("C2", "R1", "C2sp"):
        def vals(t, k, s):
            return np.array([by[(t, k)][r][lev][s] for r in sorted(by[(t, k)])])
        c21 = max(float(np.quantile(vals(t, 0, "lam21"), 0.975, method="higher")) for t in range(9))
        c10 = max(float(np.quantile(vals(t, 0, "lam10"), 0.975, method="higher")) for t in (0, 5, 7))
        rej21 = {names[t]: int((vals(t, 1, "lam21") > c21).sum()) for t in range(47)}
        rej10 = {names[t]: int((vals(t, 1, "lam10") > c10).sum()) for t in range(47)}
        cal21 = all(rej21[names[t]] <= 75 for t in range(9))
        cal10 = all(rej10[names[t]] <= 79 for t in (0, 5, 7))
        pow21 = rej21["M2_d0.2"] >= 1636 and rej21["M2_d0.3"] >= 1636
        pow10 = rej10["M1_c0.1"] >= 1630
        spec = rej21["M3_T3"] <= 81 and rej21["M5_M5"] <= 81
        ref = cal[lev]
        for nm, a, b in (("c21", c21, ref["c21"]), ("c10", c10, ref["c10"])):
            if abs(a - b) > 1e-12:
                mm.append(f"{lev} {nm}: {b} vs {a}")
        for nm in names:
            v = ref["verification"][nm]
            if v["rej21"] != rej21[nm] or v["rej10"] != rej10[nm]:
                mm.append(f"{lev} {nm}: {v['rej21']}/{v['rej10']} vs {rej21[nm]}/{rej10[nm]}")
        for nm, a in (("calibrated21", cal21), ("calibrated10", cal10), ("power21", pow21), ("power10", pow10),
                      ("specificity_controlled", spec)):
            if ref[nm] != a:
                mm.append(f"{lev} {nm}")
        out[lev] = dict(c21=c21, c10=c10, calibrated21=cal21, calibrated10=cal10, power21=pow21, power10=pow10, spec=spec,
                        nulls21=[rej21[names[t]] for t in range(9)], nulls10=[rej10[names[t]] for t in (0, 5, 7)],
                        pow21_counts=[rej21["M2_d0.2"], rej21["M2_d0.3"]], pow10_count=rej10["M1_c0.1"],
                        M3_M5=[rej21["M3_T3"], rej21["M5_M5"]], SD=[rej21["SD_d0.2"], rej21["SD_d0.3"]],
                        curve={nm: rej21[nm] for nm in names[11:43]})
    c = out["C2"]
    dec = ("Λ₂₁ non calibrato" if not c["calibrated21"] else
           ("potenza insufficiente" if not c["power21"] else
            ("errore numerico" if cal["numeric_check"]["stop"] else "rumore non documentato")))
    rep["decision"] = dec
    if ("potenza insufficiente" in cal["decision_C2"]) != (dec == "potenza insufficiente"):
        mm.append("decision")
    # proxy design
    c21 = out["C2"]["c21"]
    pc = {}
    for x in proxy:
        e = pc.setdefault(x["l"], {})
        for m, v in x.get("resp", {}).items():
            s = e.setdefault(m, [0, 0])
            if not v.get("skipped"):
                s[0] += 1
                s[1] += int(v["lam21"] > c21)
    for l, e in pc.items():
        for m, (n, k) in e.items():
            ref = cal["proxy"][f"l{l}"]["resp"][m]
            if (ref["n"], ref["rej"]) != (n, k):
                mm.append(f"proxy l{l} m{m}")
    rep["proxy_max_null_rej"] = max(k for e in pc.values() for m, (n, k) in e.items() if m != "5")
    rep["proxy_M2_rej"] = {l: e["5"] for l, e in pc.items()}
    rep["levels"] = out
    rep["mismatches"] = mm
    rep["n_mismatches"] = len(mm)
    (ROOT / "reviews/AUTONOMA_20261224_AT/RICONTEGGIO_P10B_CLAUDE.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("levels",)}, ensure_ascii=False))
    for lev, v in out.items():
        print(lev, {k: v[k] for k in ("c21", "nulls21", "pow21_counts", "pow10_count", "M3_M5", "SD")})


if __name__ == "__main__":
    main()
