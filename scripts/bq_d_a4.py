"""BQ-D A4 (docs/PROTOCOL_BQ_D_A4_DEFINITIONS_DRAFT.md): descriptive comparison of definitions with Will et al. 2024 and
Sreedevi et al. 2024. New file; it changes no frozen code. Outside every BQ-D / appendix A verdict.

Records: the P1 catalogue has a primary record (closest to the central meridian) and a control record (maximum USFLUX
within 60 deg) per HARP. frame(role) applies the selections of bq_design.design_frame to either record type, reading
metadata only. The tilt gamma = sign(lat) * degrees(arcsin(sintilt)) (as sharpbl.run_p2.prepare) is read only by
observed_gamma(), after the A4 local receipt (schema bq-d-a4-local-v1) has been verified.

C0 (sequence, one factor at a time): S2 D2 primary without multi-NOAA HARPs; S2c same on the HARPs valid in both roles;
S3 control records of those HARPs (P1 flux); S4 l from the control USFLUX (sigma_i on the P1 flux, as A2a); S5 Joy slope
per USFLUX class with intercept (Will; cycles 24-25, thresholds per cycle and hemisphere). S0 (BQ-D D3) and S1 (A2b) are
read from their result files.
C1 (Will): control records, no multi-NOAA, USFLUX classes at 2/3 and 4/3 of the median per cycle and hemisphere;
gamma = b + m |lat| per class (OLS); main cycle 24; supplementary cycle 25, cycles 24-25, forced fit; sensitivity without
anti-Hale (hale_sign = -1).
C2 (Sreedevi): per HARP, valid records with |LON_FWT| <= 55 deg; peak = largest flux measure; records >= 80 % of the peak
averaged (flux, gamma, sin|lat|); P1 flux main, USFLUX sensitivity. Fig. 6: gamma0 = <gamma>/<sin|lat|> in 1e22 Mx bins up
to 7e22 (delta-method errors, bins with >= 10 HARPs), weighted fit gamma0 = a Phi + b. Fig. 7: equal-count tertiles,
gamma = c + g sin|lat| per class.
C3: tilt contrasts between large and small classes at |lat| = 16 deg; BQ-D: beta * dlog10(Phi) * sin 16 deg with dlog10 in
the coefficient's flux measure and record type; Will/Sreedevi: one regression with class interactions, family-clustered
(CR1) error for the reading against zero, independent-class OLS error reported beside it.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_a4.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_a4.py --synthetic --out <dir> [--quick]     (metadata + fake gamma)
    OMP_NUM_THREADS=1 .venv/bin/python scripts/bq_d_a4.py --receipt <RECEIPT.json> --receipt-sha256 <sha> --out <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "scripts"))
import bq_bic_l1 as L1  # noqa: E402
import bq_d_l1 as Q  # noqa: E402
from sharpbl import bq_core as B, bq_design, run_p2  # noqa: E402

CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
PROTOCOL = "docs/PROTOCOL_BQ_D_A4_DEFINITIONS_DRAFT.md"
SCHEMA = "bq-d-a4-local-v1"
LAT_C = 16.0                       # common latitude fixed in the protocol before any fit
LON_MAX_SREEDEVI = 55.0
META_COLS = ["HARPNUM", "T_REC", "CR", "role", "lat_mean_deg", "phi_mx", "cycle", "valid_bl", "npos", "nneg",
             "cycle_state", "family_id", "USFLUX", "NOAA_NUM", "LON_FWT", "hale_sign"]
RESULTS_USED = {"S0": "reviews/BQ_D_HMI_OBSERVED_20261202/RESULT.json",
                "S1": "reviews/BQ_D_APPENDIX_A_LOCAL_FREEZE_20261202/RESULTS/A2b/RESULT.json",
                "A1": "reviews/BQ_D_APPENDIX_A_LOCAL_FREEZE_20261202/RESULTS/A1/RESULT.json",
                "A2a": "reviews/BQ_D_APPENDIX_A_LOCAL_FREEZE_20261202/RESULTS/A2a/RESULT.json"}
CODE = ("scripts/bq_d_a4.py", "scripts/bq_d_l1.py", "scripts/bq_bic_l1.py", "python/sharpbl/bq_core.py",
        "python/sharpbl/bq_design.py", "python/sharpbl/run_p2.py")
_TILT_READS = []                   # the selftest checks that it never reads a tilt


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- metadata (no tilt)
def frame(role, catalog=CATALOG):
    """Records of one role with the selections of bq_design.design_frame (cycles 24-25, valid_bl, pixels per polarity,
    Phi >= 1e21 Mx, cycle not ambiguous, finite hemispheric activity). Metadata only."""
    assert not set(META_COLS) & set(bq_design.FORBIDDEN)
    c = pd.read_csv(catalog, usecols=META_COLS, low_memory=False)
    c["t"] = pd.to_datetime(c["T_REC"].str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
    c["lat"], c["phi"], c["cyc"] = c["lat_mean_deg"], c["phi_mx"], c["cycle"]
    c["hemisphere"] = np.where(c["lat"] >= 0, "N", "S")
    c["sinlat"] = np.sin(np.radians(c["lat"].abs()))
    c = c[c["cyc"].isin([24, 25])]
    want = c["role"] != ("control" if role == "primary" else "primary")
    keep = (want & (c["valid_bl"] == 1) & (c["npos"] >= run_p2.NPIX_MIN) & (c["nneg"] >= run_p2.NPIX_MIN)
            & (c["phi"] >= run_p2.PHI_MIN) & (c["cycle_state"] != "AMBIGUOUS"))
    s = run_p2.add_activity(c[keep], run_p2.load_silso())
    s = s[np.isfinite(s["A_monthly"])].reset_index(drop=True)
    s["CR"] = s["CR"].astype(int)
    s["multi_noaa"] = s["NOAA_NUM"].fillna(0).to_numpy() >= 2
    return s


def design_of(f, lphi=None):
    """bq_core.Design of a frame, built as bq_smc_stability.design()."""
    t = f.CR.to_numpy() - f.CR.min()
    hem = (f.hemisphere.to_numpy() == "S").astype(int)
    _, fam = np.unique(f.family_id.to_numpy(), return_inverse=True)
    lp = np.log10(f.phi.to_numpy() / 1e21) if lphi is None else lphi
    return B.Design(t=t, h=hem, s=f.sinlat.to_numpy(), a=f.A_monthly.to_numpy() - 1.0, lphi=lp,
                    cell=(f.cyc.to_numpy() == 25).astype(int) * 2 + hem, fam=fam, n_t=int(t.max()) + 1, n_cell=4)


def common_harps(prim, ctrl):
    """HARPs valid in both roles, without multi-NOAA patches; and the counts lost from the primary set."""
    p = prim[~prim.multi_noaa]
    c = ctrl[~ctrl.multi_noaa]
    both = np.intersect1d(p.HARPNUM.to_numpy(), c.HARPNUM.to_numpy())
    return both, dict(primary_no_multi=int(len(p)), control_no_multi=int(len(c)), common=int(len(both)),
                      lost_from_primary=int(len(p) - len(both)))


# ---------------------------------------------------------------- estimators
def fit_l1(d0, y, cand, lcol=None):
    """L1 GLS-profiled ML of one BQ-D candidate with the 20 starts of BQ-D; lcol replaces the flux column (A2a style)."""
    from scipy.linalg import cho_solve
    from scipy.optimize import minimize
    d = Q.design_for(d0, cand)
    if lcol is not None:
        d.X[:, -1] = lcol * d0.s
    y = np.asarray(y, float)
    ev = Q.evaluate_factory(d, y, False)
    res = [minimize(lambda z: -ev(z)[0], s, method="L-BFGS-B", bounds=L1.BOUNDS) for s in Q.starts_for(False)]
    lls = np.array([-r.fun for r in res])
    ok = np.array([bool(r.success) for r in res])
    b = int(np.argmax(lls))
    ll, coef, sy, _ = ev(res[b].x)
    se = np.sqrt(np.diag(cho_solve(sy["cs"], np.eye(d.m))))
    conf = bool(res[b].success and int(np.sum(ok & (lls >= lls[b] - 1e-3))) >= 2)
    return dict(candidate=cand, n=int(d.n), loglik=float(ll), optimum_confirmed=conf, beta_l=float(coef[-1]), beta_l_se=float(se[-1]))


def class_fit(y, x, cls, groups, n_class, intercept=True):
    """One regression with class interactions: y = sum_k (b_k + m_k x) 1[cls = k]. Returns coefficients, the
    family-clustered CR1 covariance and the independent-class OLS covariance (each class its own residual variance)."""
    y, x, cls = np.asarray(y, float), np.asarray(x, float), np.asarray(cls, int)
    cols, names = [], []
    for k in range(n_class):
        ind = (cls == k).astype(float)
        if intercept:
            cols.append(ind)
            names.append(f"b{k}")
        cols.append(ind * x)
        names.append(f"m{k}")
    X = np.column_stack(cols)
    n, p = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    beta = XtXi @ X.T @ y
    e = y - X @ beta
    _, g = np.unique(np.asarray(groups), return_inverse=True)
    G = int(g.max()) + 1
    S = np.zeros((G, p))
    np.add.at(S, g, X * e[:, None])
    V_cl = XtXi @ (S.T @ S) @ XtXi * (G / (G - 1)) * ((n - 1) / (n - p))
    V_ols = np.zeros((p, p))
    q = 2 if intercept else 1
    for k in range(n_class):
        rows = cls == k
        idx = np.arange(k * q, (k + 1) * q)
        Xk = X[np.ix_(rows, idx)]
        dof = int(rows.sum()) - q
        s2 = float(e[rows] @ e[rows]) / dof if dof > 0 else np.nan
        V_ols[np.ix_(idx, idx)] = s2 * np.linalg.inv(Xk.T @ Xk)
    return dict(names=names, beta=beta, V_cluster=V_cl, V_ols=V_ols, n=[int((cls == k).sum()) for k in range(n_class)],
                n_groups=G)


def contrast(fit, k_hi, k_lo, x_c, intercept=True):
    """Tilt contrast between classes k_hi and k_lo at x = x_c, with clustered and OLS errors."""
    c = np.zeros(len(fit["beta"]))
    q = 2 if intercept else 1
    c[k_hi * q + q - 1], c[k_lo * q + q - 1] = x_c, -x_c
    if intercept:
        c[k_hi * q], c[k_lo * q] = 1.0, -1.0
    val = float(c @ fit["beta"])
    return dict(value=val, se_cluster=float(math.sqrt(c @ fit["V_cluster"] @ c)), se_ols=float(math.sqrt(c @ fit["V_ols"] @ c)))


def slopes(fit, intercept=True):
    q = 2 if intercept else 1
    out = []
    for k in range(len(fit["n"])):
        j = k * q + q - 1
        out.append(dict(cls=k, n=fit["n"][k], m=float(fit["beta"][j]), se_cluster=float(math.sqrt(fit["V_cluster"][j, j])),
                        se_ols=float(math.sqrt(fit["V_ols"][j, j])), b=float(fit["beta"][k * q]) if intercept else 0.0))
    return out


def will_classes(m, groups):
    """0 small (< 2/3 median), 1 medium, 2 large (> 4/3 median), with the median of each group (cycle x hemisphere)."""
    m = np.asarray(m, float)
    cls = np.ones(len(m), int)
    for gk in np.unique(groups):
        r = groups == gk
        med = float(np.median(m[r]))
        cls[r & (m < 2 / 3 * med)] = 0
        cls[r & (m > 4 / 3 * med)] = 2
    return cls


def sreedevi_regions(records, measure):
    """records: union of primary and control records (unique keys) with gamma, sinlat, LON_FWT, the flux measure,
    HARPNUM, family_id, cyc. Window |LON_FWT| <= 55 deg; peak; records >= 80 % of the peak averaged."""
    r = records[records["LON_FWT"].abs() <= LON_MAX_SREEDEVI].copy()
    r["m"] = r[measure].to_numpy(float)
    peak = r.groupby("HARPNUM")["m"].transform("max")
    used = r[r["m"] >= 0.8 * peak]
    g = used.groupby("HARPNUM")
    reg = pd.DataFrame({"flux": g["m"].mean(), "gamma": g["gamma"].mean(), "s": g["sinlat"].mean(), "n_used": g.size(),
                        "n_window": r.groupby("HARPNUM").size(), "family_id": g["family_id"].first(), "cyc": g["cyc"].first()})
    counts = dict(harps=int(len(reg)), one_valid_record=int((reg.n_window == 1).sum()), averaged_two=int((reg.n_used == 2).sum()),
                  records_outside_window=int(len(records) - len(r)))
    return reg.reset_index(), counts


def ratio_of_means(reg, width=1e22, top=7e22, min_n=10):
    """Fig. 6: gamma0 = <gamma>/<s> per flux bin with delta-method errors; weighted linear fit gamma0 = a Phi + b."""
    rows = []
    for k in range(int(round(top / width))):
        b = reg[(reg.flux >= k * width) & (reg.flux < (k + 1) * width)]
        n = len(b)
        if n < min_n:
            rows.append(dict(bin=k, n=n, used=False))
            continue
        g, s = b.gamma.to_numpy(), b.s.to_numpy()
        mg, ms = g.mean(), s.mean()
        cov = np.cov(g, s, ddof=1) / n
        var = cov[0, 0] / ms ** 2 + mg ** 2 * cov[1, 1] / ms ** 4 - 2 * mg * cov[0, 1] / ms ** 3
        rows.append(dict(bin=k, n=n, used=True, phi_mean=float(b.flux.mean() / width), gamma0=float(mg / ms), se=float(math.sqrt(var))))
    u = [r for r in rows if r["used"]]
    fit = None
    if len(u) >= 3:
        X = np.column_stack([[r["phi_mean"] for r in u], np.ones(len(u))])
        W = np.diag([1 / r["se"] ** 2 for r in u])
        V = np.linalg.inv(X.T @ W @ X)
        ab = V @ X.T @ W @ np.array([r["gamma0"] for r in u])
        fit = dict(a=float(ab[0]), a_se=float(math.sqrt(V[0, 0])), b=float(ab[1]), b_se=float(math.sqrt(V[1, 1])), bins=len(u))
    return dict(bins=rows, fit=fit)


def tertiles(m):
    q1, q2 = np.quantile(m, [1 / 3, 2 / 3])
    return np.where(m <= q1, 0, np.where(m <= q2, 1, 2))


def reading(value, se):
    if not (math.isfinite(value) and math.isfinite(se)):
        return "non calcolabile"
    if abs(value) <= 2 * se:
        return "tendenza non distinguibile da zero con queste definizioni e questo campione"
    return f"contrasto {value:+.2f} ± {se:.2f} gradi"


def bqd_contrast(beta, se, m_hi, m_lo):
    """BQ-D predicted tilt contrast at 16 deg: beta * (log10 median_hi - log10 median_lo) * sin 16 deg."""
    dl = float(np.log10(np.median(m_hi)) - np.log10(np.median(m_lo)))
    k = dl * math.sin(math.radians(LAT_C))
    return dict(dlog10=dl, value=float(beta * k), se=float(abs(se * k)) if se is not None else None)


# ---------------------------------------------------------------- tilt access (receipt only)
def verify_receipt(path, expected_sha):
    path = Path(path).resolve()
    path.relative_to(ROOT.resolve())
    if not path.is_file() or sha(path) != expected_sha:
        raise ValueError("A4 receipt absent or fingerprint does not match")
    r = json.loads(path.read_text())
    if r.get("schema") != SCHEMA or r.get("authorized") is not True or not str(r.get("approval", "")).strip():
        raise ValueError("A4 receipt is not an approved local freeze")
    if not str(r.get("not_blind", "")).strip():
        raise ValueError("A4 receipt lacks the non-blindness declaration")
    when = datetime.fromisoformat(r["frozen_at"])
    if when.tzinfo is None or when > datetime.now(ZoneInfo("Europe/Rome")):
        raise ValueError("A4 receipt has an invalid time")
    expected = {PROTOCOL: r["protocol_sha256"], **r["code_sha256"], **r["inputs_sha256"], **r["results_sha256"]}
    if set(r["code_sha256"]) != set(CODE) or set(r["results_sha256"]) != set(RESULTS_USED.values()):
        raise ValueError("A4 receipt does not cover the code and result files of this script")
    for name, h in expected.items():
        if sha(ROOT / name) != h:
            raise ValueError(f"A4 snapshot does not match: {name}")
    return r


def observed_gamma(keys, receipt, receipt_sha):
    """gamma for (HARPNUM, T_REC) keys, as sharpbl.run_p2.prepare, only after the A4 receipt."""
    verify_receipt(receipt, receipt_sha)
    _TILT_READS.append(len(keys))
    c = pd.read_csv(CATALOG, usecols=["HARPNUM", "T_REC", "lat_mean_deg", "sintilt"], low_memory=False)
    c["gamma"] = np.sign(c["lat_mean_deg"]) * np.degrees(np.arcsin(np.clip(c["sintilt"], -1, 1)))
    m = keys[["HARPNUM", "T_REC"]].merge(c[["HARPNUM", "T_REC", "gamma"]], on=["HARPNUM", "T_REC"], how="left",
                                         validate="one_to_one")
    if len(m) != len(keys) or not np.isfinite(m.gamma).all():
        raise ValueError("tilt not finite for every A4 record")
    return m.gamma.to_numpy(float)


def synthetic_gamma(keys, rng):
    """Fake response for dry runs: Joy slope 0.5 deg/deg growing with log flux, family-free noise."""
    lat = keys.lat.abs().to_numpy()
    lp = np.log10(keys.phi.to_numpy() / 1e21)
    return (0.5 + 0.1 * (lp - np.median(lp))) * lat + rng.normal(0, 12, len(keys))


# ---------------------------------------------------------------- analysis
def analyse(prim, ctrl, g_prim, g_ctrl, quick=False, known=None):
    out = dict(lat_c=LAT_C)
    keyp = dict(zip(zip(prim.HARPNUM, prim.T_REC), g_prim))
    keyc = dict(zip(zip(ctrl.HARPNUM, ctrl.T_REC), g_ctrl))
    both, counts = common_harps(prim, ctrl)
    out["counts"] = counts
    pn = prim[~prim.multi_noaa].reset_index(drop=True)
    pc = pn[pn.HARPNUM.isin(both)].reset_index(drop=True)
    cc = ctrl[ctrl.HARPNUM.isin(both)].sort_values("HARPNUM").reset_index(drop=True)
    pc = pc.sort_values("HARPNUM").reset_index(drop=True)
    gy = lambda f, k: np.array([k[(h, t)] for h, t in zip(f.HARPNUM, f.T_REC)])
    # C0, sequence of L1 D2 fits
    steps = {}
    if not quick:
        steps["S2"] = fit_l1(design_of(pn), gy(pn, keyp), "D2")
        steps["S2c"] = fit_l1(design_of(pc), gy(pc, keyp), "D2")
        steps["S3"] = fit_l1(design_of(cc), gy(cc, keyc), "D2")
        lu = np.log10(cc.USFLUX.to_numpy(float) / 1e21)
        steps["S4"] = fit_l1(design_of(cc), gy(cc, keyc), "D2", lcol=lu - float(np.median(lu)))
    out["C0_steps"] = steps
    # S5 = Will definition on the common control records, cycles 24-25
    grp = cc.cyc.astype(str) + cc.hemisphere
    cls5 = will_classes(cc.USFLUX.to_numpy(float), grp.to_numpy())
    f5 = class_fit(gy(cc, keyc), cc.lat.abs(), cls5, cc.family_id, 3)
    out["C0_S5"] = dict(slopes=slopes(f5), contrast=contrast(f5, 2, 0, LAT_C))
    # C1 Will on all control records without multi-NOAA
    cw = ctrl[~ctrl.multi_noaa].reset_index(drop=True)
    yw = gy(cw, keyc)
    cls = will_classes(cw.USFLUX.to_numpy(float), (cw.cyc.astype(str) + cw.hemisphere).to_numpy())
    c1 = {}
    variants = {"c24": cw.cyc == 24, "c24_N": (cw.cyc == 24) & (cw.hemisphere == "N"), "c24_S": (cw.cyc == 24) & (cw.hemisphere == "S"),
                "c25": cw.cyc == 25, "c24_25": np.ones(len(cw), bool),
                "c24_no_antiHale": (cw.cyc == 24) & (cw.hale_sign != -1)}
    for name, sel in variants.items():
        sel = np.asarray(sel, bool)
        for icpt in (True, False):
            if not icpt and name not in ("c24", "c24_25"):
                continue
            f = class_fit(yw[sel], cw.lat.abs()[sel], cls[sel], cw.family_id[sel], 3, intercept=icpt)
            ctr = contrast(f, 2, 0, LAT_C, intercept=icpt)
            ok = min(f["n"][0], f["n"][2]) >= 30
            c1[f"{name}{'' if icpt else '_forced'}"] = dict(slopes=slopes(f, icpt), contrast=ctr, readable=ok,
                                                           reading=reading(ctr["value"], ctr["se_cluster"]) if ok else "classe con meno di 30 HARP")
    out["C1_will"] = c1
    # C2 Sreedevi on the union of valid records
    rec = pd.concat([prim.assign(gamma=g_prim), ctrl.assign(gamma=g_ctrl)]).drop_duplicates(["HARPNUM", "T_REC"])
    c2 = {}
    for meas, col in (("P1", "phi"), ("USFLUX", "USFLUX")):
        reg, cnt = sreedevi_regions(rec, col)
        rm = ratio_of_means(reg)
        t3 = tertiles(reg.flux.to_numpy())
        f7 = class_fit(reg.gamma, reg.s, t3, reg.family_id, 3)
        ctr = contrast(f7, 2, 0, math.sin(math.radians(LAT_C)))
        c2[meas] = dict(counts=cnt, fig6=rm, fig7=dict(slopes=slopes(f7), contrast=ctr, reading=reading(ctr["value"], ctr["se_cluster"])))
    out["C2_sreedevi"] = c2
    # C3 BQ-D predicted contrasts between Will's large and small classes, flux measure of each coefficient
    c3 = {}
    hi, lo = set(cw.HARPNUM[(cls == 2) & (cw.cyc == 24)]), set(cw.HARPNUM[(cls == 0) & (cw.cyc == 24)])
    mp = lambda f, col, H: f[f.HARPNUM.isin(H)][col].to_numpy(float)
    known = known or {}
    for lab, (fr, col) in {"S0": (prim, "phi"), "S1": (pn, "phi"), "A1": (prim, "phi"), "A2a": (prim, "USFLUX")}.items():
        if lab in known:
            b, s = known[lab]
            c3[lab] = bqd_contrast(b, s, mp(fr, col, hi), mp(fr, col, lo))
    for lab, fr, col in (("S2", pn, "phi"), ("S2c", pc, "phi"), ("S3", cc, "phi"), ("S4", cc, "USFLUX")):
        if lab in steps:
            c3[lab] = bqd_contrast(steps[lab]["beta_l"], steps[lab]["beta_l_se"], mp(fr, col, hi), mp(fr, col, lo))
    out["C3_bqd_contrasts_c24_classes"] = c3
    return out


def known_results():
    r0 = json.loads((ROOT / RESULTS_USED["S0"]).read_text())["fits"]["D3"]
    r1 = json.loads((ROOT / RESULTS_USED["S1"]).read_text())["result"]
    ra = json.loads((ROOT / RESULTS_USED["A1"]).read_text())["result"]["D3"]["beta_l"]
    r2 = json.loads((ROOT / RESULTS_USED["A2a"]).read_text())["result"]
    a1_se = (ra["ci95"][1] - ra["ci95"][0]) / (2 * 1.96)          # normal-equivalent width, declared in the output
    return {"S0": (r0["beta_l"], r0["beta_l_se"]), "S1": (r1["beta_l"], r1["beta_l_se"]),
            "A1": (ra["median"], a1_se), "A2a": (r2["beta_l"], r2["beta_l_se"])}


# ---------------------------------------------------------------- selftest
def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {str(info)[:200]}", flush=True)

    import bq_smc_stability as BS
    prim, ctrl = frame("primary"), frame("control")
    ok("primary frame = BQ design frame (ordered keys)", bq_design.keys_sha256(prim) == bq_design.keys_sha256(bq_design.design_frame()))
    d_ref, d_new = BS.design(), design_of(prim)
    ok("design_of(primary) = bq_smc_stability.design()", all(np.array_equal(getattr(d_ref, k), getattr(d_new, k)) for k in ("t", "h", "s", "a", "lphi", "cell", "fam")))
    both, cnt = common_harps(prim, ctrl)
    ok("common HARP set and counts", 0 < cnt["common"] <= min(cnt["primary_no_multi"], cnt["control_no_multi"]) and cnt["lost_from_primary"] >= 0, cnt)
    rng = np.random.default_rng(2026120231)
    # class_fit recovers known slopes; clustered = HC1-like with singleton groups; contrast formula
    n = 3000
    x = rng.uniform(2, 35, n)
    cls = rng.integers(0, 3, n)
    m_true, b_true = np.array([0.3, 0.45, 0.6]), np.array([1.0, 0.0, -1.0])
    y = b_true[cls] + m_true[cls] * x + rng.normal(0, 8, n)
    f = class_fit(y, x, cls, np.arange(n), 3)
    est = np.array([s["m"] for s in slopes(f)])
    ok("class_fit recovers the slopes (|err| < 4 SE)", np.all(np.abs(est - m_true) < 4 * np.array([s["se_ols"] for s in slopes(f)])), est.round(3))
    ctr = contrast(f, 2, 0, LAT_C)
    manual = (f["beta"][5] - f["beta"][1]) * LAT_C + (f["beta"][4] - f["beta"][0])
    ok("contrast at 16 deg = (m2-m0)*16 + (b2-b0); clustered ~ OLS with singleton groups", abs(ctr["value"] - manual) < 1e-9 and 0.8 < ctr["se_cluster"] / ctr["se_ols"] < 1.25,
       f"{ctr['value']:.3f} se {ctr['se_cluster']:.3f}/{ctr['se_ols']:.3f}")
    dup = np.repeat(np.arange(n // 2), 2)                  # pairs in the same class and latitude sharing half the noise
    x2, cls2 = np.repeat(x[: n // 2], 2), np.repeat(cls[: n // 2], 2)
    y2 = b_true[cls2] + m_true[cls2] * x2 + np.repeat(rng.normal(0, 8, n // 2), 2) + rng.normal(0, 8, n)
    f2 = class_fit(y2, x2, cls2, dup, 3)
    c2 = contrast(f2, 2, 0, LAT_C)
    ok("family clustering widens the error when families share noise (ratio > 1.1, expected ~1.22)",
       c2["se_cluster"] / c2["se_ols"] > 1.1, f"{c2['se_cluster']:.3f} / {c2['se_ols']:.3f}")
    # Will thresholds per group
    mm = rng.lognormal(22, 0.6, 400)
    gg = np.repeat(["24N", "24S", "25N", "25S"], 100)
    wc = will_classes(mm, gg)
    good = all(((wc[gg == k] == 0) == (mm[gg == k] < 2 / 3 * np.median(mm[gg == k]))).all() and
               ((wc[gg == k] == 2) == (mm[gg == k] > 4 / 3 * np.median(mm[gg == k]))).all() for k in np.unique(gg))
    ok("Will classes: thresholds 2/3 and 4/3 of the median of each cycle x hemisphere", good)
    # Sreedevi window and 80 % rule on a hand-made case
    toy = pd.DataFrame(dict(HARPNUM=[1, 1, 2, 2, 3, 3], T_REC=list("abcdef"), LON_FWT=[0, 40, 10, 58, 5, 30],
                            phi=[10., 9., 10., 50., 10., 5.], gamma=[10., 20., 7., 99., 4., 50.], sinlat=[.2, .3, .25, .9, .1, .4],
                            family_id=[1, 1, 2, 2, 3, 3], cyc=[24] * 6))
    reg, cn = sreedevi_regions(toy, "phi")
    r1, r2, r3 = (reg.set_index("HARPNUM").loc[h] for h in (1, 2, 3))
    ok("Sreedevi: window 55 deg, 80 % of the peak, means; single-record count",
       r1.n_used == 2 and abs(r1.gamma - 15) < 1e-12 and r2.n_window == 1 and r2.flux == 10 and r3.n_used == 1 and r3.gamma == 4
       and cn["one_valid_record"] == 1 and cn["records_outside_window"] == 1, cn)
    # ratio of means: delta-method error close to a bootstrap
    rg = pd.DataFrame(dict(flux=rng.uniform(0, 7e22, 4000), s=rng.uniform(0.05, 0.6, 4000)))
    rg["gamma"] = 30 * rg.s + rng.normal(0, 10, 4000)
    rm = ratio_of_means(rg)
    b0 = rg[rg.flux < 1e22]
    boot = [b0.sample(len(b0), replace=True, random_state=i) for i in range(300)]
    bse = np.std([b.gamma.mean() / b.s.mean() for b in boot])
    ok("ratio of means: delta-method SE within 20 % of the bootstrap; flat trend recovered",
       abs(rm["bins"][0]["se"] / bse - 1) < 0.2 and abs(rm["fit"]["a"]) < 3 * rm["fit"]["a_se"], f"{rm['bins'][0]['se']:.3f} vs {bse:.3f}; a {rm['fit']['a']:.2f}±{rm['fit']['a_se']:.2f}")
    # L1 D2 on a small synthetic design recovers a positive flux slope
    from bq_core_selftest import synth_design
    d0 = synth_design(np.random.default_rng(36_461_500), n_t=30, n=160)
    lc = d0.lphi - np.median(d0.lphi)
    ys = (np.array([23.0, 25.0, 21.0, 22.0])[d0.cell] + 8.0 * lc) * d0.s + np.random.default_rng(36_461_501).normal(0, 8, d0.n)
    r = fit_l1(d0, ys, "D2")
    ok("fit_l1 D2 on a synthetic design: positive flux slope, finite error", r["beta_l"] > 0 and math.isfinite(r["beta_l_se"]), r)
    # BQ-D contrast arithmetic
    bc = bqd_contrast(10.0, 2.0, np.array([1e22, 1e22]), np.array([1e21]))
    ok("BQ-D contrast = beta * dlog10 * sin 16 deg", abs(bc["value"] - 10 * math.sin(math.radians(16))) < 1e-12 and abs(bc["dlog10"] - 1) < 1e-12)
    # whole analysis on real metadata with a fake response, without L1 fits; no tilt read
    t0 = time.time()
    out = analyse(prim, ctrl, synthetic_gamma(prim, rng), synthetic_gamma(ctrl, rng), quick=True, known={"S0": (9.0, 3.0)})
    ok("dry analysis on real metadata (quick): every section present, readable classes in cycle 24",
       {"C0_S5", "C1_will", "C2_sreedevi", "C3_bqd_contrasts_c24_classes"} <= set(out) and out["C1_will"]["c24"]["readable"],
       f"{time.time() - t0:.1f} s; counts {out['counts']}; Sreedevi P1 {out['C2_sreedevi']['P1']['counts']}")
    # tilt access refused without a receipt; the selftest never reads a tilt
    try:
        observed_gamma(prim.head(3), ROOT / "reviews/NO_SUCH_RECEIPT.json", "0" * 64)
        refused = False
    except ValueError:
        refused = True
    ok("tilt refused without a valid A4 receipt; no tilt read in the selftest", refused and not _TILT_READS)
    print(f"selftest: {sum(res)}/{len(res)}")
    return 0 if all(res) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--quick", action="store_true", help="skip the L1 fits (dry runs only)")
    ap.add_argument("--receipt")
    ap.add_argument("--receipt-sha256")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.out:
        ap.error("--out required")
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    prim, ctrl = frame("primary"), frame("control")
    t0 = time.time()
    if a.synthetic:
        rng = np.random.default_rng(2026120232)
        gp, gc = synthetic_gamma(prim, rng), synthetic_gamma(ctrl, rng)
        known = {"S0": (9.0, 3.0)}
        mode = "synthetic"
    else:
        if not (a.receipt and a.receipt_sha256):
            sys.exit("refused: observed run needs --receipt and --receipt-sha256")
        try:
            verify_receipt(a.receipt, a.receipt_sha256)
            known = known_results()
            gp, gc = observed_gamma(prim, a.receipt, a.receipt_sha256), observed_gamma(ctrl, a.receipt, a.receipt_sha256)
        except (ValueError, KeyError, OSError) as exc:
            sys.exit(f"refused: {exc}")
        from sharpbl import bq_observed as OBS
        import bq_woodbury_benchmark as W
        if not np.array_equal(gp, OBS.observed_gamma(W.design())):
            sys.exit("refused: primary tilts differ from the BQ response")
        mode = "observed"
    res = analyse(prim, ctrl, gp, gc, quick=a.quick, known=known)
    out.mkdir(parents=True)
    meta = dict(mode=mode, quick=a.quick, receipt_sha256=a.receipt_sha256, seconds=time.time() - t0,
                code_sha256={c: sha(ROOT / c) for c in CODE}, catalog_sha256=sha(CATALOG),
                note="A1 error = width of the 95 % interval / (2 x 1.96), normal-equivalent" if mode == "observed" else "fake response")
    (out / "RESULT.json").write_text(json.dumps(dict(meta=meta, result=res), indent=1, default=float) + "\n")
    print(json.dumps(dict(mode=mode, seconds=round(meta["seconds"], 1), counts=res["counts"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
