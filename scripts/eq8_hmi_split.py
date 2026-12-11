"""Feasibility of complementary longitude samples for the HMI Equation (8) test."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.signal import savgol_coeffs
from scipy.stats import spearmanr

from eq8_hmi_activity import CARRINGTON_DAYS, FIELD_MIN, FIRST_CR, LAST_CR, LATITUDE_MAX, MAP_DIR
from eq8_hmi_compare import CATALOG, CELLS, write_json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import geometry

PROTOCOL = ROOT / "docs/PROTOCOL_EQ8_HMI_SPLIT.md"
RECEIPT = ROOT / "docs/PROTOCOL_EQ8_HMI_SPLIT_FREEZE.json"
SHARP_DIR = ROOT / "data/sharp/fits"
SECTOR = 60.0
GUARD = 3.0
MIN_COVERAGE = 0.95
WIDTH = 7
ARMS = ("A", "B")
COLS = "HARPNUM T_REC CR role phi_mx cycle cycle_state valid_bl npos nneg hemisphere key_CAR_ROT key_CRLN_OBS lon_mean_stony family_id".split()


def source_hashes():
    files = [Path(__file__).resolve(), PROTOCOL, CATALOG, ROOT / "scripts/eq8_hmi_activity.py",
             ROOT / "scripts/eq8_hmi_compare.py", ROOT / "python/sharpbl/geometry.py"]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def sectors(longitude):
    lon = np.mod(longitude, 360.0)
    return (lon // SECTOR).astype(int), lon % SECTOR


def within_sector(offset):
    return (offset >= GUARD) & (offset < SECTOR - GUARD)


def crossed_rotation(observation_rotation, central_longitude, stonyhurst):
    return observation_rotation - int(np.floor((central_longitude + stonyhurst) / 360.0))


def map_activity(maps):
    rows = []
    for cr in range(FIRST_CR, LAST_CR + 1):
        path = maps / f"hmi.Synoptic_Mr.{cr}.fits"
        if not path.is_file():
            rows.extend(dict(cr=cr, hemisphere=h, arm=a, status="missing_map")
                        for h in ("N", "S") for a in ARMS)
            continue
        with fits.open(path) as hdus:
            hdu, = [hdu for hdu in hdus if hdu.is_image and hdu.header.get("NAXIS") == 2]
            hdr = hdu.header
            if (hdr["CAR_ROT"] != cr or hdr["CTYPE1"] != "CRLN-CEA" or hdr["CTYPE2"] != "CRLT-CEA"
                    or hdr["CUNIT2"].lower() != "sine latitude" or hdr["BUNIT"].strip().lower() != "mx/cm^2"):
                raise ValueError(f"Unexpected HMI map {path}")
            ny, nx = hdu.data.shape
            lon = hdr["CRVAL1"] + (np.arange(nx) + 1 - hdr["CRPIX1"]) * hdr["CDELT1"]
            sine_lat = hdr["CRVAL2"] + (np.arange(ny) + 1 - hdr["CRPIX2"]) * hdr["CDELT2"]
            # Pixels on a sector boundary may have floating-point roundoff.
            # The gap keeps these pixels out of either arm regardless.
            segment, offset = sectors(lon)
            for h, direction in (("N", 1), ("S", -1)):
                latitude = direction * sine_lat
                low_latitude = (latitude > 0) & (latitude <= np.sin(np.deg2rad(LATITUDE_MAX)))
                for i, arm in enumerate(ARMS):
                    cols = (segment % 2 == i) & within_sector(offset)
                    band = hdu.data[np.ix_(low_latitude, cols)]
                    available = np.isfinite(band)
                    coverage = available.mean()
                    enough = coverage >= MIN_COVERAGE
                    field = np.abs(band[available].astype(float))
                    amplitude = field[field >= FIELD_MIN].sum() / field.size if enough else None
                    rows.append(dict(cr=cr, hemisphere=h, arm=arm, status="ok" if enough else "insufficient_coverage",
                                     coverage=coverage, raw_activity_g=amplitude))
    frame = pd.DataFrame(rows)
    smooth = savgol_coeffs(WIDTH, 2, use="dot")
    rate = savgol_coeffs(WIDTH, 2, deriv=1, delta=CARRINGTON_DAYS, use="dot")
    half = WIDTH // 2
    for _, group in frame.groupby(["hemisphere", "arm"]):
        window = np.lib.stride_tricks.sliding_window_view(group.raw_activity_g.to_numpy(), WIDTH)
        frame.loc[group.index[half:-half], "activity_g"] = window @ smooth
        frame.loc[group.index[half:-half], "rate_g_per_day"] = window @ rate
    return frame


def locate_patch(row, sharp_dir):
    if not np.isfinite([row.key_CAR_ROT, row.key_CRLN_OBS, row.lon_mean_stony]).all():
        return None, "metadata_missing"
    crossing = crossed_rotation(int(row.key_CAR_ROT), row.key_CRLN_OBS, row.lon_mean_stony)
    if crossing != row.CR:
        return None, "crossing_rotation_differs"
    longitude_sector, position = sectors(row.key_CRLN_OBS + row.lon_mean_stony)
    if not within_sector(position):
        return None, "centroid_in_guard"
    stamp = row.T_REC.replace(".", "").replace(":", "")
    path = sharp_dir / stamp[:4] / f"hmi.sharp_cea_720s.{row.HARPNUM}.{stamp}.bitmap.fits"
    if not path.is_file():
        return None, "missing_bitmap"
    bitmap, header = geometry.read_sharp(path)
    lon, _ = geometry.lonlat_maps(header, bitmap.shape)
    selected = lon[bitmap >= 33]
    if not selected.size or not np.isfinite(selected).all():
        return None, "invalid_footprint"
    sector, offset = sectors(selected)
    if (sector != longitude_sector).any() or not within_sector(offset).all():
        return None, "footprint_crosses_boundary"
    return ARMS[longitude_sector % 2], "ok"


def sources_by_arm(sharp_dir):
    selection = pd.read_csv(CATALOG, usecols=COLS)
    selection = selection.query("role != 'control' and valid_bl == 1 and npos >= 20 and nneg >= 20 and "
                                "phi_mx >= 1e21 and cycle_state != 'AMBIGUOUS' and cycle in [24, 25]").copy()
    if selection.HARPNUM.duplicated().any() or selection.family_id.isna().any():
        raise ValueError("Invalid catalogue identities")
    assignment = [locate_patch(row, sharp_dir) for row in selection.itertuples(index=False)]
    selection[["arm", "status"]] = pd.DataFrame(assignment, index=selection.index)
    family_sides = selection.dropna(subset="arm").groupby("family_id").arm.nunique()
    crosses = selection.family_id.isin(family_sides[family_sides > 1].index) & selection.arm.notna()
    selection.loc[crosses, "status"] = "family_in_both_arms"
    selection.loc[crosses, "arm"] = None
    return selection.rename(columns={"CR": "cr"})


def n_float(value):
    return float(value) if np.isfinite(value) else None


def concordance(pairs):
    a, b = pairs.rate_g_per_day_A, pairs.rate_g_per_day_B
    if len(pairs) < 3:
        return dict(n=len(pairs), rate_rho=None, amplitude_rho=None, same_sign=None,
                    clear_n=0, clear_same_sign=None)
    clear = (a.abs() >= a.abs().median()) & (b.abs() >= b.abs().median())
    same = (a >= 0) == (b >= 0)
    return dict(n=len(pairs), rate_rho=n_float(spearmanr(a, b).statistic),
                amplitude_rho=n_float(spearmanr(pairs.activity_g_A, pairs.activity_g_B).statistic),
                same_sign=float(same.mean()), clear_n=int(clear.sum()),
                clear_same_sign=n_float(same[clear].mean()))


def summary(activity, selection):
    key = ["cr", "hemisphere"]
    arms = activity.dropna(subset="rate_g_per_day").pivot(
        index=key, columns="arm", values=["activity_g", "rate_g_per_day"]
    ).dropna().reset_index()
    arms.columns = [f"{v}_{arm}" if arm else v for v, arm in arms.columns]
    all_counts = selection.groupby(key).agg(n_all=("HARPNUM", "size"), ncycle=("cycle", "nunique"),
                                           cycle=("cycle", "first"))
    arm_counts = selection.dropna(subset="arm").groupby(key + ["arm"]).size().unstack(fill_value=0)
    paired = arms.merge(all_counts.reset_index(), on=key, validate="one_to_one").merge(
        arm_counts.reindex(columns=ARMS).reset_index(), on=key, how="left", validate="one_to_one")
    paired[["A", "B"]] = paired[["A", "B"]].fillna(0)
    paired = paired.query("n_all >= 3 and ncycle == 1").copy()
    viable = paired.query("A >= 3 and B >= 3")
    pref = {f"{c}{h}": concordance(paired[(paired.cycle == c) & (paired.hemisphere == h)]) for c, h in CELLS}
    eligible = {f"{c}{h}": concordance(viable[(viable.cycle == c) & (viable.hemisphere == h)]) for c, h in CELLS}
    rates = viable[["rate_g_per_day_A", "rate_g_per_day_B"]]
    centred = rates - rates.groupby([viable.cycle, viable.hemisphere]).transform("median")
    aggregate = concordance(viable)
    aggregate["centred_rate_rho"] = (n_float(spearmanr(centred.iloc[:, 0], centred.iloc[:, 1]).statistic)
                                       if len(viable) >= 3 else None)
    all_ok = aggregate["centred_rate_rho"] is not None and aggregate["centred_rate_rho"] >= 0.60
    strata_ok = all(v["n"] >= 10 and v["rate_rho"] is not None and v["rate_rho"] >= 0.35
                    for v in eligible.values())
    sign_ok = aggregate["clear_same_sign"] is not None and aggregate["clear_same_sign"] >= 0.70
    target = paired[(paired.cr.between(2283, 2288)) & (paired.hemisphere == "S")]
    return dict(source_selection=selection.status.value_counts().to_dict(), paired_magnetic_prefilter=pref,
                paired_source_eligible=eligible, pooled_source_eligible=aggregate,
                source_eligible_n_cr=int(viable.cr.nunique()),
                gate=dict(count=len(viable) >= 80, strata=strata_ok, rate_agreement=all_ok, sign_agreement=sign_ok,
                          passed=len(viable) >= 80 and strata_ok and all_ok and sign_ok),
                southern_episode=target.to_dict(orient="records"))


def selftest():
    s, offset = sectors(np.array([-6.0, 3.1, 59.0, 66.0, 123.1, 354.0]))
    assert s.tolist() == [5, 0, 0, 1, 2, 5]
    assert within_sector(offset).tolist() == [True, True, False, True, True, True]
    assert crossed_rotation(2100, 5, -12) == 2101
    assert crossed_rotation(2100, 355, 12) == 2099
    assert crossed_rotation(2100, 90, 12) == 2100
    print("Selftest superato")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("selftest", "freeze", "run"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--maps", type=Path, default=MAP_DIR)
    parser.add_argument("--sharp", type=Path, default=SHARP_DIR)
    args = parser.parse_args()
    if args.stage == "selftest":
        selftest()
        return
    if args.stage == "freeze":
        write_json(RECEIPT, {"inputs": source_hashes(), "authorization": "si va bene procdi",
                             "stage": "metadata and magnetic inputs only"})
        return
    if args.out is None:
        parser.error("--out is required")
    if json.loads(RECEIPT.read_text())["inputs"] != source_hashes():
        raise ValueError("Frozen sources do not match")
    args.out.mkdir(exist_ok=False)
    activity = map_activity(args.maps)
    selection = sources_by_arm(args.sharp)
    results = summary(activity, selection)
    results["receipt_sha256"] = hashlib.sha256(RECEIPT.read_bytes()).hexdigest()
    activity.to_csv(args.out / "SPLIT_ACTIVITY.csv", index=False, mode="x")
    selection.to_csv(args.out / "SPLIT_ASSIGNMENTS.csv", index=False, mode="x")
    write_json(args.out / "SPLIT_FEASIBILITY.json", results)


if __name__ == "__main__":
    main()
