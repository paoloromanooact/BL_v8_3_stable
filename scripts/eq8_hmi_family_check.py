#!/usr/bin/env python3
"""Equation (8), programme section 17: HMI family check (post hoc, descriptive; responses already read in stage B).

Does the out-of-block comparison of R1 and C2 (variant A, masked proxy, w = 7) change when
  (a) the families present in the held-out block are excluded from the training set (as planned for B1), and
  (b) the candidate recurrences are removed (family_rank == 0 of the P1 catalogue, the rule of the first cell test)?
No threshold is recalibrated: the published stage-B reading ("non calibrato") and protocol C are unchanged. Outputs:
results/EQ8_HMI/FAMILY_CHECK/FAMILY_CHECK.json.
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_hmi_r1 as E  # noqa: E402  (frozen runner)

ROWS = Path("results/EQ8_HMI/R1/OBSERVED/ROWS_R1_sqrt_masked.csv")
P1 = Path("results/P1/P1_SBL_CATALOG_BY_HARP.csv")
OUT = Path("results/EQ8_HMI/FAMILY_CHECK")
NAMES = ("M0", "M1", "M2", "M2b", "M3", "M4", "M5", "Mchi")


def families_of_rows(lv, fam_region):
    """Family sets per row: one family per region (R1); the families of the member regions (C2)."""
    if lv.kind == "R1":
        return [{f} for f in fam_region]
    sets = [set() for _ in range(len(lv.rows))]
    for reg_pos, cell in zip(lv.reg_index, lv.member):
        sets[cell].add(fam_region[reg_pos])
    return sets


def heldout(y, lv, P, fam_sets=None):
    """The runner's heldout, with training rows sharing a family with the held-out block removed when fam_sets is given."""
    guard = max(3, (E.W - 1) // 2)
    out = {n: {} for n in NAMES}
    lin = E.eq_design(lv, P)
    out.update({k: {} for k in lin})
    leak = {}
    for b in np.unique(lv.block):
        test = lv.block == b
        lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
        train = (lv.cr < lo - guard) | (lv.cr > hi + guard)
        if fam_sets is not None:
            test_fams = set().union(*[fam_sets[i] for i in np.flatnonzero(test)])
            shared = np.array([bool(s & test_fams) for s in fam_sets])
            leak[int(b)] = int((train & shared).sum())
            train = train & ~shared
        fits = E.fit_models(y, lv, P, train)
        for n in NAMES:
            s, params, beta, extra = fits[n]
            pred = (lv.C[test] @ beta) / E.denominator(n, params, extra, P)[test]
            out[n][int(b)] = float(np.sum(lv.w[test] * (y[test] - pred) ** 2))
        for k, X in lin.items():
            beta = E.sse_for(np.ones(len(y)), y, lv, train, X)[1]
            out[k][int(b)] = float(np.sum(lv.w[test] * (y[test] - X[test] @ beta) ** 2))
    return out, leak


def scores(oob):
    blocks = [None] + sorted(oob["M1"])
    g = {f"{a}_over_{b}": dict(all=E.gain(oob, a, b), min_omission=min(E.gain(oob, a, b, o) for o in blocks))
         for a, b in (("M2", "M1"), ("M4", "M1"), ("Mchi", "M1"), ("M1", "M0"), ("M2", "M3"), ("M2", "M5"), ("E19", "E18"))}
    return dict(detect=E.detection_score(oob), form2=E.form2_score(oob), pred1=E.pred1_score(oob),
                eq19=E.eq19_score(oob), gains=g, block_2112_2123_sse={k: oob[k].get(1) for k in ("M1", "M2", "M4", "M5")})


def run_level(level, regions, raw, y_reg, fam_region, ref):
    lv = E.Level(level, regions, raw)
    P = lv.predictors(raw)
    y = lv.aggregate(y_reg)
    sets = families_of_rows(lv, fam_region)
    base, _ = heldout(y, lv, P)
    sep, leak = heldout(y, lv, P, sets)
    return dict(n=len(y), published_rule=scores(base), families_separated=scores(sep),
                training_rows_removed_by_block=leak)


def main():
    E.set_scale("sqrt")
    S = E.setup()
    regions, raw, ref = S["regions"], S["raw"], S["ref"]
    rows = pd.read_csv(ROWS, usecols=["HARPNUM", "T_REC", "response_e_mm"])
    if not ((rows.HARPNUM.to_numpy() == regions.HARPNUM.to_numpy()).all() and
            (rows.T_REC.to_numpy() == regions.T_REC.to_numpy()).all()):
        raise SystemExit("row order differs from the runner's sample")
    y = rows.response_e_mm.to_numpy()
    fam = regions.family_id.to_numpy()
    res = dict(note="post hoc, descriptive; thresholds not recalibrated", regions=len(regions))
    for level in ("R1", "C2"):
        res[level] = run_level(level, regions, raw, y, fam, ref)
    p1 = pd.read_csv(P1, usecols=["HARPNUM", "T_REC", "family_rank"])
    rank = regions[["HARPNUM", "T_REC"]].merge(p1, on=["HARPNUM", "T_REC"], how="left").family_rank.to_numpy()
    keep = rank == 0
    sub = regions[keep].reset_index(drop=True)
    res["without_recurrences"] = dict(regions=int(keep.sum()))
    for level in ("R1", "C2"):
        res["without_recurrences"][level] = run_level(level, sub, raw, y[keep], fam[keep], ref)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "FAMILY_CHECK.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    for lab, d in (("all", res), ("rank0", res["without_recurrences"])):
        for level in ("R1", "C2"):
            x = d[level]
            print(lab, level, x["n"], "removed", sum(x["training_rows_removed_by_block"].values()),
                  {k: round(x[k]["detect"], 5) for k in ("published_rule", "families_separated")},
                  {k: round(x[k]["gains"]["M2_over_M1"]["all"], 5) for k in ("published_rule", "families_separated")})


if __name__ == "__main__":
    main()
