"""L0-A1: cadence diagnostic of programme L (docs/PROTOCOL_LOCAL_DQ_L0A1.md). R = (maximum directional 48-h slope over the
admissible windows starting at 12:00 TAI) / (maximum over all admissible windows), per HARP, branch and variable (USFLUX,
AREA_ACR), with windows that skip the hours flagged in QUALITY (06 and 18 TAI). Hourly metadata only; no BL quantity is read.
Imports scripts/local_dq_l0.py (frozen L0 code) for the reader, the metadata handling, t_max and the hemisphere.
    .venv/bin/python scripts/local_dq_l0a1.py --selftest
    .venv/bin/python scripts/local_dq_l0a1.py --run --out results/LOCAL_DQ_L0A1"""
import argparse
import glob
import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import local_dq_l0 as L0  # noqa: E402

ROOT = L0.ROOT
PROTOCOL = ROOT / "docs/PROTOCOL_LOCAL_DQ_L0A1.md"
RECEIPT = ROOT / "docs/PROTOCOL_LOCAL_DQ_L0A1_FREEZE.json"
WIN = 48                      # hours (section 3)
M_PRIMARY, M_SENS = 44, (40, 46)
MIN_WINDOWS = 12              # section 4
LON_DISK = 50.0
VARS = ("USFLUX", "AREA_ACR")
QUANT = (0.10, 0.25, 0.50, 0.75, 0.90)


def hourly_grid(g):
    """Hour-indexed arrays for one HARP: present, LON, QUALITY and the variables (NaN where no record)."""
    t = np.rint(g.t_h.to_numpy()).astype(np.int64)
    t0, n = t.min(), t.max() - t.min() + 1
    present = np.zeros(n, bool)
    present[t - t0] = True
    arr = {c: np.full(n, np.nan) for c in ("LON_FWT", "QUALITY", "USFLUX") + VARS}
    for c in arr:
        arr[c][t - t0] = g[c].to_numpy(float)
    return t0, n, present, arr


def harp_rows(g, tmax_h, M):
    """Sections 3-5 for one HARP: one row per branch and variable."""
    t0, n, present, a = hourly_grid(g)
    lon = a["LON_FWT"]
    off = present & np.isfinite(lon) & (np.abs(lon) > LON_DISK)          # any record beyond 50 deg vetoes the window
    base_ok = np.isin(a["QUALITY"], L0.QUAL_OK) & (a["USFLUX"] > 0) & np.isfinite(lon) & (np.abs(lon) <= LON_DISK)
    s = np.arange(max(n - WIN, 0))
    cs_off = np.concatenate([[0], np.cumsum(off)])
    no_off = (cs_off[s + WIN + 1] - cs_off[s]) == 0
    hours = np.arange(t0, t0 + n)
    tm = int(np.rint(tmax_h)) - t0
    rows = []
    for var in VARS:
        x = a[var]
        ok = base_ok & np.isfinite(x)
        cs = np.concatenate([[0], np.cumsum(ok)])
        nvalid = cs[s + WIN + 1] - cs[s]
        adm = ok[s] & ok[s + WIN] & no_off & (nvalid >= M)
        for br, sgn in (("growth", 1.0), ("decay", -1.0)):
            inb = (s + WIN < tm) if br == "growth" else (s > tm)
            w = s[adm & inb]
            rec = dict(branch=br, variable=var, n_windows=int(len(w)), n_windows_12=0, R_num=np.nan, R_den=np.nan, R=np.nan,
                       den_start=None, rel_slope_pct_day=np.nan)
            if len(w):
                slope = sgn * (x[w + WIN] - x[w]) / WIN
                at12 = (hours[w] % 24) == 12
                k = int(np.argmax(slope))                              # earliest start among ties (argmax returns the first)
                rec.update(n_windows_12=int(at12.sum()), R_den=float(slope[k]), den_start=int(hours[w[k]]),
                           R_num=float(slope[at12].max()) if at12.any() else np.nan)
                if x[w[k]] > 0:
                    rec["rel_slope_pct_day"] = float(100.0 * 24.0 * slope[k] / x[w[k]])
            if rec["n_windows"] < MIN_WINDOWS:
                rec["R_status"] = "poche_finestre"
            elif rec["n_windows_12"] == 0:
                rec["R_status"] = "nessuna_12TAI"
            elif not rec["R_den"] > 0:
                rec["R_status"] = "den_non_positivo"
            else:
                rec.update(R=rec["R_num"] / rec["R_den"], R_status="ok")
            rows.append(rec)
    return rows


