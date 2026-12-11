"""Magnetic proxy with SHARP source footprints excluded and shifted controls."""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
import warnings

from astropy.io import fits
from astropy.wcs import FITSFixedWarning, WCS
import numpy as np
import pandas as pd
from scipy.ndimage import maximum_filter
from scipy.signal import savgol_coeffs
from scipy.stats import spearmanr

from eq8_hmi_activity import CARRINGTON_DAYS, FIELD_MIN, FIRST_CR, LAST_CR, LATITUDE_MAX, MAP_DIR
from eq8_hmi_compare import ACTIVITY, CATALOG, CELLS, write_json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import geometry

PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI_MASK.md"
AMENDMENT = ROOT / "docs/PROTOCOL_EQ8_HMI_MASK_A1.md"
EXPORT_AMENDMENT = ROOT / "docs/PROTOCOL_EQ8_HMI_MASK_A2.md"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_MASK_A2_FREEZE.json"
SHARP_DIR = ROOT / "data/sharp/fits"
SHIFTS = (60, 120, 180, 240, 300)
WINDOW = 7
MIN_AREA = 0.80
MIN_FINITE = 0.95
SAMPLE_COLUMNS = "HARPNUM T_REC CR role phi_mx cycle cycle_state valid_bl npos nneg hemisphere key_CAR_ROT key_CRLN_OBS".split()


def source_hashes():
    paths = [Path(__file__).resolve(), PROTOCOL, AMENDMENT, EXPORT_AMENDMENT, CATALOG, ACTIVITY,
             ROOT / "python/sharpbl/geometry.py", ROOT / "scripts/eq8_hmi_activity.py",
             ROOT / "scripts/eq8_hmi_compare.py"]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def source_metadata():
    frame = pd.read_csv(CATALOG, usecols=SAMPLE_COLUMNS)
    sample = frame.query("role != 'control' and valid_bl == 1 and npos >= 20 and nneg >= 20 and "
                         "phi_mx >= 1e21 and cycle_state != 'AMBIGUOUS' and cycle in [24, 25]")
    if sample.HARPNUM.duplicated().any() or not np.isfinite(sample[["key_CAR_ROT", "key_CRLN_OBS"]]).all().all():
        raise ValueError("Invalid P1 identities or missing rotation metadata")
    return sample


def crossings(rotation, central, longitude):
    stonyhurst = (longitude - central + 180.0) % 360.0 - 180.0
    return rotation - np.floor((central + stonyhurst) / 360.0).astype(int)


def footprint(row, sharp_path):
    stamp = row.T_REC.replace(".", "").replace(":", "")
    path = sharp_path / stamp[:4] / f"hmi.sharp_cea_720s.{row.HARPNUM}.{stamp}.bitmap.fits"
    image, header = geometry.read_sharp(path)
    if abs((header["CRLN_OBS"] - row.key_CRLN_OBS + 180) % 360 - 180) > 0.1:
        raise ValueError(f"{path.name}: inconsistent magnetic observation longitude")
    y, x = np.nonzero(image >= 33)
    if y.size == 0:
        raise ValueError(f"{path.name}: empty SHARP footprint")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        lon, lat = WCS(header).wcs_pix2world(x, y, 0)
    if not np.isfinite(lon).all() or not np.isfinite(lat).all():
        raise ValueError(f"{path.name}: invalid footprint coordinates")
    take = abs(lat) <= LATITUDE_MAX + 1
    lon, lat = lon[take], lat[take]
    return lon, np.sin(np.deg2rad(lat)), crossings(int(row.key_CAR_ROT), row.key_CRLN_OBS, lon)


def pixel_indices(lon, sine, header, shape):
    ny, nx = shape
    del_lon = (lon - header["CRVAL1"] + 180) % 360 - 180
    x = np.rint(del_lon / header["CDELT1"] + header["CRPIX1"] - 1).astype(int) % nx
    y = np.rint((sine - header["CRVAL2"]) / header["CDELT2"] + header["CRPIX2"] - 1).astype(int)
    if np.any((y < 0) | (y >= ny)):
        raise ValueError("Projected footprint falls outside the synoptic latitude grid")
    return x, y


