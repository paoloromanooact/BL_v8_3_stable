"""Step A of the 3-hourly map work (Gianluca, 2 Jan 2027): inventory and integrity check of the 3 h SHARP maps downloaded
into data/sharp/fits_3h (reviews/DOWNLOAD_3H_20261228) and of the daily 12:00 TAI maps in data/sharp/fits_daily, plus per-HARP
coverage of the combined 3 h grid. It is an acquisition check, not an analysis. Rev. 2 after Codex round A_R1.

Blindness: Br pixels are decoded only to verify the FITS checksums, the 2-D shape and the fraction of finite pixels; no sum,
sign, polarity, tilt, separation or any BL quantity is computed. keys.json is read only for HARPNUM, T_REC, QUALITY; the hourly
metadata only for HARPNUM, T_REC, QUALITY, LON_FWT, USFLUX.

Record status: ok (everything verified), unverified (readable and consistent but CHECKSUM/DATASUM cards absent), bad (any
failed check: keys.json, QUALITY absent or different from the selection, file missing/empty, unreadable, not a non-empty 2-D
image, checksum failed, Br/bitmap shapes differ, SHA-256 different from the daily manifest), missing (no keys.json).
Only "ok" records enter the coverage.

    .venv/bin/python reviews/MAPPE_3H_20270102/inventario_3h.py [--limit N] [--workers 4] [--out DIR]"""
import argparse, glob, hashlib, json, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import download_records as DR  # noqa: E402

HERE = Path(__file__).parent
BASE = {"3h": ROOT / "data/sharp/fits_3h", "daily": ROOT / "data/sharp/fits_daily"}
DAILY_SEL = ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv"
DAILY_MAN = ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204/RUN_20261204/FILES_MANIFEST.csv"
SEL_3H = ROOT / "reviews/DOWNLOAD_3H_20261228/SELECTION_3H.csv"
GOODQ = (0, 0x80)
T0 = pd.Timestamp("2010-01-01")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def image(h):
    """First HDU with image data (Br is a CompImageHDU in extension 1, bitmap is in the primary HDU)."""
    for x in h:
        if x.data is not None:
            return x
    return None


def check(job):
    src, harp, t_rec, q_sel, hashes = job
    base = BASE[src]
    folder, stem = DR.record_dir(base, t_rec), DR.file_stem(harp, t_rec)
    r = {"src": src, "HARPNUM": harp, "T_REC": t_rec, "status": "ok", "detail": "", "keys_QUALITY": np.nan, "ny": -1,
         "nx": -1, "br_finite_frac": np.nan, "bytes": 0, "checksum_cards": 0, "part_files": 0}
    r["part_files"] = len(list(folder.glob(f"{stem}.*.part"))) if folder.exists() else 0
    kp = folder / f"{stem}.keys.json"
    if not kp.exists():
        r.update(status="missing", detail="no keys.json")
        return r
    problems = []
    try:
        k = json.loads(kp.read_text())
        if int(k.get("HARPNUM", -1)) != harp or k.get("T_REC") != t_rec:
            problems.append("keys HARPNUM/T_REC mismatch")
        q = k.get("QUALITY")
        r["keys_QUALITY"] = q if q is not None else np.nan
        if q is None:
            problems.append("keys QUALITY absent")
        elif int(q) != int(q_sel):
            problems.append(f"QUALITY keys {q} != selection {q_sel}")
    except Exception as exc:
        problems.append(f"keys.json unreadable {exc!r}"[:120])
    if hashes is not None:
        for name, want in hashes.items():
            p = folder / f"{stem}.{name}"
            try:
                if p.exists() and sha256(p) != want:
                    problems.append(f"{name} sha256 differs from manifest")
            except OSError as exc:
                problems.append(f"{name} sha256 read error {exc!r}"[:120])
    shapes = {}
    for seg in DR.SEGMENTS:
        p = folder / f"{stem}.{seg}.fits"
        if not p.exists() or p.stat().st_size == 0:
            problems.append(f"{seg} missing or empty")
            continue
        r["bytes"] += p.stat().st_size
        try:
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                with fits.open(p, checksum=True) as h:
                    x = image(h)
                    if x is None:
                        problems.append(f"{seg} no image data")
                        continue
                    r["checksum_cards"] += int("CHECKSUM" in x.header and "DATASUM" in x.header)
                    d = x.data
                    if d.ndim != 2 or d.size == 0:
                        problems.append(f"{seg} not a non-empty 2-D image, shape {d.shape}")
                        continue
                    shapes[seg] = d.shape
                    if seg == "Br":
                        r["br_finite_frac"] = float(np.isfinite(d).mean())
                bad = [str(m.message) for m in w if "checksum" in str(m.message).lower() or "datasum" in str(m.message).lower()]
                if bad:
                    problems.append(f"{seg} checksum failed: {bad[0].strip()[:80]}")
        except Exception as exc:
            problems.append(f"{seg} unreadable {exc!r}"[:120])
    if "Br" in shapes:
        r["ny"], r["nx"] = shapes["Br"]
    if len(shapes) == 2 and shapes["Br"] != shapes["bitmap"]:
        problems.append(f"shape Br {shapes['Br']} != bitmap {shapes['bitmap']}")
    if problems:
        r.update(status="bad", detail="; ".join(problems))
    elif r["checksum_cards"] < 2:
        r.update(status="unverified", detail="CHECKSUM/DATASUM cards absent")
    return r


