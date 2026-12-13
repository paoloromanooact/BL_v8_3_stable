"""Equation 8 R1/C2 preliminary checks on predictors only (draft rev. 2).

Reads keys, latitude, flux, separation and SHARP record times. Never reads tilt, Hale sign or any
efficiency column. Writes results/EQ8_HMI/R1_PRECHECKS/.
"""
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs

CATALOG = "results/EQ8_HMI/SOURCES/SOURCE_AND_JOY_BY_HARP.csv"
PREDICTOR_COLUMNS = ["HARPNUM", "T_REC", "role", "phi_mx", "d_cm", "lat_mean_deg", "cycle", "cycle_state",
                     "cr", "hemisphere", "family_id"]
MASKED = "results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv"
SPLIT = "results/EQ8_HMI/SPLIT/SPLIT_ACTIVITY.csv"
META = "/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv"
OUT = Path("results/EQ8_HMI/R1_PRECHECKS")
CARRINGTON_DAYS = 27.2753
CR_SYNODIC = 27.2752316
CR_EPOCH_JD = 2398140.2270  # start of CR C is CR_EPOCH_JD + C * CR_SYNODIC (Meeus)
WINDOWS = (3, 5, 7, 11, 15)
LAGS = range(7)
BLOCK_ORIGIN, BLOCK = 2100, 12
T_SCALE, RATE_SCALE = 10.0, 0.05


def series(frame, value):
    """Raw activity by hemisphere, indexed by consecutive CR (NaN where invalid)."""
    out = {}
    for h, g in frame.groupby("hemisphere"):
        s = g.set_index("cr")[value]
        out[h] = s.reindex(range(s.index.min(), s.index.max() + 1))
    return out


def sg(raw, w, deriv):
    """Centred Savitzky-Golay (quadratic) on complete windows only; rate in G/day."""
    c = savgol_coeffs(w, 2, deriv=deriv, delta=CARRINGTON_DAYS, use="dot")
    v = raw.to_numpy()
    out = np.full(len(v), np.nan)
    h = w // 2
    for k in range(h, len(v) - h):
        win = v[k - h:k + h + 1]
        if np.isfinite(win).all():
            out[k] = c @ win
    return pd.Series(out, index=raw.index)


def interp_at(s, x):
    """Linear interpolation between CR centres (n + 0.5); NaN unless both neighbours are valid."""
    n0 = np.floor(x - 0.5).astype(int)
    f = x - 0.5 - n0
    a = s.reindex(n0).to_numpy()
    b = s.reindex(n0 + 1).to_numpy()
    return (1 - f) * a + f * b


def predictors(activity, regions, x):
    """T (SG 7) and lags, rates for every window, at each region's fractional CR."""
    cols = {}
    for h in ("N", "S"):
        raw = activity[h]
        T7 = sg(raw, 7, 0)
        m = (regions.hemisphere == h).to_numpy()
        for lag in LAGS:
            cols.setdefault(f"T_lag{lag}", np.full(len(regions), np.nan))[m] = interp_at(T7, x[m] - lag)
        for w in WINDOWS:
            cols.setdefault(f"rate_w{w}", np.full(len(regions), np.nan))[m] = interp_at(sg(raw, w, 1), x[m])
    return pd.DataFrame(cols, index=regions.index)


def residualize(y, X, w):
    sw = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    return y - X @ beta


def composition(frame):
    """Cycle x hemisphere levels, Joy slope per cycle in |lat| - 15 deg, log flux, age."""
    groups = pd.get_dummies(frame.cycle.astype(str) + frame.hemisphere).to_numpy(float)
    lat = frame.lat_mean_deg.abs().to_numpy() - 15
    joy = np.column_stack([lat * (frame.cycle == c) for c in (24, 25)])
    return np.column_stack([groups, joy, np.log(frame.phi_mx), frame.age_days])


