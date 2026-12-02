"""Independent recount of the §8 summary of the SFT observed pilot (scripts/sft_observed_summary.py).

Own code: it does not import the summary script. From MAIN.csv, CONVERGENCE.csv, the frozen SAMPLE.csv and the
control keys.json it recomputes, with different arithmetic (long tables and group-bys, weighted quantile by
searchsorted on the cumulative weights, Spearman as the Pearson correlation of average ranks):
- SUMMARY: n, n_sample, n_missing, weight sum, weighted q10/median/q90 of |e_ref| - |e_SFT|, weighted medians of the
  absolute errors, counts and weighted fractions of improvements, ties and worsenings;
- MISSING: technical states and physically undefined observables, coverage warning;
- SIGNS: agreements of leading polarity and sign of D;
- ASSOCIATION: Spearman with USFLUX ratio, P1 flux ratio and |meridian distance| at t1;
- WARNINGS: boundary (> 1e-6) and convergence (> 1e-3) failures, convergence not evaluable;
and compares every value with the products (tolerance 1e-12 relative), plus the product hashes in META.

    .venv/bin/python scripts/sft_observed_summary_recount.py <summary dir> --run <run dir> [--sample SAMPLE.csv]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "reviews/SFT_OBSERVED_SAMPLE_20261130/SAMPLE.csv"
OBS = ("D_g", "phi_pos", "phi_neg", "phi_net", "lat_pos", "lon_pos", "lat_neg", "lon_neg", "sep_deg", "tilt_deg", "lat_mean", "L2")
KINDS = ("raw", "p1_source", "balanced")
TR = ("eta350_du0.025", "eta350_du0.041", "eta466.8_du0.025", "eta466.8_du0.041")
REFS = ("persistence", "rotation")


def wq(x, w, q):
    if len(x) == 0:
        return np.nan
    o = np.argsort(x, kind="stable")
    cw = np.cumsum(np.asarray(w, float)[o])
    return float(np.asarray(x, float)[o][np.searchsorted(cw, q * cw[-1] * (1 - 1e-12), side="left")])


def rho(x, y):
    d = pd.DataFrame(dict(x=x, y=y)).replace([np.inf, -np.inf], np.nan).dropna()
    if len(d) < 3 or d.x.nunique() < 2 or d.y.nunique() < 2:
        return np.nan, len(d)
    return float(np.corrcoef(d.x.rank(), d.y.rank())[0, 1]), len(d)


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def long_errors(M, S):
    """One row per (HARP, kind, model, observable) with |e|, for the set rows of S."""
    keep = M[M.HARPNUM.isin(S.HARPNUM) & (M.status == "ok")]
    parts = []
    for mdl in TR + REFS:
        for k in OBS:
            parts.append(pd.DataFrame(dict(HARPNUM=keep.HARPNUM.to_numpy(), kind=keep.kind.to_numpy(), model=mdl, observable=k,
                                           ae=keep[f"err_{mdl}_{k}"].abs().to_numpy(float))))
    return pd.concat(parts, ignore_index=True)


def close(a, b):
    if isinstance(a, (bool, np.bool_)) or isinstance(b, (bool, np.bool_)):
        return bool(a) == bool(b)
    a, b = float(a), float(b)
    if np.isnan(a) or np.isnan(b):
        return np.isnan(a) and np.isnan(b)
    return abs(a - b) <= 1e-12 * max(1.0, abs(a), abs(b))


def compare(name, got, own, keys, cols, pr):
    g, o = got.set_index(keys), own.set_index(keys)
    if len(g) != len(o) or set(g.index) != set(o.index):
        pr.append(f"{name}: rows differ ({len(g)} vs {len(o)})")
        return
    bad = [(i, c) for i in o.index for c in cols if not close(g.loc[i, c], o.loc[i, c])]
    if bad:
        pr.append(f"{name}: {len(bad)} values differ, e.g. {bad[0]}")


def recount_tables(T, M, S_all, C, set_name="verification", root=ROOT):
    pr = []
    S = S_all[S_all["set"] == set_name].copy()
    S["stratum"] = S.dt_class + " | " + S.multiplicity
    mer = []
    for kc in S.keys_c:
        k = json.loads((Path(root) / kc).read_text())
        mer.append(abs(wrap(float(k["CRVAL1"]) - float(k["CRLN_OBS"]))))
    S["mer"] = mer
    rawok = M[(M.kind == "raw") & (M.status == "ok")].set_index("HARPNUM")
    S["p1r"] = [(rawok.p1_phi_t1[h] / rawok.p1_phi_t0[h]) if h in rawok.index and rawok.p1_phi_t0[h] > 0 else np.nan for h in S.HARPNUM]
    E = long_errors(M, S).merge(S[["HARPNUM", "stratum", "weight", "usflux_ratio", "p1r", "mer"]], on="HARPNUM")
    strata = sorted(S.stratum.unique())
    labs = strata + ["total"]
    nS = {lab: (len(S) if lab == "total" else int((S.stratum == lab).sum())) for lab in labs}
    # SUMMARY
    rows = []
    for kind in KINDS:
        Ek = E[E.kind == kind]
        for lab in labs:
            El = Ek if lab == "total" else Ek[Ek.stratum == lab]
            for tn in TR:
                for ref in REFS:
                    for k in OBS:
                        a = El[(El.model == tn) & (El.observable == k)].set_index("HARPNUM")
                        b = El[(El.model == ref) & (El.observable == k)].set_index("HARPNUM")
                        j = a[["ae", "weight"]].join(b[["ae"]], rsuffix="_ref", how="inner")
                        j["d"] = j.ae_ref - j.ae
                        j = j[np.isfinite(j.d)]
                        w, d = j.weight.to_numpy(), j.d.to_numpy()
                        W = w.sum()
                        rows.append(dict(kind=kind, stratum=lab, transport=tn, reference=ref, observable=k, n_sample=nS[lab], n=len(j),
                                         n_missing=nS[lab] - len(j), weight_sum=W, d_q10_w=wq(d, w, 0.1), d_median_w=wq(d, w, 0.5),
                                         d_q90_w=wq(d, w, 0.9), abs_e_sft_median_w=wq(j.ae.to_numpy(), w, 0.5),
                                         abs_e_ref_median_w=wq(j.ae_ref.to_numpy(), w, 0.5), improved=int((d > 0).sum()),
                                         tied=int((d == 0).sum()), worse=int((d < 0).sum()),
                                         improved_frac_w=w[d > 0].sum() / W if W > 0 else np.nan,
                                         tied_frac_w=w[d == 0].sum() / W if W > 0 else np.nan,
                                         worse_frac_w=w[d < 0].sum() / W if W > 0 else np.nan))
    own = pd.DataFrame(rows)
    compare("SUMMARY", T["SUMMARY"], own, ["kind", "stratum", "transport", "reference", "observable"],
            [c for c in own.columns if c not in ("kind", "stratum", "transport", "reference", "observable")], pr)
    # MISSING
    rows = []
    for kind in KINDS:
        st = M[M.kind == kind].set_index("HARPNUM").status
        for lab in labs:
            hs = S.HARPNUM if lab == "total" else S.HARPNUM[S.stratum == lab]
            states = pd.Series([st.get(h, "no_row") for h in hs])
            r = dict(kind=kind, stratum=lab, n_sample=len(hs), n_ok=int((states == "ok").sum()))
            for t in ("not_evaluable", "deposition_out_of_range", "balance_unavailable", "no_row"):
                r[f"n_{t}"] = int((states == t).sum())
            okh = set(np.asarray(hs)[(states == "ok").to_numpy()])
            sub = E[(E.kind == kind) & (E.model == TR[0]) & E.HARPNUM.isin(okh)]
            for k in OBS:
                r[f"undefined_{k}"] = int(sub[sub.observable == k].ae.isna().sum())
            r["coverage_limited"] = bool(len(hs) > 0 and 2 * (len(hs) - r["n_ok"]) > len(hs))
            rows.append(r)
    own = pd.DataFrame(rows)
    compare("MISSING", T["MISSING"], own, ["kind", "stratum"], [c for c in own.columns if c not in ("kind", "stratum")], pr)
    # SIGNS and ASSOCIATION
    srows, arows = [], []
    Mok = M[M.HARPNUM.isin(S.HARPNUM) & (M.status == "ok")].merge(S[["HARPNUM", "stratum"]], on="HARPNUM")
    for kind in KINDS:
        for lab in labs:
            G = Mok[Mok.kind == kind] if lab == "total" else Mok[(Mok.kind == kind) & (Mok.stratum == lab)]
            for mdl in TR + REFS:
                lo_o = np.sign(wrap(G.obs_lon_pos - G.obs_lon_neg))
                lo_m = np.sign(wrap(G[f"{mdl}_lon_pos"] - G[f"{mdl}_lon_neg"]))
                v = np.isfinite(lo_o) & np.isfinite(lo_m) & (lo_o != 0) & (lo_m != 0)
                do, dm = np.sign(G.obs_D_g), np.sign(G[f"{mdl}_D_g"])
                u = np.isfinite(do) & np.isfinite(dm) & (do != 0) & (dm != 0)
                srows.append(dict(kind=kind, stratum=lab, model=mdl, n_leading=int(v.sum()), leading_agree=int((lo_o[v] == lo_m[v]).sum()),
                                  n_sign_D=int(u.sum()), sign_D_agree=int((do[u] == dm[u]).sum())))
                for k in OBS:
                    e = E[(E.kind == kind) & (E.model == mdl) & (E.observable == k) & ((E.stratum == lab) | (lab == "total"))]
                    a = dict(kind=kind, stratum=lab, model=mdl, observable=k)
                    for cov, col in (("usflux_ratio", "usflux_ratio"), ("p1_ratio", "p1r"), ("patch_centre_meridian_dist_t1", "mer")):
                        a[f"rho_{cov}"], a[f"n_{cov}"] = rho(e.ae.to_numpy(), e[col].to_numpy())
                    arows.append(a)
    own = pd.DataFrame(srows)
    compare("SIGNS", T["SIGNS"], own, ["kind", "stratum", "model"], ["n_leading", "leading_agree", "n_sign_D", "sign_D_agree"], pr)
    own = pd.DataFrame(arows)
    compare("ASSOCIATION", T["ASSOCIATION"], own, ["kind", "stratum", "model", "observable"],
            [c for c in own.columns if c.startswith(("rho_", "n_"))], pr)
    # WARNINGS
    rows = []
    for kind in KINDS:
        G = Mok[Mok.kind == kind]
        Ck = C[(C.kind == kind) & C.HARPNUM.isin(G.HARPNUM) & (C.status == "ok")] if C is not None and len(C) else pd.DataFrame()
        for k in OBS:
            b = G[f"boundary_res_{k}"] if f"boundary_res_{k}" in G else pd.Series(dtype=float)
            c = Ck[f"res_{k}"] if len(Ck) else pd.Series(dtype=float)
            rows.append(dict(kind=kind, observable=k, n_ok=len(G), boundary_fail=int((b > 1e-6).sum()), convergence_fail=int((c > 1e-3).sum()),
                             convergence_not_evaluable=int(c.isna().sum())))
    own = pd.DataFrame(rows)
    compare("WARNINGS", T["WARNINGS"], own, ["kind", "observable"], ["n_ok", "boundary_fail", "convergence_fail", "convergence_not_evaluable"], pr)
    return pr


def recount(summary_dir, run_dir, sample=SAMPLE, root=ROOT):
    sd = Path(summary_dir)
    meta = json.loads((sd / "META.json").read_text())
    T = {n: pd.read_csv(sd / f"{n}.csv") for n in ("SUMMARY", "MISSING", "SIGNS", "ASSOCIATION", "WARNINGS")}
    run_dir = Path(run_dir)
    try:
        convergence = pd.read_csv(run_dir / "CONVERGENCE.csv")
    except pd.errors.EmptyDataError:
        if meta["set"] != "verification":
            raise
        convergence = pd.DataFrame()
    pr = recount_tables(T, pd.read_csv(run_dir / "MAIN.csv"), pd.read_csv(sample), convergence,
                        set_name=meta["set"], root=root)
    for f, h in meta["products_sha256"].items():
        if hashlib.sha256((sd / f).read_bytes()).hexdigest() != h:
            pr.append(f"product hash differs: {f}")
    return pr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("summary")
    ap.add_argument("--run", required=True)
    ap.add_argument("--sample", default=str(SAMPLE))
    a = ap.parse_args()
    pr = recount(a.summary, a.run, a.sample)
    print("recount: all checks passed" if not pr else "recount: " + "; ".join(pr))
    return 0 if not pr else 1


if __name__ == "__main__":
    sys.exit(main())
