#!/usr/bin/env python3
"""P11b-1, docs/PROTOCOL_EQ8_P11B_DRAFT.md section 2 ("R1, C2 e confrontabilita fisica"): algebraic equivalence of the
MDI response (ARISE, reader E1 of H6 areas) with HMI 03 (`response_e_mm`) and MWO B1 (section 1), checked on
ARTIFICIAL bipoles only. Note of April, sections 3-5, eq. (3), (9), (13); eq. (8) through the response of P11c.

No catalogue value is read. Every input is a bipole built here:
  * two-point bipoles (pure algebra on the three formulas);
  * Gaussian bipoles measured with the ORIGINAL pipelines where they are importable:
      - HMI 03: python/sharpbl/measure.py measure_v84 on a synthetic oblique CEA patch (WCS via astropy), then the
        response formula of scripts/eq8_hmi_r1_observed.py:152-155;
      - MWO B1: measurement of scripts/t3_mwo_catalogue.py:282-300 (reproduced, mu = 1, no DPD window) and response of
        scripts/eq8_b1_mwo.py:137-140 (reproduced);
      - ARISE: ARparameters.py ARFlux / ARLocat / IDF / FDFBMR (imported from the ARISE folder, unchanged) on a
        synthetic 1440 x 3600 synoptic map, then E1/H6 efficiency (scripts/eq8_arise_efficiency_e1.py:93-95, imported).
Every reproduced function cites the original lines; when the original is importable the reproduction is checked
against it. Codex R1 point 6: the check to be frozen REQUIRES the five originals (cyc, geo, measure, AP, E1); paths and
SHA-256 are printed; if one is missing every check that uses it is marked INCOMPLETA and the exit code is 2.
Decisive argument (Codex R1 point 5, check D0): balanced point poles, same cycle, mean latitude != 0, tilt != 0 give
e_HMI/e^A = G(delta) = 1.001270 at 10 deg and 1.005095 at 20 deg, so no exact constant k exists.

  python3 scripts/eq8_p11b_bipoles.py   (exit 0: all checks OK; 1: a check failed; 2: verification incomplete)
"""

import math
import os
import sys

sys.dont_write_bytecode = True
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import warnings  # noqa: E402
from datetime import datetime  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ARISE_DIR = Path("/storage/shared/gianluca/ARISE/A-live-homogeneous-database-of-solar-active-regions-4.0")

R_REF = 6.96e10          # cm, scripts/eq8_arise_efficiency_e1.py:34 (RSUN_REF of our d_cm)
R_ARISE = 6.955e10       # cm, scripts/eq8_arise_efficiency_e1.py:35 = ARparameters.py:11 (rs = 695.5 Mm)
R_MWO_MM = 696.0         # Mm, scripts/eq8_b1_mwo.py:46
SIGMA_C = {23: -1.0, 24: 1.0}   # scripts/eq8_h6_areas.py:61 (sign of the cycle in e^A)
FACTOR_ARISE = 1.36      # scripts/eq8_e_power.py:51; ARISE README "Note"
HMI_THRESHOLD_G = 100.0  # python/sharpbl/measure.py:24
MWO_THRESH_G, MWO_MAX_G = 50.0, 4000.0   # scripts/mwo_pilot_tilt.py:46
T_REC = {23: "2001.06.15_00:00:00_TAI", 24: "2013.06.15_00:00:00_TAI"}   # outside the P1 overlap windows
CDELT_HMI = 0.06         # deg, synthetic SHARP-like patch
LON0 = 180.0

ORIG = {}
NOTES = []
REQUIRED = ("cyc", "geo", "measure", "AP", "E1")   # Codex R1 point 6: all originals required for the frozen check


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def original_files():
    """Path and SHA-256 of every imported original module (and of this script)."""
    out = {"script": (str(Path(__file__).resolve()), sha256(Path(__file__).resolve()))}
    for k in REQUIRED:
        if k in ORIG:
            p = Path(ORIG[k].__file__).resolve()
            out[k] = (str(p), sha256(p))
        else:
            out[k] = (None, None)
    return out


def load_originals():
    """Import the original functions without modifying them; record what is missing."""
    for p in (ROOT / "python", ROOT / "scripts"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    try:
        from sharpbl import cycle
        ORIG["cyc"] = cycle
    except Exception as exc:   # pragma: no cover
        NOTES.append(f"sharpbl.cycle non importabile ({exc!r}): uso la riproduzione")
    try:
        from sharpbl import geometry, measure
        ORIG["geo"], ORIG["measure"] = geometry, measure
    except Exception as exc:   # pragma: no cover
        NOTES.append(f"sharpbl.geometry/measure non importabili ({exc!r}): uso la riproduzione su griglia propria")
    try:
        if str(ARISE_DIR) not in sys.path:
            sys.path.append(str(ARISE_DIR))
        import ARparameters
        ORIG["AP"] = ARparameters
    except Exception as exc:   # pragma: no cover
        NOTES.append(f"ARparameters non importabile ({exc!r}): uso la riproduzione")
    try:
        import eq8_arise_efficiency_e1 as E1
        ORIG["E1"] = E1
    except Exception as exc:   # pragma: no cover
        NOTES.append(f"eq8_arise_efficiency_e1 non importabile ({exc!r}): uso la riproduzione")


# ----------------------------------------------------------------------------- reproductions (with line citations)

def expected_leading_sign(cycle, lat_deg):
    """python/sharpbl/cycle.py:59-62."""
    hemi = 1 if lat_deg >= 0 else -1
    return hemi if cycle % 2 == 1 else -hemi


def unit_vectors(lon_deg, lat_deg):
    """python/sharpbl/geometry.py:70-74."""
    lon, lat = np.radians(lon_deg), np.radians(lat_deg)
    c = np.cos(lat)
    return np.stack([c * np.cos(lon), c * np.sin(lon), np.sin(lat)], axis=-1)


def to_lonlat(v):
    """python/sharpbl/geometry.py:77-80."""
    v = np.asarray(v, float)
    v = v / np.linalg.norm(v)
    return float(np.degrees(np.arctan2(v[1], v[0]))), float(np.degrees(np.arcsin(np.clip(v[2], -1, 1))))


def weighted_centroid(lon_deg, lat_deg, weights):
    """python/sharpbl/geometry.py:83-91 (spherical centroid of |B|-weighted unit vectors)."""
    w = np.asarray(weights, float)
    v = (unit_vectors(lon_deg, lat_deg) * w[:, None]).sum(axis=0)
    return to_lonlat(v)


def great_circle_deg(lon1, lat1, lon2, lat2):
    """python/sharpbl/geometry.py:94-97."""
    a, b = unit_vectors(lon1, lat1), unit_vectors(lon2, lat2)
    return float(np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b)), np.dot(a, b))))


