#!/usr/bin/env python3
"""Equation (8), step E-a: activity amplitude T and rate dT/dt from MDI and HMI synoptic maps (no response, no SSN).

Integral proxy per hemisphere (as the 'unmasked' branch of eq8_hmi_mask.py): A = sum |B| 1[|B| >= B_min] / N_finite over
0-40 deg, B_min = 50 G on HMI and 50 x 1.36 G on MDI; MDI moved to the HMI scale with the ARISE factor (A / 1.36).
T = sqrt(A) before the filter; Savitzky-Golay over 7 CR for T and dT/dt, each window inside one instrument without gaps.

Run from the BL repository root.
  selftest                       synthetic checks only
  freeze --approval "<text>"     write the E-a receipt
  run                            write results/EQ8_E/PREDICTORS_MDI_HMI.csv and E_A_CHECKS.json (one run only)

Docs: docs/PROTOCOL_EQ8_E_ARISE_THREE_CYCLES.md, section 2.
"""

import argparse
import hashlib
import json
from pathlib import Path

from astropy.io import fits
import numpy as np
import pandas as pd
from scipy.signal import savgol_coeffs

PROTOCOL = Path("docs/PROTOCOL_EQ8_E_ARISE_THREE_CYCLES.md")
OUT = Path("results/EQ8_E")
RECEIPT = OUT / "FREEZE_E_A.json"
MDI_DIR = Path("/storage/shared/gianluca/MWO_project/sunpy/data")
MDI_AUDIT = Path("results/MDI_SYNOPTIC_AUDIT/FILES.csv")
HMI_DIR = Path("/storage/shared/gianluca/HMI_synoptic_Mr_unfilled")
HMI_REFERENCE = Path("results/EQ8_HMI/MASK/MASKED_ACTIVITY.csv")  # frozen HMI 'unmasked' proxy, reproduced exactly
MDI_CR = (1909, 2104)
HMI_CR = (2096, 2316)
SWITCH_CR = 2097
FACTOR = 1.36
FIELD_MIN_HMI = 50.0
LATITUDE_MAX = 40.0
MIN_FINITE = 0.95
LAT0_MIN = 60.0       # polar filling of the MDI maps starts at LAT0: the 0-40 deg band is the original Mr field
WINDOW = 7
CARRINGTON_DAYS = 27.2753
OVERLAP = (2097, 2104)
RATIO_MEDIAN = (0.85, 1.15)
RATIO_EACH = (0.7, 1.3)
RATE_TOL = 0.25


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def band_activity(image, header, hemisphere, field_min):
    """A over the 0-40 deg band of one hemisphere; only finite pixels in the denominator; None below 95 % coverage."""
    if header["CTYPE2"] != "CRLT-CEA" or header["CUNIT2"].lower() != "sine latitude":
        raise ValueError("Expected a CEA grid with a sine-latitude axis")
    ny = image.shape[0]
    sine_lat = header["CRVAL2"] + (np.arange(ny) + 1 - header["CRPIX2"]) * header["CDELT2"]
    coord = {"N": 1, "S": -1}[hemisphere] * sine_lat
    band = image[(coord > 0) & (coord <= np.sin(np.deg2rad(LATITUDE_MAX)))]
    valid = np.isfinite(band)
    coverage = valid.mean()
    if coverage < MIN_FINITE:
        return None, coverage
    field = np.abs(band[valid].astype(float))
    return float(field[field >= field_min].sum() / valid.sum()), float(coverage)


def map_image(path):
    with fits.open(path) as hdus:
        hdu, = [h for h in hdus if h.is_image and h.header.get("NAXIS") == 2]
        return hdu.data, hdu.header


