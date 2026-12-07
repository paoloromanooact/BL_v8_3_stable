"""B1 inputs and coverage from catalog flags and filenames; no field outcomes."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sharpbl.download_records import file_stem, record_dir

ROOT = Path.cwd()
CAT = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
BASES = [ROOT / "data/sharp" / d for d in ("fits", "fits_daily", "fits_p3")]
OUT = Path("/tmp/bl_b1_codex_20261207")
cols = ["HARPNUM", "T_REC", "role", "key_CAR_ROT", "lat_mean_deg", "family_id", "family_rank",
        "first_seen_on_disk", "valid_bl", "cycle_state", "lat_pos", "lat_neg", "phi_pos_mx", "phi_neg_mx"]
c = pd.read_csv(CAT, usecols=cols)
r = c.loc[c.role.isin(["primary", "both"]) & c.key_CAR_ROT.ge(2285) &
          c.key_CAR_ROT.lt(2296) & c.lat_mean_deg.gt(0)].copy()
assert len(r) == r.HARPNUM.nunique() == 303


def map_dir(harp, trec):
    stem = file_stem(int(harp), trec)
    for base in BASES:
        d = record_dir(base, trec)
        if all((d / f"{stem}.{ext}").is_file() for ext in ("Br.fits", "bitmap.fits", "keys.json")):
            return str(d)
    return ""


r["map_dir"] = [map_dir(row.HARPNUM, row.T_REC) for row in r.itertuples(index=False)]
r["map_files_local"] = r.map_dir.ne("")
r["geometry_candidate"] = r.valid_bl.eq(1) & np.isfinite(r[["lat_pos", "lat_neg", "phi_pos_mx", "phi_neg_mx"]]).all(axis=1)
r["candidate_primary"] = r.family_rank.eq(0)
r["CR"] = np.floor(r.key_CAR_ROT).astype(int)
r[["HARPNUM", "T_REC", "CR", "family_id", "family_rank", "first_seen_on_disk", "valid_bl",
   "cycle_state", "map_files_local", "map_dir", "geometry_candidate", "candidate_primary"]].to_csv(
    OUT / "B1_W_INVENTARIO.csv", index=False)


def summary(x):
    m, b = x.map_files_local, x.geometry_candidate
    return dict(n=len(x), all_map_files_local=int(m.sum()), candidate_bipole=int(b.sum()),
                both_possible=int((m & b).sum()), map_files_only=int((m & ~b).sum()),
                candidate_bipole_only=int((~m & b).sum()), neither=int((~m & ~b).sum()))


s = dict(all_W=summary(r), primary_family_rank0=summary(r[r.candidate_primary]),
         recurrence_family_rank_positive=summary(r[r.family_rank.gt(0)]),
         by_cr={int(cr): summary(x) for cr, x in r.groupby("CR")},
         catalog_sha256=hashlib.sha256(CAT.read_bytes()).hexdigest())
print(json.dumps(s, indent=2))
