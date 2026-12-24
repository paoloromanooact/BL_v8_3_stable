#!/usr/bin/env python3
"""Equation (8), step A-T: Bayesian calibration of the two forms of Eq. (8) (M0 no quenching, M1 = form 1, M2 = form 2 with
tau) with T from the monthly SSN (version 01b) and from the sunspot areas (version 09), on the HMI BL efficiency of step A.
Rules: docs/PROTOCOL_EQ8_AT.md (draft: docs/PROTOCOL_EQ8_AT_DRAFT.md, rev. 3, Codex ACCETTO). POST HOC (the observed Bayes
factors of 01b and 09 are known from section 6.6 of the report).

Step A (scripts/eq8_a_bayes.py) is imported UNCHANGED: likelihood with fixed noise, priors, grids, integration, E-b
generator mechanics, calibration summary and reading rules. Only the toroidal proxy changes (as scripts/eq8_a_all_T.py).
Per proxy: 7 fixed truths x 1000 replicates (false favours, discrimination, tau coverage and identifiability, O3), the
mixture (i) in the form of the model (per level, beta fixed by projecting the E-b mean signal), the mixture (ii) with the
E-b generator, then CALIBRATION_AT_<proxy>.json written BEFORE the observed Bayes factors are computed.

Run from the BL repository root.
  selftest                                  checks (reads the observed response only to reproduce published values)
  timing                                    setup, precomputation, cost per replicate with and without the (a, b) profile
  freeze --approval "<text>"                freeze receipt (protocol docs/PROTOCOL_EQ8_AT.md must exist)
  run [--procs N]                           calibration -> CALIBRATION_AT_*.json -> response -> readings -> SUMMARY_AT.json
  run --dry-synthetic --out DIR [--limit K] dry run: synthetic response, test seeds, output outside results/
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse  # noqa: E402
import fcntl  # noqa: E402
import json  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eq8_a_bayes as A  # noqa: E402
import eq8_a_all_T as AT  # noqa: E402
import eq8_bic_tau_versions as BV  # noqa: E402
import eq8_figures_nota as F  # noqa: E402
import eq8_tau_probabilities as TP  # noqa: E402

E, EB = A.E, A.EB
YEAR = A.YEAR

PROTOCOL = Path("docs/PROTOCOL_EQ8_AT.md")
OUT = Path("results/EQ8_AT")
S5_DIR = Path("results/EQ8_SSN/S5_LONG")
PROXIES = {"01b": "01b_SSN_mensile_segno_dopo_SG", "09": "09_aree"}
EXPECTED_N = {"01b": {"C2": 254, "R1": 1931}, "09": {"C2": 125, "R1": 920}}
EXPECTED_TAU_YR = {"01b": (2.7514, 3.6366), "09": (1.4285, 1.8829)}         # Codex, round 1 of the protocol review
EXPECTED_NOPRED_IN_C2 = {"01b": 2, "09": 3}                                  # idem
TRUTHS = A.TRUTHS["hmi"]                     # M0, M1, M2 0.2, M2 0.3, M2fix 1 yr, M0 fam, M1 fam (protocol section 3)
N_SIM = A.N_SIM                              # 1000 per truth
N_MIX = 3000
SEED0, DRY0, STRIDE = 45_500_000, 92_500_000, 50_000
OFF_MIX1 = {"R1": 10_000, "C2": 30_000}
OFF_MIX2 = 20_000
DRY_RESPONSE_SEED = 92_590_000
WIDTH_RATIO, MED_TOL = 0.5, 0.15            # identifiability (protocol section 5)
JOINT_MIN, COV_LO, COV_HI, COV_NMIN = 0.80, 0.80, 0.90, 50
TAU_TRUTHS = [i for i, t in enumerate(TRUTHS) if t["kind"] in ("M2", "M2fix")]

P = {}                                       # per-proxy state (filled by setup)
G = {}                                       # generator constants on the 1938 original R1 rows


# ----------------------------------------------------------------------------- proxies and levels

def proxy_series(short):
    """The two versions exactly as scripts/eq8_figures_nota.t_versions() builds them (checked in the selftest)."""
    if short == "01b":
        s = F.s1_series()
        d = pd.DataFrame(dict(key=(s.date.dt.year * 12 + s.date.dt.month).to_numpy(), hemisphere=s.channel.to_numpy(),
                              year=s.year.to_numpy(), T=s.T_after.to_numpy(),
                              Tdot_per_year=s.Tdot_after_per_day.to_numpy() * 365.25))
        return d, "mese"
    ar, _ = F._t_areas()
    d = pd.DataFrame(dict(key=ar.cr, hemisphere=ar.hemisphere, year=F.year_of_cr_bl(ar.cr), T=ar["T"],
                          Tdot_per_year=ar.Tdot_per_day * 365.25, cyc=ar.cyc))
    return d, "rotazione"


def setup(profiles=True):
    """Step A setup (stage hmi), then per proxy: T and Tdot at the rows (predictors_for), the masked levels of
    eq8_a_all_T.version_data (reference on |T|), the truth constants and the precomputations."""
    S = A.setup("hmi")
    P.clear()
    R = S["rows"].assign(phi_tilde=S["rows"].phi_mx, lat=S["rows"].lat_mean_deg, CR=S["rows"].cr, phi=S["rows"].phi_mx)
    gen = S["gen"]
    G.update(R=R, mu0=EB.mean_signal(R, gen), sigma=EB.sigma_of(R, gen), phi=R.phi.to_numpy(),
             keys=R.CR.to_numpy() * 2 + (R.hemisphere.to_numpy() == "S"),
             hidx=np.where(R.hemisphere.to_numpy() == "N", 0, 1), cidx=R.CR.to_numpy() - 1890)
    G["fam_codes"], G["fam_inv"] = np.unique(S["family"], return_inverse=True)
    for short, name in PROXIES.items():
        d, unit = proxy_series(short)
        T, Rt = {}, {}
        for k in ("R1", "C2"):
            T[k], Rt[k] = BV.predictors_for(d, unit, S["lv"][k])
        lev = {}
        ref = None
        for level in ("R1", "C2"):
            dv, ok, ref = AT.version_data(S, T, Rt, level)
            lev[level] = dict(d=dv, ok=ok)
        t_med2 = (ref["T_med"] / E.T_SCALE) ** 2
        a1 = (1 / 0.9 - 1) / t_med2
        taus = {t["delta"]: E.tau_for(t["delta"], a1, ref) for t in TRUTHS if t["kind"] == "M2"}
        mu0 = {"R1": G["mu0"][lev["R1"]["ok"]], "C2": S["lv"]["C2"].aggregate(G["mu0"])[lev["C2"]["ok"]]}
        for level in ("R1", "C2"):
            dv = lev[level]["d"]
            lev[level]["beta"] = np.linalg.lstsq(dv.C, mu0[level], rcond=None)[0]   # mixture (i): fixed beta
        bad = ~(np.isfinite(T["R1"]) & np.isfinite(Rt["R1"]))          # rows without T or Tdot: D_truth = 1
        t2_full = np.where(bad, 0.0, (np.nan_to_num(T["R1"]) / E.T_SCALE) ** 2)
        r_full = np.where(bad, 0.0, np.nan_to_num(Rt["R1"]) / E.T_SCALE)
        P[short] = dict(name=name, series=d, unit=unit, T=T, R=Rt, lev=lev, ref=ref, a1=a1, taus=taus, t_med2=t_med2,
                        t2_full=t2_full, r_full=r_full)
    return S


def precompute(profiles=True):
    th = A.S["theta"]
    for short in P:
        for level in ("R1", "C2"):
            lv = P[short]["lev"][level]
            lv["pre"] = A.Precomp(lv["d"], th, A.model_gs(lv["d"]))
            if profiles:
                a, b = A.ab_axes(lv["d"])
                lv["ab"] = (a, b, A.Precomp(lv["d"], th, [A.g_of(lv["d"], ai, b=bj) for ai in a for bj in b]))


# ----------------------------------------------------------------------------- generator and truths

def truth_D(short, truth):
    """D on the 1938 original R1 rows with T and Tdot of the proxy (D = 1 where the proxy is missing)."""
    p = P[short]
    if truth["kind"] == "M0":
        return np.ones(len(p["t2_full"]))
    tau = truth["tau_days"] if truth["kind"] == "M2fix" else (p["taus"][truth["delta"]] if truth["kind"] == "M2" else 0.0)
    return 1 + p["a1"] * (p["t2_full"] + (tau * p["r_full"]) ** 2)


def gen_y(rng, D, family):
    """E-b generator, same draws and order as eq8_a_bayes.synthetic: mu0 / D + recentred sigma eps + cell AR(1) u
    (+ family term). Checked equal to A.synthetic in the selftest."""
    gen = A.S["gen"]
    eps = rng.standard_normal(len(G["mu0"]))
    z = rng.standard_normal((2, 2400 - 1890 + 1))
    u_grid = np.sqrt(gen["cell"]["v"]) * EB.ar1_unit(z, gen["cell"]["phi"])
    u = u_grid[G["hidx"], G["cidx"]]
    reg = EB.recentre(G["sigma"] * eps, G["phi"], G["keys"])
    y = G["mu0"] / D + reg + u
    if family:
        f = rng.standard_normal(len(G["fam_codes"])) * np.sqrt(gen["cell"]["v"] / 2)
        y = y + f[G["fam_inv"]]
    return y


def level_values(y_r1, level):
    return y_r1 if level == "R1" else A.S["lv"]["C2"].aggregate(y_r1)


def seed_of(short, kind, i, r, dry):
    base = (DRY0 if dry else SEED0) + STRIDE * list(PROXIES).index(short)
    if kind == "truth":
        return base + 1000 * i + r
    if kind == "mix1":
        return base + OFF_MIX1[i] + r
    return base + OFF_MIX2 + r


def mixture_draw(rng):
    """Model 1/3 each, drop c ~ U(0, 0.5), log10 tau ~ U(log10 0.1, log10 5) years: always all three draws."""
    m = int(rng.integers(3))
    c = float(rng.uniform(0.0, A.PRIORS_C["primary"]))
    lo, hi = np.log10(A.PRIORS_TAU["primary"][0]), np.log10(A.PRIORS_TAU["primary"][1])
    tau_days = float(10 ** rng.uniform(lo, hi) * YEAR)
    return m, c, tau_days


# ----------------------------------------------------------------------------- analysis of one dataset

def ab_profile_pre(y, d, ab):
    """eq8_a_bayes.ab_profile with the (a, b) bases precomputed once per level (same output; checked in the selftest)."""
    a, b, pre = ab
    pl = pre.ll(y, profiled=True).reshape(len(a), len(b))
    m = pl.max()
    i, j = np.unravel_index(np.argmax(pl), pl.shape)
    inside = pl >= m - 3.0
    edges = bool(inside[0, :].any() or inside[:, 0].any() or inside[-1, :].any() or inside[:, -1].any())
    out = dict(a_max=float(a[i]), b_max_days2=float(b[j]), ll_max=float(m), ll_M0_minus_max=float(pl[0, 0] - m),
               ll_M1_axis_minus_max=float(pl[:, 0].max() - m), set_touches_axes_or_limits=edges)
    out["sqrt_b_over_a_years"] = (float(np.sqrt(b[j] / a[i]) / YEAR) if (not edges and a[i] > 0) else None)
    out["delta_at_max"] = A.delta_ab(a[i], b[j], d.ref)
    return out


def tau_all(l2):
    """Per tau prior (cmax = 0.5, as step A's tau_sensitivity): quantiles 5-50-95 % of posterior and prior, and
    P(tau > 1 yr) posterior and prior (eq8_tau_probabilities.posterior_tau, the builder of section 6.6)."""
    out = {}
    for k, v in A.PRIORS_TAU.items():
        q = A.tau_posterior(l2, A.PRIORS_C["primary"], v)
        tp = TP.posterior_tau(l2, A.PRIORS_C["primary"], v)[0]
        out[k] = dict(posterior_years=q["posterior_years"], prior_years=q["prior_years"], median_yr=tp["median_yr"],
                      ci90_yr=tp["ci90_yr"], P_tau_gt_1yr=tp["P_tau_gt_1yr"], prior_P_tau_gt_1yr=tp["prior_P_tau_gt_1yr"])
    return out


def identification(taus, prof):
    """Protocol section 5: (1) for each tau prior, 5-95 % posterior width in log10 tau <= 0.5 x 0.9 x log10(max/min) of
    that prior; (2) posterior medians under short, long, wide within 0.15 dex of the posterior median under the primary;
    (3) the (a, b) set {Delta log L <= 3} touches neither axes nor grid limits."""
    c1 = {}
    for k, (lo, hi) in A.PRIORS_TAU.items():
        q = taus[k]["posterior_years"]
        c1[k] = bool(np.log10(q["q95"]) - np.log10(q["q05"]) <= WIDTH_RATIO * 0.9 * np.log10(hi / lo) + 1e-12)
    m0 = np.log10(taus["primary"]["posterior_years"]["q50"])
    c2 = {k: bool(abs(np.log10(taus[k]["posterior_years"]["q50"]) - m0) <= MED_TOL + 1e-12)
          for k in ("short", "long", "wide")}
    c3 = (not prof["set_touches_axes_or_limits"]) if prof is not None else None
    ok = all(c1.values()) and all(c2.values()) and bool(c3)
    return dict(identified=bool(ok), width_ok=c1, median_ok=c2, profile_ok=c3)


def analyse_masked(short, level, y, profile=True):
    """Primary-prior Bayes factors and P(M | y), tau posteriors under the four tau priors, drop posterior; the (a, b)
    profile and the identifiability rule only after selection (log10 BF21 > 1)."""
    lv = P[short]["lev"][level]
    l0, l1, l2 = A.surfaces(lv["pre"].ll(y))
    ev = A.evidences(l0, l1, l2, A.PRIORS_C["primary"], A.PRIORS_TAU["primary"])
    e = np.array([ev["M0"], ev["M1"], ev["M2"]])
    pm = np.exp(e - e.max())
    pm /= pm.sum()
    taus = tau_all(l2)
    rec = dict(bf=A.bayes_factors(ev), P=pm.tolist(), drop_q50=A.drop_posterior(l1)["q50"],
               tau={k: dict(v["posterior_years"], P_gt_1yr=v["P_tau_gt_1yr"]) for k, v in taus.items()})
    rec["selected"] = bool(rec["bf"]["log10_BF21"] > A.STRONG)
    if rec["selected"] and profile:
        prof = ab_profile_pre(y, lv["d"], lv["ab"])
        rec["ident"] = identification(taus, prof)
        rec["profile_touches"] = prof["set_touches_axes_or_limits"]
    return rec


def tau_true_days(short, truth):
    if truth["kind"] == "M2fix":
        return truth["tau_days"]
    if truth["kind"] == "M2":
        return P[short]["taus"][truth["delta"]]
    return None


def one_task(task):
    """('truth', short, i, r, dry) -> rows for R1 and C2; ('mix1', short, level, r, dry); ('mix2', short, None, r, dry)."""
    kind, short, i, r, dry = task
    seed = seed_of(short, kind, i, r, dry)
    rng = np.random.default_rng(seed)
    out = []
    if kind == "truth":
        t = TRUTHS[i]
        y = gen_y(rng, truth_D(short, t), bool(t.get("family")))
        for level in ("R1", "C2"):
            yy = level_values(y, level)[P[short]["lev"][level]["ok"]]
            rec = analyse_masked(short, level, yy)
            out.append(dict(proxy=short, kind=kind, truth=A.truth_name(t), r=r, seed=seed, level=level,
                            tau_true_days=tau_true_days(short, t), **rec))
    elif kind == "mix1":
        level = i
        lv = P[short]["lev"][level]
        d = lv["d"]
        m, c, tau = mixture_draw(rng)
        a = A.a_of_c(c, d.t2_med) if m > 0 else 0.0
        g = A.g_of(d, a, tau if m == 2 else 0.0)
        y = (d.C @ lv["beta"]) * g + lv["pre"].L @ rng.standard_normal(d.n)
        rec = analyse_masked(short, level, y)
        out.append(dict(proxy=short, kind=kind, truth=f"M{m}", r=r, seed=seed, level=level, c_true=c,
                        tau_true_days=tau if m == 2 else None, **rec))
    else:
        m, c, tau = mixture_draw(rng)
        p = P[short]
        a = c / ((1 - c) * p["t_med2"]) if m > 0 else 0.0
        D = 1 + a * (p["t2_full"] + ((tau if m == 2 else 0.0) * p["r_full"]) ** 2)
        y = gen_y(rng, D, False)
        for level in ("R1", "C2"):
            yy = level_values(y, level)[p["lev"][level]["ok"]]
            rec = analyse_masked(short, level, yy)
            out.append(dict(proxy=short, kind=kind, truth=f"M{m}", r=r, seed=seed, level=level, c_true=c,
                            tau_true_days=tau if m == 2 else None, **rec))
    return out


def _init(profiles=True):
    setup()
    precompute(profiles)


# ----------------------------------------------------------------------------- summaries

def wilson(k, n):
    """Wilson 95 % interval; None (JSON null) when undefined (n = 0)."""
    return tuple(float(v) for v in E.wilson(k, n)) if n > 0 else (None, None)


def tau_metrics(rows, prior="primary"):
    """Coverage, width, median error, narrower than the prior: all replicates and selected ones (log10 BF21 > 1)."""
    lo, hi = A.PRIORS_TAU[prior]
    pw = 0.9 * np.log10(hi / lo)

    def block(rs):
        n = len(rs)
        if n == 0:
            return dict(n=0)
        tt = np.array([x["tau_true_days"] / YEAR for x in rs])
        q05 = np.array([x["tau"][prior]["q05"] for x in rs])
        q50 = np.array([x["tau"][prior]["q50"] for x in rs])
        q95 = np.array([x["tau"][prior]["q95"] for x in rs])
        cov = int(np.sum((q05 <= tt) & (tt <= q95)))
        w = np.log10(q95) - np.log10(q05)
        err = np.log10(q50) - np.log10(tt)
        narrow = int(np.sum(w < pw - 1e-12))
        return dict(n=n, coverage=cov, coverage_rate=cov / n, coverage_wilson=wilson(cov, n),
                    width_dex_median=float(np.median(w)), median_error_dex_median=float(np.median(err)),
                    median_error_dex_q05=float(np.quantile(err, .05)), median_error_dex_q95=float(np.quantile(err, .95)),
                    narrower_than_prior=narrow, narrower_rate=narrow / n)
    return dict(all=block(rows), selected=block([x for x in rows if x["selected"]]))


def o3_summary(rows_truth, short):
    """Per level and M2 scenario: joint detection + identification over all replicates (Wilson lower >= 0.80), coverage
    under the primary prior among selected and identified replicates (>= 50; Wilson lower >= 0.80 and upper >= 0.90); other
    priors' coverage recorded outside the criterion; O3 passed for a level only if both hold in all three scenarios."""
    out = {}
    for level in ("R1", "C2"):
        rec = {}
        for i in TAU_TRUTHS:
            name = A.truth_name(TRUTHS[i])
            rs = [x for x in rows_truth if x["level"] == level and x["truth"] == name]
            n = len(rs)
            joint = [x for x in rs if x["selected"] and x.get("ident", {}).get("identified")]
            tt = rs[0]["tau_true_days"] / YEAR
            lo, hi = A.PRIORS_TAU["primary"]
            in_support = bool(lo <= tt <= hi)
            cov = sum(1 for x in joint if x["tau"]["primary"]["q05"] <= tt <= x["tau"]["primary"]["q95"])
            wj, wc = wilson(len(joint), n), wilson(cov, len(joint))
            joint_ok = bool(n > 0 and wj[0] >= JOINT_MIN)
            if len(joint) < COV_NMIN:
                cov_state, cov_ok = "copertura non verificabile", False
            else:
                cov_ok = bool(wc[0] >= COV_LO and wc[1] >= COV_HI)
                cov_state = "copertura verificata" if cov_ok else "copertura non verificata"
            rec[name] = dict(n=n, tau_true_years=tt, tau_true_in_primary_support=in_support, joint=len(joint),
                             joint_wilson=wj, joint_ok=joint_ok, coverage_identified=cov, coverage_wilson=wc,
                             coverage_state=cov_state, coverage_ok=cov_ok,
                             passed=bool(joint_ok and cov_ok and in_support),
                             metrics={k: tau_metrics(rs, k) for k in A.PRIORS_TAU},
                             support_matrix={k: bool(v[0] <= tt <= v[1]) for k, v in A.PRIORS_TAU.items()})
        out[level] = dict(scenarios=rec, passed=all(v["passed"] for v in rec.values()))
    return out


def reliability(rows):
    """Per level and model: classes of P(M | y) of width 0.1 with n, mean predicted, true frequency, signed deviation and
    Wilson interval; share of replicates in classes with fewer than 30 cases; multiclass Brier score."""
    out = {}
    for level in ("R1", "C2"):
        rs = [x for x in rows if x["level"] == level]
        if not rs:
            continue
        Pm = np.array([x["P"] for x in rs])
        truth = np.array([int(x["truth"][1]) for x in rs])
        onehot = np.eye(3)[truth]
        rec = dict(n=len(rs), brier=float(np.mean(np.sum((Pm - onehot) ** 2, axis=1))), models={})
        for k in range(3):
            cls = np.minimum((Pm[:, k] * 10).astype(int), 9)
            classes, small = [], 0
            for b in range(10):
                m = cls == b
                n = int(m.sum())
                if n == 0:
                    continue
                hit = int(onehot[m, k].sum())
                mp = float(Pm[m, k].mean())
                wl = wilson(hit, n)
                classes.append(dict(cls=f"{b / 10:.1f}-{(b + 1) / 10:.1f}", n=n, mean_pred=mp, true_freq=hit / n,
                                    wilson_true_freq=wl, signed_dev=hit / n - mp,
                                    signed_dev_wilson=(wl[0] - mp, wl[1] - mp), compatible=bool(wl[0] <= mp <= wl[1])))
                small += n if n < 30 else 0
            rec["models"][f"M{k}"] = dict(classes=classes, share_in_small_classes=small / len(rs))
        out[level] = rec
    return out


def per_truth_probabilities(rows_truth):
    out = {}
    for (level, truth), g in pd.DataFrame(rows_truth).groupby(["level", "truth"]):
        Pm = np.array(g.P.tolist())
        out[f"{level}/{truth}"] = {f"M{k}": dict(mean=float(Pm[:, k].mean()), q05=float(np.quantile(Pm[:, k], .05)),
                                                 q50=float(np.quantile(Pm[:, k], .5)),
                                                 q95=float(np.quantile(Pm[:, k], .95))) for k in range(3)}
    return out


def sort_key(x):
    k = row_task_key(x)
    return (k[0], k[1], k[2], k[3], x["level"])


def calibration(rows, short):
    """Deterministic: rows sorted by task key and level, so the result does not depend on the completion order."""
    rows = sorted(rows, key=sort_key)
    rt = [x for x in rows if x["proxy"] == short and x["kind"] == "truth"]
    return dict(proxy=short, version=PROXIES[short], bf=A.calibration_summary(rt), o3=o3_summary(rt, short),
                per_truth_P=per_truth_probabilities(rt),
                reliability_mix1=reliability([x for x in rows if x["proxy"] == short and x["kind"] == "mix1"]),
                reliability_mix2=reliability([x for x in rows if x["proxy"] == short and x["kind"] == "mix2"]),
                taus_true_years={str(k): v / YEAR for k, v in P[short]["taus"].items()}, a1=P[short]["a1"],
                ref=P[short]["ref"])


# ----------------------------------------------------------------------------- readings (protocol sections 4-5)

def verdict(rd):
    b21, b10 = rd["log10_BF21"], rd["log10_BF10"]
    if b21["value"] > A.STRONG and b21["calibrated_favour"]:
        return "forma 2 favorita (calibrata)"
    if b21["value"] < -A.STRONG and b21["calibrated_against"]:
        if b10["value"] > A.STRONG and b10["calibrated_favour"]:
            return "forma 1 favorita (calibrata)"
        if b10["value"] > A.STRONG:
            return ("M1 favorita su M2, quenching non sostenuto contro M0 (favore apparente a M1 su M0, non calibrato)")
        return "M1 favorita su M2, quenching non sostenuto contro M0"
    return b21["reading"]


def tau_reading(rd, ident, o3_passed, taus):
    favour = bool(rd["log10_BF21"]["value"] > A.STRONG and rd["log10_BF21"]["calibrated_favour"])
    q = taus["primary"]["posterior_years"]
    if favour and o3_passed and ident["identified"]:
        return dict(text="τ stimato", estimate_years=q)
    if ident["identified"]:
        miss = [s for s, ok in (("favore calibrato a M2", favour), ("calibrazione O3", o3_passed)) if not ok]
        return dict(text="τ identificato sul dato, stima non riportabile", missing=miss)
    fail = ([f"ampiezza ({k})" for k, v in ident["width_ok"].items() if not v]
            + [f"mediana ({k})" for k, v in ident["median_ok"].items() if not v]
            + (["profilo (a, b) su assi o bordi"] if not ident["profile_ok"] else []))
    return dict(text="τ non identificato sul dato", failing=fail)


# ----------------------------------------------------------------------------- receipts, keys, run

def keys_tables():
    S = A.S
    out = {}
    for short, p in P.items():
        ok1, ok2 = p["lev"]["R1"]["ok"], p["lev"]["C2"]["ok"]
        out[(short, "R1")] = S["rows"].loc[ok1, ["HARPNUM", "T_REC", "cr", "hemisphere"]].reset_index(drop=True)
        lv2 = S["lv"]["C2"]
        out[(short, "C2")] = pd.DataFrame(dict(cr=lv2.cr[ok2], hemisphere=lv2.hemisphere[ok2]))
    return out


def nopred_in_valid_cells(short):
    """Regions without T or Tdot of the proxy that enter valid C2 cells (cells are built on the full R1 parent)."""
    S = A.S
    lv2 = S["lv"]["C2"]
    ok1, ok2 = P[short]["lev"]["R1"]["ok"], P[short]["lev"]["C2"]["ok"]
    idx = lv2.reg_index
    mem = np.asarray(lv2.member)
    regs = np.unique(idx[ok2[mem]])
    bad = regs[~ok1[regs]]
    phi = S["rows"].phi_mx.to_numpy()
    w = []
    for r in bad:
        cell = mem[np.where(idx == r)[0][0]]
        members = idx[mem == cell]
        w.append(float(phi[r] / phi[members].sum()))
    k = S["rows"].iloc[bad][["HARPNUM", "T_REC"]].astype(str).agg(" ".join, axis=1).tolist()
    return dict(n=int(len(bad)), keys=k, flux_weight_in_cell=w)


def predictor_digest():
    import hashlib
    out = {}
    for short, p in P.items():
        for k in ("R1", "C2"):
            h = hashlib.sha256(np.ascontiguousarray(p["T"][k]).tobytes() + np.ascontiguousarray(p["R"][k]).tobytes())
            out[f"{short}/{k}"] = h.hexdigest()
    return out


def all_seeds(dry=False):
    s = []
    for short in PROXIES:
        s += [seed_of(short, "truth", i, r, dry) for i in range(len(TRUTHS)) for r in range(N_SIM)]
        s += [seed_of(short, "mix1", lv, r, dry) for lv in ("R1", "C2") for r in range(N_MIX)]
        s += [seed_of(short, "mix2", None, r, dry) for r in range(N_MIX)]
    return s


def inputs():
    return [PROTOCOL, Path("scripts/eq8_at_bayes.py"), Path("scripts/eq8_a_bayes.py"), Path("scripts/eq8_a_all_T.py"),
            Path("scripts/eq8_bic_tau_versions.py"), Path("scripts/eq8_figures_nota.py"),
            Path("scripts/eq8_tau_probabilities.py"), Path("scripts/eq8_hmi_r1.py"),
            Path("scripts/eq8_hmi_r1_prechecks.py"), Path("scripts/eq8_e_power.py"), Path("python/sharpbl/cycle_boundary.py"),
            Path("python/sharpbl/cycle.py"), Path("python/sharpbl/provenance.py"), A.GENERATOR, EB.RECEIPT, A.ROWS_R1,
            A.ROWS_C2, Path(F.S1)]


def design_record():
    setup()
    keys = keys_tables()
    support = {short: {str(dl): {k: bool(v[0] <= t / YEAR <= v[1]) for k, v in A.PRIORS_TAU.items()}
                       for dl, t in list(p["taus"].items()) + [("1yr", YEAR)]} for short, p in P.items()}
    return keys, dict(n={f"{s}/{lv}": int(P[s]["lev"][lv]["ok"].sum()) for s in P for lv in ("R1", "C2")},
                      taus_true_years={s: {str(k): v / YEAR for k, v in P[s]["taus"].items()} for s in P},
                      support_matrix=support, predictors_sha256=predictor_digest(),
                      nopred_in_valid_C2={s: nopred_in_valid_cells(s) for s in P})


def freeze(approval):
    if not PROTOCOL.exists():
        raise SystemExit("A-T refused: the frozen protocol docs/PROTOCOL_EQ8_AT.md does not exist")
    OUT.mkdir(parents=True, exist_ok=True)
    eb = json.loads(EB.RECEIPT.read_text())["sha256"]
    if eb.get(str(A.GENERATOR)) != A.sha(A.GENERATOR):
        raise SystemExit("A-T refused: generator differs from the E-b freeze receipt")
    seeds = all_seeds()
    if len(set(seeds)) != len(seeds) or min(seeds) < 45_500_000 or max(seeds) > 45_599_999:
        raise SystemExit("A-T refused: expanded seeds not distinct or outside 45_500_000-45_599_999")
    keys, design = design_record()
    key_sha = {}
    for (short, lv), df in keys.items():
        f = OUT / f"KEYS_AT_{short}_{lv}.csv"
        with open(f, "x") as fh:
            df.to_csv(fh, index=False)
        key_sha[str(f)] = A.sha(f)
    rec = dict(stage="A-T", approval=approval, seed_range=[45_500_000, 45_599_999], n_seeds=len(seeds), n_sim=N_SIM,
               n_mix=N_MIX, frozen=time.strftime("%Y-%m-%d %H:%M:%S"),
               sha256={str(p): A.sha(p) for p in inputs()}, keys_sha256=key_sha, design=design)
    with open(OUT / "FREEZE_AT.json", "x") as f:
        f.write(dumps(rec, indent=1))
    print(dumps(rec, indent=1))


def verify():
    rec = json.loads((OUT / "FREEZE_AT.json").read_text())
    if rec.get("stage") != "A-T" or not rec.get("approval") or rec.get("n_sim") != N_SIM or rec.get("n_mix") != N_MIX:
        raise SystemExit("A-T refused: receipt stage, approval or sizes")
    if set(rec["sha256"]) != {str(p) for p in inputs()}:
        raise SystemExit("A-T refused: receipt inputs differ from the code")
    for p, h in list(rec["sha256"].items()) + list(rec["keys_sha256"].items()):
        if A.sha(p) != h:
            raise SystemExit(f"A-T refused: {p} differs from the receipt")
    if predictor_digest() != rec["design"]["predictors_sha256"]:
        raise SystemExit("A-T refused: predictors differ from the receipt")
    for (short, lv), df in keys_tables().items():
        if not df.astype(str).equals(pd.read_csv(OUT / f"KEYS_AT_{short}_{lv}.csv").astype(str)):
            raise SystemExit(f"A-T refused: keys {short}/{lv} differ from the frozen keys")
    if (OUT / "RESPONSE_OPENED").exists():
        raise SystemExit("A-T refused: the response was already opened (one run only)")


def hold_s5_lock():
    """Protocol section 7: S5 has precedence; the run holds the S5 lock for its whole life and needs S5_DONE."""
    fh = open(S5_DIR / "run.lock", "w")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit("A-T: S5 is running (lock held); not started")
    if not (S5_DIR / "S5_DONE").exists():
        raise SystemExit("A-T: S5 not done (S5_DONE missing); not started")
    return fh


def read_rows(path):
    rows = []
    if path.exists():
        text = path.read_text()
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                if i == len(lines) - 1 and not text.endswith("\n"):
                    continue                        # truncated last line: the task is redone
                raise SystemExit(f"A-T stopped: corrupted line {i} in {path}")
    return rows


def task_key(t):
    kind, short, i, r, _ = t
    return (short, kind, str(i), r)


def row_task_key(x):
    if x["kind"] == "truth":
        i = str([A.truth_name(t) for t in TRUTHS].index(x["truth"]))
    else:
        i = x["level"] if x["kind"] == "mix1" else "None"
    return (x["proxy"], x["kind"], i, x["r"])


def expected_levels(key):
    return [key[2]] if key[1] == "mix1" else ["R1", "C2"]


def expected_seed(key, dry):
    short, kind, i, r = key
    return seed_of(short, kind, int(i) if kind == "truth" else (i if kind == "mix1" else None), r, dry)


def complete_tasks(rows, dry):
    """Task keys whose rows are exactly one per expected level, all with the expected seed (code review A-T, point 2)."""
    by = {}
    for x in rows:
        by.setdefault(row_task_key(x), []).append(x)
    ok = set()
    for k, rs in by.items():
        lv = sorted(x["level"] for x in rs)
        if lv == sorted(expected_levels(k)) and all(x["seed"] == expected_seed(k, dry) for x in rs):
            ok.add(k)
    return ok


def dumps(obj, **kw):
    return json.dumps(obj, allow_nan=False, default=float, ensure_ascii=False, **kw)


def write_atomic(path, text):
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def write_x(path, text, dry):
    if dry:
        write_atomic(path, text)
    else:
        with open(path, "x") as f:
            f.write(text)


def observed_values(dry):
    if dry:
        return gen_y(np.random.default_rng(DRY_RESPONSE_SEED), np.ones(len(G["mu0"])), False)
    return A.observed("hmi", False)


def check_section_66(results):
    """Observed Bayes factors, P(M | y) and tau posteriors (median, 90 % interval, P(tau > 1 yr) posterior and prior) of
    01b and 09 against section 6.6 at full precision (CSV); non-finite values refused."""
    bf = pd.read_csv("results/EQ8_A_ALL_T/A_ALL_T_BF.csv")
    pm = pd.read_csv("results/EQ8_A_ALL_T/A_ALL_T_MODEL_PROB.csv")
    tc = pd.read_csv("results/EQ8_A_ALL_T/A_ALL_T_TAU.csv")
    worst = 0.0

    def d(a, b):
        if not (np.isfinite(a) and np.isfinite(b)):
            raise SystemExit("A-T stopped: non-finite value in the section 6.6 check")
        return abs(float(a) - float(b))
    for short, name in PROXIES.items():
        for level in ("R1", "C2"):
            r = results[short][level]
            for key, v in r["bf"].items():
                kc, kt = key.split("/")
                row = bf[(bf.version == name) & (bf.level == level) & (bf.prior_c == kc) & (bf.prior_tau == kt)]
                prow = pm[(pm.version == name) & (pm.level == level) & (pm.prior_c == kc) & (pm.prior_tau == kt)]
                if len(row) != 1 or len(prow) != 1:
                    raise SystemExit(f"A-T stopped: section 6.6 row missing for {name} {level} {key}")
                row, prow = row.iloc[0], prow.iloc[0]
                worst = max(worst, *(d(v[k], row[k]) for k in ("log10_BF10", "log10_BF21", "log10_BF20")))
                worst = max(worst, *(d(a, b) for a, b in zip(r["P"][key], (prow.P_M0, prow.P_M1, prow.P_M2))))
            for kt, v in r["tau"].items():
                row = tc[(tc.version == name) & (tc.level == level) & (tc.prior_tau == kt)]
                if len(row) != 1:
                    raise SystemExit(f"A-T stopped: section 6.6 tau row missing for {name} {level} {kt}")
                row = row.iloc[0]
                ci = json.loads(row.ci90_yr)
                worst = max(worst, d(v["median_yr"], row.median_yr), d(v["ci90_yr"][0], ci[0]), d(v["ci90_yr"][1], ci[1]),
                            d(v["P_tau_gt_1yr"], row.P_tau_gt_1yr), d(v["prior_P_tau_gt_1yr"], row.prior_P_tau_gt_1yr))
    return worst


def observed_surfaces(y):
    """Bayes factors and P(M | y) for the 12 prior pairs and tau posteriors, per proxy and level."""
    res = {}
    for short in P:
        res[short] = {}
        for level in ("R1", "C2"):
            lv = P[short]["lev"][level]
            yy = level_values(y, level)[lv["ok"]]
            l0, l1, l2 = A.surfaces(lv["pre"].ll(yy))
            bf, pr = {}, {}
            for kc, cmax in A.PRIORS_C.items():
                for kt, tau in A.PRIORS_TAU.items():
                    ev = A.evidences(l0, l1, l2, cmax, tau)
                    bf[f"{kc}/{kt}"] = A.bayes_factors(ev)
                    e = np.array([ev["M0"], ev["M1"], ev["M2"]])
                    p = np.exp(e - e.max())
                    pr[f"{kc}/{kt}"] = (p / p.sum()).tolist()
            res[short][level] = dict(n=int(lv["d"].n), yy=yy, l1=l1, bf=bf, P=pr, tau=tau_all(l2))
    return res


def observed_analysis(y, cal):
    S = A.S
    res = observed_surfaces(y)
    for short in P:
        for level in ("R1", "C2"):
            r = res[short][level]
            d = P[short]["lev"][level]["d"]
            yy = r.pop("yy")
            l1 = r.pop("l1")
            prof = A.ab_profile(yy, d, S["theta"])
            ident = identification(r["tau"], prof)
            rd = A.reading(r["bf"]["primary/primary"], cal[short]["bf"], level, "hmi")
            o3 = cal[short]["o3"][level]["passed"]
            r.update(drop_M1=A.drop_posterior(l1), ab_profile=prof, identification=ident, reading=rd, verdict=verdict(rd),
                     o3_passed=o3, tau_reading=tau_reading(rd, ident, o3, r["tau"]),
                     convergence_max_abs_dlog10BF=A.convergence(yy, d, S["theta"]))
    return res


def run(procs, out, dry=False, limit=None, test_stop_after=None):
    """Order (protocol section 7): S5 lock and S5_DONE -> receipt (code, predictors, keys) -> replicates by key (one row
    per expected level, expected seed) -> key check -> CALIBRATION_AT_<proxy>.json written atomically (reused after an
    interruption only if identical) -> RESPONSE_OPENED -> observed -> section 6.6 check -> SUMMARY_AT.json -> receipt."""
    out.mkdir(parents=True, exist_ok=True)
    lock = None
    setup()
    if not dry:
        lock = hold_s5_lock()
        verify()
        if not (out / "RUN_STARTED").exists():
            with open(out / "RUN_STARTED", "x") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    elif (out / "RESPONSE_OPENED").exists():
        (out / "RESPONSE_OPENED").unlink()                            # dry runs may be repeated
    n, nm = (limit or N_SIM), (limit or N_MIX)
    tasks = [("truth", s, i, r, dry) for s in PROXIES for i in range(len(TRUTHS)) for r in range(n)]
    tasks += [("mix1", s, lv, r, dry) for s in PROXIES for lv in ("R1", "C2") for r in range(nm)]
    tasks += [("mix2", s, None, r, dry) for s in PROXIES for r in range(nm)]
    want = {task_key(t) for t in tasks}
    rows_path = out / "REPLICATES_AT.jsonl"
    rows = read_rows(rows_path)
    complete = complete_tasks(rows, dry) & want
    rows = [x for x in rows if row_task_key(x) in complete]           # partial, duplicated or wrong-seed tasks are redone
    todo = [t for t in tasks if task_key(t) not in complete]
    print(f"{len(tasks) - len(todo)} tasks done, {len(todo)} to run", flush=True)
    t0 = time.time()
    write_atomic(rows_path, "".join(dumps(x) + "\n" for x in rows))  # complete rows only, then append
    if todo:
        with Pool(procs, initializer=_init) as pool, open(rows_path, "a") as fh:
            for k, res in enumerate(pool.imap_unordered(one_task, todo, chunksize=4)):
                fh.write("".join(dumps(x) + "\n" for x in res))
                fh.flush()
                rows.extend(res)
                if (k + 1) % 500 == 0:
                    print(f"{k + 1}/{len(todo)} tasks, {time.time() - t0:.0f} s", flush=True)
    if complete_tasks(rows, dry) != want or len(rows) != sum(len(expected_levels(k)) for k in want):
        raise SystemExit("A-T stopped: replicate keys, levels or seeds differ from the expected set (response not opened)")
    precompute(profiles=False)
    cal, cal_sha = {}, {}
    for short in PROXIES:
        cal[short] = calibration(rows, short)
        f = out / f"CALIBRATION_AT_{short}.json"
        text = dumps(cal[short], indent=1)
        if f.exists():
            if f.read_text() != text:
                raise SystemExit(f"A-T stopped: {f} exists and differs from the recomputed calibration")
            print(f"calibration {short} already written and identical: reused", flush=True)
        else:
            write_atomic(f, text)
        cal_sha[short] = A.sha(f)
        print(f"calibration {short} written before the response is read:", cal_sha[short], flush=True)
        if test_stop_after == short:
            raise SystemExit(f"test interruption after the calibration of {short}")
    # ---- the response (once) ----
    write_x(out / "RESPONSE_OPENED", time.strftime("%Y-%m-%d %H:%M:%S") + "\n", dry)
    y = observed_values(dry)
    if not np.isfinite(y).all():
        raise SystemExit(f"A-T stopped: {int((~np.isfinite(y)).sum())} non-finite responses")
    res = observed_analysis(y, cal)
    check = None if dry else check_section_66(res)
    if not dry and check > 1e-9:
        raise SystemExit(f"A-T stopped: observed values differ from section 6.6 by {check} (> 1e-9); SUMMARY not written")
    summary = dict(stage="A-T", dry_synthetic=dry, calibration_sha256=cal_sha, theta_fixed=A.S["theta"].tolist(),
                   section_66_max_abs_diff=check, results=res,
                   o3={s: {lv: cal[s]["o3"][lv]["passed"] for lv in ("R1", "C2")} for s in PROXIES})
    write_x(out / "SUMMARY_AT.json", dumps(summary, indent=1), dry)
    if not dry:
        rec = dict(freeze_receipt_sha256=A.sha(OUT / "FREEZE_AT.json"),
                   products={p.name: A.sha(p) for p in [rows_path, out / "SUMMARY_AT.json"]
                             + [out / f"CALIBRATION_AT_{s}.json" for s in PROXIES]})
        write_x(out / "RUN_RECEIPT_AT.json", dumps(rec, indent=1), dry)
    for short in PROXIES:
        for level in ("C2", "R1"):
            r = res[short][level]
            print(short, level, dumps(dict(verdict=r["verdict"], bf=r["bf"]["primary/primary"], P=r["P"]["primary/primary"],
                                           o3=r["o3_passed"], tau=r["tau_reading"])), flush=True)
    if lock is not None:
        lock.close()


# ----------------------------------------------------------------------------- selftest, timing

def selftest(observed=True):
    A.selftest()                                                     # step A synthetic checks (unchanged)
    S = setup()
    precompute()
    # the two versions equal those of t_versions (descriptive builder of section 6.6)
    tv = F.t_versions()
    for short, name in PROXIES.items():
        d, unit = proxy_series(short)
        d0, unit0 = tv[name][0], tv[name][1]
        assert unit == unit0 and d.reset_index(drop=True).equals(d0.reset_index(drop=True)), short
    # sizes, keys and regions without predictors inside valid C2 cells
    for short in PROXIES:
        for level in ("R1", "C2"):
            n = int(P[short]["lev"][level]["ok"].sum())
            assert n == EXPECTED_N[short][level] and P[short]["lev"][level]["d"].n == n, (short, level, n)
        npr = nopred_in_valid_cells(short)
        assert npr["n"] == EXPECTED_NOPRED_IN_C2[short], (short, npr)
        print(short, "regions without predictors in valid C2 cells:", npr)
    # implied tau of the M2 truths (Codex) and support matrix
    for short in PROXIES:
        t = [P[short]["taus"][0.2] / YEAR, P[short]["taus"][0.3] / YEAR]
        assert all(abs(a - b) < 5e-4 for a, b in zip(t, EXPECTED_TAU_YR[short])), (short, t)
    # generator: same draws as step A (variant A data and truths of step A reproduce A.synthetic exactly)
    for ti, t in enumerate(TRUTHS):
        seed = 91_999_000 + ti
        mine = gen_y(np.random.default_rng(seed), A.truth_D(t), bool(t.get("family")))
        assert np.array_equal(mine, A.synthetic(t, seed)), t
    assert np.array_equal(gen_y(np.random.default_rng(7), np.ones(len(G["mu0"])), False),
                          A.synthetic({"kind": "M0"}, 7))
    # D = 1 where the proxy is missing
    for short in PROXIES:
        miss = ~P[short]["lev"]["R1"]["ok"]
        assert np.all(truth_D(short, TRUTHS[3])[miss] == 1.0) and np.all(truth_D(short, TRUTHS[1])[miss] == 1.0)
    # precomputed (a, b) profile equals step A's ab_profile; c = 0 row of M2 equals M0; identification rule on a flat surface
    for short in PROXIES:
        for level in ("R1", "C2"):
            lv = P[short]["lev"][level]
            y = level_values(gen_y(np.random.default_rng(11), truth_D(short, TRUTHS[3]), False), level)[lv["ok"]]
            a = ab_profile_pre(y, lv["d"], lv["ab"])
            b = A.ab_profile(y, lv["d"], S["theta"])
            assert a["set_touches_axes_or_limits"] == b["set_touches_axes_or_limits"] and abs(a["ll_max"] - b["ll_max"]) < 1e-8
            g0 = A.g_of(lv["d"], 0.0, 2 * YEAR)
            assert np.allclose(g0, 1.0)
    flat = {k: dict(posterior_years=A.tau_posterior(np.zeros((len(A.C_GRID), len(A.LOGTAU_GRID))), 0.5, v)["prior_years"])
            for k, v in A.PRIORS_TAU.items()}
    idf = identification(flat, dict(set_touches_axes_or_limits=False))
    assert not idf["identified"] and not any(idf["width_ok"].values())
    assert abs(WIDTH_RATIO * 0.9 * np.log10(50) - 0.76454) < 1e-5
    # mixture (i): beta projection and covariance factor are those of the level
    for short in PROXIES:
        for level in ("R1", "C2"):
            lv = P[short]["lev"][level]
            assert lv["beta"].shape == (lv["d"].p,) and np.allclose(lv["pre"].L @ lv["pre"].L.T, lv["d"].cov(S["theta"]))
    # seeds: expanded seeds distinct and inside the range
    s = all_seeds()
    assert len(set(s)) == len(s) == 2 * (len(TRUTHS) * N_SIM + 3 * N_MIX) and min(s) >= 45_500_000 and max(s) <= 45_599_999
    sd = all_seeds(dry=True)
    assert len(set(sd)) == len(sd) and DRY_RESPONSE_SEED not in sd and not set(sd) & set(s)
    # one task of each kind runs and has the expected keys
    for task in (("truth", "01b", 2, 0, True), ("mix1", "09", "C2", 0, True), ("mix2", "09", None, 0, True)):
        res = one_task(task)
        assert {row_task_key(x) for x in res} == {task_key(task)}, task
    # published values of section 6.6 (post hoc; the response is read only here and after the calibration in run)
    if observed:
        y = A.observed("hmi", False)
        res = observed_surfaces(y)
        w = check_section_66(res)
        assert w < 1e-9, w
        print("section 6.6 reproduced, max abs diff", w)
    print("selftest ok")


def timing():
    t = time.time()
    setup()
    t1 = time.time()
    precompute(profiles=False)
    t2 = time.time()
    precompute(profiles=True)
    t3 = time.time()
    print(f"setup {t1 - t:.1f} s; precomputation without profiles {t2 - t1:.1f} s, with profiles {t3 - t2:.1f} s")
    print(f"peak memory after precomputation: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MiB")
    for short in PROXIES:
        for level in ("R1", "C2"):
            lv = P[short]["lev"][level]
            y = level_values(gen_y(np.random.default_rng(3), truth_D(short, TRUTHS[3]), False), level)[lv["ok"]]
            t = time.time()
            for _ in range(5):
                analyse_masked(short, level, y, profile=False)
            a = (time.time() - t) / 5
            t = time.time()
            for _ in range(3):
                ab_profile_pre(y, lv["d"], lv["ab"])
            b = (time.time() - t) / 3
            print(f"{short} {level} n={lv['d'].n}: analysis {a:.3f} s, (a, b) profile {b:.3f} s")
    for task in (("truth", "01b", 3, 0, True), ("mix2", "01b", None, 0, True)):
        t = time.time()
        one_task(task)
        print(f"task {task[:2]}: {time.time() - t:.2f} s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "timing", "freeze", "run"])
    ap.add_argument("--approval")
    ap.add_argument("--procs", type=int, default=10)
    ap.add_argument("--out")
    ap.add_argument("--dry-synthetic", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--no-observed", action="store_true", help="selftest without the section 6.6 reproduction")
    ap.add_argument("--test-stop-after", choices=list(PROXIES), help="dry run only: stop after that calibration")
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest(observed=not a.no_observed)
    elif a.cmd == "timing":
        timing()
    elif a.cmd == "freeze":
        if not a.approval:
            raise SystemExit("--approval required")
        freeze(a.approval)
    elif a.cmd == "run":
        if a.dry_synthetic:
            out = Path(a.out or "/tmp/A_T_DRY")
            if str(out.resolve()).startswith(str(Path("results").resolve())):
                raise SystemExit("dry run must write outside results/")
            run(a.procs, out, dry=True, limit=a.limit, test_stop_after=a.test_stop_after)
        else:
            if a.limit or a.test_stop_after:
                raise SystemExit("--limit and --test-stop-after only with --dry-synthetic")
            run(a.procs, OUT)


if __name__ == "__main__":
    main()
