"""Metadata only (no tilt read): within-HARP leverage sum_h sin^2(lat_h) sum_e (l_he - lbar_h)^2 on the BQ sample of
bq_design (P2 S rules), local epochs vs daily 12:00 sampling, and the implied SE of the 16-deg contrast for assumed
within-HARP epoch scatter sigma_w (white noise; autocorrelation would inflate it)."""
import glob, re, math, numpy as np, pandas as pd
from pathlib import Path
R = Path("/home/gianluca/BL_v8_3_stable")
c = pd.read_csv(R / "results/P1/P1_SBL_CATALOG_BY_HARP.csv", low_memory=False,
                usecols=["HARPNUM", "role", "lat_mean_deg", "phi_mx", "cycle", "valid_bl", "npos", "nneg", "cycle_state"])
keep = ((c.valid_bl == 1) & (c.npos >= 20) & (c.nneg >= 20) & (c.role != "control") & (c.phi_mx >= 1e21)
        & (c.cycle_state != "AMBIGUOUS") & c.cycle.isin([24, 25]))
bq = c[keep].drop_duplicates("HARPNUM").set_index("HARPNUM")
print("BQ-like HARPs:", len(bq))
s2 = np.sin(np.radians(bq.lat_mean_deg)) ** 2
rx = re.compile(r"hmi\.sharp_cea_720s\.(\d+)\.(\d{8}_\d{6})_TAI\.Br\.fits$")
loc = set()
for d in ("fits", "fits_p3"):
    for f in glob.glob(str(R / f"data/sharp/{d}/*/*.Br.fits")):
        m = rx.search(f)
        if m and int(m.group(1)) in bq.index and Path(f[:-8] + ".bitmap.fits").exists() and Path(f[:-8] + ".keys.json").exists():
            loc.add((int(m.group(1)), m.group(2)))
L = pd.DataFrame(sorted(loc), columns=["HARPNUM", "t"])
print("local complete records:", len(L), "HARPs", L.HARPNUM.nunique(), "epochs per HARP:", L.groupby("HARPNUM").size().value_counts().sort_index().to_dict())
meta = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"]) for f in sorted(glob.glob(str(R / "data/sharp/metadata/sharp_meta_*.csv")))])
meta = meta[meta.HARPNUM.isin(bq.index) & (meta.USFLUX > 0) & meta.LON_FWT.notna() & meta.QUALITY.isin([0, 0x80])]
meta["t"] = meta.T_REC.str.replace(r"^(\d{4})\.(\d\d)\.(\d\d)_(\d\d):(\d\d):(\d\d).*$", r"\1\2\3_\4\5\6", regex=True)
meta["ell"] = np.log10(meta.USFLUX)
loc_m = L.merge(meta, on=["HARPNUM", "t"])
daily = meta[meta.t.str.slice(9, 11) == "12"]
sin16 = math.sin(math.radians(16))
print("SE of the 16-deg contrast (deg per decade of flux) = sigma_w * sin16 / sqrt(leverage)")
for win in (30, 40):
    for lab, df in (("local", loc_m), ("daily", daily)):
        d = df[df.LON_FWT.abs() <= win].copy()
        g = d.groupby("HARPNUM").ell
        d["n"] = g.transform("size"); d = d[d.n >= 2]
        d["dev"] = (d.ell - d.groupby("HARPNUM").ell.transform("mean")) ** 2
        lev = float((d.dev * s2.reindex(d.HARPNUM).values).sum())
        se = {sw: sw * sin16 / math.sqrt(lev) for sw in (5, 10, 15, 20)}
        print(f"|LON|<={win} {lab:5s}: HARPs {d.HARPNUM.nunique():4d}, records {len(d):5d}, leverage {lev:7.2f}; SE16 for sigma_w 5/10/15/20 deg:",
              " / ".join(f"{v:.2f}" for v in se.values()))
