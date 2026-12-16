#!/usr/bin/env python3
"""C extended (test 5 / prediction 5 on cycles 23-25): BLIND audit of the unfilled MDI synoptic maps (mdi.synoptic_Mr_96m).

What is read: file inventory and SHA-256, PROVENANCE.json, a WHITELIST of header keywords (identity of the series, CAR_ROT,
unit, calibration version, grid and coordinates, times), and, from the image, ONLY the boolean mask np.isfinite() in the
rows of the 60-75 deg belts. No B_r value is read into any statistic, printed or written: no sum, mean, sign, extreme or
quantile of the data; header statistics keywords (DATAMIN, DATAMAX, DATAMEAN, DATARMS, ...) are never read.
Rules: reviews/NOTE_CODEX/C_ESTESO_POLO_MDI_DECISIONE_20261216_PER_CODEX.txt (REV. 2-3: P1 audit), belt and cover rule of
docs/PROTOCOL_EQ8_C_TEST5_POLAR_YIELD.md (60-75 deg, f_cop >= 95 %).

Run from the BL repository root.
  selftest        synthetic FITS only (checks that values never reach the outputs)
  run             writes results/C_EXTENDED_MDI_AUDIT/ (AUDIT_FILES.csv, AUDIT_SUMMARY.json, AUDIT_RECEIPT.json)
"""

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.io import fits

DIR = Path("/storage/shared/gianluca/MDI_synoptic_Mr_unfilled")
OUT = Path("results/C_EXTENDED_MDI_AUDIT")
CR_RANGE = (1909, 2104)
EXPECTED_MISSING = (1938, 1939, 1940)
BELT = (60.0, 75.0)
MIN_COVER = 0.95
SERIES_CONTENT = "carrington synoptic chart of mr field"
WHITELIST = ("DRMS_ID", "RECNUM", "CAR_ROT", "T_START", "T_STOP", "T_REC", "T_OBS", "BUNIT", "CALVER64", "CONTENT",
             "TELESCOP", "INSTRUME", "CTYPE1", "CTYPE2", "CUNIT1", "CUNIT2", "CRPIX1", "CRPIX2", "CRVAL1", "CRVAL2", "CDELT1",
             "CDELT2", "NAXIS1", "NAXIS2", "BITPIX", "BLANK", "BZERO", "BSCALE", "QUALITY", "HISTORY_N")
SERIES = "mdi.synoptic_Mr_96m"
SEGMENT = "data"
FILLING_MARKERS = ("POLFIL", "LAT0", "POLE_FILL", "FILLED")
# primary cell limits of the C-extended design (note REV. 3): source window [k-3, k+3] in ARISE-MDI (CR <= 2096),
# polar maps [k-3, k+Delta+3] all MDI (CR <= 2104): k <= 2088 at Delta = 13, k <= 2075 at Delta = 26
K_MAX = {13: 2088, 26: 2075}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def header_keys(header):
    """Whitelisted keywords only (no statistics keywords), plus the count of HISTORY cards and filling markers."""
    out = {}
    for k in WHITELIST:
        if k == "HISTORY_N":
            out[k] = len(header.get("HISTORY", [])) if "HISTORY" in header else 0
        elif k in header:
            v = header[k]
            out[k] = v if isinstance(v, (int, float, str, bool)) else str(v)
    out["filling_markers"] = sorted(k for k in header.keys() if any(m in k.upper() for m in FILLING_MARKERS))
    return out


def belt_rows(header, ny, hemisphere):
    """Rows of the 60-75 deg belt from the CEA sine-latitude grid (same formula as eq8_c_test5.belt_moment)."""
    mu = header["CRVAL2"] + (np.arange(ny) + 1 - header["CRPIX2"]) * header["CDELT2"]
    s = 1 if hemisphere == "N" else -1
    take = (s * mu >= np.sin(np.deg2rad(BELT[0]))) & (s * mu <= np.sin(np.deg2rad(BELT[1])))
    return take, mu


def finite_cover(data, take):
    """Fraction of finite pixels in the belt rows, and per row; only the boolean mask of the data is formed."""
    mask = np.isfinite(data[take, :])
    return float(mask.mean()), mask.mean(axis=1)


def image_hdu(hdus):
    imgs = [x for x in hdus if x.is_image and x.header.get("NAXIS") == 2]
    if len(imgs) != 1:
        raise ValueError("image HDU not unique")
    return imgs[0]


