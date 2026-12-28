"""Programme L, step L0: feasibility of the local dynamic-quenching comparison. Implements the frozen protocol
docs/PROTOCOL_LOCAL_DQ_L0.md (rev. 3, frozen 28 Dec 2026; receipt docs/PROTOCOL_LOCAL_DQ_L0_FREEZE.json) with the seeds of
docs/SEED_REGISTRY_ADDENDUM_20261228_LOCAL_DQ_L0.md. No effect is estimated: only the noise of the field proxy T, the
centred derivatives dT/dt, the North/South feasibility table and the coverage of the flux rise at daily cadence.

Blindness (protocol section 1.4): every table goes through a column-whitelist reader that refuses EPOCHS.csv and any tilt /
polarity column and logs file, columns and SHA-256 into ACCESS.json; Br and bitmap are read straight from the last FITS HDU
(never geometry.read_sharp, which would also load keys.json); daily maps are checked against the archived files manifest.

    .venv/bin/python scripts/local_dq_l0.py --selftest
    .venv/bin/python scripts/local_dq_l0.py --dry --limit-harps 20 --out /tmp/claude-1004/l0_smoke     (I/O smoke test)
    .venv/bin/python scripts/local_dq_l0.py --run --out results/LOCAL_DQ_L0 --workers 8                (frozen run)
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # one thread per worker process
    os.environ[_v] = "1"

import argparse  # noqa: E402
import glob  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from astropy.io import fits  # noqa: E402
from scipy.ndimage import gaussian_filter  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from sharpbl import measure  # noqa: E402  (base_mask, MAX_ABS_BR_G; no file is read at import)

# ---------------------------------------------------------------- paths and frozen constants
DAILY_DIR = ROOT / "reviews/TILT_WITHIN_HARP_DAILY_20261204"
SEL = DAILY_DIR / "DAILY_SELECTION.csv"
MANIFEST = DAILY_DIR / "RUN_20261204/FILES_MANIFEST.csv"
SHARP = Path("/storage/shared/gianluca/SHARP_BL")
FITS_D, FITS_H = SHARP / "fits_daily", SHARP / "fits"
META_GLOB = str(ROOT / "data/sharp/metadata/sharp_meta_*.csv")
PROTOCOL = ROOT / "docs/PROTOCOL_LOCAL_DQ_L0.md"
RECEIPT = ROOT / "docs/PROTOCOL_LOCAL_DQ_L0_FREEZE.json"
DRAFT = ROOT / "docs/PROTOCOL_LOCAL_DQ_L0_DRAFT.md"
SEED_ADDENDUM = ROOT / "docs/SEED_REGISTRY_ADDENDUM_20261228_LOCAL_DQ_L0.md"
SERIES = "hmi.sharp_cea_720s"

SIGMA_PX = 3.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))   # FWHM 3 px, same constant as reviews/BMAX_JHA_SCALE_20261207/campo_jha.py
BMAP_MIN, T_FACTOR, PCTL = 33, 1.4, 99.9
QUAL_OK = (0, 0x80)
LON_MAP, LON_TMAX, EQ_LAT = 50.0, 60.0, 5.0
LAGS = (1, 2, 3, 4, 5)                                # hours, semivariogram (section 3)
LON_BIN_EDGES = (20.0, 40.0)                          # |LON| in [0,20), [20,40), [40,50]
N_BOOT, N_REP, MIN_CELL_PAIRS = 1000, 2000, 30
GAP_H, GAP_TOL = 24.0, 1.0
DLNT_MAX = 0.10
DLON_CUTS = (("15", 15.0), ("30", 30.0), ("all", np.inf))
R_WIN_H = 48
SEED_BOOT, SEED_BOOT_CELL, SEED_REP, SEED_SELFTEST = 961_000_000, 961_000_100, 961_010_000, 961_099_000
PROXIES = (("T", 0), ("Tp", 1))                       # Tp = T' (1.4 x 99.9th percentile); k of the seed registry

# ---------------------------------------------------------------- blindness: whitelist reader
SEL_COLS = ("HARPNUM", "T_REC", "QUALITY", "LAT_FWT", "LON_FWT", "USFLUX")
MAN_COLS = ("HARPNUM", "T_REC", "Br.fits_sha256", "bitmap.fits_sha256")
META_COLS = ("HARPNUM", "T_REC", "QUALITY", "LAT_FWT", "LON_FWT", "USFLUX", "AREA_ACR", "NPIX")
WHITELIST = {"selection": SEL_COLS, "manifest": MAN_COLS, "metadata": META_COLS}
FORBIDDEN_TOKENS = ("tilt", "d_cm", "s_bl", "phi_mx", "npos", "nneg", "hale", "lat_mean", "valid_bl")
FORBIDDEN_FILES = ("EPOCHS",)


class BlindnessError(RuntimeError):
    pass


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha(p):
    return sha_bytes(Path(p).read_bytes())


def rel(p):
    p = Path(p)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


class Access:
    """Column-whitelist reader; logs every table read (path, columns, SHA-256 of the bytes parsed, rows)."""

    def __init__(self):
        self.tables, self.listings = [], []

    def read_csv(self, path, kind, cols):
        path = Path(path)
        if any(path.name.upper().startswith(f) for f in FORBIDDEN_FILES):
            raise BlindnessError(f"forbidden file {path.name}")
        cols = list(cols)
        bad = [c for c in cols if c not in WHITELIST[kind] or any(t in c.lower() for t in FORBIDDEN_TOKENS)]
        if bad:
            raise BlindnessError(f"columns not allowed for {kind}: {bad}")
        raw = path.read_bytes()
        df = pd.read_csv(io.BytesIO(raw), usecols=cols)
        self.tables.append(dict(path=rel(path), kind=kind, columns=cols, sha256=sha_bytes(raw), rows=int(len(df))))
        return df


# ---------------------------------------------------------------- time helpers
def t_hours(t_rec):
    s = pd.Series(np.asarray(t_rec, dtype=object))
    return pd.to_datetime(s.str.replace("_TAI", "", regex=False), format="%Y.%m.%d_%H:%M:%S").astype("int64").to_numpy() / 3.6e12


def stamp(t_rec):
    d, t = t_rec.replace("_TAI", "").split("_")
    return f"{d.replace('.', '')}_{t.replace(':', '')}"


def trec_from_stamp(s):
    return f"{s[0:4]}.{s[4:6]}.{s[6:8]}_{s[9:11]}:{s[11:13]}:{s[13:15]}_TAI"


def seg_path(base, harp, t_rec, seg):
    return base / t_rec[:4] / f"{SERIES}.{int(harp)}.{stamp(t_rec)}_TAI.{seg}.fits"


# ---------------------------------------------------------------- section 2: field proxies per map
def read_segment(path):
    """(data of the last HDU or None, SHA-256 of the bytes read or None, outcome); never raises; no keys.json."""
    try:
        raw = Path(path).read_bytes()
    except FileNotFoundError:
        return None, None, "missing"
    except Exception as exc:
        return None, None, f"read_error:{type(exc).__name__}"
    h = sha_bytes(raw)
    try:
        with fits.open(io.BytesIO(raw)) as hl:
            return np.asarray(hl[-1].data, dtype=float), h, "read"
    except Exception as exc:
        return None, h, f"parse_error:{type(exc).__name__}"


def field_proxies(br, bm):
    """(NPIX of the mask, T, T'): mask on the original finite Br; NaN -> 0 only for the convolution; |smoothed signed Br|."""
    mask = measure.base_mask(br, bm, bmap_min=BMAP_MIN, max_abs_br=measure.MAX_ABS_BR_G)
    npix = int(mask.sum())
    if npix == 0:
        return 0, np.nan, np.nan
    sm = np.abs(gaussian_filter(np.where(np.isfinite(br), br, 0.0), SIGMA_PX))
    v = sm[mask]
    return npix, T_FACTOR * float(v.max()), T_FACTOR * float(np.percentile(v, PCTL))


def measure_job(job):
    """Both segments are always read and logged (path, outcome, SHA-256 of the bytes read when available, manifest check);
    the map is measured only if both parse and, for daily maps, both match the archived manifest."""
    mid, br_path, bm_path, exp_br, exp_bm = job
    segs, data = [], []
    for seg, path, exp in (("Br", br_path, exp_br), ("bitmap", bm_path, exp_bm)):
        arr, h, outcome = read_segment(path)
        chk = "not_read" if h is None else ("no_manifest" if exp is None else ("sha_ok" if h == exp else "sha_mismatch"))
        segs.append(dict(path=rel(path), segment=seg, outcome=outcome, sha256=h, manifest_check=chk))
        data.append(arr)
    out = dict(mid=mid, sha_br=segs[0]["sha256"], sha_bm=segs[1]["sha256"], npix=0, T=np.nan, Tp=np.nan, segments=segs)
    if any(s["outcome"] == "missing" for s in segs):
        status = "missing"
    elif any(s["outcome"] != "read" for s in segs):
        status = "error:" + ",".join(s["outcome"] for s in segs if s["outcome"] != "read")
    elif any(s["manifest_check"] == "sha_mismatch" for s in segs):
        status = "sha_mismatch"
    else:
        try:
            npix, T, Tp = field_proxies(*data)
            out.update(npix=npix, T=T, Tp=Tp)
            status = "ok" if npix > 0 else "empty_mask"
        except Exception as exc:                               # recorded, never silent
            status = f"error:measure:{type(exc).__name__}"
    return {**out, "status": status}


def measure_all(jobs, workers):
    if workers <= 1:
        return [measure_job(j) for j in jobs]
    with mp.get_context("fork").Pool(workers) as pool:
        return list(pool.imap(measure_job, jobs, chunksize=16))


def valid(M):
    """Section 2: one common validity for every step: mask non-empty and BOTH T and T' finite and strictly positive."""
    T, Tp = M["T"].to_numpy(float), M["Tp"].to_numpy(float)
    return (M.status == "ok").to_numpy() & np.isfinite(T) & (T > 0) & np.isfinite(Tp) & (Tp > 0)


# ---------------------------------------------------------------- section 3: semivariogram and noise scales
def wls_line(gam, n):
    ok = (n > 0) & np.isfinite(gam)
    if ok.sum() < 2:
        return np.nan, np.nan
    h, w, g = np.asarray(LAGS, float)[ok], n[ok].astype(float), gam[ok]
    X = np.column_stack([np.ones_like(h), h])
    a, b = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * g))
    return float(a), float(b)


