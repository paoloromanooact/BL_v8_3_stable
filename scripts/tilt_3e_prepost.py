"""3e: tilt after vs before the observed USFLUX maximum at equal P1 flux within the same HARP (HMI daily epochs).

Agreed design (Claude-Codex, 6 Dec 2026; reviews/NOTE_CODEX/3E_ESITO_CONCORDATO.txt, 3E_PROGRAMMA_*):
- estimand: mean over the pairable HARPs, equal weight, of the oriented tilt after minus before the maximum at the same
  P1 flux x* = midpoint of the positive intersection of the two observed log10(P1) ranges. The after epoch is always
  further west, so the contrast combines time and longitude; no geometric correction is estimated from the differences;
- phase: observed hourly maximum of USFLUX within |LON| <= 60 deg (QUALITY 0/0x80); the epoch of the maximum is "before";
- interpolation within a phase between consecutive epochs (time gap <= 24 h) whose x brackets x*; an epoch with x = x*
  exactly counts once; uniform mean of the valid crossings of the phase; no extrapolation;
- pairable: >= 2 distinct x per phase, positive intersection, >= 1 valid crossing per phase (main); sensitivity: common
  support >= 0.10 dex;
- inference: cluster bootstrap (family or hemisphere x 10-CR block), symmetric pivot interval;
- calibration on the pre-cut pool (daily main sample, |LON| <= 40, >= 2 epochs, maximum defined, held-out families
  excluded): every replicate perturbs the hourly USFLUX and the daily P1, recomputes maximum, phase, pairability and
  interpolations, and simulates tilts (Joy, HARP effect, day AR(1), optional t4 tails, block shocks, slopes by phase,
  common nonlinear P1 trend, heterogeneous levels, disk distortions TO/TS of the 3a, level effects).
The observed tilt is NEVER loaded here except by --fit (not implemented until the calibration is reviewed): the epoch
table is read with an explicit column list without sintilt and tilt_deg.

    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_prepost.py --selftest
    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_prepost.py --census
    OMP_NUM_THREADS=1 .venv/bin/python scripts/tilt_3e_prepost.py --dryrun --reps 3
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "python"))
import tilt_within_harp as TW  # noqa: E402  (frozen daily code, imported unchanged: HARP table, held-out families, times)

EPOCHS = ROOT / "reviews/BL_HANDOFF_CODEX_20261205/tilt_giornaliero/risultati/EPOCHS.csv"
EPOCHS_SHA = "4aae47744cfa4e1312e3ca79099ea3c8829520ea742deb2678ccdfae5606213d"
RESULT = ROOT / "reviews/BL_HANDOFF_CODEX_20261205/tilt_giornaliero/risultati/RESULT.json"
EPOCH_COLS = ["HARPNUM", "T_REC", "QUALITY", "LAT_FWT", "LON_FWT", "USFLUX", "status", "phi_mx", "lat_mean_deg", "valid_bl",
              "npos", "nneg"]                                   # no sintilt, no tilt_deg
TILT_COLS = {"sintilt", "tilt_deg", "y"}
WIN, MAXWIN, GAP_H, WIDE_DEX = 40.0, 60.0, 24.0, 0.10
B_CAL, B_FIT = 399, 999
SEED_3E = 36_820_000          # zone 36_820_000-36_829_999 (SEED_REGISTRY_ADDENDUM_20261207_3E); 36_770_000 clashed with P1-activity
EXPECTED = dict(pool=2217, two_distinct=104, positive=70, usable=65, wide=19, blocks=26, families=65)
ANCHORS_3A = ROOT / "results/TILT_DISK_ARTEFACT_SYNTH/ANCORE.json"   # holdout-family P1 profile f(|LON|) of the 3a


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- data (no tilt)

def load_epochs():
    if sha(EPOCHS) != EPOCHS_SHA:
        raise ValueError("EPOCHS.csv differs from the daily run receipt")
    E = pd.read_csv(EPOCHS, usecols=EPOCH_COLS)
    assert not TILT_COLS & set(E.columns)
    return E


def load_hourly(harps):
    m = pd.concat([pd.read_csv(f, usecols=["HARPNUM", "T_REC", "QUALITY", "LON_FWT", "USFLUX"])
                   for f in sorted(glob.glob(str(ROOT / "data/sharp/metadata/sharp_meta_*.csv")))], ignore_index=True)
    m = m[m.HARPNUM.isin(harps) & m.QUALITY.isin([0, 0x80]) & (m.LON_FWT.abs() <= MAXWIN) & (m.USFLUX > 0)]
    m = m.drop_duplicates(["HARPNUM", "T_REC"]).sort_values(["HARPNUM", "T_REC"]).reset_index(drop=True)
    m["t"] = TW.t_days(m.T_REC.to_numpy())
    m["lu"] = np.log10(m.USFLUX.to_numpy(float))
    return m[["HARPNUM", "t", "lu"]]


def tmax_from(hourly, lu=None):
    """Time (days) of the maximum hourly USFLUX per HARP; first one if tied (as the frozen flux_max_time)."""
    v = hourly.lu.to_numpy() if lu is None else lu
    df = pd.DataFrame(dict(HARPNUM=hourly.HARPNUM.to_numpy(), t=hourly.t.to_numpy(), v=v))
    return df.loc[df.groupby("HARPNUM", sort=True).v.idxmax()].set_index("HARPNUM").t


def pool(E, h):
    """Pre-cut pool: daily main sample rules (P2 per epoch, |LON| <= 40, HARP in S, >= 2 epochs), held-out families
    excluded, as the frozen TW.sample but without the tilt."""
    hold = TW.holdout_families(h)
    e = E[(E.status == "ok") & (E.valid_bl == 1) & (E.npos >= 20) & (E.nneg >= 20) & (E.LON_FWT.abs() <= WIN)
          & E.HARPNUM.isin(h.index)].copy()
    e = e[~h.loc[e.HARPNUM, "family_id"].isin(hold).to_numpy()]
    e = e[e.groupby("HARPNUM").HARPNUM.transform("size") >= 2].copy()
    e["t"] = TW.t_days(e.T_REC.to_numpy())
    e["x"] = np.log10(e.phi_mx.to_numpy(float))
    e["s"] = np.sin(np.radians(e.groupby("HARPNUM").lat_mean_deg.transform(lambda v: v.abs().mean())))
    for c in ("family_id", "cluster"):
        e[c] = h.loc[e.HARPNUM, c].to_numpy()
    return e.sort_values(["HARPNUM", "t"]).reset_index(drop=True)


# ---------------------------------------------------------------- pairing and interpolation

def _crossings(t, x, xs):
    """Interpolation weights at x* within one phase (epochs sorted by time): list of (i, j, w) meaning value =
    (1 - w) v_i + w v_j; an epoch equal to x* is one entry (i, i, 0) counted once; brackets need a gap <= 24 h."""
    out, exact = [], set()
    for i in range(len(x)):
        if x[i] == xs:
            exact.add(i)
            out.append((i, i, 0.0))
    for i in range(len(x) - 1):
        j = i + 1
        if (x[i] - xs) * (x[j] - xs) < 0 and (t[j] - t[i]) * 24.0 <= GAP_H + 1e-6:
            out.append((i, j, (xs - x[i]) / (x[j] - x[i])))
    return out


def pairing(e, A):
    """Per HARP of e (sorted by HARPNUM, t) with phase A (1 after, 0 at/before): census flags and the interpolation
    weights of each usable HARP as {HARP: (x*, width, before [(row, weight)], after [(row, weight)])}."""
    cnt = dict(two_distinct=0, positive=0, usable=0, wide=0)
    pairs = {}
    hp, t, x = e.HARPNUM.to_numpy(), e.t.to_numpy(), e.x.to_numpy()
    bounds = np.flatnonzero(np.r_[True, hp[1:] != hp[:-1], True])
    for a, b in zip(bounds[:-1], bounds[1:]):
        idx = np.arange(a, b)
        ph = A[idx]
        if not np.isfinite(ph).all():
            continue
        ib, ia = idx[ph == 0], idx[ph == 1]
        if len(np.unique(x[ib])) < 2 or len(np.unique(x[ia])) < 2:
            continue
        cnt["two_distinct"] += 1
        lo, hi = max(x[ib].min(), x[ia].min()), min(x[ib].max(), x[ia].max())
        if not hi > lo:
            continue
        cnt["positive"] += 1
        xs = 0.5 * (lo + hi)
        side = []
        for ii in (ib, ia):
            cr = _crossings(t[ii], x[ii], xs)
            if not cr:
                break
            wts = {}
            for i, j, w in cr:                                   # uniform mean of the valid crossings
                wts[ii[i]] = wts.get(ii[i], 0.0) + (1.0 - w) / len(cr)
                if j != i:
                    wts[ii[j]] = wts.get(ii[j], 0.0) + w / len(cr)
            side.append(sorted(wts.items()))
        if len(side) < 2:
            continue
        cnt["usable"] += 1
        cnt["wide"] += int(hi - lo >= WIDE_DEX)
        pairs[int(hp[a])] = (xs, hi - lo, side[0], side[1])
    return cnt, pairs


def contrasts(pairs, v):
    """Per-HARP after minus before of the column values v at x* (same interpolation weights)."""
    keys = sorted(pairs)
    d = np.array([sum(w * v[r] for r, w in pairs[k][3]) - sum(w * v[r] for r, w in pairs[k][2]) for k in keys])
    return keys, d


def boot_interval(d, groups, rng, B):
    """Cluster bootstrap of the equal-weight mean: symmetric pivot 95 % (q95 of |C* - C|) and percentile 2.5-97.5 %."""
    c = float(d.mean())
    ug, gi = np.unique(groups, return_inverse=True)
    sums, ns = np.bincount(gi, d), np.bincount(gi)
    draws = rng.integers(0, len(ug), size=(B, len(ug)))
    cs = sums[draws].sum(1) / ns[draws].sum(1)
    q = float(np.quantile(np.abs(cs - c), 0.95))
    return dict(est=c, lo=c - q, hi=c + q, plo=float(np.quantile(cs, 0.025)), phi=float(np.quantile(cs, 0.975)), se=float(cs.std(ddof=1)))


# ---------------------------------------------------------------- census (identity, no perturbation)

def build():
    E = load_epochs()
    h = TW.harp_table()
    e = pool(E, h)
    hourly = load_hourly(set(e.HARPNUM))
    tm = tmax_from(hourly)
    e = e[e.HARPNUM.isin(tm.index)].reset_index(drop=True)     # maximum defined
    return e, hourly, tm


def census(e, tm):
    A = np.where(e.t.to_numpy() > tm.reindex(e.HARPNUM).to_numpy(), 1.0, 0.0)
    cnt, pairs = pairing(e, A)
    blocks = e[e.HARPNUM.isin(pairs)].groupby("HARPNUM").cluster.first().nunique()
    fams = e[e.HARPNUM.isin(pairs)].groupby("HARPNUM").family_id.first().nunique()
    return dict(pool=int(e.HARPNUM.nunique()), **cnt, blocks=int(blocks), families=int(fams)), pairs, A


# ---------------------------------------------------------------- generators

def noise_params():
    n = json.loads(RESULT.read_text())["noise"]
    return dict(sigma_w=float(n["sigma_w"]), rho=float(n["rho"]), sigma_h=float(n["sigma_h"]))


def flux_noise(hourly):
    """Hourly USFLUX jitter: robust SD of the second differences of log10 USFLUX at consecutive hours / sqrt(6)."""
    hp, t, lu = hourly.HARPNUM.to_numpy(), hourly.t.to_numpy(), hourly.lu.to_numpy()
    ok = (hp[2:] == hp[:-2]) & (np.abs(t[1:-1] - t[:-2] - 1 / 24) < 1e-3) & (np.abs(t[2:] - t[1:-1] - 1 / 24) < 1e-3)
    d2 = (lu[2:] - 2 * lu[1:-1] + lu[:-2])[ok]
    return float(1.4826 * np.median(np.abs(d2 - np.median(d2))) / math.sqrt(6.0))


SCENARIOS = {                                  # level = after-minus-before level effect (deg), the target of the estimand
    "N0": dict(level=0.0), "N0_t4": dict(level=0.0, t4=True), "N0_block": dict(level=0.0, block=3.0),
    "N0_rho08": dict(level=0.0, rho=0.8), "N0_het": dict(level=0.0, het=4.0),
    "N0_slopes": dict(level=0.0, beta_pre=0.0, beta_post=7.90), "N0_nonlin": dict(level=0.0, nonlin=10.0),
    "N0_flux2": dict(level=0.0, flux_k=2.0),
    "G_TOp": dict(level=0.0, disk="TO+"), "G_TOm": dict(level=0.0, disk="TO-"),
    "G_slope": dict(level=0.0, beta_pre=7.90, beta_post=7.90),
    "G_FB": dict(level=0.0, beta_pre=7.90, beta_post=7.90, fb=1.0),
    "G_FB_TOp": dict(level=0.0, beta_pre=7.90, beta_post=7.90, fb=1.0, disk="TO+"),
    "G_TSp": dict(level=0.0, disk="TS+"), "G_TSm": dict(level=0.0, disk="TS-"),
    "A2": dict(level=2.0), "A4": dict(level=4.0), "A6": dict(level=6.0), "A8": dict(level=8.0), "A10": dict(level=10.0),
    "A14": dict(level=14.0), "Am4": dict(level=-4.0), "Am6": dict(level=-6.0),
}


def simulate(e, sel, A_true, npar, spec, rng, noise=True):
    """Synthetic oriented tilts on the rows `sel` of e: Joy 30 deg x s, HARP effect, day AR(1) (normal or t4 scaled to
    unit variance), optional block shock (AR 0.8 by day, shared by the HARPs of a cluster), slopes by phase in the true
    x, a common nonlinear trend in the true x, heterogeneous levels after the maximum, disk distortions (3a shapes), and
    the level effect after the maximum (true phase)."""
    ee = e.iloc[sel]
    hp = ee.HARPNUM.to_numpy()
    uh, hi = np.unique(hp, return_inverse=True)
    s, x, lon, t = ee.s.to_numpy(), ee.x.to_numpy(), ee.LON_FWT.to_numpy(float), ee.t.to_numpy()
    if spec.get("fb"):                                           # P1 measured = real; true flux = real - fb * f(|LON|)
        x = x - spec["fb"] * fb_profile(lon)
    A = A_true[sel]
    xbar = (np.bincount(hi, x) / np.bincount(hi))[hi]
    y = 30.0 * s + spec.get("level", 0.0) * A
    y = y + s * (x - xbar) * (spec.get("beta_pre", 0.0) * (1 - A) + spec.get("beta_post", 0.0) * A)
    if spec.get("nonlin"):
        y = y + spec["nonlin"] * (x - 21.5) ** 2
    if noise:
        rho = spec.get("rho", npar["rho"])
        y = y + npar["sigma_h"] * rng.standard_normal(len(uh))[hi]
        if spec.get("het"):
            y = y + spec["het"] * rng.standard_normal(len(uh))[hi] * A
        z = rng.standard_t(4, len(ee)) / math.sqrt(2.0) if spec.get("t4") else rng.standard_normal(len(ee))
        eps = np.empty(len(ee))
        for k in range(len(ee)):                                  # rows sorted by HARP and time
            if k and hp[k] == hp[k - 1]:
                r = rho ** max(t[k] - t[k - 1], 0.0)
                eps[k] = r * eps[k - 1] + math.sqrt(1 - r * r) * z[k]
            else:
                eps[k] = z[k]
        y = y + npar["sigma_w"] * eps
        if spec.get("block"):
            day = np.floor(t).astype(int)
            uc, ci = np.unique(ee.cluster.to_numpy(), return_inverse=True)
            d0, nd = day.min(), day.max() - day.min() + 1
            u = np.zeros((len(uc), nd))
            u[:, 0] = rng.standard_normal(len(uc))
            for k in range(1, nd):
                u[:, k] = 0.8 * u[:, k - 1] + 0.6 * rng.standard_normal(len(uc))
            y = y + spec["block"] * u[ci, day - d0]
    disk = spec.get("disk")
    if disk in ("TO+", "TO-"):
        y = y + (1 if disk == "TO+" else -1) * (2.0 * (lon / 40.0) ** 3 + 1.5 * np.abs(lon / 40.0) ** 3)
    elif disk in ("TS+", "TS-"):
        y = y * (1 - (1 if disk == "TS+" else -1) * 0.10 * (np.abs(lon) / 50.0) ** 2)
    return y


_FB = {}


def fb_profile(lon):
    """3a holdout-family profile f(|LON|) of the within-HARP centred log10 P1 (5-deg classes, linear interpolation)."""
    if not _FB:
        a = json.loads(ANCHORS_3A.read_text())["holdout"]
        _FB.update(c=np.array(a["centres5"]), f=np.array(a["f"]))
    return np.interp(np.abs(lon), _FB["c"], _FB["f"])


# ---------------------------------------------------------------- one replicate

def replicate(e, hourly, tm_true, npar, sig_u, sig_p, scen, seed, B=B_CAL, levels=("family", "cluster")):
    """Perturb hourly USFLUX and daily P1, recompute maximum, phase, pairing and interpolation, simulate tilts with the
    TRUE phase and flux, estimate on the perturbed design. Returns estimates, intervals and design counts."""
    rng = np.random.default_rng(seed)
    spec = SCENARIOS[scen]
    k = spec.get("flux_k", 1.0)
    t0 = time.perf_counter()
    tm = tmax_from(hourly, hourly.lu.to_numpy() + k * sig_u * rng.standard_normal(len(hourly)))
    ep = e.copy()
    ep["x"] = e.x.to_numpy() + k * sig_p * rng.standard_normal(len(e))
    A_true = np.where(e.t.to_numpy() > tm_true.reindex(e.HARPNUM).to_numpy(), 1.0, 0.0)
    A_obs = np.where(ep.t.to_numpy() > tm.reindex(ep.HARPNUM).to_numpy(), 1.0, 0.0)
    cnt, pairs = pairing(ep, A_obs)
    out = dict(scen=scen, seed=seed, level=spec.get("level", 0.0), **cnt)
    out["sec_select"] = time.perf_counter() - t0
    if len(pairs) < 3:
        return dict(out, status="non_valido", reason="fewer than 3 pairable HARPs")
    rows = np.unique(np.concatenate([[r for r, _ in pairs[k][2] + pairs[k][3]] for k in pairs]).astype(int))
    hsel = e.HARPNUM.isin(pairs).to_numpy()
    sel = np.flatnonzero(hsel)                                   # simulate whole selected HARPs (AR(1) continuity)
    t1 = time.perf_counter()
    y = np.full(len(e), np.nan)
    y[sel] = simulate(e, sel, A_true, npar, spec, rng)
    y0 = np.full(len(e), np.nan)                                 # noise-free structural response, same true phase
    y0[sel] = simulate(e, sel, A_true, npar, spec, None, noise=False)
    assert np.isfinite(y[rows]).all()
    keys, d = contrasts(pairs, y)
    d0 = contrasts(pairs, y0)[1]
    out["struct_perturbed"] = float(d0.mean())                  # structural target through the perturbed weights
    out["est"] = float(d.mean())
    out["sec_estimate"] = time.perf_counter() - t1
    t2 = time.perf_counter()
    first = e.groupby("HARPNUM")[["family_id", "cluster"]].first()
    wide = np.array([pairs[k][1] >= WIDE_DEX for k in keys])
    out["n_wide"] = int(wide.sum())
    if wide.any():                                              # target on the same wide-support subset (no draw used)
        out["struct_perturbed_wide"] = float(d0[wide].mean())
    for lev in levels:
        g = first.loc[keys, "family_id" if lev == "family" else "cluster"].to_numpy()
        out[lev] = dict(boot_interval(d, g, rng, B), groups=int(len(np.unique(g))))
        if wide.sum() >= 3 and len(np.unique(g[wide])) >= 2:
            out[f"{lev}_wide"] = dict(boot_interval(d[wide], g[wide], rng, B), groups=int(len(np.unique(g[wide]))))
        else:
            out[f"{lev}_wide_unavailable"] = "fewer than 3 wide HARPs" if wide.sum() < 3 else "fewer than 2 groups among the wide HARPs"
    out["sec_intervals"] = time.perf_counter() - t2
    out["status"] = "valido"
    return out


def struct_clean(e, tm_true, npar, scen):
    """Structural target of a scenario on the unperturbed design: noise-free response, true phase, observed weights."""
    A = np.where(e.t.to_numpy() > tm_true.reindex(e.HARPNUM).to_numpy(), 1.0, 0.0)
    _, pairs = pairing(e, A)
    sel = np.flatnonzero(e.HARPNUM.isin(pairs).to_numpy())
    y0 = np.full(len(e), np.nan)
    y0[sel] = simulate(e, sel, A, npar, SCENARIOS[scen], None, noise=False)
    return float(contrasts(pairs, y0)[1].mean())


# ---------------------------------------------------------------- selftest (synthetic only)

def selftest():
    res = []

    def ok(name, cond, info=""):
        res.append(bool(cond))
        print(f"[{'OK' if cond else 'FALLITO'}] {name} {info}", flush=True)

    # crossings: exact point once, bracket within 24 h, no bracket over a 2-day gap
    t = np.array([0.0, 1.0, 2.0, 4.0])
    x = np.array([1.0, 2.0, 3.0, 1.0])
    cr = _crossings(t, x, 2.0)
    ok("an epoch equal to x* counts once; no bracket across a gap > 24 h", cr == [(1, 1, 0.0)], cr)
    cr = _crossings(t, x, 2.5)
    ok("bracket between consecutive days, weight (x* - x_i)/(x_j - x_i)", cr == [(1, 2, 0.5)], cr)
    # pairing on a toy HARP: before rising 1 -> 3, after falling 3.2 -> 0.8 (daily), x* = midpoint of [1, 3]
    e = pd.DataFrame(dict(HARPNUM=[7] * 7, t=np.arange(7.0), x=[1.0, 2.0, 3.0, 3.2, 2.4, 1.6, 0.8], cluster=1, family_id=1))
    A = np.array([0, 0, 0, 1, 1, 1, 1.0])
    cnt, pairs = pairing(e, A)
    xs, w, bef, aft = pairs[7]
    v = np.array([10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0])
    _, d = contrasts(pairs, v)
    ok("toy pairing: x* = 2, before = epoch 1 exactly, after interpolated between days 4 and 5 (x 2.4 -> 1.6)",
       cnt == dict(two_distinct=1, positive=1, usable=1, wide=1) and xs == 2.0 and bef == [(1, 1.0)]
       and [r for r, _ in aft] == [4, 5] and abs(d[0] - (55.0 - 20.0)) < 1e-12, f"{cnt} {pairs[7]} d {d}")
    # multiple crossings in one phase: uniform mean of the two brackets
    cr = _crossings(np.arange(5.0), np.array([1.0, 3.0, 1.0, 3.0, 5.0]), 2.0)
    ok("two crossings in a phase: both brackets kept, weight 1/2 each in pairing", cr == [(0, 1, 0.5), (1, 2, 0.5), (2, 3, 0.5)], cr)
    # linear signal in time is recovered exactly as after-minus-before at x*: values = LON
    lonv = 13.2 * np.arange(7.0) - 40.0
    _, dl = contrasts(pairs, lonv)
    ok("same weights applied to LON give the longitude difference at x* (> 0)", dl[0] > 0, dl)
    # bootstrap: constant contrasts -> zero-width interval at the value
    bi = boot_interval(np.full(10, 3.0), np.arange(10) % 4, np.random.default_rng(1), 199)
    ok("bootstrap: constant per-HARP contrasts give est = lo = hi", abs(bi["est"] - 3) < 1e-12 and abs(bi["hi"] - bi["lo"]) < 1e-12)
    # simulation: noise-free level effect gives exactly the level on a pair with equal geometry terms switched off
    ee = pd.DataFrame(dict(HARPNUM=[1] * 4, t=np.arange(4.0), x=[21.0, 21.5, 21.5, 21.0], s=0.3, LON_FWT=[0.0] * 4, cluster=1, family_id=1))
    Atrue = np.array([0, 0, 1, 1.0])
    yy = simulate(ee, np.arange(4), Atrue, dict(sigma_w=1, rho=0.3, sigma_h=1), dict(level=5.0), None, noise=False)
    ok("noise-free level effect: after - before = level at equal x and LON", abs((yy[2] - yy[1]) - 5.0) < 1e-12, yy)
    print(f"selftest: {sum(res)}/{len(res)}")
    return all(res)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--census", action="store_true")
    g.add_argument("--dryrun", action="store_true")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--out", help="dry run: JSONL of the replicates (re-read and compared)")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    t0 = time.time()
    e, hourly, tm = build()
    c, pairs, _ = census(e, tm)
    print("census:", c, f"({time.time() - t0:.1f} s)")
    ident = all(c[k] == v for k, v in EXPECTED.items())
    print("identity with Codex's recount (2217 / 104 / 70 / 65 / 19 / 26, 65 families):", ident)
    if not ident:
        sys.exit("identity check failed: stop")
    if a.census:
        return
    import resource
    npar = noise_params()
    sig_u = flux_noise(hourly)
    print("noise (daily run, declared):", npar, f"hourly USFLUX jitter {sig_u:.4f} dex (also used for P1)")
    out = Path(a.out) if a.out else None
    rows = []
    for scen in ("N0", "N0_block", "G_FB_TOp", "A6"):
        print(scen, "structural target, clean design:", round(struct_clean(e, tm, npar, scen), 4))
        for r in range(a.reps):
            o = replicate(e, hourly, tm, npar, sig_u, sig_u, scen, SEED_3E + 9_000 + r)
            rows.append(o)
            fam = o.get("family", {})
            print(scen, r, o["status"], {k: o[k] for k in ("usable", "wide")}, {k: round(fam[k], 2) for k in ("est", "lo", "hi")} if fam else "",
                  "struct_pert", round(o.get("struct_perturbed", float("nan")), 3),
                  "s:", {k: round(o[k], 2) for k in ("sec_select", "sec_estimate", "sec_intervals") if k in o})
    again = replicate(e, hourly, tm, npar, sig_u, sig_u, rows[0]["scen"], rows[0]["seed"])
    strip = lambda o: {k: v for k, v in o.items() if not k.startswith("sec_")}      # noqa: E731
    print("same seed -> identical replicate (bit for bit):", json.dumps(strip(again), sort_keys=True) == json.dumps(strip(rows[0]), sort_keys=True))
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(o) + "\n" for o in rows))
        back = [json.loads(l) for l in out.read_text().splitlines()]
        print("saved and re-read replicates identical:", [strip(b) for b in back] == [json.loads(json.dumps(strip(o))) for o in rows])
    print(f"peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20:.2f} GiB")


if __name__ == "__main__":
    main()