def check_geometry(header):
    """CEA sine-latitude grid 3600 x 1440 with non-empty belts of the expected width in both hemispheres."""
    if header.get("CTYPE2") != "CRLT-CEA" or str(header.get("CUNIT2", "")).lower() != "sine latitude":
        raise ValueError("grid is not CRLT-CEA in sine latitude")
    nx, ny = header["NAXIS1"], header["NAXIS2"]
    if (nx, ny) != (3600, 1440):
        raise ValueError(f"unexpected size {nx} x {ny}")
    rows = {}
    for hem in "NS":
        take, mu = belt_rows(header, ny, hem)
        if take.sum() == 0:
            raise ValueError(f"empty belt {hem}")
        rows[hem] = (take, mu)
    return rows


def identity_problems(header, cr, prov_rec):
    """Pre-pixel checks: DRMS_ID = series:RECNUM:segment, CAR_ROT = file name, unit, content, provenance keywords."""
    p = []
    did = str(header.get("DRMS_ID", ""))
    parts = did.split(":")
    recnum = str(header.get("RECNUM", "")).strip()
    if not recnum.isdigit():
        p.append("RECNUM missing or not an integer")
    if len(parts) != 3 or parts[0] != SERIES or parts[2] != SEGMENT or parts[1] != recnum:
        p.append("DRMS_ID")
    if int(header.get("CAR_ROT", -1)) != cr:
        p.append("CAR_ROT differs from the file name")
    if str(header.get("BUNIT", "")).strip().lower() != "mx/cm^2":
        p.append("unit")
    if str(header.get("CONTENT", "")).strip().lower() != SERIES_CONTENT:
        p.append("series content")
    if prov_rec is None:
        p.append("CR absent from PROVENANCE")
    else:
        for k in ("CAR_ROT", "T_START", "T_STOP", "CALVER64", "BUNIT", "CONTENT"):
            if k not in prov_rec or k not in header:
                p.append(f"{k} missing")
            elif str(prov_rec[k]).strip() != str(header[k]).strip():
                p.append(f"PROVENANCE {k}")
    if any(m in k.upper() for k in header.keys() for m in FILLING_MARKERS):
        p.append("polar-filling keyword present")
    return p


def pre_pixel(path, cr, prov_rec):
    """Header-only pass (no pixel read): whitelisted keywords, identity, provenance, geometry."""
    rec = dict(cr=cr, file=path.name)
    with fits.open(path, memmap=False, uint=False) as hdus:
        hdu = image_hdu(hdus)
        h = header_keys(hdu.header)
        rec.update({f"h_{k}": v for k, v in h.items() if k != "filling_markers"})
        rec["filling_markers"] = ";".join(h["filling_markers"])
        problems = identity_problems(hdu.header, cr, prov_rec)
        try:
            rows = check_geometry(hdu.header)
            for hem in "NS":
                take, mu = rows[hem]
                rec[f"belt_rows_{hem}"] = int(take.sum())
                rec[f"belt_mu_min_{hem}"] = float(np.abs(mu[take]).min())
                rec[f"belt_mu_max_{hem}"] = float(np.abs(mu[take]).max())
        except ValueError as e:
            problems.append(str(e))
    rec["status"] = "ok" if not problems else "; ".join(problems)
    return rec


def pixel_pass(path, rec):
    """Finite-pixel mask in the belt rows only (memmap off, uint off: BLANK and scaling give NaN for missing pixels)."""
    per_row = {}
    with fits.open(path, memmap=False, uint=False) as hdus:
        hdu = image_hdu(hdus)
        rows = check_geometry(hdu.header)
        data = hdu.data
        for hem in "NS":
            cover, r = finite_cover(data, rows[hem][0])
            rec[f"f_cop_{hem}"] = cover
            rec[f"valid_{hem}"] = bool(cover >= MIN_COVER)
            per_row[hem] = r.tolist()
        del data
    return per_row


