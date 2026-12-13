"""Pilot P0 (predictors only): daily hemispheric HMI activity from SHARP keywords vs synoptic |Br| proxy."""
import glob, numpy as np, pandas as pd
from scipy.signal import savgol_coeffs
META = "/storage/shared/gianluca/SHARP_BL/metadata/sharp_meta_*.csv"
SYN = "results/EQ8_HMI/HMI_MAGNETIC_ACTIVITY_BY_CR.csv"
OUT = "results/EQ8_HMI/DAILY_SHARP"
CR0_JD, CRD = 2398167.4, 27.2753  # CR 1 start (JD), Carrington period
rows = []
for f in sorted(glob.glob(META)):
    d = pd.read_csv(f, usecols=["HARPNUM", "T_REC", "LAT_FWT", "LON_FWT", "USFLUX", "QUALITY"])
    d = d[d.T_REC.str[11:16] == "12:00"]
    rows.append(d)
d = pd.concat(rows)
d = d[(d.LON_FWT.abs() <= 60) & (d.LAT_FWT.abs() <= 40) & np.isfinite(d.USFLUX)]
d["day"] = pd.to_datetime(d.T_REC.str[:10], format="%Y.%m.%d")
d["hemisphere"] = np.where(d.LAT_FWT >= 0, "N", "S")
daily = d.groupby(["day", "hemisphere"]).USFLUX.sum().unstack(fill_value=0.0)
alldays = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
present = daily.index
daily = daily.reindex(alldays)
print("days", len(alldays), "days with any 12:00 record", len(present))
jd = alldays.to_julian_date() + 0.5
cr = np.floor((jd - CR0_JD) / CRD).astype(int) + 1
out = {}
for h in "NS":
    s = daily[h]
    # rotational modulation: lag-27 d vs lag-13 d autocorrelation of daily anomalies around 81-d running mean
    an = s - s.rolling(81, center=True, min_periods=60).mean()
    ac = {L: an.autocorr(L) for L in (1, 7, 13, 27, 54)}
    out[h] = ac
    print(h, "autocorr of anomaly", {k: round(v, 3) for k, v in ac.items()})
crm = pd.DataFrame({"cr": cr, "N": daily.N.values, "S": daily.S.values}).groupby("cr").agg(["mean", "count"])
syn = pd.read_csv(SYN)
res = []
for h in "NS":
    m = crm[h]
    sy = syn[syn.hemisphere == h].set_index("cr")
    j = sy.join(m, how="inner")
    j = j[(j["count"] >= 20) & (j.status == "ok")]
    T_d = j["mean"].values / 1e22
    # same SG 7 CR (quadratic) smoothing and rate as the synoptic series, only full windows of consecutive CR
    sm, rt = savgol_coeffs(7, 2, use="dot"), savgol_coeffs(7, 2, deriv=1, delta=CRD, use="dot")
    idx = j.index.values
    S_d, R_d = np.full(len(j), np.nan), np.full(len(j), np.nan)
    for k in range(3, len(j) - 3):
        if idx[k + 3] - idx[k - 3] == 6:
            S_d[k], R_d[k] = sm @ T_d[k - 3:k + 4], rt @ T_d[k - 3:k + 4]
    ok = np.isfinite(R_d) & np.isfinite(j.activity_rate_g_per_day.values)
    r_lvl = np.corrcoef(T_d[np.isfinite(j.activity_g.values)], j.activity_g.values[np.isfinite(j.activity_g.values)])[0, 1]
    r_sm = np.corrcoef(S_d[ok], j.activity_smoothed_g.values[ok])[0, 1]
    r_rt = np.corrcoef(R_d[ok], j.activity_rate_g_per_day.values[ok])[0, 1]
    rho_rt = pd.Series(R_d[ok]).corr(pd.Series(j.activity_rate_g_per_day.values[ok]), method="spearman")
    res.append(dict(hemisphere=h, n_cr=len(j), n_rate=int(ok.sum()), r_level_raw=r_lvl, r_smoothed=r_sm,
                    r_rate=r_rt, spearman_rate=rho_rt, ac27=out[h][27], ac13=out[h][13]))
r = pd.DataFrame(res)
print(r.round(3).to_string(index=False))
import os; os.makedirs(OUT, exist_ok=True)
r.to_csv(f"{OUT}/P0_SUMMARY.csv", index=False)
daily.to_csv(f"{OUT}/P0_DAILY_SHARP_USFLUX_HEMISPHERE.csv", index_label="day")
