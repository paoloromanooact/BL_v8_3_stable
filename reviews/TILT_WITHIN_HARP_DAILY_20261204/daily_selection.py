"""Metadata-only selection of the daily epochs (12:00 TAI) for the BQ HARPs, |LON_FWT| <= 50 deg, QUALITY in {0, 0x80},
USFLUX > 0. No tilt read. Writes the selection CSV given as argument."""
import glob, sys, numpy as np, pandas as pd
from pathlib import Path
R = Path("/home/gianluca/BL_v8_3_stable")
c = pd.read_csv(R / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", low_memory=False,
                usecols=["HARPNUM", "role", "phi_mx", "cycle", "valid_bl", "npos", "nneg", "cycle_state"])
keep = ((c.valid_bl == 1) & (c.npos >= 20) & (c.nneg >= 20) & (c.role != "control") & (c.phi_mx >= 1e21)
        & (c.cycle_state != "AMBIGUOUS") & c.cycle.isin([24, 25]))
bq = set(c[keep].HARPNUM)
meta = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "LAT_FWT", "USFLUX"])
                  for f in sorted(glob.glob(str(R / "data/sharp/metadata/sharp_meta_*.csv")))])
m = meta[meta.HARPNUM.isin(bq) & meta.T_REC.str.contains(r"_12:00:00") & meta.QUALITY.isin([0, 0x80])
         & (meta.USFLUX > 0) & (meta.LON_FWT.abs() <= 50)].sort_values(["HARPNUM", "T_REC"])
m = m.drop_duplicates(["HARPNUM", "T_REC"])
for w in (30, 40, 50):
    d = m[m.LON_FWT.abs() <= w]; n = d.groupby("HARPNUM").size()
    print(f"|LON|<={w}: records {len(d)}, HARPs {d.HARPNUM.nunique()}, HARPs with >=2 {int((n >= 2).sum())}, >=3 {int((n >= 3).sum())}, median per HARP {n.median():.0f}")
print("estimated size at ~0.40 MB/record: %.1f GB" % (len(m) * 0.40 / 1000))
if len(sys.argv) > 1:
    m.to_csv(sys.argv[1], index=False); print("written", sys.argv[1])