def semivariogram(dlog, lag, harp, seed, n_boot=N_BOOT):
    """gamma(h) = 1/2 mean(dlog^2) at h = 1..5 h; weighted LS intercept; HARP-block bootstrap; frozen instability rule."""
    dlog, lag, harp = np.asarray(dlog, float), np.asarray(lag, int), np.asarray(harp)
    if len(dlog) == 0:
        z = np.zeros(len(LAGS), int)
        return dict(gamma=np.full(len(LAGS), np.nan), n=z, n_harps=z, intercept=np.nan, slope=np.nan, se_boot=np.nan, n_boot_finite=0,
                    gamma_1h=np.nan, unstable=True, sigma_ln=np.nan, sigma_ln_alt=np.nan, seed=seed)
    uh, hi = np.unique(harp, return_inverse=True)
    li = np.searchsorted(LAGS, lag)
    S, N = np.zeros((len(uh), len(LAGS))), np.zeros((len(uh), len(LAGS)))
    np.add.at(S, (hi, li), dlog ** 2)
    np.add.at(N, (hi, li), 1.0)
    n = N.sum(0)
    gam = np.where(n > 0, 0.5 * S.sum(0) / np.where(n > 0, n, 1), np.nan)
    a, b = wls_line(gam, n)
    rng = np.random.default_rng(seed)
    boots = np.full(n_boot, np.nan)
    for r in range(n_boot):
        w = np.bincount(rng.integers(0, len(uh), len(uh)), minlength=len(uh)).astype(float)
        nr = w @ N
        boots[r] = wls_line(np.where(nr > 0, 0.5 * (w @ S) / np.where(nr > 0, nr, 1), np.nan), nr)[0]
    nb = int(np.isfinite(boots).sum())
    se = float(np.nanstd(boots, ddof=1)) if nb > 1 else np.nan
    g1 = float(gam[0]) if n[0] > 0 else np.nan
    unstable = not (np.isfinite(a) and a > 0 and np.isfinite(se) and se <= 0.5 * a)
    if not unstable:
        sig = sig_alt = float(np.sqrt(a))
    elif np.isfinite(g1):
        sig, sig_alt = float(np.sqrt(g1)), float(np.sqrt(g1 / 2.0))
    else:
        sig = sig_alt = np.nan
    return dict(gamma=gam, n=n.astype(int), n_harps=(N > 0).sum(0).astype(int), intercept=a, slope=b, se_boot=se,
                n_boot_finite=nb, gamma_1h=g1, unstable=bool(unstable), sigma_ln=sig, sigma_ln_alt=sig_alt, seed=seed)


def cell_index(npix, lon, edges):
    """3 * NPIX tertile (<= q1, <= q2, > q2) + |LON| bin; -1 when no tertile edges exist (no valid daily map)."""
    if not np.all(np.isfinite(edges)):
        return np.full(len(npix), -1)
    return 3 * np.digitize(npix, edges, right=True) + np.digitize(np.abs(lon), LON_BIN_EDGES)


def noise_scales(M, P, p, k):
    """Global and per-cell semivariograms for proxy p on the common valid maps; sigma_ln (primary, alternative) and its
    source for each daily map. Without a global gamma(1 h) the noise is unavailable (section 3): every sigma is NaN."""
    ok = valid(M)
    daily = (M.role == "daily").to_numpy() & ok
    npix = M.npix.to_numpy(float)
    edges = np.quantile(npix[daily], [1 / 3, 2 / 3]) if daily.any() else np.array([np.nan, np.nan])
    cell = cell_index(npix, M.LON.to_numpy(float), edges)
    val = M[p].to_numpy(float)
    md_all, mh_all = P.mid_d.to_numpy(dtype=int), P.mid_h.to_numpy(dtype=int)
    q = P[ok[md_all] & ok[mh_all]]
    md, mh, lag, harp = q.mid_d.to_numpy(dtype=int), q.mid_h.to_numpy(dtype=int), q.lag.to_numpy(dtype=int), q.HARPNUM.to_numpy()
    dlog = np.log(val[mh]) - np.log(val[md])
    units = {"global": semivariogram(dlog, lag, harp, SEED_BOOT + k)}
    units["global"].update(qualified=True, n_lag_cell=None)
    for c in range(9):
        s = (cell[md] == c) & (cell[mh] == c)
        nl = [int((s & (lag == h)).sum()) for h in LAGS]
        if min(nl) >= MIN_CELL_PAIRS:
            units[f"cell{c}"] = semivariogram(dlog[s], lag[s], harp[s], SEED_BOOT_CELL + 10 * c + k)
            units[f"cell{c}"].update(qualified=True, n_lag_cell=nl)
        else:
            units[f"cell{c}"] = dict(qualified=False, n_lag_cell=nl, seed=None)
    unit = np.array([f"cell{c}" if 0 <= c <= 8 and units[f"cell{c}"]["qualified"] else "global" for c in cell], dtype=object)
    unit[~daily] = ""
    g = units["global"]
    available = bool(np.isfinite(g["gamma_1h"]) and np.isfinite(g["sigma_ln"]))
    if available:
        sig = np.array([units[u]["sigma_ln"] if u else np.nan for u in unit])
        sig_alt = np.array([units[u]["sigma_ln_alt"] if u else np.nan for u in unit])
    else:
        sig = sig_alt = np.full(len(M), np.nan)
        # intercepts stay as diagnostics, but no unit may export a usable scale (section 3)
        for s in units.values():
            if "sigma_ln" in s:
                s["sigma_ln"] = s["sigma_ln_alt"] = np.nan
    used = sorted(set(unit[daily]))
    triggered = available and any(units[u]["unstable"] for u in used)
    return dict(units=units, edges=edges, cell=cell, unit=unit, sigma=sig, sigma_alt=sig_alt, used=used,
                triggered=bool(triggered), available=available, n_pairs=int(len(q)))


# ---------------------------------------------------------------- sections 4-6: derivative, branch, hemisphere
def centred_derivatives(t_h, T, harp):
    """Indices (i-1, i, i+1) of valid maps sorted by (HARP, time) with both adjacent gaps 24 +/- 1 h."""
    t_h, harp = np.asarray(t_h, float), np.asarray(harp)
    i = np.arange(1, len(t_h) - 1)
    ok = (harp[i - 1] == harp[i]) & (harp[i + 1] == harp[i])
    ok &= (np.abs(t_h[i] - t_h[i - 1] - GAP_H) <= GAP_TOL) & (np.abs(t_h[i + 1] - t_h[i] - GAP_H) <= GAP_TOL)
    i = i[ok]
    dt_d = (t_h[i + 1] - t_h[i - 1]) / 24.0
    return i - 1, i, i + 1, (np.asarray(T)[i + 1] - np.asarray(T)[i - 1]) / dt_d, dt_d


def branch_of(t_minus, t_plus, tmax):
    """USFLUX phase of the derivative window: growth if t+ < tmax, decay if t- > tmax, straddle otherwise."""
    t_minus, t_plus, tmax = (np.asarray(x, float) for x in (t_minus, t_plus, tmax))
    out = np.where(t_plus < tmax, "growth", np.where(t_minus > tmax, "decay", "straddle")).astype(object)
    out[~np.isfinite(tmax)] = "no_tmax"
    return out


def flux_max(meta):
    """First hourly USFLUX maximum at |LON| <= 60, QUALITY 0/0x80, USFLUX > 0 (flux_max_time of tilt_within_harp.py), and
    whether it falls on the first or last valid hour of the HARP."""
    m = meta[meta.QUALITY.isin(QUAL_OK) & (meta.LON_FWT.abs() <= LON_TMAX) & (meta.USFLUX > 0)].sort_values(["HARPNUM", "t_h"])
    g = m.groupby("HARPNUM")
    tmax = m.loc[g.USFLUX.idxmax()].set_index("HARPNUM").t_h
    edge = (tmax == g.t_h.min()) | (tmax == g.t_h.max())
    return tmax, edge


def hemisphere(lat_by_harp):
    """One hemisphere per HARP from the median LAT_FWT of the selected epochs; EQ if |median| < 5 or both signs present."""
    def one(x):
        x = np.asarray(x, float)
        med = np.median(x)
        if abs(med) < EQ_LAT or ((x > 0).any() and (x < 0).any()):
            return "EQ"
        return "N" if med > 0 else "S"
    return lat_by_harp.apply(one)


def nbool(x, s):
    """|x| > 2 s as a nullable boolean: NA where x or the noise scale is unavailable."""
    x, s = np.asarray(x, float), np.asarray(s, float)
    with np.errstate(invalid="ignore"):
        return pd.arrays.BooleanArray(np.abs(x) > 2 * s, ~(np.isfinite(x) & np.isfinite(s)))


