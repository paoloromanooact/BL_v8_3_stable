"""Existing SMARP metadata and MWO catalogue keys only. No tilt read."""
from pathlib import Path
import pandas as pd
from astropy.time import Time

out = Path("/tmp/bl_bqm_matching_20261207")
root = Path("results/MWO_TILT_CATALOGUE_DEPOSIT_V1")
a = pd.read_csv(root / "MWO_TILT_CATALOGUE_ISOLATED_1974_2012.csv",
                usecols=["noaa", "day_utc", "mwo_time_utc", "cycle", "hemisphere"])
h = pd.read_csv(root / "COMPARISONS/S2_P1_MATCHED.csv", usecols=["noaa", "day"])
b = pd.read_csv("data/sharp/metadata_inventory_mdi/schema_20261116_http_ac06138/RECORDS_smarp_overlap.csv.gz",
                usecols=["TARPNUM", "T_OBS", "T_REC", "NOAA_AR", "NOAA_NUM", "QUALITY", "NPIX"])
b = b.drop_duplicates(["TARPNUM", "T_REC"])
bt = b.T_OBS.str.removesuffix("_TAI").str.replace(".", "-", regex=False).str.replace("_", "T", regex=False)
b["obs"] = pd.to_datetime(Time(bt.tolist(), format="isot", scale="tai").utc.isot)
b["day_utc"] = b.obs.dt.strftime("%Y-%m-%d")
a = a[a.day_utc.between(b.day_utc.min(), b.day_utc.max())]
for col in ("NOAA_NUM", "NOAA_AR", "NPIX"):
    b[col] = pd.to_numeric(b[col], errors="coerce")
b = b[(b.NOAA_NUM == 1) & (b.NOAA_AR > 0) & (b.NPIX > 0)].rename(columns={"NOAA_AR": "noaa"})
a["noaa"] = pd.to_numeric(a.noaa, errors="coerce")
h["noaa"] = pd.to_numeric(h.noaa, errors="coerce")
z = a.merge(b, on=["noaa", "day_utc"])
z["dt_min"] = (z.obs - pd.to_datetime(z.mwo_time_utc, format="mixed")).abs().dt.total_seconds()/60
z["n_tarps"] = z.groupby(["noaa", "day_utc"]).TARPNUM.transform("nunique")
z = z.sort_values(["noaa","day_utc","dt_min","obs","TARPNUM"]).drop_duplicates(["noaa","day_utc"])
z["same_day_HMI"] = pd.MultiIndex.from_frame(z[["noaa","day_utc"]]).isin(pd.MultiIndex.from_frame(h[["noaa","day"]]))
z.to_csv(out / "CANDIDATI_MWO_MDI.csv",index=False)
u = z[z.n_tarps==1]
print("MWO window",len(a),a.day_utc.min(),a.day_utc.max())
print("same day single NOAA and NPIX>0",len(z),"unique TARP",len(u))
for max_dt in (60,120,180):
 q=u[u.dt_min<=max_dt]
 print("tolerance minutes",max_dt,"candidates",len(q),"also HMI same day",int(q.same_day_HMI.sum()),"quality",q.QUALITY.value_counts().to_dict())
