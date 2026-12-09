"""B1 — attribution of the weak North polar field 2025-26 to the HMI regions (protocol docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION.md,
draft docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_DRAFT.md until the freeze). --run only after the freeze; --selftest uses a
synthetic catalogue, synthetic SHARP patches and synthetic synoptic maps (no observed outcome is read).

Quantity [§1]: Delta B_W(t1) = B_mod(t1 | background + all sources) - B_mod(t1 | background + all sources except W), area mean of
the radial field over 60-75 deg N (B2 definition: uniform weights in s = sin(latitude), as the CEA synoptic pixels).
SFT1D is linear at fixed parameters, so Delta B_W = sum_h c_h with c_h = g(t_h) . b_h: g(t) is the band-mean functional at t1
propagated backwards (exact transpose of the forward Crank-Nicolson steps on the same calendar) and b_h the profile deposited
by region h at its injection time t_h. One backward sweep gives every c_h; classes, bootstrap and the map/bipole comparison are
sums of c_h. Verified against forward runs (linearity check, §6).

Steps (protocol section in brackets)
1. Cohort [§2]: primary records (role primary/both). W = North (lat_mean_deg > 0) with CR = floor(key_CAR_ROT) in 2285-2295;
   main injection family_rank = 0; sensitivities (B) family_rank = 0 and first_seen_on_disk = 1 (W only), (C) all family
   ranks (W and common sources). Common sources: every primary of both hemispheres with t0 < T_REC <= t1, HARPs of W excluded.
   E_h = first hourly SHARP metadata row with finite LON_FWT. Cohort by emergence (descriptive, Codex 9/12): North primaries
   of rank 0 of CR 2284-2296 with E_h in (end of CR 2284, end of CR 2295]; entering and leaving HARPs against W (rank 0) and
   Delta B = sum of the c_h of its injected members from the main run (same injection times and calendar), checked forward.
2. Initial map [§3]: the last candidate CR (2284, 2283) whose T_STOP precedes min E_h over W; t0 = its T_STOP. Unfilled HMI Mr;
   missing North pixels filled with the zonal mean of the same row of the fill map (CR 2275, fully observed in the North);
   missing South pixels (none in CR 2283) with the zonal mean of the observed pixels of the row, 0 if the row is empty
   (implementation choice, declared). Sensitivities: observed pixels only (zonal mean of the observed pixels of each row);
   Mr_polfil of the same CR (its fill uses data after t0); the other candidate CR (2284) when the rule selects 2283.
   Background = zonal mean on the SFT grid (area-conserving overlap in s), transported without sources.
3. Sources [§5]: P1-style selection at 100 G (bitmap >= 33, |Br| <= 10 kG) and balanced pixel fluxes (sft_map_bipole_pilot
   .ingredients, unchanged); map M = linear deposit in s of the balanced pixel fluxes; point bipole B at the |Br|-weighted
   centroids with +-phibar. Single-polarity patches (no_two_polarities) are not injected. Main representation: M; B only where
   M is unavailable and the bipole geometry is valid (valid_bl = 1). Both are always reported (all W with M, all W with B).
4. Classes [§4], W only, computed only in --run (after the freeze): geometry invalid (valid_bl = 0); Hale indeterminate
   (cycle_state AMBIGUOUS or hale_sign not +-1); tilt indeterminate (|sintilt| < sin 5 deg; 0 and 10 deg as sensitivities);
   otherwise Hale/anti-Hale (hale_sign +1/-1) x Joy/anti-Joy (North: Joy sintilt > 0).
5. Transport [§6]: SFT1D, reference eta 466.8 km2/s, Du 0.025 km/s, p 2.33 and the 2x2 grid; tau = inf, with 5 and 10 years as
   exp(-age/tau) factors (as the pilot); N = 800 (pilot A1 preflight); step min(1 day, dt_max); calendar = every injection time
   of the variant, the same in the runs with and without W.
6. Checks: linearity (forward full - forward without W vs forward W only, on the whole profile at t1, max abs difference <=
   1e-10 max|W only|; adjoint sum vs forward band mean, relative 1e-10); convergence (N 1600 and halved step on Delta B_W,
   B_background, B_mod: |difference| <= max(1e-3 |fine|, 1e-4 G); declared, not a calibration).
7. Map vs bipole [§5]: Delta b_h = c_h(B) - c_h(M) for the W regions with both, per transport; sums (signed, absolute) by flux
   class (terciles of the sft_map_bipole_pilot population) and by Hale x Joy class; tolerance 0.03 G on the signed sum.
8. Uncertainty [§8]: bootstrap of the regions within each class (stratified for the total), B = 2000, seed SEED_BOOT; spread
   over transports, tau, representation, injection time, initial map and fill. Descriptive: no significance level.
9. Observed [§7]: B_obs = B_N_60_75_G of CR 2308 in the B2 table; t1 = its T_OBS; R = B_obs - B_mod.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/b1_polar_attribution.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/b1_polar_attribution.py --run --out reviews/B1_RUN_<date>     # after the freeze
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import solve_banded

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "scripts")]
from sharpbl import geometry as geo, sft_core as C  # noqa: E402
from sharpbl.download_records import file_stem, record_dir  # noqa: E402
import sft_map_bipole_pilot as PIL  # noqa: E402  (ingredients, adjoint step, population: unchanged)

THIS = "scripts/b1_polar_attribution.py"
TEXT = ROOT / "docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION.md"
FREEZE = ROOT / "docs/PROTOCOL_B1_NORTH_POLAR_ATTRIBUTION_FREEZE.json"
CATALOGUE = ROOT / "results/P1/P1_SBL_CATALOG_BY_HARP.csv"
B2_TABLE = ROOT / "reviews/B2_WANG_CHECK_20261203/B2_POLAR_BANDS_BY_CR.csv"
METADATA = ROOT / "data/sharp/metadata"
META_MONTHS = [f"{y}_{m:02d}" for y in (2024, 2025, 2026) for m in range(1, 13) if (y, m) <= (2026, 3)]
SHARP_BASES = [ROOT / "data/sharp" / d for d in ("fits", "fits_daily", "fits_p3")]
SYN_UNFILLED = Path("/storage/shared/gianluca/HMI_synoptic_Mr_unfilled")
SYN_POLFIL = Path("/storage/shared/gianluca/MWO_project/sunpy/data")
CANDIDATE_CR = (2284, 2283)
FILL_CR = 2275
CR_W = (2285, 2295)
CR_T1 = 2308
CR_SUB = 2296                               # subtraction sensitivity: W patches transported from the end of CR 2296
CR_SERIES = range(2285, 2313)               # descriptive series (§7): model at every T_OBS, B_obs where B2 measured it
THRESHOLD = 100.0
BAND = (60.0, 75.0)
TILT_BANDS = (5.0, 0.0, 10.0)               # first = main
TAUS = (5.0, 10.0)
N_CELLS = 800
N_BOOT = 2000
SEED_BOOT = 36_975_000                      # to be registered in a seed-registry addendum at the freeze
LIN_TOL = 1e-10
CONV_REL, CONV_ABS = 1e-3, 1e-4
MVB_TOL_G = 0.03
TRANSPORTS = {f"eta{p['eta_km2s']:g}_du{p['du_kms']:g}": p for p in C.SENSITIVITY}
REF = f"eta{C.REFERENCE['eta_km2s']:g}_du{C.REFERENCE['du_kms']:g}"
CAT_COLS = ["HARPNUM", "T_REC", "role", "lat_mean_deg", "key_CAR_ROT", "family_rank", "first_seen_on_disk", "valid_bl",
            "cycle_state", "hale_sign", "sintilt", "USFLUX", "LAT_FWT", "NOAA_NUM"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tai(s):
    """Seconds of a 'YYYY.MM.DD_hh:mm:ss_TAI' label (all times on the same TAI labels; offsets cancel)."""
    return datetime.strptime(str(s)[:19], "%Y.%m.%d_%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()


def syn_path(cr, kind="Mr"):
    if kind == "Mr":
        return SYN_UNFILLED / f"hmi.Synoptic_Mr.{cr}.fits"
    return SYN_POLFIL / f"hmi.synoptic_mr_polfil_720s.{cr}.Mr_polfil.fits"


def read_synoptic(path):
    from astropy.io import fits
    with fits.open(path) as f:
        hdu = [h for h in f if h.data is not None][0]
        h = hdu.header
        if not (h["CTYPE2"] == "CRLT-CEA" and str(h.get("CUNIT2", "")).lower().startswith("sine")):
            raise ValueError(f"{path}: not a sine-latitude CEA synoptic map")
        return hdu.data.astype(float), dict(T_START=h["T_START"], T_STOP=h["T_STOP"], T_OBS=h["T_OBS"], CAR_ROT=int(h["CAR_ROT"]))


# ---------------------------------------------------------------- background (§3)

def row_centres(nrow):
    e = np.linspace(-1.0, 1.0, nrow + 1)
    return 0.5 * (e[1:] + e[:-1])


def zonal_profile(arr, mode="fill", fill_arr=None):
    """Zonal mean per synoptic row (G). fill: missing North pixels <- zonal mean of the same row of fill_arr (must be fully
    observed there), missing South pixels <- mean of the observed pixels of the row (0 if none); observed: mean of the observed
    pixels (0 if none); as_is: every pixel must be finite (polfil)."""
    arr = np.asarray(arr, float)
    fin = np.isfinite(arr)
    with np.errstate(invalid="ignore"):
        obs_mean = np.where(fin.any(axis=1), np.nansum(arr, axis=1) / np.maximum(fin.sum(axis=1), 1), 0.0)
    empty = ~fin.any(axis=1)
    if mode == "observed":
        return obs_mean, dict(rows_partial=int((~fin.all(axis=1)).sum()), rows_empty_set_to_zero=int(empty.sum()))
    if mode == "as_is":
        if not fin.all():
            raise ValueError("map expected fully filled")
        return arr.mean(axis=1), dict(rows_partial=0)
    if mode != "fill":
        raise ValueError(mode)
    north = row_centres(arr.shape[0]) > 0
    need = north & ~fin.all(axis=1)
    if fill_arr is None or fill_arr.shape != arr.shape:
        raise ValueError("fill map missing or of a different shape")
    if need.any() and not np.isfinite(fill_arr[need]).all():
        raise ValueError("fill map not fully observed on the rows to fill")
    out = arr.copy()
    for i in np.where(need)[0]:
        out[i, ~fin[i]] = fill_arr[i].mean()
    for i in np.where(~north & ~fin.all(axis=1))[0]:
        out[i, ~fin[i]] = obs_mean[i]
    return out.mean(axis=1), dict(rows_filled_north=int(need.sum()), pixels_filled_north=int((~fin[need]).sum()),
                                  rows_partial_south=int((~north & ~fin.all(axis=1)).sum()),
                                  rows_empty_south_set_to_zero=int((~north & empty).sum()))


def rebin_profile(prof, n):
    """Area-conserving overlap of rows uniform in s onto the n SFT cells (both uniform in s on [-1, 1])."""
    prof = np.asarray(prof, float)
    e_in = np.linspace(-1.0, 1.0, len(prof) + 1)
    cum = np.r_[0.0, np.cumsum(prof * np.diff(e_in))]
    e_out = np.linspace(-1.0, 1.0, n + 1)
    return np.diff(np.interp(e_out, e_in, cum)) / np.diff(e_out)


def band_weights(n, band=BAND):
    lo, hi = np.sin(np.radians(band))
    e = np.linspace(-1.0, 1.0, n + 1)
    ov = np.maximum(0.0, np.minimum(e[1:], hi) - np.maximum(e[:-1], lo))
    return ov / (hi - lo)


# ---------------------------------------------------------------- transport on a calendar (forward and adjoint)

def pieces(times, dt):
    """Per interval: (k full steps, remainder), the rule of SFT1D.evolve for one target."""
    out = []
    for a, b in zip(times[:-1], times[1:]):
        if not b >= a:
            raise ValueError("calendar must be non-decreasing")
        k = int(np.floor((b - a) / dt * (1 + 1e-12)))
        rem = (b - a) - k * dt
        out.append((k, rem if rem > 1e-9 * dt else 0.0))
    return out


def forward(m, times, b0, inject, dt):
    """Profile at times[-1]: b0 at times[0], then at each calendar index i the profiles inject[i] are added."""
    b = np.asarray(b0, float).copy() + inject.get(0, 0.0)
    ab, h = m._banded(dt), 0.5 * dt
    for i, (k, rem) in enumerate(pieces(times, dt), start=1):
        for _ in range(k):
            b = solve_banded((1, 1), ab, b + h * m.apply(b))
        if rem:
            b = solve_banded((1, 1), m._banded(rem), b + 0.5 * rem * m.apply(b))
        if i in inject:
            b = b + inject[i]
    return b


def adjoint(m, times, w, dt):
    """G[i] with w . forward(...)(t_end) = sum_i G[i] . (profile added at calendar index i) + G[0] . b0."""
    pc = pieces(times, dt)
    full = PIL._adjoint_step(m, dt)
    G = np.empty((len(times), m.n))
    g = np.asarray(w, float).copy()
    G[-1] = g
    for i in range(len(pc) - 1, -1, -1):
        k, rem = pc[i]
        if rem:
            g = PIL._adjoint_step(m, rem)(g)
        for _ in range(k):
            g = full(g)
        G[i] = g
    return G


def model(n, transport):
    return C.SFT1D(n=n, **TRANSPORTS[transport])


def step_of(m, half=False):
    dt = min(C.DAY, m.dt_max)
    return 0.5 * dt if half else dt


# ---------------------------------------------------------------- cohort, emergence, initial map (§2, §3)

def cohort(cat, t0, t1):
    p = cat[cat.role.isin(["primary", "both"])].copy()
    if p.HARPNUM.duplicated().any():
        raise ValueError("more than one primary record per HARP")
    p["t_rec"] = p.T_REC.map(tai)
    p["CR"] = np.floor(p.key_CAR_ROT.astype(float)).astype(int)
    w = (p.lat_mean_deg > 0) & p.CR.between(*CR_W)
    p["set"] = np.where(w, "W", np.where((p.t_rec > t0) & (p.t_rec <= t1), "common", "out"))
    return p[p.set != "out"].reset_index(drop=True)


def emergence(meta, harps):
    """E_h and the longitude there: first row with finite LON_FWT (meta: HARPNUM, T_REC, LON_FWT)."""
    m = meta[meta.HARPNUM.isin(harps) & np.isfinite(meta.LON_FWT)].copy()
    m["t"] = pd.to_datetime(m.T_REC.str[:19], format="%Y.%m.%d_%H:%M:%S", utc=True).astype("int64") / 1e9
    first = m.sort_values(["HARPNUM", "t"]).groupby("HARPNUM").head(1).set_index("HARPNUM")
    return first.t.rename("E_h"), first.LON_FWT.rename("lon_at_E_h")


def emergence_cohort(cat, meta, window, main, c_main, ev_ref, srcs, n):
    """Cohort by emergence (§2, descriptive): North primaries of rank 0 with CR in CR_W +- 1 and E_h in window = (lo, hi];
    compared with W (rank 0) on the same records. Delta B = sum of c_h of the injected members, from the main run (same
    injection times and calendar); a forward run of those sources alone on that calendar checks it (LIN_TOL)."""
    p = cat[cat.role.isin(["primary", "both"])].copy()
    p["CR"] = np.floor(p.key_CAR_ROT.astype(float)).astype(int)
    nc = p[(p.lat_mean_deg > 0) & p.CR.between(CR_W[0] - 1, CR_W[1] + 1) & (p.family_rank == 0)]
    e_n, _ = emergence(meta, nc.HARPNUM)
    lo, hi = window
    em = sorted(int(h) for h in e_n.index[(e_n > lo) & (e_n <= hi)])
    mer = sorted(int(h) for h in main.HARPNUM[main.set == "W"])
    in_main = set(main.HARPNUM.astype(int))
    inj = [h for h in em if h in c_main.index]
    d_em = float(c_main.reindex(inj).sum())
    m, dt, times, used = ev_ref["model"], ev_ref["dt"], ev_ref["times"], ev_ref["used"]
    idx = {t: i for i, t in enumerate(times)}
    t_of = dict(zip(main.HARPNUM.astype(int), main.t_rec))
    src = {}
    for h in inj:
        k = idx[t_of[h]]
        src[k] = src.get(k, 0.0) + srcs[h][f"{used[h]}_{n}"]
    fw = float(band_weights(n) @ forward(m, times, np.zeros(n), src, dt)) if src else 0.0
    dev = abs(fw - d_em) / max(c_main.reindex(inj).abs().sum(), 1e-300) if inj else 0.0
    return dict(window=[float(lo), float(hi)], n_emergence=len(em), n_meridian_W=len(mer),
                entering=[h for h in em if h not in mer], leaving=[h for h in mer if h not in em],
                not_in_main=[h for h in em if h not in in_main], n_injected=len(inj), delta_B=d_em, forward_delta_B=fw,
                forward_rel_dev=float(dev), forward_passes=bool(dev <= LIN_TOL), descriptive=True)


def read_metadata(months=META_MONTHS):
    fr = [pd.read_csv(METADATA / f"sharp_meta_{mo}.csv", usecols=["HARPNUM", "T_REC", "LON_FWT"]) for mo in months
          if (METADATA / f"sharp_meta_{mo}.csv").exists()]
    return pd.concat(fr, ignore_index=True)


def choose_initial(stops, min_e):
    """stops: {CR: T_STOP seconds}. The last candidate CR whose T_STOP precedes min E_h over W."""
    for cr in sorted(stops, reverse=True):
        if stops[cr] < min_e:
            return cr
    raise ValueError("no candidate initial map precedes the first emergence of W (an earlier map would be needed)")


# ---------------------------------------------------------------- sources (§5)

def sharp_reader(bases=SHARP_BASES):
    used = []

    def read(harp, t_rec):
        stem = file_stem(int(harp), t_rec)
        for base in bases:
            d = record_dir(base, t_rec)
            if (d / f"{stem}.Br.fits").is_file() and (d / f"{stem}.bitmap.fits").is_file():
                br, h = geo.read_sharp(d / f"{stem}.Br.fits")
                bm, _ = geo.read_sharp(d / f"{stem}.bitmap.fits")
                used.extend([d / f"{stem}.Br.fits", d / f"{stem}.bitmap.fits"]
                            + [p for p in (d / f"{stem}.keys.json",) if p.is_file()])   # keys.json: geometry (Codex, 9/12)
                return br, bm, h
        raise OSError(f"no local map for {harp} {t_rec}")
    read.used = used
    return read


def source_profiles(row, read, grids):
    """Status and the deposited cell fluxes of M and of the point bipole on each grid (dict n -> SFT1D)."""
    out = dict(HARPNUM=int(row.HARPNUM))
    try:
        br, bm, h = read(row.HARPNUM, row.T_REC)
        ing = PIL.ingredients(br, bm, h, THRESHOLD)
    except (OSError, ValueError, KeyError) as exc:
        return dict(out, status=f"read_error:{type(exc).__name__}")
    out.update(status=ing["status"], n_pos=ing["n_pos"], n_neg=ing["n_neg"])
    if ing["status"] != "ok":
        return out
    out.update(phibar=ing["phibar"], imbalance=ing["imbalance"], lat_pos=ing["lat_pos"], lat_neg=ing["lat_neg"])
    sp, fp = C.point_bipole(ing["lat_pos"], ing["lat_neg"], ing["phibar"])
    for n, g in grids.items():
        cm, _ = C.deposit_linear(ing["s_pix"], ing["F_bal"], g.s)
        cb, _ = C.deposit_linear(sp, fp, g.s)
        out[f"M_{n}"], out[f"B_{n}"] = (None if cm is None else g.profile(cm)), (None if cb is None else g.profile(cb))
    n0 = min(grids)
    out["M_status"] = "ok" if out[f"M_{n0}"] is not None else "deposition_out_of_range"
    out["B_status"] = "ok" if out[f"B_{n0}"] is not None else "deposition_out_of_range"
    return out


def choose_rep(src, valid_bl, rep):
    """'main': M, else B where M is missing and the bipole geometry is valid; 'M' or 'B': that representation only."""
    if src.get("status") != "ok":
        return None
    if rep == "M":
        return "M" if src["M_status"] == "ok" else None
    if rep == "B":
        return "B" if src["B_status"] == "ok" else None
    if src["M_status"] == "ok":
        return "M"
    return "B" if (src["B_status"] == "ok" and int(valid_bl) == 1) else None


# ---------------------------------------------------------------- classes (§4)

def classify(row, band_deg):
    if int(row.valid_bl) != 1:
        return "geometry_invalid"
    if row.cycle_state == "AMBIGUOUS" or row.hale_sign not in (1, -1):
        return "hale_indeterminate"
    st = float(row.sintilt)
    if not np.isfinite(st) or abs(st) < math.sin(math.radians(band_deg)) or (band_deg == 0.0 and st == 0.0):
        return "tilt_indeterminate"
    return f"{'Hale' if row.hale_sign == 1 else 'antiHale'}_{'Joy' if st > 0 else 'antiJoy'}"


def bootstrap(contrib, classes, rng, n_boot=N_BOOT):
    """Class sums and the stratified total, resampling the regions within each class."""
    out = {}
    tot = np.zeros(n_boot)
    for c in sorted(set(classes)):
        x = np.asarray(contrib)[np.asarray(classes) == c]
        sums = x[rng.integers(0, len(x), size=(n_boot, len(x)))].sum(axis=1)
        tot += sums
        out[c] = sums
    out["total"] = tot
    return out


# ---------------------------------------------------------------- one evaluation

def evaluate(srcs, rows, times_of, t0, t1, b0, transport, n, half=False, rep="main"):
    """Contributions c_h (Delta B at t1, band mean) of the given source rows, the background band value and the calendar.
    times_of: dict HARPNUM -> injection time. Returns dict(c=Series, bg=float, used=Series of representation)."""
    m = model(n, transport)
    dt = step_of(m, half)
    used = {int(r.HARPNUM): choose_rep(srcs[int(r.HARPNUM)], r.valid_bl, rep) for r in rows.itertuples()}
    keep = [h for h, u in used.items() if u is not None]
    tt = sorted({times_of[h] for h in keep} | {t1})
    times = [t0] + [t for t in tt if t > t0]
    if any(times_of[h] <= t0 or times_of[h] > t1 for h in keep):
        raise ValueError("an injection time lies outside (t0, t1]")
    G = adjoint(m, times, band_weights(n), dt)
    idx = {t: i for i, t in enumerate(times)}
    c = pd.Series({h: float(G[idx[times_of[h]]] @ srcs[h][f"{used[h]}_{n}"]) for h in keep}, dtype=float)
    bg = float(G[0] @ rebin_profile(b0, n)) if b0 is not None else 0.0
    return dict(c=c, bg=bg, used=pd.Series(used), times=times, model=m, dt=dt)


def decay(c, times_of, t1, tau_y):
    return pd.Series({h: v * math.exp(-(t1 - times_of[h]) / (tau_y * C.YEAR)) for h, v in c.items()})


def linearity(srcs, rows, times_of, t0, t1, b0, n):
    """Forward runs on the same calendar: full, without W, W only; returns the two criteria."""
    ev = evaluate(srcs, rows, times_of, t0, t1, b0, REF, n)
    m, dt, times = ev["model"], ev["dt"], ev["times"]
    idx = {t: i for i, t in enumerate(times)}
    used = ev["used"]
    inj = {"W": {}, "common": {}}
    for r in rows.itertuples():
        h = int(r.HARPNUM)
        if used[h] is None:
            continue
        d = inj[r.set]
        d[idx[times_of[h]]] = d.get(idx[times_of[h]], 0.0) + srcs[h][f"{used[h]}_{n}"]
    both = {i: inj["W"].get(i, 0.0) + inj["common"].get(i, 0.0) for i in set(inj["W"]) | set(inj["common"])}
    bb = rebin_profile(b0, n)
    full, now, wonly = forward(m, times, bb, both, dt), forward(m, times, bb, inj["common"], dt), forward(m, times, 0 * bb, inj["W"], dt)
    w = band_weights(n)
    setof = dict(zip(rows.HARPNUM.astype(int), rows.set))
    cw = ev["c"][[h for h in ev["c"].index if setof[h] == "W"]].sum()
    scale = max(np.abs(wonly).max(), 1e-300)
    prof_dev = float(np.abs((full - now) - wonly).max() / scale)
    band_dev = float(abs(w @ wonly - cw) / max(ev["c"].abs().sum(), 1e-300))
    mod_dev = float(abs(w @ full - (ev["bg"] + ev["c"].sum())) / max(abs(ev["bg"]) + ev["c"].abs().sum(), 1e-300))
    return dict(profile_rel_dev=prof_dev, adjoint_vs_forward_W=band_dev, adjoint_vs_forward_total=mod_dev,
                band_abs_dev_W_G=float(abs(w @ wonly - cw)), band_abs_dev_total_G=float(abs(w @ full - (ev["bg"] + ev["c"].sum()))),
                passes=bool(prof_dev <= LIN_TOL and band_dev <= LIN_TOL and mod_dev <= LIN_TOL))


# ---------------------------------------------------------------- the analysis (shared by --run and --selftest)

def analyse(cat, meta, read, maps, b2, n=N_CELLS, seed=SEED_BOOT, n_boot=N_BOOT, flux_cuts=None):
    """maps: dict with 'stops' {CR: T_STOP s}, 'arrays' {(CR, kind): array}, 'cr_sub_stop'; b2: dict(t1, B_obs)."""
    t1 = b2["t1"]
    w_all = cohort(cat, -np.inf, t1)
    w_all = w_all[w_all.set == "W"]
    e_h, lon_e = emergence(meta, w_all.HARPNUM)
    min_e = float(e_h.reindex(w_all.HARPNUM).min())
    cr0 = choose_initial({k: v for k, v in maps["stops"].items() if k in CANDIDATE_CR}, min_e)
    t0 = maps["stops"][cr0]
    rows_all = cohort(cat, t0, t1)
    rows_all = rows_all.join(e_h, on="HARPNUM").join(lon_e, on="HARPNUM")
    grids = {n: C.SFT1D(n=n), 2 * n: C.SFT1D(n=2 * n)}
    srcs = {}
    for r in rows_all.itertuples():
        srcs[int(r.HARPNUM)] = source_profiles(r, read, grids)
    st = pd.DataFrame([{k: v for k, v in s.items() if not (k.startswith("M_") and k != "M_status") and not (k.startswith("B_") and k != "B_status")}
                       for s in srcs.values()])
    rows_all = rows_all.merge(st, on="HARPNUM", how="left")
    main = rows_all[rows_all.family_rank == 0]
    t_rec = dict(zip(rows_all.HARPNUM.astype(int), rows_all.t_rec))
    # series beyond t1 (§7, descriptive only; Codex 9/12): the common sources with t1 < T_REC <= last series T_OBS are read and
    # injected ONLY in the series points after t1; the main result at t1 and the attributed W contribution do not use them
    t_end = max([t1] + list(maps.get("series_times", {}).values()))
    ext = cohort(cat, t1, t_end)
    ext = ext[(ext.set == "common") & ~ext.HARPNUM.isin(rows_all.HARPNUM)].copy()
    for r in ext.itertuples():
        srcs[int(r.HARPNUM)] = source_profiles(r, read, grids)
    if len(ext):
        st_ext = pd.DataFrame([{k: v for k, v in srcs[int(h)].items() if not (k.startswith("M_") and k != "M_status")
                                and not (k.startswith("B_") and k != "B_status")} for h in ext.HARPNUM])
        ext = ext.merge(st_ext, on="HARPNUM", how="left")
    series_rows = pd.concat([main, ext[ext.family_rank == 0]], ignore_index=True) if len(ext) else main
    t_series = {**t_rec, **dict(zip(ext.HARPNUM.astype(int), ext.t_rec))}
    fill = maps["arrays"][(FILL_CR, "Mr")]
    prof_main, fill_info = zonal_profile(maps["arrays"][(cr0, "Mr")], "fill", fill)
    initial_info = {f"main_CR{cr0}_fill_CR{FILL_CR}": fill_info}
    res, sens = {}, []

    def record(name, ev, b0_band=None, tau=None, times_of=t_rec, rows=main):
        c = ev["c"] if tau is None else decay(ev["c"], times_of, t1, tau)
        bg = ev["bg"] if tau is None else ev["bg"] * math.exp(-(t1 - t0) / (tau * C.YEAR))
        if b0_band is not None:
            bg = b0_band
        isw = rows.set.set_axis(rows.HARPNUM.astype(int)).reindex(c.index) == "W"
        dW, mod = float(c[isw].sum()), float(bg + c.sum())
        sens.append(dict(variant=name, delta_B_W=dW, B_background=bg, B_mod=mod, B_obs=b2["B_obs"], R=b2["B_obs"] - mod,
                         fraction=dW / (mod - bg) if mod != bg else np.nan, n_W_injected=int(isw.sum()), n_common_injected=int((~isw).sum())))
        return c

    ev = {tr: evaluate(srcs, main, t_rec, t0, t1, prof_main, tr, n) for tr in TRANSPORTS}
    c_main = record("main", ev[REF])
    for tr in TRANSPORTS:
        if tr != REF:
            record(f"transport_{tr}", ev[tr])
    for tau in TAUS:
        record(f"tau_{tau:g}y", ev[REF], tau=tau)
    for rep in ("M", "B"):
        record(f"representation_all_{rep}", evaluate(srcs, main, t_rec, t0, t1, prof_main, REF, n, rep=rep))
    t_e = dict(t_rec)
    for r in main[main.set == "W"].itertuples():
        if np.isfinite(r.E_h):
            t_e[int(r.HARPNUM)] = max(float(r.E_h), np.nextafter(t0, np.inf))
    record("inject_at_E_h", evaluate(srcs, main, t_e, t0, t1, prof_main, REF, n), times_of=t_e)
    fresh = main[(main.set == "common") | (main.first_seen_on_disk == 1)]
    record("cohort_B_fresh_emergence_W", evaluate(srcs, fresh, t_rec, t0, t1, prof_main, REF, n), rows=fresh)
    record("cohort_C_with_recurrences", evaluate(srcs, rows_all, t_rec, t0, t1, prof_main, REF, n), rows=rows_all)
    for mode, label in (("observed", "initial_zonal_mean_observed_pixels_only"), ("as_is", "initial_polfil_same_CR")):
        arr = maps["arrays"][(cr0, "Mr")] if mode == "observed" else maps["arrays"][(cr0, "polfil")]
        pr, initial_info[label] = zonal_profile(arr, mode)
        record(label, evaluate(srcs, main, t_rec, t0, t1, pr, REF, n))
    other = [k for k in CANDIDATE_CR if k > cr0 and (k, "Mr") in maps["arrays"]]
    for cr in other:
        t0b = maps["stops"][cr]
        rb = cohort(cat, t0b, t1)
        rb = rb[(rb.family_rank == 0) & rb.HARPNUM.isin(list(srcs)) & (rb.t_rec > t0b)]
        prb, initial_info[f"initial_map_CR{cr}"] = zonal_profile(maps["arrays"][(cr, "Mr")], "fill", fill)
        record(f"initial_map_CR{cr}", evaluate(srcs, rb, t_rec, t0b, t1, prb, REF, n), rows=rb)
    # descriptive series (§7): reference transport, main representation, sources injected up to each T_OBS
    series = []
    for cr, tk in sorted(maps.get("series_times", {}).items()):
        rk = series_rows[series_rows.t_rec <= tk]
        e = evaluate(srcs, rk, t_series, t0, tk, prof_main, REF, n)
        isw_k = rk.set.set_axis(rk.HARPNUM.astype(int)).reindex(e["c"].index) == "W"
        bo = b2.get("series_obs", {}).get(cr, np.nan)
        mod = e["bg"] + float(e["c"].sum())
        series.append(dict(CR=cr, t_obs=tk, delta_B_W=float(e["c"][isw_k].sum()), B_background=e["bg"], B_mod=mod, B_obs=bo, R=bo - mod,
                           n_W_injected=int(isw_k.sum()), n_common_injected=int((~isw_k).sum())))
    # subtraction from a later map (§5): W patches transported from the end of CR 2296 (linear: no map needed)
    wm = main[main.set == "W"]
    t_sub = maps["cr_sub_stop"]
    m = model(n, REF)
    Gs = adjoint(m, [t_sub, t1], band_weights(n), step_of(m))
    used = {int(r.HARPNUM): choose_rep(srcs[int(r.HARPNUM)], r.valid_bl, "main") for r in wm.itertuples()}
    sub = sum(float(Gs[0] @ srcs[h][f"{u}_{n}"]) for h, u in used.items() if u is not None)
    sens.append(dict(variant=f"subtraction_from_CR{CR_SUB}", delta_B_W=sub, B_background=np.nan, B_mod=np.nan, B_obs=b2["B_obs"],
                     R=np.nan, fraction=np.nan, n_W_injected=int(sum(u is not None for u in used.values())), n_common_injected=0))
    # cohort by emergence (§2, descriptive; Codex 9/12)
    emc = emergence_cohort(cat, meta, maps["w_window"], main, c_main, ev[REF], srcs, n)
    sens.append(dict(variant="cohort_by_emergence_descriptive", delta_B_W=emc["delta_B"], B_background=np.nan, B_mod=np.nan,
                     B_obs=b2["B_obs"], R=np.nan, fraction=np.nan, n_W_injected=emc["n_injected"], n_common_injected=0))
    # convergence (declared criterion)
    conv = []
    fine = {"N2": evaluate(srcs, main, t_rec, t0, t1, prof_main, REF, 2 * n), "dt_half": evaluate(srcs, main, t_rec, t0, t1, prof_main, REF, n, half=True)}
    isw_main = (main.set.set_axis(main.HARPNUM.astype(int)) == "W")
    for lab, e in fine.items():
        for q, a, b in (("delta_B_W", c_main[isw_main.reindex(c_main.index)].sum(), e["c"][isw_main.reindex(e["c"].index)].sum()),
                        ("B_background", ev[REF]["bg"], e["bg"]), ("B_mod", ev[REF]["bg"] + c_main.sum(), e["bg"] + e["c"].sum())):
            conv.append(dict(level=lab, quantity=q, value_N=float(a), value_fine=float(b), abs_diff=float(abs(a - b)),
                             passes=bool(abs(a - b) <= max(CONV_REL * abs(b), CONV_ABS))))
    lin = linearity(srcs, main, t_rec, t0, t1, prof_main, n)
    conv_dW = [r["passes"] for r in conv if r["quantity"] == "delta_B_W"]
    main_valid = bool(lin["passes"] and len(conv_dW) == 2 and all(conv_dW))      # Codex 7/12: both levels and linearity
    # per-region table, classes, bootstrap, map vs bipole (W main)
    reg = main.set_index(main.HARPNUM.astype(int))
    reg = reg.assign(rep_main=ev[REF]["used"], c_main=c_main, **{f"c_{tr}": ev[tr]["c"] for tr in TRANSPORTS if tr != REF})
    cM = {tr: evaluate(srcs, main, t_rec, t0, t1, None, tr, n, rep="M")["c"] for tr in TRANSPORTS}
    cB = {tr: evaluate(srcs, main, t_rec, t0, t1, None, tr, n, rep="B")["c"] for tr in TRANSPORTS}
    reg["c_M_ref"], reg["c_B_ref"] = cM[REF], cB[REF]
    W = reg[reg.set == "W"].copy()
    for b in TILT_BANDS:
        W[f"class_{b:g}deg"] = [classify(r, b) for r in W.itertuples()]
    if flux_cuts is None:
        _, fc = PIL.population(cat)
        flux_cuts = (fc["q1"], fc["q2"])
    u = W.USFLUX.astype(float)
    W["flux_class"] = np.where(~np.isfinite(u), 0, np.where(u <= flux_cuts[0], 1, np.where(u <= flux_cuts[1], 2, 3)))
    rng = np.random.default_rng(seed)
    cls_rows, boot_rows = [], []
    inj = W[W.c_main.notna()]
    for b in TILT_BANDS:
        col = f"class_{b:g}deg"
        bs = bootstrap(inj.c_main.to_numpy(), inj[col].to_numpy(), rng, n_boot)
        for c, sums in bs.items():
            x = inj.c_main if c == "total" else inj.c_main[inj[col] == c]
            cls_rows.append(dict(tilt_band_deg=b, class_=c, n=int(len(x)), delta_B=float(x.sum()), q025=float(np.quantile(sums, .025)),
                                 q975=float(np.quantile(sums, .975)), boot_sd=float(sums.std(ddof=1)),
                                 **{f"delta_B_{tr}": float(inj[f"c_{tr}"].reindex(x.index).sum()) for tr in TRANSPORTS if tr != REF}))
        for c in sorted(set(W[col])):
            nn = int((W[col] == c).sum())
            cls_rows.append(dict(tilt_band_deg=b, class_=f"{c}__regions_in_W_incl_not_injected", n=nn))
    mvb = []
    both = W.index[W.c_M_ref.notna() & W.c_B_ref.notna()]
    for tr in TRANSPORTS:
        d = (cB[tr].reindex(both) - cM[tr].reindex(both))
        for key in ("flux_class", "class_5deg"):
            for g, idx in W.loc[both].groupby(key).groups.items():
                x = d.reindex(idx)
                mvb.append(dict(transport=tr, grouping=key, group=str(g), n=int(len(x)), signed_sum=float(x.sum()), abs_sum=float(x.abs().sum()),
                                within_tolerance=bool(abs(x.sum()) <= MVB_TOL_G)))
        mvb.append(dict(transport=tr, grouping="all", group="all", n=int(len(d)), signed_sum=float(d.sum()), abs_sum=float(d.abs().sum()),
                        within_tolerance=bool(abs(d.sum()) <= MVB_TOL_G)))
    subst = W[W.rep_main == "B"]
    cover = []
    for s_, x in reg.groupby("set"):
        for lab, y in (("all", x), ("not_injected", x[x.c_main.isna()]), ("single_polarity", x[x.status == "no_two_polarities"]),
                       ("bipole_substitute", x[x.rep_main == "B"])):
            cover.append(dict(set=s_, subset=lab, n=int(len(y)), usflux=float(y.USFLUX.astype(float).sum()),
                              usflux_share=float(y.USFLUX.astype(float).sum() / x.USFLUX.astype(float).sum())))
    WA = rows_all[rows_all.set == "W"]                                  # all family ranks (the rule of §3 uses all of W)
    info = dict(t0=t0, t1=t1, initial_CR=int(cr0), series_extension_sources=int(len(ext)),
                series_extension_sources_rank0=int((ext.family_rank == 0).sum()) if len(ext) else 0, min_E_h_W=min_e, initial_maps=initial_info, n_cells=n, reference=REF, linearity=lin,
                main_valid=main_valid, main_valid_rule="linearity passes AND delta_B_W converges at N 2N and with the halved step",
                flux_class_cuts_usflux=[float(x) for x in flux_cuts], mvb_tolerance_G_descriptive=MVB_TOL_G,
                n_bipole_substitutes_W=int(len(subst)), bipole_substitutes_W_sum=float(subst.c_main.sum()),
                hidden_side_W=int((W.lon_at_E_h <= -60).sum()), delay_h_median=float(np.nanmedian((W.t_rec - W.E_h) / 3600)),
                delay_h_max=float(np.nanmax((W.t_rec - W.E_h) / 3600)), W_with_E_h_inside_later_candidate=
                {str(cr): [int(h) for h in WA.HARPNUM[(WA.E_h > t0) & (WA.E_h <= maps["stops"][cr])]] for cr in other},
                cohort_by_emergence=emc)
    return dict(sens=pd.DataFrame(sens), conv=pd.DataFrame(conv), series=pd.DataFrame(series), classes=pd.DataFrame(cls_rows), mvb=pd.DataFrame(mvb),
                cover=pd.DataFrame(cover), regions=reg.drop(columns=[c for c in reg.columns if c in ("sintilt",)]), W=W, info=info)


# ---------------------------------------------------------------- gates and run

def local_modules():
    out = {str(Path(m.__file__).resolve().relative_to(ROOT)) for m in list(sys.modules.values())
           if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(ROOT)
           and not Path(m.__file__).resolve().relative_to(ROOT).parts[0].startswith(".")}
    return sorted(out | {THIS})


def input_files():
    files = [CATALOGUE, B2_TABLE] + [syn_path(cr) for cr in CANDIDATE_CR + (FILL_CR,)] + [syn_path(cr, "polfil") for cr in CANDIDATE_CR]
    files += [syn_path(cr, "polfil") for cr in range(2285, 2290)]          # T_OBS of the series CRs missing from the B2 table
    files += [METADATA / f"sharp_meta_{mo}.csv" for mo in META_MONTHS if (METADATA / f"sharp_meta_{mo}.csv").exists()]
    return files


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def gate_issues(receipt=FREEZE, text=TEXT, check_git=True):
    if not (Path(receipt).exists() and Path(text).exists()):
        return ["protocol not frozen (text or receipt missing)"]
    fz = json.loads(Path(receipt).read_text())
    need = ("sha256", "code_sha256", "inputs_sha256", "seed", "approval", "freeze_commit")
    iss = [f"receipt field missing: {k}" for k in need if k not in fz]
    if iss:
        return iss
    if fz["sha256"] != sha(text):
        iss.append("protocol text differs from the receipt")
    if not set(local_modules()) <= set(fz["code_sha256"]) or any(sha(ROOT / c) != h for c, h in fz["code_sha256"].items()):
        iss.append("code differs from the receipt (or a loaded repository module is not fingerprinted)")
    want = {str(p) for p in input_files()}
    if set(fz["inputs_sha256"]) != want or any(sha(p) != h for p, h in fz["inputs_sha256"].items()):
        iss.append("inputs differ from the receipt")
    if fz["seed"] != SEED_BOOT:
        iss.append("bootstrap seed differs from the receipt")
    if not (isinstance(fz["approval"], str) and fz["approval"].strip()):
        iss.append("approval missing")
    if check_git:
        fc = str(fz["freeze_commit"])
        if not (len(fc) == 40 and all(ch in "0123456789abcdef" for ch in fc)):
            return iss + ["freeze_commit is not a full SHA"]
        anc = git("merge-base", "--is-ancestor", fc, "HEAD").returncode == 0
        blob = subprocess.run(["git", "show", f"{fc}:{Path(text).relative_to(ROOT)}"], cwd=ROOT, capture_output=True)
        if not (anc and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == fz["sha256"]):
            iss.append("freeze commit missing, not an ancestor, or without the text")
        st = git("status", "--porcelain", "--untracked-files=no")
        if st.returncode != 0 or st.stdout.strip():
            iss.append("tracked tree not clean or git status failed")
    return iss


def write(res, out):
    out = Path(out)
    res["sens"].to_csv(out / "SENSITIVITY.csv", index=False)
    res["conv"].to_csv(out / "CONVERGENCE.csv", index=False)
    res["series"].to_csv(out / "SERIES_CR2285_2312.csv", index=False)
    res["classes"].to_csv(out / "CLASSES.csv", index=False)
    res["mvb"].to_csv(out / "MAP_VS_BIPOLE.csv", index=False)
    res["cover"].to_csv(out / "COVERAGE.csv", index=False)
    res["regions"].to_csv(out / "REGIONS.csv")
    (out / "META.json").write_text(json.dumps(res["info"], indent=1, default=float) + "\n")


def run(out):
    iss = gate_issues()
    if iss:
        sys.exit("refused: " + "; ".join(iss))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    cat = pd.read_csv(CATALOGUE, usecols=CAT_COLS, low_memory=False)
    b2t = pd.read_csv(B2_TABLE)
    r = b2t[b2t.CR == CR_T1].iloc[0]
    sub = b2t[b2t.CR == CR_SUB]
    if sub.empty:
        sys.exit(f"refused: CR {CR_SUB} missing from the B2 table (T_STOP needed)")
    w_end = b2t[b2t.CR == CR_W[1]]
    if w_end.empty:
        sys.exit(f"refused: CR {CR_W[1]} missing from the B2 table (T_STOP needed for the cohort by emergence)")
    arrays, stops = {}, {}
    for cr in CANDIDATE_CR + (FILL_CR,):
        arrays[(cr, "Mr")], h = read_synoptic(syn_path(cr))
        stops[cr] = tai(h["T_STOP"])
    for cr in CANDIDATE_CR:
        arrays[(cr, "polfil")], _ = read_synoptic(syn_path(cr, "polfil"))
    series_times = {int(c): tai(t) for c, t in zip(b2t.CR, b2t.T_OBS) if int(c) in CR_SERIES}
    for cr in CR_SERIES:
        if cr not in series_times:                                    # 2285-2289: not in the B2 table; T_OBS from Mr_polfil
            _, hh = read_synoptic(syn_path(cr, "polfil"))
            series_times[cr] = tai(hh["T_OBS"]) if "T_OBS" in hh else None
    maps = dict(stops=stops, arrays=arrays, cr_sub_stop=tai(sub.T_STOP.iloc[0]), series_times={k: v for k, v in series_times.items() if v},
                w_window=(stops[2284], tai(w_end.T_STOP.iloc[0])))
    reader = sharp_reader()
    res = analyse(cat, read_metadata(), reader, maps, dict(t1=tai(r.T_OBS), B_obs=float(r.B_N_60_75_G),
                                                           series_obs={int(c): float(b) for c, b in zip(b2t.CR, b2t.B_N_60_75_G)}))
    if not set(local_modules()) <= set(json.loads(FREEZE.read_text())["code_sha256"]):
        sys.exit("refused: a repository module loaded during the run is not fingerprinted (nothing written)")
    res["info"]["head"] = git("rev-parse", "HEAD").stdout.strip()
    write(res, out)
    pd.DataFrame([dict(path=str(p), sha256=sha(p)) for p in reader.used]).to_csv(out / "MANIFEST_SHARP.csv", index=False)
    pd.DataFrame([dict(path=str(p), sha256=sha(p)) for p in input_files()]).to_csv(out / "MANIFEST_INPUTS.csv", index=False)
    print(res["sens"].to_string(index=False))
    print(json.dumps(dict(linearity=res["info"]["linearity"], main_valid=res["info"]["main_valid"])))
    if not res["info"]["main_valid"]:
        sys.exit(3)                                                   # products and diagnosis kept, main result not valid


# ---------------------------------------------------------------- selftest (synthetic only)

def synthetic_world(rng, n_w=24, n_c=36):
    """Synthetic catalogue, metadata, SHARP reader, synoptic maps and B2 values. HARP 1001 single polarity; HARP 1002 with
    invalid geometry; HARP 1003 recurrence (family_rank 1); one W HARP emerges inside the CR 2284 candidate."""
    from astropy.io import fits
    stops = {2283: tai("2024.05.06_11:50:08_TAI"), 2284: tai("2024.06.02_18:00:00_TAI"), 2275: tai("2023.10.01_00:31:00_TAI")}
    t1, t_sub = tai("2026.03.05_17:24:37_TAI"), tai("2025.04.26_02:02:59_TAI")
    rows, meta = [], []
    cr_len = 27.2753 * C.DAY
    for i in range(n_w + n_c):
        h = 1001 + i
        if i < n_w:
            cr = CR_W[0] + i % (CR_W[1] - CR_W[0] + 1)
            t = stops[2284] + (cr - 2285 + rng.uniform(0.1, 0.9)) * cr_len
            lat = float(rng.uniform(5, 30))
        else:
            t = float(rng.uniform(stops[2283] + C.DAY, t1 - C.DAY))
            cr = int(2284 + (t - stops[2284]) // cr_len)
            lat = float(rng.choice([-1, 1]) * rng.uniform(5, 30))
            if CR_W[0] <= cr <= CR_W[1] and lat > 0:
                lat = -lat
        trec = datetime.fromtimestamp(round(t / 3600) * 3600, timezone.utc).strftime("%Y.%m.%d_%H:%M:%S_TAI")
        rows.append(dict(HARPNUM=h, T_REC=trec, role="primary" if i % 5 else "both", lat_mean_deg=lat, key_CAR_ROT=cr + 0.5,
                         family_rank=1 if h == 1003 else 0, first_seen_on_disk=int(i % 3 != 0), valid_bl=0 if h == 1002 else 1,
                         cycle_state="AMBIGUOUS" if i == 7 else "DATE", hale_sign=int(rng.choice([1, 1, -1, 0])),
                         sintilt=float(rng.uniform(-0.3, 0.5)), USFLUX=float(rng.uniform(1e20, 1e22)), LAT_FWT=lat, NOAA_NUM=1))
        e = tai(trec) - rng.uniform(30, 150) * 3600
        if i == 2:
            e = stops[2283] + 3 * C.DAY                          # emerges inside CR 2284 -> initial map CR 2283
        et = datetime.fromtimestamp(round(e / 3600) * 3600, timezone.utc).strftime("%Y.%m.%d_%H:%M:%S_TAI")
        meta += [dict(HARPNUM=h, T_REC=et, LON_FWT=np.nan), dict(HARPNUM=h, T_REC=et, LON_FWT=float(rng.uniform(-80, -20))),
                 dict(HARPNUM=h, T_REC=trec, LON_FWT=0.0)]
    # one common source after t1 (only for the series beyond t1)
    t_after = t1 + 20 * C.DAY
    tr_a = datetime.fromtimestamp(round(t_after / 3600) * 3600, timezone.utc).strftime("%Y.%m.%d_%H:%M:%S_TAI")
    rows.append(dict(rows[-1], HARPNUM=1900, T_REC=tr_a, role="primary", lat_mean_deg=-12.0, key_CAR_ROT=2309.5, family_rank=0,
                     valid_bl=1, LAT_FWT=-12.0))
    meta += [dict(HARPNUM=1900, T_REC=tr_a, LON_FWT=-30.0)]
    # cohort by emergence: 1950 North, CR 2296, emerges before the end of CR 2295 (entering); 1951 W, emerges inside CR 2284
    # after the first W emergence (leaving; the initial-map rule is unchanged)
    w_hi = stops[2284] + 11 * cr_len
    for h, t, cr, e in ((1950, w_hi + 2 * C.DAY, 2296, w_hi - 3 * C.DAY), (1951, stops[2284] + 3 * C.DAY, 2285, stops[2284] - 2 * C.DAY)):
        tr_h = datetime.fromtimestamp(round(t / 3600) * 3600, timezone.utc).strftime("%Y.%m.%d_%H:%M:%S_TAI")
        et_h = datetime.fromtimestamp(round(e / 3600) * 3600, timezone.utc).strftime("%Y.%m.%d_%H:%M:%S_TAI")
        rows.append(dict(rows[-1], HARPNUM=h, T_REC=tr_h, role="primary", lat_mean_deg=14.0, key_CAR_ROT=cr + 0.5, family_rank=0,
                         first_seen_on_disk=1, valid_bl=1, cycle_state="DATE", LAT_FWT=14.0))
        meta += [dict(HARPNUM=h, T_REC=et_h, LON_FWT=-40.0), dict(HARPNUM=h, T_REC=tr_h, LON_FWT=0.0)]
    rows.append(dict(rows[0], HARPNUM=9999, role="control"))
    cat = pd.DataFrame(rows)

    def read(harp, t_rec):
        r = cat[(cat.HARPNUM == harp) & (cat.role != "control")].iloc[0]
        g = np.random.default_rng(int(harp))
        lat0, lon0 = float(r.lat_mean_deg), float(g.uniform(0, 360))
        hd = dict(CTYPE1="CRLN-CEA", CTYPE2="CRLT-CEA", CUNIT1="degree", CUNIT2="degree", CRPIX1=60.5, CRPIX2=40.5, CRVAL1=lon0,
                  CRVAL2=lat0, CDELT1=0.06, CDELT2=0.06, CROTA2=0.0, RSUN_REF=696000000, T_REC=t_rec, CRLN_OBS=lon0, CRLT_OBS=0.0)
        hdr = fits.Header()
        for k, v in hd.items():
            hdr[k] = v
        lon, lat = geo.lonlat_maps(hdr, (79, 119))
        dl = (lon - lon0 + 180) % 360 - 180
        sep, tl = g.uniform(1.0, 2.5), np.radians(g.uniform(-20, 40))
        br = np.zeros(lon.shape)
        for sg, f in (((1.0, 0.5), (-1.0, -0.5)) if harp != 1001 else ((1.0, 0.0),)):
            br += sg * g.uniform(600, 1200) * np.exp(-((dl - f * sep * np.cos(tl)) ** 2 + (lat - lat0 - f * sep * np.sin(tl)) ** 2) / (2 * 0.4 ** 2))
        return br, np.full(br.shape, 34.0), hdr

    nr, nl = 144, 36
    sc = row_centres(nr)
    base = -0.8 * np.sign(sc) * np.abs(sc) ** 7 + 0.05 * sc
    arrays = {}
    for cr in (2283, 2284, 2275):
        a = np.repeat(base[:, None], nl, axis=1) + rng.normal(0, 0.05, (nr, nl))
        arrays[(cr, "polfil")] = a.copy()
        if cr != 2275:
            a[sc > 0.985, : nl // 2] = np.nan                     # unobserved North pole pixels
        arrays[(cr, "Mr")] = a
    maps = dict(stops=stops, arrays=arrays, cr_sub_stop=t_sub, w_window=(stops[2284], w_hi),
                series_times={2285: stops[2283] + 5 * C.DAY, 2295: stops[2283] + 300 * C.DAY, 2308: t1, 2310: t1 + 40 * C.DAY})
    return cat, pd.DataFrame(meta), read, maps, dict(t1=t1, B_obs=-0.6, series_obs={2295: -0.4, 2308: -0.6})


def selftest():
    out = []

    def ok(name, cond, info=""):
        out.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    rng = np.random.default_rng(5)
    n = 40
    ok("band weights: unit sum, constant field preserved", abs(band_weights(n).sum() - 1) < 1e-14 and abs(band_weights(n) @ np.full(n, 2.0) - 2) < 1e-13)
    m = C.SFT1D(n=n)
    times = [0.0, 3.3 * C.DAY, 3.3 * C.DAY, 40.7 * C.DAY, 400.2 * C.DAY]
    inj = {1: rng.normal(size=n), 2: rng.normal(size=n), 4: rng.normal(size=n)}
    b0 = rng.normal(size=n)
    dt = step_of(m)
    G = adjoint(m, times, band_weights(n), dt)
    fw = band_weights(n) @ forward(m, times, b0, inj, dt)
    ad = G[0] @ b0 + sum(G[i] @ v for i, v in inj.items())
    ok("adjoint = forward on a calendar with repeated times and remainders", abs(fw - ad) <= 1e-12 * (abs(fw) + 1), f"{abs(fw - ad):.1e}")
    ev1 = band_weights(n) @ m.evolve(b0, [400.2 * C.DAY])[0]
    ok("calendar with a single piece = SFT1D.evolve",
       abs(adjoint(m, [0.0, 400.2 * C.DAY], band_weights(n), dt)[0] @ b0 - ev1) <= 1e-12 * (abs(ev1) + 1))
    prof = rng.normal(size=144)
    rb = rebin_profile(prof, n)
    ok("rebin conserves the integral in s", abs(rb.sum() * 2 / n - prof.sum() * 2 / 144) < 1e-12)
    cat, meta, read, maps, b2 = synthetic_world(rng)
    a = maps["arrays"][(2283, "Mr")]
    pf, info = zonal_profile(a, "fill", maps["arrays"][(2275, "Mr")])
    rowi = np.where(~np.isfinite(a).all(axis=1))[0][0]
    exp_row = np.nanmean(np.where(np.isfinite(a[rowi]), a[rowi], maps["arrays"][(2275, "Mr")][rowi].mean()))
    ok("fill: missing North pixels take the zonal mean of the fill-map row", abs(pf[rowi] - exp_row) < 1e-12 and info["rows_filled_north"] > 0, info)
    po, _ = zonal_profile(a, "observed")
    ok("observed-only: mean of the observed pixels", abs(po[rowi] - np.nanmean(a[rowi])) < 1e-12)
    try:
        zonal_profile(a, "as_is")
        ok("as_is refuses a map with gaps", False)
    except ValueError:
        ok("as_is refuses a map with gaps", True)
    stops = {k: v for k, v in maps["stops"].items() if k in CANDIDATE_CR}
    ok("initial map rule: CR 2283 when a W region emerges inside CR 2284, else CR 2284",
       choose_initial(stops, maps["stops"][2283] + C.DAY) == 2283 and choose_initial(stops, maps["stops"][2284] + C.DAY) == 2284)
    res = analyse(cat, meta, read, maps, b2, n=n, n_boot=200, flux_cuts=(1e21, 5e21))
    info = res["info"]
    ok("synthetic world: initial CR 2283 chosen, t0 = its T_STOP", info["initial_CR"] == 2283 and info["t0"] == maps["stops"][2283], info["initial_CR"])
    reg = res["regions"]
    ok("single-polarity patch not injected, status recorded", reg.loc[1001, "status"] == "no_two_polarities" and np.isnan(reg.loc[1001, "c_main"]))
    ok("recurrence (family_rank 1) out of the main cohort, in cohort C",
       1003 not in reg.index and res["sens"].set_index("variant").loc["cohort_C_with_recurrences", "n_W_injected"]
       == res["sens"].set_index("variant").loc["main", "n_W_injected"] + 1)
    ok("linearity: forward(full) - forward(without W) = forward(W only); adjoint = forward", info["linearity"]["passes"], info["linearity"])
    s = res["sens"].set_index("variant")
    cl = res["classes"]
    cl5 = cl[(cl.tilt_band_deg == 5.0) & ~cl.class_.str.contains("__") & (cl.class_ != "total")]
    tot = cl[(cl.tilt_band_deg == 5.0) & (cl.class_ == "total")].iloc[0]
    ok("classes sum to Delta B_W (main)", abs(cl5.delta_B.sum() - s.loc["main", "delta_B_W"]) < 1e-12 * (1 + abs(tot.delta_B))
       and abs(tot.delta_B - s.loc["main", "delta_B_W"]) < 1e-15 + 1e-12 * abs(tot.delta_B))
    ok("invalid geometry and AMBIGUOUS get their own classes", res["W"].loc[1002, "class_5deg"] == "geometry_invalid"
       and (res["W"].class_5deg == "hale_indeterminate").any())
    res2 = analyse(cat, meta, read, maps, b2, n=n, n_boot=200, flux_cuts=(1e21, 5e21))
    ok("bootstrap reproducible with the seed", np.allclose(res2["classes"].q025.fillna(0), cl.q025.fillna(0)))
    Wm = res["W"][res["W"].c_main.notna()]
    man = float((Wm.c_main * np.exp(-(b2["t1"] - Wm.t_rec) / (5.0 * C.YEAR))).sum())
    ok("tau = 5 y: Delta B_W = sum of c_h exp(-age/tau)", abs(s.loc["tau_5y", "delta_B_W"] - man) < 1e-12 * (1 + abs(man)))
    ok("Delta B_W does not depend on the initial map (linearity) but B_mod does",
       abs(s.loc["initial_polfil_same_CR", "delta_B_W"] - s.loc["main", "delta_B_W"]) < 1e-12
       and s.loc["initial_polfil_same_CR", "B_background"] != s.loc["main", "B_background"])
    ok("CR 2284 sensitivity present (rule chose 2283), with the W regions emerging inside it listed",
       "initial_map_CR2284" in s.index and len(info["W_with_E_h_inside_later_candidate"]["2284"]) >= 1)
    mvb = res["mvb"]
    ok("map vs bipole: groups sum to 'all' per transport", all(abs(mvb[(mvb.transport == tr) & (mvb.grouping == "flux_class")].signed_sum.sum()
       - mvb[(mvb.transport == tr) & (mvb.grouping == "all")].signed_sum.iloc[0]) < 1e-12 for tr in TRANSPORTS))
    ok("convergence table: 2N and halved step for three quantities", len(res["conv"]) == 6 and res["conv"].abs_diff.notna().all(),
       res["conv"].abs_diff.max())
    cdw = res["conv"][res["conv"].quantity == "delta_B_W"].passes
    ok("blocking rule: main valid only with linearity and both convergence levels (N 40 is too coarse: not valid)",
       info["main_valid"] == bool(info["linearity"]["passes"] and cdw.all()) and info["main_valid"] is False, cdw.tolist())
    ser = res["series"].set_index("CR")
    ok("series: last point at t1 equals the main result", abs(ser.loc[2308, "delta_B_W"] - s.loc["main", "delta_B_W"]) < 1e-12
       and abs(ser.loc[2308, "B_mod"] - s.loc["main", "B_mod"]) < 1e-12, len(ser))
    ok("series beyond t1: the later common source enters only there (main unchanged, series at t1 = main)",
       info["series_extension_sources"] == 1 and ser.loc[2310, "n_common_injected"] == ser.loc[2308, "n_common_injected"] + 1
       and ser.loc[2310, "delta_B_W"] != ser.loc[2308, "delta_B_W"] and 1900 not in res["regions"].index)
    ok("series: no W contribution before the first W injection; B_obs missing where not measured",
       ser.loc[2285, "n_W_injected"] == 0 and ser.loc[2285, "delta_B_W"] == 0.0 and np.isnan(ser.loc[2285, "B_obs"]))
    ok("empty rows and flux cuts recorded", "rows_empty_south_set_to_zero" in info["initial_maps"][f"main_CR2283_fill_CR{FILL_CR}"]
       and len(info["flux_class_cuts_usflux"]) == 2)
    ok("subtraction sensitivity computed", np.isfinite(s.loc[f"subtraction_from_CR{CR_SUB}", "delta_B_W"]))
    emc = info["cohort_by_emergence"]
    ok("cohort by emergence: 1950 enters (E_h before the end of CR 2295), 1951 leaves (E_h inside CR 2284)",
       1950 in emc["entering"] and 1951 in emc["leaving"] and not emc["not_in_main"], (emc["entering"], emc["leaving"]))
    cm = reg.c_main
    ok("cohort by emergence: Delta B = Delta B_W - leaving + entering (main run), forward check passes",
       abs(emc["delta_B"] - (s.loc["main", "delta_B_W"] - cm.reindex(emc["leaving"]).sum() + cm.reindex(emc["entering"]).sum()))
       < 1e-12 * (1 + abs(emc["delta_B"])) and emc["forward_passes"], emc["forward_rel_dev"])
    ok("gate refuses without a receipt", gate_issues(receipt=ROOT / "none.json", check_git=False) == ["protocol not frozen (text or receipt missing)"])
    print(res["sens"][["variant", "delta_B_W", "B_background", "B_mod", "R"]].round(5).to_string(index=False))
    print(f"selftest: {sum(out)}/{len(out)}")
    return all(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    gr = ap.add_mutually_exclusive_group(required=True)
    gr.add_argument("--selftest", action="store_true")
    gr.add_argument("--run", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not a.out:
        sys.exit("--out required")
    run(a.out)