def tilt_deg(lead, follow):
    """python/sharpbl/geometry.py:100-119 (angle of lead -> follow in the tangent plane at the midpoint)."""
    a, b = unit_vectors(*lead), unit_vectors(*follow)
    m = a + b
    m = m / np.linalg.norm(m)
    west = np.array([-m[1], m[0], 0.0])
    west /= np.linalg.norm(west)
    north = np.cross(m, west)
    v = b - a
    return float(np.degrees(np.arctan2(np.dot(v, north), np.dot(v, west))))


def hmi_response(d_cm, lat_mean_deg, tilt, hale_sign):
    """HMI 03 `response_e_mm`: scripts/eq8_hmi_r1_observed.py:152-155 (e = d cos(lambda) sin(gamma) H, Mm)."""
    lat = np.asarray(lat_mean_deg, float)
    gamma = np.sign(lat) * np.degrees(np.arcsin(np.sin(np.radians(tilt))))
    shape = np.cos(np.radians(lat)) * np.sin(np.radians(gamma)) * hale_sign
    return np.asarray(d_cm, float) / 1e8 * shape


def mwo_gamma(lat_bar, tilt):
    """MWO `joy_gamma_deg`: scripts/t3_mwo_catalogue.py:426."""
    return math.copysign(1.0, lat_bar) * math.degrees(math.asin(math.sin(math.radians(tilt))))


def mwo_response(separation_deg, lat_flux_weighted_deg, joy_gamma_deg, leading_sign, hale_expected):
    """MWO B1 response: scripts/eq8_b1_mwo.py:137-140 (R_sun = 696 Mm)."""
    d = separation_deg * np.pi * R_MWO_MM / 180
    H = leading_sign * hale_expected
    lat = np.radians(lat_flux_weighted_deg)
    return d * np.cos(lat) * np.sin(np.radians(joy_gamma_deg)) * H


def e1_efficiency(sigma, D, phi, r_flux):
    """E1/H6 efficiency: scripts/eq8_arise_efficiency_e1.py:93-95; e = sigma 8 pi R_flux^2 R_ref D / (3 Phi), Mm."""
    if "E1" in ORIG:
        out = ORIG["E1"].efficiency(sigma, D, phi, r_flux)
        mine = sigma * 8 * np.pi * r_flux ** 2 * R_REF * D / (3 * phi) / 1e8
        assert np.allclose(out, mine, rtol=1e-14, atol=0), "E1 reproduction differs from the original"
        return out
    return sigma * 8 * np.pi * r_flux ** 2 * R_REF * D / (3 * phi) / 1e8


# ARISE (ARparameters.py) -- reproduced only as a fallback; the originals are used when importable.
_RS = 695.5                                   # ARparameters.py:11
_DX = np.deg2rad(360 / 3600)                  # ARparameters.py:15, 227/267
_DY = 2 / 1440                                # ARparameters.py:16
_PIX_MM2 = _DX * _DY * _RS ** 2               # ARparameters.py:19-20


def arise_flux(lab, img):
    """ARparameters.py:169-190 (one label)."""
    ar = img[lab == 1]
    return np.array([[ar[ar > 0].sum() * _PIX_MM2 * 1e16], [ar[ar < 0].sum() * _PIX_MM2 * 1e16]])


def arise_centroid(vals, locat):
    """ARparameters.py:24-53."""
    row = np.sum(vals * locat[0]) / np.sum(vals)
    col = np.sum(vals * locat[1]) / np.sum(vals)
    return np.degrees(np.arcsin((row + 0.5) / 1440 * 2 - 1)), (col + 0.5) / 3600 * 360


def arise_locat(lab, img):
    """ARparameters.py:56-99 (one label)."""
    mask = lab == 1
    out = np.zeros((6, 1))
    out[4, 0], out[5, 0] = arise_centroid(np.abs(img[mask]), np.where(mask))
    out[0, 0], out[1, 0] = arise_centroid(img[(img > 0) & mask], np.where((img > 0) & mask))
    out[2, 0], out[3, 0] = arise_centroid(np.abs(img[(img < 0) & mask]), np.where((img < 0) & mask))
    return out


def arise_idf(lab, img):
    """ARparameters.py:257-292 (flux balancing as Yeates 2020, then 3/(4 pi) sum B sin(lat) dx dy)."""
    ar = np.where(lab == 1, img, 0.0)
    p, n = ar[ar > 0].sum(), np.abs(ar[ar < 0]).sum()
    ar = np.where(ar > 0, ar * (p + n) / (2 * p), np.where(ar < 0, ar * (p + n) / (2 * n), 0.0))
    sinlat = (np.arange(1440) + 0.5) / 1440 * 2 - 1
    return np.array([3 / (4 * np.pi) * (ar.sum(axis=1) * sinlat).sum() * _DY * _DX])