def compute(meta, H, M):
    rows = []
    groups = dict(tuple(meta.groupby("HARPNUM")))
    for hp in H.index:
        base = dict(HARPNUM=int(hp), hemisphere=H.hemisphere.get(hp), tmax_edge=bool(H.tmax_edge.get(hp, False)))
        g, tm = groups.get(hp), H.tmax_h.get(hp, np.nan)
        if g is None or not np.isfinite(tm):
            why = "no_metadata" if g is None else "no_tmax"
            rows += [dict(base, branch=b, variable=v, R=np.nan, R_status=why) for b in ("growth", "decay") for v in VARS]
            continue
        rows += [dict(base, **r) for r in harp_rows(g, tm, M)]
    return pd.DataFrame(rows)


def summarise(C):
    out = {}
    for sub, dd in (("all_harps", C), ("excluding_tmax_edge", C[~C.tmax_edge])):
        for hemi in ("all", "N", "S"):
            dh = dd if hemi == "all" else dd[dd.hemisphere == hemi]
            for (br, var), g in dh.groupby(["branch", "variable"]):
                ok = g[g.R_status == "ok"]
                rel = ok.rel_slope_pct_day.dropna()
                out[f"{sub}/{hemi}/{br}/{var}"] = dict(
                    n_available=int(len(ok)), excluded_by_reason=g[g.R_status != "ok"].R_status.value_counts().to_dict(),
                    R_median=float(ok.R.median()) if len(ok) else None,
                    R_quantiles={str(q): float(ok.R.quantile(q)) for q in QUANT} if len(ok) else None,
                    n_R_negative=int((ok.R < 0).sum()), n_R_below_0_5=int((ok.R < 0.5).sum()),
                    rel_slope_pct_day_quantiles={str(q): float(rel.quantile(q)) for q in QUANT} if len(rel) else None)
    return out


def freeze_problems():
    if not PROTOCOL.exists() or not RECEIPT.exists():
        return ["frozen protocol or receipt missing"]
    fz = json.loads(RECEIPT.read_text())
    return [] if fz.get("sha256") == L0.sha(PROTOCOL) else ["protocol SHA-256 differs from the receipt"]


def run(out):
    t_start, code_sha = time.time(), L0.sha(__file__)
    gate = freeze_problems()
    if gate:
        raise SystemExit("freeze gate: " + "; ".join(gate))
    out = Path(out)
    if (out / "RESULT.json").exists():
        raise SystemExit(f"{out}/RESULT.json exists: refusing to overwrite")
    out.mkdir(parents=True, exist_ok=True)
    acc = L0.Access()
    sel = acc.read_csv(L0.SEL, "selection", ("HARPNUM", "LAT_FWT"))
    meta = pd.concat([acc.read_csv(f, "metadata", ("HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX", "AREA_ACR"))
                      for f in sorted(glob.glob(L0.META_GLOB))], ignore_index=True)
    harps = sorted(sel.HARPNUM.unique())
    meta, n_dup, conflicts = L0.dedup_metadata(meta[meta.HARPNUM.isin(harps)])
    if len(conflicts):
        raise SystemExit("non-identical duplicate metadata rows among the selected HARPs: stopped")
    meta = meta.copy()
    meta["t_h"] = L0.t_hours(meta.T_REC)
    tmax, edge = L0.flux_max(meta)
    H = pd.DataFrame(index=pd.Index(harps, name="HARPNUM"))
    H["hemisphere"] = L0.hemisphere(sel.groupby("HARPNUM").LAT_FWT.agg(list)).reindex(H.index)
    H["tmax_h"] = tmax.reindex(H.index)
    H["tmax_edge"] = edge.reindex(H.index).fillna(False).astype(bool)
    C = compute(meta, H, M_PRIMARY)
    C.to_csv(out / "R_BY_HARP.csv", index=False)
    sens = {f"M={m}": summarise(compute(meta, H, m)) for m in M_SENS}
    L0.write_json(out / "ACCESS.json", dict(rule="hourly metadata and selection only; no BL quantity", tables=acc.tables))
    L0.write_json(out / "RESULT.json", dict(
        step="L0-A1", protocol=L0.rel(PROTOCOL), protocol_sha256=L0.sha(PROTOCOL), receipt_sha256=L0.sha(RECEIPT),
        code=dict(path=L0.rel(Path(__file__)), sha256_at_start=code_sha, sha256_at_end=L0.sha(__file__),
                  l0_module_sha256=L0.sha(L0.__file__)),
        M=M_PRIMARY, min_windows=MIN_WINDOWS, n_harps=len(harps), metadata_identical_duplicates_dropped=int(n_dup),
        D_L1_formal="no (unchanged, L0)", summary=summarise(C), sensitivity=sens, runtime_s=time.time() - t_start))
    print(f"L0-A1 written to {out} in {time.time() - t_start:.0f} s")


