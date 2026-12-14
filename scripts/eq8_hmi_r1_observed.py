"""Equation (8), R1/C2 observed fit (docs/PROTOCOL_EQ8_HMI_R1_C2.md, rev. 3, stage A frozen 14 Dec 2026).

Separate module: it imports the frozen runner `eq8_hmi_r1.py` without changing it and is fingerprinted by the stage-B
receipt (`results/EQ8_HMI/R1/FREEZE_STAGE_B.json`). The observed responses are read ONLY inside `observed()`, after:
  - the stage-A receipt is verified (runner, protocol, note, inputs, modules unchanged);
  - the stage-B receipt exists and its fingerprints (this module, the power summaries, the stage-B text) match.
`selftest` uses synthetic responses from the frozen generator and traps the response reader.

Primary (protocol): R1 with variant A (T = sqrt T_syn), w = 7 CR, flux weights, verdicts from the variant-A power
summary (thresholds, declarable margins, form-2 specificity). Replica: C2. Descriptive: variant B, windows 3/5/11/15,
integral proxy, T_sharp (own family / own cell excluded), unweighted and sqrt(Phi) weights, total effect (no |lambda|
terms), minimum of the cycle excluded (+-6 CR around CR 2223), mixed model (random cell intercept), unconstrained
contrast with HAC errors, adequacy against the generator range, note tests 2, 3 and 4, BIC.

    .venv/bin/python scripts/eq8_hmi_r1_observed.py selftest
    .venv/bin/python scripts/eq8_hmi_r1_observed.py observed --out results/EQ8_HMI/R1/OBSERVED
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "python")]
import eq8_hmi_r1 as E  # noqa: E402  (frozen runner, stage A)

STAGE_B = E.OUT / "FREEZE_STAGE_B.json"
POWER = E.OUT / "POWER"
META = "/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv"
CYCLE_MIN_CR, MIN_GUARD = 2223, 6
SENS_WINDOWS = (3, 5, 11, 15)


# ----------------------------------------------------------------------------- gates and response

def verify_stage_a_listed():
    """Stage-A fingerprints of every file listed in the receipt (this module is fingerprinted by stage B instead)."""
    rec = json.loads(E.STAGE_A.read_text())
    bad = [f for f, h in rec["sha256"].items() if not os.path.isfile(f) or E.sha(f) != h]
    if bad:
        raise SystemExit(f"observed fit refused: stage-A fingerprints differ {bad}")
    return rec


def verify_stage_b():
    if not STAGE_B.is_file():
        raise SystemExit("observed fit refused: no stage-B freeze receipt")
    rec = json.loads(STAGE_B.read_text())
    bad = [f for f, h in rec["sha256"].items() if not os.path.isfile(f) or E.sha(f) != h]
    if bad or os.path.relpath(__file__) not in rec["sha256"]:
        raise SystemExit(f"observed fit refused: stage-B fingerprints differ {bad} or this module is not fingerprinted")
    return rec


def read_response(regions):
    """Observed region response e_i = d_i cos(lambda_i) sin(gamma_i) H_i in Mm (protocol, Risposte), plus the checks.
    Called only from observed() after both receipts are verified."""
    cols = ["HARPNUM", "T_REC", "tilt_deg", "hale_sign", "joy_residual_deg"]
    cat = pd.read_csv(E.CATALOG, usecols=cols)
    m = regions[["HARPNUM", "T_REC"]].merge(cat, on=["HARPNUM", "T_REC"], how="left", validate="one_to_one")
    lat = regions.lat_mean_deg.to_numpy()
    gamma = np.sign(lat) * np.degrees(np.arcsin(np.sin(np.radians(m.tilt_deg.to_numpy()))))
    d_mm = regions.d_cm.to_numpy() / 1e8
    e = d_mm * np.cos(np.radians(lat)) * np.sin(np.radians(gamma)) * m.hale_sign.to_numpy()
    if not np.isfinite(e).all():
        raise SystemExit("observed fit stopped: non-finite response")
    return dict(e=e, e_shape=np.cos(np.radians(lat)) * np.sin(np.radians(gamma)) * m.hale_sign.to_numpy(),
                joy_res=m.joy_residual_deg.to_numpy())


# ----------------------------------------------------------------------------- verdicts from a power summary

def verdicts(r, summ):
    thr = summ["thresholds"]
    prof = np.asarray(r["tau_profile"])
    inside = prof <= thr["tau"]
    segs, cur = [], None
    for i, ok in enumerate(inside):
        if ok and cur is None:
            cur = [i, i]
        elif ok:
            cur[1] = i
        elif cur is not None:
            segs.append(cur)
            cur = None
    if cur is not None:
        segs.append(cur)
    identified = bool(r["tau_defined"] and segs and all(s[0] > 0 and s[1] < len(prof) - 1 for s in segs))
    detect = r["detect"] > thr["detect"]
    form2 = bool(detect and r["form2"] > thr["form2"] and r["s0"] > thr["s0"] and identified)
    out = dict(detect=bool(detect), tau=r["tau"], tau_identified=identified,
               tau_set_days=[[E.TAU_GRID[a], E.TAU_GRID[b]] for a, b in segs], delta=r["delta"],
               form2=form2 if summ["form2_specificity"]["form2_claimable"] else None,
               form2_reading=("forma (2) sostenuta" if form2 and summ["form2_specificity"]["form2_claimable"] else
                              "dinamica rilevata, forma non distinta" if detect else "dinamica non rilevata"),
               pred1=bool(r["pred1"] > thr["pred1"]), eq19=bool(r["eq19"] > thr["eq19"]))
    excl = {}
    for m in E.MARGINS:
        if not summ["margins_declarable"][str(m)]["declarable"]:
            excl[str(m)] = "insensibile a m"
        else:
            excl[str(m)] = ("soppressione >= m esclusa" if r["margins"][m] > thr["margin"][str(m)] and r["delta"] < m
                            else "non esclusa")
    out["margins"] = excl
    return out


def adequacy_check(r, reps):
    """Observed residual statistics against the range of the generator replicates (central null and dynamic)."""
    out = {}
    for model in ("M1", "M2"):
        sd = [x["adequacy"][model]["sd_cell"] for x in reps if x.get("adequacy")]
        ar = [x["adequacy"][model]["ar1_cell"] for x in reps if x.get("adequacy") and x["adequacy"][model]["ar1_cell"] is not None]
        o = r["adequacy"][model]
        ok = bool(min(sd) <= o["sd_cell"] <= max(sd) and (o["ar1_cell"] is None or min(ar) <= o["ar1_cell"] <= max(ar)))
        out[model] = dict(observed=o, generator_sd=[min(sd), max(sd)], generator_ar1=[min(ar), max(ar)], within=ok)
    out["calibrated"] = bool(all(v["within"] for v in out.values()))
    return out


# ----------------------------------------------------------------------------- descriptive pieces

def hac_contrast(y, lv, P, lag):
    """Unconstrained linear contrast: y ~ C + T^2 + rate^2 (weighted); effect of rate^2 from its Q1 to Q3 at fixed T, with
    Bartlett HAC errors on per-CR sums of score contributions (N and S together)."""
    t2, rate = E.u_columns(P)
    rs = (rate / E.RATE_SCALE) ** 2
    X = np.column_stack([lv.C, t2[0], rs])
    sw = lv.sw
    Xw, yw = X * sw[:, None], y * sw
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    u = yw - Xw @ beta
    bread = np.linalg.pinv(Xw.T @ Xw)
    s = pd.DataFrame(Xw * u[:, None]).groupby(lv.cr).sum()
    s = s.reindex(range(int(lv.cr.min()), int(lv.cr.max()) + 1), fill_value=0.0).to_numpy()
    meat = s.T @ s
    for k in range(1, lag + 1):
        g = s[k:].T @ s[:-k]
        meat += (1 - k / (lag + 1)) * (g + g.T)
    V = bread @ meat @ bread
    q1, q3 = np.quantile(np.abs(rate), [0.25, 0.75])
    dq = ((q3 / E.RATE_SCALE) ** 2 - (q1 / E.RATE_SCALE) ** 2)
    est = float(beta[-1] * dq)
    se = float(np.sqrt(V[-1, -1]) * dq)
    return dict(contrast=est, se=se, ci95=[est - 1.96 * se, est + 1.96 * se], lag=lag)


def mixed_model(y, lv, P, fits):
    """Random cell intercept (sensitivity of R1): Gaussian profile likelihood over the variance ratio on a grid, M1 and M2
    denominators fixed at their fixed-effects fits; GLS for the composition."""
    key = pd.Series(lv.cr.astype(str)) + lv.hemisphere
    codes = pd.factorize(key)[0]
    out = {}
    for name in ("M1", "M2"):
        s, params, beta, extra = fits[name]
        D = E.denominator(name, params, extra, P)
        X = lv.C / D[:, None]
        best = None
        for lam in (0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0):
            # whiten each cell: V = I/w + lam 11' (relative to the residual variance)
            ll, xs, ys = 0.0, [], []
            for c in np.unique(codes):
                idx = codes == c
                Vc = np.diag(1 / lv.w[idx]) + lam * np.ones((idx.sum(), idx.sum()))
                L = np.linalg.cholesky(Vc)
                xs.append(np.linalg.solve(L, X[idx]))
                ys.append(np.linalg.solve(L, y[idx]))
                ll -= np.log(np.diag(L)).sum()
            Xs, ys_ = np.vstack(xs), np.concatenate(ys)
            b, *_ = np.linalg.lstsq(Xs, ys_, rcond=None)
            r = ys_ - Xs @ b
            n = len(ys_)
            ll += -0.5 * n * np.log(r @ r / n)
            if best is None or ll > best[0]:
                best = (ll, lam, float(r @ r))
        out[name] = dict(loglik=best[0], var_ratio=best[1])
    out["delta_loglik_M2_minus_M1"] = out["M2"]["loglik"] - out["M1"]["loglik"]
    return out


def note_test2(y, lv, P):
    """Note test 2 (descriptive): four HMI phases per hemisphere and |rate| quartiles at fixed T quartile."""
    T, rate = P["T0"].to_numpy(), P[f"R{E.W}"].to_numpy()
    df = pd.DataFrame(dict(y=y, w=lv.w, T=T, r=rate, h=lv.hemisphere, c=lv.cycle))
    q = df.groupby(["h", "c"]).T.transform(lambda s: s.rank(pct=True))
    df["phase"] = np.select([q > 0.75, q < 0.25, df.r > 0, df.r < 0], ["massimo", "minimo", "salita", "discesa"], "altro")
    by_phase = {f"{h}{c}_{p}": float(np.average(g.y, weights=g.w)) for (h, c, p), g in df.groupby(["h", "c", "phase"])}
    df["tq"] = pd.qcut(df["T"], 4, labels=False)
    df["rq"] = df.groupby("tq").r.transform(lambda s: pd.qcut(s.abs(), 4, labels=False, duplicates="drop"))
    grid = {f"T{int(a)}_R{int(b)}": float(np.average(g.y, weights=g.w)) for (a, b), g in df.dropna().groupby(["tq", "rq"])}
    return dict(by_phase=by_phase, by_T_and_rate_quartile=grid)


def note_test4(y, lv, P):
    """Note test 4 (descriptive): N-S pairs in the same CR; does the hemisphere with larger |rate| have lower efficiency?"""
    rate = np.abs(P[f"R{E.W}"].to_numpy())
    df = pd.DataFrame(dict(y=y, w=lv.w, r=rate, h=lv.hemisphere, cr=lv.cr))
    df["yw"] = df.y * df.w
    g = df.groupby(["cr", "h"]).agg(yw=("yw", "sum"), w=("w", "sum"), r=("r", "mean"))
    cell = pd.DataFrame({"e": g.yw / g.w, "r": g.r}).unstack("h").dropna()
    conc = ((cell[("r", "N")] > cell[("r", "S")]) == (cell[("e", "N")] < cell[("e", "S")])).sum()
    return dict(pairs=int(len(cell)), concordant=int(conc))


def note_test3(joy_res, lv, P):
    """Note test 3 (secondary): Joy residual out of block with composition + T, + chi_s, + T + chi_s; also by phase.
    Threshold: the stage-B receipt fixes it (calibrated on the frozen generator); here only the statistics."""
    Ts, Rs = E.signed_columns(lv, P)
    T = P["T0"].to_numpy() / E.T_SCALE
    designs = {"T": np.column_stack([lv.C, T]), "chi": np.column_stack([lv.C, Rs]), "T_chi": np.column_stack([lv.C, T, Rs])}

    def oob(mask):
        out = {k: 0.0 for k in designs}
        guard = max(3, (E.W - 1) // 2)
        for b in np.unique(lv.block[mask]):
            test = mask & (lv.block == b)
            lo, hi = E.BLOCK_ORIGIN + E.BLOCK * b, E.BLOCK_ORIGIN + E.BLOCK * b + E.BLOCK - 1
            train = mask & ((lv.cr < lo - guard) | (lv.cr > hi + guard))
            for k, X in designs.items():
                beta = E.sse_for(np.ones(len(joy_res)), joy_res, lv, train, X)[1]
                out[k] += float(np.sum(lv.w[test] * (joy_res[test] - X[test] @ beta) ** 2))
        return dict(gain_chi_over_T=1 - out["chi"] / out["T"], gain_Tchi_over_T=1 - out["T_chi"] / out["T"])

    rate = P[f"R{E.W}"].to_numpy()
    ok = np.isfinite(joy_res)
    return dict(all=oob(ok), rise=oob(ok & (rate > 0)), decline=oob(ok & (rate < 0)))


def bic(sse, n_cr, k):
    return float(n_cr * np.log(sse / n_cr) + k * np.log(n_cr))


# ----------------------------------------------------------------------------- T_sharp with own family / cell excluded

def sharp_daily(family_of):
    """Daily SHARP USFLUX per HARP at the record nearest 12:00 TAI within +-6 h, |LON_FWT| <= 60, |LAT_FWT| <= 40."""
    rows = []
    for f in sorted(glob.glob(META)):
        d = pd.read_csv(f, usecols=["HARPNUM", "T_REC", "LAT_FWT", "LON_FWT", "USFLUX"])
        d = d[(d.LON_FWT.abs() <= 60) & (d.LAT_FWT.abs() <= 40) & np.isfinite(d.USFLUX)]
        t = pd.to_datetime(d.T_REC.str[:19], format="%Y.%m.%d_%H:%M:%S")
        d = d.assign(day=t.dt.floor("D"), dist=(t - t.dt.floor("D") - pd.Timedelta(hours=12)).abs())
        d = d[d.dist <= pd.Timedelta(hours=6)].sort_values("dist").drop_duplicates(["HARPNUM", "day"])
        rows.append(d)
    d = pd.concat(rows)
    d["h"] = np.where(d.LAT_FWT >= 0, "N", "S")
    d["family"] = d.HARPNUM.map(family_of).fillna(-d.HARPNUM).astype(int)
    jd = d.day.map(pd.Timestamp.to_julian_date) + 0.5
    d["cr"] = np.floor((jd - E.CR_EPOCH_JD) / E.CR_SYNODIC).astype(int)
    return d


def tsharp_raw(daily, drop_families=()):
    """Per-hemisphere CR means of the daily sum, without the given families (days without any record are missing)."""
    days = daily.groupby(["h", "day", "cr"]).size().rename("n").reset_index()
    keep = daily[~daily.family.isin(drop_families)]
    s = keep.groupby(["h", "day", "cr"]).USFLUX.sum().rename("s").reset_index()
    tot = days.merge(s, on=["h", "day", "cr"], how="left").fillna({"s": 0.0})
    out = {}
    for h in ("N", "S"):
        g = tot[tot.h == h].groupby("cr").s.mean() / 1e21  # 1e21 Mx, a fixed unit before the transform
        out[h] = g.reindex(range(int(g.index.min()), int(g.index.max()) + 1))
    return out


def tsharp_predictors(lv, daily, groups):
    """Predictors with T_sharp: rows grouped by the families to drop (own family for R1, all families of the cell for C2)."""
    P = pd.DataFrame(index=range(len(lv.cr)), columns=E.predictor_table(tsharp_raw(daily), lv.hemisphere[:1], lv.x[:1]).columns,
                     dtype=float)
    for fams, idx in groups.items():
        raw = tsharp_raw(daily, fams)
        P.iloc[idx] = E.predictor_table(raw, lv.hemisphere[idx], lv.x[idx]).to_numpy()
    return P


# ----------------------------------------------------------------------------- the full analysis

def analyse(y_reg, resp, S, summ, reps, variant_label):
    """All analyses on one response; S = runner setup (regions, raw, lv, ref)."""
    out = {}
    lvR, lvC = S["lv"]["R1"], S["lv"]["C2"]
    for level, lv in (("R1", lvR), ("C2", lvC)):
        P = lv.predictors(S["raw"])
        y = lv.aggregate(y_reg)
        r = E.procedure(y, lv, P, S["ref"], with_cv=True)
        res = dict(fit={k: v for k, v in r.items() if k not in ("tau_profile",)}, tau_profile=r["tau_profile"])
        if summ.get(level):
            res["verdicts"] = verdicts(r, summ[level])
            res["adequacy"] = adequacy_check(r, reps.get(level, []))
        fits = E.fit_models(y, lv, P, np.ones(len(y), bool))
        n_cr = len(np.unique(lv.cr))
        res["bic"] = {k: bic(fits[k][0], n_cr, kk) for k, kk in (("M1", 1), ("M2", 2), ("M3", 2), ("M4", 3), ("M5", 2))}
        res["hac_contrast"] = hac_contrast(y, lv, P, max(12, E.W - 1))
        res["note_test2"] = note_test2(y, lv, P)
        res["note_test4"] = note_test4(y, lv, P)
        if level == "R1":
            res["mixed_model"] = mixed_model(y, lv, P, fits)
            res["note_test3"] = note_test3(resp["joy_res"], lv, P)
            # weights and total effect, minimum of the cycle excluded
            w0, sw0, C0 = lv.w.copy(), lv.sw.copy(), lv.C
            for lab, w in (("unweighted", np.ones_like(w0)), ("sqrt_phi", np.sqrt(w0))):
                lv.w, lv.sw = w, np.sqrt(w)
                res[f"weights_{lab}"] = E.procedure(y, lv, P, S["ref"], with_cv=False)
            lv.w, lv.sw = w0, sw0
            lv.C = lv.Ctotal
            res["total_effect"] = E.procedure(y, lv, P, S["ref"], with_cv=False)
            lv.C = C0
            res["shape_only_response"] = E.procedure(resp["e_shape"], lv, P, S["ref"], with_cv=False)
        out[level] = res
    out["variant"] = variant_label
    return out


def windows(y_reg, S):
    """Other windows w = 3, 5, 11, 15 (descriptive; thresholds are calibrated only for w = 7)."""
    out = {}
    w7 = E.W
    for w in SENS_WINDOWS:
        E.W = w
        lv = S["lv"]["R1"]
        out[str(w)] = E.procedure(y_reg, lv, lv.predictors(S["raw"]), S["ref"], with_cv=True)
    E.W = w7
    return out


def load_summary(scale):
    summ, reps = {}, {}
    for level in ("R1", "C2"):
        p = POWER / f"POWER_{level}_{scale}.json"
        if p.is_file():
            summ[level] = json.loads(p.read_text())
            rows = [json.loads(l) for l in (POWER / f"REPLICATES_{level}_{scale}.jsonl").read_text().splitlines()]
            reps[level] = [r for r in rows if r["phase"] == "ver" and r["variant"] == {}
                           and r["truth"]["kind"] in ("M0", "M1", "M2")]
    return summ, reps


def observed(out):
    E.set_scale("sqrt")
    E.setup()
    verify_stage_a_listed()
    verify_stage_b()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    S = E.SETUP
    resp = read_response(S["regions"])
    res = {}
    summ, reps = load_summary("sqrt")
    res["A_primary"] = analyse(resp["e"], resp, S, summ, reps, "A (T = sqrt T_syn), primaria")
    res["A_windows"] = windows(resp["e"], S)
    # variant B (descriptive), integral proxy (descriptive)
    for lab, scale, proxy in (("B_direct", "direct", "masked"), ("A_integral", "sqrt", "integral")):
        E.set_scale(scale)
        E.SETUP.clear()
        E.setup(proxy)
        S2 = E.SETUP
        resp2 = read_response(S2["regions"])
        s2, r2 = load_summary(scale) if proxy == "masked" else ({}, {})
        res[lab] = analyse(resp2["e"], resp2, S2, s2, r2, f"{lab} (descrittiva)")
    # T_sharp sensitivity (own family / cell excluded), variant A, masked sample
    E.set_scale("sqrt")
    E.SETUP.clear()
    E.setup()
    S = E.SETUP
    cat = pd.read_csv(E.CATALOG, usecols=["HARPNUM", "family_id"])
    daily = sharp_daily(dict(zip(cat.HARPNUM, cat.family_id)))
    regs = S["regions"]
    fam = regs.family_id.to_numpy()
    lvR = S["lv"]["R1"]
    groups = {}
    for i, f in enumerate(fam):
        groups.setdefault((int(f),), []).append(i)
    P_sh = tsharp_predictors(lvR, daily, groups)
    ok = P_sh.notna().all(axis=1).to_numpy()
    res["A_tsharp_R1"] = dict(n=int(ok.sum()), fit=E.procedure(resp["e"][ok], _subset(lvR, ok), P_sh[ok].reset_index(drop=True),
                                                               S["ref"], with_cv=False))
    (out / "OBSERVED.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("observed fit written:", out / "OBSERVED.json")


def _subset(lv, mask):
    """Shallow copy of an R1 level restricted to `mask` (rows, weights, composition, blocks)."""
    import copy
    s = copy.copy(lv)
    for a in ("x", "w", "sw", "C", "Ctotal", "cr", "hemisphere", "cycle", "block"):
        setattr(s, a, getattr(lv, a)[mask])
    s.rows = lv.rows[mask].reset_index(drop=True)
    return s


# ----------------------------------------------------------------------------- selftest (synthetic only)

def selftest():
    import eq8_hmi_r1_observed as me
    trap = lambda *a, **k: (_ for _ in ()).throw(AssertionError("observed response read in selftest"))  # noqa: E731
    me.read_response, real = trap, read_response
    try:
        E.set_scale("sqrt")
        S = E.setup()
        rng = np.random.default_rng(7)
        truth = {"kind": "M2", "delta": 0.3}
        e, _ = E.simulate(rng, S["regions"], S["raw"], S["Pstar"], truth, {}, S["ref"])
        joy = rng.standard_normal(len(e)) * 20
        resp = dict(e=e, e_shape=e / (S["regions"].d_cm.to_numpy() / 1e8), joy_res=joy)
        # a fake summary with permissive thresholds, to exercise the verdict logic
        fake = {lv: dict(thresholds=dict(detect=1e-8, form2=1e-8, s0=1e-8, pred1=1e-8, eq19=1e-8, tau=0.05,
                                         margin={str(m): 0.0 for m in E.MARGINS}),
                         margins_declarable={str(m): dict(declarable=(m != 0.05)) for m in E.MARGINS},
                         form2_specificity=dict(form2_claimable=True)) for lv in ("R1", "C2")}
        fake_reps = {lv: [dict(adequacy={k: dict(sd_cell=v, ar1_cell=0.1 * v) for k in ("M1", "M2")}) for v in (0.0, 1e9)]
                     for lv in ("R1", "C2")}
        res = analyse(e, resp, S, fake, fake_reps, "selftest")
        v = res["R1"]["verdicts"]
        assert v["margins"]["0.05"] == "insensibile a m", v["margins"]
        assert v["form2_reading"] in ("forma (2) sostenuta", "dinamica rilevata, forma non distinta", "dinamica non rilevata")
        assert res["R1"]["adequacy"]["calibrated"] is True
        assert "M2" in res["R1"]["mixed_model"] and res["R1"]["note_test4"]["pairs"] > 0
        assert set(res["R1"]["note_test3"]) == {"all", "rise", "decline"}
        hc = res["R1"]["hac_contrast"]
        assert hc["se"] > 0 and hc["ci95"][0] < hc["contrast"] < hc["ci95"][1]
        # verdict segments: an interval touching the grid edge is not identified
        r = dict(tau_profile=[0.0] * len(E.TAU_GRID), tau_defined=True, detect=1, form2=1, s0=1, tau=0, delta=0.1,
                 pred1=0, eq19=0, margins={m: 0.0 for m in E.MARGINS})
        assert verdicts(r, fake["R1"])["tau_identified"] is False
        prof = [1.0] * len(E.TAU_GRID)
        prof[5] = prof[6] = 0.0
        r["tau_profile"] = prof
        assert verdicts(r, fake["R1"])["tau_identified"] is True
        # gates: no stage-B receipt -> refused before any response is read
        if not STAGE_B.is_file():
            try:
                verify_stage_b()
                raise AssertionError("stage-B gate did not refuse")
            except SystemExit:
                pass
        print("selftest passed")
    finally:
        me.read_response = real


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["selftest", "observed"])
    p.add_argument("--out", default=str(E.OUT / "OBSERVED"))
    a = p.parse_args()
    if a.mode == "selftest":
        selftest()
    else:
        observed(a.out)


if __name__ == "__main__":
    main()
