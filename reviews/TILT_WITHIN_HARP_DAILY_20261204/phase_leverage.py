"""Audit projected information by observed timing class, using only SHARP metadata."""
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
path = root / "reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv"
daily = pd.read_csv(path, usecols=columns)
meta = meta[meta.HARPNUM.isin(daily.HARPNUM) & meta.QUALITY.isin([0, 0x80])
            & (meta.LON_FWT.abs() <= 60) & (meta.USFLUX > 0)]
peak = meta.loc[meta.groupby("HARPNUM").USFLUX.idxmax(), ["HARPNUM", "T_REC"]]
peak = peak.rename(columns={"T_REC": "peak"})
daily = daily[daily.LON_FWT.abs() <= 40]
daily = daily[daily.groupby("HARPNUM").HARPNUM.transform("size") >= 2]
daily = daily.merge(peak, on="HARPNUM", validate="many_to_one")
daily = daily.merge(design_frame()[["HARPNUM", "sinlat"]], on="HARPNUM", validate="many_to_one")
g = daily.groupby("HARPNUM")
daily["timing"] = np.select(
    [g.T_REC.transform("max") < daily.peak, g.T_REC.transform("min") > daily.peak],
    ["only_before", "only_after"],
    default="peak_in_window",
)
daily["flux_column"] = daily.sinlat * np.log10(daily.USFLUX)
daily["lon2"] = daily.LON_FWT ** 2
columns = ["flux_column", "LON_FWT", "lon2"]
within = daily[columns] - g[columns].transform("mean")
x = within[["LON_FWT", "lon2"]].to_numpy()
y = within["flux_column"].to_numpy()
daily["leverage"] = (y - x @ np.linalg.lstsq(x, y, rcond=None)[0]) ** 2
audit = daily.groupby("timing").agg(HARP=("HARPNUM", "nunique"), epochs=("HARPNUM", "size"), leverage=("leverage", "sum"))
audit["share_pct"] = 100 * audit.leverage / audit.leverage.sum()
print(audit.to_string(float_format=lambda n: f"{n:.2f}"))
