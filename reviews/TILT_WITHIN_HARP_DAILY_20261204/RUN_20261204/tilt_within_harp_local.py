"""Tilt and flux within the same HMI region (filone 1), protocol docs/PROTOCOL_TILT_WITHIN_HARP_DRAFT.md (not frozen).
Revised after Codex's review of 4 Dec (reviews/TILT_WITHIN_HARP_DAILY_20261204/RISPOSTA_REVISIONE_CODEX_1.txt).

Questions (same epoch table, same run):
  1. C_w: tilt change per decade of flux WITHIN a region (HARP fixed effects), contrast at 16 deg;
  2. timing: within-region slope before and after the region's observed USFLUX maximum (C_pre, C_post, C_timing =
     C_post - C_pre); the log-flux is centred within HARP BEFORE forming the phase interactions, then everything is
     centred within HARP; epochs at the maximum count as pre (ties), HARPs without a maximum are left out of the timing
     model only;
  plus C_b, the between-region slope on HARP means (equal weight, same sample and same resamples) and C_w - C_b.
Response gamma = sign(lat) * asin(sintilt) in degrees (P2 convention, run_p2); l = log10 of the P1 flux of the epoch;
s_h = sin|lat| of the HARP (mean over its epochs). Disk: LON and LON^2 centred within HARP (sensitivity: LON and mu).
Uncertainty: pairs bootstrap over 45 clusters (hemisphere x 10-CR block of the family's first primary record; whole
families), both equations on the same draws, duplicated clusters relabelled; main interval and test aligned: symmetric
pivot |C* - C|; percentile interval and a restricted studentised wild cluster bootstrap (C_w only) as comparisons.
Degenerate fits (rank deficient) give NaN; a quantity with more than 1 % NaN draws is "non_valido".
Run order (§4): --manifest (files, before the freeze) -> freeze receipt (user go) -> --measure (reads tilts, gated)
-> --run: noise parameters on the held-out 10 % of families -> calibration of every contrast with a verdict -> estimates.

    .venv/bin/python scripts/tilt_within_harp.py --selftest
    .venv/bin/python scripts/tilt_within_harp.py --manifest
    .venv/bin/python scripts/tilt_within_harp.py --measure --workers 3
    .venv/bin/python scripts/tilt_within_harp.py --run --workers 3
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/gianluca/BL_v8_3_stable")
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import bq_design as W  # noqa: E402

DIR = ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204"
SEL = DIR / "DAILY_SELECTION.csv"
LOCAL = Path(__file__).resolve().parent
FILES_MANIFEST = LOCAL / "FILES_MANIFEST.csv"
FITS_D = ROOT / "data/sharp/fits_daily"
PROTOCOL = LOCAL / "PROTOCOLLO.md"
FREEZE = LOCAL / "RICEVUTA.json"
OUTD = LOCAL / "risultati"
EPOCHS = OUTD / "EPOCHS.csv"
DEPS = ("python/sharpbl/measure.py", "python/sharpbl/geometry.py", "python/sharpbl/cycle.py", "python/sharpbl/cycle_boundary.py",
        "python/sharpbl/download_records.py", "python/sharpbl/bq_design.py", "python/sharpbl/run_p2.py",
        "results/P1/P1_SBL_CATALOG_BY_HARP.csv", "results/P1/CYCLE_BOUNDARY_FITS.csv", "ancillary/SILSO_HEMI/SN_m_hem_V2.0.csv")
MAIN_WIN, SENS_WIN = 40.0, (30.0, 50.0)
BLOCK = 10
HOLDOUT_FRAC = 0.10
SEED_HOLD, SEED_CAL = 36_750_000, 36_751_000   # zone 36_750_000-36_769_999: holdout; calibration + 1000 gen + rep; estimates + 15_000 + i; wild + 14_000
B_BOOT, B_CAL, B_WCR, N_CAL, REJ_MAX, NAN_MAX = 999, 399, 999, 200, 16, 0.01
SIN16 = math.sin(math.radians(16.0))
V84 = ["phi_mx", "lat_mean_deg", "sintilt", "tilt_deg", "valid_bl", "npos", "nneg", "d_cm", "hale_sign", "cycle"]
KEYS = ("C_w", "C_pre", "C_post", "C_timing", "C_timing_same", "C_b", "C_w_minus_C_b")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def metadata_sha():
    return hashlib.sha256("".join(f"{Path(f).name}:{sha(f)}\n" for f in sorted(glob.glob(str(ROOT / "data/sharp/metadata/sharp_meta_*.csv"))))
                          .encode()).hexdigest()


# ---------------------------------------------------------------- metadata (no tilt)

def harp_table():
    """BQ sample S: one row per HARP with family, cycle, hemisphere, primary-record CR, activity and cluster."""
    d = W.design_frame()
    h = d[["HARPNUM", "family_id", "cyc", "hemisphere", "CR", "A_monthly"]].drop_duplicates("HARPNUM").set_index("HARPNUM")
    first = h.groupby("family_id").CR.transform("min")
    h["cluster"] = np.where(h.hemisphere == "S", 10_000, 0) + (first - int(d.CR.min())) // BLOCK
    return h


def holdout_families(h, frac=HOLDOUT_FRAC, seed=SEED_HOLD):
    fams = np.array(sorted(h.family_id.unique()))
    perm = np.random.default_rng(seed).permutation(len(fams))
    return set(fams[perm[: int(round(frac * len(fams)))]])


def flux_max_time(harps):
    """T_REC of the maximum USFLUX within |LON_FWT| <= 60, QUALITY 0/0x80 (hourly metadata); first one if tied."""
    m = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"])
                   for f in sorted(glob.glob(str(ROOT / "data/sharp/metadata/sharp_meta_*.csv")))], ignore_index=True)
    m = m[m.HARPNUM.isin(harps) & m.QUALITY.isin([0, 0x80]) & (m.LON_FWT.abs() <= 60) & (m.USFLUX > 0)]
    m = m.sort_values(["HARPNUM", "T_REC"])
    return m.loc[m.groupby("HARPNUM").USFLUX.idxmax()].set_index("HARPNUM").T_REC


def t_days(t_rec):
    s = pd.Series(t_rec, dtype=object)
    out = np.full(len(s), np.nan)
    ok = s.notna().to_numpy()
    out[ok] = pd.to_datetime(s[ok].str.replace("_TAI", ""), format="%Y.%m.%d_%H:%M:%S").astype("int64").to_numpy() / 8.64e13
    return out


def phase(t_rec, tmax_rec):
    """A = 1 after the maximum, 0 at or before it (ties count as pre), NaN without a maximum."""
    t, tm = t_days(t_rec), t_days(tmax_rec)
    return np.where(np.isfinite(tm), (t > tm).astype(float), np.nan)


# ---------------------------------------------------------------- files manifest, gate and measurement

def complete3(harp, t_rec):
    from sharpbl.download_records import file_stem, record_dir
    folder, stem = record_dir(FITS_D, t_rec), file_stem(int(harp), t_rec)
    return all((folder / f"{stem}.{x}").exists() for x in ("Br.fits", "bitmap.fits", "keys.json"))


def build_files_manifest():
    """SHA-256 of Br, bitmap and keys.json of every selected record with all three files (before the freeze)."""
    from sharpbl.download_records import file_stem, record_dir
    sel = pd.read_csv(SEL)
    rows = []
    for hp, t in zip(sel.HARPNUM, sel.T_REC):
        folder, stem = record_dir(FITS_D, t), file_stem(int(hp), t)
        if complete3(hp, t):
            rows.append(dict(HARPNUM=int(hp), T_REC=t, **{f"{x}_sha256": sha(folder / f"{stem}.{x}") for x in ("Br.fits", "bitmap.fits", "keys.json")}))
    pd.DataFrame(rows).to_csv(FILES_MANIFEST, index=False)
    print(f"files manifest: {len(rows)} of {len(sel)} selected records complete")


def gate(protocol=PROTOCOL, freeze=FREEZE):
    """Receipt fields: protocol text, this script, selection, files manifest, measurement and input dependencies, hourly
    metadata, user go (non-empty text), seeds registered."""
    if not (Path(protocol).exists() and Path(freeze).exists()):
        return ["protocol not frozen"]
    fz = json.loads(Path(freeze).read_text())
    probs = []
    checks = dict(sha256=sha(protocol), code_sha256=sha(__file__), selection_sha256=sha(SEL),
                  files_manifest_sha256=sha(FILES_MANIFEST) if FILES_MANIFEST.exists() else None, metadata_sha256=metadata_sha(),
                  deps_sha256={p: sha(ROOT / p) for p in DEPS})
    for k, v in checks.items():
        if v is None or fz.get(k) != v:
            probs.append(f"receipt field {k} missing or different")
    if not (isinstance(fz.get("user_go"), str) and fz["user_go"].strip()):
        probs.append("user go missing")
    if not (isinstance(fz.get("seeds"), str) and str(SEED_HOLD) in fz["seeds"].replace("_", "") and str(SEED_CAL) in fz["seeds"].replace("_", "")):
        probs.append("seeds not declared in the receipt")
    return probs


def write_receipt(user_go, freeze_commit, not_blind, checker):
    """Freeze receipt with exactly the fields the gate checks (written after the freeze commit of the protocol text)."""
    if not (PROTOCOL.exists() and FILES_MANIFEST.exists()):
        raise SystemExit("final protocol text and files manifest are needed first")
    rec = dict(sha256=sha(PROTOCOL), code_sha256=sha(__file__), selection_sha256=sha(SEL), files_manifest_sha256=sha(FILES_MANIFEST),
               metadata_sha256=metadata_sha(), deps_sha256={p: sha(ROOT / p) for p in DEPS}, user_go=user_go, freeze_commit=freeze_commit,
               seeds="holdout 36_750_000; calibration 36_751_000 + 1000*generator + rep; estimates 36_766_000 + i; wild 36_765_000",
               not_blind=not_blind, last_technical_check=checker)
    FREEZE.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print(f"receipt written: {FREEZE}; gate problems now: {gate()}")


_B = {}


def _measure_one(args):
    from sharpbl import geometry as geo, measure
    from sharpbl.download_records import file_stem, record_dir
    harp, t_rec, sb, sm, sk = args
    folder, stem = record_dir(FITS_D, t_rec), file_stem(int(harp), t_rec)
    files = {f"{stem}.Br.fits": sb, f"{stem}.bitmap.fits": sm, f"{stem}.keys.json": sk}   # keys.json enters the header
    bad = [n for n, s in files.items() if not (folder / n).exists() or sha(folder / n) != s]
    if bad:
        return dict(HARPNUM=int(harp), T_REC=t_rec, status="file_changed_or_missing")
    try:
        br, h = geo.read_sharp(folder / f"{stem}.Br.fits")
        bm, _ = geo.read_sharp(folder / f"{stem}.bitmap.fits")
        v = measure.measure_v84(br, bm, h, boundary=_B["b"])
        return dict(HARPNUM=int(harp), T_REC=t_rec, status="ok", CRLT_OBS=h.get("CRLT_OBS"), **{c: v[c] for c in V84})
    except Exception as exc:                                  # recorded, never silent
        return dict(HARPNUM=int(harp), T_REC=t_rec, status=f"error:{type(exc).__name__}")


def _init_measure():
    from sharpbl.cycle_boundary import load_boundary
    _B["b"] = load_boundary()


def measure_todo(manifest):
    return [(int(r.HARPNUM), r.T_REC, r["Br.fits_sha256"], r["bitmap.fits_sha256"], r["keys.json_sha256"]) for _, r in manifest.iterrows()]


def measure_all(workers):
    probs = gate()
    if probs:
        raise SystemExit("gate: " + "; ".join(probs))
    from concurrent.futures import ProcessPoolExecutor
    todo = measure_todo(pd.read_csv(FILES_MANIFEST))
    if not todo:
        raise SystemExit("no record to measure in the files manifest")
    with ProcessPoolExecutor(workers, initializer=_init_measure) as ex:
        rows = list(ex.map(_measure_one, todo, chunksize=20))
    changed = [r for r in rows if r["status"] == "file_changed_or_missing"]
    if changed:
        raise SystemExit(f"measurement stopped: {len(changed)} files of the receipt missing or changed (nothing written)")
    if not any(r["status"] == "ok" for r in rows):
        raise SystemExit("measurement stopped: no record measured successfully (nothing written)")
    sel = pd.read_csv(SEL)
    E = sel.merge(pd.DataFrame(rows), on=["HARPNUM", "T_REC"], how="left")
    E["status"] = E["status"].fillna("missing_file")
    OUTD.mkdir(parents=True, exist_ok=True)
    E.to_csv(EPOCHS, index=False)
    (OUTD / "EPOCHS_META.json").write_text(json.dumps(dict(receipt_sha256=sha(FREEZE), epochs_sha256=sha(EPOCHS),
                                                           status=E.status.value_counts().to_dict()), indent=1) + "\n")
    print(f"measured {len(todo)} of {len(sel)}; status {E.status.value_counts().to_dict()}")


# ---------------------------------------------------------------- sample and estimators

def sample(E, h, tmax, window=MAIN_WIN, families=None, flux="P1"):
    """Epoch filters (P2 rules per epoch: valid_bl = 1, npos and nneg >= 20), |LON| <= window, HARP in S, >= 2 epochs."""
    e = E[(E.status == "ok") & (E.valid_bl == 1) & (E.npos >= 20) & (E.nneg >= 20) & (E.LON_FWT.abs() <= window)
          & E.HARPNUM.isin(h.index)].copy()
    if families is not None:
        e = e[h.loc[e.HARPNUM, "family_id"].isin(families).to_numpy()]
    e = e[e.groupby("HARPNUM").HARPNUM.transform("size") >= 2].copy()
    e["y"] = np.sign(e.lat_mean_deg) * np.degrees(np.arcsin(np.clip(e.sintilt, -1, 1)))
    e["ell"] = np.log10(e.phi_mx if flux == "P1" else e.USFLUX)
    e["s"] = np.sin(np.radians(e.groupby("HARPNUM").lat_mean_deg.transform(lambda x: x.abs().mean())))
    e["T_MAX"] = tmax.reindex(e.HARPNUM).to_numpy()
    e["A"] = phase(e.T_REC.to_numpy(), e["T_MAX"].to_numpy())
    b0 = np.radians(pd.to_numeric(e["CRLT_OBS"], errors="coerce")) if "CRLT_OBS" in e else np.nan   # observer B0 from keys
    lat, lon = np.radians(e.LAT_FWT), np.radians(e.LON_FWT)
    e["mu"] = np.sin(b0) * np.sin(lat) + np.cos(b0) * np.cos(lat) * np.cos(lon)
    for c in ("family_id", "cluster", "cyc", "hemisphere", "A_monthly"):
        e[c] = h.loc[e.HARPNUM, c].to_numpy()
    return e.reset_index(drop=True)


def _demean(g, *cols):
    _, gi = np.unique(g, return_inverse=True)
    n = np.bincount(gi)
    return [c - (np.bincount(gi, c) / n)[gi] for c in cols]


def _ls(X, y):
    if np.linalg.matrix_rank(X) < X.shape[1]:
        return None
    return np.linalg.lstsq(X, y, rcond=None)[0]


def within(e, hid=None, disk="lon2"):
    """C_w (W1) and the phase split (W2) with HARP fixed effects (demeaning)."""
    if len(e) < 6 or e.HARPNUM.nunique() < 3:
        return dict(C_w=np.nan, C_pre=np.nan, C_post=np.nan, C_timing=np.nan, C_timing_same=np.nan, lev_pre=0.0, lev_post=0.0,
                    rank_phase=0, n_same_harps=0, rank_phase_same=0)
    g = e.HARPNUM.to_numpy() if hid is None else np.asarray(hid)
    y, s, ell, lon, A = (e[c].to_numpy(float) for c in ("y", "s", "ell", "LON_FWT", "A"))
    d2 = lon ** 2 if disk == "lon2" else e["mu"].to_numpy(float)
    if not np.isfinite(d2).all():                                    # e.g. mu without CRLT_OBS: this analysis only is NaN
        return dict(C_w=np.nan, C_pre=np.nan, C_post=np.nan, C_timing=np.nan, C_timing_same=np.nan, lev_pre=0.0, lev_post=0.0,
                    rank_phase=0, n_same_harps=0, rank_phase_same=0)
    x = s * _demean(g, ell)[0]                                       # log-flux centred within HARP first
    yc, xc, lc, dc = _demean(g, y, x, lon, d2)
    b1 = _ls(np.column_stack([xc, lc, dc]), yc)
    out = dict(C_w=b1[0] * SIN16 if b1 is not None else np.nan)
    out.update(_phase_slopes(g, y, x, lon, d2, A))
    _, gi = np.unique(g, return_inverse=True)                       # same regions: >= 2 epochs on each side of the maximum
    n_pre = np.bincount(gi, weights=(A == 0).astype(float))
    n_post = np.bincount(gi, weights=(A == 1).astype(float))
    both = ((n_pre >= 2) & (n_post >= 2))[gi]
    ps = _phase_slopes(g[both], y[both], x[both], lon[both], d2[both], A[both])
    out.update(C_timing_same=ps["C_timing"], n_same_harps=int(len(np.unique(g[both]))), rank_phase_same=ps["rank_phase"])
    return out


def _phase_slopes(g, y, x, lon, d2, A):
    """Pre and post slopes with HARP x phase fixed effects (Codex review: a level change of the tilt between the phases,
    different in every region, must not enter the slopes); x = s * l centred within HARP; disk centred within HARP x phase.
    Epochs without a maximum are left out."""
    out = dict(C_pre=np.nan, C_post=np.nan, C_timing=np.nan, lev_pre=0.0, lev_post=0.0, rank_phase=0)
    m = np.isfinite(A)
    if m.sum() < 6:
        return out
    gp = g[m] * 2 + A[m].astype(int) if np.issubdtype(np.asarray(g).dtype, np.integer) else np.char.add(g[m].astype(str), A[m].astype(int).astype(str))
    Am = A[m]
    yb, xb, xa, lb, db = _demean(gp, y[m], x[m] * (1 - Am), x[m] * Am, lon[m], d2[m])
    X2 = np.column_stack([xb, xa, lb, db])
    out.update(lev_pre=float((xb ** 2).sum()), lev_post=float((xa ** 2).sum()), rank_phase=int(np.linalg.matrix_rank(X2)))
    b2 = _ls(X2, yb)
    if b2 is not None:
        out.update(C_pre=b2[0] * SIN16, C_post=b2[1] * SIN16, C_timing=(b2[1] - b2[0]) * SIN16)
    return out


def between(e, hid=None):
    """C_b on HARP means, equal weight per HARP: Joy slope per cycle x hemisphere cell, s*lbar, activity*s, mean |LON|."""
    if len(e) == 0:
        return dict(C_b=np.nan)
    g = e.HARPNUM.to_numpy() if hid is None else np.asarray(hid)
    df = pd.DataFrame(dict(g=g, y=e.y.to_numpy(), ell=e.ell.to_numpy(), s=e.s.to_numpy(), lon=e.LON_FWT.abs().to_numpy(),
                           a=e.A_monthly.to_numpy() - 1.0, cell=2 * (e.cyc.to_numpy() == 25) + (e.hemisphere.to_numpy() == "S"))).groupby("g").mean()
    cell = df.cell.round().astype(int).to_numpy()
    X = np.column_stack([np.eye(4)[cell] * df.s.to_numpy()[:, None], df.s * df.ell, df.a * df.s, df.lon, np.ones(len(df))])
    b = _ls(X, df.y.to_numpy()) if len(df) > X.shape[1] else None
    return dict(C_b=b[4] * SIN16 if b is not None else np.nan)


def estimate(e, hid=None, disk="lon2"):
    out = within(e, hid, disk)
    out.update(between(e, hid))
    out["C_w_minus_C_b"] = out["C_w"] - out["C_b"]
    return out


def _bootstrap_by_rows(e, seed, B=B_BOOT, disk="lon2"):
    """Pairs bootstrap over clusters (both equations on the same draws); duplicated clusters get new HARP labels."""
    if len(e) == 0:
        return np.full((B, len(KEYS)), np.nan)
    cl = e.cluster.to_numpy()
    ucl = np.unique(cl)
    idx_by = {c: np.flatnonzero(cl == c) for c in ucl}
    rng = np.random.default_rng(np.random.SeedSequence((seed, 2)))
    out = np.empty((B, len(KEYS)))
    hp = e.HARPNUM.to_numpy()
    for b in range(B):
        pick = rng.choice(ucl, size=len(ucl), replace=True)
        rows = np.concatenate([idx_by[c] for c in pick])
        copy = np.concatenate([np.full(len(idx_by[c]), j) for j, c in enumerate(pick)])
        est = estimate(e.iloc[rows], hid=hp[rows] * 1000 + copy, disk=disk)
        out[b] = [est[k] for k in KEYS]
    return out


class ClusterFit:
    def __init__(self, x, y, labels, size):
        self.p = x.shape[1]
        self.counts = np.bincount(labels, minlength=size)
        self.r = np.zeros((size, self.p + 1, self.p + 1))
        for i in np.flatnonzero(self.counts):
            mask = labels == i
            r = np.linalg.qr(np.column_stack((x[mask], y[mask])), mode="r")
            self.r[i, :len(r)] = r

    def solve(self, weights, minimum=0):
        n = int(weights @ self.counts)
        if n < max(minimum, self.p):
            return np.full(self.p, np.nan)
        chosen = weights > 0
        reduced = (self.r[chosen] * np.sqrt(weights[chosen, None, None])).reshape(-1, self.p + 1)
        x, y = reduced[:, :-1], reduced[:, -1]
        rcond = np.finfo(float).eps * max(n, self.p)
        b, _, rank, _ = np.linalg.lstsq(x, y, rcond=rcond)
        return b if rank == self.p else np.full(self.p, np.nan)


def phase_design(g, x, y, lon, disk2, a, cluster, n):
    keep = np.isfinite(a)
    label = 2 * g[keep] + a[keep].astype(int)
    xb = x[keep]
    ab = a[keep]
    y0, x0, x1, lon0, disk0 = _demean(
        label, y[keep], xb * (1 - ab), xb * ab, lon[keep], disk2[keep]
    )
    return ClusterFit(np.column_stack((x0, x1, lon0, disk0)), y0, cluster[keep], n)


def bootstrap(e, seed, B=B_BOOT, disk="lon2"):
    if not len(e):
        return np.full((B, len(KEYS)), np.nan)
    harp, g = np.unique(e.HARPNUM.to_numpy(), return_inverse=True)
    ucl, cluster = np.unique(e.cluster.to_numpy(), return_inverse=True)
    n = len(ucl)
    minimum_cluster = np.full(len(harp), n)
    maximum_cluster = np.full(len(harp), -1)
    np.minimum.at(minimum_cluster, g, cluster)
    np.maximum.at(maximum_cluster, g, cluster)
    if not np.array_equal(minimum_cluster, maximum_cluster):
        return _bootstrap_by_rows(e, seed, B, disk)

    y, s, ell, lon, a = (e[c].to_numpy(float) for c in ("y", "s", "ell", "LON_FWT", "A"))
    disk2 = lon**2 if disk == "lon2" else e["mu"].to_numpy(float)
    bad_disk = np.unique(cluster[~np.isfinite(disk2)])
    disk2 = np.where(np.isfinite(disk2), disk2, 0)
    x = s * _demean(g, ell)[0]
    yc, xc, lc, dc = _demean(g, y, x, lon, disk2)
    within = ClusterFit(np.column_stack((xc, lc, dc)), yc, cluster, n)
    phase = phase_design(g, x, y, lon, disk2, a, cluster, n)
    before = np.bincount(g, weights=a == 0)
    after = np.bincount(g, weights=a == 1)
    same = ((before >= 2) & (after >= 2))[g]
    same_phase = phase_design(g[same], x[same], y[same], lon[same], disk2[same], a[same], cluster[same], n)

    cells = 2 * (e.cyc.to_numpy() == 25) + (e.hemisphere.to_numpy() == "S")
    df = pd.DataFrame(dict(g=g, y=y, ell=ell, s=s, lon=np.abs(lon),
                           a=e.A_monthly.to_numpy() - 1., cell=cells)).groupby("g").mean()
    mean_design = np.column_stack((np.eye(4)[df.cell.round().astype(int)] * df.s.to_numpy()[:, None],
                                   df.s * df.ell, df.a * df.s, df.lon, np.ones(len(df))))
    between = ClusterFit(mean_design, df.y.to_numpy(), minimum_cluster, n)
    harps_per_cluster = np.bincount(minimum_cluster, minlength=n)

    rng = np.random.default_rng(np.random.SeedSequence((seed, 2)))
    out = np.full((B, len(KEYS)), np.nan)
    for i in range(B):
        weights = np.bincount(rng.choice(n, size=n, replace=True), minlength=n)
        b = between.solve(weights, minimum=between.p + 1)[4]
        out[i, 5] = b
        if weights[bad_disk].any() or harps_per_cluster[weights > 0].sum() < 3 or weights @ within.counts < 6:
            continue
        w = within.solve(weights)[0]
        pre, post = phase.solve(weights, minimum=6)[:2]
        same_pre, same_post = same_phase.solve(weights, minimum=6)[:2]
        out[i] = w, pre, post, post - pre, same_post - same_pre, b, w - b
    return out * SIN16


def summarize(est, boot):
    """Main interval and test aligned: symmetric pivot q95 of |C* - C|; percentile interval as a comparison."""
    res = {}
    for j, k in enumerate(KEYS):
        bj = boot[:, j]
        fin = np.isfinite(bj)
        if not np.isfinite(est[k]) or (1 - fin.mean()) > NAN_MAX:
            res[k] = dict(estimate=float(est[k]), status="non_valido", nan_draws=int((~fin).sum()))
            continue
        q = float(np.quantile(np.abs(bj[fin] - est[k]), 0.95))
        lo, hi = np.quantile(bj[fin], [0.025, 0.975])
        res[k] = dict(estimate=float(est[k]), status="valido", ci95_pivot=[float(est[k] - q), float(est[k] + q)], reject0=bool(abs(est[k]) > q),
                      ci95_percentile=[float(lo), float(hi)], se_boot=float(bj[fin].std(ddof=1)), nan_draws=int((~fin).sum()))
    return res


def wcr_cw(e, seed, B=B_WCR, disk="lon2"):
    """Restricted (beta_w = 0) studentised wild cluster bootstrap (Rademacher by cluster) of C_w; CR1 SE. Comparison only."""
    if len(e) < 6 or e.HARPNUM.nunique() < 3:
        return dict(status="non_valido", reason="empty or too small sample")
    g = e.HARPNUM.to_numpy()
    y, s, ell, lon = (e[c].to_numpy(float) for c in ("y", "s", "ell", "LON_FWT"))
    d2 = lon ** 2 if disk == "lon2" else e["mu"].to_numpy(float)
    if not np.isfinite(d2).all():
        return dict(status="non_valido", reason="disk term not finite")
    x = s * _demean(g, ell)[0]
    yc, xc, lc, dc = _demean(g, y, x, lon, d2)
    X = np.column_stack([xc, lc, dc])
    _, ci = np.unique(e.cluster.to_numpy(), return_inverse=True)
    G = int(ci.max()) + 1
    if G < 3 or np.linalg.matrix_rank(X) < X.shape[1]:
        return dict(status="non_valido", reason="rank or clusters", clusters=G)
    XtXi = np.linalg.inv(X.T @ X)

    def tstat(yy):
        b = XtXi @ X.T @ yy
        r = yy - X @ b
        S = np.zeros((G, X.shape[1]))
        np.add.at(S, ci, X * r[:, None])
        V = XtXi @ (S.T @ S) @ XtXi * G / (G - 1)
        return b[0] / math.sqrt(V[0, 0]) if V[0, 0] > 0 else np.nan
    Xr = X[:, 1:]
    br = np.linalg.lstsq(Xr, yc, rcond=None)[0]
    fit_r, res_r = Xr @ br, yc - Xr @ br
    t0 = tstat(yc)
    if not np.isfinite(t0):
        return dict(status="non_valido", reason="zero standard error", clusters=G)
    rng = np.random.default_rng(np.random.SeedSequence((seed, 3)))
    ts = np.array([tstat(fit_r + rng.choice([-1.0, 1.0], G)[ci] * res_r) for _ in range(B)])
    if np.mean(~np.isfinite(ts)) > NAN_MAX:
        return dict(status="non_valido", reason="NaN draws", clusters=G)
    ts = ts[np.isfinite(ts)]
    return dict(status="valido", t=float(t0), p=float(np.mean(np.abs(ts) >= abs(t0))), clusters=G, draws=len(ts))


# ---------------------------------------------------------------- noise parameters (held-out families)

def noise_params(e_hold, max_lag=6, min_pairs=30):
    """Disk and phase removed with a fixed-effects fit (no flux), then sigma_w and the day-lag AR(1) rho from the
    within-HARP semivariogram gamma(D) = sigma_w^2 (1 - rho^D), D = 1..max_lag (differences remove the HARP effect); lags
    with fewer than min_pairs pairs are dropped; boundary solutions flagged. sigma_h: SD of the HARP means around the
    Joy cells, minus the mean sampling variance of an AR(1) mean (floor 0)."""
    g = e_hold.HARPNUM.to_numpy()
    y, lon = e_hold.y.to_numpy(float), e_hold.LON_FWT.to_numpy(float)
    A = np.nan_to_num(e_hold.A.to_numpy(float), nan=0.0)
    yc, lc, l2c, ac = _demean(g, y, lon, lon ** 2, A)
    b = np.linalg.lstsq(np.column_stack([lc, l2c, ac]), yc, rcond=None)[0]
    yadj = y - b[0] * lon - b[1] * lon ** 2 - b[2] * A
    t = t_days(e_hold.T_REC.to_numpy())
    o = np.lexsort((t, g))
    ya, hp, tt = yadj[o], g[o], t[o]
    lags, gam, cnt = [], [], []
    for D in range(1, max_lag + 1):
        sq, n = 0.0, 0
        for k in range(1, max_lag + 1):
            same = (hp[k:] == hp[:-k]) & (np.abs(tt[k:] - tt[:-k] - D) < 0.1)
            sq += float(((ya[k:] - ya[:-k])[same] ** 2).sum())
            n += int(same.sum())
        if n >= min_pairs:
            lags.append(D), gam.append(0.5 * sq / n), cnt.append(n)
    if len(lags) < 3:
        raise ValueError("semivariogram: fewer than 3 usable lags")
    L, Gm, C = np.array(lags, float), np.array(gam), np.array(cnt, float)
    best = (np.inf, None, None)
    for rho in np.linspace(0.0, 0.98, 99):
        f = 1.0 - rho ** L
        s2 = float((C * f * Gm).sum() / (C * f * f).sum())
        sse = float((C * (Gm - s2 * f) ** 2).sum())
        if sse < best[0]:
            best = (sse, math.sqrt(max(s2, 0.0)), float(rho))
    sw, rho = best[1], best[2]
    df = pd.DataFrame(dict(g=g, y=yadj, s=e_hold.s.to_numpy(), t=t,
                           cell=2 * (e_hold.cyc.to_numpy() == 25) + (e_hold.hemisphere.to_numpy() == "S")))
    m = df.groupby("g").agg(y=("y", "mean"), s=("s", "mean"), cell=("cell", "first"))
    X = np.column_stack([np.eye(4)[m.cell.to_numpy()] * m.s.to_numpy()[:, None], np.ones(len(m))])
    r = m.y.to_numpy() - X @ np.linalg.lstsq(X, m.y.to_numpy(), rcond=None)[0]
    vm = [sw ** 2 * float((rho ** np.abs(tv[:, None] - tv[None, :])).mean()) for tv in df.groupby("g").t.apply(np.asarray)]
    sh = math.sqrt(max(float(r.var(ddof=X.shape[1])) - float(np.mean(vm)), 0.0))
    return dict(sigma_w=sw, rho=rho, sigma_h=sh, rho_at_boundary=bool(rho in (0.0, 0.98)), lags=[int(x) for x in L],
                pairs=[int(x) for x in C], semivariogram=[float(x) for x in Gm], disk_phase_coef=[float(v) for v in b],
                n_epochs=len(e_hold), n_harps=int(e_hold.HARPNUM.nunique()))


# ---------------------------------------------------------------- generators and calibration

GENERATORS = {
    "G0": dict(), "G0_rho0": dict(rho=0.0), "G0_rho05": dict(rho=0.5), "G0_rho08": dict(rho=0.8),
    "G0_cluster_tv": dict(cluster_tv=3.0), "G_disco_in": dict(disk_in=True), "G_disco_out": dict(disk_out=True),
    "G_jump": dict(jump=3.0), "G_jump_h": dict(jump_h=(3.0, 4.0)), "G_b": dict(beta_b=7.90), "G_alt": dict(beta_pre=7.90, beta_post=7.90),
    "G_prepost": dict(beta_pre=0.0, beta_post=7.90), "G_eq": dict(beta_pre=7.90, beta_post=7.90, beta_b=7.90)}
NULLS = {"C_w": ("G0", "G0_rho0", "G0_rho05", "G0_rho08", "G0_cluster_tv", "G_disco_in", "G_disco_out", "G_jump", "G_jump_h", "G_b"),
         "C_timing_same": ("G0", "G0_rho08", "G0_cluster_tv", "G_disco_out", "G_jump", "G_jump_h", "G_b", "G_alt"),
         "C_timing": ("G0", "G0_rho08", "G0_cluster_tv", "G_disco_out", "G_jump", "G_jump_h", "G_b", "G_alt"),
         "C_w_minus_C_b": ("G0", "G_eq")}
POWER = {"C_w": "G_alt", "C_timing_same": "G_prepost", "C_timing": "G_prepost", "C_w_minus_C_b": "G_b"}


def simulate(e, npar, gen, rng, noise=True):
    """Synthetic tilts on the real design: Joy 30 deg x s, HARP effect sigma_h, flux terms by phase, day-lag AR(1)
    within HARP; extras: time-varying AR(1) shock shared by the HARPs of a cluster on the same day (rho 0.8), disk bias
    inside the model (0.03 deg/deg x LON + 2 deg x (LON/40)^2) or outside it (2 deg x (LON/40)^3 + 1.5 deg x |LON/40|^3),
    a level jump after the maximum."""
    spec = GENERATORS[gen]
    rho = spec.get("rho", npar["rho"])
    hp = e.HARPNUM.to_numpy()
    uh, hi = np.unique(hp, return_inverse=True)
    s, ell, lon = e.s.to_numpy(float), e.ell.to_numpy(float), e.LON_FWT.to_numpy(float)
    A = np.nan_to_num(e.A.to_numpy(float), nan=0.0)
    lbar = (np.bincount(hi, ell) / np.bincount(hi))[hi]
    y = 30.0 * s + (npar["sigma_h"] * rng.standard_normal(len(uh))[hi] if noise else 0.0)
    y = y + s * (ell - lbar) * (spec.get("beta_pre", 0.0) * (1 - A) + spec.get("beta_post", 0.0) * A) + spec.get("beta_b", 0.0) * s * lbar
    t = t_days(e.T_REC.to_numpy())
    o = np.lexsort((t, hp))
    eps = np.empty(len(e))
    prev_h, prev_t, prev = None, None, 0.0
    for i in o:
        z = rng.standard_normal()
        if hp[i] == prev_h:
            r = rho ** max(t[i] - prev_t, 0.0)
            prev = r * prev + math.sqrt(1.0 - r * r) * z
        else:
            prev = z
        prev_h, prev_t = hp[i], t[i]
        eps[i] = prev
    y = y + (npar["sigma_w"] * eps if noise else 0.0)
    if spec.get("cluster_tv") and noise:
        day = np.floor(t).astype(int)
        uc, ci = np.unique(e.cluster.to_numpy(), return_inverse=True)
        d0, nd = day.min(), day.max() - day.min() + 1
        u = np.zeros((len(uc), nd))
        u[:, 0] = rng.standard_normal(len(uc))
        for k in range(1, nd):
            u[:, k] = 0.8 * u[:, k - 1] + 0.6 * rng.standard_normal(len(uc))
        y = y + spec["cluster_tv"] * u[ci, day - d0]
    if spec.get("disk_in"):
        y = y + 0.03 * lon + 2.0 * (lon / 40.0) ** 2
    if spec.get("disk_out"):
        y = y + 2.0 * (lon / 40.0) ** 3 + 1.5 * np.abs(lon / 40.0) ** 3
    if spec.get("jump"):
        y = y + spec["jump"] * A
    if spec.get("jump_h"):                                            # level jump after the maximum, different per HARP
        mu_j, sd_j = spec["jump_h"]
        y = y + (mu_j + sd_j * rng.standard_normal(len(uh)))[hi] * A
    return y


def true_values(e, npar, gen):
    """Contrasts on the noise-free synthetic response (structural part of the generator on the real design)."""
    eg = e.copy()
    eg["y"] = simulate(e, npar, gen, np.random.default_rng(0), noise=False)
    est = estimate(eg)
    return {k: float(est[k]) for k in KEYS}


def _cal_one(args):
    e, npar, g, gi, r, B = args
    seed = SEED_CAL + 1000 * gi + r
    eg = e.copy()
    eg["y"] = simulate(e, npar, g, np.random.default_rng(seed))
    sm = summarize(estimate(eg), bootstrap(eg, seed, B))
    row = dict(gen=g, rep=r, seed=seed)
    for k in KEYS:
        v = sm[k]["status"] == "valido"
        row.update({f"{k}_valid": v, f"{k}_est": sm[k]["estimate"], f"{k}_rej": sm[k].get("reject0") if v else None,
                    f"{k}_lo": sm[k]["ci95_pivot"][0] if v else np.nan, f"{k}_hi": sm[k]["ci95_pivot"][1] if v else np.nan})
    return row


def calibrate(e, npar, workers=1, reps=N_CAL, B=B_CAL, gens=tuple(GENERATORS)):
    """Every generator, every replicate. Per contrast: listed nulls whose noise-free value is 0 are EXACT nulls (criterion:
    all reps valid and <= REJ_MAX rejections, scaled to reps); listed nulls with a non-zero induced value are ROBUSTNESS
    checks (reported: induced value, coverage of it, rejections of 0; no criterion). Coverage of the true value and the
    number of valid reps are reported for every generator; power under POWER[k]."""
    from concurrent.futures import ProcessPoolExecutor
    truth = {g: true_values(e, npar, g) for g in GENERATORS if g in gens}
    jobs = [(e, npar, g, gi, r, B) for gi, g in enumerate(GENERATORS) if g in gens for r in range(reps)]
    with ProcessPoolExecutor(workers) as ex:
        R = pd.DataFrame(list(ex.map(_cal_one, jobs, chunksize=1)))
    lim = REJ_MAX * reps / N_CAL
    out = dict(reps=reps, B=B, truth=truth, by_generator={}, contrasts={})
    for g, d in R.groupby("gen"):
        out["by_generator"][g] = {k: dict(valid=int(d[f"{k}_valid"].sum()), rejections=int(d.loc[d[f"{k}_valid"], f"{k}_rej"].sum()),
                                          covers_true=int(((d[f"{k}_lo"] <= truth[g][k]) & (truth[g][k] <= d[f"{k}_hi"])).sum()))
                                  for k in KEYS}
    bg = out["by_generator"]
    for k, nulls in NULLS.items():
        defined = all(g in truth and np.isfinite(truth[g][k]) for g in nulls)
        exact = [g for g in nulls if g in truth and np.isfinite(truth[g][k]) and abs(truth[g][k]) < 1e-9]
        robust = [g for g in nulls if g in truth and g not in exact]
        ok = defined and len(exact) >= 1 and all(g in bg and bg[g][k]["valid"] == reps and bg[g][k]["rejections"] <= lim for g in exact)
        out["contrasts"][k] = dict(exact_nulls=exact, robustness=[dict(gen=g, induced=truth[g][k], **bg[g][k]) for g in robust if g in bg],
                                   calibrated=bool(ok), power=bg.get(POWER[k], {}).get(k))
    return out, R


# ---------------------------------------------------------------- full run after the measurement

def run(workers):
    meta = json.loads((OUTD / "EPOCHS_META.json").read_text())
    probs = gate()
    if probs or meta.get("receipt_sha256") != sha(FREEZE) or meta.get("epochs_sha256") != sha(EPOCHS):
        raise SystemExit("run refused: " + "; ".join(probs + ["epochs not measured under this receipt"]))
    E = pd.read_csv(EPOCHS, low_memory=False)
    h = harp_table()
    tmax = flux_max_time(h.index)
    hold = holdout_families(h)
    rest = set(h.family_id) - hold
    e_hold = sample(E, h, tmax, MAIN_WIN, hold)
    npar = noise_params(e_hold)
    e = sample(E, h, tmax, MAIN_WIN, rest)
    cal, R = calibrate(e, npar, workers)
    R.to_csv(OUTD / "CALIBRATION.csv", index=False)
    res = dict(noise=npar, calibration=cal, estimates={},
               design_counts={f"win_{int(w)}": design_counts(sample(E, h, tmax, w)) for w in (30.0, MAIN_WIN, 50.0)})
    exclusions(E, h).to_csv(OUTD / "EXCLUSIONS_BY_HARP.csv", index=False)
    variants = {"main_40": (e, "lon2"), "win_30": (sample(E, h, tmax, 30.0, rest), "lon2"), "win_50": (sample(E, h, tmax, 50.0, rest), "lon2"),
                "usflux": (sample(E, h, tmax, MAIN_WIN, rest, flux="USFLUX"), "lon2"), "disk_mu": (e, "mu")}
    both = e[e.groupby("HARPNUM").A.transform(lambda a: a.notna().all() and a.min() == 0 and a.max() == 1)]
    variants["both_phases"] = (both, "lon2")
    for name, (ev, disk) in variants.items():
        est = estimate(ev, disk=disk)
        res["estimates"][name] = dict(n_epochs=len(ev), n_harps=int(ev.HARPNUM.nunique()), n_clusters=int(ev.cluster.nunique()),
                                      lev_pre=est["lev_pre"], lev_post=est["lev_post"], rank_phase=est["rank_phase"],
                                      **summarize(est, bootstrap(ev, SEED_CAL + 15_000 + len(res["estimates"]), B_BOOT, disk)))
    for name, v in res["estimates"].items():                     # qualification of every reported contrast
        for k in KEYS:
            cal_k = cal["contrasts"].get(k, {}).get("calibrated", False) if name == "main_40" else False
            v[k]["qualifica"] = "calibrato" if cal_k and v[k]["status"] == "valido" else "descrittivo"
    res["wcr_C_w_main"] = wcr_cw(e, SEED_CAL + 14_000)
    (OUTD / "RESULT.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps({k: v["C_w"] for k, v in res["estimates"].items()}, indent=1, default=float))


def design_counts(e):
    """§3 on the valid P1 sample of one window: within-HARP correlation of Delta-l with LON; share of Var(l) explained by
    LON, LON^2; total leverage of x = s_h * Delta-l and its residual after removing the disk terms from x; HARPs by phase
    group (maximum inside = between the first and the last epoch of the HARP in the window, edges included) and their
    share of the residual leverage."""
    g = e.HARPNUM.to_numpy()
    lc, l1, l2 = _demean(g, e.ell.to_numpy(float), e.LON_FWT.to_numpy(float), e.LON_FWT.to_numpy(float) ** 2)
    X = np.column_stack([l1, l2])
    rl = lc - X @ np.linalg.lstsq(X, lc, rcond=None)[0]
    x = e.s.to_numpy(float) * lc
    rx = x - X @ np.linalg.lstsq(X, x, rcond=None)[0]                 # disk removed from s * Delta-l
    t = t_days(e.T_REC.to_numpy())
    df = pd.DataFrame(dict(h=g, t=t))
    first, last = df.groupby("h").t.min(), df.groupby("h").t.max()
    tm = e.drop_duplicates("HARPNUM").set_index("HARPNUM")["T_MAX"] if "T_MAX" in e else None
    if tm is not None:
        tmd = pd.Series(t_days(tm.to_numpy()), index=tm.index)
        grp = pd.Series(np.where(~np.isfinite(tmd.reindex(first.index)), "no_max",
                                 np.where((first <= tmd.reindex(first.index) + 1e-9) & (tmd.reindex(first.index) <= last + 1e-9), "max_inside",
                                          np.where(last < tmd.reindex(first.index), "pre_only", "post_only"))), index=first.index)
    else:
        grp = pd.Series("no_max", index=first.index)
    G = grp.reindex(g).to_numpy()
    lev = {k: float((rx[G == k] ** 2).sum()) for k in ("pre_only", "post_only", "max_inside", "no_max")}
    tot = sum(lev.values())
    return dict(corr_dl_lon=float(np.corrcoef(lc, l1)[0, 1]) if len(lc) > 2 else np.nan,
                R2_disk_within=float(1 - (rl ** 2).sum() / (lc ** 2).sum()), leverage_total=float((x ** 2).sum()),
                leverage_residual=tot, harps_by_phase=grp.value_counts().to_dict(),
                leverage_share={k: v / tot for k, v in lev.items()} if tot > 0 else {}, n_epochs=len(e), n_harps=int(e.HARPNUM.nunique()))


def exclusions(E, h):
    """Per HARP: selected epochs, measured ok, valid geometry (valid_bl, npos and nneg >= 20), in the main window."""
    E = E[E.HARPNUM.isin(h.index)].copy()
    E["ok"] = E.status == "ok"
    E["valid"] = E.ok & (E.valid_bl == 1) & (E.npos >= 20) & (E.nneg >= 20)
    E["in40"] = E.valid & (E.LON_FWT.abs() <= MAIN_WIN)
    out = E.groupby("HARPNUM").agg(selected=("T_REC", "size"), measured_ok=("ok", "sum"), valid=("valid", "sum"), in_window=("in40", "sum"))
    out["kept"] = out.in_window >= 2
    return out.reset_index()


# ---------------------------------------------------------------- selftest (synthetic tilts only)

def selftest():
    import tempfile
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    h = harp_table()
    ok("HARP table = BQ sample S (2485 HARP); 45 clusters, no family split", len(h) == 2485 and h.cluster.nunique() == 45
       and (h.groupby("family_id").cluster.nunique() == 1).all(), f"{len(h)} HARP, {h.cluster.nunique()} clusters")
    hold = holdout_families(h)
    ok("held-out families: deterministic, whole families, 10 %", hold == holdout_families(h) and len(hold) == round(0.1 * h.family_id.nunique()),
       f"{len(hold)} of {h.family_id.nunique()}")
    sel = pd.read_csv(SEL)
    tmax = flux_max_time(sel.HARPNUM.unique())
    E = sel.assign(status="ok", valid_bl=1, npos=50, nneg=50, phi_mx=sel.USFLUX / 2.0, lat_mean_deg=sel.LAT_FWT, sintilt=0.0)
    e = sample(E, h, tmax)
    ok("main sample (synthetic geometry) = metadata census: 14572 epochs, 2475 HARP", len(e) == 14572 and e.HARPNUM.nunique() == 2475)
    ph = phase(np.array(["2014.01.01_12:00:00_TAI"] * 3), np.array(["2014.01.01_12:00:00_TAI", "2013.12.31_12:00:00_TAI", None], dtype=object))
    ok("phase rule: tie at the maximum = pre, after = post, missing maximum = NaN", ph[0] == 0 and ph[1] == 1 and np.isnan(ph[2]))
    npar = dict(sigma_w=8.0, rho=0.5, sigma_h=15.0)
    e1 = e.copy()
    e1["y"] = simulate(e, npar, "G_alt", np.random.default_rng(1))
    est = estimate(e1)
    ok("G_alt (equal slopes 7.90 -> 2.18): C_w, C_pre, C_post near 2.18, C_timing near 0", abs(est["C_w"] - 2.18) < 0.6
       and abs(est["C_pre"] - 2.18) < 1.2 and abs(est["C_post"] - 2.18) < 1.2 and abs(est["C_timing"]) < 1.5,
       f"C_w {est['C_w']:.2f}, pre {est['C_pre']:.2f}, post {est['C_post']:.2f}, timing {est['C_timing']:.2f}")
    worst = []
    for r in range(5):
        ep = e.copy()
        ep["y"] = simulate(e, npar, "G_prepost", np.random.default_rng(100 + r))
        es = estimate(ep)
        worst.append((es["C_pre"], es["C_post"], es["C_timing"]))
    w = np.array(worst).mean(axis=0)
    ok("G_prepost (pre 0, post 7.90; Codex case): mean of 5 reps C_pre near 0, C_post and C_timing near 2.18",
       abs(w[0]) < 0.6 and abs(w[1] - 2.18) < 0.6 and abs(w[2] - 2.18) < 0.8, f"pre {w[0]:.2f}, post {w[1]:.2f}, timing {w[2]:.2f}")
    sys.path.insert(0, str(DIR))
    rf = __import__("codex_review_fixture")
    fh, ft, flat, flon, flf, ftilt, fb, fa = rf.measurement_fixture()
    ef = pd.DataFrame(dict(HARPNUM=fh, y=ftilt, s=np.sin(np.radians(flat)), ell=flf, LON_FWT=flon, A=ft.astype(float)))
    wf = within(ef)
    ok("Codex fixture (tilt level changes between phases differently per HARP; slopes +4 / -3): C_timing_same = -1.929461",
       abs(wf["C_timing_same"] - (fa - fb) * SIN16) < 1e-8 and abs(wf["C_pre"] - fb * SIN16) < 1e-8,
       f"C_timing_same {wf['C_timing_same']:.6f}, C_pre {wf['C_pre']:.4f}, same-region HARPs {wf['n_same_harps']}")
    e2 = e1.copy()
    e2["y"] = e1.y + 50.0 * (e1.HARPNUM % 7)
    ok("fixed effects: a constant per HARP leaves C_w, C_pre, C_post unchanged",
       all(abs(within(e2)[k] - within(e1)[k]) < 1e-9 for k in ("C_w", "C_pre", "C_post")))
    e3 = e1.copy()
    e3["y"] = e1.y + 3.0 * np.nan_to_num(e1.A, nan=0.0)
    e3["y"] = e3.y + 5.0 * (e3.HARPNUM % 5) * np.nan_to_num(e3.A, nan=0.0)
    ok("HARP x phase effects: level jumps after the maximum, different per HARP, leave C_pre, C_post, C_timing_same unchanged",
       all(abs(within(e3)[k] - within(e1)[k]) < 1e-9 for k in ("C_pre", "C_post", "C_timing_same")))
    bt = bootstrap(e1, 5, B=20)
    ok("bootstrap relabelling: all clusters once with new labels = original; 20 finite draws",
       abs(estimate(e1, e1.HARPNUM.to_numpy() * 1000)["C_w"] - est["C_w"]) < 1e-9 and np.isfinite(bt).all())
    e4 = e.copy()
    e4["y"] = simulate(e, npar, "G_b", np.random.default_rng(2))
    est4 = estimate(e4)
    ok("G_b (between only): C_w near 0, C_b near 2.18", abs(est4["C_w"]) < 0.6 and abs(est4["C_b"] - 2.18) < 1.5,
       f"C_w {est4['C_w']:.2f}, C_b {est4['C_b']:.2f}")
    e5 = e[e.family_id.isin(hold)].copy()
    e5["y"] = simulate(e5, npar, "G_jump", np.random.default_rng(3)) + 0.03 * e5.LON_FWT + 2.0 * (e5.LON_FWT / 40.0) ** 2
    npe = noise_params(e5)
    ok("noise parameters with disk and jump present (held-out families): sigma_w ~ 8, rho ~ 0.5, sigma_h ~ 15",
       6.5 < npe["sigma_w"] < 9.5 and 0.3 < npe["rho"] < 0.7 and 10 < npe["sigma_h"] < 20,
       f"sigma_w {npe['sigma_w']:.2f}, rho {npe['rho']:.2f}, sigma_h {npe['sigma_h']:.2f}, lags {npe['lags']}")
    w0 = wcr_cw(e1, 7, B=99)
    ok("restricted wild cluster bootstrap runs (C_w = 2.18 true: small p)", 0 <= w0["p"] <= 0.1 and w0["clusters"] == 45, json.dumps(w0))
    cal, R = calibrate(e, npar, workers=2, reps=2, B=9, gens=("G0", "G_jump"))
    ok("calibration machinery: only some generators -> nothing declared calibrated (all nulls required); coverage recorded",
       not cal["contrasts"]["C_w"]["calibrated"] and len(R) == 4 and set(R.gen) == {"G0", "G_jump"}
       and "covers_true" in cal["by_generator"]["G0"]["C_w"])
    tv = {g: true_values(e, npar, g) for g in ("G0", "G_jump", "G_disco_out", "G_b", "G_alt", "G_prepost")}
    ok("noise-free values: G0 and G_b exact nulls for C_w; G_jump induces C_w != 0 (robustness, Codex +0.153); G_prepost "
       "C_timing = 2.1775", abs(tv["G0"]["C_w"]) < 1e-9 and abs(tv["G_b"]["C_w"]) < 1e-9 and abs(tv["G_jump"]["C_w"]) > 0.05
       and abs(tv["G_prepost"]["C_timing"] - 7.90 * SIN16) < 1e-6,
       f"G_jump C_w {tv['G_jump']['C_w']:.3f}, G_disco_out C_timing {tv['G_disco_out']['C_timing']:.3f}, G_prepost C_timing {tv['G_prepost']['C_timing']:.4f}")
    e6 = e1.copy()
    e6["A"] = np.nan
    w6 = within(e6)
    ok("degenerate: no maximum anywhere -> C_w kept, phase contrasts NaN", np.isfinite(w6["C_w"]) and np.isnan(w6["C_timing"]))
    e7 = e1.iloc[:0]
    ok("degenerate: empty sensitivity sample -> NaN estimates and NaN draws, no crash",
       all(np.isnan(v) for k, v in estimate(e7).items() if k in KEYS) and np.isnan(bootstrap(e7, 1, B=3)).all())
    e8 = e1.copy()
    e8["ell"] = 1.0
    ok("degenerate: no flux variation -> wild bootstrap non_valido, C_w NaN", wcr_cw(e8, 1, B=9)["status"] == "non_valido" and np.isnan(within(e8)["C_w"]))
    calz, _ = calibrate(e7 if False else e, npar, workers=1, reps=1, B=3, gens=("G_alt",))
    ok("calibration fails with no exact null of the contrast (only G_alt run, all other truths undefined)",
       not any(calz["contrasts"][k]["calibrated"] for k in NULLS))
    ok("wild bootstrap on an empty sample -> non_valido; mu without CRLT_OBS -> NaN for that sensitivity only",
       wcr_cw(e7, 1, B=3)["status"] == "non_valido" and np.isnan(within(e1, disk="mu")["C_w"]) and np.isfinite(within(e1)["C_w"]))
    dc = design_counts(e1)
    ok("design counts (§3) and exclusions computed", 0 <= dc["R2_disk_within"] <= 1 and abs(sum(dc["leverage_share"].values()) - 1) < 1e-9
       and len(exclusions(E, h)) == E.HARPNUM.isin(h.index).groupby(E.HARPNUM).any().sum() and "corr_dl_lon" in dc
       and dc["leverage_residual"] <= dc["leverage_total"] + 1e-9, json.dumps({k: round(v, 3) for k, v in dc["leverage_share"].items()})
       + f" corr {dc['corr_dl_lon']:.3f} groups {dc['harps_by_phase']}")
    with tempfile.TemporaryDirectory() as td:
        ok("gate refuses without a receipt", gate(Path(td) / "P.md", Path(td) / "F.json") == ["protocol not frozen"])
        Path(td, "P.md").write_text("x")
        Path(td, "F.json").write_text(json.dumps(dict(sha256=sha(Path(td, "P.md")))))
        pr = gate(Path(td) / "P.md", Path(td) / "F.json")
        ok("gate lists every missing field (code, selection, files, metadata, deps, user go, seeds)",
           {"user go missing", "seeds not declared in the receipt"} <= set(pr) and len(pr) >= 6, f"{len(pr)} problems")
    ok("no record to measure -> clear refusal", measure_todo(pd.DataFrame(columns=["HARPNUM", "T_REC", "Br.fits_sha256", "bitmap.fits_sha256",
                                                                         "keys.json_sha256"])) == [])
    with tempfile.TemporaryDirectory() as td:                         # keys.json changed -> file_changed_or_missing
        from sharpbl.download_records import file_stem, record_dir
        global FITS_D
        old = FITS_D
        FITS_D = Path(td)
        t_rec = "2014.05.01_12:00:00_TAI"
        folder, stem = record_dir(FITS_D, t_rec), file_stem(1, t_rec)
        folder.mkdir(parents=True)
        for x in ("Br.fits", "bitmap.fits", "keys.json"):
            (folder / f"{stem}.{x}").write_text(x)
        good = [sha(folder / f"{stem}.{x}") for x in ("Br.fits", "bitmap.fits", "keys.json")]
        (folder / f"{stem}.keys.json").write_text("altered")
        st = _measure_one((1, t_rec, *good))["status"]
        FITS_D = old
    ok("measurement: an altered keys.json is detected before reading the FITS", st == "file_changed_or_missing", st)
    t0 = time.time()
    bootstrap(e1, 6, B=30)
    dt = (time.time() - t0) / 30
    ok("cost", dt < 1.0, f"{dt * 1000:.0f} ms per draw -> calibration {dt * (B_CAL + 1) * N_CAL * len(GENERATORS) / 3600:.1f} h single process")
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    for f in ("--selftest", "--manifest", "--measure", "--run", "--receipt"):
        g.add_argument(f, action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--user-go", default="")
    ap.add_argument("--freeze-commit", default="")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.receipt:
        if not (a.user_go.strip() and a.freeze_commit.strip()):
            raise SystemExit("--receipt needs --user-go and --freeze-commit")
        write_receipt(a.user_go, a.freeze_commit,
                      "Non cieco rispetto a R1-R5, A3, BQ-D e ai conteggi sui metadati del 4/12 (§3); nessun tilt delle epoche giornaliere letto.",
                      "Revisioni Codex 1-4 (via tecnico al 4o giro) e revisione di pranzo; verifica finale di Claude (VERIFICA_CLAUDE_GIRO5.md), Codex senza crediti")
    elif a.manifest:
        build_files_manifest()
    elif a.measure:
        measure_all(a.workers)
    else:
        run(a.workers)
