"""Count usable before/after peak comparisons from metadata only."""
from pathlib import Path
import numpy as np
import pandas as pd
from sharpbl.bq_design import design_frame

root = Path("/home/gianluca/BL_v8_3_stable")
columns = ["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"]
meta = pd.concat(
    [pd.read_csv(p, usecols=columns) for p in sorted((root / "data/sharp/metadata").glob("sharp_meta_*.csv"))],
    ignore_index=True,
)
daily = pd.read_csv(root / "reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv", usecols=columns)
meta = meta[meta.HARPNUM.isin(daily.HARPNUM) & meta.QUALITY.isin([0, 0x80])
            & (meta.LON_FWT.abs() <= 60) & (meta.USFLUX > 0)]
peak = meta.loc[meta.groupby("HARPNUM").USFLUX.idxmax(), ["HARPNUM", "T_REC"]]
peak = peak.rename(columns={"T_REC": "peak"})
daily = daily.merge(peak, on="HARPNUM", validate="many_to_one")
daily = daily.merge(design_frame()[["HARPNUM", "sinlat"]], on="HARPNUM", validate="many_to_one")
daily = daily[daily.T_REC != daily.peak].copy()
daily["after"] = daily.T_REC > daily.peak
daily["flux_column"] = daily.sinlat * np.log10(daily.USFLUX)
daily["lon2"] = daily.LON_FWT ** 2

for width in (30, 40, 50):
    d = daily[daily.LON_FWT.abs() <= width]
    counts = d.groupby(["HARPNUM","after"]).size().unstack(fill_value=0)
    pairs = counts.min(axis=1)
    paired = d[d.HARPNUM.isin(pairs[pairs >= 2].index)].copy()
    center_cols = ["flux_column", "LON_FWT", "lon2"]
    within = paired[center_cols] - paired.groupby(["HARPNUM","after"])[center_cols].transform("mean")
    x = within.flux_column.to_numpy()
    a = paired.after.to_numpy()
    X = np.c_[x * ~a, x * a, within[["LON_FWT", "lon2"]].to_numpy()]
    covariance = np.linalg.inv(X.T @ X)
    contrast = np.array([-1., 1., 0., 0.])
    se_unit = np.sqrt(contrast @ covariance @ contrast) * np.sin(np.deg2rad(16))
    print(f"|LON|<={width}°: {int((pairs>=1).sum())} HARP straddle peak, "
          f"{int((pairs>=2).sum())} have >=2 visits each side, {len(paired)} visits; "
          f"white-noise SE of difference {10*se_unit:.2f}° or {20*se_unit:.2f}° "
          f"for sigma 10° or 20°")
