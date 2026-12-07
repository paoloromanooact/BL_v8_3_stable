"""Reconcile four pilot exposures with the MWO and HMI timing, without reading tilts."""
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.time import Time
from sharpbl import bq_design

out = Path("/tmp/bl_bqm_matching_20261207")
base = Path("data/sharp/metadata_inventory_mdi")
mdir = base / "schema_20261116_http_ac06138"
catalog = Path("results/P1/P1_SBL_CATALOG_BY_HARP.csv")
tri = pd.read_csv(out / "CANDIDATI_E_MAPPE_LOCALI.csv").query("same_day_HMI and same_tarp_day_two_poles_in_pilot")
tri["mwo_utc"] = pd.to_datetime(tri.mwo_time_utc, format="mixed")


def utc(x):
    x = x.str.removesuffix("_TAI").str.replace(".", "-", regex=False).str.replace("_", "T", regex=False)
    return pd.to_datetime(Time(x.tolist(), format="isot", scale="tai").utc.isot)


rows = []
for inventory, previous in [
    ("small_comparison_6d6fd12", "results/MDI_HMI_COMPARISON/run_9f80330"),
    ("second_sample_bbd719c", "results/MDI_HMI_SECOND_SAMPLE/run_be1b49e")]:
    pool = pd.read_csv(base / inventory / "selection/PAIRS.csv", usecols=["slot", "smarp_record", "hmi_record"])
    fits = pd.read_csv(Path(previous) / "PAIR_ROWS.csv",
                       usecols=["slot", "comparison", "cand_npos", "cand_nneg", "ref_npos", "ref_nneg", "diff_status"])
    pool = pool.merge(fits.query('comparison=="B"').drop(columns="comparison"), on="slot", validate="one_to_one")
    pool = pool.query("cand_npos>0 and cand_nneg>0").copy()
    pool[["TARPNUM","mdi_rec"]] = pool.smarp_record.str.split("|", regex=False, expand=True)
    pool[["HARPNUM_pilot","hmi_pilot_rec"]] = pool.hmi_record.str.split("|", regex=False, expand=True)
    pool["TARPNUM"] = pool.TARPNUM.astype(int)
    pool["HARPNUM_pilot"] = pool.HARPNUM_pilot.astype(int)
    rows.append(pool)

pool = pd.concat(rows, ignore_index=True)
m = pd.read_csv(mdir / "RECORDS_smarp_overlap.csv.gz", usecols=["TARPNUM","T_REC","T_OBS"]).drop_duplicates(["TARPNUM","T_REC"])
h = pd.read_csv(mdir / "RECORDS_hmi_overlap.csv.gz", usecols=["HARPNUM","T_REC","T_OBS"]).drop_duplicates(["HARPNUM","T_REC"])
pool = pool.merge(m.rename(columns={"T_REC":"mdi_rec","T_OBS":"mdi_obs"}), on=["TARPNUM","mdi_rec"], validate="many_to_one")
pool = pool.merge(h.rename(columns={"HARPNUM":"HARPNUM_pilot","T_REC":"hmi_pilot_rec","T_OBS":"hmi_pilot_obs"}),
                  on=["HARPNUM_pilot","hmi_pilot_rec"], validate="many_to_one")
pool["mdi_utc"] = utc(pool.mdi_obs)
pool["hmi_pilot_utc"] = utc(pool.hmi_pilot_obs)
pool["day_utc"] = pool.mdi_utc.dt.strftime("%Y-%m-%d")
t = tri.merge(pool, on=["TARPNUM","day_utc"], validate="one_to_one")
assert len(t)==4

primary = bq_design.design_frame()[["HARPNUM","T_REC"]]
noaa = pd.read_csv(catalog, usecols=["HARPNUM","T_REC","NOAA_AR"]).drop_duplicates(["HARPNUM","T_REC"])
primary = primary.merge(noaa,on=["HARPNUM","T_REC"],validate="one_to_one")
primary["day_utc"] = utc(primary.T_REC).strftime("%Y-%m-%d")
primary["noaa"] = pd.to_numeric(primary.NOAA_AR, errors="coerce")
primary = primary[primary.noaa.isin(t.noaa)]
primary = primary.merge(h,on=["HARPNUM","T_REC"], how="left",validate="one_to_one")
primary = primary[primary.T_OBS.notna()].copy()
primary["hmi_s2_utc"] = utc(primary.T_OBS)
primary = primary[["noaa","day_utc","HARPNUM","hmi_s2_utc","T_REC"]].rename(columns={"HARPNUM":"HARPNUM_s2","T_REC":"hmi_s2_rec"})
t = t.merge(primary,on=["noaa","day_utc"],validate="one_to_one")
assert len(t)==4
for a,b in (("mwo","mdi"),("mwo","hmi_pilot"),("mwo","hmi_s2"),("mdi","hmi_pilot")):
    t[f"abs_min_{a}_{b}"]=(t[f"{a}_utc"]-t[f"{b}_utc"]).abs().dt.total_seconds()/60
t["joint_span_pilot_min"] = (t[["mwo_utc","mdi_utc","hmi_pilot_utc"]].max(axis=1)-t[["mwo_utc","mdi_utc","hmi_pilot_utc"]].min(axis=1)).dt.total_seconds()/60
t.to_csv(out/"ORARI_E_POLARITA_QUATTRO_TERNE.csv",index=False)
print(t[["noaa","TARPNUM","HARPNUM_pilot","HARPNUM_s2","cand_npos","cand_nneg",
         "abs_min_mwo_mdi","abs_min_mwo_hmi_pilot","abs_min_mwo_hmi_s2","joint_span_pilot_min"]].round(1).to_string(index=False))
