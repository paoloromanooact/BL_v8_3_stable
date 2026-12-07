"""Covariate-only HMI inventory and radial-field pilot."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from sharpbl import bq_design, geometry, measure
from sharpbl.download_records import file_stem, record_dir
from tilt_within_harp import holdout_families

d = bq_design.design_frame()
base = Path("data/sharp/fits")
catalog = pd.read_csv("results/P1/P1_SBL_CATALOG_BY_HARP.csv", usecols=["HARPNUM", "T_REC", "role"])
control = catalog[catalog.role.isin(["control", "both"])].drop_duplicates("HARPNUM").set_index("HARPNUM").T_REC
d = d.assign(control=d.HARPNUM.map(control))


def available(harp, trec):
    if pd.isna(trec):
        return False
    stem = file_stem(int(harp), trec)
    folder = record_dir(base, trec)
    return all((folder / f"{stem}.{ext}").is_file() for ext in ("Br.fits", "bitmap.fits", "keys.json"))


d["primary_local"] = [available(h, t) for h, t in zip(d.HARPNUM, d.T_REC)]
d["control_local"] = [available(h, t) for h, t in zip(d.HARPNUM, d.control)]
hold = d.family_id.isin(holdout_families(d))
print(json.dumps(dict(n=len(d), n_families=int(d.family_id.nunique()), primary=int(d.primary_local.sum()),
                      control=int(d.control_local.sum()), holdout_harps=int(hold.sum()),
                      holdout_families=int(d.loc[hold, "family_id"].nunique())), indent=2), flush=True)
print(d.groupby(["cyc", "hemisphere"])[["primary_local", "control_local"]].agg(["size", "sum"]), flush=True)
rows = []
for r in d[d.primary_local].sample(n=128, random_state=20261207).itertuples():
    folder = record_dir(base, r.T_REC)
    stem = file_stem(int(r.HARPNUM), r.T_REC)
    br, _ = geometry.read_sharp(folder / f"{stem}.Br.fits")
    bm, _ = geometry.read_sharp(folder / f"{stem}.bitmap.fits")
    eligible = measure.base_mask(br, bm, bmap_min=1, max_abs_br=measure.MAX_ABS_BR_G)
    values = np.abs(br[eligible])
    rows.append(dict(HARPNUM=r.HARPNUM, T_REC=r.T_REC, cycle=r.cyc, hemisphere=r.hemisphere, n_pix=len(values),
                     Bmax_r_G=float(values.max()) if len(values) else np.nan,
                     Bp99_r_G=float(np.quantile(values, .99)) if len(values) else np.nan))
tab = pd.DataFrame(rows)
tab.to_csv("/tmp/bl_bmax_prediction_20261207/BMAX_RADIALE_PILOTA.csv", index=False)
print("pilot n",len(tab), "valid", int(tab.Bmax_r_G.notna().sum()))
for thr in (2000,2500):
    print("G",thr,"max",int((tab.Bmax_r_G>=thr).sum()),"p99",int((tab.Bp99_r_G>=thr).sum()))
