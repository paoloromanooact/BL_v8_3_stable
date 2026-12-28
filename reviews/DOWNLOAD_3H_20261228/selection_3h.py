"""Selection of the 3-hourly SHARP records (Gianluca's decision of 28 Dec 2026: download 3 h maps while the daily L1/L2 analysis
proceeds). Same HARPs as DAILY_SELECTION.csv; T_REC at 00, 03, ..., 21 TAI; |LON_FWT| <= 60 deg and USFLUX > 0 in the hourly
metadata; no QUALITY filter (QUALITY is kept in keys.json; filtering is an analysis decision). Records already present as daily
12:00 maps in fits_daily are not downloaded again. Order: growth-branch records (T_REC <= first hourly USFLUX maximum, as in
flux_max_time) first, then the rest, so that a partial download already covers emergence.
Reads only HARPNUM, T_REC, QUALITY, LON_FWT, USFLUX (no BL quantity).
    .venv/bin/python reviews/DOWNLOAD_3H_20261228/selection_3h.py"""
import glob
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
sel = pd.read_csv(ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv", usecols=["HARPNUM", "T_REC"])
harps = set(sel.HARPNUM)
m = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"])
               for f in sorted(glob.glob(str(ROOT / "data/sharp/metadata/sharp_meta_*.csv")))], ignore_index=True)
m = m[m.HARPNUM.isin(harps)].drop_duplicates(["HARPNUM", "T_REC"]).sort_values(["HARPNUM", "T_REC"])
# first hourly USFLUX maximum, same filter as flux_max_time (|LON| <= 60, QUALITY 0/0x80, USFLUX > 0)
q = m[m.QUALITY.isin([0, 0x80]) & (m.LON_FWT.abs() <= 60) & (m.USFLUX > 0)]
tmax = q.loc[q.groupby("HARPNUM").USFLUX.idxmax()].set_index("HARPNUM").T_REC
hh = m.T_REC.str[11:13].astype(int)
s = m[(hh % 3 == 0) & (m.T_REC.str[14:19] == "00:00") & (m.LON_FWT.abs() <= 60) & (m.USFLUX > 0)].copy()
s = s[~s.set_index(["HARPNUM", "T_REC"]).index.isin(sel.set_index(["HARPNUM", "T_REC"]).index)]
s["growth_first"] = s.T_REC <= s.HARPNUM.map(tmax)
s = s.sort_values(["growth_first", "HARPNUM", "T_REC"], ascending=[False, True, True])
s[["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "growth_first"]].to_csv(HERE / "SELECTION_3H.csv", index=False)
print(f"HARPs {s.HARPNUM.nunique()}, records {len(s)} (growth-branch first: {int(s.growth_first.sum())}), "
      f"QUALITY 0/0x80: {int(s.QUALITY.isin([0, 0x80]).sum())}, est. {len(s) * 1.07e-3:.0f} GB")
