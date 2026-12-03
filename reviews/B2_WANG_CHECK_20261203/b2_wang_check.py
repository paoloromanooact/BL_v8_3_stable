#!/usr/bin/env python3
"""B2: a posteriori check of Wang, Jiang & Luo 2026 polar-field prediction on HMI pole-filled synoptic maps.

Definitions are fixed in DEFINIZIONI_B2.md (written before reading the 2025-26 values). No fit.
"""
import csv, datetime as dt, hashlib, json, sys
from pathlib import Path
import numpy as np
from astropy.io import fits

DATA = "/storage/shared/gianluca/MWO_project/sunpy/data/hmi.synoptic_mr_polfil_720s.{}.Mr_polfil.fits"
OUT = Path(__file__).resolve().parent
CRS = range(2290, 2313)
PRED = {"N_60_75": (-0.72, 0.21), "S_60_75": (1.96, 0.21)}
TARGET = dt.datetime(2026, 3, 16)
INITIAL_CR = 2303


def tai(s):
    return dt.datetime.strptime(s.replace("_TAI", ""), "%Y.%m.%d_%H:%M:%S")


def measure(cr):
    path = DATA.format(cr)
    with fits.open(path, memmap=False) as h:
        hdu = [x for x in h if x.data is not None and x.data.ndim == 2][0]
        hdr, b = hdu.header, np.asarray(hdu.data, dtype=float)
    assert hdr["CTYPE2"] == "CRLT-CEA" and hdr["CUNIT2"] == "Sine Latitude", path
    assert int(hdr["CAR_ROT"]) == cr, path
    ny = b.shape[0]
    sinlat = hdr["CRVAL2"] + (np.arange(ny) + 1 - hdr["CRPIX2"]) * hdr["CDELT2"]
    lat = np.degrees(np.arcsin(np.clip(sinlat, -1, 1)))

    def band(lo, hi):
        rows = b[(np.abs(lat) >= lo) & (np.abs(lat) <= hi) & (np.sign(lat) == sign)]
        return float(np.nanmean(rows)), int(np.isfinite(rows).sum())

    row = {"CR": cr, "T_START": hdr["T_START"], "T_OBS": hdr["T_OBS"], "T_STOP": hdr["T_STOP"],
           "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}
    for sign, hemi in ((1, "N"), (-1, "S")):
        for lo, hi in ((60, 75), (60, 90)):
            row[f"B_{hemi}_{lo}_{hi}_G"], row[f"npix_{hemi}_{lo}_{hi}"] = band(lo, hi)
    row["B_net_full_G"] = float(np.nanmean(b))
    return row


def main():
    rows = [measure(cr) for cr in CRS]
    with open(OUT / "B2_POLAR_BANDS_BY_CR.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    by = {r["CR"]: r for r in rows}
    near = sorted(rows, key=lambda r: abs(tai(r["T_OBS"]) - TARGET))
    primary, three = near[0], sorted(near[:3], key=lambda r: r["CR"])
    result = {"target_date": TARGET.date().isoformat(), "primary_CR": primary["CR"],
              "three_CR": [r["CR"] for r in three], "initial_CR": INITIAL_CR,
              "definitions_sha256": hashlib.sha256((OUT / "DEFINIZIONI_B2.md").read_bytes()).hexdigest(),
              "sigma_HMI_three_CR_G": float(np.mean([abs(r["B_net_full_G"]) for r in three]))}
    for key, (pred, sig) in PRED.items():
        col = f"B_{key}_G"
        obs1, obs3, pers = primary[col], float(np.mean([r[col] for r in three])), by[INITIAL_CR][col]
        result[key] = {"predicted": pred, "sigma": sig, "observed_primary": obs1, "observed_three_CR": obs3,
                       "persistence_CR2303": pers, "diff_primary": obs1 - pred, "z_primary": (obs1 - pred) / sig,
                       "diff_three_CR": obs3 - pred, "z_three_CR": (obs3 - pred) / sig,
                       "abs_err_prediction": abs(obs1 - pred), "abs_err_persistence": abs(obs1 - pers)}
    (OUT / "B2_RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    sys.exit(main())
