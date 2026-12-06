"""Metadata only (no tilt): within-HARP share of the log-USFLUX variation explained by disk position (LON, LON^2 centred
per HARP), growth/decay phase counts, per window. Input DAILY_SELECTION.csv + hourly metadata for the max USFLUX within 60."""
import glob, numpy as np, pandas as pd
from pathlib import Path
R = Path("/home/gianluca/BL_v8_3_stable"); D = Path(__file__).parent
sel = pd.read_csv(D / "DAILY_SELECTION.csv"); sel["ell"] = np.log10(sel.USFLUX)
meta = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"]) for f in sorted(glob.glob(str(R / "data/sharp/metadata/sharp_meta_*.csv")))], ignore_index=True)
meta = meta[meta.HARPNUM.isin(sel.HARPNUM) & meta.QUALITY.isin([0, 0x80]) & (meta.LON_FWT.abs() <= 60) & (meta.USFLUX > 0)]
tmax = meta.loc[meta.groupby("HARPNUM").USFLUX.idxmax(), ["HARPNUM", "T_REC"]].rename(columns={"T_REC": "T_MAX"})
rows = []
for w in (30, 40, 50):
    d = sel[sel.LON_FWT.abs() <= w].copy()
    d = d[d.groupby("HARPNUM").HARPNUM.transform("size") >= 2].merge(tmax, on="HARPNUM", how="left")
    for col in ("ell", "LON_FWT"):
        d[col + "_c"] = d[col] - d.groupby("HARPNUM")[col].transform("mean")
    d["lon2_c"] = d.LON_FWT ** 2 - d.groupby("HARPNUM").LON_FWT.transform(lambda x: (x ** 2).mean())
    X = d[["LON_FWT_c", "lon2_c"]].values; y = d.ell_c.values
    b, *_ = np.linalg.lstsq(X, y, rcond=None); r2 = 1 - ((y - X @ b) ** 2).sum() / (y ** 2).sum()
    after = d.groupby("HARPNUM").apply(lambda g: pd.Series(dict(before=(g.T_REC < g.T_MAX).all(), after=(g.T_REC > g.T_MAX).all())), include_groups=False)
    rows.append(dict(window=w, harps=d.HARPNUM.nunique(), epochs=len(d), within_var_ell=float((y ** 2).sum()),
                     R2_disk_within=float(r2), slope_lon_per_10deg=float(b[0] * 10), coef_lon2=float(b[1]),
                     harps_all_before_max=int(after.before.sum()), harps_all_after_max=int(after.after.sum()),
                     harps_max_inside=int((~after.before & ~after.after).sum())))
out = pd.DataFrame(rows); out.to_csv(D / "DISK_PHASE_COUNTS.csv", index=False); print(out.to_string())
