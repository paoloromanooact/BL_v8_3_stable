"""Covariate-only B1 pilot on 24 existing maps. No tilt, centroids, or transport."""
from pathlib import Path
import numpy as np
import pandas as pd
from sharpbl import geometry, measure
from sharpbl.download_records import file_stem

OUT = Path("/tmp/bl_b1_codex_20261207")
sources = pd.read_csv(OUT / "B1_STATI_FAMIGLIE_PRIMARIE.csv", usecols=["HARPNUM", "T_REC", "W", "quality_string"])
paths = pd.read_csv(OUT / "B1_W_INVENTARIO.csv", usecols=["HARPNUM", "T_REC", "map_dir"])
cases = sources[sources.W & sources.quality_string.isin(["NO_NEGATIVE", "NO_POSITIVE"])]
criteria = [(33, 100), (33, 50), (33, 25), (1, 100), (1, 50), (1, 25)]
sample = pd.concat([g.sample(12, random_state=20261207) for _, g in cases.groupby("quality_string")])
sample = sample.merge(paths, on=["HARPNUM", "T_REC"], validate="one_to_one")
out = []
for r in sample.itertuples(index=False):
    stem = file_stem(int(r.HARPNUM), r.T_REC)
    folder = Path(r.map_dir)
    b, _ = geometry.read_sharp(folder / f"{stem}.Br.fits")
    m, _ = geometry.read_sharp(folder / f"{stem}.bitmap.fits")
    for mask, threshold in criteria:
        x = b[measure.base_mask(b, m, mask, measure.MAX_ABS_BR_G)]
        pos, neg = x[x >= threshold], -x[x <= -threshold]
        npos, nneg = len(pos), len(neg)
        fpos, fneg = float(pos.sum()), float(neg.sum())
        ratio = min(fpos, fneg) / max(fpos, fneg) if max(fpos, fneg) else np.nan
        out.append(dict(HARPNUM=r.HARPNUM, T_REC=r.T_REC, initial_flag=r.quality_string, bitmap=mask, threshold_G=threshold,
                        n_pos=npos, n_neg=nneg, minority_over_majority=ratio,
                        both_any=npos>0 and nneg>0, both_20=npos>=20 and nneg>=20,
                        both_20_ratio20=npos>=20 and nneg>=20 and ratio>=0.2))
out = pd.DataFrame(out)
assert len(out)==24*len(criteria)
assert not out[(out.bitmap==33)&(out.threshold_G==100)].both_any.any()
out.to_csv(OUT / "PILOTA_POLARITA_24_MAPPE.csv", index=False)
print(out.groupby(["bitmap","threshold_G"]).agg(n=("HARPNUM","size"),any_pixels=("both_any","sum"),
      min20_each=("both_20","sum"),min20_and_flux_ratio_at_least_0_2=("both_20_ratio20","sum")).to_string())