def epoch_table(M, p, noise, H):
    """TDOT_BY_EPOCH rows for proxy p: one row per valid daily epoch (age, LON, NPIX for all), the centred derivative where
    both neighbours are at 24 +/- 1 h (section 4), and the one-sided differences to the next / from the previous epoch
    at 24 +/- 1 h (sensitivity only)."""
    d = M[valid(M) & (M.role == "daily").to_numpy()].sort_values(["HARPNUM", "t_h"]).reset_index(drop=True)
    n = len(d)
    t, hp, T, mids = d.t_h.to_numpy(float), d.HARPNUM.to_numpy(), d[p].to_numpy(float), d.mid.to_numpy(dtype=int)
    e = d[["HARPNUM", "T_REC", "t_h", "mid", "LON", "npix", "NPIX_meta"]].copy()
    e.insert(0, "proxy", p)
    e["hemisphere"] = H.hemisphere.reindex(e.HARPNUM).to_numpy()
    e["age_d"] = (t - H.t_first_h.reindex(e.HARPNUM).to_numpy(float)) / 24.0
    e["T_value_G"], e["lnT"] = T, np.log(T)
    tmax = H.tmax_h.reindex(e.HARPNUM).to_numpy(float)
    e["T_REC_tmax"] = H.tmax_rec.reindex(e.HARPNUM).to_numpy()
    e["tmax_edge"] = H.tmax_edge.reindex(e.HARPNUM).fillna(False).astype(bool).to_numpy()
    var = {tag: (M[p].to_numpy(float) * s) ** 2 for tag, s in (("", noise["sigma"]), ("_alt", noise["sigma_alt"]))}

    def col(vals, idx, obj=False):
        a = np.full(n, None if obj else np.nan, dtype=object if obj else float)
        a[idx] = vals
        return a

    im, ii, ip, tdot, dt_d = centred_derivatives(t, T, hp)
    e["has_centred"] = np.isin(np.arange(n), ii)
    e["mid_minus"], e["mid_plus"] = pd.array(col(mids[im], ii), dtype="Int64"), pd.array(col(mids[ip], ii), dtype="Int64")
    e["T_REC_minus"], e["T_REC_plus"] = col(d.T_REC.to_numpy()[im], ii, True), col(d.T_REC.to_numpy()[ip], ii, True)
    e["gap_minus_h"], e["gap_plus_h"], e["dt_h"] = col(t[ii] - t[im], ii), col(t[ip] - t[ii], ii), col(t[ip] - t[im], ii)
    e["dt_d"], e["Tdot_G_per_day"] = col(dt_d, ii), col(tdot, ii)
    for tag, v in var.items():
        e[f"sigma_Tdot{tag}"] = col(np.sqrt(v[mids[im]] + v[mids[ip]]) / dt_d, ii)
        e[f"sig2{tag}"] = nbool(e.Tdot_G_per_day, e[f"sigma_Tdot{tag}"])
    e["noise_units_ends"] = col([f"{a}|{b}" for a, b in zip(noise["unit"][mids[im]], noise["unit"][mids[ip]])], ii, True)
    e["branch"] = col(branch_of(t[im], t[ip], tmax[ii]), ii, True)
    e["primary"] = e.has_centred & e.branch.isin(["growth", "decay"]) & ~e.tmax_edge
    # one-sided differences (sensitivity): window [t_j, t_j+1] reported as forward at j and backward at j+1
    j = np.flatnonzero((hp[1:] == hp[:-1]) & (np.abs(t[1:] - t[:-1] - GAP_H) <= GAP_TOL))
    dtj = (t[j + 1] - t[j]) / 24.0
    one = (T[j + 1] - T[j]) / dtj
    obr = branch_of(t[j], t[j + 1], tmax[j])
    for side, idx in (("fwd", j), ("bwd", j + 1)):
        e[f"{side}_T_REC_other"] = col(d.T_REC.to_numpy()[j + 1 if side == "fwd" else j], idx, True)
        e[f"{side}_dt_h"], e[f"{side}_Tdot"] = col(t[j + 1] - t[j], idx), col(one, idx)
        e[f"{side}_branch"] = col(obr, idx, True)
        for tag, v in var.items():
            e[f"{side}_sigma{tag}"] = col(np.sqrt(v[mids[j]] + v[mids[j + 1]]) / dtj, idx)
            e[f"{side}_sig2{tag}"] = nbool(e[f"{side}_Tdot"], e[f"{side}_sigma{tag}"])
    return e


# ---------------------------------------------------------------- section 7: pairs
def tdot_cov(mid_minus, mid_plus, dt_d, var_by_mid):
    """Sigma_Tdot = D Sigma_T D^T with D the difference operator (keeps the covariance of derivatives sharing maps)."""
    maps = np.unique(np.concatenate([mid_minus, mid_plus]))
    pos = {m: j for j, m in enumerate(maps)}
    D = np.zeros((len(mid_minus), len(maps)))
    for r, (a, b, dt) in enumerate(zip(mid_minus, mid_plus, dt_d)):
        D[r, pos[b]] += 1.0 / dt
        D[r, pos[a]] -= 1.0 / dt
    return D @ (var_by_mid[maps][:, None] * D.T)


def chol(S):
    try:
        return np.linalg.cholesky(S)
    except np.linalg.LinAlgError:                             # semidefinite: symmetric square root
        w, V = np.linalg.eigh(S)
        return V * np.sqrt(np.clip(w, 0, None))


def classify(br_a, br_b, ta, tb, sa, sb, c, sc):
    if br_a == br_b:
        return "intensity" if abs(c) > 2 * sc else "none"
    if abs(c) > 2 * sc:
        return "mixed"
    if abs(c) <= sc and ta * tb < 0 and abs(ta) > 2 * sa and abs(tb) > 2 * sb:
        return "symmetry"
    return "none"


PAIR_COLS = ["proxy", "noise_scale", "HARPNUM", "hemisphere", "branch", "branch_a", "branch_b", "T_REC_a", "T_REC_b", "dlnT",
             "Tdot_a", "Tdot_b", "sigma_Tdot_a", "sigma_Tdot_b", "c", "sigma_c", "category", "larger_abs_Tdot", "LON_a", "LON_b",
             "dLON_abs", "dt_pair_h", "age_a_d", "age_b_d", "share_map", "cov_ab"]


def build_pairs(E, var_by_mid, seed, scale="primary", n_rep=N_REP, tdot_col="Tdot_G_per_day", sig_col="sigma_Tdot"):
    """All unordered same-HARP pairs of primary epochs with |dlnT| <= 0.10, time-ordered (a earlier) within a branch and
    oriented growth -> decay across branches; sigma_c = SD(|Tdot_a*| - |Tdot_b*|) over joint Gaussian replicas.
    Always returns the PAIR_COLS columns, also when there is no candidate pair."""
    rng = np.random.default_rng(seed)
    out = []
    for hp, g in E[E.primary].sort_values(["HARPNUM", "t_h"]).groupby("HARPNUM", sort=True):
        m = len(g)
        if m < 2:
            continue
        lnT = g.lnT.to_numpy(float)
        ia, ib = np.triu_indices(m, 1)
        keep = np.abs(lnT[ia] - lnT[ib]) <= DLNT_MAX
        if not keep.any():
            continue
        ia, ib = ia[keep], ib[keep]
        br = g.branch.to_numpy()
        swap = (br[ia] != br[ib]) & (br[ia] == "decay")
        ia, ib = np.where(swap, ib, ia), np.where(swap, ia, ib)
        mm, mp_, dt = g.mid_minus.to_numpy(dtype=int), g.mid_plus.to_numpy(dtype=int), g.dt_d.to_numpy(float)
        S = tdot_cov(mm, mp_, dt, var_by_mid)
        td = g[tdot_col].to_numpy(float)
        A = np.abs(td + rng.standard_normal((n_rep, m)) @ chol(S).T)
        sc = (A[:, ia] - A[:, ib]).std(axis=0, ddof=1)
        sg = g[sig_col].to_numpy(float)
        for a, b, s_c in zip(ia, ib, sc):
            c = abs(td[a]) - abs(td[b])
            ra, rb = g.iloc[a], g.iloc[b]
            out.append(dict(
                proxy=ra.proxy, noise_scale=scale, HARPNUM=hp, hemisphere=ra.hemisphere, branch=br[a] if br[a] == br[b] else "cross",
                branch_a=br[a], branch_b=br[b], T_REC_a=ra.T_REC, T_REC_b=rb.T_REC, dlnT=lnT[a] - lnT[b],
                Tdot_a=td[a], Tdot_b=td[b], sigma_Tdot_a=sg[a], sigma_Tdot_b=sg[b], c=c, sigma_c=s_c,
                category=classify(br[a], br[b], td[a], td[b], sg[a], sg[b], c, s_c),
                larger_abs_Tdot="a" if abs(td[a]) > abs(td[b]) else ("b" if abs(td[a]) < abs(td[b]) else "equal"),
                LON_a=ra.LON, LON_b=rb.LON, dLON_abs=abs(ra.LON - rb.LON), dt_pair_h=abs(rb.t_h - ra.t_h),
                age_a_d=ra.age_d, age_b_d=rb.age_d,
                share_map=bool({mm[a], mp_[a]} & {mm[b], mp_[b]}), cov_ab=S[a, b]))
    return pd.DataFrame(out, columns=PAIR_COLS)


# ---------------------------------------------------------------- section 8: feasibility table
NOTE_ALL = "all centred windows, incl. windows touching tmax and HARPs with tmax at the edge (descriptive)"
NOTE_PER_HARP = "over HARPs with >= 1 pair of the category"


def feasibility(M, E, PR, H, p, scale, noise_ok):
    """Long table: scope descriptive (all windows) / primary (growth or decay, tmax not at the edge) / excluded (by reason,
    partitioning the centred windows) / sensitivity_onesided; noise-dependent values NaN when the noise is unavailable."""
    rows, tag = [], "" if scale == "primary" else "_alt"

    def add(scope, hemi, branch, qty, val, cut="all", noise_dep=False, note=""):
        v = np.nan if (noise_dep and not noise_ok) or val is None else float(val)
        rows.append(dict(proxy=p, noise_scale=scale, scope=scope, hemisphere=hemi, branch=branch, quantity=qty, dlon_cut=cut,
                         value=v, noise_dependent=noise_dep, note=note))

    def nh(df):
        return int(df.HARPNUM.nunique()) if len(df) else 0

    def sig(df, c):
        return df[df[c].fillna(False).to_numpy(dtype=bool)] if len(df) else df

    dm = M[valid(M) & (M.role == "daily").to_numpy()]
    for hemi in ("N", "S", "EQ"):
        hs = set(H.index[H.hemisphere == hemi])
        cnt = dm[dm.HARPNUM.isin(hs)].groupby("HARPNUM").size()
        e = E[E.HARPNUM.isin(hs)]
        w = e[e.has_centred]
        add("descriptive", hemi, "all", "harps_selected", len(hs))
        add("descriptive", hemi, "all", "harps_with_repeated_maps", int((cnt >= 2).sum()))
        add("descriptive", hemi, "all", "harps_with_ge3_consecutive_epochs", nh(w), note="HARPs with >= 1 centred derivative")
        add("descriptive", hemi, "all", "centred_windows", len(w), note=NOTE_ALL)
        add("descriptive", hemi, "all", "harps_with_sig_Tdot", nh(sig(w, f"sig2{tag}")), noise_dep=True, note=NOTE_ALL)
        prim = w[w.primary.to_numpy(dtype=bool)]
        for br in ("all", "growth", "decay"):
            s = prim if br == "all" else prim[prim.branch == br]
            add("primary", hemi, br, "centred_windows", len(s))
            add("primary", hemi, br, "harps_with_windows", nh(s))
            add("primary", hemi, br, "harps_with_sig_Tdot", nh(sig(s, f"sig2{tag}")), noise_dep=True)
        edge = w.tmax_edge.to_numpy(dtype=bool)
        excl = (("tmax_edge_harp", w[edge]), ("no_tmax", w[~edge & (w.branch == "no_tmax").to_numpy()]),
                ("straddle", w[~edge & (w.branch == "straddle").to_numpy()]))
        for name, s in excl:
            add("excluded", hemi, name, "centred_windows", len(s))
            add("excluded", hemi, name, "harps_with_windows", nh(s))
        add("excluded", hemi, "tmax_edge_harp", "harps", int(H.tmax_edge.reindex(list(hs)).fillna(False).astype(bool).sum()))
        add("excluded", hemi, "all", "partition_check_ok", float(len(prim) + sum(len(s) for _, s in excl) == len(w)),
            note="primary + excluded windows = all centred windows")
        o = e[e.fwd_Tdot.notna()]
        add("sensitivity_onesided", hemi, "all", "onesided_windows", len(o), note="adjacent epochs at 24 +/- 1 h, each window once")
        add("sensitivity_onesided", hemi, "all", "harps_with_sig_onesided", nh(sig(o, f"fwd_sig2{tag}")), noise_dep=True)
        for br in ("growth", "decay"):
            s = o[(o.fwd_branch == br).to_numpy() & ~o.tmax_edge.to_numpy(dtype=bool)]
            add("sensitivity_onesided", hemi, br, "onesided_windows", len(s), note="tmax not at the edge")
            add("sensitivity_onesided", hemi, br, "harps_with_sig_onesided", nh(sig(s, f"fwd_sig2{tag}")), noise_dep=True)
        ph = PR[PR.hemisphere == hemi]
        for cat, brs in (("intensity", ("growth", "decay")), ("symmetry", ("cross",)), ("mixed", ("cross",))):
            for br in brs:
                s = ph[(ph.category == cat) & (ph.branch == br)]
                for cut, lim in DLON_CUTS:
                    ss = s[s.dLON_abs.astype(float) <= lim]
                    add("primary", hemi, br, f"{cat}_pairs", len(ss), cut, True)
                    add("primary", hemi, br, f"{cat}_harps", nh(ss), cut, True)
                per = s.groupby("HARPNUM").size()
                add("primary", hemi, br, f"{cat}_pairs_per_harp_max", per.max() if len(per) else 0, noise_dep=True, note=NOTE_PER_HARP)
                for qq in (0.25, 0.5, 0.75, 0.9):
                    add("primary", hemi, br, f"{cat}_pairs_per_harp_q{int(qq * 100)}", per.quantile(qq) if len(per) else None,
                        noise_dep=True, note=NOTE_PER_HARP)
                ages = np.concatenate([s.age_a_d.astype(float), s.age_b_d.astype(float)])
                for qq in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
                    add("primary", hemi, br, f"{cat}_dLON_abs_q{int(qq * 100)}", s.dLON_abs.astype(float).quantile(qq) if len(s) else None,
                        noise_dep=True)
                    add("primary", hemi, br, f"{cat}_age_d_q{int(qq * 100)}", np.quantile(ages, qq) if len(ages) else None,
                        noise_dep=True, note="ages of both epochs pooled")
    return rows