def hours(t_rec):
    return ((pd.to_datetime(pd.Series(t_rec).str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S") - T0)
            / pd.Timedelta(hours=1)).round().astype(int).values


def series_stats(exp_t, ok_t, pre=""):
    """Coverage of intact slots ok_t (hours) against the expected 3 h slots exp_t of one HARP (both sorted int arrays).
    A gap is the time without an intact slot beyond the nominal 3 h step (0 = contiguous, 3 = one slot missing)."""
    s = {f"{pre}n_expected": len(exp_t), f"{pre}n_intact": len(ok_t)}
    okset = set(ok_t.tolist())
    s[f"{pre}n_pairs_3h"] = sum((t + 3) in okset for t in ok_t)
    s[f"{pre}n_pairs_24h"] = sum((t + 24) in okset for t in ok_t)
    if len(exp_t) == 0:
        return s
    s[f"{pre}n_grid_span"] = int((exp_t[-1] - exp_t[0]) // 3 + 1)
    if len(ok_t) == 0:  # the whole expected span is one gap
        span = float(exp_t[-1] - exp_t[0] + 3)
        s |= {f"{pre}lead_gap_h": span, f"{pre}trail_gap_h": span, f"{pre}max_gap_h": span, f"{pre}n_gaps_gt24h": int(span > 24)}
        return s
    # gaps between consecutive intact slots, with the edges of the expected span counted as gaps (an empty edge = 0 h)
    edges = np.concatenate([[exp_t[0] - 3], ok_t, [exp_t[-1] + 3]])
    g = np.diff(edges) - 3
    s[f"{pre}lead_gap_h"], s[f"{pre}trail_gap_h"] = float(g[0]), float(g[-1])
    s[f"{pre}max_gap_h"] = float(g.max())
    s[f"{pre}n_gaps_gt24h"] = int(np.sum(g > 24))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(HERE / "INVENTARIO"))
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sel = pd.read_csv(SEL_3H)
    daily = pd.read_csv(DAILY_SEL, usecols=["HARPNUM", "T_REC", "QUALITY"])
    man = pd.read_csv(DAILY_MAN).set_index(["HARPNUM", "T_REC"])
    harps = sorted(set(sel.HARPNUM) | set(daily.HARPNUM))
    if a.limit:  # smoke test: a fixed, spread-out subset of HARPs (every k-th), all their records; no randomness
        harps = harps[:: max(1, len(harps) // a.limit)][: a.limit]
        sel, daily = sel[sel.HARPNUM.isin(harps)], daily[daily.HARPNUM.isin(harps)]
    # hourly metadata: expected 3 h slots (|LON| <= 60, USFLUX > 0, as in selection_3h.py) and first flux maximum t_max
    m = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"])
                   for f in sorted(glob.glob(str(ROOT / "data/sharp/metadata/sharp_meta_*.csv")))], ignore_index=True)
    m = m[m.HARPNUM.isin(harps)].drop_duplicates(["HARPNUM", "T_REC"]).sort_values(["HARPNUM", "T_REC"])
    q = m[m.QUALITY.isin(GOODQ) & (m.LON_FWT.abs() <= 60) & (m.USFLUX > 0)]
    tmax = q.loc[q.groupby("HARPNUM").USFLUX.idxmax()].set_index("HARPNUM").T_REC
    hh = m.T_REC.str[11:13].astype(int)
    exp = m[(hh % 3 == 0) & (m.T_REC.str[14:19] == "00:00") & (m.LON_FWT.abs() <= 60) & (m.USFLUX > 0)].copy()
    union = pd.concat([sel[["HARPNUM", "T_REC"]], daily[["HARPNUM", "T_REC"]]])
    k_exp, k_uni = set(zip(exp.HARPNUM, exp.T_REC)), set(zip(union.HARPNUM, union.T_REC))
    # integrity jobs
    jobs = [("3h", int(h), t, int(qq), None) for h, t, qq in zip(sel.HARPNUM, sel.T_REC, sel.QUALITY)]
    for h, t, qq in zip(daily.HARPNUM, daily.T_REC, daily.QUALITY):
        mh = man.loc[(h, t)] if (h, t) in man.index else None
        hashes = None if mh is None else {"Br.fits": mh["Br.fits_sha256"], "bitmap.fits": mh["bitmap.fits_sha256"],
                                          "keys.json": mh["keys.json_sha256"]}
        jobs.append(("daily", int(h), t, int(qq), hashes if hashes is not None else {}))
    with Pool(a.workers) as pool:
        res = pool.map(check, jobs, chunksize=64)
    rec = pd.DataFrame(res)
    rec["QUALITY_sel"] = [j[3] for j in jobs]
    rec["in_daily_manifest"] = [j[0] == "3h" or bool(j[4]) for j in jobs]
    rec.loc[~rec.in_daily_manifest, ["status", "detail"]] = ["bad", "not in daily manifest"]
    rec["hour"] = rec.T_REC.str[11:13].astype(int)
    rec["goodq"] = rec.QUALITY_sel.isin(GOODQ)
    rec["growth"] = rec.T_REC <= rec.HARPNUM.map(tmax).fillna("")
    rec.to_csv(out / "INVENTARIO_3H_RECORDS.csv", index=False)
    # orphans and leftovers: every file under the two trees must be an expected path (full run only)
    orphans, parts = [], []
    if not a.limit:
        want = set()
        for src, h, t, _, _ in jobs:
            f, st = DR.record_dir(BASE[src], t), DR.file_stem(h, t)
            want |= {f / f"{st}.{s}.fits" for s in DR.SEGMENTS} | {f / f"{st}.keys.json"}
        for src in ("3h", "daily"):
            for p in BASE[src].rglob("*"):
                if p.is_file():
                    if p.name.endswith(".part"):
                        parts.append(str(p))
                    elif p not in want:
                        orphans.append(str(p))
    # per-HARP coverage of the combined 3 h grid
    exp["t"] = hours(exp.T_REC)
    exp["growth"] = exp.T_REC <= exp.HARPNUM.map(tmax).fillna("")
    okr = rec[rec.status == "ok"].copy()
    okr["t"] = hours(okr.T_REC) if len(okr) else []
    per = []
    for h in harps:
        e, o = exp[exp.HARPNUM == h], okr[okr.HARPNUM == h]
        row = {"HARPNUM": h, "t_max": tmax.get(h, ""), "n_3h_ok": int((o.src == "3h").sum()), "n_daily_ok": int((o.src == "daily").sum())}
        eg = e[e.QUALITY.isin(GOODQ)]  # goodq columns: expected and intact slots both restricted to QUALITY 0/0x80
        for pre, fe, fo in (("all_", e, o), ("goodq_", eg, o[o.goodq])):
            row |= series_stats(np.sort(fe.t.values), np.sort(fo.t.values), pre)
        row |= series_stats(np.sort(eg.t[eg.growth].values), np.sort(o.t[o.goodq & o.growth].values), "growth_goodq_")
        per.append(row)
    per = pd.DataFrame(per)
    per.to_csv(out / "INVENTARIO_3H_HARP.csv", index=False)
    lab = {True: "QUALITY_0_or_0x80", False: "QUALITY_other"}
    def table(key):  # intact table on the same hours and classes as the selection, explicit zeros
        sel_t = pd.crosstab(rec.hour, key(rec))
        ok_t = pd.crosstab(okr.hour, key(okr)).reindex(index=sel_t.index, columns=sel_t.columns, fill_value=0)
        return pd.concat({"selected": sel_t, "intact": ok_t}, axis=1).fillna(0).astype(int)
    table(lambda d: d.goodq.map(lab)).to_csv(out / "INVENTARIO_3H_ORA_QUALITY.csv")
    table(lambda d: d.QUALITY_sel.map(lambda v: f"0x{int(v):x}")).to_csv(out / "INVENTARIO_3H_ORA_QUALITY_ESATTA.csv")
    yr = rec.assign(year=rec.T_REC.str[:4]).groupby(["src", "year", "status"]).size().unstack(fill_value=0)
    yr.to_csv(out / "INVENTARIO_3H_ANNO.csv")
    med = per.drop(columns=["HARPNUM", "t_max"]).median(numeric_only=True).round(2).to_dict()
    summ = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "limit": a.limit, "workers": a.workers, "wall_s": round(time.time() - t0, 1),
        "status_counts": {s: rec[rec.src == s].status.value_counts().to_dict() for s in ("3h", "daily")},
        "bad_records": rec[rec.status == "bad"][["src", "HARPNUM", "T_REC", "detail"]].to_dict("records")[:300],
        "unverified_records": int((rec.status == "unverified").sum()),
        "missing_records": rec[rec.status == "missing"][["src", "HARPNUM", "T_REC"]].to_dict("records")[:300],
        "part_files_near_records": int(rec.part_files.sum()), "n_part_files_tree": len(parts), "part_files_tree": parts[:300],
        "n_orphans": len(orphans), "orphans": orphans[:300],
        "expected_slots_metadata": len(k_exp), "selection_union": len(k_uni),
        "expected_not_in_selection": len(k_exp - k_uni), "selection_not_expected": len(k_uni - k_exp),
        "bytes_ok": {s: int(rec.bytes[(rec.status == "ok") & (rec.src == s)].sum()) for s in ("3h", "daily")},
        "br_finite_frac": {"min": float(rec.br_finite_frac.min()), "p01": float(rec.br_finite_frac.quantile(0.01)),
                           "median": float(rec.br_finite_frac.median()), "n_lt_1": int((rec.br_finite_frac < 1).sum())},
        "harps": len(harps), "harps_zero_intact_goodq": int((per.goodq_n_intact == 0).sum()),
        "harps_with_growth_expected": int((per.growth_goodq_n_expected > 0).sum()),
        "totals": {c: int(per[c].sum()) for c in per.columns if c.endswith(("n_expected", "n_intact", "n_pairs_3h", "n_pairs_24h"))},
        "per_harp_median": med,
    }
    (out / "INVENTARIO_3H_RIEPILOGO.json").write_text(json.dumps(summ, indent=1, default=str))
    print(json.dumps({k: summ[k] for k in ("wall_s", "status_counts", "unverified_records", "n_orphans", "n_part_files_tree",
                                           "expected_not_in_selection", "selection_not_expected", "harps",
                                           "harps_zero_intact_goodq", "totals")}, default=str))


if __name__ == "__main__":
    main()