def instrument_series(instrument):
    rows = []
    if instrument == "MDI":
        lo, hi, field_min = *MDI_CR, FIELD_MIN_HMI * FACTOR
        audit = pd.read_csv(MDI_AUDIT)
        hashes = dict(zip(audit["file"].astype(str), audit["sha256"].astype(str)))
    else:
        lo, hi, field_min = *HMI_CR, FIELD_MIN_HMI
    for cr in range(lo, hi + 1):
        path = (MDI_DIR / f"mdi.synoptic_mr_polfil_96m.{cr}.Br_polfil.fits" if instrument == "MDI"
                else HMI_DIR / f"hmi.Synoptic_Mr.{cr}.fits")
        if not path.is_file():
            if instrument == "MDI" and path.name in hashes:
                raise ValueError(f"{path}: inventoried in the MDI audit but missing")
            rows += [dict(cr=cr, hemisphere=h, instrument=instrument, status="missing_map") for h in "NS"]
            continue
        image, header = map_image(path)
        if header.get("CAR_ROT") != cr:
            raise ValueError(f"{path}: CAR_ROT differs from the name")
        if instrument == "MDI":
            if float(header.get("LAT0", 0)) < LAT0_MIN:
                raise ValueError(f"{path}: polar filling starts below {LAT0_MIN} deg")
            if hashes.get(path.name) != sha(path):
                raise ValueError(f"{path}: missing from or different from the MDI synoptic audit")
        for h in "NS":
            a, cov = band_activity(image, header, h, field_min)
            rows.append(dict(cr=cr, hemisphere=h, instrument=instrument, status="ok" if a is not None else "low_coverage",
                             coverage=cov, A_native_g=a, A_hmi_g=None if a is None else a / (FACTOR if instrument == "MDI" else 1)))
    return pd.DataFrame(rows)


def smooth(frame):
    """T = sqrt(A) per hemisphere and instrument; SG(7) value and derivative only where the whole window is one
    instrument, consecutive CR and status ok. The caller selects the rows first (primary eras, or the overlap)."""
    c0 = savgol_coeffs(WINDOW, 2, use="dot")
    c1 = savgol_coeffs(WINDOW, 2, deriv=1, delta=CARRINGTON_DAYS, use="dot")
    half = WINDOW // 2
    out = frame.copy()
    out["T_raw"] = np.sqrt(out.A_hmi_g)
    out["T"] = np.nan
    out["Tdot_per_day"] = np.nan
    for _, g in out.groupby(["instrument", "hemisphere"]):
        g = g.sort_values("cr")
        cr, t, ok = g.cr.to_numpy(), g.T_raw.to_numpy(), (g.status == "ok").to_numpy()
        for k in range(half, len(g) - half):
            w = slice(k - half, k + half + 1)
            if ok[w].all() and (np.diff(cr[w]) == 1).all():
                out.loc[g.index[k], "T"] = c0 @ t[w]
                out.loc[g.index[k], "Tdot_per_day"] = c1 @ t[w]
    return out


def checks(raw, primary):
    """Bridge on CR 2097-2104: all 16 amplitude ratios finite; dT/dt from windows entirely inside the overlap (centres
    2100, 2101), compared in units of the dT/dt standard deviation of the HMI era of the primary series."""
    overlap = raw[raw.cr.between(*OVERLAP)]
    mdi = overlap[overlap.instrument == "MDI"].set_index(["cr", "hemisphere"])
    hmi = overlap[overlap.instrument == "HMI"].set_index(["cr", "hemisphere"])
    keys = [(c, h) for c in range(OVERLAP[0], OVERLAP[1] + 1) for h in "NS"]
    ratios = [float(mdi.A_hmi_g.get(k, np.nan) / hmi.A_hmi_g.get(k, np.nan)) for k in keys]
    finite = len(ratios) == 16 and all(np.isfinite(ratios))
    med = float(np.median(ratios)) if finite else None
    ratio_ok = bool(finite and RATIO_MEDIAN[0] <= med <= RATIO_MEDIAN[1] and all(RATIO_EACH[0] <= x <= RATIO_EACH[1] for x in ratios))
    sm = smooth(overlap).set_index(["instrument", "cr", "hemisphere"])
    era = primary[(primary.instrument == "HMI") & (primary.cr >= SWITCH_CR)]
    s_rate = float(era.Tdot_per_day.std(ddof=1))
    rate = []
    for c, h in keys:
        m, q = sm.Tdot_per_day.get(("MDI", c, h), np.nan), sm.Tdot_per_day.get(("HMI", c, h), np.nan)
        if np.isfinite(m) and np.isfinite(q):
            rate.append(dict(cr=c, hemisphere=h, mdi=float(m), hmi=float(q), abs_diff_over_s=abs(m - q) / s_rate))
    rate_ok = bool(len(rate) >= 2 and all(r["abs_diff_over_s"] <= RATE_TOL for r in rate))
    return dict(ratios=ratios, ratios_all_finite=finite, ratio_median=med, ratio_ok=ratio_ok, s_rate_per_day=s_rate,
                rate_comparisons=rate, rate_ok=rate_ok, bridge_ok=ratio_ok and rate_ok)


