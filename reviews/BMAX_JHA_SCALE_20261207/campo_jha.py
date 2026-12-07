"""Field covariate on the Jha et al. (2020, arXiv:1912.13223) scale, no tilt columns read: |Br| smoothed with a 2D
Gaussian of FWHM 3 pixels (their noise smoothing), maximum over the P1 membership mask (bitmap >= 33, |Br| <= MAX_ABS_BR),
times 1.4 (their HMI-to-MDI factor, Liu et al. 2012). Also the unsmoothed maximum, to compare with Codex's scan."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import bq_design, geometry, measure  # noqa: E402
from sharpbl.download_records import file_stem, record_dir  # noqa: E402

SIGMA = 3.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
rows = []
d = bq_design.design_frame()
for i, r in enumerate(d.itertuples(index=False), 1):
    folder, stem = record_dir(ROOT / "data/sharp/fits", r.T_REC), file_stem(int(r.HARPNUM), r.T_REC)
    br, _ = geometry.read_sharp(folder / f"{stem}.Br.fits")
    bm, _ = geometry.read_sharp(folder / f"{stem}.bitmap.fits")
    core = measure.base_mask(br, bm, bmap_min=33, max_abs_br=measure.MAX_ABS_BR_G)
    b = np.where(np.isfinite(br), br, 0.0)
    sm = np.abs(gaussian_filter(b, SIGMA))
    rows.append(dict(HARPNUM=r.HARPNUM, T_REC=r.T_REC, Bmax_raw_G=float(np.abs(br[core]).max()), Bmax_smooth_G=float(sm[core].max()),
                     Bmax_jha_mdi_scale_G=1.4 * float(sm[core].max())))
    if i % 500 == 0:
        print(i, flush=True)
out = pd.DataFrame(rows)
out.to_csv(Path(__file__).parent / "CAMPO_JHA.csv", index=False)
print(len(out))