def admissible_centres(valid, lag, kmax, present):
    """Admissibility by polar coverage: centres k whose MDI maps are ALL present over [k-3, k+lag+3] (inventory, CR <= 2104,
    k-3 >= 1909: no centre spans the SOHO gap) and with at least 5 valid maps in each 7-CR window of the difference
    (around k and around k + lag), k <= kmax."""
    v, have = set(valid), set(present)
    out = []
    for k in range(CR_RANGE[0] + 3, kmax + 1):
        if k + lag + 3 > CR_RANGE[1] or not all(c in have for c in range(k - 3, k + lag + 4)):
            continue
        w0 = sum(1 for c in range(k - 3, k + 4) if c in v)
        w1 = sum(1 for c in range(k + lag - 3, k + lag + 4) if c in v)
        if w0 >= 5 and w1 >= 5:
            out.append(k)
    return out


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    prov = json.loads((DIR / "PROVENANCE.json").read_text())
    sums = dict(line.split()[::-1] for line in (DIR / "SHA256SUMS").read_text().splitlines() if line.strip())
    files = sorted(DIR.glob("mdi.synoptic_mr_96m.*.data.fits"))
    crs = [int(p.name.split(".")[2]) for p in files]
    expected = [c for c in range(CR_RANGE[0], CR_RANGE[1] + 1) if c not in EXPECTED_MISSING]
    inventory = dict(n_files=len(files), n_expected=len(expected), missing=sorted(set(range(CR_RANGE[0], CR_RANGE[1] + 1))
                                                                                 - set(crs)),
                     unexpected=sorted(set(crs) - set(expected)), provenance_records=prov.get("n_records"),
                     provenance_missing=prov.get("missing_cr"), provenance_query=prov.get("query"),
                     provenance_request=prov.get("request_id"))
    prov_by_cr, prov_errors = {}, []
    for r in prov.get("keywords", []):
        try:
            prov_by_cr[int(str(r["CAR_ROT"]).strip())] = r
        except (KeyError, ValueError, TypeError) as e:
            prov_errors.append(f"PROVENANCE record without a numeric CAR_ROT ({type(e).__name__})")
    manifest = sorted(sums)
    stops = list(prov_errors)
    if inventory["missing"] != sorted(EXPECTED_MISSING) or inventory["unexpected"]:
        stops.append("inventory differs from the expected gaps")
    if manifest != sorted(p.name for p in files):
        stops.append("SHA256SUMS manifest differs from the files")
    if prov.get("n_records") != len(files) or sorted(prov.get("missing_cr", [])) != sorted(EXPECTED_MISSING) \
            or sorted(prov_by_cr) != sorted(crs):
        stops.append("PROVENANCE differs from the files")
    rows = []
    for p, cr in zip(files, crs):
        try:
            rec = pre_pixel(p, cr, prov_by_cr.get(cr))
        except Exception as e:          # read or parse error: recorded, and the audit stops before the pixels
            rec = dict(cr=cr, file=p.name, status=f"read error: {type(e).__name__}: {e}")
        try:
            rec["sha256"] = sha(p)
            rec["sha_ok"] = sums.get(p.name) == rec["sha256"]
        except OSError as e:
            rec["sha256"], rec["sha_ok"] = None, False
            rec["status"] = (rec.get("status", "ok") + "; " if rec.get("status", "ok") != "ok" else "") + \
                f"read error: {type(e).__name__}: {e}"
        rows.append(rec)
    df = pd.DataFrame(rows).sort_values("cr")
    if not df.sha_ok.all():
        stops.append("hash")
    if not (df.status == "ok").all():
        stops.append("identity, provenance or geometry: " + "; ".join(sorted(set(df.status[df.status != "ok"]))))
    if "h_DRMS_ID" in df and df.h_DRMS_ID.duplicated().any():
        stops.append("DRMS_ID not unique")
    if stops:
        df.to_csv(OUT / "AUDIT_FILES_PRE_PIXEL.csv", index=False)
        raise SystemExit("audit stopped before reading any pixel: " + " | ".join(stops))
    per_row = {}
    for i, (p, cr) in enumerate(zip(files, crs)):
        rec = rows[i]
        per_row[cr] = pixel_pass(p, rec)
    df = pd.DataFrame(rows).sort_values("cr")
    df.to_csv(OUT / "AUDIT_FILES.csv", index=False)
    with open(OUT / "AUDIT_BELT_ROW_COVER.json", "w") as f:
        json.dump({str(k): v for k, v in per_row.items()}, f)
    valid = {h: df[df[f"valid_{h}"].fillna(False).astype(bool)].cr.tolist() for h in "NS"}
    gaps_by_hemi = {h: df[~df[f"valid_{h}"].fillna(False).astype(bool)].cr.tolist() for h in "NS"}
    grid = df[["h_CRPIX2", "h_CRVAL2", "h_CDELT2", "belt_rows_N", "belt_rows_S"]].drop_duplicates()
    summary = dict(
        inventory=inventory,
        all_sha_ok=bool(df.sha_ok.all()), all_status_ok=bool((df.status == "ok").all()),
        status_counts=df.status.value_counts().to_dict(),
        calver64=sorted(map(str, df.get("h_CALVER64", pd.Series(dtype=str)).dropna().unique())),
        content=sorted(map(str, df.get("h_CONTENT", pd.Series(dtype=str)).dropna().unique())),
        bunit=sorted(map(str, df.get("h_BUNIT", pd.Series(dtype=str)).dropna().unique())),
        instrume=sorted(map(str, df.get("h_INSTRUME", pd.Series(dtype=str)).dropna().unique())),
        distinct_belt_grids=grid.to_dict(orient="records"),
        n_valid_cells={h: len(v) for h, v in valid.items()},
        invalid_cr={h: v for h, v in gaps_by_hemi.items()},
        f_cop_quantiles={h: [float(x) for x in df[f"f_cop_{h}"].quantile([0, .05, .25, .5]).to_numpy()] for h in "NS"},
        drms_id_unique=bool(not df.h_DRMS_ID.duplicated().any()) if "h_DRMS_ID" in df else None,
        calver64_note="CALVER64 recorded as found; no calibration version is inferred from its value",
        admissibility_by_polar_coverage={
            str(lag): {h: dict(n=len(c := admissible_centres(valid[h], lag, kmax, crs)), first=min(c) if c else None,
                               last=max(c) if c else None) for h in "NS"} for lag, kmax in K_MAX.items()},
        admissibility_both_lags={h: len(set(admissible_centres(valid[h], 13, K_MAX[13], crs))
                                        & set(admissible_centres(valid[h], 26, K_MAX[26], crs))) for h in "NS"},
        note="coverage counts only; no B_r value read, summarised or written",
        written=time.strftime("%Y-%m-%d %H:%M:%S"))
    (OUT / "AUDIT_SUMMARY.json").write_text(json.dumps(summary, indent=1, default=str))
    rec = dict(code_sha256=sha(Path(__file__)), dir=str(DIR), provenance_sha256=sha(DIR / "PROVENANCE.json"),
               sha256sums_sha256=sha(DIR / "SHA256SUMS"),
               products={n: sha(OUT / n) for n in ("AUDIT_FILES.csv", "AUDIT_SUMMARY.json", "AUDIT_BELT_ROW_COVER.json")})
    (OUT / "AUDIT_RECEIPT.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: summary[k] for k in ("inventory", "all_sha_ok", "all_status_ok", "status_counts", "calver64",
                                              "content", "bunit", "n_valid_cells", "invalid_cr",
                                              "admissibility_by_polar_coverage", "admissibility_both_lags")},
                     indent=1, default=str))


