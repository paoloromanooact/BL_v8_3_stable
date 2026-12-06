"""Verify the P1 dipole sign with synthetic CEA bipoles only."""
import numpy as np
from astropy.io.fits import Header

from sharpbl import cycle, geometry, measure

DATES = {24: "2015.01.12_22:00:00_TAI", 25: "2024.01.12_22:00:00_TAI"}


def bipole(cycle_id, hemisphere, hale, joy):
    h = Header(
        dict(T_REC=DATES[cycle_id], CTYPE1="CRLN-CEA", CTYPE2="CRLT-CEA",
             CUNIT1="degree", CUNIT2="degree", CRPIX1=200.5, CRPIX2=150.5,
             CRVAL1=124.0, CRVAL2=hemisphere * 16.0, CDELT1=0.03, CDELT2=0.03,
             CROTA2=0.0, RSUN_REF=696000000, CRLN_OBS=124.0)
    )
    shape = (300, 400)
    lon, lat = geometry.lonlat_maps(h, shape)
    middle = hemisphere * 16.0
    lead_sign = hale * cycle.expected_leading_sign(cycle_id, middle)

    def spot(longitude, latitude):
        return 900 * np.exp(-((lon - longitude) ** 2 + (lat - latitude) ** 2) / (2 * 0.6 ** 2))

    leading = spot(126.0, middle - hemisphere * joy * 1.0)
    trailing = spot(122.0, middle + hemisphere * joy * 1.0)
    result = measure.measure_v84(lead_sign * (leading - trailing), np.full(shape, 34), h)
    assert result["valid_bl"] and result["cycle"] == cycle_id and result["hale_sign"] == hale
    orientation = -cycle.expected_leading_sign(cycle_id, 16.0)
    d = result["d_axial_bal_g"]
    assert np.sign(orientation * d) == hale * joy
    assert np.sign(orientation * result["d_axial_g"]) == hale * joy
    return d, orientation * d


print("cycle,hemisphere,hale,joy,D_bal_g,D_aligned_g")
for cycle_id in DATES:
    for hemisphere, label in ((1, "N"), (-1, "S")):
        for hale, joy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            d, aligned = bipole(cycle_id, hemisphere, hale, joy)
            print(f"{cycle_id},{label},{hale},{joy},{d:.10g},{aligned:.10g}")