def hmi_reproduction(raw):
    """The HMI part must reproduce the frozen 'unmasked' proxy: unique keys, same set of valid cells, equal A after a CSV
    round trip."""
    import io
    ref = pd.read_csv(HMI_REFERENCE)
    ref = ref[ref.method == "unmasked"]
    if ref.duplicated(["cr", "hemisphere"]).any():
        return False
    ref_ok = ref[ref.status == "ok"].set_index(["cr", "hemisphere"]).raw_activity_g
    mine = raw[raw.instrument == "HMI"]
    mine = pd.read_csv(io.StringIO(mine.to_csv(index=False)))  # round trip as written
    if mine.duplicated(["cr", "hemisphere"]).any():
        return False
    mine_ok = mine[mine.status == "ok"].set_index(["cr", "hemisphere"]).A_native_g
    same = set(ref_ok.index) == set(mine_ok.index)
    # Exact equality of the values reread from CSV, keys aligned (verified bit for bit on 15 Dec; Codex).
    return bool(same and np.array_equal(mine_ok.loc[ref_ok.index].to_numpy(), ref_ok.to_numpy()))


def primary_series(raw):
    """Eras chosen BEFORE the filter: MDI for CR <= 2096, HMI for CR >= 2097; then SG within each instrument."""
    keep = ((raw.instrument == "MDI") & (raw.cr < SWITCH_CR)) | ((raw.instrument == "HMI") & (raw.cr >= SWITCH_CR))
    return smooth(raw[keep]).sort_values(["cr", "hemisphere"]).reset_index(drop=True)