def arise_idf_bmr(flux, loc):
    """ARparameters.py:359-372 (initial dipole with the BMR approximation)."""
    flux2 = np.mean(np.abs(flux), axis=0)
    return (3 / (4 * np.pi * _RS ** 2)) * flux2 * np.deg2rad(loc[0, :] - loc[2, :]) * np.cos(np.deg2rad(loc[4, :])) * 1e-16


def arise_parameters(lab, img):
    """Flux, locations, Di and Di_bmr of one label, originals if importable (then also checked against the copy)."""
    if "AP" in ORIG:
        AP = ORIG["AP"]
        flux, loc, idf = AP.ARFlux(lab, img), AP.ARLocat(lab, img), AP.IDF(lab, img)
        idf_bmr, _ = AP.FDFBMR(flux, loc, 6.44)
        assert np.allclose(flux, arise_flux(lab, img), rtol=1e-12, atol=0)
        assert np.allclose(loc, arise_locat(lab, img), rtol=1e-12, atol=1e-12)
        assert np.allclose(idf, arise_idf(lab, img), rtol=1e-9, atol=0)
        assert np.allclose(idf_bmr, arise_idf_bmr(flux, loc), rtol=1e-12, atol=0)
        return flux, loc, idf, idf_bmr
    flux, loc = arise_flux(lab, img), arise_locat(lab, img)
    return flux, loc, arise_idf(lab, img), arise_idf_bmr(flux, loc)


def hmi_measure_pixels(lon, lat, br, r_cm):
    """python/sharpbl/measure.py:148-198 (measure_v84) on pixel arrays (bitmap all >= 33, no CRLN_OBS)."""
    strong = np.isfinite(br) & (np.abs(br) >= HMI_THRESHOLD_G) & (np.abs(br) <= 10000.0)
    pos, neg = strong & (br >= HMI_THRESHOLD_G), strong & (br <= -HMI_THRESHOLD_G)
    lon_m, lat_m = weighted_centroid(lon[strong], lat[strong], np.abs(br[strong]))
    lp = weighted_centroid(lon[pos], lat[pos], br[pos])
    ln = weighted_centroid(lon[neg], lat[neg], -br[neg])
    d = great_circle_deg(*lp, *ln)
    t_np = tilt_deg(ln, lp)
    leading = 1 if abs(t_np) < 90.0 else -1
    lead, follow = (lp, ln) if leading == 1 else (ln, lp)
    return dict(d_cm=float(np.radians(d) * r_cm), lat_mean_deg=lat_m, tilt_deg=tilt_deg(lead, follow),
                leading_sign=leading, lat_pos=lp[1], lat_neg=ln[1])


def mwo_measure_pixels(lon, lat, br, cycle):
    """scripts/t3_mwo_catalogue.py:282-300 and 426-428 with mu = 1 and constant pixel area (no DPD window)."""
    elig = np.isfinite(br) & (np.abs(br) <= MWO_MAX_G)
    pos, neg = elig & (br >= MWO_THRESH_G), elig & (br <= -MWO_THRESH_G)
    wgt = np.abs(br)
    both = pos | neg
    lat_bar = float((lat[both] * wgt[both]).sum() / wgt[both].sum())   # arithmetic flux-weighted latitude
    geo = ORIG.get("geo")
    wc = geo.weighted_centroid if geo else weighted_centroid
    tl = geo.tilt_deg if geo else tilt_deg
    gc = geo.great_circle_deg if geo else great_circle_deg
    cp, cn = wc(lon[pos], lat[pos], wgt[pos]), wc(lon[neg], lat[neg], wgt[neg])
    t_np = tl(cn, cp)
    lead, follow = (cp, cn) if abs(t_np) < 90 else (cn, cp)
    leading = 1 if abs(t_np) < 90 else -1
    tilt = tl(lead, follow)
    gamma = mwo_gamma(lat_bar, tilt)
    hale_expected = cyc_sign(cycle, lat_bar)
    return mwo_response(gc(*cp, *cn), lat_bar, gamma, leading, hale_expected)


def cyc_sign(cycle, lat):
    if "cyc" in ORIG:
        v = ORIG["cyc"].expected_leading_sign(int(cycle), float(lat))
        assert v == expected_leading_sign(cycle, lat)
        return v
    return expected_leading_sign(cycle, lat)


# ----------------------------------------------------------------------------- artificial bipoles

def bipole_centres(lat0, sep_deg, joy_deg, lon0=LON0):
    """Leading (west = larger Carrington longitude) and following centres around the unit-vector midpoint (lon0, lat0),
    separation sep_deg on the great circle; joy_deg > 0 puts the leading polarity closer to the equator (Joy)."""
    h = 1.0 if lat0 >= 0 else -1.0
    m = unit_vectors(lon0, lat0)
    lo, la = np.radians(lon0), np.radians(lat0)
    e_lon = np.array([-np.sin(lo), np.cos(lo), 0.0])
    e_n = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    t = np.cos(np.radians(joy_deg)) * e_lon - h * np.sin(np.radians(joy_deg)) * e_n
    half = np.radians(sep_deg) / 2
    return to_lonlat(np.cos(half) * m + np.sin(half) * t), to_lonlat(np.cos(half) * m - np.sin(half) * t)


def polarity_signs(cycle, lat0, hale):
    p_lead = expected_leading_sign(cycle, lat0) * (1 if hale else -1)
    return p_lead, -p_lead


