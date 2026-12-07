"""B1, descriptive check (declared a posteriori selection, draft §5): for the 6 single-polarity patches of
MANIFEST_PILOTA_LOS_SEI_EPOCHE.csv, is the missing polarity just outside the HARP box? Full-disk HMI LOS magnetograms
(hmi.M_720s, downloaded by scarica_los.py). Approximate radial field B_los/mu; orthographic projection (error ~R/D ~ 0.3 deg
near the limb, declared); pixels with mu < 0.1 left out. Box = LONDTMIN..LONDTMAX x LATDTMIN..LATDTMAX of the SHARP metadata at
T_REC (longitude from the central meridian); rings = box widened by 2, 5, 10 deg minus the narrower box. Flux of each polarity
above 50 and 100 G (|B_los/mu|) per region; neighbouring HARP footprints from Codex's MAPPE_VICINE_6_EPOCHE.csv flagged
(the ring may hold another region's flux). LOS is not Br: a screening of where the opposite polarity is, not a measurement
for the balance. Nothing here changes B1.
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.io import fits

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAN = pd.read_csv(HERE / "MANIFEST_LOS_SCARICATI.csv")
NEAR = pd.read_csv(ROOT / "reviews/B1_CODEX_20261207/MAPPE_VICINE_6_EPOCHE.csv")
FLAGS = pd.read_csv(ROOT / "reviews/B1_CODEX_20261207/MANIFEST_PILOTA_LOS_SEI_EPOCHE.csv")[["HARPNUM", "initial_flag", "pilot_stratum"]]
MARGINS = (0.0, 2.0, 5.0, 10.0)
THRESHOLDS = (50.0, 100.0)


def heliographic(shape, k):
    """Stonyhurst latitude, longitude (deg) and mu of every pixel (orthographic approximation)."""
    ny, nx = shape
    jj, ii = np.mgrid[0:ny, 0:nx]
    di, dj = ii + 1.0 - k["CRPIX1"], jj + 1.0 - k["CRPIX2"]
    r = math.radians(k["CROTA2"])
    x = k["CDELT1"] * (math.cos(r) * di - math.sin(r) * dj)            # arcsec, helioprojective
    y = k["CDELT2"] * (math.sin(r) * di + math.cos(r) * dj)
    X, Y = x / k["RSUN_OBS"], y / k["RSUN_OBS"]
    rho2 = X ** 2 + Y ** 2
    on = rho2 < 1.0
    Z = np.sqrt(np.clip(1.0 - rho2, 0.0, None))
    b0 = math.radians(k["CRLT_OBS"])
    lat = np.degrees(np.arcsin(np.clip(Y * math.cos(b0) + Z * math.sin(b0), -1, 1)))
    lon = np.degrees(np.arctan2(X, Z * math.cos(b0) - Y * math.sin(b0)))
    return np.where(on, lat, np.nan), np.where(on, lon, np.nan), np.where(on, Z, np.nan)


def box_meta(harp, t_rec):
    m = pd.read_csv(ROOT / f"data/sharp/metadata/sharp_meta_{t_rec[:4]}_{t_rec[5:7]}.csv")
    r = m[(m.HARPNUM == harp) & (m.T_REC == t_rec)]
    if len(r) != 1:
        raise ValueError(f"metadata row for {harp} {t_rec}: {len(r)}")
    return r.iloc[0]


def main():
    rows, checks = [], []
    for r in MAN.merge(FLAGS, on="HARPNUM").itertuples(index=False):
        k = json.loads(Path(r.path.replace(".magnetogram.fits", ".keys.json")).read_text())
        with fits.open(r.path) as f:
            data = [h for h in f if h.data is not None][0].data.astype(float)
        lat, lon, mu = heliographic(data.shape, k)
        mt = box_meta(int(r.HARPNUM), r.T_REC)
        ok = np.isfinite(data) & np.isfinite(mu) & (mu >= 0.1)
        br = np.where(ok, data / np.where(ok, mu, 1.0), np.nan)
        apix = (math.radians(k["CDELT1"] / 3600.0) * k["DSUN_OBS"] * 100.0) ** 2   # cm^2, projected
        flux = np.where(ok, br * apix / np.where(ok, mu, 1.0), 0.0)                  # Mx, on the sphere
        maj = 1 if r.initial_flag == "NO_NEGATIVE" else -1
        # sanity: the LOS field at the HARP flux-weighted centre is dominated by the majority polarity
        cen = ok & (np.abs(lat - mt.LAT_FWT) < 1.0) & (np.abs(lon - mt.LON_FWT) < 1.0)
        checks.append(dict(HARPNUM=r.HARPNUM, disk_centre_lat=float(lat[int(k["CRPIX2"]) - 1, int(k["CRPIX1"]) - 1]), B0=k["CRLT_OBS"],
                           LON_FWT=mt.LON_FWT, LAT_FWT=mt.LAT_FWT, majority_sign=maj,
                           signed_flux_within_1deg_of_centre=float(flux[cen].sum()), n_pix_centre=int(cen.sum())))
        prev = np.zeros(data.shape, bool)
        for mg in MARGINS:
            inbox = ok & (lon >= mt.LONDTMIN - mg) & (lon <= mt.LONDTMAX + mg) & (lat >= mt.LATDTMIN - mg) & (lat <= mt.LATDTMAX + mg)
            ring = inbox & ~prev
            near = NEAR[(NEAR.target_HARP == r.HARPNUM) & (NEAR.approx_bbox_gap_deg <= mg)] if "target_HARP" in NEAR else NEAR.iloc[0:0]
            for th in THRESHOLDS:
                strong = ring & (np.abs(br) >= th)
                fmaj = float(np.abs(flux[strong & (np.sign(br) == maj)]).sum())
                fmin = float(np.abs(flux[strong & (np.sign(br) == -maj)]).sum())
                rows.append(dict(HARPNUM=r.HARPNUM, T_REC=r.T_REC, initial_flag=r.initial_flag, pilot_stratum=r.pilot_stratum,
                                 zone="box" if mg == 0 else f"ring_{prev_mg:g}_{mg:g}deg", threshold_G=th,
                                 n_pix=int(ring.sum()), flux_majority_Mx=fmaj, flux_minority_Mx=fmin,
                                 neighbour_HARPs_within_margin=";".join(str(int(h)) for h in near.nearby_HARP) if len(near) else "",
                                 LON_FWT=float(mt.LON_FWT), mu_centre=float(np.nanmedian(mu[ok & (np.abs(lat - mt.LAT_FWT) < 1) & (np.abs(lon - mt.LON_FWT) < 1)]))))
            prev, prev_mg = inbox, mg
    out = pd.DataFrame(rows)
    box = out[(out.zone == "box")].set_index(["HARPNUM", "threshold_G"]).flux_majority_Mx
    out["minority_over_box_majority"] = out.flux_minority_Mx / out.set_index(["HARPNUM", "threshold_G"]).index.map(box).to_numpy()
    out.to_csv(HERE / "LOS_ANELLI.csv", index=False)
    pd.DataFrame(checks).to_csv(HERE / "LOS_CONTROLLI.csv", index=False)
    print(pd.DataFrame(checks).round(3).to_string(index=False))
    show = out[out.threshold_G == 100.0][["HARPNUM", "initial_flag", "zone", "flux_majority_Mx", "flux_minority_Mx", "minority_over_box_majority",
                                          "neighbour_HARPs_within_margin", "LON_FWT"]]
    print(show.to_string(index=False, float_format=lambda v: f"{v:.3g}"))


if __name__ == "__main__":
    main()