def json_safe(o):
    """Non-finite numbers become null (strict JSON; Codex, 15/12)."""
    if isinstance(o, dict):
        return {k: json_safe(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [json_safe(v) for v in o]
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def run():
    verify_receipt()
    OUT.mkdir(parents=True, exist_ok=True)
    try:  # exclusive start marker before any check or write: two simultaneous starts cannot both pass (Codex, 15/12)
        with (OUT / "RUN_STARTED_E_A").open("x") as marker:
            marker.write(pd.Timestamp.now(tz="Europe/Rome").isoformat() + "\n")
    except FileExistsError:
        raise SystemExit("E-a refused: a run was already started (RUN_STARTED_E_A)") from None
    products = ("PREDICTORS_MDI_HMI.csv", "PREDICTORS_BOTH_INSTRUMENTS.csv", "E_A_CHECKS.json", "RUN_RECEIPT_E_A.json")
    for k in products:
        if (OUT / k).exists():
            raise SystemExit(f"E-a refused: {k} already exists")
    raw = pd.concat([instrument_series("MDI"), instrument_series("HMI")], ignore_index=True)
    primary = primary_series(raw)
    out = dict(hmi_reproduces_frozen_proxy=hmi_reproduction(raw), **checks(raw, primary))
    usable = out["hmi_reproduces_frozen_proxy"] and out["bridge_ok"]
    out["predictors_published"] = usable
    raw.to_csv(OUT / "PREDICTORS_BOTH_INSTRUMENTS.csv", index=False)
    written = ["PREDICTORS_BOTH_INSTRUMENTS.csv", "E_A_CHECKS.json"]
    if usable:  # the predictors are released only if both requirements hold; otherwise E stops for an amendment
        primary.to_csv(OUT / "PREDICTORS_MDI_HMI.csv", index=False)
        written.insert(0, "PREDICTORS_MDI_HMI.csv")
    (OUT / "E_A_CHECKS.json").write_text(json.dumps(json_safe(out), indent=2, allow_nan=False) + "\n")
    with (OUT / "RUN_RECEIPT_E_A.json").open("x") as f:
        json.dump(dict(freeze_receipt_sha256=sha(RECEIPT), products={k: sha(OUT / k) for k in written}), f, indent=2)
        f.write("\n")
    print(json.dumps({k: out[k] for k in ("hmi_reproduces_frozen_proxy", "ratio_median", "ratio_ok", "rate_ok", "bridge_ok",
                                          "predictors_published")}))


def inputs():
    return {str(p): sha(p) for p in (PROTOCOL, Path(__file__).resolve().relative_to(Path.cwd()), MDI_AUDIT, HMI_REFERENCE)}


def freeze(approval):
    if not approval.strip() or not PROTOCOL.is_file():
        raise SystemExit("E-a freeze requires the final protocol and Gianluca's written approval")
    OUT.mkdir(parents=True, exist_ok=True)
    with RECEIPT.open("x") as f:
        json.dump(dict(stage="EQ8_E_A", approval=approval, sha256=inputs()), f, indent=2)
        f.write("\n")


def verify_receipt():
    if not RECEIPT.is_file():
        raise SystemExit("E-a refused: no freeze receipt")
    r = json.loads(RECEIPT.read_text())
    if r.get("stage") != "EQ8_E_A" or not r.get("approval", "").strip() or r.get("sha256") != inputs():
        raise SystemExit("E-a refused: receipt or fingerprints differ")


def selftest():
    header = dict(CTYPE2="CRLT-CEA", CUNIT2="Sine Latitude", CRVAL2=0.0, CRPIX2=720.5, CDELT2=2 / 1440)
    image = np.zeros((1440, 20))
    sine = (np.arange(1440) + 1 - 720.5) * (2 / 1440)
    north = (sine > 0) & (sine <= np.sin(np.deg2rad(40)))
    image[north, :5] = 100.0                      # half of the northern band at 100 G
    image[north, 5] = 30.0                        # below threshold: counted in the denominator only
    a, cov = band_activity(image, header, "N", 50.0)
    assert cov == 1.0 and abs(a - 25.0) < 1e-12
    image[north, 19] = np.nan                     # non-finite pixels leave the denominator (coverage 95 %)
    a, cov = band_activity(image, header, "N", 50.0)
    assert abs(a - 100 * 5 / 19) < 1e-9 and abs(cov - .95) < 1e-12
    image[north, 18] = np.nan                     # coverage 90 % < 95 %: no value
    assert band_activity(image, header, "N", 50.0)[0] is None
    assert band_activity(image, header, "S", 50.0)[0] == 0.0
    # SG windows never cross a gap or the instrument switch.
    cr = np.arange(1930, 1950)
    f = pd.DataFrame(dict(cr=cr, hemisphere="N", instrument="MDI", status=np.where((cr >= 1938) & (cr <= 1940), "missing_map", "ok"),
                          A_hmi_g=np.where((cr >= 1938) & (cr <= 1940), np.nan, (cr - 1900.0) ** 2)))
    s = smooth(f)
    good = s.dropna(subset=["T"]).cr.tolist()
    assert all(c + 3 < 1938 or c - 3 > 1940 for c in good) and 1934 in good and 1944 in good
    # sqrt before the filter: T = cr - 1900 exactly (quadratic SG reproduces a line), dT/dt = 1 / 27.2753 per day.
    row = s.set_index("cr").loc[1934]
    assert abs(row["T"] - 34) < 1e-9 and abs(row["Tdot_per_day"] - 1 / CARRINGTON_DAYS) < 1e-12
    # Eras are selected before the filter: an HMI window never uses MDI rows and vice versa.
    rows = [dict(cr=c, hemisphere="N", instrument=i, status="ok", A_hmi_g=float(c - 2000) ** 2)
            for c in range(2090, 2110) for i in ("MDI", "HMI")]
    prim = primary_series(pd.DataFrame(rows))
    assert set(prim[prim.cr < SWITCH_CR].instrument) == {"MDI"} and set(prim[prim.cr >= SWITCH_CR].instrument) == {"HMI"}
    smoothed = prim.dropna(subset=["T"]).cr.tolist()
    assert 2096 not in smoothed and 2097 not in smoothed and 2093 in smoothed and 2100 in smoothed
    assert json.dumps(json_safe(dict(r=[1.0, float("nan")], m=float("inf"))), allow_nan=False) == '{"r": [1.0, null], "m": null}'
    print("E-a self-test passed (synthetic only)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("selftest", "freeze", "run"))
    parser.add_argument("--approval", default="")
    args = parser.parse_args()
    {"selftest": selftest, "run": run}.get(args.mode, lambda: freeze(args.approval))()


if __name__ == "__main__":
    main()
