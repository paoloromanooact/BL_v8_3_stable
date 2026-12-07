"""B1 covariate-only search in the local Br cutouts, outside the HARP bitmap."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import distance_transform_edt
from sharpbl import geometry, measure
from sharpbl.download_records import file_stem

OUT = Path("/tmp/bl_b1_codex_20261207")
sample = (pd.read_csv(OUT / "PILOTA_POLARITA_24_MAPPE.csv", usecols=["HARPNUM", "T_REC", "initial_flag"])
          .drop_duplicates().merge(pd.read_csv(OUT / "B1_W_INVENTARIO.csv", usecols=["HARPNUM", "T_REC", "map_dir"]),
                                   on=["HARPNUM", "T_REC"], validate="one_to_one"))
rows = []
for r in sample.itertuples(index=False):
    stem = file_stem(int(r.HARPNUM), r.T_REC)
    folder = Path(r.map_dir)
    b, hdr = geometry.read_sharp(folder / f"{stem}.Br.fits")
    bm, _ = geometry.read_sharp(folder / f"{stem}.bitmap.fits")
    inside = np.isfinite(bm) & (bm >= 33)
    eligible = np.isfinite(b) & (np.abs(b) <= measure.MAX_ABS_BR_G)
    dy, dx = abs(float(hdr["CDELT2"])), abs(float(hdr["CDELT1"]))
    distance = distance_transform_edt(~inside, sampling=(dy, dx))
    # Distance to the first outside pixel in the projected image, not heliographic angle.
    ii, jj = np.where(inside)
    edge = min((ii.min() + 1) * dy, (b.shape[0] - ii.max()) * dy,
               (jj.min() + 1) * dx, (b.shape[1] - jj.max()) * dx)
    missing_sign = -1 if r.initial_flag == "NO_NEGATIVE" else 1
    for radius in (0.0, 0.5, 1.0, 2.0, float("inf")):
        sel = distance <= radius
        for threshold in (100, 50):
            vals = b[sel & eligible]
            pos, neg = vals[vals >= threshold], -vals[vals <= -threshold]
            fpos, fneg = float(pos.sum()), float(neg.sum())
            opposite = pos if missing_sign > 0 else neg
            ratio = min(fpos, fneg) / max(fpos, fneg) if max(fpos, fneg) else np.nan
            n_p1_opposite = int((b[inside & eligible] * missing_sign >= threshold).sum())
            rows.append(dict(HARPNUM=r.HARPNUM, T_REC=r.T_REC, initial_flag=r.initial_flag, radius_cea=radius,
                             threshold_G=threshold, n_pos=len(pos), n_neg=len(neg), n_p1_missing_polarity=n_p1_opposite,
                             n_outside_missing_polarity=len(opposite)-n_p1_opposite, edge_cea=edge,
                             reaches_edge=radius>=edge, minority_over_majority=ratio,
                             any_both=len(pos)>0 and len(neg)>0, both20=min(len(pos), len(neg))>=20,
                             both20_flux_ratio20=min(len(pos),len(neg))>=20 and ratio>=0.2))
out = pd.DataFrame(rows)
assert len(sample)==24 and len(out)==24*10
assert not out.loc[(out.radius_cea==0)&(out.threshold_G==100), "any_both"].any()
out.to_csv(OUT / "PILOTA_RIQUADRO_ESTESO.csv", index=False)
print(out.groupby(["threshold_G","radius_cea"]).agg(n=("HARPNUM","size"),any_pixels=("any_both","sum"),
      min20_each=("both20","sum"),min20_and_flux_ratio_at_least_0_2=("both20_flux_ratio20","sum"),
      reaches_cutout_edge=("reaches_edge","sum")).to_string())
print("100 G, full cutout, both20_ratio20 IDs:",
      out[(out.threshold_G==100)&(out.radius_cea==np.inf)&out.both20_flux_ratio20].HARPNUM.tolist())
