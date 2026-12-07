"""Measure field covariates on existing HMI maps, with no tilt columns."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from sharpbl import bq_design, geometry, measure
from sharpbl.download_records import file_stem, record_dir

ROOT = Path.cwd()
MAPS = ROOT / "data/sharp/fits"
PILOT = ROOT / "reviews/BMAX_PREDICTION_CODEX_20261207/BMAX_RADIALE_PILOTA.csv"


def field(harp, trec):
    folder = record_dir(MAPS, trec)
    stem = file_stem(int(harp), trec)
    br, _ = geometry.read_sharp(folder / f"{stem}.Br.fits")
    bitmap, _ = geometry.read_sharp(folder / f"{stem}.bitmap.fits")
    header_keys = json.loads((folder / f"{stem}.keys.json").read_text())
    value = np.abs(br)
    core = measure.base_mask(br, bitmap, bmap_min=33, max_abs_br=measure.MAX_ABS_BR_G)
    legacy = measure.base_mask(br, bitmap, bmap_min=1, max_abs_br=measure.MAX_ABS_BR_G)
    if not core.any():
        raise ValueError(f"{harp} {trec}: empty P1 mask")
    return dict(Bmax_G=float(value[core].max()), Bp999_G=float(np.quantile(value[core], .999)),
                Bmax_bitmap1_G=float(value[legacy].max()), n_pixels=int(core.sum()), LON_FWT=float(header_keys["LON_FWT"]))


def main(out):
    design = bq_design.design_frame()
    pilot_keys = set(pd.read_csv(PILOT, usecols=["HARPNUM"]).HARPNUM)
    cat = pd.read_csv("results/P1/P1_SBL_CATALOG_BY_HARP.csv", usecols=["HARPNUM", "T_REC", "role"])
    controls = cat[cat.role.isin(["control", "both"])].set_index("HARPNUM").T_REC
    rows, paired = [], []
    for i, row in enumerate(design.itertuples(index=False), 1):
        p = field(row.HARPNUM, row.T_REC)
        rows.append(dict(HARPNUM=row.HARPNUM, T_REC=row.T_REC, cycle=row.cyc, hemisphere=row.hemisphere,
                         phi_mx=row.phi, activity=row.A_monthly, sinlat=row.sinlat, family_id=row.family_id, **p))
        if row.HARPNUM in pilot_keys:
            tc = controls.loc[row.HARPNUM]
            c = p if tc == row.T_REC else field(row.HARPNUM, tc)
            paired.append(dict(HARPNUM=row.HARPNUM, T_REC=row.T_REC, T_REC_control=tc,
                               **{f"control_{k}": v for k, v in c.items()}))
        if i % 250 == 0:
            print(f"{i}/{len(design)} mappe primarie", flush=True)
    data = pd.DataFrame(rows)
    pilot = data.merge(pd.DataFrame(paired), on=["HARPNUM", "T_REC"], validate="one_to_one")
    assert len(data) == 2485 and len(pilot) == 128
    data.to_csv(out / "CAMPO_PRIMARI.csv", index=False)
    pilot.to_csv(out / "CAMPO_APPAIATO.csv", index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    main(ap.parse_args().out)