def field(lon, lat, blobs, sigma_deg):
    """Sum of isotropic Gaussian blobs on the sphere: blobs = [(lon_c, lat_c, B0 signed)]."""
    u = unit_vectors(lon, lat)
    out = np.zeros(np.shape(lon))
    for (lc, tc, b0) in blobs:
        cosang = np.clip(u @ unit_vectors(lc, tc), -1, 1)
        out += b0 * np.exp(-np.degrees(np.arccos(cosang)) ** 2 / (2 * sigma_deg ** 2))
    return out


def hmi_patch(blobs, sigma, half_width, lat0, cycle):
    """Original measure_v84 on a synthetic oblique CEA patch (SHARP-like header); also the reproduction on the same
    pixels. Returns the measured quantities and the pixel arrays (for MWO)."""
    n = int(np.ceil(2 * half_width / CDELT_HMI)) | 1
    if "measure" in ORIG:
        from astropy.io import fits
        h = fits.Header()
        h.update(NAXIS=2, NAXIS1=n, NAXIS2=n, CTYPE1="CRLN-CEA", CTYPE2="CRLT-CEA", CUNIT1="deg", CUNIT2="deg",
                 CRPIX1=(n + 1) / 2, CRPIX2=(n + 1) / 2, CRVAL1=LON0, CRVAL2=lat0, CDELT1=CDELT_HMI, CDELT2=CDELT_HMI,
                 RSUN_REF=R_REF / 100, T_REC=T_REC[cycle])
        lon, lat = ORIG["geo"].lonlat_maps(h, (n, n))
        br = field(lon, lat, blobs, sigma)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = ORIG["measure"].measure_v84(br, np.full(br.shape, 34.0), h)
        assert out["valid_bl"] == 1 and out["cycle"] == cycle, out.get("quality_string")
        mine = hmi_measure_pixels(lon.ravel(), lat.ravel(), br.ravel(), R_REF)
        for k in ("d_cm", "lat_mean_deg", "tilt_deg", "leading_sign"):
            assert np.isclose(mine[k], out[k], rtol=1e-9, atol=1e-9), (k, mine[k], out[k])
        meas = dict(d_cm=out["d_cm"], lat_mean_deg=out["lat_mean_deg"], tilt_deg=out["tilt_deg"],
                    hale_sign=out["hale_sign"], lat_pos=out["lat_pos"], lat_neg=out["lat_neg"])
        return meas, lon.ravel(), lat.ravel(), br.ravel()
    # fallback: regular lon/lat grid with cos(lat) area weights folded into B (equal-area emulation)
    g = np.arange(-half_width, half_width + 1e-9, CDELT_HMI)
    lon, lat = np.meshgrid(LON0 + g / np.cos(np.radians(lat0)), lat0 + g)
    br = field(lon, lat, blobs, sigma)
    mine = hmi_measure_pixels(lon.ravel(), lat.ravel(), br.ravel(), R_REF)
    mine["hale_sign"] = 1 if mine["leading_sign"] == expected_leading_sign(cycle, mine["lat_mean_deg"]) else -1
    return mine, lon.ravel(), lat.ravel(), br.ravel()


SIN_ROW = (np.arange(1440) + 0.5) / 1440 * 2 - 1       # ARparameters.py:49 / FITS CRPIX2 = 720.5, CDELT2 = 2/1440
LAT_ROW = np.degrees(np.arcsin(SIN_ROW))
LON_COL = (np.arange(3600) + 0.5) / 3600 * 360         # ARparameters.py:51


def arise_map(blobs, sigma, box, label_floor=1.0):
    """Synthetic synoptic map 1440 x 3600 (rows uniform in sin(lat), as ARISE and the JSOC headers) with one label."""
    img = np.zeros((1440, 3600))
    (la0, la1), (lo0, lo1) = box
    rows = np.flatnonzero((LAT_ROW >= la0) & (LAT_ROW <= la1))
    cols = np.flatnonzero((LON_COL >= lo0) & (LON_COL <= lo1))
    lon, lat = np.meshgrid(LON_COL[cols], LAT_ROW[rows])
    img[np.ix_(rows, cols)] = field(lon, lat, blobs, sigma)
    lab = (np.abs(img) >= label_floor).astype(np.int32)
    return lab, img


def one_bipole(cycle, lat0, sep, joy, hale, b0=1000.0, neg_scale=1.0, map_scale=1.0):
    lead, foll = bipole_centres(lat0, sep, joy)
    p_lead, p_foll = polarity_signs(cycle, lat0, hale)
    def amp(p):
        return b0 * p * (neg_scale if p < 0 else 1.0)
    blobs = [(lead[0], lead[1], amp(p_lead)), (foll[0], foll[1], amp(p_foll))]
    sigma = max(0.5, sep / 8)
    half = sep / 2 + 5 * sigma + 1
    meas, lon, lat, br = hmi_patch(blobs, sigma, half, lat0, cycle)
    e_hmi = float(hmi_response(meas["d_cm"], meas["lat_mean_deg"], meas["tilt_deg"], meas["hale_sign"]))
    e_mwo = float(mwo_measure_pixels(lon, lat, br, cycle))
    cl = max(1e-3, np.cos(np.radians(abs(lat0) + half)))
    box = ((lat0 - half, lat0 + half), (LON0 - half / cl, LON0 + half / cl))
    lab, img = arise_map(blobs, sigma, box)
    img = img * map_scale
    flux, loc, idf, idf_bmr = arise_parameters(lab, img)
    phi_native = flux[0, 0] + abs(flux[1, 0])
    e_a = float(e1_efficiency(SIGMA_C[cycle], idf[0], phi_native, R_ARISE))
    e_bmr = float(e1_efficiency(SIGMA_C[cycle], idf_bmr[0], phi_native, R_ARISE))
    e_a_cols = SIGMA_C[cycle] * R_REF / 1e8 * (np.sin(np.radians(loc[0, 0])) - np.sin(np.radians(loc[2, 0])))
    e_a_rref = float(e1_efficiency(SIGMA_C[cycle], idf[0], phi_native, R_REF))
    # expected sign: + for (Hale, Joy) and (anti-Hale, anti-Joy)
    expected = 0 if joy == 0 else (1 if (joy > 0) == hale else -1)
    return dict(cycle=cycle, hemi="N" if lat0 > 0 else "S", hale="Hale" if hale else "anti-Hale",
                joy=joy, lat=abs(lat0), sep=sep, b0=b0, neg_scale=neg_scale, map_scale=map_scale,
                e_hmi=e_hmi, e_mwo=e_mwo, e_arise=e_a, e_arise_bmr=e_bmr, e_arise_cols=float(e_a_cols),
                e_arise_rref=e_a_rref, expected_sign=expected, d_mm=meas["d_cm"] / 1e8,
                coslat=np.cos(np.radians(lat0)))


