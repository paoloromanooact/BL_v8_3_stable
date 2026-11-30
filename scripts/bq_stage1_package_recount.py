"""Independent recount of the stage-1 synthetic package P1 (scripts/bq_stage1_package.py).

Own code: it does not import the executor. For every fit directory it checks the arguments against the frozen case table
(response, v, replicate, chain seed base 36_462_000 + 1000 case + 10 rep, or the trial zone, warm-up, iterations,
thinning, prior SD 10), the chain seeds saved in META, and recomputes from the saved files:
- validity: every row of DIAGNOSTICS.csv passes and the sources are unchanged;
- from BETA_CONDITIONALS.csv: P(beta < 0) = mean Phi(-m / sqrt(v)), the 95 % interval of the normal mixture (root
  finding with scipy brentq, not bisection), covering of the true beta and the flag P(beta < 0) > 0.95;
- from PPC.csv: the predictive p-values (fraction of rep >= obs) and the warnings at 0.01 / 0.99;
then the per-case counts, the criteria (18 valid, at most 3 flags, at least 17 covering, denominator 20 kept) and the
PPC warning frequencies of cases 0 and 1, and compares them with TABLE.csv and CRITERIA.json.

    .venv/bin/python scripts/bq_stage1_package_recount.py <package dir>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

TABLE = {0: ("G0t4", "none", 0.0, "max"), 1: ("G1", "none", -5.0, "cover"), 2: ("G1", "hn20", -5.0, "cover"),
         3: ("G2", "none", 0.0, "descr"), 4: ("G2", "hn20", 0.0, "max")}
STATS = ("variance", "persistence", "tails")


def near(a, b, tol=1e-9):
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(a)), abs(float(b)))


def mix_q(m, sd, q):
    f = lambda x: float(norm.cdf((x - m) / sd).mean()) - q                    # noqa: E731
    return brentq(f, float((m - 50 * sd).min()), float((m + 50 * sd).max()), xtol=1e-12, rtol=1e-14, maxiter=500)


def recount(pkg):
    pkg, pr = Path(pkg), []
    meta = json.loads((pkg / "META.json").read_text())
    trial = meta["synthetic_design"]
    T = pd.read_csv(pkg / "TABLE.csv")
    C = json.loads((pkg / "CRITERIA.json").read_text())
    own = []
    for _, t in T.iterrows():
        c, r = int(t.case), int(t.rep)
        resp, v, bt, _ = TABLE[c]
        d = pkg / f"case{c}_rep{r:02d}"
        m = json.loads((d / "META.json").read_text())
        a = m["args"]
        base = (36_461_300 + 100 * c + 10 * r) if trial else (36_462_000 + 1000 * c + 10 * r)
        want = dict(kind="L2", model="MQ", v=v, response=resp, response_rep=r, synthetic_design=trial, chains=4, thin=6, seed_base=base,
                    beta_sd=10.0, variant=0)
        if not trial:
            want.update(warm=300, keep=3000)
        if any(a.get(k) != x for k, x in want.items()):
            pr.append(f"case{c} rep{r}: arguments differ from the frozen table")
        if m.get("seeds") != [base + k for k in range(4)]:
            pr.append(f"case{c} rep{r}: chain seeds differ")
        dg = pd.read_csv(d / "DIAGNOSTICS.csv")
        valid = bool(dg.passes.all()) and m.get("sources_unchanged") is True and m["status"] == "completed"
        if bool(dg.passes.all()) != (m["status"] == "completed"):
            pr.append(f"case{c} rep{r}: status inconsistent with the diagnostics")
        bc = pd.read_csv(d / "BETA_CONDITIONALS.csv")
        mm, sd = bc.beta_mean.to_numpy(), np.sqrt(bc.beta_var.to_numpy())
        pneg = float(norm.cdf(-mm / sd).mean())
        lo, hi = mix_q(mm, sd, 0.025), mix_q(mm, sd, 0.975)
        row = dict(case=c, rep=r, valid=valid, p_neg=pneg, ci_lo=lo, ci_hi=hi, covers=bool(valid and lo <= bt <= hi), flag_negative=bool(valid and pneg > 0.95))
        P = pd.read_csv(d / "PPC.csv")
        for k in STATS:
            ok = P[f"obs_{k}"].notna() & P[f"rep_{k}"].notna()
            p = float((P[f"rep_{k}"][ok] >= P[f"obs_{k}"][ok]).mean())
            row[f"ppc_p_{k}"] = p
            row[f"ppc_warning_{k}"] = bool(p < 0.01 or p > 0.99)
        row["ppc_any_warning"] = any(row[f"ppc_warning_{k}"] for k in STATS)
        for k in ("valid", "covers", "flag_negative", "ppc_any_warning") + tuple(f"ppc_warning_{s}" for s in STATS):
            if bool(t[k]) != bool(row[k]):
                pr.append(f"case{c} rep{r}: {k} differs")
        for k in ("p_neg", "ci_lo", "ci_hi") + tuple(f"ppc_p_{s}" for s in STATS):
            if not near(t[k], row[k], 1e-8):
                pr.append(f"case{c} rep{r}: {k} differs ({t[k]} vs {row[k]})")
        own.append(row)
    O = pd.DataFrame(own)
    planned = len(meta["reps"])
    for c, (_, _, _, rule) in TABLE.items():
        key = f"case{c}"
        if key not in C:
            continue
        g = O[O.case == c]
        e = C[key]
        mine = dict(valid=int(g.valid.sum()), flags_negative=int(g.flag_negative.sum()), covers=int(g.covers.sum()), planned=planned)
        for k, x in mine.items():
            if e[k] != x:
                pr.append(f"{key}: {k} {e[k]} vs recount {x}")
        if planned == 20 and len(g) == 20 and rule != "descr":
            ok = mine["valid"] >= 18 and (mine["flags_negative"] <= 3 if rule == "max" else mine["covers"] >= 17)
            if e["passes"] is not ok:
                pr.append(f"{key}: verdict differs")
        if c in (0, 1):
            vv = g[g.valid]
            for s in STATS:
                if not near(e["ppc_warning_freq"][s], float(vv[f"ppc_warning_{s}"].mean()) if len(vv) else None):
                    pr.append(f"{key}: PPC warning frequency {s} differs")
            if not near(e["ppc_any_warning_freq"], float(vv.ppc_any_warning.mean()) if len(vv) else None):
                pr.append(f"{key}: PPC any-warning frequency differs")
    return pr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pkg")
    a = ap.parse_args()
    pr = recount(a.pkg)
    print("recount: all checks passed" if not pr else "recount: " + "; ".join(pr[:20]))
    return 0 if not pr else 1


if __name__ == "__main__":
    sys.exit(main())
