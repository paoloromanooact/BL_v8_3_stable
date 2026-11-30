"""SFT observed-evolution pilot, draft §4: the time interval from T_OBS (TAI) instead of the nominal T_REC, from local
metadata only (keys.json; no pixel, no FITS data). Codex, 30 Nov 2026.

Pairs: the primary/control records of the P1 catalogue (results/P1/P1_SBL_CATALOG_BY_HARP.csv) with valid_bl = 1 and
family_rank = 0 at the primary, BEFORE any filter on time. For each record the keys.json is found by its T_REC (file
name of download_records) in the three local collections data/sharp/{fits, fits_p3, test_20240508}; exactly one copy is
required. The FITS files carry no T_OBS (checked): the headers are the keys.json.

Recorded separately:
- duplicates: a keys.json present in more than one collection. Byte-identical copies are used (declared in
  DUPLICATES.csv); copies that differ are treated as missing (no implicit precedence);
- missing: no keys.json, discordant copies, or no parsable T_OBS;
- discordant: keys.json T_REC, HARPNUM or NOAA_NUM different from the catalogue.

Interval: dt = T_OBS(control) - T_OBS(primary) in seconds (both TAI; no UTC conversion). Pool (§4): control later and
1 <= dt <= 4.5 days. Cells: dt class 1-3 (1 <= dt < 3) / 3-4.5 (3 <= dt <= 4.5) x multiplicity ("un NOAA" if NOAA_NUM
= 1, "altro/ignoto" otherwise; flag NOAA absent). Compared with the same rules on T_REC: counts per cell, entries
(in the pool by T_OBS only), exits (by T_REC only), cell changes. The geometric feasibility (C area >= 25 deg^2 with the
margin at the effective dt) is recomputed only with --short-cells-geometry, for the pairs of the two 1-3 day cells
(by T_REC or by T_OBS), with the rules of scripts/sft_observed_feasibility.py version 2 (header-only), once with the
T_REC interval (reproducing the 25 Nov counts) and once with the T_OBS interval.

    .venv/bin/python scripts/sft_observed_tobs_check.py --out reviews/SFT_OBSERVED_TOBS_20261130
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl.download_records import file_stem  # noqa: E402

CATALOG = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
ROOTS = [ROOT / "data/sharp/fits", ROOT / "data/sharp/fits_p3", ROOT / "data/sharp/test_20240508"]
DAY = 86400.0


def tai(s):
    """'YYYY.MM.DD_hh:mm:ss[.fff]_TAI' -> pandas Timestamp (TAI kept as a time scale label; differences in seconds)."""
    s = str(s)
    if not s.endswith("_TAI"):
        return pd.NaT
    return pd.to_datetime(s[:-4].replace(".", "-", 2).replace("_", " "), errors="coerce")


def index(roots):
    seen = {}
    for r in roots:
        for dp, _, fs in os.walk(r):
            for f in fs:
                if f.endswith(".keys.json"):
                    seen.setdefault(f, []).append(Path(dp) / f)
    return seen


def cells(dt_d, noaa):
    ok = dt_d.notna() & (dt_d >= 1) & (dt_d <= 4.5)
    dtc = np.where(dt_d < 3, "1-3", "3-4.5")
    mult = np.where(noaa == 1, "un NOAA", "altro/ignoto")
    return ok, pd.Series(np.where(ok, pd.Series(dtc).str.cat(pd.Series(mult), sep=" | "), ""), index=dt_d.index)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True)
    ap.add_argument("--short-cells-geometry", action="store_true")
    ap.add_argument("--all-cells-geometry", action="store_true",
                    help="feasibility of every pair of the T_REC pool (margin at dt_rec) and of the T_OBS pool (margin at dt_obs); "
                         "writes ELIGIBLE_POOL.csv (T_OBS pool and feasible at dt_obs), the input of the draw after the freeze")
    ap.add_argument("--limit", type=int, help="smoke tests only: geometry on the first N pairs")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    out.mkdir(parents=True)
    c = pd.read_csv(CATALOG, usecols=["HARPNUM", "T_REC", "role", "NOAA_NUM", "family_rank", "valid_bl", "family_id", "USFLUX"], low_memory=False)
    p, k = c[c.role == "primary"].set_index("HARPNUM"), c[c.role == "control"].set_index("HARPNUM")
    j = p.join(k, lsuffix="_p", rsuffix="_c", how="inner")
    j = j[(j.valid_bl_p == 1) & (j.family_rank_p == 0)].copy()
    seen = index(ROOTS)
    miss, disc, dups = [], [], []
    for side in ("p", "c"):
        tobs, kfile = [], []
        for harp, row in j.iterrows():
            trec = row[f"T_REC_{side}"]
            name = f"{file_stem(int(harp), trec)}.keys.json"
            found = seen.get(name, [])
            if len(found) > 1:
                same = len({hashlib.sha256(f.read_bytes()).hexdigest() for f in found}) == 1
                dups.append(dict(HARPNUM=harp, side=side, T_REC=trec, copies=len(found), identical=same,
                                 paths=";".join(str(f.relative_to(ROOT)) for f in found)))
                found = found[:1] if same else []
                if not same:
                    miss.append(dict(HARPNUM=harp, side=side, T_REC=trec, problem=f"{len(dups[-1]['paths'].split(';'))} discordant keys.json copies"))
                    tobs.append(pd.NaT)
                    kfile.append("")
                    continue
            if len(found) != 1:
                miss.append(dict(HARPNUM=harp, side=side, T_REC=trec, problem="no keys.json"))
                tobs.append(pd.NaT)
                kfile.append("")
                continue
            kk = json.loads(found[0].read_text())
            t = tai(kk.get("T_OBS", ""))
            if pd.isna(t):
                miss.append(dict(HARPNUM=harp, side=side, T_REC=trec, problem=f"T_OBS not parsable: {kk.get('T_OBS')!r}"))
            for key, cat_val in (("T_REC", trec), ("HARPNUM", int(harp)), ("NOAA_NUM", row[f"NOAA_NUM_{side}"])):
                kv = kk.get(key)
                same = (str(kv) == str(cat_val)) if key == "T_REC" else (kv is not None and not pd.isna(cat_val) and float(kv) == float(cat_val))
                if not same:
                    disc.append(dict(HARPNUM=harp, side=side, field=key, catalogue=cat_val, keys_json=kv))
            tobs.append(t)
            kfile.append(str(found[0].relative_to(ROOT)))
        j[f"T_OBS_{side}"] = tobs
        j[f"keys_{side}"] = kfile
    trec_p, trec_c = j.T_REC_p.map(tai), j.T_REC_c.map(tai)
    j["dt_rec_d"] = (trec_c - trec_p).dt.total_seconds() / DAY
    j["dt_obs_d"] = (pd.to_datetime(j.T_OBS_c) - pd.to_datetime(j.T_OBS_p)).dt.total_seconds() / DAY
    j["dt_diff_s"] = (j.dt_obs_d - j.dt_rec_d) * DAY
    noaa = j.NOAA_NUM_p
    j["noaa_absent"] = noaa.isna() | (noaa == 0)
    j["in_rec"], j["cell_rec"] = cells(j.dt_rec_d, noaa)
    j["in_obs"], j["cell_obs"] = cells(j.dt_obs_d, noaa)
    no_t = j.T_OBS_p.isna() | j.T_OBS_c.isna()
    j["change"] = np.select([j.in_obs & ~j.in_rec, ~j.in_obs & j.in_rec & no_t, ~j.in_obs & j.in_rec, j.in_obs & j.in_rec & (j.cell_obs != j.cell_rec)],
                            ["entry", "exit_missing_header", "exit_time", "cell_change"], "none")
    j.reset_index().to_csv(out / "PAIRS.csv", index=False, lineterminator="\n")
    pd.DataFrame(miss, columns=["HARPNUM", "side", "T_REC", "problem"]).to_csv(out / "MISSING.csv", index=False, lineterminator="\n")
    pd.DataFrame(disc, columns=["HARPNUM", "side", "field", "catalogue", "keys_json"]).to_csv(out / "DISCORDANT.csv", index=False, lineterminator="\n")
    pd.DataFrame(dups, columns=["HARPNUM", "side", "T_REC", "copies", "identical", "paths"]).to_csv(out / "DUPLICATES.csv", index=False, lineterminator="\n")
    labels = ["1-3 | un NOAA", "1-3 | altro/ignoto", "3-4.5 | un NOAA", "3-4.5 | altro/ignoto"]
    rows = []
    for lab in labels:
        rows.append(dict(cell=lab, n_T_REC=int((j.cell_rec == lab).sum()), n_T_OBS=int((j.cell_obs == lab).sum()),
                         noaa_absent_T_OBS=int(((j.cell_obs == lab) & j.noaa_absent).sum()),
                         entries=int(((j.cell_obs == lab) & (j.change == "entry")).sum()),
                         exits_time=int(((j.cell_rec == lab) & (j.change == "exit_time")).sum()),
                         exits_missing_header=int(((j.cell_rec == lab) & (j.change == "exit_missing_header")).sum()),
                         changed_in=int(((j.cell_obs == lab) & (j.change == "cell_change")).sum()),
                         changed_out=int(((j.cell_rec == lab) & (j.change == "cell_change")).sum())))
    s = pd.DataFrame(rows)
    s.loc[len(s)] = dict(cell="total", n_T_REC=int(j.in_rec.sum()), n_T_OBS=int(j.in_obs.sum()), noaa_absent_T_OBS=int((j.in_obs & j.noaa_absent).sum()),
                         entries=int((j.change == "entry").sum()), exits_time=int((j.change == "exit_time").sum()),
                         exits_missing_header=int((j.change == "exit_missing_header").sum()),
                         changed_in=int((j.change == "cell_change").sum()), changed_out=int((j.change == "cell_change").sum()))
    s.to_csv(out / "CELLS.csv", index=False, lineterminator="\n")
    geo_note = "geometric feasibility not recomputed"
    if a.short_cells_geometry:
        sys.path.insert(0, str(ROOT / "scripts"))
        import sft_observed_feasibility as F
        short = j[j.cell_rec.str.startswith("1-3") | j.cell_obs.str.startswith("1-3")]
        g = []
        for harp, r in short.iterrows():
            k0, k1 = F.keys(harp, r.T_REC_p), F.keys(harp, r.T_REC_c)
            a_rec = F.feasibility(k0, k1, float(r.dt_rec_d))[0]
            a_obs = F.feasibility(k0, k1, float(r.dt_obs_d))[0]
            g.append(dict(HARPNUM=harp, cell_rec=r.cell_rec, cell_obs=r.cell_obs, area_rec=a_rec, area_obs=a_obs,
                          ok_rec=a_rec >= F.AREA_MIN, ok_obs=a_obs >= F.AREA_MIN))
        G = pd.DataFrame(g)
        G.to_csv(out / "SHORT_CELLS_GEOMETRY.csv", index=False, lineterminator="\n")
        gs = pd.DataFrame([dict(cell=lab, feasible_T_REC=int((G.ok_rec & (G.cell_rec == lab)).sum()),
                                feasible_T_OBS=int((G.ok_obs & (G.cell_obs == lab)).sum())) for lab in labels[:2]])
        gs.to_csv(out / "SHORT_CELLS_FEASIBLE.csv", index=False, lineterminator="\n")
        print(gs.to_string(index=False))
        geo_note = "geometric feasibility recomputed for the 1-3 day cells (header-only, feasibility v2)"
    if a.all_cells_geometry:
        sys.path.insert(0, str(ROOT / "scripts"))
        import sft_observed_feasibility as F
        allp = j[j.in_rec | j.in_obs]
        allp = allp.head(a.limit) if a.limit else allp
        g = []
        for harp, r in allp.iterrows():
            k0, k1 = F.keys(harp, r.T_REC_p), F.keys(harp, r.T_REC_c)
            a_rec = F.feasibility(k0, k1, float(r.dt_rec_d))[0] if r.in_rec else np.nan
            a_obs = F.feasibility(k0, k1, float(r.dt_obs_d))[0] if r.in_obs else np.nan
            g.append(dict(HARPNUM=harp, cell_rec=r.cell_rec, cell_obs=r.cell_obs, area_rec=a_rec, area_obs=a_obs,
                          ok_rec=bool(r.in_rec and a_rec >= F.AREA_MIN), ok_obs=bool(r.in_obs and a_obs >= F.AREA_MIN)))
        G = pd.DataFrame(g).set_index("HARPNUM")
        G.reset_index().to_csv(out / "GEOMETRY_ALL.csv", index=False, lineterminator="\n")
        ga = pd.DataFrame([dict(cell=lab, pool_T_REC=int((G.cell_rec == lab).sum()), feasible_T_REC=int((G.ok_rec & (G.cell_rec == lab)).sum()),
                                pool_T_OBS=int((G.cell_obs == lab).sum()), feasible_T_OBS=int((G.ok_obs & (G.cell_obs == lab)).sum()))
                           for lab in labels])
        ga.loc[len(ga)] = dict(cell="total", pool_T_REC=int(ga.pool_T_REC.sum()), feasible_T_REC=int(ga.feasible_T_REC.sum()),
                               pool_T_OBS=int(ga.pool_T_OBS.sum()), feasible_T_OBS=int(ga.feasible_T_OBS.sum()))
        ga.to_csv(out / "ALL_CELLS_FEASIBLE.csv", index=False, lineterminator="\n")
        el = j.loc[G.index[G.ok_obs]].copy()
        t_ref = pd.Timestamp("2010-01-01")
        el = pd.DataFrame(dict(HARPNUM=el.index, T_REC_p=el.T_REC_p, T_REC_c=el.T_REC_c, T_OBS_p=el.T_OBS_p, T_OBS_c=el.T_OBS_c,
                               gap_d=el.dt_obs_d, NOAA_NUM=el.NOAA_NUM_p, noaa_absent=el.noaa_absent, family_id=el.family_id_p,
                               usflux_ratio=el.USFLUX_c / el.USFLUX_p, cell=el.cell_obs, area_C_deg2=G.loc[el.index, "area_obs"].to_numpy(),
                               t0_days=(pd.to_datetime(el.T_OBS_p) - t_ref).dt.total_seconds() / DAY,
                               t1_days=(pd.to_datetime(el.T_OBS_c) - t_ref).dt.total_seconds() / DAY,
                               keys_p=el.keys_p, keys_c=el.keys_c))
        el.reset_index(drop=True).sort_values("HARPNUM").to_csv(out / "ELIGIBLE_POOL.csv", index=False, lineterminator="\n")
        km = sorted(set(el.keys_p) | set(el.keys_c))
        dup_paths = {pth for x in dups for pth in x["paths"].split(";")}
        km_rows = [dict(path=pth, sha256=hashlib.sha256((ROOT / pth).read_bytes()).hexdigest(), role="used") for pth in km]
        km_rows += [dict(path=pth, sha256=hashlib.sha256((ROOT / pth).read_bytes()).hexdigest(), role="identical_copy")
                    for pth in sorted(dup_paths - set(km)) if Path(pth).name in {Path(x).name for x in km}]
        pd.DataFrame(km_rows).to_csv(out / "KEYS_MANIFEST.csv", index=False, lineterminator="\n")
        print(ga.to_string(index=False))
        geo_note = "geometric feasibility recomputed for every cell (header-only, feasibility v2); ELIGIBLE_POOL.csv written"
    d = j.dt_diff_s.dropna()
    meta = dict(catalog=str(CATALOG.relative_to(ROOT)), catalog_sha256=hashlib.sha256(CATALOG.read_bytes()).hexdigest(),
                script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), pairs=int(len(j)), missing=len(miss),
                duplicates=len(dups), duplicates_identical=int(sum(x["identical"] for x in dups)),
                discordant=len(disc), dt_obs_minus_dt_rec_s=dict(min=float(d.min()), median=float(d.median()), max=float(d.max())) if len(d) else None,
                note="metadata only (keys.json); no pixel read; " + geo_note)
    (out / "META.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(s.to_string(index=False))
    print(json.dumps({k: meta[k] for k in ("pairs", "missing", "duplicates", "duplicates_identical", "discordant", "dt_obs_minus_dt_rec_s")}))


if __name__ == "__main__":
    main()