def extract(sample, map_dir, sharp_dir):
    by_key_rotation = {k: list(group.itertuples(index=False)) for k, group in sample.groupby("key_CAR_ROT")}

    @lru_cache(maxsize=3)
    def footprints(rotation):
        return [footprint(row, sharp_dir) for row in by_key_rotation.get(rotation, [])]

    method_shifts = [("unmasked", None), ("source_mask", 0)] + [(f"shift_{s}", s) for s in SHIFTS]
    rows = []
    for cr in range(FIRST_CR, LAST_CR + 1):
        path = map_dir / f"hmi.Synoptic_Mr.{cr}.fits"
        if not path.is_file():
            rows.extend(dict(cr=cr, hemisphere=h, method=tag, status="missing_map")
                        for h in ("N", "S") for tag, _ in method_shifts)
            continue
        with fits.open(path) as hdus:
            hdu, = [hdu for hdu in hdus if hdu.is_image and hdu.header.get("NAXIS") == 2]
            header = hdu.header
            if (header["CAR_ROT"] != cr or header["CTYPE1"] != "CRLN-CEA" or header["CTYPE2"] != "CRLT-CEA"
                    or header["CUNIT2"].lower() != "sine latitude" or header["BUNIT"].strip().lower() != "mx/cm^2"):
                raise ValueError(f"Unexpected HMI map {path}")
            ny, nx = hdu.data.shape
            if abs(abs(header["CDELT1"]) * nx - 360) > 1e-5:
                raise ValueError("Longitude grid does not cover the full circumference")
            sine_lat = header["CRVAL2"] + (np.arange(ny) + 1 - header["CRPIX2"]) * header["CDELT2"]
            mask = np.zeros((ny, nx), dtype=bool)
            for rotation in (cr - 1, cr, cr + 1):
                for lon, sine, assigned in footprints(rotation):
                    here = assigned == cr
                    if here.any():
                        x, y = pixel_indices(lon[here], sine[here], header, mask.shape)
                        mask[y, x] = True
            mask = maximum_filter(mask, size=(7, 7), mode=("constant", "wrap"))
            for h, direction in (("N", 1), ("S", -1)):
                coords = direction * sine_lat
                domain = (coords > 0) & (coords <= np.sin(np.deg2rad(LATITUDE_MAX)))
                image = hdu.data[domain]
                valid = np.isfinite(image)
                field = np.where(valid & (abs(image) >= FIELD_MIN), abs(image), 0.0)
                band_mask = mask[domain]
                for tag, shift in method_shifts:
                    keep = np.ones_like(valid) if shift is None else ~np.roll(
                        band_mask, int(round(shift / abs(header["CDELT1"]))), axis=1
                    )
                    selected = keep & valid
                    retained = keep.mean()
                    coverage = selected.sum() / max(1, keep.sum())
                    ok = retained >= MIN_AREA and coverage >= MIN_FINITE
                    activity = np.sum(field, where=selected, dtype=float) / selected.sum() if ok else None
                    rows.append(dict(cr=cr, hemisphere=h, method=tag, status="ok" if ok else "insufficient_support",
                                     area_retained=retained, coverage=coverage, raw_activity_g=activity))
    frame = pd.DataFrame(rows)
    half = WINDOW // 2
    for _, group in frame.groupby(["method", "hemisphere"]):
        window = np.lib.stride_tricks.sliding_window_view(group.raw_activity_g.to_numpy(), WINDOW)
        indices = group.index[half:-half]
        frame.loc[indices, "activity_g"] = window @ savgol_coeffs(WINDOW, 2, use="dot")
        frame.loc[indices, "rate_g_per_day"] = window @ savgol_coeffs(
            WINDOW, 2, deriv=1, delta=CARRINGTON_DAYS, use="dot"
        )
    return frame


