"""Measure a magnetic activity proxy from unfilled HMI radial synoptic maps."""

import argparse
import csv
from pathlib import Path

from astropy.io import fits
import numpy as np
from scipy.signal import savgol_coeffs

MAP_DIR = Path("/storage/shared/gianluca/HMI_synoptic_Mr_unfilled")
FIRST_CR = 2096
LAST_CR = 2316
CARRINGTON_DAYS = 27.2753
WINDOW = 7
MIN_COVERAGE = 0.95
LATITUDE_MAX = 40
FIELD_MIN = 50
FIELDS = (
    "cr", "hemisphere", "status", "coverage", "mean_abs_br_g",
    "activity_g", "activity_smoothed_g", "activity_rate_g_per_day",
)


def band_measurement(image, header, hemisphere, latitude_max=LATITUDE_MAX):
    if header["CTYPE2"] != "CRLT-CEA" or header["CUNIT2"].lower() != "sine latitude":
        raise ValueError("Expected a CEA grid with a sine-latitude axis")
    if header["BUNIT"].strip().lower() not in ("mx/cm^2", "g", "gauss"):
        raise ValueError("Expected radial field in gauss")
    pixels = np.arange(image.shape[0]) + 1
    sine_lat = header["CRVAL2"] + (pixels - header["CRPIX2"]) * header["CDELT2"]
    direction = {"N": 1, "S": -1}[hemisphere]
    coordinate = direction * sine_lat
    band = image[(coordinate > 0) & (coordinate <= np.sin(np.deg2rad(latitude_max)))]
    if not band.size:
        raise ValueError("Latitude band falls outside the map")
    field = np.abs(band[np.isfinite(band)].astype(float))
    coverage = field.size / band.size
    if coverage < MIN_COVERAGE:
        return "insufficient_coverage", coverage, None, None
    # CEA pixels have equal area. Retain weak-field pixels in the denominator.
    return "ok", coverage, field.mean(), field[field >= FIELD_MIN].sum() / field.size


def add_rate(rows):
    half = WINDOW // 2
    smooth = savgol_coeffs(WINDOW, 2, use="dot")
    rate = savgol_coeffs(WINDOW, 2, deriv=1, delta=CARRINGTON_DAYS, use="dot")
    for start in range(len(rows) - WINDOW + 1):
        window = rows[start:start + WINDOW]
        if any(row["status"] != "ok" for row in window):
            continue
        amplitude = [row["activity_g"] for row in window]
        centre = rows[start + half]
        centre["activity_smoothed_g"] = float(smooth @ amplitude)
        centre["activity_rate_g_per_day"] = float(rate @ amplitude)


def activity_series(map_dir):
    by_hemisphere = {"N": [], "S": []}
    for cr in range(FIRST_CR, LAST_CR + 1):
        path = map_dir / f"hmi.Synoptic_Mr.{cr}.fits"
        if path.is_file():
            with fits.open(path) as hdus:
                hdu, = [hdu for hdu in hdus if hdu.is_image and hdu.header.get("NAXIS") == 2]
                for hemisphere, rows in by_hemisphere.items():
                    status, coverage, mean_br, activity = band_measurement(
                        hdu.data, hdu.header, hemisphere
                    )
                    rows.append(dict(cr=cr, hemisphere=hemisphere, status=status,
                                     coverage=coverage, mean_abs_br_g=mean_br, activity_g=activity))
        else:
            for hemisphere, rows in by_hemisphere.items():
                rows.append(dict(cr=cr, hemisphere=hemisphere, status="missing_map"))
    for rows in by_hemisphere.values():
        add_rate(rows)
    return sorted(by_hemisphere["N"] + by_hemisphere["S"],
                  key=lambda row: (row["cr"], row["hemisphere"]))


def selftest():
    header = dict(CTYPE2="CRLT-CEA", CUNIT2="Sine Latitude", CRVAL2=0.0,
                  CRPIX2=2.5, CDELT2=0.25, BUNIT="Mx/cm^2")
    image = np.array([[10, 40], [60, -100], [100, 25], [-70, 5]], dtype=float)
    assert band_measurement(image, header, "N") == ("ok", 1.0, 50.0, 42.5)
    assert band_measurement(image, header, "S") == ("ok", 1.0, 52.5, 40.0)
    image[2, 1] = np.nan
    assert band_measurement(image, header, "N") == ("insufficient_coverage", 0.75, None, None)
    rows = [dict(activity_g=2.0 + 0.2 * i * CARRINGTON_DAYS, status="ok") for i in range(15)]
    rows[3]["status"] = "missing_map"
    add_rate(rows)
    assert [i for i, row in enumerate(rows) if "activity_rate_g_per_day" in row] == list(range(7, 12))
    assert np.isclose(rows[7]["activity_rate_g_per_day"], 0.2)
    assert np.isclose(rows[7]["activity_smoothed_g"], rows[7]["activity_g"])
    print("Selftest superato")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maps", type=Path, default=MAP_DIR)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    if args.output is None:
        parser.error("--output is required")
    if not args.maps.is_dir():
        parser.error(f"map directory missing: {args.maps}")
    rows = activity_series(args.maps)
    with args.output.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
