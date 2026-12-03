#!/usr/bin/env python3
"""B2 a posteriori checks (declared in CONTROLLI_POSTERIORI_B2.md before computing).

Pole filling (unfilled Mr vs pole-filled maps, same finite-pixel mask), local vs JSOC static polfil copies,
60-70 deg descriptive band, persistence sensitivity. No fit. The preregistered B2 outcome is unchanged.
"""
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np
from astropy.io import fits

LOCAL = "/storage/shared/gianluca/MWO_project/sunpy/data/hmi.synoptic_mr_polfil_720s.{}.Mr_polfil.fits"
EXT = "/storage/shared/gianluca/HMI_synoptic_Mr_unfilled"
MR = EXT + "/hmi.Synoptic_Mr.{}.fits"
JSOC_POLFIL = EXT + "/hmi.Synoptic_Mr_polfil.{}.fits"
OUT = Path(__file__).resolve().parent
CRS = range(2302, 2311)
BANDS = ((60, 75), (60, 70))
PRED = {"N": (-0.72, 0.21), "S": (1.96, 0.21)}
TARGET_CR, INITIAL_CR = 2308, 2303
WCS_KEYS = ("CTYPE1", "CTYPE2", "CUNIT2", "CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2", "CDELT1", "CDELT2", "CAR_ROT")


def load(path):
    with fits.open(path, memmap=False) as h:
        hdu = [x for x in h if x.data is not None and x.data.ndim == 2][0]
        return dict(hdu.header), np.asarray(hdu.data, dtype=float)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def latitude(hdr, ny):
    sinlat = hdr["CRVAL2"] + (np.arange(ny) + 1 - hdr["CRPIX2"]) * hdr["CDELT2"]
    return np.degrees(np.arcsin(np.clip(sinlat, -1, 1)))


def check_wcs(h1, h2, a, b, what):
    bad = [k for k in WCS_KEYS if h1.get(k) != h2.get(k)]
    if bad or a.shape != b.shape:
        sys.exit(f"WCS mismatch {what}: {bad} {a.shape} {b.shape}")


def main():
    rows, copies, inputs = [], [], []
    for cr in CRS:
        hl, bl = load(LOCAL.format(cr))
        hm, bm = load(MR.format(cr))
        check_wcs(hl, hm, bl, bm, f"local polfil vs Mr {cr}")
        assert int(hl["CAR_ROT"]) == cr
        jp = Path(JSOC_POLFIL.format(cr))
        hj, bj = load(jp) if jp.exists() else (None, None)
        if hj is not None:
            check_wcs(hl, hj, bl, bj, f"local vs JSOC polfil {cr}")
        for name, p, h in (("polfil_local", LOCAL.format(cr), hl), ("Mr", MR.format(cr), hm),
                           ("polfil_jsoc", str(jp), hj)):
            if h is not None:
                inputs.append({"CR": cr, "kind": name, "file": p, "sha256": sha(p), "DATE": h.get("DATE"),
                               "N_EXTRAP": h.get("N_EXTRAP"), "S_EXTRAP": h.get("S_EXTRAP")})
        lat = latitude(hl, bl.shape[0])
        for sign, hemi in ((1, "N"), (-1, "S")):
            for lo, hi in BANDS:
                sel = (np.abs(lat) >= lo) & (np.abs(lat) <= hi) & (np.sign(lat) == sign)
                L, M = bl[sel], bm[sel]
                obs = np.isfinite(M)
                row = {"CR": cr, "hemi": hemi, "band": f"{lo}_{hi}", "T_OBS": hl["T_OBS"],
                       "B_polfil_local": float(np.nanmean(L)), "f_obs": float(obs.mean()),
                       "B_Mr_obs": float(M[obs].mean()), "B_polfil_local_samemask": float(np.nanmean(L[obs])),
                       "B_polfil_jsoc": float(np.nanmean(bj[sel])) if bj is not None else ""}
                rows.append(row)
                if bj is not None:
                    J = bj[sel]
                    copies.append({"CR": cr, "hemi": hemi, "band": f"{lo}_{hi}",
                                   "max_abs_diff_G": float(np.nanmax(np.abs(L - J))),
                                   "mean_diff_local_minus_jsoc_G": float(np.nanmean(L) - np.nanmean(J)),
                                   "nan_masks_equal": bool(np.array_equal(np.isnan(L), np.isnan(J)))})
    for name, data in (("B2_POSTERIOR_CHECKS_BY_CR.csv", rows), ("B2_POSTERIOR_COPY_CHECK.csv", copies),
                       ("B2_POSTERIOR_INPUTS.csv", inputs)):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader(); w.writerows(data)

    def val(cr, hemi, col, band="60_75"):
        return next(r[col] for r in rows if r["CR"] == cr and r["hemi"] == hemi and r["band"] == band)

    summary = {"declaration_sha256": sha(OUT / "CONTROLLI_POSTERIORI_B2.md"), "target_CR": TARGET_CR}
    for hemi, (pred, sig) in PRED.items():
        obs = val(TARGET_CR, hemi, "B_polfil_local")
        pers = {"CR2303_local": val(INITIAL_CR, hemi, "B_polfil_local"),
                "CR2303_jsoc_static": val(INITIAL_CR, hemi, "B_polfil_jsoc"),
                "mean_CR2302_2304_local": float(np.mean([val(c, hemi, "B_polfil_local") for c in (2302, 2303, 2304)]))}
        summary[hemi] = {
            "predicted": pred, "sigma": sig, "observed_CR2308_polfil_local": obs,
            "abs_err_prediction": abs(obs - pred),
            "abs_err_persistence": {k: (abs(obs - v) if v != "" else None) for k, v in pers.items()},
            "persistence_values": pers,
            "CR2308_alternatives": {c: val(TARGET_CR, hemi, c) for c in
                                    ("B_Mr_obs", "B_polfil_local_samemask", "B_polfil_jsoc", "f_obs")},
            "CR2308_band_60_70_polfil_local": val(TARGET_CR, hemi, "B_polfil_local", "60_70"),
            "z_alternatives": {c: (val(TARGET_CR, hemi, c) - pred) / sig for c in
                               ("B_Mr_obs", "B_polfil_local_samemask") }}
    (OUT / "B2_POSTERIOR_CHECKS.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    sys.exit(main())
