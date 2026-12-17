#!/usr/bin/env python3
"""Equation (8), step C extended: test 5 of the April note (polar yield, eq. 23, first form) on cycles 23-25, with the
unfilled MDI synoptic maps (mdi.synoptic_Mr_96m) for the cycle-23 polar response. No SSN.

Rules: docs/PROTOCOL_EQ8_C_EXTENDED.md (frozen copy of the reviewed draft, rev. 3, Codex ACCETTO on 16 Dec).
Everything not stated otherwise is as step C (scripts/eq8_c_test5.py, imported, unchanged).

  YP(k; Delta) = s_c [Dbar_h(k + Delta) - Dbar_h(k)] / sum_{ARISE regions in [k-3, k+3], h} Phi * 1e22
  M0: YP = alpha_{c,h} + b1 T + b2 T^2;  M5: M0 + gamma |Tdot|  (T, Tdot from E-a2 at the centre k)

Primary (confirmatory, MDI era, native scale, cycle 23 only): gamma at Delta = 13 with the Delta = 26 control.
HMI era (post hoc), combined 23-25 (descriptive, only with a stable MDI -> HMI bridge), WSO (descriptive).

Run from the BL repository root.
  selftest                                   synthetic checks only
  dry                                        design counts and timing with a synthetic response (no B_r value used),
                                             written outside results/
  freeze --approval "<text>"                 freeze receipt (protocol, code, MDI and HMI maps, ARISE, predictors, audit)
  run                                        noise diagnostics, M0 residuals, calibration and power (written first),
                                             then the single observed fit
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.io import fits

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import eq8_c_test5 as C5  # noqa: E402  (frozen step C: belt moment, bootstrap, WLS maps, verdict, WSO)
import eq8_e_power as EB  # noqa: E402  (step E-b: ARISE reader and P1/P1c cycles)

PROTOCOL = Path("docs/PROTOCOL_EQ8_C_EXTENDED.md")
OUT = Path("results/EQ8_C_EXTENDED")
RECEIPT = OUT / "FREEZE_C_EXTENDED.json"
MDI_MAPS = Path("/storage/shared/gianluca/MDI_synoptic_Mr_unfilled")
AUDIT = Path("results/C_EXTENDED_MDI_AUDIT")
PREDICTORS = Path("results/EQ8_E/PREDICTORS_MDI_HMI.csv")
MDI_RANGE = (1909, 2104)
HMI_RANGE = (2097, 2316)
SWITCH = 2097                 # first HMI CR (ARISE and predictors); MDI maps up to 2104 (overlap 2097-2104)
K_MIN = 1916                  # k - 3 >= 1913: first complete CR after 1996-08-01
HALF, MIN_REGIONS, DBAR_MIN = 3, 3, 5
LAGS = (7, 13, 26)
LAG_PRIMARY, LAG_CHECK = 13, 26
BLOCK, BLOCK_SENS = 26, (13, 39)
N_BOOT = 2000
SIGN = {23: -1.0, 24: 1.0, 25: -1.0}
SEED_BOOT = 37_780_000        # + Delta (primary), +100 + Delta (L 13), +200 + Delta (L 39), +300 (WSO), +400 (combined)
SEED_HMI = 37_780_500         # + Delta: HMI-era post hoc bootstrap (as C, own offset inside the reserved range)
SEED_GEN = 37_781_000         # default_rng(SEED_GEN + 1000 slot + r)
N_NULL, NULL_MAX = 1000, 62   # calibrated if directional verdicts <= 62 / 1000
POWER = [(1, -0.20, 1000), (2, -0.10, 400), (3, -0.30, 400), (4, -0.50, 400)]
BRIDGE_TOL = 0.20


# ----------------------------------------------------------------------------- inputs

def mdi_moments(synthetic=None):
    """Belt moment per CR and hemisphere from the unfilled MDI maps (NaN if the map is absent or covers < 95 %).
    synthetic: function (cr, h) -> value used instead of B_r (dry run: only the finite-pixel cover is read)."""
    rows = []
    for cr in range(MDI_RANGE[0], MDI_RANGE[1] + 1):
        path = MDI_MAPS / f"mdi.synoptic_mr_96m.{cr}.data.fits"
        if not path.is_file():
            rows += [dict(cr=cr, hemisphere=h, D_g=np.nan, present=False) for h in "NS"]
            continue
        with fits.open(path) as hdus:
            hdu, = [x for x in hdus if x.is_image and x.header.get("NAXIS") == 2]
            if hdu.header["CAR_ROT"] != cr:
                raise ValueError(f"{path}: CAR_ROT differs from the name")
            img = hdu.data
            if synthetic is not None:
                img = np.where(np.isfinite(img), 1.0, np.nan)
            for h in "NS":
                d = C5.belt_moment(img, hdu.header, h)
                v = np.nan if d is None else (d if synthetic is None else synthetic(cr, h))
                rows.append(dict(cr=cr, hemisphere=h, D_g=v, present=True))
    return pd.DataFrame(rows)


def hmi_moments(synthetic=None):
    if synthetic is None:
        m = C5.polar_moments()
    else:
        rows = []
        for cr in range(C5.CR_RANGE[0], C5.CR_RANGE[1] + 1):
            ok = (C5.MAPS / f"hmi.Synoptic_Mr.{cr}.fits").is_file()
            rows += [dict(cr=cr, hemisphere=h, D_g=synthetic(cr, h) if ok else np.nan) for h in "NS"]
        m = pd.DataFrame(rows)
    m["present"] = m.D_g.notna() | m.cr.map(lambda c: (C5.MAPS / f"hmi.Synoptic_Mr.{c}.fits").is_file())
    return m


def dbar(moments, min_valid):
    """Centred 7-CR mean of D per hemisphere with at least min_valid valid maps."""
    lo, hi = int(moments.cr.min()), int(moments.cr.max())
    grid = np.arange(lo, hi + 1)
    out = {}
    for h in "NS":
        d = moments[moments.hemisphere == h].set_index("cr").D_g.reindex(grid).to_numpy()
        v = np.full(len(d), np.nan)
        for i in range(HALF, len(d) - HALF):
            win = d[i - HALF:i + HALF + 1]
            if np.isfinite(win).sum() >= min_valid:
                v[i] = np.nanmean(win)
        out[h] = pd.Series(v, index=grid)
    return out


def arise():
    f = EB.read_arise()
    cyc, _ = EB.assign_cycles(f)
    f["cycle"] = cyc                                     # NaN = AMBIGUOUS: a cell containing one is excluded
    return f


def predictors():
    p = pd.read_csv(PREDICTORS)
    return {h: p[p.hemisphere == h].set_index("cr")[["T", "Tdot_per_day"]] for h in "NS"}


# ----------------------------------------------------------------------------- cells

CELL_COLUMNS = ["k", "hemisphere", "cycle", "n_regions", "phi_sum_mx", "T", "abs_rate", "d0_g", "d1_g", "yp"]


def cells(f, pred, db, lag, k_range, cycles, present=None):
    """One row per (k, h): >= 3 ARISE regions of one (non-ambiguous) cycle in [k-3, k+3], cycle in `cycles`, Phi > 0,
    finite T and Tdot at k, both Dbar finite; `present`: set of CRs whose map must exist over [k-3, k+lag+3]."""
    rows = []
    for h in "NS":
        fh = f[f.hemisphere == h]
        for k in range(k_range[0], k_range[1] + 1):
            win = fh[fh.CR.between(k - HALF, k + HALF)]
            if len(win) < MIN_REGIONS or win.cycle.isna().any() or win.cycle.nunique() != 1:
                continue
            c = int(win.cycle.iloc[0])
            if c not in cycles:
                continue
            if present is not None and not all(x in present for x in range(k - HALF, k + lag + HALF + 1)):
                continue
            phi = float(win.phi.sum())
            t, r = pred[h]["T"].get(k, np.nan), pred[h]["Tdot_per_day"].get(k, np.nan)
            d0, d1 = db[h].get(k, np.nan), db[h].get(k + lag, np.nan)
            if not (phi > 0 and np.isfinite([t, r, d0, d1]).all()):
                continue
            rows.append(dict(k=k, hemisphere=h, cycle=c, n_regions=len(win), phi_sum_mx=phi, T=t, abs_rate=abs(r),
                             d0_g=d0, d1_g=d1, yp=SIGN[c] * (d1 - d0) / phi * 1e22))
    return pd.DataFrame(rows, columns=CELL_COLUMNS)


def primary_cells(f, pred, db_mdi, present_mdi, lag):
    k_max = min(MDI_RANGE[1] - lag - HALF, SWITCH - 1 - HALF)
    return cells(f, pred, db_mdi, lag, (K_MIN, k_max), (23,), present_mdi)


# ----------------------------------------------------------------------------- fit (design with intercepts per cycle x hemisphere)

def design(df, with_rate=True):
    groups = sorted({(int(c), h) for c, h in zip(df.cycle, df.hemisphere)})
    cols = [((df.cycle == c) & (df.hemisphere == h)).to_numpy(float) for c, h in groups]
    cols += [df["T"].to_numpy(), df["T"].to_numpy() ** 2]
    if with_rate:
        cols.append(df.abs_rate.to_numpy())
    return np.column_stack(cols), [f"alpha_{c}{h}" for c, h in groups] + ["beta_T", "beta_T2"] + \
        (["gamma_abs_rate"] if with_rate else [])


def weights(df, equal=False):
    return np.ones(len(df)) if equal else (df.phi_sum_mx / df.phi_sum_mx.mean()).to_numpy()


def gamma(df, y=None, equal=False):
    y = df.yp.to_numpy() if y is None else y
    M, _ = C5.wls_map(design(df)[0], weights(df, equal))
    return float(M[-1] @ y)


def coefficients(df, with_rate=True, equal=False):
    X, names = design(df, with_rate)
    M, keep = C5.wls_map(X, weights(df, equal))
    return dict(zip([n for n, k in zip(names, keep) if k], map(float, M @ df.yp.to_numpy())))


def m0_fit(df):
    X, _ = design(df, with_rate=False)
    M, keep = C5.wls_map(X, weights(df))
    return X[:, keep] @ (M @ df.yp.to_numpy())


def boot_maps(df, sets, equal=False):
    X, w = design(df)[0], weights(df, equal)
    g, m = [], []
    for idx in sets:
        M, _ = C5.wls_map(X[idx], w[idx])
        g.append(M[-1])
        m.append(w[idx] / w[idx].sum())
    return g, m


def ci_gamma(df, y, gmaps, sets):
    return C5.interval([g @ y[idx] for g, idx in zip(gmaps, sets)])


def gamma_with_ci(df, seed, block=BLOCK, equal=False):
    if len(df) < 10:
        return dict(n=len(df), note="fewer than 10 cells: not fitted")
    sets = C5.boot_sets(df.k.to_numpy(), block, N_BOOT, seed)
    g, _ = boot_maps(df, sets, equal)
    return dict(n=len(df), gamma=gamma(df, equal=equal), gamma_ci=ci_gamma(df, df.yp.to_numpy(), g, sets))


# ----------------------------------------------------------------------------- calibration and power (section 5)

def calibration(data, maps, sets):
    """Generator conditional on the design: M0 prediction + observed M0 residual x m_i (Bartlett, 26 CR, shared by
    hemispheres and lags). gamma never enters. Directional decision of section 4 (with the lag-26 control)."""
    pred0 = {lag: m0_fit(data[lag]) for lag in data}
    resid = {lag: data[lag].yp.to_numpy() - pred0[lag] for lag in data}
    allk = np.arange(min(d.k.min() for d in data.values()), max(d.k.max() for d in data.values()) + 1)
    df13 = data[LAG_PRIMARY]
    w13 = weights(df13)
    ybar = float(np.sum(w13 * df13.yp) / w13.sum())
    ci_mean = C5.interval([m @ df13.yp.to_numpy()[idx] for m, idx in zip(maps[LAG_PRIMARY][1], sets[LAG_PRIMARY])])
    sd_rate = float(df13.abs_rate.std(ddof=1))
    slots = [(0, 0.0, N_NULL)] + (POWER if ci_mean[0] > 0 else [])
    res = {}
    for slot, truth, n in slots:
        slope = truth * ybar / sd_rate
        counts = {v: 0 for v in C5.VERDICTS}
        for r in range(n):
            rng = np.random.default_rng(SEED_GEN + 1000 * slot + r)
            m_cr = pd.Series(C5.bartlett_multipliers(allk, rng, 1)[0], index=allk)
            ys = {lag: pred0[lag] + resid[lag] * m_cr.loc[data[lag].k].to_numpy() + slope * data[lag].abs_rate.to_numpy()
                  for lag in data}
            ci13 = ci_gamma(df13, ys[LAG_PRIMARY], maps[LAG_PRIMARY][0], sets[LAG_PRIMARY])
            counts[C5.verdict(ci13, gamma(data[LAG_CHECK], ys[LAG_CHECK]))] += 1
        res[f"{truth:+.2f}"] = dict(n=n, **{v: dict(count=c, frac=c / n, wilson=C5.wilson(c, n)) for v, c in counts.items()})
    null = res["+0.00"]
    directional = sum(null[v]["count"] for v in C5.VERDICTS if v != "indeciso")
    out = dict(null_directional=dict(count=directional, n=N_NULL, wilson=C5.wilson(directional, N_NULL)),
               calibrated=bool(directional <= NULL_MAX), weighted_mean_yield_13=ybar, weighted_mean_yield_13_ci=ci_mean,
               sd_abs_rate_13=sd_rate, simulated=res)
    if ci_mean[0] > 0 and "-0.20" in res:
        p20 = res["-0.20"]["resa minore associata a |Ṫ|"]
        out["power_minus_20"] = dict(frac=p20["frac"], wilson=p20["wilson"], adequate=bool(p20["wilson"][0] >= 0.80))
    else:
        out["power_minus_20"] = dict(note="non valutabile: resa media non identificata positiva", adequate=False)
    return out


def reading(cal, ci13, g26):
    if not cal["calibrated"]:
        return "non calibrato"
    v = C5.verdict(ci13, g26)
    if v == "indeciso" and not cal["power_minus_20"]["adequate"]:
        return "indeciso; non decidibile per potenza"
    return v


# ----------------------------------------------------------------------------- descriptive parts

def noise_diagnostics(m_mdi, m_hmi):
    """SD of consecutive-CR differences of D per instrument and hemisphere (includes solar evolution)."""
    out = {}
    for name, m, lo, hi in (("MDI_1909_2096", m_mdi, 1909, 2096), ("HMI_from_2097", m_hmi, 2097, 2316),
                            ("MDI_2097_2104", m_mdi, 2097, 2104), ("HMI_2097_2104", m_hmi, 2097, 2104)):
        for h in "NS":
            d = m[(m.hemisphere == h) & m.cr.between(lo, hi)].set_index("cr").D_g.reindex(range(lo, hi + 1))
            dd = d.diff().dropna()
            out[f"{name}_{h}"] = dict(n=int(len(dd)), sd_diff_g=float(dd.std(ddof=1)) if len(dd) > 1 else None)
    return out


def bridge(m_mdi, m_hmi):
    """Positive through-origin slope HMI = k MDI on paired 2097-2104 moments (both cover >= 95 %); stability rule."""
    a = m_mdi[m_mdi.cr.between(2097, 2104)].set_index(["cr", "hemisphere"]).D_g
    b = m_hmi[m_hmi.cr.between(2097, 2104)].set_index(["cr", "hemisphere"]).D_g
    p = pd.concat([a.rename("mdi"), b.rename("hmi")], axis=1).dropna().reset_index()

    def slope(q):
        den = float(np.sum(q.mdi ** 2))
        return float(np.sum(q.mdi * q.hmi) / den) if len(q) and den > 0 else None

    k = slope(p)
    others = {f"hemisphere_{h}": slope(p[p.hemisphere == h]) for h in "NS"}
    others.update({f"omit_{c}": slope(p[p.cr != c]) for c in sorted(p.cr.unique())})
    usable = k is not None and k > 0 and all(v is not None and v > 0 for v in others.values())
    stable = usable and all(abs(v / k - 1) <= BRIDGE_TOL for v in others.values())
    return dict(n_pairs=int(len(p)), k_joint=k, others=others, usable=bool(usable), stable=bool(stable))


def combined(m_mdi, m_hmi, k_bridge, f, pred, lag):
    m = pd.concat([m_mdi[m_mdi.cr <= SWITCH - 1].assign(D_g=lambda d: d.D_g * k_bridge),
                   m_hmi[m_hmi.cr >= SWITCH]])
    db = dbar(m, DBAR_MIN)
    df = cells(f, pred, db, lag, (K_MIN, HMI_RANGE[1]), (23, 24, 25))
    straddle = (df.k - HALF <= SWITCH - 1) & (df.k + HALF >= SWITCH)
    return df[~straddle].reset_index(drop=True)


def sharp_sum(df):
    """SHARP Phi over the same window and hemisphere (step C sample, C's rule: >= 3 HARP of one cycle), NaN when the
    rule fails or the SHARP cycle differs from the ARISE cycle (the yield sign comes from the cycle)."""
    reg = C5.regions()
    out = []
    for k, h, c in zip(df.k, df.hemisphere, df.cycle):
        w = reg[(reg.hemisphere == h) & reg.cr.between(k - HALF, k + HALF)]
        ok = len(w) >= MIN_REGIONS and w.cycle.nunique() == 1 and int(w.cycle.iloc[0]) == int(c)
        out.append(float(w.phi_mx.sum()) if ok else np.nan)
    return np.array(out)


def oob(df, lag):
    """Descriptive out-of-block error, M5 against M0 (as step C): blocks of 26 CR; training cells within lag + 6 CR of
    a block's edges excluded."""
    if len(df) < 20:
        return dict(note="fewer than 20 cells")
    y, w, k = df.yp.to_numpy(), weights(df), df.k.to_numpy()
    sse = {"M0": 0.0, "M5": 0.0}
    for start in range(int(k.min()), int(k.max()) + 1, BLOCK):
        test = (k >= start) & (k < start + BLOCK)
        train = (k < start - (lag + 6)) | (k >= start + BLOCK + lag + 6)
        if not test.any() or train.sum() < 20:
            continue
        for name, rate in (("M0", False), ("M5", True)):
            X = design(df, rate)[0]
            M, keep = C5.wls_map(X[train], w[train])
            pred = X[test][:, keep] @ (M @ y[train])
            sse[name] += float(np.sum(w[test] * (y[test] - pred) ** 2))
    return dict(sse=sse, relative_change=(sse["M5"] - sse["M0"]) / sse["M0"] if sse["M0"] else None)


# ----------------------------------------------------------------------------- the analysis

def analysis(out_dir, synthetic=None):
    t0 = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)
    f, pred = arise(), predictors()
    m_mdi, m_hmi = mdi_moments(synthetic), hmi_moments(synthetic)
    present_mdi = set(m_mdi[m_mdi.present].cr)
    db_mdi = dbar(m_mdi, DBAR_MIN)
    res = dict(noise_diagnostics=noise_diagnostics(m_mdi, m_hmi))
    m_mdi.to_csv(out_dir / "POLAR_MOMENT_MDI_BY_CR.csv", index=False)

    # primary: cells, bootstrap sets, M0 residuals, calibration and power, written BEFORE gamma is computed
    data = {lag: primary_cells(f, pred, db_mdi, present_mdi, lag) for lag in (LAG_PRIMARY, LAG_CHECK)}
    sets = {lag: C5.boot_sets(data[lag].k.to_numpy(), BLOCK, N_BOOT, SEED_BOOT + lag) for lag in data}
    maps = {lag: boot_maps(data[lag], sets[lag]) for lag in data}
    res["n_cells"] = {str(l): {"total": len(d), **d.hemisphere.value_counts().to_dict()} for l, d in data.items()}
    cal = calibration(data, maps, sets)
    (out_dir / "CALIBRATION_C_EXTENDED.json").write_text(json.dumps(cal, indent=2, default=float) + "\n")
    res["calibration"] = cal

    # the single observed fit (primary)
    df13, df26 = data[LAG_PRIMARY], data[LAG_CHECK]
    g13 = gamma(df13)
    ci13 = ci_gamma(df13, df13.yp.to_numpy(), maps[LAG_PRIMARY][0], sets[LAG_PRIMARY])
    g26 = gamma(df26)
    ci26 = ci_gamma(df26, df26.yp.to_numpy(), maps[LAG_CHECK][0], sets[LAG_CHECK])
    res["primary"] = dict(gamma_13=g13, gamma_13_ci=ci13, gamma_26=g26, gamma_26_ci_descriptive=ci26,
                          reading=reading(cal, ci13, g26))
    if cal["weighted_mean_yield_13_ci"][0] > 0:
        res["primary"]["gamma_star_13"] = g13 * cal["sd_abs_rate_13"] / cal["weighted_mean_yield_13"]
    res["models"] = {str(l): dict(M0=coefficients(d, False), M5=coefficients(d, True)) for l, d in data.items()}
    res["oob_descriptive_13"] = oob(df13, LAG_PRIMARY)

    # sensitivities of the primary
    sens = {}
    for i, L in enumerate(BLOCK_SENS):           # seeds 37_780_100 + Delta (L 13) and 37_780_200 + Delta (L 39)
        s_L = C5.boot_sets(df13.k.to_numpy(), L, N_BOOT, SEED_BOOT + 100 * (i + 1) + LAG_PRIMARY)
        sens[f"block_{L}"] = dict(gamma_13_ci=ci_gamma(df13, df13.yp.to_numpy(), boot_maps(df13, s_L)[0], s_L))
    db7 = dbar(m_mdi, 7)
    d7 = {lag: primary_cells(f, pred, db7, present_mdi, lag) for lag in (LAG_PRIMARY, LAG_CHECK)}
    sens["dbar_seven_valid"] = dict(n=len(d7[LAG_PRIMARY]), gamma_13=gamma(d7[LAG_PRIMARY]) if len(d7[LAG_PRIMARY]) > 10 else None,
                                    gamma_26=gamma(d7[LAG_CHECK]) if len(d7[LAG_CHECK]) > 10 else None)
    sens["equal_weights"] = dict(gamma_13=gamma(df13, equal=True), gamma_26=gamma(df26, equal=True))
    key = ["k", "hemisphere"]
    common = df13[key].merge(df26[key], on=key)
    c13 = df13.merge(common, on=key).sort_values(key).reset_index(drop=True)
    c26 = df26.merge(common, on=key).sort_values(key).reset_index(drop=True)
    sens["common_sample"] = dict(n=len(common), gamma_13=gamma(c13), gamma_26=gamma(c26))
    res["sensitivities"] = sens
    d7l = primary_cells(f, pred, db_mdi, present_mdi, 7)
    res["lag_7_descriptive"] = gamma_with_ci(d7l, SEED_BOOT + 7)

    # HMI era, post hoc (ARISE; SHARP descriptive on the same cells)
    hmi = {}
    db_hmi = dbar(m_hmi, DBAR_MIN)
    for lag in (LAG_PRIMARY, LAG_CHECK):
        dh = cells(f, pred, db_hmi, lag, (SWITCH + HALF, HMI_RANGE[1]), (24, 25))
        hmi[str(lag)] = gamma_with_ci(dh, SEED_HMI + lag)
        hmi[str(lag)]["oob_descriptive"] = oob(dh, lag)
        if lag == LAG_PRIMARY and len(dh) >= 10:
            s = sharp_sum(dh)
            ok = np.isfinite(s)
            da = dh[ok].reset_index(drop=True)                       # same subset for ARISE and SHARP
            ds = da.assign(phi_sum_mx=s[ok], yp=da.yp * da.phi_sum_mx / s[ok])
            hmi["13_same_subset_descriptive"] = dict(n=int(ok.sum()), n_all=len(dh),
                                                     arise=gamma_with_ci(da, SEED_HMI + 100 + lag),
                                                     sharp=gamma_with_ci(ds, SEED_HMI + 100 + lag))
    res["hmi_era_post_hoc"] = hmi

    # bridge and combined 23-25 (descriptive)
    br = bridge(m_mdi, m_hmi)
    res["bridge"] = br
    if br["stable"]:
        res["combined_descriptive"] = {str(lag): gamma_with_ci(combined(m_mdi, m_hmi, br["k_joint"], f, pred, lag),
                                                               SEED_BOOT + 400 + lag) for lag in (LAG_PRIMARY, LAG_CHECK)}
    else:
        res["combined_descriptive"] = dict(note="raccordo instabile o non usabile: le ere si riportano separatamente")

    # WSO (descriptive): paired with the primary cells at lag 13
    if synthetic is None:
        dw = cells(f, pred, dbar(C5.wso_moments(), DBAR_MIN), LAG_PRIMARY, (K_MIN, SWITCH - 1 - HALF), (23,))
        both = dw[key].merge(df13[key], on=key)
        dw = dw.merge(both, on=key).sort_values(key).reset_index(drop=True)
        dm = df13.merge(both, on=key).sort_values(key).reset_index(drop=True)
        span = int(both.k.max() - both.k.min() + 1) if len(both) else 0
        if len(both) >= 20 and span >= BLOCK:          # as step C: >= 20 paired cells over >= 26 CR
            sw = C5.boot_sets(dw.k.to_numpy(), BLOCK, N_BOOT, SEED_BOOT + 300 + LAG_PRIMARY)
            res["wso_descriptive"] = {n: dict(n=len(d), gamma_13=gamma(d), gamma_13_ci=ci_gamma(d, d.yp.to_numpy(),
                                                                                              boot_maps(d, sw)[0], sw))
                                      for n, d in (("wso", dw), ("mdi", dm))}
        else:
            res["wso_descriptive"] = dict(n=len(both), calendar_span_cr=span,
                                          note="fewer than 20 common cells or calendar shorter than 26 CR: not fitted")
    pd.concat([d.assign(lag_cr=l) for l, d in data.items()]).to_csv(out_dir / "YIELD_CELLS_PRIMARY.csv", index=False)
    res["seconds"] = round(time.time() - t0, 1)
    (out_dir / "FIT_C_EXTENDED.json").write_text(json.dumps(res, indent=2, default=float, ensure_ascii=False) + "\n")
    return res