def audit(frame, sample):
    key = ["cr", "hemisphere"]
    reference = pd.read_csv(ACTIVITY)
    direct = frame.query("method == 'unmasked'").merge(reference, on=key, validate="one_to_one")
    checks = [
        np.allclose(direct.raw_activity_g, direct.activity_g_y, equal_nan=True, atol=1e-12),
        np.allclose(direct.activity_g_x, direct.activity_smoothed_g, equal_nan=True, atol=1e-12),
        np.allclose(direct.rate_g_per_day, direct.activity_rate_g_per_day, equal_nan=True, atol=1e-12),
    ]
    if not all(checks):
        raise ValueError("The unmasked proxy does not reproduce the original")
    coverage = frame.pivot(index=key, columns="method", values="area_retained").dropna()
    for shift in SHIFTS:
        if not np.array_equal(coverage.source_mask, coverage[f"shift_{shift}"]):
            raise ValueError("Shifted controls have a different geometric area")
    counts = sample.rename(columns={"CR": "cr"}).groupby(key, as_index=False).agg(
        n=("HARPNUM", "size"), ncycle=("cycle", "nunique"), cycle=("cycle", "first"))
    rates = frame.pivot(index=key, columns="method", values="rate_g_per_day")
    all_cells = counts.merge(rates.reset_index(), on=key).query("n >= 3 and ncycle == 1").dropna(subset="unmasked")
    common = all_cells.dropna(subset=["source_mask"] + [f"shift_{s}" for s in SHIFTS])
    methods = ["source_mask"] + [f"shift_{s}" for s in SHIFTS]
    checks = {}
    for cycle, hemisphere in CELLS:
        subset = common[(common.cycle == cycle) & (common.hemisphere == hemisphere)]
        checks[f"{cycle}{hemisphere}"] = {
            "n": len(subset),
            "rho": {m: float(spearmanr(subset.unmasked, subset[m]).statistic) for m in methods},
            "same_sign": {m: float(((subset.unmasked >= 0) == (subset[m] >= 0)).mean()) for m in methods},
            "median_abs_rate_ratio": {m: float(subset[m].abs().median() / subset.unmasked.abs().median()) for m in methods},
        }
    check_counts = len(common) >= 0.8 * len(all_cells) and all(v["n"] >= 40 for v in checks.values())
    check_agreement = all(v["rho"]["source_mask"] >= 0.60 and v["same_sign"]["source_mask"] >= 0.70
                          for v in checks.values())
    relevant = frame.query("method == 'source_mask'").merge(common[key], on=key, validate="one_to_one")
    episode = frame[(frame.cr.between(2283, 2288)) & (frame.hemisphere == "S") &
                    frame.method.isin(["unmasked", "source_mask"])]
    return dict(n_before=len(all_cells), n_common=len(common), strata=checks,
                retained_area_quantiles=dict(zip(["min", "p10", "median", "p90"],
                                                 relevant.area_retained.quantile([0, .1, .5, .9]).tolist())),
                episode=episode.astype(object).where(episode.notna(), None).to_dict(orient="records"),
                gate=dict(sample=check_counts, magnetic_agreement=check_agreement,
                          passed=check_counts and check_agreement))


def selftest():
    assert crossings(2100, 5, np.array([357., 12.])).tolist() == [2101, 2100]
    assert crossings(2100, 355, np.array([4., 341.])).tolist() == [2099, 2100]
    header = dict(CRVAL1=754380., CDELT1=-0.1, CRPIX1=1800., CRVAL2=0., CDELT2=2/1440, CRPIX2=720.5)
    x, y = pixel_indices(np.array([0., 180., 359.9]), np.array([0., 0.5, -0.5]), header, (1440, 3600))
    assert x.tolist() == [3599, 1799, 0]
    assert np.allclose((y + 1 - header["CRPIX2"]) * header["CDELT2"], [0, .5, -.5], atol=1/1440)
    print("Selftest superato")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("selftest", "freeze", "run", "summarize"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--series", type=Path)
    parser.add_argument("--maps", type=Path, default=MAP_DIR)
    parser.add_argument("--sharp", type=Path, default=SHARP_DIR)
    args = parser.parse_args()
    if args.stage == "selftest":
        selftest()
        return
    if args.stage == "freeze":
        write_json(RECEIPT, {"inputs": source_hashes(), "stage": "no efficiency responses"})
        return
    if args.out is None:
        parser.error("--out is required")
    if json.loads(RECEIPT.read_text())["inputs"] != source_hashes():
        raise ValueError("Frozen sources do not match")
    sample = source_metadata()
    if args.stage == "run":
        args.out.mkdir(exist_ok=False)
        series = args.out / "MASKED_ACTIVITY.csv"
        extract(sample, args.maps, args.sharp).to_csv(series, index=False, mode="x")
        destination = args.out / "MASK_FEASIBILITY.json"
    else:
        if args.series is None:
            parser.error("--series is required for summarize")
        series, destination = args.series, args.out
    frame = pd.read_csv(series)
    expected = (LAST_CR - FIRST_CR + 1) * 2 * (2 + len(SHIFTS))
    if len(frame) != expected or frame.duplicated(["cr", "hemisphere", "method"]).any():
        raise ValueError("Incomplete magnetic extraction")
    results = audit(frame, sample)
    results["receipt_sha256"] = hashlib.sha256(RECEIPT.read_bytes()).hexdigest()
    results["csv_sha256"] = hashlib.sha256(series.read_bytes()).hexdigest()
    write_json(destination, results)


if __name__ == "__main__":
    main()