# ---------------------------------------------------------------- section 9: coverage
def coverage(meta, H, harps):
    """R (12 TAI subset vs all complete 48-h windows, same branch, |LON| <= 50) and coverage fraction (positive hourly
    increments in the branch direction, both ends within 50 vs within 60 deg) per HARP, branch and variable."""
    rows = []
    mm = meta[meta.HARPNUM.isin(harps)]
    groups = dict(tuple(mm.groupby("HARPNUM")))
    for hp in sorted(harps):
        tmax = H.tmax_h.get(hp, np.nan)
        base = dict(HARPNUM=hp, hemisphere=H.hemisphere.get(hp), tmax_edge=bool(H.tmax_edge.get(hp, False)))
        g = groups.get(hp)
        if g is None or not np.isfinite(tmax):
            why = "no_metadata" if g is None else "no_tmax"
            rows += [dict(base, branch=b, variable=v, R=np.nan, R_status=why, cov_frac=np.nan, cov_status=why)
                     for b in ("growth", "decay") for v in ("USFLUX", "AREA_ACR")]
            continue
        t = np.rint(g.t_h.to_numpy()).astype(np.int64)
        t0, n = t.min(), t.max() - t.min() + 1
        lon, q, usf = (np.full(n, np.nan) for _ in range(3))
        lon[t - t0], q[t - t0], usf[t - t0] = g.LON_FWT, g.QUALITY, g.USFLUX
        ok_base = np.isin(q, QUAL_OK) & (usf > 0)
        hours = np.arange(t0, t0 + n)
        tm = int(np.rint(tmax)) - t0
        for var in ("USFLUX", "AREA_ACR"):
            x = np.full(n, np.nan)
            x[t - t0] = g[var]
            okv = ok_base & np.isfinite(x)
            v50, v60 = okv & (np.abs(lon) <= LON_MAP), okv & (np.abs(lon) <= LON_TMAX)
            cs = np.concatenate([[0], np.cumsum(v50)])
            s = np.arange(max(n - R_WIN_H, 0))
            complete = (cs[s + R_WIN_H + 1] - cs[s]) == R_WIN_H + 1
            i = np.arange(n - 1)
            pair60 = v60[i] & v60[i + 1]
            pair50 = v50[i] & v50[i + 1]
            for br, sgn in (("growth", 1.0), ("decay", -1.0)):
                inb = (s + R_WIN_H < tm) if br == "growth" else (s > tm)
                w = s[complete & inb]
                rec = dict(base, branch=br, variable=var, n_windows=len(w))
                if len(w):
                    slope = sgn * (x[w + R_WIN_H] - x[w]) / R_WIN_H
                    at12 = (hours[w] % 24) == 12
                    rec.update(R_den=slope.max(), R_num=slope[at12].max() if at12.any() else np.nan, n_windows_12=int(at12.sum()))
                    if rec["R_den"] > 0 and at12.any():
                        rec.update(R=rec["R_num"] / rec["R_den"], R_status="ok")
                    else:
                        rec.update(R=np.nan, R_status="den_not_positive" if rec["R_den"] <= 0 else "no_12TAI_window")
                else:
                    rec.update(R=np.nan, R_status="no_window", n_windows_12=0)
                inbi = (i + 1 <= tm) if br == "growth" else (i >= tm)
                inc = np.clip(sgn * (x[i + 1] - x[i]), 0, None)
                den = float(np.nansum(np.where(pair60 & inbi, inc, 0.0)))
                num = float(np.nansum(np.where(pair50 & pair60 & inbi, inc, 0.0)))
                rec.update(cov_den=den, cov_num=num, cov_frac=num / den if den > 0 else np.nan,
                           cov_status="ok" if den > 0 else "den_zero")
                rows.append(rec)
    return pd.DataFrame(rows)


def coverage_summary(C):
    out = {}
    for sub, dd in (("all_harps", C), ("excluding_tmax_edge", C[~C.tmax_edge])):
        for (br, var), g in dd.groupby(["branch", "variable"]):
            r = g.R[g.R_status == "ok"]
            f = g.cov_frac[g.cov_status == "ok"]
            out[f"{sub}/{br}/{var}"] = dict(R_median=float(r.median()) if len(r) else None, R_n_harps=int(len(r)),
                                            R_n_excluded=int(len(g) - len(r)), cov_frac_median=float(f.median()) if len(f) else None,
                                            cov_frac_n_harps=int(len(f)), cov_frac_n_excluded=int(len(g) - len(f)))
    return out


# ---------------------------------------------------------------- freeze gate
def freeze_problems(protocol, receipt):
    protocol, receipt = Path(protocol), Path(receipt)
    if not protocol.exists():
        return [f"frozen protocol {rel(protocol)} missing"]
    if not receipt.exists():
        return [f"freeze receipt {rel(receipt)} missing"]
    fz = json.loads(receipt.read_text())
    probs = []
    if fz.get("sha256") != sha(protocol):
        probs.append("protocol SHA-256 differs from the receipt")
    if fz.get("protocol") and (ROOT / fz["protocol"]).resolve() != protocol.resolve():
        probs.append("receipt refers to another protocol file")
    sa = fz.get("seed_addendum") or {}
    if rel(SEED_ADDENDUM) not in sa:
        probs.append("seed addendum not in the receipt")
    for pth, h in sa.items():
        if not (ROOT / pth).exists() or sha(ROOT / pth) != h:
            probs.append(f"seed addendum {pth} missing or different")
    return probs


# ---------------------------------------------------------------- driver
def scan_hourly(years):
    """(HARPNUM, stamp) of fits/ records with both Br and bitmap (file names only)."""
    rx = re.compile(rf"{re.escape(SERIES)}\.(\d+)\.(\d{{8}}_\d{{6}})_TAI\.(Br|bitmap)\.fits$")
    seen = defaultdict(set)
    for y in years:
        d = FITS_H / str(y)
        if d.is_dir():
            for f in os.listdir(d):
                m = rx.match(f)
                if m:
                    seen[(int(m[1]), m[2])].add(m[3])
    return {k for k, v in seen.items() if v == {"Br", "bitmap"}}


