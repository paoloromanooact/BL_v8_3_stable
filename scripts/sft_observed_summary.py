"""SFT observed pilot: descriptive summary of §8 (frozen protocol, receipt docs/PROTOCOL_SFT_OBSERVED_EVOLUTION_FREEZE.json).

Written and tested on synthetic tables BEFORE the development run (Codex, 30 Nov); it does not change
scripts/sft_observed_pilot.py (in the receipt). Reading is descriptive only, without validation thresholds (§8).

Inputs: the per-pair table of a run (MAIN.csv: one row per HARP x field kind, with obs_*, <model>_*, err_<model>_*),
CONVERGENCE.csv, the frozen SAMPLE.csv (set, weight N/n, dt_class, multiplicity, usflux_ratio, keys_c) and the keys.json
of the control record (header only, for the distance from the central meridian).

Per field kind (raw, p1_source, balanced), per stratum (dt_class x multiplicity) and total, per SFT transport of the 2 x 2
grid, per reference (persistence, rotation only) and per observable (the 11 of §3 and the L2 norm on C):
- absolute errors |e_SFT|, |e_ref| (e = X_obs(t1) - X_mod(t1); tilt axial, longitudes circular, as saved by the run);
- paired differences d = |e_ref| - |e_SFT| (> 0: SFT closer): weighted q10, median, q90 with weights N/n
  (weighted quantile = smallest value whose cumulative weight reaches q of the total, the "inverted CDF" definition);
  counts and weighted fractions of improvements (d > 0), ties (d = 0) and worsenings (d < 0);
- denominators: pairs of the set in the stratum, pairs with a finite paired difference, and the missing ones split into
  technical states (coverage < 25 deg2 = not_evaluable, deposition_out_of_range, balance_unavailable, no row) and
  physically undefined observables (status ok, NaN value, e.g. tilt with one polarity) - counted apart (Codex, 30 Nov);
- coverage warning when more than half of the pairs of the set are not ok for a field kind (warning, not exclusion);
- leading polarity (westmost = larger Carrington longitude, sign of circ(lon_pos - lon_neg)) and sign of D compared
  apart: agreements of each model with the observation;
- descriptive Spearman association (unweighted, n >= 3) between |e| of each model and the relative flux change, with
  USFLUX (usflux_ratio, from the sample) and with the remeasured P1 flux (p1_phi_t1 / p1_phi_t0 of the raw row)
  separately, and with the distance of the patch centre from the central meridian at t1 (covariate, §7:
  |circ(CRVAL1 - CRLN_OBS)| from the WCS reference of the control keys.json, header only; not LON_FWT, the
  flux-weighted position); rho is undefined with fewer than three valid pairs or a constant variable, and the number
  of valid pairs is reported;
- warnings per kind and observable: boundary residuals > 1e-6 and convergence residuals > 1e-3 (measurable failures),
  convergence not evaluable;
- observational error (§7): from a repeatability table if given, otherwise "errore non stimato".
Ratios with a null persistence error are never formed (only differences).

The development set may be summarised only as an appendix AFTER the verification summary exists (--after-verification).

    .venv/bin/python scripts/sft_observed_summary.py --run <run dir> --set verification --out <dir>
    .venv/bin/python scripts/sft_observed_summary.py --selftest
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "reviews/SFT_OBSERVED_SAMPLE_20261130/SAMPLE.csv"
OBS = ("D_g", "phi_pos", "phi_neg", "phi_net", "lat_pos", "lon_pos", "lat_neg", "lon_neg", "sep_deg", "tilt_deg", "lat_mean", "L2")
KINDS = ("raw", "p1_source", "balanced")
TRANSPORTS = ("eta350_du0.025", "eta350_du0.041", "eta466.8_du0.025", "eta466.8_du0.041")
REFERENCES = ("persistence", "rotation")
MODELS = TRANSPORTS + REFERENCES
TECH = ("not_evaluable", "deposition_out_of_range", "balance_unavailable", "no_row")
BOUNDARY_TOL, CONV_TOL = 1e-6, 1e-3


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wquantile(x, w, q):
    """Smallest x whose cumulative weight reaches q of the total (inverted CDF)."""
    x, w = np.asarray(x, float), np.asarray(w, float)
    if len(x) == 0:
        return np.nan
    o = np.argsort(x, kind="mergesort")
    cw = np.cumsum(w[o])
    k = int(np.argmax(cw >= q * cw[-1] * (1 - 1e-12)))
    return float(x[o][k])


def circ(a):
    return (np.asarray(a, float) + 180.0) % 360.0 - 180.0


def meridian_distance(keys_c, root):
    k = json.loads((Path(root) / keys_c).read_text())
    return abs(float(circ(float(k["CRVAL1"]) - float(k["CRLN_OBS"]))))


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3 or np.ptp(x[ok]) == 0 or np.ptp(y[ok]) == 0:
        return np.nan, int(ok.sum())
    return float(spearmanr(x[ok], y[ok]).statistic), int(ok.sum())


def summarise(main, sample, conv, set_name="verification", root=ROOT, repeatability=None):
    S = sample[sample["set"] == set_name].copy()
    S["stratum"] = S.dt_class + " | " + S.multiplicity
    S["patch_centre_meridian_dist_t1"] = [meridian_distance(k, root) for k in S.keys_c]
    raw = main[(main.kind == "raw") & (main.status == "ok")].set_index("HARPNUM")
    S["p1_ratio"] = [raw.loc[h, "p1_phi_t1"] / raw.loc[h, "p1_phi_t0"] if h in raw.index and raw.loc[h, "p1_phi_t0"] > 0 else np.nan
                     for h in S.HARPNUM]
    strata = sorted(S.stratum.unique())
    pair_rows, summ, miss, signs, assoc, warn = [], [], [], [], [], []
    for kind in KINDS:
        mk = main[main.kind == kind].set_index("HARPNUM")
        rows = []
        for _, s in S.iterrows():
            st = mk.loc[s.HARPNUM, "status"] if s.HARPNUM in mk.index else "no_row"
            rows.append((s, st, mk.loc[s.HARPNUM] if st == "ok" else None))
        # missing and coverage
        for lab in strata + ["total"]:
            rr = [r for r in rows if lab == "total" or r[0].stratum == lab]
            m = dict(kind=kind, stratum=lab, n_sample=len(rr), n_ok=sum(r[1] == "ok" for r in rr),
                     **{f"n_{t}": sum(r[1] == t for r in rr) for t in TECH})
            for k in OBS:
                m[f"undefined_{k}"] = sum(1 for r in rr if r[1] == "ok" and not np.isfinite(r[2][f"err_{TRANSPORTS[0]}_{k}"]))
            m["coverage_limited"] = bool(m["n_sample"] > 0 and (m["n_sample"] - m["n_ok"]) > m["n_sample"] / 2)
            miss.append(m)
        ok_rows = [(s, r) for s, st, r in rows if st == "ok"]
        for s, r in ok_rows:
            for k in OBS:
                for tn in TRANSPORTS:
                    e_s = abs(r[f"err_{tn}_{k}"])
                    rec = dict(kind=kind, HARPNUM=int(s.HARPNUM), stratum=s.stratum, weight=float(s.weight), observable=k, transport=tn,
                               abs_e_sft=e_s, usflux_ratio=float(s.usflux_ratio), p1_ratio=float(s.p1_ratio), patch_centre_meridian_dist_t1=float(s.patch_centre_meridian_dist_t1))
                    for ref in REFERENCES:
                        e_r = abs(r[f"err_{ref}_{k}"])
                        rec[f"abs_e_{ref}"] = e_r
                        rec[f"d_{ref}"] = e_r - e_s
                    pair_rows.append(rec)
        P = pd.DataFrame([p for p in pair_rows if p["kind"] == kind])
        for lab in strata + ["total"]:
            n_sample = len([1 for r in rows if lab == "total" or r[0].stratum == lab])
            g0 = P if lab == "total" or P.empty else P[P.stratum == lab]
            for tn in TRANSPORTS:
                for ref in REFERENCES:
                    for k in OBS:
                        g = g0[(g0.transport == tn) & (g0.observable == k)] if not g0.empty else g0
                        d = g[f"d_{ref}"].to_numpy(float) if len(g) else np.array([])
                        w = g.weight.to_numpy(float) if len(g) else np.array([])
                        f = np.isfinite(d)
                        d, w = d[f], w[f]
                        W = w.sum()
                        es = g.abs_e_sft.to_numpy(float)[f] if len(g) else np.array([])
                        er = g[f"abs_e_{ref}"].to_numpy(float)[f] if len(g) else np.array([])
                        summ.append(dict(kind=kind, stratum=lab, transport=tn, reference=ref, observable=k, n_sample=n_sample, n=int(f.sum()),
                                         n_missing=n_sample - int(f.sum()), weight_sum=float(W),
                                         d_q10_w=wquantile(d, w, 0.1), d_median_w=wquantile(d, w, 0.5), d_q90_w=wquantile(d, w, 0.9),
                                         abs_e_sft_median_w=wquantile(es, w, 0.5), abs_e_ref_median_w=wquantile(er, w, 0.5),
                                         improved=int((d > 0).sum()), tied=int((d == 0).sum()), worse=int((d < 0).sum()),
                                         improved_frac_w=float(w[d > 0].sum() / W) if W > 0 else np.nan,
                                         tied_frac_w=float(w[d == 0].sum() / W) if W > 0 else np.nan,
                                         worse_frac_w=float(w[d < 0].sum() / W) if W > 0 else np.nan))
            # association (unweighted Spearman) of |e| of every model with the covariates
            sel = [(s, r) for s, r in ok_rows if lab == "total" or s.stratum == lab]
            for mdl in MODELS:
                for k in OBS:
                    e = np.array([abs(r[f"err_{mdl}_{k}"]) for _, r in sel], float)
                    a = dict(kind=kind, stratum=lab, model=mdl, observable=k)
                    for cov in ("usflux_ratio", "p1_ratio", "patch_centre_meridian_dist_t1"):
                        rho, n = spearman(e, [float(s[cov]) for s, _ in sel])
                        a[f"rho_{cov}"], a[f"n_{cov}"] = rho, n
                    assoc.append(a)
            # leading polarity and sign of D, apart
            for mdl in MODELS:
                lo = [(np.sign(circ(r.obs_lon_pos - r.obs_lon_neg)), np.sign(circ(r[f"{mdl}_lon_pos"] - r[f"{mdl}_lon_neg"]))) for _, r in sel]
                lo = [(a, b) for a, b in lo if np.isfinite(a) and np.isfinite(b) and a != 0 and b != 0]
                dd = [(np.sign(r.obs_D_g), np.sign(r[f"{mdl}_D_g"])) for _, r in sel]
                dd = [(a, b) for a, b in dd if np.isfinite(a) and np.isfinite(b) and a != 0 and b != 0]
                signs.append(dict(kind=kind, stratum=lab, model=mdl, n_leading=len(lo), leading_agree=sum(a == b for a, b in lo),
                                  n_sign_D=len(dd), sign_D_agree=sum(a == b for a, b in dd)))
        # warnings: boundary (all kinds, main rows) and convergence (reference transport)
        ck = conv[conv.kind == kind].set_index("HARPNUM") if conv is not None and len(conv) else None
        for k in OBS:
            bcol = f"boundary_res_{k}"
            nb = sum(1 for s, r in ok_rows if bcol in r.index and np.isfinite(r[bcol]) and r[bcol] > BOUNDARY_TOL)
            nc = nce = 0
            if ck is not None:
                for s, _ in ok_rows:
                    if s.HARPNUM in ck.index and ck.loc[s.HARPNUM, "status"] == "ok":
                        v = ck.loc[s.HARPNUM, f"res_{k}"]
                        nc += int(np.isfinite(v) and v > CONV_TOL)
                        nce += int(not np.isfinite(v))
            warn.append(dict(kind=kind, observable=k, n_ok=len(ok_rows), boundary_fail=nb, convergence_fail=nc, convergence_not_evaluable=nce))
    pairs = pd.DataFrame(pair_rows)
    meta = dict(set=set_name, n_pairs=int(len(S)), strata=strata, weights="N/n of the frozen sample", quantile="inverted CDF, weighted",
                spearman="unweighted, n >= 3", observational_error=("from " + str(repeatability)) if repeatability else "errore non stimato (§7)")
    return dict(PAIRWISE=pairs, SUMMARY=pd.DataFrame(summ), MISSING=pd.DataFrame(miss), SIGNS=pd.DataFrame(signs),
                ASSOCIATION=pd.DataFrame(assoc), WARNINGS=pd.DataFrame(warn)), meta


def write(out, tables, meta, inputs):
    out = Path(out)
    if out.exists():
        sys.exit(f"{out} exists")
    tmp = out.with_name(out.name + ".tmp")
    tmp.mkdir(parents=True)
    prods = {}
    for name, df in tables.items():
        df.to_csv(tmp / f"{name}.csv", index=False, lineterminator="\n")
        prods[f"{name}.csv"] = sha(tmp / f"{name}.csv")
    meta = dict(meta, inputs_sha256={k: sha(v) for k, v in inputs.items()}, products_sha256=prods,
                code_sha256={p: sha(ROOT / p) for p in ("scripts/sft_observed_summary.py",)})
    (tmp / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    tmp.rename(out)
    return meta


# ---------------------------------------------------------------- synthetic tests

def synthetic(td, seed=3):
    """A sample of 18 verification HARPs in 4 strata (n = 3, 4, 5, 6; N = 6, 8, 15, 24: integer weights 2, 2, 3, 4) and
    two development HARPs, with a MAIN table of known errors and controlled missing cases."""
    rng = np.random.default_rng(seed)
    cells = [("1-3", "un NOAA", 3, 6), ("1-3", "altro/ignoto", 4, 8), ("3-4.5", "un NOAA", 5, 15), ("3-4.5", "altro/ignoto", 6, 24)]
    srows, h = [], 100
    (Path(td) / "keys").mkdir(parents=True, exist_ok=True)
    for dtc, mul, n, N in cells:
        for _ in range(n):
            h += 1
            kp = Path(td) / "keys" / f"{h}.json"
            kp.write_text(json.dumps(dict(CRVAL1=float(rng.uniform(0, 360)), CRLN_OBS=float(rng.uniform(0, 360)))))
            srows.append(dict(HARPNUM=h, set="verification", weight=N / n, dt_class=dtc, multiplicity=mul, usflux_ratio=float(rng.uniform(0.5, 3)),
                              keys_c=str(kp.relative_to(td))))
    for h2 in (901, 902):
        kp = Path(td) / "keys" / f"{h2}.json"
        kp.write_text(json.dumps(dict(CRVAL1=10.0, CRLN_OBS=5.0)))
        srows.append(dict(HARPNUM=h2, set="development", weight=1.0, dt_class="1-3", multiplicity="un NOAA", usflux_ratio=1.0, keys_c=str(kp.relative_to(td))))
    S = pd.DataFrame(srows)
    mrows = []
    for _, s in S.iterrows():
        for kind in KINDS:
            r = dict(HARPNUM=s.HARPNUM, kind=kind, status="ok", p1_phi_t0=float(rng.uniform(1, 2)) * 1e21, p1_phi_t1=float(rng.uniform(1, 2)) * 1e21)
            obs = {k: float(rng.normal()) for k in OBS}
            obs["lon_pos"], obs["lon_neg"] = 100.0 + float(rng.uniform(-3, 3)), 100.0 + float(rng.uniform(-3, 3))
            r.update({f"obs_{k}": v for k, v in obs.items()})
            for j, mdl in enumerate(MODELS):
                for k in OBS:
                    r[f"{mdl}_{k}"] = obs[k] + float(rng.normal(0, 0.1))
                    r[f"err_{mdl}_{k}"] = (0.1 * (j + 1) if mdl in TRANSPORTS else 1.0) * (1 + 0.01 * (s.HARPNUM % 7))
                    r[f"boundary_res_{k}"] = 1e-9
            mrows.append(r)
    M = pd.DataFrame(mrows)
    # missing cases: technical states for HARP 101 (raw: not_evaluable), 102 (balanced: balance_unavailable),
    # no row for 103 in p1_source; physically undefined tilt for 104 (raw)
    M.loc[(M.HARPNUM == 101) & (M.kind == "raw"), "status"] = "not_evaluable"
    M.loc[(M.HARPNUM == 102) & (M.kind == "balanced"), "status"] = "balance_unavailable"
    M = M[~((M.HARPNUM == 103) & (M.kind == "p1_source"))]
    for mdl in MODELS:
        M.loc[(M.HARPNUM == 104) & (M.kind == "raw"), f"err_{mdl}_tilt_deg"] = np.nan
    # a measurable boundary failure and convergence residuals
    M.loc[(M.HARPNUM == 110) & (M.kind == "raw"), "boundary_res_tilt_deg"] = 3e-6
    C = pd.DataFrame([dict(HARPNUM=h, kind="raw", status="ok", **{f"res_{k}": (3.3e-3 if (k == "tilt_deg" and h == 111) else 1e-5) for k in OBS})
                      for h in S.HARPNUM])
    return S, M, C


def selftest():
    import importlib.util
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}")

    with tempfile.TemporaryDirectory() as td:
        S, M, C = synthetic(td)
        T, meta = summarise(M, S, C, root=td)
        SU, MI = T["SUMMARY"], T["MISSING"]
        # 1. denominators and weights per stratum: brute force with integer weights (each value repeated w times)
        P = T["PAIRWISE"]
        good = True
        for (kind, lab, tn, ref, k), r in SU.set_index(["kind", "stratum", "transport", "reference", "observable"]).iterrows():
            if k not in ("D_g", "tilt_deg") or ref != "persistence":
                continue
            g = P[(P.kind == kind) & (P.transport == tn) & (P.observable == k) & ((P.stratum == lab) | (lab == "total"))]
            d = g.d_persistence.to_numpy()
            d, w = d[np.isfinite(d)], g.weight.to_numpy()[np.isfinite(d)].round().astype(int)
            rep = np.repeat(d, w)
            want = np.quantile(rep, [0.1, 0.5, 0.9], method="inverted_cdf") if len(rep) else [np.nan] * 3
            good &= bool(np.allclose([r.d_q10_w, r.d_median_w, r.d_q90_w], want, equal_nan=True)) and r.n == len(d) and abs(r.weight_sum - w.sum()) < 1e-12
        ok("denominators and weights per stratum: n, weight sum and weighted q10/median/q90 equal the brute force with integer "
           "weights (values repeated N/n times)", good)
        # 2. paired differences for all four transports (errors 0.1, 0.2, 0.3, 0.4 x factor; persistence 1.0 x factor)
        tot = SU[(SU.kind == "balanced") & (SU.stratum == "total") & (SU.reference == "persistence") & (SU.observable == "D_g")].set_index("transport")
        ok("paired differences for the four transports: |e_pers| - |e_SFT| ordered as built (0.9, 0.8, 0.7, 0.6 x factor), "
           "all improvements", list(tot.index) == list(TRANSPORTS) and np.all(np.diff(tot.d_median_w.to_numpy()) < 0)
           and (tot.worse == 0).all() and (tot.improved == tot.n).all(), str(tot.d_median_w.round(3).tolist()))
        # 3. missing cases: technical states apart from physically undefined observables
        mr = MI[(MI.kind == "raw") & (MI.stratum == "total")].iloc[0]
        mp = MI[(MI.kind == "p1_source") & (MI.stratum == "total")].iloc[0]
        mb = MI[(MI.kind == "balanced") & (MI.stratum == "total")].iloc[0]
        tilt = SU[(SU.kind == "raw") & (SU.stratum == "total") & (SU.observable == "tilt_deg")].iloc[0]
        dg = SU[(SU.kind == "raw") & (SU.stratum == "total") & (SU.observable == "D_g")].iloc[0]
        ok("missing cases: not_evaluable, balance_unavailable and no row counted as technical states; tilt with NaN counted as "
           "physically undefined; denominators reduced only where missing",
           mr.n_not_evaluable == 1 and mb.n_balance_unavailable == 1 and mp.n_no_row == 1 and mr.undefined_tilt_deg == 1
           and mr.undefined_D_g == 0 and tilt.n == 16 and dg.n == 17 and tilt.n_sample == 18 and tilt.n_missing == 2)
        # 4. warnings and coverage
        W = T["WARNINGS"].set_index(["kind", "observable"])
        ok("warnings: one measurable boundary failure (3e-6 > 1e-6) and one convergence failure (3.3e-3 > 1e-3) on the tilt, raw",
           W.loc[("raw", "tilt_deg"), "boundary_fail"] == 1 and W.loc[("raw", "tilt_deg"), "convergence_fail"] == 1
           and W.loc[("raw", "D_g"), "boundary_fail"] == 0)
        M2 = M.copy()
        M2.loc[M2.kind == "balanced", "status"] = np.where(np.arange((M2.kind == "balanced").sum()) < 12, "not_evaluable", "ok")
        T2, _ = summarise(M2, S, C, root=td)
        cov = T2["MISSING"].set_index(["kind", "stratum"])
        ok("coverage warning when more than half of the set is not ok for a kind (warning only: the kind is still summarised)",
           bool(cov.loc[("balanced", "total"), "coverage_limited"]) and not bool(cov.loc[("raw", "total"), "coverage_limited"])
           and (T2["SUMMARY"].kind == "balanced").any())
        # 5. leading polarity and sign of D, association
        ok("leading polarity and sign of D compared apart for every model; Spearman with USFLUX, P1 flux and meridian distance",
           set(T["SIGNS"].model) == set(MODELS) and (T["SIGNS"].n_leading > 0).all()
           and {"rho_usflux_ratio", "rho_p1_ratio", "rho_patch_centre_meridian_dist_t1"} <= set(T["ASSOCIATION"].columns)
           and T["ASSOCIATION"].rho_p1_ratio.notna().any())
        ok("observational error: 'errore non stimato' without a repeatability table (§7)", meta["observational_error"].startswith("errore non stimato"))
        # 6. independent recount: passes, refuses a tampered summary
        spec = importlib.util.spec_from_file_location("RC", ROOT / "scripts/sft_observed_summary_recount.py")
        RC = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(RC)
        pr = RC.recount_tables(T, M, S, C, root=td)
        T3 = {k: v.copy() for k, v in T.items()}
        T3["SUMMARY"].loc[5, "d_median_w"] += 0.01
        T3["MISSING"].loc[0, "n_not_evaluable"] += 1
        pr3 = RC.recount_tables(T3, M, S, C, root=td)
        ok("independent recount: passes on the summary; refuses a changed median and a changed missing count", not pr and len(pr3) >= 2, f"{pr[:2]} | {pr3[:3]}")
    # 7. development refused unless the verification summary exists
    try:
        main_cli(["--run", "x", "--set", "development", "--out", "y"])
        refused = False
    except SystemExit as exc:
        refused = "development" in str(exc)
    ok("development set refused without an existing verification summary (appendix only after the verification)", refused)
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main_cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--run")
    ap.add_argument("--set", default="verification", choices=("verification", "development"))
    ap.add_argument("--out")
    ap.add_argument("--sample", default=str(SAMPLE))
    ap.add_argument("--repeatability")
    ap.add_argument("--after-verification", help="verification summary directory (required for the development appendix)")
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    if a.set == "development":
        v = Path(a.after_verification) if a.after_verification else None
        if not (v and (v / "META.json").exists() and json.loads((v / "META.json").read_text()).get("set") == "verification"):
            sys.exit("refused: the development set is summarised only as an appendix after the verification summary exists")
    run = Path(a.run)
    M, S = pd.read_csv(run / "MAIN.csv"), pd.read_csv(a.sample)
    try:
        C = pd.read_csv(run / "CONVERGENCE.csv")
    except pd.errors.EmptyDataError:
        if a.set != "verification":
            raise
        # The protocol calls for the grid-refinement test on development pairs.
        C = pd.DataFrame()
    T, meta = summarise(M, S, C, set_name=a.set, repeatability=a.repeatability)
    inputs = {"MAIN.csv": run / "MAIN.csv", "CONVERGENCE.csv": run / "CONVERGENCE.csv", "SAMPLE.csv": Path(a.sample)}
    meta = write(a.out, T, meta, inputs)
    print(json.dumps({k: meta[k] for k in ("set", "n_pairs", "observational_error")}))
    return 0


if __name__ == "__main__":
    sys.exit(main_cli())