# ----------------------------------------------------------------------------- two-point algebra

def two_point(cycle, lat0, sep, joy, hale, w_pos=1.0):
    """Point polarities (flux of P = w_pos x flux of N; ARISE balances them, HMI and MWO do not): the three formulas
    evaluated exactly, plus the closed forms of the separate identities
    e_HMI = -c_n R G(delta) cos(lam_bar)/cos(lam_mid) (sin lam_P - sin lam_N), G(delta) = (delta/2)/sin(delta/2),
    e^A = sigma_c R (sin lam_P - sin lam_N)."""
    lead, foll = bipole_centres(lat0, sep, joy)
    p_lead, _ = polarity_signs(cycle, lat0, hale)
    P, N = (lead, foll) if p_lead > 0 else (foll, lead)
    geo = ORIG.get("geo")
    wc = geo.weighted_centroid if geo else weighted_centroid
    gc = geo.great_circle_deg if geo else great_circle_deg
    tl = geo.tilt_deg if geo else tilt_deg
    lons, lats = np.array([P[0], N[0]]), np.array([P[1], N[1]])
    wts = np.array([w_pos, 1.0])
    # HMI 03 (measure_v84 logic, lines 163-191, on two pixels with |B| weights wts)
    lat_mean = wc(lons, lats, wts)[1]
    d_deg = gc(*P, *N)
    t_np = tl(N, P)
    leading = 1 if abs(t_np) < 90.0 else -1
    ld, fl = (P, N) if leading == 1 else (N, P)
    tilt = tl(ld, fl)
    hale_sign = 1 if leading == cyc_sign(cycle, lat_mean) else -1
    e_hmi = float(hmi_response(np.radians(d_deg) * R_REF, lat_mean, tilt, hale_sign))
    # same region with the leading/following labels swapped (bookkeeping invariance)
    tilt_sw = tl(fl, ld)
    hale_sw = 1 if -leading == cyc_sign(cycle, lat_mean) else -1
    e_hmi_swapped = float(hmi_response(np.radians(d_deg) * R_REF, lat_mean, tilt_sw, hale_sw))
    # MWO B1 (arithmetic latitude, copysign gamma, Hale by cycle and sign of lat_bar)
    lat_bar = float((lats * wts).sum() / wts.sum())
    e_mwo = float(mwo_response(d_deg, lat_bar, mwo_gamma(lat_bar, tilt), leading, cyc_sign(cycle, lat_bar)))
    # ARISE E1/H6: balanced point fluxes Phi/2 each; D from the IDF definition (ARparameters.py:276-289) in G
    phi = 2e22
    dsin = np.sin(np.radians(P[1])) - np.sin(np.radians(N[1]))
    D = 3 / (4 * np.pi * R_ARISE ** 2) * (phi / 2) * dsin
    e_a = float(e1_efficiency(SIGMA_C[cycle], D, phi, R_ARISE))
    # closed forms
    c_n = cyc_sign(cycle, 1.0)
    delta = np.radians(d_deg)
    G = (delta / 2) / np.sin(delta / 2) if delta > 0 else 1.0
    mid = unit_vectors(*P) + unit_vectors(*N)
    lat_mid = np.degrees(np.arcsin(mid[2] / np.linalg.norm(mid)))
    closed_hmi = -c_n * R_REF / 1e8 * G * np.cos(np.radians(lat_mean)) / np.cos(np.radians(lat_mid)) * dsin
    closed_mwo = -c_n * R_MWO_MM * G * np.cos(np.radians(lat_bar)) / np.cos(np.radians(lat_mid)) * dsin
    closed_a = SIGMA_C[cycle] * R_REF / 1e8 * dsin
    expected = 0 if joy == 0 else (1 if (joy > 0) == hale else -1)
    return dict(cycle=cycle, hemi="N" if lat0 > 0 else "S", hale="Hale" if hale else "anti-Hale", joy=joy,
                lat=abs(lat0), sep=sep, w_pos=w_pos, lat_mean=lat_mean, lat_mid=lat_mid, e_hmi=e_hmi,
                e_hmi_swapped=e_hmi_swapped, e_mwo=e_mwo, e_arise=e_a, closed_hmi=closed_hmi, closed_mwo=closed_mwo, closed_arise=closed_a, G=G, c_n=c_n,
                sigma_c=SIGMA_C[cycle], expected_sign=expected, scale=R_REF / 1e8 * delta)


# ----------------------------------------------------------------------------- checks

def sgn(x, tol):
    return np.where(np.abs(x) <= tol, 0, np.sign(x)).astype(int)


TWO = ("cyc", "geo", "E1")                       # originals used by the two-point algebra
MAPS = ("cyc", "geo", "measure", "AP", "E1")     # originals used by the Gaussian-map checks