def clean(o):
    """JSON-safe copy: numpy scalars to Python, NaN / NA to null."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, np.ndarray):
        return [clean(x) for x in o.tolist()]
    if isinstance(o, (list, tuple)):
        return [clean(x) for x in o]
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return float(o) if np.isfinite(o) else None
    if o is None or o is pd.NA:
        return None
    return o


def write_json(path, obj):
    Path(path).write_text(json.dumps(clean(obj), indent=1, allow_nan=False) + "\n")


def dedup_metadata(meta):
    """Drops identical duplicate rows; returns the keys (HARPNUM, T_REC) that still have non-identical duplicates."""
    m = meta.drop_duplicates()
    conflicts = m[m.duplicated(["HARPNUM", "T_REC"], keep=False)].sort_values(["HARPNUM", "T_REC"])
    return m, len(meta) - len(m), conflicts


def dl1_decision(r_medians, cells):
    """Section 9, three-valued OR: 'yes' as soon as one condition is true, 'no' only when the two R medians (growth, decay)
    and the four N/S x branch intensity cells are all evaluable and false, 'unavailable' otherwise."""
    conds = {}
    for br in ("growth", "decay"):
        r = r_medians.get(br)
        conds[f"R_USFLUX_median_{br}_below_0.5"] = None if r is None or not np.isfinite(r) else bool(r < 0.5)
    for c in ("N/growth", "N/decay", "S/growth", "S/decay"):
        v = cells.get(c)
        conds[f"intensity_harps_T_{c}_below_100"] = None if v is None or not np.isfinite(v) else bool(v < 100)
    vals = list(conds.values())
    dec = "yes" if any(v is True for v in vals) else ("no" if all(v is False for v in vals) else "unavailable")
    return dict(examine_D_L1=dec, conditions=conds, R_USFLUX_median=r_medians, intensity_harps_T_primary=cells)


def analyse(M, P, H, meta, harps):
    """Sections 3-9 on the measured maps M, the noise pairs P, the HARP table H and the hourly metadata (no file access)."""
    M = M.copy()
    M["valid_map"] = valid(M)
    daily = (M.role == "daily").to_numpy()
    M["age_d"] = np.where(daily, (M.t_h.to_numpy(float) - H.t_first_h.reindex(M.HARPNUM).to_numpy(float)) / 24.0, np.nan)
    sv_rows, feas, E_all, PR_all, noise_summary = [], [], [], [], {}
    for p, k in PROXIES:
        nz = noise_scales(M, P, p, k)
        M[f"sigma_ln_{p}"], M[f"sigma_ln_alt_{p}"], M[f"noise_unit_{p}"], M[f"cell_{p}"] = nz["sigma"], nz["sigma_alt"], nz["unit"], nz["cell"]
        for u, s in nz["units"].items():
            for j, h in enumerate(LAGS):
                sv_rows.append(dict(proxy=p, unit=u, qualified=s["qualified"], lag_h=h,
                                    n_pairs_cell_rule=None if s["n_lag_cell"] is None else s["n_lag_cell"][j],
                                    **({} if not s["qualified"] else dict(
                                        gamma=s["gamma"][j], n_pairs=s["n"][j], n_harps=s["n_harps"][j], intercept=s["intercept"],
                                        slope=s["slope"], se_boot=s["se_boot"], n_boot_finite=s["n_boot_finite"],
                                        unstable=s["unstable"], sigma_ln=s["sigma_ln"], sigma_ln_alt=s["sigma_ln_alt"], seed=s["seed"])),
                                    used_by_maps=u in nz["used"], noise_available=nz["available"]))
        noise_summary[p] = dict(npix_tertile_edges=nz["edges"], n_noise_pairs_valid=nz["n_pairs"], available=nz["available"],
                                rule_triggered=nz["triggered"], units_used=nz["used"],
                                maps_on_global_fallback=int((daily & M.valid_map.to_numpy() & (nz["unit"] == "global")).sum()),
                                global_unit={kk: nz["units"]["global"][kk] for kk in ("intercept", "se_boot", "unstable", "gamma_1h",
                                                                                     "sigma_ln", "sigma_ln_alt")})
        E = epoch_table(M, p, nz, H)
        E_all.append(E)
        scales = [("primary", "", nz["sigma"], 0)] + ([("alternative", "_alt", nz["sigma_alt"], 2)] if nz["triggered"] else [])
        for scale, tag, sg, koff in scales:
            if nz["available"]:
                PR = build_pairs(E, (M[p].to_numpy(float) * sg) ** 2, SEED_REP + k + koff, scale, sig_col=f"sigma_Tdot{tag}")
            else:
                PR = pd.DataFrame(columns=PAIR_COLS)
            PR_all.append(PR)
            feas += feasibility(M, E, PR, H, p, scale, nz["available"])
    E = pd.concat(E_all, ignore_index=True)
    PRn = [x for x in PR_all if len(x)]
    PR = pd.concat(PRn, ignore_index=True) if PRn else pd.DataFrame(columns=PAIR_COLS)
    F = pd.DataFrame(feas)
    sv = pd.DataFrame(sv_rows)
    for c in ("n_pairs_cell_rule", "n_pairs", "n_harps", "n_boot_finite", "seed"):
        if c in sv:
            sv[c] = sv[c].astype("Int64")
    C = coverage(meta, H, harps)
    cs = coverage_summary(C)
    dl1 = {}
    for scale in ("primary", "alternative"):
        f0 = F[(F.proxy == "T") & (F.noise_scale == scale) & (F.scope == "primary") & (F.quantity == "intensity_harps") & (F.dlon_cut == "all")]
        if scale == "alternative" and not len(f0):
            continue
        cells = {f"{r.hemisphere}/{r.branch}": r.value for r in f0.itertuples() if r.hemisphere in ("N", "S")}
        r_med = {br: cs.get(f"all_harps/{br}/USFLUX", {}).get("R_median") for br in ("growth", "decay")}
        dl1[scale] = dl1_decision(r_med, cells)
    return dict(M=M, sv=sv, E=E, PR=PR, F=F, C=C, coverage=cs, D_L1=dl1, noise=noise_summary)


def write_products(out, R, access, result):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    M = R["M"].rename(columns={"T": "T_G", "Tp": "Tp_G"})
    tcols = ["role", "HARPNUM", "T_REC", "status", "in_manifest", "valid_map", "npix", "T_G", "Tp_G", "age_d", "LON", "LAT", "QUALITY",
             "USFLUX", "NPIX_meta", "sha_br", "sha_bm", "path_br"] + [
        c for p, _ in PROXIES for c in (f"cell_{p}", f"noise_unit_{p}", f"sigma_ln_{p}", f"sigma_ln_alt_{p}")]
    M.reindex(columns=tcols).to_csv(out / "T_BY_MAP.csv", index=False)
    R["sv"].to_csv(out / "NOISE_SEMIVARIOGRAM.csv", index=False)
    R["E"].to_csv(out / "TDOT_BY_EPOCH.csv", index=False)
    R["PR"].reindex(columns=PAIR_COLS).to_csv(out / "PAIRS.csv", index=False)
    R["F"].to_csv(out / "FEASIBILITY_TABLE.csv", index=False)
    R["C"].to_csv(out / "COVERAGE.csv", index=False)
    write_json(out / "ACCESS.json", access)
    write_json(out / "RESULT.json", {**result, "noise": R["noise"], "coverage": R["coverage"], "D_L1": R["D_L1"]})


def run(out, workers, protocol, receipt, dry, limit):
    t_start = time.time()
    code_sha_start = sha(__file__)
    out = Path(out)
    gate = freeze_problems(protocol, receipt)
    if not dry and gate:
        raise SystemExit("freeze gate: " + "; ".join(gate))
    if not dry and (out / "RESULT.json").exists():
        raise SystemExit(f"{out}/RESULT.json exists: refusing to overwrite a completed run")
    out.mkdir(parents=True, exist_ok=True)
    acc, timing = Access(), {}

    def access_doc(segments):
        return dict(rule="protocol section 1.4: column whitelist, forbidden EPOCHS.csv and tilt/polarity columns; FITS segments read "
                         "from the last HDU, no keys.json", whitelist=WHITELIST, forbidden_tokens=FORBIDDEN_TOKENS,
                    forbidden_files=FORBIDDEN_FILES, tables=acc.tables, listings=acc.listings, keys_json_read=False,
                    fits_segments=segments)

    # inputs (section 1)
    sel = acc.read_csv(SEL, "selection", SEL_COLS)
    man = acc.read_csv(MANIFEST, "manifest", MAN_COLS)
    meta_files = sorted(glob.glob(META_GLOB))
    meta = pd.concat([acc.read_csv(f, "metadata", META_COLS) for f in meta_files], ignore_index=True)
    harps = sorted(sel.HARPNUM.unique())
    if limit:
        harps = harps[:limit]
        sel = sel[sel.HARPNUM.isin(harps)]
    meta, n_exact_dup, conflicts = dedup_metadata(meta[meta.HARPNUM.isin(harps)])
    if len(conflicts):                                         # stop before any computation (choice 3 of the review)
        conflicts.to_csv(out / "METADATA_CONFLICTS.csv", index=False)
        write_json(out / "ACCESS.json", access_doc([]))
        raise SystemExit(f"{conflicts[['HARPNUM', 'T_REC']].drop_duplicates().shape[0]} (HARPNUM, T_REC) keys with non-identical "
                         f"metadata rows among the selected HARPs: see {out / 'METADATA_CONFLICTS.csv'}; stopped")
    meta = meta.copy()
    meta["t_h"] = t_hours(meta.T_REC)
    mkey = meta.set_index(["HARPNUM", "T_REC"])
    timing["read_tables_s"] = time.time() - t_start

    # HARP table (sections 5-6)
    tmax, edge = flux_max(meta)
    H = pd.DataFrame(index=pd.Index(harps, name="HARPNUM"))
    H["hemisphere"] = hemisphere(sel.groupby("HARPNUM").LAT_FWT.agg(list)).reindex(H.index)
    H["tmax_h"] = tmax.reindex(H.index)
    H["tmax_rec"] = meta.set_index(["HARPNUM", "t_h"]).T_REC.reindex(list(zip(H.index, H.tmax_h))).to_numpy()
    H["tmax_edge"] = edge.reindex(H.index).fillna(False).astype(bool)
    H["t_first_h"] = meta.groupby("HARPNUM").t_h.min().reindex(H.index)

    # daily maps (section 1.1)
    d = sel.merge(man, on=["HARPNUM", "T_REC"], how="left", indicator=True)
    d = d.rename(columns={"LON_FWT": "LON", "LAT_FWT": "LAT"})
    d["role"], d["in_manifest"] = "daily", d.pop("_merge") == "both"
    # noise pairs (section 1.2): file names first, then metadata filters at both ends
    hourly = scan_hourly(sorted({int(t[:4]) for t in sel.T_REC} | {int(t[:4]) + 1 for t in sel.T_REC}))
    acc.listings.append(dict(directory=str(FITS_H), what="file names only (Br/bitmap pairs)", n_records=len(hourly)))
    cand = []
    for hp, tr, inm in zip(d.HARPNUM, d.T_REC, d.in_manifest):
        if not inm:
            continue
        t0 = pd.to_datetime(tr, format="%Y.%m.%d_%H:%M:%S_TAI")
        for h in LAGS:
            for sg in (-1, 1):
                st = (t0 + pd.Timedelta(hours=sg * h)).strftime("%Y%m%d_%H%M%S")
                if (int(hp), st) in hourly:
                    cand.append((int(hp), tr, trec_from_stamp(st), h))
    P = pd.DataFrame(cand, columns=["HARPNUM", "T_REC_d", "T_REC_h", "lag"]).astype({"HARPNUM": int, "lag": int})
    n_before = P.groupby("lag").agg(pairs=("HARPNUM", "size"), harps=("HARPNUM", "nunique")).reindex(LAGS, fill_value=0)

    def meta_ok(keys):
        r = mkey.reindex(keys)
        return (r.QUALITY.isin(QUAL_OK) & (r.USFLUX > 0) & (r.LON_FWT.abs() <= LON_MAP)).to_numpy()

    if len(P):
        P = P[meta_ok(list(zip(P.HARPNUM, P.T_REC_d))) & meta_ok(list(zip(P.HARPNUM, P.T_REC_h)))].reset_index(drop=True)
    hm = P[["HARPNUM", "T_REC_h"]].drop_duplicates().rename(columns={"T_REC_h": "T_REC"})
    r = mkey.reindex(list(zip(hm.HARPNUM, hm.T_REC)))
    hm["LON"], hm["LAT"], hm["QUALITY"], hm["USFLUX"] = r.LON_FWT.to_numpy(), r.LAT_FWT.to_numpy(), r.QUALITY.to_numpy(), r.USFLUX.to_numpy()
    hm["role"], hm["in_manifest"] = "noise", False
    M = pd.concat([d, hm], ignore_index=True)
    M["mid"] = np.arange(len(M))
    M["t_h"] = t_hours(M.T_REC)
    M["NPIX_meta"] = mkey.NPIX.reindex(list(zip(M.HARPNUM, M.T_REC))).to_numpy()
    M["path_br"] = [str(seg_path(FITS_D if ro == "daily" else FITS_H, hp, tr, "Br")) for ro, hp, tr in zip(M.role, M.HARPNUM, M.T_REC)]
    M["path_bm"] = [x[:-len("Br.fits")] + "bitmap.fits" for x in M.path_br]

    # measurement (section 2)
    t1 = time.time()
    jobs = [(int(r.mid), r.path_br, r.path_bm, r["Br.fits_sha256"] if r.role == "daily" else None,
             r["bitmap.fits_sha256"] if r.role == "daily" else None) for _, r in M.iterrows() if r.role == "noise" or r.in_manifest]
    meas = measure_all(jobs, workers)
    segments = [s for x in meas for s in x.pop("segments")]
    res = pd.DataFrame(meas, columns=["mid", "sha_br", "sha_bm", "npix", "T", "Tp", "status"]).set_index("mid")
    timing["measure_s"], timing["n_maps_measured"] = time.time() - t1, len(jobs)
    M = M.join(res, on="mid")
    M["status"] = M.status.fillna("not_in_manifest")
    M["npix"] = M.npix.fillna(0).astype(int)
    key = {(hp, tr): m for hp, tr, m, ro in zip(M.HARPNUM, M.T_REC, M.mid, M.role) if ro == "daily"}
    keyh = {(hp, tr): m for hp, tr, m, ro in zip(M.HARPNUM, M.T_REC, M.mid, M.role) if ro == "noise"}
    P["mid_d"] = np.array([key[(hp, t)] for hp, t in zip(P.HARPNUM, P.T_REC_d)], dtype=int)
    P["mid_h"] = np.array([keyh[(hp, t)] for hp, t in zip(P.HARPNUM, P.T_REC_h)], dtype=int)

    # sections 3-9
    t2 = time.time()
    R = analyse(M, P, H, meta, harps)
    timing["analysis_s"] = time.time() - t2
    st = M.groupby(["role", "status"]).size()
    code_sha_end = sha(__file__)
    result = dict(
        step="L0", dry=bool(dry), limit_harps=limit, workers=workers, freeze_gate_problems=gate,
        protocol=dict(path=rel(protocol), sha256=sha(protocol) if Path(protocol).exists() else None),
        receipt=dict(path=rel(receipt), sha256=sha(receipt) if Path(receipt).exists() else None),
        draft=dict(path=rel(DRAFT), sha256=sha(DRAFT) if DRAFT.exists() else None),
        seed_addendum=dict(path=rel(SEED_ADDENDUM), sha256=sha(SEED_ADDENDUM)),
        code=dict(path=rel(__file__), sha256_at_start=code_sha_start, sha256_at_end=code_sha_end,
                  unchanged_during_run=code_sha_start == code_sha_end, measure_py_sha256=sha(ROOT / "python/sharpbl/measure.py")),
        seeds=dict(bootstrap_global=f"{SEED_BOOT}+k", bootstrap_cell=f"{SEED_BOOT_CELL}+10*cell+k",
                   replicas=f"{SEED_REP}+k (0 T, 1 Tp, 2 T alt, 3 Tp alt)", cell_index="3*NPIX_tertile + |LON|_bin"),
        not_blind="L0 is not blind to the within-region tilt results already seen (3a-3g, static Bmax test of 7 Dec), as declared in section 0",
        inputs=dict(n_selected_epochs=int(len(sel)), n_harps=len(harps), n_metadata_files=len(meta_files),
                    metadata_rows_exact_duplicates_dropped=int(n_exact_dup), metadata_conflicting_keys=0),
        maps_by_status={f"{a}/{b}": int(v) for (a, b), v in st.items()},
        valid_maps=dict(daily=int((R["M"].valid_map & (R["M"].role == "daily")).sum()), noise=int((R["M"].valid_map & (R["M"].role == "noise")).sum())),
        noise_pairs_by_lag_before_filters=n_before.to_dict(orient="index"),
        noise_pairs_by_lag_after_metadata_filters=P.groupby("lag").size().reindex(LAGS, fill_value=0).to_dict(),
        harps_tmax_edge=int(H.tmax_edge.sum()), harps_no_tmax=int(H.tmax_h.isna().sum()),
        hemispheres=H.hemisphere.value_counts().to_dict(),
        versions=dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                      scipy=__import__("scipy").__version__, astropy=__import__("astropy").__version__),
        timing_s={**timing, "total_s": time.time() - t_start})
    write_products(out, R, access_doc(segments), result)
    print(f"L0 {'dry ' if dry else ''}run written to {out}: {len(jobs)} maps measured in {timing['measure_s']:.1f} s; "
          f"total {time.time() - t_start:.1f} s; code {code_sha_end[:12]}")
    return result


# ---------------------------------------------------------------- selftest (synthetic cases only)
def selftest():
    fails, rng = [], np.random.default_rng(SEED_SELFTEST)

    def check(name, cond, info=""):
        print(f"  [{'PASS' if cond else 'FAIL'}] {name} {info}")
        if not cond:
            fails.append(name)

    tmp = Path(tempfile.mkdtemp(prefix="l0_selftest_"))
    print("selftest in", tmp)

    # 1. mask and T definition (section 2)
    check("sigma from FWHM 3 px (campo_jha constant)", abs(SIGMA_PX - 3.0 / (2 * np.sqrt(2 * np.log(2)))) < 1e-15, f"{SIGMA_PX:.6f}")
    delta = np.zeros((41, 41)); delta[20, 20] = 1.0
    k0 = gaussian_filter(delta, SIGMA_PX)[20, 20]
    br = np.zeros((41, 41)); br[20, 20] = 3000.0
    bm = np.full((41, 41), 34.0)
    br[2, 2], br[3, 3], bm[38, 38] = np.nan, 2.0e4, 1.0
    npix, T, Tp = field_proxies(br, bm)
    check("mask excludes NaN, |Br| > MAX_ABS_BR_G, bitmap < 33", npix == 41 * 41 - 3, f"npix={npix}")
    vals = np.abs(gaussian_filter(np.where(np.isfinite(br), br, 0), SIGMA_PX))[measure.base_mask(br, bm, 33, measure.MAX_ABS_BR_G)]
    check("T = 1.4 max of the smoothed field (the 2e4 G pixel is smoothed in but masked out)", np.isfinite(T) and abs(T - 1.4 * vals.max()) < 1e-9)
    check("T' = 1.4 x 99.9th percentile over the mask", abs(Tp - 1.4 * np.percentile(vals, 99.9)) < 1e-9 and Tp <= T)
    br2 = np.zeros((41, 41)); br2[20, 20] = 3000.0
    check("point source: T = 1.4 A k0", abs(field_proxies(br2, np.full((41, 41), 34.0))[1] - 1.4 * 3000 * k0) < 1e-9)
    br3 = np.zeros((41, 41)); br3[20, 20], br3[20, 21] = 3000.0, -3000.0
    check("signed field smoothed before the modulus (dipole partly cancels)", field_proxies(br3, np.full((41, 41), 34.0))[1] < 1.4 * 3000 * k0 * 0.9)
    check("empty mask -> NPIX 0, T NaN", field_proxies(br2, np.zeros((41, 41)))[0] == 0)

    # 2. FITS reader, SHA check against the manifest (last HDU, no keys.json)
    pb, pm = tmp / "x.Br.fits", tmp / "x.bitmap.fits"
    fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(br2.astype(np.float32))]).writeto(pb)
    fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(np.full((41, 41), 34, np.int16))]).writeto(pm)
    good = measure_job((0, str(pb), str(pm), sha(pb), sha(pm)))
    check("FITS last HDU read and SHA verified", good["status"] == "ok" and abs(good["T"] - 1.4 * 3000 * k0) < 1e-6)
    check("SHA mismatch excluded", measure_job((0, str(pb), str(pm), "0" * 64, sha(pm)))["status"] == "sha_mismatch")
    check("missing file excluded", measure_job((0, str(tmp / "no.fits"), str(pm), None, None))["status"] == "missing")

    # 3. derivative (section 4)
    t = np.array([0, 24, 47.5, 72, 120, 144, 168.0])
    T = np.array([10, 11, 12, 13, 14, 15, 16.0])
    hp = np.array([1, 1, 1, 1, 1, 1, 2])
    im, ii, ip, td, dt = centred_derivatives(t, T, hp)
    check("derivatives only where both gaps are 24 +/- 1 h", list(ii) == [1, 2], f"epochs {list(ii)}")
    check("dT/dt with the actual span", abs(td[0] - 2.0 / (47.5 / 24)) < 1e-12 and abs(td[1] - 2.0 / (48.0 / 24)) < 1e-12)
    check("three consecutive epochs give one derivative", len(centred_derivatives(t[:3], T[:3], hp[:3])[1]) == 1)
    check("no derivative across HARPs", 5 not in ii)

    # 4. branches (section 5), first maximum, edge HARPs
    br_ = branch_of([48, 76, 100, 52, 101, 0], [96, 124, 148, 100, 149, 48], [100, 100, 100, 100, 100, np.nan])
    check("growth / straddle / touching t- / touching t+ / decay / no tmax",
          list(br_) == ["growth", "straddle", "straddle", "straddle", "decay", "no_tmax"], str(list(br_)))
    mt = pd.DataFrame(dict(HARPNUM=[7] * 6 + [8] * 3, t_h=[0, 1, 2, 3, 4, 5, 0, 1, 2], USFLUX=[1, 3, 5, 5, 9, 2, 9, 4, 3],
                           LON_FWT=[0, 0, 0, 0, 70, 0, 0, 0, 0], QUALITY=[0, 0, 0, 0x80, 0, 0, 0, 0, 0]))
    tmx, edg = flux_max(mt)
    check("first maximum at |LON| <= 60 (tie -> first; 70 deg row ignored)", tmx[7] == 2 and not edg[7])
    check("maximum at the first valid hour flagged as edge", tmx[8] == 0 and bool(edg[8]))

    # 5. hemisphere (section 6)
    hz = hemisphere(pd.Series({1: [10, 12], 2: [-3, -4], 3: [8, -2, 9], 4: [-20, -22]}))
    check("hemisphere N / EQ (|med|<5) / EQ (both signs) / S", list(hz) == ["N", "EQ", "EQ", "S"], str(list(hz)))

    # 6. pairs +v/-v/2v, equal modulus, shared map (section 7)
    def etab(rows, var):
        e = pd.DataFrame(rows, columns=["t_h", "branch", "Tdot_G_per_day", "mid_minus", "mid_plus"])
        e["proxy"], e["HARPNUM"], e["hemisphere"], e["T_REC"], e["dt_d"], e["lnT"] = "T", 1, "N", e.t_h.astype(str), 2.0, np.log(1000.0)
        e["primary"], e["LON"], e["age_d"] = True, 0.0, 1.0
        S = tdot_cov(e.mid_minus.to_numpy(), e.mid_plus.to_numpy(), e.dt_d.to_numpy(), var)
        e["sigma_Tdot"] = np.sqrt(np.diag(S))
        return e
    var = np.full(20, 1.0)                                   # (T sigma_ln)^2 = 1 G^2 per map; sigma_Tdot = sqrt(2)/2
    v = 20.0
    e = etab([(0, "growth", v, 0, 1), (100, "growth", 2 * v, 2, 3), (500, "decay", -v, 4, 5)], var)
    pr = build_pairs(e, var, SEED_SELFTEST + 1).set_index(["T_REC_a", "T_REC_b"])
    check("+v (growth) vs 2v (growth): intensity", pr.loc[("0", "100"), "category"] == "intensity")
    check("+v (growth) vs -v (decay): symmetry", pr.loc[("0", "500"), "category"] == "symmetry")
    check("2v (growth) vs -v (decay): mixed", pr.loc[("100", "500"), "category"] == "mixed")
    e2 = etab([(0, "growth", v, 0, 1), (100, "growth", v, 2, 3)], var)
    p2 = build_pairs(e2, var, SEED_SELFTEST + 2).iloc[0]
    check("equal modulus: c = 0, not an intensity pair, sigma_c from SD of c* (not shrunk)",
          p2.c == 0 and p2.category == "none" and abs(p2.sigma_c - 1.0) < 0.05 and p2.larger_abs_Tdot == "equal", f"sigma_c={p2.sigma_c:.3f}")
    e3 = etab([(24, "growth", v, 0, 2), (72, "growth", v / 2, 2, 4)], var)    # share map 2
    S3 = tdot_cov(np.array([0, 2]), np.array([2, 4]), np.array([2.0, 2.0]), var)
    check("D Sigma_T D^T: covariance -sigma_2^2/dt^2 for a shared map", abs(S3[0, 1] + 0.25) < 1e-12)
    p3 = build_pairs(e3, var, SEED_SELFTEST + 3).iloc[0]
    sc_cov, sc_ind = np.sqrt(6.0) / 2.0, 2.0 / 2.0
    check("shared map: sigma_c uses the covariance", p3.share_map and abs(p3.sigma_c - sc_cov) / sc_cov < 0.04,
          f"sigma_c={p3.sigma_c:.3f} (with cov {sc_cov:.3f}, independent {sc_ind:.3f})")
    e4 = etab([(0, "growth", v, 0, 1), (100, "growth", 2 * v, 2, 3)], var)
    e4.loc[1, "lnT"] = np.log(1000.0) + 0.11
    check("|dlnT| > 0.10 excluded", len(build_pairs(e4, var, SEED_SELFTEST + 4)) == 0)

    # 7. semivariogram with known noise (section 3)
    sig0, slope0 = 0.05, 0.0004
    h = np.tile(np.repeat(LAGS, 4), 300)
    harp = np.repeat(np.arange(300), 20)
    dl = rng.normal(0, np.sqrt(2 * (sig0 ** 2 + slope0 * h)))
    s = semivariogram(dl, h, harp, SEED_SELFTEST + 10)
    check("known noise recovered (sigma_ln = sqrt intercept)", not s["unstable"] and abs(s["sigma_ln"] - sig0) < 0.006,
          f"sigma_ln={s['sigma_ln']:.4f} (true {sig0}), se={s['se_boot']:.2e}")
    check("bootstrap reproducible with the seed", semivariogram(dl, h, harp, SEED_SELFTEST + 10)["se_boot"] == s["se_boot"])
    dl_bad = rng.normal(0, np.sqrt(2 * 0.001 * h ** 2))       # gamma ~ h^2: negative intercept of the line
    sb = semivariogram(dl_bad, h, harp, SEED_SELFTEST + 11)
    check("unstable intercept -> sqrt(gamma(1h)), alternative sqrt(gamma(1h)/2)",
          sb["unstable"] and abs(sb["sigma_ln"] - np.sqrt(sb["gamma_1h"])) < 1e-12 and abs(sb["sigma_ln_alt"] - np.sqrt(sb["gamma_1h"] / 2)) < 1e-12)
    s_no1 = semivariogram(dl_bad[h > 1], h[h > 1], harp[h > 1], SEED_SELFTEST + 12)
    check("no gamma(1h) and unstable -> unavailable", s_no1["unstable"] and not np.isfinite(s_no1["sigma_ln"]))

    # 8. strata: cell rule (>= 30 pairs at each of five lags, both ends in the cell)
    def strata_case(n_daily, drop_one):
        npx = np.tile([100, 200, 300], n_daily // 3)
        Mt = pd.DataFrame(dict(mid=np.arange(2 * n_daily), role=["daily"] * n_daily + ["noise"] * n_daily, status="ok",
                               npix=np.r_[npx, npx], LON=5.0, HARPNUM=np.r_[np.arange(n_daily), np.arange(n_daily)]))
        Mt["T"] = np.exp(rng.normal(6, 0.01, len(Mt)))
        Mt["Tp"] = 0.8 * Mt["T"]
        pr_ = [(i, i, n_daily + i, LAGS[(i // 3) % 5]) for i in range(n_daily)]
        if drop_one:                                          # cell 0 (npix 100) loses one pair at lag 3
            pr_.remove(next(x for x in pr_ if x[0] % 3 == 0 and x[3] == 3))
        return noise_scales(Mt, pd.DataFrame(pr_, columns=["HARPNUM", "mid_d", "mid_h", "lag"]), "T", 0)
    nz = strata_case(450, False)
    check("cells with 30 pairs at each lag qualify; maps take the cell scale",
          all(nz["units"][f"cell{c}"]["qualified"] for c in (0, 3, 6)) and set(nz["unit"][:450]) == {"cell0", "cell3", "cell6"}
          and nz["units"]["cell3"]["seed"] == SEED_BOOT_CELL + 30, str(nz["units"]["cell0"]["n_lag_cell"]))
    nz = strata_case(450, True)
    check("29 pairs at one lag -> maps of that cell on the global scale, flagged",
          not nz["units"]["cell0"]["qualified"] and set(nz["unit"][:450:3]) == {"global"} and set(nz["unit"][1:450:3]) == {"cell3"},
          str(nz["units"]["cell0"]["n_lag_cell"]))
    check("cell index = 3 * NPIX tertile + |LON| bin", list(cell_index(np.array([100, 200, 300, 300]), np.array([5, 25, 45, 50]),
                                                                       np.array([100, 200]))) == [0, 4, 8, 8])

    # 9. coverage R where the 12 TAI subset misses the steepest window (section 9)
    t0 = int(pd.Timestamp("2014-01-01").value // 3_600_000_000_000)
    hrs = np.arange(0, 10 * 24 + 1)
    usf = np.interp(hrs, [0, 24, 72, 144, 192, 240], [1e21, 1e21, 3e21, 3e21, 1e21, 1e21])
    usf[120] += 1e15                                          # single first maximum at day 5 00:00 (inside the plateau)
    lon = np.linspace(-45, 45, len(hrs))
    mtab = pd.DataFrame(dict(HARPNUM=1, t_h=(t0 + hrs).astype(float), USFLUX=usf, AREA_ACR=usf / 1e19, LON_FWT=lon, QUALITY=0))
    lon2 = np.where(hrs < 30, -55.0, -45.0)                   # HARP 2: rise starts beyond 50 deg
    mtab = pd.concat([mtab, mtab.assign(HARPNUM=2, LON_FWT=lon2)], ignore_index=True)
    tmx, edg = flux_max(mtab)
    Ht = pd.DataFrame(dict(hemisphere="N", tmax_h=tmx, tmax_edge=edg))
    C = coverage(mtab, Ht, [1, 2]).set_index(["HARPNUM", "branch", "variable"])
    check("R = 0.75 (48-h rise starting at 00 TAI, 12 TAI windows see 36 h)",
          abs(C.loc[(1, "growth", "USFLUX"), "R"] - 0.75) < 1e-9, f"R={C.loc[(1, 'growth', 'USFLUX'), 'R']:.4f}")
    check("R in decay with the sign inverted", abs(C.loc[(1, "decay", "USFLUX"), "R"] - 0.75) < 1e-6)
    check("coverage fraction 1 when the whole rise is within 50 deg", abs(C.loc[(1, "growth", "USFLUX"), "cov_frac"] - 1) < 1e-9)
    check("coverage fraction 42/48 when the first 6 h of the rise are at 50-60 deg",
          abs(C.loc[(2, "growth", "USFLUX"), "cov_frac"] - 42 / 48) < 1e-5, f"{C.loc[(2, 'growth', 'USFLUX'), 'cov_frac']:.4f}")
    mt3 = mtab[mtab.HARPNUM == 1].drop(index=50)              # one hourly gap: windows containing it are incomplete
    C3 = coverage(mt3, Ht, [1]).set_index(["branch", "variable"])
    check("incomplete 48-h windows excluded", C3.loc[("growth", "USFLUX"), "n_windows"] < C.loc[(1, "growth", "USFLUX"), "n_windows"])

    # 10. blindness: whitelist reader
    csvp = tmp / "x.csv"
    pd.DataFrame(dict(HARPNUM=[1], T_REC=["a"], tilt_deg=[3.0], sintilt=[0.1], NOAA_AR=[1])).to_csv(csvp, index=False)
    acc = Access()
    for cols, name in ((["HARPNUM", "tilt_deg"], "tilt_deg"), (["sintilt"], "sintilt"), (["NOAA_AR"], "non-whitelisted NOAA_AR")):
        try:
            acc.read_csv(csvp, "metadata", cols)
            check(f"reader refuses {name}", False)
        except BlindnessError:
            check(f"reader refuses {name}", True)
    (tmp / "EPOCHS.csv").write_text("HARPNUM\n1\n")
    try:
        acc.read_csv(tmp / "EPOCHS.csv", "metadata", ["HARPNUM"])
        check("reader refuses EPOCHS.csv", False)
    except BlindnessError:
        check("reader refuses EPOCHS.csv", True)
    acc.read_csv(csvp, "metadata", ["HARPNUM", "T_REC"])
    check("allowed read logged with SHA-256 and columns", acc.tables == [dict(path=str(csvp), kind="metadata", columns=["HARPNUM", "T_REC"],
                                                                              sha256=sha(csvp), rows=1)])
    # 11. common map validity (review point 1): T > 0 but T' = 0 -> invalid for every step
    Mv = pd.DataFrame(dict(status=["ok", "ok", "ok", "empty_mask"], T=[137.29, 137.29, np.nan, 50.0], Tp=[0.0, 90.0, 80.0, 40.0]))
    check("valid map needs BOTH T and T' finite and > 0", list(valid(Mv)) == [False, True, False, False])

    # 12. per-segment access record (review point 5)
    pbad = tmp / "bad.bitmap.fits"
    pbad.write_bytes(b"not a FITS file")
    j1 = measure_job((0, str(pb), str(tmp / "none.bitmap.fits"), None, None))
    j2 = measure_job((0, str(pb), str(pbad), sha(pb), None))
    check("Br logged with its SHA-256 when the bitmap is missing",
          j1["status"] == "missing" and j1["segments"][0]["outcome"] == "read" and j1["segments"][0]["sha256"] == sha(pb)
          and j1["segments"][1]["outcome"] == "missing" and j1["segments"][1]["sha256"] is None)
    check("unparsable bitmap logged with the SHA-256 of the bytes read", j2["status"].startswith("error:parse_error")
          and j2["segments"][1]["sha256"] == sha(pbad) and j2["segments"][0]["manifest_check"] == "sha_ok")

    # 13. D-L1 three-valued OR (review point 3)
    cells_no = {"N/growth": 150.0, "N/decay": 120.0, "S/growth": 130.0, "S/decay": 101.0}
    check("D-L1 yes as soon as one condition is true (others unavailable)",
          dl1_decision({"growth": 0.4, "decay": None}, {})["examine_D_L1"] == "yes")
    check("D-L1 no only when all six conditions are evaluable and false",
          dl1_decision({"growth": 0.6, "decay": 0.7}, cells_no)["examine_D_L1"] == "no")
    check("D-L1 unavailable when one R median is missing and the rest is false",
          dl1_decision({"growth": 0.6, "decay": None}, cells_no)["examine_D_L1"] == "unavailable")
    check("D-L1 unavailable when an intensity cell is missing",
          dl1_decision({"growth": 0.6, "decay": 0.7}, {**cells_no, "S/decay": np.nan})["examine_D_L1"] == "unavailable")

    # 14. metadata duplicates (choice 3): identical rows dropped, conflicting keys reported
    md = pd.DataFrame(dict(HARPNUM=[1, 1, 2, 2], T_REC=["a", "a", "b", "b"], USFLUX=[1.0, 1.0, 2.0, 3.0]))
    m2, ndup, conf = dedup_metadata(md)
    check("identical duplicates dropped, non-identical keys reported", ndup == 1 and len(m2) == 3 and set(conf.HARPNUM) == {2})

    # 15. coverage: the hourly increment that reaches tmax counts in growth (choice 13)
    mt4 = pd.DataFrame(dict(HARPNUM=5, t_h=t0 + np.arange(0, 11.0), USFLUX=[1.0] * 10 + [3.0], AREA_ACR=1.0, LON_FWT=0.0, QUALITY=0))
    mt4 = pd.concat([mt4, mt4.iloc[[-1]].assign(t_h=t0 + 11.0, USFLUX=2.0)], ignore_index=True)
    tm4, ed4 = flux_max(mt4)
    C4 = coverage(mt4, pd.DataFrame(dict(hemisphere="N", tmax_h=tm4, tmax_edge=ed4)), [5]).set_index(["branch", "variable"])
    check("increment into tmax included in the growth coverage", C4.loc[("growth", "USFLUX"), "cov_den"] == 2.0
          and C4.loc[("decay", "USFLUX"), "cov_den"] == 1.0)

    # 16. end-to-end on synthetic tables: noise unavailable (no 1 h lag) and zero candidate pairs (review points 2, 4)
    def synth(lags_noise):
        tb = float(pd.Timestamp("2014-01-01 12:00").value // 3_600_000_000_000)
        rows = [dict(role="daily", HARPNUM=hp_, t_h=tb + 24 * dd, T=1000 * 1.12 ** dd) for hp_, nd_ in ((1, 5), (2, 4)) for dd in range(nd_)]
        nd = len(rows)
        rows += [dict(role="noise", HARPNUM=r_["HARPNUM"], t_h=r_["t_h"] + lags_noise[j_ % len(lags_noise)],
                      T=r_["T"] * np.exp(0.01 * (-1) ** j_)) for j_, r_ in enumerate(rows[:nd])]
        Ms = pd.DataFrame(rows)
        Ms["mid"], Ms["Tp"], Ms["status"], Ms["npix"], Ms["LON"], Ms["LAT"] = np.arange(len(Ms)), 0.8 * Ms["T"], "ok", 1000, 0.0, 20.0
        Ms["T_REC"], Ms["in_manifest"], Ms["NPIX_meta"] = [f"t{x:.0f}" for x in Ms.t_h], True, 1000.0
        Ps = pd.DataFrame(dict(HARPNUM=Ms.HARPNUM[nd:].to_numpy(), lag=[lags_noise[j_ % len(lags_noise)] for j_ in range(nd)],
                               mid_d=np.arange(nd), mid_h=np.arange(nd, 2 * nd)))
        Hs = pd.DataFrame(dict(hemisphere=["N", "N"], tmax_h=[tb + 30, tb], tmax_rec=["a", "b"], tmax_edge=[False, True],
                               t_first_h=[tb - 24, tb - 24]), index=pd.Index([1, 2], name="HARPNUM"))
        ms = pd.DataFrame(dict(HARPNUM=1, t_h=tb + np.arange(0, 120.0), QUALITY=0, LON_FWT=0.0, USFLUX=1e21, AREA_ACR=100.0))
        return analyse(Ms, Ps, Hs, ms, [1, 2])
    RA = synth((2, 3, 4, 5))
    write_products(tmp / "A", RA, {"tables": []}, {"step": "selftest"})
    resA = json.loads((tmp / "A/RESULT.json").read_text())
    fA = RA["F"]
    check("no global gamma(1 h) -> noise unavailable, sigma null in JSON",
          resA["noise"]["T"]["available"] is False and resA["noise"]["T"]["global_unit"]["gamma_1h"] is None
          and all(np.isnan(RA["M"].sigma_ln_T)))
    svA = pd.read_csv(tmp / "A/NOISE_SEMIVARIOGRAM.csv")
    check("noise unavailable -> sigma_ln and sigma_ln_alt null in RESULT.json and NaN in NOISE_SEMIVARIOGRAM.csv, intercept kept",
          resA["noise"]["T"]["global_unit"]["sigma_ln"] is None and resA["noise"]["T"]["global_unit"]["sigma_ln_alt"] is None
          and resA["noise"]["T"]["global_unit"]["intercept"] is not None
          and svA.sigma_ln.isna().all() and svA.sigma_ln_alt.isna().all())
    check("noise unavailable -> every noise-dependent count NaN, others kept",
          fA[fA.noise_dependent].value.isna().all() and fA[~fA.noise_dependent].value.notna().all())
    check("noise unavailable -> PAIRS.csv written with header only", list(pd.read_csv(tmp / "A/PAIRS.csv").columns) == PAIR_COLS
          and len(pd.read_csv(tmp / "A/PAIRS.csv")) == 0)
    check("noise unavailable -> D-L1 unavailable", resA["D_L1"]["primary"]["examine_D_L1"] == "unavailable")
    RB = synth((1, 2, 3, 4, 5))
    write_products(tmp / "B", RB, {"tables": []}, {"step": "selftest"})
    fB = RB["F"].set_index(["proxy", "noise_scale", "scope", "hemisphere", "branch", "quantity", "dlon_cut"]).value
    check("zero candidate pairs: no crash, intensity counts 0, D-L1 yes (cells < 100)", RB["noise"]["T"]["available"]
          and len(RB["PR"]) == 0 and fB[("T", "primary", "primary", "N", "growth", "intensity_harps", "all")] == 0
          and RB["D_L1"]["primary"]["examine_D_L1"] == "yes")
    check("windows partitioned: 5 descriptive = 1 primary + 2 straddle + 2 edge-HARP",
          fB[("T", "primary", "descriptive", "N", "all", "centred_windows", "all")] == 5
          and fB[("T", "primary", "primary", "N", "all", "centred_windows", "all")] == 1
          and fB[("T", "primary", "excluded", "N", "straddle", "centred_windows", "all")] == 2
          and fB[("T", "primary", "excluded", "N", "tmax_edge_harp", "centred_windows", "all")] == 2
          and fB[("T", "primary", "excluded", "N", "all", "partition_check_ok", "all")] == 1)
    eB = RB["E"][RB["E"].proxy == "T"].set_index(["HARPNUM", "t_h"]).sort_index()
    first = eB.iloc[0]
    check("age and one-sided differences for an epoch without centred derivative",
          not first.has_centred and first.age_d == 1.0 and abs(first.fwd_Tdot - 120.0) < 1e-9 and np.isnan(first.bwd_Tdot)
          and fB[("T", "primary", "sensitivity_onesided", "N", "all", "onesided_windows", "all")] == 7)
    check("age of every daily map in T_BY_MAP", RB["M"][RB["M"].role == "daily"].age_d.notna().all())
    check("empty semivariogram -> unavailable, no error", not np.isfinite(semivariogram([], [], [], 1)["sigma_ln"]))
    __import__("shutil").rmtree(tmp, ignore_errors=True)
    print(f"selftest: {'ALL PASS' if not fails else 'FAILURES: ' + ', '.join(fails)}")
    return not fails


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--run", action="store_true", help="frozen run (checks the freeze receipt)")
    g.add_argument("--dry", action="store_true", help="smoke test: needs --limit-harps and an --out under /tmp; no freeze check")
    ap.add_argument("--out", default=str(ROOT / "results/LOCAL_DQ_L0"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit-harps", type=int, default=None)
    ap.add_argument("--protocol", default=str(PROTOCOL))
    ap.add_argument("--receipt", default=str(RECEIPT))
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.limit_harps is not None and not a.dry:
        raise SystemExit("--limit-harps is allowed only with --dry")
    if a.dry and (a.limit_harps is None or a.limit_harps <= 0 or not str(Path(a.out).resolve()).startswith("/tmp/")):
        raise SystemExit("--dry needs --limit-harps K with K > 0 and an --out directory under /tmp")
    run(a.out, a.workers, Path(a.protocol).resolve(), Path(a.receipt).resolve(), a.dry, a.limit_harps)


if __name__ == "__main__":
    main()