def wcorr(a, b, w):
    a, b = a - np.average(a, weights=w), b - np.average(b, weights=w)
    return float(np.sum(w * a * b) / np.sqrt(np.sum(w * a * a) * np.sum(w * b * b)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cat = pd.read_csv(CATALOG, usecols=PREDICTOR_COLUMNS)
    t = pd.to_datetime(cat.T_REC.str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
    x = ((t.map(pd.Timestamp.to_julian_date) - CR_EPOCH_JD) / CR_SYNODIC).to_numpy()
    # catalogue CR is the synoptic rotation of the record; fractional position must fall inside it
    cr_check = int(np.sum(np.floor(x).astype(int) != cat.cr))

    # region age from SHARP keyword records (first record of each HARP)
    first = {}
    for f in sorted(glob.glob(META)):
        m = pd.read_csv(f, usecols=["HARPNUM", "T_REC"])
        tm = pd.to_datetime(m.T_REC.str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S")
        for harp, v in tm.groupby(m.HARPNUM).min().items():
            first[harp] = min(first.get(harp, v), v)
    cat["age_days"] = (t - cat.HARPNUM.map(first)).dt.total_seconds() / 86400

    act = pd.read_csv(MASKED)
    act = act[act.status == "ok"] if "ok" in set(act.status) else act
    proxies = {p: series(act[act.method == m], "raw_activity_g")
               for p, m in (("masked", "source_mask"), ("integral", "unmasked"))}
    # reproduce the frozen SG 7 level and rate of the masked file from the raw series
    repro = {}
    for meth in ("source_mask", "unmasked"):
        ref = act[act.method == meth].set_index(["hemisphere", "cr"])
        raw = series(act[act.method == meth], "raw_activity_g")
        d_lvl = d_rate = 0.0
        for h in ("N", "S"):
            r = ref.loc[h]
            d_lvl = max(d_lvl, float(np.nanmax(np.abs(sg(raw[h], 7, 0).reindex(r.index) - r.activity_g))))
            d_rate = max(d_rate, float(np.nanmax(np.abs(sg(raw[h], 7, 1).reindex(r.index) - r.rate_g_per_day))))
        repro[meth] = dict(max_abs_level_g=d_lvl, max_abs_rate_g_per_day=d_rate)
    report = dict(regions=len(cat), cr_fraction_outside_catalogue_cr=cr_check, sg7_reproduction=repro,
                  age_missing=int(cat.age_days.isna().sum()),
                  age_days_quantiles=cat.age_days.quantile([.1, .5, .9]).round(2).tolist(),
                  cycle_state=cat.cycle_state.value_counts().to_dict())
    frames = {}
    for p, a in proxies.items():
        pr = predictors(a, cat, x)
        frames[p] = pr
        need = [f"T_lag{l}" for l in LAGS] + [f"rate_w{w}" for w in WINDOWS]
        common = pr[need].notna().all(axis=1) & cat.age_days.notna()
        per_w = {w: int((pr.T_lag0.notna() & pr[f"rate_w{w}"].notna()).sum()) for w in WINDOWS}
        sub = cat[common]
        cells = sub.groupby(["cr", "hemisphere"]).size()
        report[p] = dict(regions_per_window=per_w, common_regions=int(common.sum()),
                         common_cells=int(len(cells)), common_cells_ge3=int((cells >= 3).sum()),
                         common_cr=int(sub.cr.nunique()), common_cr_range=[int(sub.cr.min()), int(sub.cr.max())])
        cat[f"common_{p}"] = common

    # weights, Kish, leverage and collinearity on the primary (masked) common sample
    s = cat[cat.common_masked].copy()
    pr = frames["masked"].loc[s.index]
    w_phi = s.phi_mx.to_numpy() / s.phi_mx.mean()
    kish = float(w_phi.sum() ** 2 / np.sum(w_phi ** 2))
    top = s.phi_mx >= s.phi_mx.quantile(0.9)
    report["weights"] = dict(kish_n=round(kish, 1), n=len(s), top10pct_weight_share=round(float(w_phi[top].sum() / w_phi.sum()), 3))
    C = composition(s)
    T = pr.T_lag0.to_numpy() / T_SCALE
    block = np.floor((s.cr.to_numpy() - BLOCK_ORIGIN) / BLOCK).astype(int)
    lev, coll, part = {}, {}, {}
    for w in WINDOWS:
        R = pr[f"rate_w{w}"].to_numpy() / RATE_SCALE
        X = np.column_stack([C, T, T ** 2])
        for name, wt in (("phi", w_phi), ("equal", np.ones(len(s)))):
            r = residualize(R ** 2, X, wt)
            share = pd.Series(wt * r ** 2).groupby(block).sum()
            share /= share.sum()
            lev[f"w{w}_{name}"] = dict(top_block_cr=[int(BLOCK_ORIGIN + BLOCK * share.idxmax()), int(BLOCK_ORIGIN + BLOCK * share.idxmax() + BLOCK - 1)],
                                       top_share=round(float(share.max()), 3), equivalent_blocks=round(float(1 / np.sum(share ** 2)), 2),
                                       share_2280_2291=round(float(share.get((2280 - BLOCK_ORIGIN) // BLOCK, 0.0)), 3))
        G = composition(s)[:, :4]
        a2, b2 = residualize(T ** 2, G, w_phi), residualize(R ** 2, G, w_phi)
        rc = wcorr(a2, b2, w_phi)
        a3, b3 = residualize(T ** 2, C, w_phi), residualize(R ** 2, C, w_phi)
        rp = wcorr(a3, b3, w_phi)
        coll[f"w{w}"] = dict(corr_T2_rate2_within_group=round(rc, 3), corr_after_composition=round(rp, 3),
                             condition_number=round(float(np.sqrt((1 + abs(rp)) / (1 - abs(rp)))), 2))
        Xc = np.column_stack([G, T, T ** 2])
        for lab, v in (("rate", R), ("rate2", R ** 2), ("sign", np.sign(R))):
            rv = residualize(v, Xc, w_phi)
            for cov, cv in (("abs_lat", s.lat_mean_deg.abs().to_numpy()), ("log_phi", np.log(s.phi_mx.to_numpy())),
                            ("age", s.age_days.to_numpy())):
                part[f"w{w}_{lab}_{cov}"] = round(wcorr(rv, residualize(cv, Xc, w_phi), w_phi), 3)
    report["leverage"], report["collinearity"], report["partial_correlations"] = lev, coll, part

    # quartiles for delta, from the CR x hemisphere series of the common sample
    cells = pd.DataFrame({"cr": s.cr, "h": s.hemisphere, "T": pr.T_lag0, "r": pr.rate_w7.abs()}).groupby(["cr", "h"]).mean()
    report["delta_reference"] = dict(T_median_g=round(float(cells["T"].median()), 4),
                                     abs_rate_q1_g_per_day=round(float(cells.r.quantile(.25)), 5),
                                     abs_rate_q3_g_per_day=round(float(cells.r.quantile(.75)), 5))

    # cycle minimum from the masked HMI series itself (N + S, SG 7)
    tot = (sg(proxies["masked"]["N"], 7, 0) + sg(proxies["masked"]["S"], 7, 0)).dropna()
    mid = tot.loc[2180:2260]
    report["cycle_minimum_cr_masked"] = int(mid.idxmin())

    # measurement-error scales for eta: masked vs integral, split arms A vs B
    eta = {}
    for p, (a, b) in {"masked_vs_integral": (proxies["masked"], proxies["integral"])}.items():
        for h in ("N", "S"):
            j = pd.DataFrame({"a": a[h], "b": b[h]}).dropna()
            k = np.polyfit(j.b, j.a, 1)
            res = j.a - np.polyval(k, j.b)
            eta[f"{p}_{h}"] = dict(n=len(j), sd_residual_raw_g=round(float(res.std()), 4),
                                   sd_level_raw_g=round(float(j.a.std()), 4), lag1_autocorr=round(float(res.autocorr(1)), 3))
    sp = pd.read_csv(SPLIT)
    for h in ("N", "S"):
        g = sp[sp.hemisphere == h].pivot(index="cr", columns="arm", values="raw_activity_g").dropna()
        d = g.A - g.B
        eta[f"split_A_minus_B_{h}"] = dict(n=len(g), sd_difference_raw_g=round(float(d.std()), 4),
                                           sd_level_raw_g=round(float(g.mean(axis=1).std()), 4),
                                           lag1_autocorr=round(float(d.autocorr(1)), 3))
    report["eta_scales"] = eta

    # SHARP record-time inventory for T_sharp (missing day vs empty hemisphere)
    days, noon = set(), set()
    for f in sorted(glob.glob(META)):
        m = pd.read_csv(f, usecols=["T_REC"])
        days.update(m.T_REC.str[:10])
        noon.update(m.T_REC[m.T_REC.str[11:16] == "12:00"].str[:10])
    span = pd.date_range(pd.to_datetime(min(days), format="%Y.%m.%d"), pd.to_datetime(max(days), format="%Y.%m.%d"))
    report["sharp_inventory"] = dict(days_in_span=len(span), days_with_any_record=len(days),
                                     days_with_noon_record=len(noon), days_with_records_but_no_noon=len(days - noon))

    (OUT / "PRECHECKS.json").write_text(json.dumps(report, indent=1, default=int))
    cat[["HARPNUM", "cr", "hemisphere", "age_days", "common_masked", "common_integral"]].to_csv(OUT / "COMMON_SAMPLE.csv", index=False)
    print(json.dumps(report, indent=1, default=int))


if __name__ == "__main__":
    main()