def selftest():
    """Synthetic maps with distinctive values: the outputs must contain cover numbers only, never the data values."""
    import tempfile
    global DIR, OUT
    keep = DIR, OUT
    tmp = Path(tempfile.mkdtemp(prefix="c_ext_audit_"))
    DIR, OUT = tmp / "maps", tmp / "out"
    DIR.mkdir()
    try:
        ny, nx = 1440, 3600
        lines, kw = [], []
        mu = (np.arange(ny) + 1 - 720.5) / 720
        rows_n = np.where((mu >= np.sin(np.deg2rad(60))) & (mu <= np.sin(np.deg2rad(75))))[0]
        for cr in (1909, 1910, 1911):
            hdr = fits.Header()
            meta = dict(CAR_ROT=cr, T_START=f"T{cr}a", T_STOP=f"T{cr}b", CALVER64=0, BUNIT="Mx/cm^2",
                        CONTENT="Carrington Synoptic Chart Of Mr Field")
            for k, v in dict(DRMS_ID=f"{SERIES}:{100 + cr}:{SEGMENT}", RECNUM=100 + cr, CTYPE2="CRLT-CEA",
                             CUNIT2="Sine Latitude", CRPIX2=720.5, CRVAL2=0.0, CDELT2=1 / 720, DATAMEAN=987.654,
                             **meta).items():
                hdr[k] = v
            kw.append({k: str(v) for k, v in meta.items()})
            p = DIR / f"mdi.synoptic_mr_96m.{cr}.data.fits"
            if cr == 1909:          # float with a sentinel value
                data = np.full((ny, nx), 12345.678, dtype=np.float32)
                fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(data, hdr)]).writeto(p)
            elif cr == 1910:        # int16 with BLANK and scaling, > 5 % of the north belt missing
                data = np.full((ny, nx), 1234, dtype=np.int16)
                data[rows_n[:len(rows_n) // 10 + 1], :] = -32768
                h = fits.ImageHDU(data, hdr)
                h.header["BLANK"] = -32768
                h.header["BSCALE"] = 0.5
                h.header["BZERO"] = 32768.0
                fits.HDUList([fits.PrimaryHDU(), h]).writeto(p)
            else:                   # Rice-compressed float with NaN in the south belt (< 5 %)
                data = np.full((ny, nx), 12345.678, dtype=np.float32)
                rows_s = np.where((-mu >= np.sin(np.deg2rad(60))) & (-mu <= np.sin(np.deg2rad(75))))[0]
                data[rows_s[0], :100] = np.nan
                fits.HDUList([fits.PrimaryHDU(), fits.CompImageHDU(data, hdr,
                                                                   compression_type="RICE_1")]).writeto(p)
            lines.append(f"{sha(p)}  {p.name}")
        (DIR / "SHA256SUMS").write_text("\n".join(lines) + "\n")
        (DIR / "PROVENANCE.json").write_text(json.dumps(dict(n_records=3, missing_cr=[], query="test", keywords=kw)))
        global CR_RANGE, EXPECTED_MISSING
        keep2 = CR_RANGE, EXPECTED_MISSING
        CR_RANGE, EXPECTED_MISSING = (1909, 1911), ()
        try:
            run()
        finally:
            CR_RANGE, EXPECTED_MISSING = keep2
        df = pd.read_csv(OUT / "AUDIT_FILES.csv")
        g = df.set_index("cr")
        assert df.valid_S.all() and g.loc[1909, "valid_N"] and not g.loc[1910, "valid_N"] and g.loc[1911, "valid_N"]
        assert 0.85 < g.loc[1910, "f_cop_N"] < 0.95 and g.loc[1911, "f_cop_S"] < 1.0, g[["f_cop_N", "f_cop_S"]]
        assert df.sha_ok.all() and (df.status == "ok").all(), df.status.tolist()
        full = list(range(1909, 1916))
        assert admissible_centres(full, 0, 1912, full) == [1912]
        assert admissible_centres(full, 0, 1912, [c for c in full if c != 1915]) == []       # a missing map in the span
        for name in ("AUDIT_FILES.csv", "AUDIT_SUMMARY.json", "AUDIT_BELT_ROW_COVER.json"):
            text = (OUT / name).read_text()
            assert "12345" not in text and "987.65" not in text, f"a data value leaked into {name}"
        assert "h_DATAMEAN" not in df.columns and "h_MISSVALS" not in df.columns
        # a provenance mismatch stops the audit before any pixel is read
        prov = json.loads((DIR / "PROVENANCE.json").read_text())
        prov["keywords"][0]["T_START"] = "changed"
        del prov["keywords"][1]["CALVER64"]
        (DIR / "PROVENANCE.json").write_text(json.dumps(prov))
        CR_RANGE, EXPECTED_MISSING = (1909, 1911), ()
        global pixel_pass
        keep_pp = pixel_pass

        def forbidden(*a, **k):
            raise AssertionError("pixel_pass called despite a defect")
        pixel_pass = forbidden
        try:
            run()
            raise AssertionError("audit did not stop")
        except SystemExit as e:
            assert "before reading any pixel" in str(e)
            pre = pd.read_csv(OUT / "AUDIT_FILES_PRE_PIXEL.csv").set_index("cr")
            assert "PROVENANCE T_START" in pre.loc[1909, "status"] and "CALVER64 missing" in pre.loc[1910, "status"]
        finally:
            CR_RANGE, EXPECTED_MISSING = keep2
            pixel_pass = keep_pp
        # PROVENANCE record without a numeric CAR_ROT, and an unreadable file during SHA-256: CSV written, no pixel read
        prov["keywords"][0]["T_START"] = "T1909a"
        prov["keywords"][1]["CALVER64"] = "0"
        prov["keywords"][2]["CAR_ROT"] = "x"
        (DIR / "PROVENANCE.json").write_text(json.dumps(prov))
        keep_sha = globals()["sha"]

        def failing_sha(path):
            if str(path).endswith("1910.data.fits"):
                raise OSError("simulated read error")
            return keep_sha(path)
        globals()["sha"] = failing_sha
        pixel_pass = forbidden
        CR_RANGE, EXPECTED_MISSING = (1909, 1911), ()
        try:
            run()
            raise AssertionError("audit did not stop")
        except SystemExit as e:
            assert "before reading any pixel" in str(e) and "numeric CAR_ROT" in str(e), str(e)
            pre = pd.read_csv(OUT / "AUDIT_FILES_PRE_PIXEL.csv").set_index("cr")
            assert "read error" in pre.loc[1910, "status"], pre.status.tolist()
        finally:
            CR_RANGE, EXPECTED_MISSING = keep2
            pixel_pass = keep_pp
            globals()["sha"] = keep_sha
    finally:
        DIR, OUT = keep
    print("selftest ok (no data value in the outputs)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "run"])
    a = ap.parse_args()
    selftest() if a.cmd == "selftest" else run()


if __name__ == "__main__":
    sys.exit(main())