# ----------------------------------------------------------------------------- freeze, run, dry, selftest

def inputs():
    me = Path(__file__).resolve().relative_to(Path.cwd())
    paths = [PROTOCOL, me, Path("scripts/eq8_c_test5.py"), Path("scripts/eq8_e_power.py"), EB.ARISE, PREDICTORS,
             C5.CATALOG, C5.COMMON, C5.WSO, MDI_MAPS / "SHA256SUMS", MDI_MAPS / "PROVENANCE.json"]
    paths += sorted(AUDIT.glob("*"))
    out = {str(p): C5.sha(p) for p in paths}
    out.update({p.name: C5.sha(p) for p in sorted(MDI_MAPS.glob("mdi.synoptic_mr_96m.*.fits"))})
    out.update({p.name: C5.sha(p) for p in sorted(C5.MAPS.glob("hmi.Synoptic_Mr.[0-9]*.fits"))})
    return out


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("C extended freeze requires the final protocol and Gianluca's approval")
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as fh:
        json.dump(dict(stage="EQ8_C_EXTENDED", approval=approval, seeds=dict(boot=SEED_BOOT, hmi=SEED_HMI, gen=SEED_GEN),
                       sha256=inputs()), fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("C extended refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_C_EXTENDED" or not str(r.get("approval", "")).strip() \
            or r.get("seeds") != dict(boot=SEED_BOOT, hmi=SEED_HMI, gen=SEED_GEN) or r.get("sha256") != inputs():
        raise SystemExit("C extended refused: receipt or fingerprints differ")


def run():
    verify_receipt()
    try:
        with (OUT / "RUN_STARTED").open("x") as fh:
            fh.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("C extended refused: a run was already started") from None
    res = analysis(OUT)
    products = ["POLAR_MOMENT_MDI_BY_CR.csv", "CALIBRATION_C_EXTENDED.json", "YIELD_CELLS_PRIMARY.csv",
                "FIT_C_EXTENDED.json"]
    with (OUT / "RUN_RECEIPT_C_EXTENDED.json").open("x") as fh:
        json.dump(dict(freeze_receipt_sha256=C5.sha(RECEIPT), products={p: C5.sha(OUT / p) for p in products}), fh,
                  indent=2)
        fh.write("\n")
    print(json.dumps(dict(n_cells=res["n_cells"], primary=res["primary"],
                          calibrated=res["calibration"]["calibrated"]), indent=1, default=float, ensure_ascii=False))


def dry(out_dir):
    """Design counts and timing with a synthetic polar response: B_r values are never used (finite cover only)."""
    rng = np.random.default_rng(1)
    noise = {}

    def synthetic(cr, h):
        key = (cr, h)
        if key not in noise:
            noise[key] = (1 if h == "N" else -1) * (0.5 - 0.004 * (cr - 1909)) + 0.05 * rng.standard_normal()
        return noise[key]

    res = analysis(out_dir, synthetic)
    print(json.dumps(dict(n_cells=res["n_cells"], seconds=res["seconds"], calibrated=res["calibration"]["calibrated"],
                          null_directional=res["calibration"]["null_directional"], bridge=res["bridge"]["stable"],
                          hmi={k: v.get("n") for k, v in res["hmi_era_post_hoc"].items()},
                          oob=res["oob_descriptive_13"]), indent=1, default=float))


def selftest():
    rng = np.random.default_rng(5)
    # 1. design: one intercept per (cycle, hemisphere) present; gamma recovered
    n = 320
    k = np.repeat(np.arange(1920, 2080), 2)
    df = pd.DataFrame(dict(k=k, hemisphere=np.tile(["N", "S"], 160), cycle=23, T=rng.uniform(1.5, 3, n),
                           abs_rate=rng.uniform(0, 0.003, n), phi_sum_mx=rng.uniform(1e22, 5e22, n)))
    df["yp"] = 1 + 0.2 * df["T"] - 0.05 * df["T"] ** 2 - 100 * df.abs_rate + rng.normal(0, 0.02, n)
    X, names = design(df)
    assert names[:2] == ["alpha_23N", "alpha_23S"] and X.shape[1] == 5
    assert abs(gamma(df) + 100) < 15, gamma(df)
    # 2. cells: cycle sign of cycle 23 is negative; ambiguous or mixed windows excluded; presence over [k-3, k+lag+3]
    f = pd.DataFrame(dict(CR=[1950] * 3 + [1951] * 3, hemisphere="N", cycle=[23, 23, 23, 23, np.nan, 23],
                          phi=[1e21] * 6))
    pred = {h: pd.DataFrame({"T": [2.0], "Tdot_per_day": [-0.001]}, index=[1951]) for h in "NS"}
    db = {h: pd.Series({1951: 1.0, 1964: 0.4}) for h in "NS"}
    assert cells(f, pred, db, 13, (1951, 1951), (23,)).empty                       # ambiguous region in the window
    f2 = f.assign(cycle=23)
    c = cells(f2, pred, db, 13, (1951, 1951), (23,))
    assert len(c) == 1 and np.isclose(c.yp.iloc[0], -1 * (0.4 - 1.0) / 6e21 * 1e22) and c.abs_rate.iloc[0] == 0.001
    assert cells(f2, pred, db, 13, (1951, 1951), (23,), present=set(range(1948, 1966))).empty
    assert len(cells(f2, pred, db, 13, (1951, 1951), (23,), present=set(range(1948, 1968)))) == 1
    # 3. bridge rule: identical scaled pairs are stable; one discordant CR makes it unstable
    mm = pd.DataFrame([dict(cr=c_, hemisphere=h, D_g=(1 + 0.1 * (c_ - 2097)) * (1 if h == "N" else -1))
                       for c_ in range(2097, 2105) for h in "NS"])
    hh = mm.assign(D_g=mm.D_g * 1.3)
    b = bridge(mm, hh)
    assert b["stable"] and abs(b["k_joint"] - 1.3) < 1e-12
    hh2 = hh.copy()
    hh2.loc[(hh2.cr == 2104), "D_g"] *= 3
    assert not bridge(mm, hh2)["stable"]
    # 4. calibration rule: 62 / 1000 directional passes, 63 does not; reading with power
    assert C5.wilson(62, 1000)[1] > 0.05 and 62 <= NULL_MAX < 63
    cal = dict(calibrated=True, power_minus_20=dict(adequate=False))
    assert reading(cal, [-1, 1], 0.0) == "indeciso; non decidibile per potenza"
    assert reading(dict(cal, calibrated=False), [-2, -1], -1) == "non calibrato"
    assert reading(cal, [-2, -1], -1) == "resa minore associata a |Ṫ|"
    # 5. calibration on a synthetic design: null directional rate near nominal, -50 % injected is found
    kk = np.repeat(np.arange(1916, 2088), 2)
    m = len(kk)
    base = pd.DataFrame(dict(k=kk, hemisphere=np.tile(["N", "S"], m // 2), cycle=23, T=2 + np.sin(kk / 20.0),
                             abs_rate=np.abs(np.cos(kk / 20.0)) * 0.002, phi_sum_mx=rng.uniform(1e22, 5e22, m)))
    base["yp"] = 0.5 + 0.02 * rng.standard_normal(m)
    data = {LAG_PRIMARY: base, LAG_CHECK: base.copy()}
    sets = {lag: C5.boot_sets(base.k.to_numpy(), BLOCK, 300, SEED_BOOT + lag) for lag in data}
    maps = {lag: boot_maps(data[lag], sets[lag]) for lag in data}
    global N_NULL, POWER
    saved = N_NULL, POWER
    try:
        N_NULL, POWER = 100, [(1, -0.50, 50)]
        cal = calibration(data, maps, sets)
        assert cal["null_directional"]["count"] <= 20, cal["null_directional"]
        assert cal["simulated"]["-0.50"]["resa minore associata a |Ṫ|"]["frac"] > 0.5, cal["simulated"]["-0.50"]
    finally:
        N_NULL, POWER = saved
    print("selftest ok")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("selftest", "dry", "freeze", "run"))
    p.add_argument("--approval", default="")
    p.add_argument("--out", default="/tmp/eq8_c_extended_dry")
    a = p.parse_args()
    if a.stage == "selftest":
        selftest()
    elif a.stage == "dry":
        if Path(a.out).resolve().is_relative_to(Path("results").resolve()):
            raise SystemExit("dry run must be written outside results/")
        dry(Path(a.out))
    elif a.stage == "freeze":
        freeze(a.approval)
    else:
        run()


if __name__ == "__main__":
    main()