def selftest():
    ok_all = True

    def check(name, cond):
        nonlocal ok_all
        ok_all &= bool(cond)
        print(f"  [{'PASS' if cond else 'FAIL'}] {name}")

    def series(nh=24 * 8, tmax_h=24 * 5 + 6, flag=(6, 18), lon_off=None, extra_missing=()):
        h = np.arange(nh)
        x = 1e21 * (1 + h / 24.0)                              # rising, linear
        x[(h >= 24 * 3 + 14) & (h <= 24 * 3 + 20)] += 0.6e21   # short bump missed by the 12-TAI windows
        q = np.where(np.isin(h % 24, flag), 0x10400, 0)
        lon = -40 + 0.4 * h
        if lon_off is not None:
            lon[lon_off] = 55.0
        g = pd.DataFrame(dict(t_h=h.astype(float), USFLUX=x, AREA_ACR=x / 1e19, QUALITY=q, LON_FWT=lon))
        g = g.drop(index=list(extra_missing))
        return g, float(tmax_h)

    g, tm = series(tmax_h=24 * 7.5)
    r = {(x["branch"], x["variable"]): x for x in harp_rows(g, tm, 44)}
    gu = r[("growth", "USFLUX")]
    check("flagged 06/18 hours skipped: windows admitted with M = 44", gu["n_windows"] > 0)
    check("bump missed by 12 TAI windows -> 0 < R < 1", gu["R_status"] == "ok" and 0 < gu["R"] < 1)
    check("rel. slope reported in %/day", np.isfinite(gu["rel_slope_pct_day"]) and gu["rel_slope_pct_day"] > 0)
    r46 = {(x["branch"], x["variable"]): x for x in harp_rows(g, tm, 46)}
    check("M = 46 rejects windows with four flagged hours", r46[("growth", "USFLUX")]["n_windows"] == 0)
    g2, _ = series(tmax_h=24 * 7.5, extra_missing=range(30, 36))
    w_full = gu["n_windows"]
    w_miss = harp_rows(g2, tm, 44)[0]["n_windows"]
    check("windows with 3+ extra missing hours rejected", w_miss < w_full)
    g3, _ = series(tmax_h=24 * 7.5, lon_off=[40])
    check("a record beyond 50 deg vetoes the windows containing it", harp_rows(g3, tm, 44)[0]["n_windows"] < w_full)
    g4, tm4 = series(tmax_h=24 * 4)
    rows4 = {(x["branch"], x["variable"]): x for x in harp_rows(g4, tm4, 44)}
    s_ok = all(rows4[("growth", "USFLUX")]["den_start"] is None or rows4[("growth", "USFLUX")]["den_start"] + WIN < tm4
               for _ in [0])
    check("growth windows end before t_max (strict branch)", s_ok)
    check("fewer than 12 windows -> poche_finestre", harp_rows(*series(nh=24 * 3 + 2, tmax_h=24 * 2 + 10), 44)[0]["R_status"]
          in ("poche_finestre",))
    h = np.arange(24 * 6)
    gflat = pd.DataFrame(dict(t_h=h.astype(float), USFLUX=np.full(len(h), 1e21), AREA_ACR=np.full(len(h), 10.0),
                              QUALITY=0, LON_FWT=np.zeros(len(h))))
    check("flat series -> den_non_positivo", harp_rows(gflat, 1e9, 44)[0]["R_status"] == "den_non_positivo")
    print("selftest:", "ALL PASS" if ok_all else "FAILURES")
    return ok_all


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "results/LOCAL_DQ_L0A1"))
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.run:
        run(a.out)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