def main():
    load_originals()
    print("P11b-1: equivalenza della risposta MDI E1/H6 con HMI 03 e MWO B1 su bipoli ARTIFICIALI (nessun dato di catalogo)")
    print("Originali richiesti (percorso, SHA-256); se ne manca uno le verifiche che lo usano sono INCOMPLETE:")
    files = original_files()
    for k, (p, h) in files.items():
        print(f"  {k:8s} {p if p else 'MANCANTE: uso della sola riproduzione'}  {h if h else ''}")
    for n in NOTES:
        print("  nota:", n)
    checks = []

    def check(name, ok, detail, needs):
        missing = [k for k in needs if k not in ORIG]
        esito = f"INCOMPLETA (manca {', '.join(missing)})" if missing else ("OK" if ok else "FALLITO")
        checks.append(dict(controllo=name, esito=esito, dettaglio=detail))

    # --- D0. Decisive counterexample (Codex R1 point 5): balanced point poles, same cycle, lam_bar != 0, tilt != 0
    d10, d20 = two_point(24, 15.0, 10.0, 10.0, True), two_point(24, 15.0, 20.0, 10.0, True)
    r10, r20 = d10["e_hmi"] / d10["e_arise"], d20["e_hmi"] / d20["e_arise"]
    valid = all(abs(d["e_arise"]) > 1e-6 * d["scale"] and abs(d["lat_mean"]) > 1 and d["cycle"] == 24 for d in (d10, d20))
    print("\nD0. Controesempio decisivo: poli puntiformi bilanciati, ciclo 24, latitudine media 15 gradi, tilt di Joy 10 gradi, Hale")
    print(f"    sep 10 gradi: e_HMI = {d10['e_hmi']:.6f} Mm, e^A = {d10['e_arise']:.6f} Mm, rapporto = {r10:.6f} = G(10) = {d10['G']:.6f}")
    print(f"    sep 20 gradi: e_HMI = {d20['e_hmi']:.6f} Mm, e^A = {d20['e_arise']:.6f} Mm, rapporto = {r20:.6f} = G(20) = {d20['G']:.6f}")
    print("    due rapporti diversi a parita di ciclo: nessun k esatto")
    check("D0 controesempio: rapporto 1,001270 (10 gradi) e 1,005095 (20 gradi), diversi -> nessun k esatto",
          bool(valid and round(r10, 6) == 1.001270 and round(r20, 6) == 1.005095 and abs(r20 - r10) > 1e-4
               and np.isclose(r10, d10["G"], rtol=1e-12) and np.isclose(r20, d20["G"], rtol=1e-12)),
          f"r10 = {r10:.6f}, r20 = {r20:.6f}", TWO)

    # --- A. two-point algebra (separate identities first; ratios only where e^A != 0)
    rows = [two_point(c, s * la, sep, joy, hale)
            for c in (23, 24) for s in (1, -1) for hale in (True, False)
            for joy in (-30, -10, -3, 0, 3, 10, 30) for la in (5, 10, 15, 20, 25, 30, 35)
            for sep in (1, 3, 5, 10, 15, 20, 30)]
    A = pd.DataFrame(rows)
    tol = 1e-9 * A.scale
    check("A1 sigma_c = -c_n (cicli 23, 24)", bool((A.sigma_c == -A.c_n).all()),
          "sigma_23 = -1, sigma_24 = +1; c_n = segno atteso della leading a nord (cycle.py:59-62)", ("cyc",))
    check("A2 identita separata ARISE: e^A = sigma_c R (sin lam_P - sin lam_N) (E1 + IDF, esatta)",
          bool((np.abs(A.e_arise - A.closed_arise) <= tol).all()),
          f"max |diff| = {np.abs(A.e_arise - A.closed_arise).max():.2e} Mm", ("E1",))
    check("A3 identita separata HMI: e_HMI = -c_n R G(delta) cos(lam_bar)/cos(lam_mid) (sin lam_P - sin lam_N) (esatta)",
          bool((np.abs(A.e_hmi - A.closed_hmi) <= tol).all()),
          f"max |diff| = {np.abs(A.e_hmi - A.closed_hmi).max():.2e} Mm", ("cyc", "geo"))
    check("A4 identita separata MWO: stessa forma con lam_bar aritmetica (esatta)",
          bool((np.abs(A.e_mwo - A.closed_mwo) <= tol).all()),
          f"max |diff| = {np.abs(A.e_mwo - A.closed_mwo).max():.2e} Mm", ("cyc", "geo"))
    check("A5 invarianza allo scambio leading/following (H e tilt si compensano)",
          bool((np.abs(A.e_hmi - A.e_hmi_swapped) <= tol).all()),
          f"max |diff| = {np.abs(A.e_hmi - A.e_hmi_swapped).max():.2e} Mm", ("cyc", "geo"))
    sign_ok = all((sgn(A[c], tol) == A.expected_sign).all() for c in ("e_hmi", "e_mwo", "e_arise"))
    check("A6 segni (poli puntiformi, lam_bar != 0): + per (Hale, Joy) e (anti-Hale, anti-Joy), - per i misti, 0 a tilt nullo",
          bool(sign_ok), f"{len(A)} bipoli, 2 cicli x 2 emisferi x Hale/anti-Hale x 7 tilt x 7 latitudini x 7 separazioni",
          TWO)
    nz = A[np.abs(A.e_arise) > 1e-6 * A.scale].copy()          # ratio formed only for e^A != 0
    nz["r_hmi"], nz["r_mwo"] = nz.e_hmi / nz.e_arise, nz.e_mwo / nz.e_arise
    check("A7 per poli bilanciati il rapporto e_HMI/e^A (e^A != 0) vale G(delta) e non e costante",
          bool(np.allclose(nz.r_hmi, nz.G, rtol=1e-9) and nz.r_hmi.max() - nz.r_hmi.min() > 1e-4),
          f"griglia provata: da {nz.r_hmi.min():.6f} (sep 1 gradi) a {nz.r_hmi.max():.6f} (sep 30 gradi)", TWO)
    check("A8 rapporto e_MWO/e^A (e^A != 0) non costante (G(delta) e lam_bar aritmetica)",
          bool(nz.r_mwo.max() - nz.r_mwo.min() > 1e-4),
          f"griglia provata: da {nz.r_mwo.min():.6f} a {nz.r_mwo.max():.6f}", TWO)
    # A9: unbalanced point poles (P twice N): lam_bar - lam_mid is O(delta), so the relative gap is FIRST order
    U = pd.DataFrame([two_point(c, s * la, sep, 10.0, True, w_pos=2.0)
                      for c in (23, 24) for s in (1, -1) for la in (15, 35) for sep in (5, 10, 20)])
    Ub = pd.DataFrame([two_point(c, s * la, sep, 10.0, True)
                       for c in (23, 24) for s in (1, -1) for la in (15, 35) for sep in (5, 10, 20)])
    tolU = 1e-9 * U.scale
    U["dev"] = U.e_hmi / U.e_arise / U.G - 1                     # = cos(lam_bar)/cos(lam_mid) - 1
    q = (U[U.sep == 20].dev.to_numpy() / U[U.sep == 10].dev.to_numpy())
    check("A9 poli sbilanciati (P = 2 N): identita esatte, e^A invariata (bilanciamento), scarto relativo di PRIMO ordine",
          bool((np.abs(U.e_hmi - U.closed_hmi) <= tolU).all() and (np.abs(U.e_mwo - U.closed_mwo) <= tolU).all()
               and np.allclose(U.e_arise, Ub.e_arise, rtol=1e-12) and np.all((q > 1.7) & (q < 2.3))),
          f"cos(lam_bar)/cos(lam_mid) - 1 da {U.dev.min():+.5f} a {U.dev.max():+.5f}; rapporto scarti 20/10 gradi "
          f"{q.min():.2f}-{q.max():.2f} (~2: lineare in delta)", TWO)
    print("\nA. Bipoli a due punti bilanciati (algebra pura): rapporto con e^A per separazione (e^A != 0)")
    tab = nz.groupby("sep").agg(G=("G", "mean"), r_hmi_min=("r_hmi", "min"), r_hmi_max=("r_hmi", "max"),
                                r_mwo_min=("r_mwo", "min"), r_mwo_max=("r_mwo", "max"))
    print(tab.to_string(float_format=lambda v: f"{v:.6f}"))
    print("\nA9. Poli puntiformi sbilanciati (P = 2 N), tilt 10 gradi: cos(lam_bar)/cos(lam_mid) - 1 (min e max su cicli ed emisferi)")
    print(U.groupby(["lat", "sep"]).dev.agg(["min", "max"]).to_string(float_format=lambda v: f"{v:+.5f}"))

    # --- B. Gaussian bipoles with the original pipelines
    grid = [one_bipole(c, s * la, sep, joy, hale)
            for c in (23, 24) for s in (1, -1) for hale in (True, False) for joy in (8, -8)
            for la in (5, 15, 25, 35) for sep in (4, 10, 20)]
    var = []
    for c, la, sep in ((23, 15, 10), (24, -25, 4), (24, 35, 20), (23, -5, 10)):
        base = dict(cycle=c, lat0=la, sep=sep, joy=8, hale=True)
        var += [one_bipole(**base, b0=300.0), one_bipole(**base, b0=3000.0), one_bipole(**base, neg_scale=0.7),
                one_bipole(**base, map_scale=1 / FACTOR_ARISE)]
    B = pd.DataFrame(grid + var)
    big = B.d_mm * B.coslat
    tolB = 1e-6 * big
    check("B1 identita dedotta dal codice ARISE: e^A (Di, Flux) = sigma_c R (sin Lat(pos) - sin Lat(neg)) (esatta su mappe sintetiche)",
          bool((np.abs(B.e_arise - B.e_arise_cols) <= 1e-9 * big).all()),
          f"max |diff| = {np.abs(B.e_arise - B.e_arise_cols).max():.2e} Mm (non verifica i valori del foglio)", ("AP", "E1"))
    sB = all((sgn(B[c], tolB) == B.expected_sign).all() for c in ("e_hmi", "e_mwo", "e_arise", "e_arise_bmr"))
    check("B2 segni concordi su mappe (HMI measure_v84, MWO, ARISE IDF e BMR): 16 configurazioni di segno x 4 lat x 3 sep",
          bool(sB), f"{len(B)} bipoli gaussiani (192 della griglia + 16 varianti)", MAPS)
    ok_nz = bool((np.abs(B.e_arise) > tolB).all())               # ratios formed only for e^A != 0
    B["r_hmi"], B["r_mwo"], B["r_bmr"] = B.e_hmi / B.e_arise, B.e_mwo / B.e_arise, B.e_arise_bmr / B.e_arise
    dev = {k: float(np.abs(B[k] - 1).max()) for k in ("r_hmi", "r_mwo", "r_bmr")}
    check("B3 (descrittivo, sola griglia provata) scarti massimi |e_X/e^A - 1| con e^A != 0; nessun limite generale",
          ok_nz and all(np.isfinite(v) for v in dev.values()),
          ", ".join(f"{k} max scarto {v:.4f}" for k, v in dev.items()), MAPS)
    check("B4 il rapporto e_HMI/e^A non e costante fra bipoli (separazione, latitudine, flusso, sbilanciamento)",
          bool(B.r_hmi.max() - B.r_hmi.min() > 1e-4), f"griglia provata: da {B.r_hmi.min():.5f} a {B.r_hmi.max():.5f}", MAPS)
    core = B.iloc[:len(grid)]
    sc = B.iloc[len(grid):]
    sc = sc[sc.map_scale != 1.0]
    keys = ["cycle", "hemi", "hale", "joy", "lat", "sep"]
    m = sc.merge(core, on=keys, suffixes=("", "_ref"), how="left", validate="one_to_one")
    check("B5 unita: e^A invariata riscalando la mappa di 1/1,36 (Di e Flux scalano insieme), tutte le coppie abbinate",
          bool(len(sc) == 4 and m.e_arise_ref.notna().all() and np.allclose(m.e_arise, m.e_arise_ref, rtol=1e-12)),
          f"{int(m.e_arise_ref.notna().sum())}/{len(sc)} coppie abbinate; max scarto relativo "
          f"{np.abs(m.e_arise / m.e_arise_ref - 1).max():.1e}", ("AP", "E1"))
    k_rref = B.e_arise_rref / B.e_arise
    check("B6 R_A di ARISE: usare R_ref al posto di R_A darebbe un fattore costante (6,96/6,955)^2",
          bool(np.allclose(k_rref, (R_REF / R_ARISE) ** 2, rtol=1e-12)), f"fattore {k_rref.mean():.6f}", ("AP", "E1"))
    imb = B[B.neg_scale != 1.0].merge(core, on=keys, suffixes=("", "_ref"), validate="one_to_one")
    check("B7 sbilanciamento di flusso (negativa x 0,7): ARISE bilancia (e^A quasi invariata), HMI cambia",
          bool(len(imb) == 4 and np.allclose(imb.e_arise, imb.e_arise_ref, rtol=1e-3)
               and (np.abs(imb.r_hmi - imb.r_hmi_ref) > 1e-4).all()),
          "r_hmi bilanciato -> sbilanciato: " + ", ".join(f"{a:.5f}->{b:.5f}" for a, b in zip(imb.r_hmi_ref, imb.r_hmi)),
          MAPS)
    r_hm = B.e_mwo / B.e_hmi
    check("B8 (riferimento) e_MWO/e_HMI non costante: effetto delle diverse procedure di misura sul bipolo sintetico",
          bool(r_hm.max() - r_hm.min() > 1e-4), f"griglia provata: da {r_hm.min():.5f} a {r_hm.max():.5f}", MAPS)

    print("\nB. Bipoli gaussiani misurati con le pipeline originali: rapporti con e^A per latitudine e separazione")
    t2 = core.groupby(["lat", "sep"]).agg(r_hmi_min=("r_hmi", "min"), r_hmi_max=("r_hmi", "max"),
                                          r_mwo_min=("r_mwo", "min"), r_mwo_max=("r_mwo", "max"),
                                          r_bmr_min=("r_bmr", "min"), r_bmr_max=("r_bmr", "max"))
    print(t2.to_string(float_format=lambda v: f"{v:.5f}"))
    print("\nB. Segni (media dei segni per configurazione; atteso +1 per Hale/Joy e anti-Hale/anti-Joy, -1 altrimenti)")
    t3 = core.assign(s_hmi=np.sign(core.e_hmi), s_mwo=np.sign(core.e_mwo), s_arise=np.sign(core.e_arise)).groupby(
        ["cycle", "hemi", "hale", "joy"]).agg(atteso=("expected_sign", "mean"), HMI=("s_hmi", "mean"),
                                               MWO=("s_mwo", "mean"), ARISE=("s_arise", "mean"))
    print(t3.to_string(float_format=lambda v: f"{v:+.0f}"))
    print("\nB. Varianti (flusso, sbilanciamento, scala 1/1,36), confrontate con il bipolo di griglia corrispondente")
    print(B.iloc[len(grid):][["cycle", "hemi", "lat", "sep", "b0", "neg_scale", "map_scale", "e_hmi", "e_mwo",
                              "e_arise", "r_hmi", "r_mwo"]].to_string(index=False, float_format=lambda v: f"{v:.5f}"))

    # --- negative control: a wrong cycle sign would be detected
    w23 = A[A.cycle == 23]
    check("C1 controllo negativo: con sigma_23 = +1 i segni ARISE del ciclo 23 risultano opposti",
          bool((sgn(-w23.e_arise, tol[w23.index]) == -w23.expected_sign).all()),
          "il controllo A6 e sensibile al segno del ciclo", TWO)

    print("\nControlli")
    C = pd.DataFrame(checks)
    print(C.to_string(index=False))
    ok = bool((C.esito == "OK").all())
    incomplete = bool(C.esito.str.startswith("INCOMPLETA").any())
    print("\nVERDETTO: equivalenza NON dimostrata (MDI non ammissibile per P11c, P11b § 2).")
    print("  Argomento decisivo (D0): per poli puntiformi bilanciati, stesso ciclo, latitudine media != 0 e tilt != 0,")
    print("  e_HMI/e^A = G(delta) = (delta/2)/sin(delta/2) vale 1,001270 a 10 gradi e 1,005095 a 20 gradi: nessun k esatto.")
    print("  k = 1 vale solo per il termine lineare del bipolo compatto con geometria e selezione dei pixel comuni;")
    print("  con poli sbilanciati lo scarto relativo e gia di primo ordine (A9). Gli estremi riportati descrivono solo")
    print("  le griglie provate.")
    print("ESITO DEI CONTROLLI:", "tutti superati" if ok else ("VERIFICA INCOMPLETA (originali mancanti)" if incomplete
                                                              else "ALMENO UN CONTROLLO FALLITO"))
    return 0 if ok else (2 if incomplete else 1)


if __name__ == "__main__":
    sys.exit(main())

