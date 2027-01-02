"""Protocol 3H0 draft § 1.3 / § 1.5: observer velocity keywords (OBS_VR, OBS_VW, OBS_VN, m/s per the JSOC series definition) of
hmi.sharp_cea_720s for every intact slot (status == ok, 3 h and daily) of the final inventory
reviews/MAPPE_3H_20270102/INVENTARIO/INVENTARIO_3H_RECORDS.csv (--limit: smoke test on the selections, no inventory needed).
Metadata only (observatory geometry), no map and no BL quantity. One DRMS query per HARP over its span at @3h; only the intact
slots are kept, one row per (HARPNUM, T_REC). Checks before deduplication (Codex B_R3): QUALITY and the three velocities concordant
among duplicates; QUALITY absent or different from the selection; OBS_VR, OBS_VW, OBS_VN missing or non-finite. obs_vr_usable is
False if OBS_VR is missing, if QUALITY is missing or differs, or if the duplicate is discordant (3H0 § 1.5).
    .venv/bin/python reviews/MAPPE_3H_20270102/fetch_obs_vr.py [--limit N] [--workers 3]"""
import argparse, hashlib, json, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import drms, numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "OBS_VR"
KEYS = "HARPNUM,T_REC,QUALITY,OBS_VR,OBS_VW,OBS_VN"


def query(client, harp, t0, t1):
    for attempt in range(5):
        try:
            return client.query(f"hmi.sharp_cea_720s[{harp}][{t0}-{t1}@3h]", key=KEYS)
        except Exception as exc:  # network / JSOC errors: retry, then give up for this HARP
            err = exc
            time.sleep(30 * (attempt + 1))
    raise RuntimeError(f"HARP {harp}: {err!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    if a.limit:
        s3 = pd.read_csv(ROOT / "reviews/DOWNLOAD_3H_20261228/SELECTION_3H.csv", usecols=["HARPNUM", "T_REC", "QUALITY"])
        sd = pd.read_csv(ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204/DAILY_SELECTION.csv", usecols=["HARPNUM", "T_REC", "QUALITY"])
        sel = pd.concat([s3.assign(src="3h"), sd.assign(src="daily")], ignore_index=True)
    else:
        inv = pd.read_csv(Path(__file__).parent / "INVENTARIO/INVENTARIO_3H_RECORDS.csv")
        sel = inv[inv.status == "ok"][["src", "HARPNUM", "T_REC", "QUALITY_sel"]].rename(columns={"QUALITY_sel": "QUALITY"})
    if sel.duplicated(["HARPNUM", "T_REC"]).any():
        raise SystemExit("selection has duplicate (HARPNUM, T_REC)")
    harps = sorted(sel.HARPNUM.unique())
    if a.limit:
        harps = harps[:: max(1, len(harps) // a.limit)][: a.limit]
        sel = sel[sel.HARPNUM.isin(harps)]
    spans = sel.groupby("HARPNUM").T_REC.agg(["min", "max"])
    client, failed = drms.Client(), []

    def one(h):
        try:
            return query(client, h, spans.at[h, "min"], spans.at[h, "max"])
        except RuntimeError as exc:
            failed.append(str(exc))
            return None

    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as pool:
        parts = [p for p in pool.map(one, harps) if p is not None and len(p)]
    k = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=KEYS.split(","))
    k["HARPNUM"] = k.HARPNUM.astype(int)
    V = ["OBS_VR", "OBS_VW", "OBS_VN"]
    k[V] = k[V].apply(pd.to_numeric, errors="coerce")
    # duplicates: discordant if QUALITY or any velocity differs (checked before dropping them)
    g = k.groupby(["HARPNUM", "T_REC"])[["QUALITY"] + V].nunique(dropna=False)
    disc = set(g[g.gt(1).any(axis=1)].index)
    n_dup = int(k.duplicated(["HARPNUM", "T_REC"]).sum())
    k = k.drop_duplicates(["HARPNUM", "T_REC"])
    m = sel.merge(k.rename(columns={"QUALITY": "QUALITY_jsoc"}), on=["HARPNUM", "T_REC"], how="left")
    flags = [[] for _ in range(len(m))]
    def flag(mask, name):
        for i in np.flatnonzero(np.asarray(mask, dtype=bool)):
            flags[i].append(name)
    for c in V:
        flag(~np.isfinite(m[c].astype(float)), f"{c}_missing")
    flag(m.QUALITY_jsoc.isna(), "quality_absent")
    flag(m.QUALITY_jsoc.notna() & (m.QUALITY_jsoc != m.QUALITY), "quality_mismatch")
    flag([(h, t) in disc for h, t in zip(m.HARPNUM, m.T_REC)], "discordant_duplicate")
    m["flag"] = [";".join(f) for f in flags]
    m["obs_vr_usable"] = [not ({"OBS_VR_missing", "quality_absent", "quality_mismatch", "discordant_duplicate"} & set(f)) for f in flags]
    m = m.sort_values(["HARPNUM", "T_REC"])
    f = OUT / ("OBS_VR_3H_SMOKE.csv" if a.limit else "OBS_VR_3H.csv")
    m.to_csv(f, index=False)
    summ = {"created": time.strftime("%Y-%m-%dT%H:%M:%S"), "wall_s": round(time.time() - t0, 1), "harps": len(harps),
            "slots": len(m), "flag_counts": m.flag.value_counts().to_dict(),
            "obs_vr_usable": int(m.obs_vr_usable.sum()), "duplicate_rows_dropped": n_dup, "discordant_duplicates": len(disc), "failed_harps": failed,
            "units": "m/s (JSOC keyword definition of hmi.sharp_cea_720s)", "file": f.name,
            "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
            "OBS_VR_range_m_s": [float(m.OBS_VR.min()), float(m.OBS_VR.max())]}
    (OUT / (f.stem + "_RIEPILOGO.json")).write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
